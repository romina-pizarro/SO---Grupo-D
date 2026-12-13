"""Autenticación de laboratorio, RBAC y cifrado autenticado AES-GCM de archivos."""
import os, hashlib, hmac, base64, secrets, time
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

ROLES={'chef':'administrador','ayudante':'editor','visitante':'lector'}
CLAVES_DEMO={'chef':'Chef123!','ayudante':'Ayuda123!','visitante':'Visita123!'}
ITERACIONES=200_000

def derivar(clave,sal): return hashlib.pbkdf2_hmac('sha256',clave.encode(),sal,ITERACIONES,dklen=32)
class Seguridad:
    def __init__(self):
        self.usuarios={}; self.tokens={}
        for u,p in CLAVES_DEMO.items():
            sal=os.urandom(16); self.usuarios[u]=(sal,derivar(p,sal))
    def login(self,u,p):
        if u not in self.usuarios: raise PermissionError('Credenciales incorrectas.')
        sal,hash_=self.usuarios[u]
        if not hmac.compare_digest(derivar(p,sal),hash_): raise PermissionError('Credenciales incorrectas.')
        token=secrets.token_urlsafe(32); self.tokens[token]=(u,time.monotonic()+3600)
        return dict(token=token,usuario=u,rol=ROLES[u])
    def usuario(self,token):
        dato=self.tokens.get(token)
        if not dato or dato[1]<time.monotonic(): raise PermissionError('Inicie sesión en Seguridad (módulo 5).')
        return dato[0]
    def logout(self,token): self.tokens.pop(token,None)
    def hash_demo(self,clave):
        if not clave: raise ValueError('Ingrese una contraseña.')
        return [dict(sal=s.hex(),hash=derivar(clave,s).hex()) for s in (os.urandom(16),os.urandom(16))]

def cifrar(datos,clave):
    if len(clave)<8: raise ValueError('Use una frase de al menos 8 caracteres.')
    sal=os.urandom(16); nonce=os.urandom(12); cabecera=b'SOS1'+sal+nonce
    return cabecera+AESGCM(derivar(clave,sal)).encrypt(nonce,datos,cabecera)

def descifrar(datos,clave):
    if len(datos)<48 or datos[:4]!=b'SOS1': raise ValueError('Archivo cifrado SO-Sim inválido.')
    sal=datos[4:20]; nonce=datos[20:32]
    try: return AESGCM(derivar(clave,sal)).decrypt(nonce,datos[32:],datos[:32])
    except InvalidTag: raise ValueError('Clave incorrecta o archivo alterado.') from None
