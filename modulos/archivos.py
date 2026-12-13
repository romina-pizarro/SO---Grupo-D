"""Disco virtual de bloques; permisos DAC de propietario, grupo y otros."""
from dataclasses import dataclass
import re

@dataclass
class Archivo:
    ruta:str; propietario:str; permisos:str; metodo:str; bloques:list; indice:int|None; contenido:str

class Disco:
    def __init__(self,capacidad=32):
        self.capacidad=capacidad; self.bloques=[None]*capacidad; self.archivos={}; self.directorios={'/','/recetas','/pedidos'}
    def validar_ruta(self,ruta):
        if not re.fullmatch(r'/(?:[\w.-]+/)*[\w.-]+',ruta) or any(x in ('.','..') for x in ruta.split('/')) or len(ruta)>120: raise ValueError('Use una ruta absoluta válida, por ejemplo /recetas/aji.txt.')
        if ruta.rsplit('/',1)[0] not in self.directorios and '/' != (ruta.rsplit('/',1)[0] or '/'): raise ValueError('El directorio padre no existe.')
    def permiso(self,a,u,bit):
        # chef y ayudante integran el grupo cocina; visitante pertenece a otros.
        pos=0 if u==a.propietario else (1 if u in ('chef','ayudante') and a.propietario in ('chef','ayudante') else 2)
        return bool(int(a.permisos[pos]) & bit)
    def exigir(self,a,u,bit):
        if not self.permiso(a,u,bit): raise PermissionError('Acceso denegado por permisos DAC.')
    def crear(self,u,ruta,contenido,metodo,permisos):
        if u not in ('chef','ayudante'): raise PermissionError('RBAC: el lector no puede crear archivos.')
        self.validar_ruta(ruta)
        if ruta in self.archivos or ruta in self.directorios: raise ValueError('Ruta existente.')
        if not re.fullmatch('[0-7]{3}',permisos): raise ValueError('Permisos de tres dígitos octales.')
        if metodo not in ('Contigua','Enlazada','Indexada'): raise ValueError('Método inválido.')
        n=max(1,(len(contenido.encode())+15)//16); libres=[i for i,x in enumerate(self.bloques) if x is None]; indice=None
        if len(libres)<n+(metodo=='Indexada'): raise ValueError('Disco lleno.')
        if metodo=='Contigua':
            base=next((i for i in range(self.capacidad-n+1) if all(x is None for x in self.bloques[i:i+n])),None)
            if base is None: raise ValueError('Fragmentación externa: no hay bloques consecutivos.')
            bs=list(range(base,base+n))
        elif metodo=='Enlazada': bs=libres[::2][:n]; bs+= [i for i in libres if i not in bs][:n-len(bs)]
        else: indice=libres[0]; bs=libres[1:][::2][:n]; bs+=[i for i in libres[1:] if i not in bs][:n-len(bs)]
        for i in bs: self.bloques[i]=ruta
        if indice is not None: self.bloques[indice]=ruta+' [índice]'
        self.archivos[ruta]=Archivo(ruta,u,permisos,metodo,bs,indice,contenido)
    def obtener(self,ruta):
        if ruta not in self.archivos: raise ValueError('Archivo no encontrado.')
        return self.archivos[ruta]
    def leer(self,u,ruta,k=1):
        a=self.obtener(ruta); self.exigir(a,u,4)
        if not 1<=k<=len(a.bloques): raise ValueError(f'Bloque lógico válido: 1–{len(a.bloques)}.')
        lecturas=[a.bloques[k-1]] if a.metodo=='Contigua' else (a.bloques[:k] if a.metodo=='Enlazada' else [a.indice,a.bloques[k-1]])
        return dict(contenido=a.contenido,bloque=a.bloques[k-1],lecturas=lecturas,cantidad=len(lecturas))
    def escribir(self,u,ruta,contenido):
        if u=='visitante': raise PermissionError('RBAC: el lector no puede escribir.')
        a=self.obtener(ruta); self.exigir(a,u,2)
        if len(contenido.encode())>len(a.bloques)*16: raise ValueError('El texto supera los bloques reservados; cree otro archivo.')
        a.contenido=contenido
    def chmod(self,u,ruta,permisos):
        a=self.obtener(ruta)
        if u!=a.propietario: raise PermissionError('Solo el propietario cambia permisos.')
        if not re.fullmatch('[0-7]{3}',permisos): raise ValueError('Permisos inválidos.')
        a.permisos=permisos
    def eliminar(self,u,ruta):
        a=self.obtener(ruta)
        if u!=a.propietario or u=='visitante': raise PermissionError('Solo el propietario puede eliminar en este modelo.')
        for i in a.bloques+([a.indice] if a.indice is not None else []): self.bloques[i]=None
        del self.archivos[ruta]
    def estado(self):
        return dict(bloques=self.bloques,directorios=sorted(self.directorios),archivos=[dict(ruta=a.ruta,propietario=a.propietario,permisos=a.permisos,metodo=a.metodo,bloques=a.bloques,indice=a.indice) for a in self.archivos.values()])

def comparar(k):
    if not 1<=k<=32: raise ValueError('Bloque lógico 1–32.')
    return [dict(metodo=m,lecturas=n) for m,n in [('Contigua',1),('Enlazada',k),('Indexada',2)]]
