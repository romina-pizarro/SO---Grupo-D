import os
from pathlib import Path
from cryptography.fernet import Fernet, InvalidToken

# Permite importar desde la raíz del proyecto o ejecutar desde Modulo5.
if __package__:
    from .control_acceso import solicitar_acceso
else:
    from control_acceso import solicitar_acceso

def generar_clave(ruta_clave):
    """Crea una clave nueva sin sobrescribir una clave existente."""
    clave = Fernet.generate_key()
    # Creación exclusiva: si el archivo existe, se genera FileExistsError.
    # En sistemas POSIX, 0o600 limita lectura y escritura al propietario.
    descriptor = os.open(Path(ruta_clave), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as archivo:
        archivo.write(clave)
    return clave


def cargar_clave(ruta_clave):
    """Lee la clave guardada y comprueba que su formato sea válido."""
    clave = Path(ruta_clave).read_bytes()
    Fernet(clave)  # Valida el formato; lanza ValueError si es inválido.
    return clave


def cifrar_archivo(ruta_original, ruta_destino, ruta_clave, *, rol):
    """Cifra un archivo sin modificar el original ni sobrescribir el destino."""
    # El rol debe proceder de una sesión autenticada, no de una elección libre.
    if not solicitar_acceso(rol, "cifrar"):
        return None

    # La misma clave secreta servirá para cifrar y descifrar.
    cifrador = Fernet(cargar_clave(ruta_clave))
    # Los archivos se leen en bytes: también funciona con archivos binarios.
    contenido = Path(ruta_original).read_bytes()
    contenido_cifrado = cifrador.encrypt(contenido)

    # 'xb' crea un archivo binario nuevo y evita sobrescrituras accidentales.
    with Path(ruta_destino).open("xb") as archivo:
        archivo.write(contenido_cifrado)
    print("Archivo cifrado correctamente.")
    return ruta_destino


def descifrar_archivo(ruta_cifrada, ruta_destino, ruta_clave, *, rol):
    """Descifra si existe autorización y el contenido pasa la verificación."""
    if not solicitar_acceso(rol, "descifrar"):
        return None

    cifrador = Fernet(cargar_clave(ruta_clave))
    contenido = Path(ruta_cifrada).read_bytes()
    try:
        # Fernet comprueba la autenticidad antes de devolver el texto original.
        contenido_original = cifrador.decrypt(contenido)
    except InvalidToken:
        print("Clave incorrecta o archivo alterado.")
        return None

    # Solo se crea el destino tras un descifrado correcto.
    with Path(ruta_destino).open("xb") as archivo:
        archivo.write(contenido_original)
    print("Archivo descifrado correctamente.")
    return ruta_destino
