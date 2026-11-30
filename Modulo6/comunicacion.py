import json

# Límite de caracteres por mensaje 
MAX_MENSAJE = 16384

def enviar_mensaje(conexion, mensaje):
    """Serializa un diccionario y envía todos sus bytes por el socket TCP."""
    if not isinstance(mensaje, dict):
        raise ValueError("El mensaje debe ser un diccionario.")
    datos = json.dumps(mensaje, ensure_ascii=False, allow_nan=False) + "\n"
    if len(datos) > MAX_MENSAJE:
        raise ValueError("Mensaje demasiado largo.")
    # TCP es un flujo: el salto de línea identifica el final del mensaje.
    conexion.sendall(datos.encode("utf-8"))


def recibir_mensaje(flujo):
    """Lee una línea completa; devuelve None si el otro extremo se desconecta."""
    datos = flujo.readline(MAX_MENSAJE + 1)
    if not datos:
        return None
    if len(datos) > MAX_MENSAJE or not datos.endswith("\n"):
        raise ValueError("Mensaje demasiado largo o incompleto.")
    mensaje = json.loads(datos)
    if not isinstance(mensaje, dict):
        raise ValueError("Se esperaba un objeto JSON.")
    return mensaje
