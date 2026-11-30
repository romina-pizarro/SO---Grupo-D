"""Cliente TCP interactivo que representa un nodo del sistema distribuido."""
import socket
# Compatible con ejecución directa e importación desde Main.py.
if __package__:
    from .comunicacion import enviar_mensaje, recibir_mensaje
else:
    from comunicacion import enviar_mensaje, recibir_mensaje

HOST = "127.0.0.1"  # Servidor en el mismo equipo (loopback).
PUERTO = 5000       # Debe coincidir con el puerto del servidor.
TIEMPO_ESPERA = 5   # Segundos para conectar o esperar una respuesta.


def ejecutar_cliente(host=HOST, puerto=PUERTO):
    """Conecta un nodo al servidor y permite enviar varias solicitudes."""
    try:
        nombre_nodo = input("Ingrese el nombre del nodo: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nCliente finalizado.")
        return
    if not nombre_nodo:
        print("El nombre del nodo no puede estar vacío.")
        return

    try:
        # El bloque with cierra automáticamente la conexión al terminar.
        with socket.create_connection((host, puerto), timeout=TIEMPO_ESPERA) as cliente:
            print("Conexión establecida con el servidor.")
            # Un único flujo de lectura conserva los bytes pendientes entre mensajes.
            with cliente.makefile("r", encoding="utf-8") as flujo:
                while True:
                    texto = input("Mensaje (0 para salir): ")
                    if texto == "0":
                        break
                    mensaje = {
                        "nodo": nombre_nodo,
                        "operacion": "mensaje",
                        "contenido": texto,
                    }
                    enviar_mensaje(cliente, mensaje)
                    respuesta = recibir_mensaje(flujo)
                    if respuesta is None:
                        print("El servidor cerró la conexión.")
                        break
                    print("Respuesta:", respuesta.get("respuesta", respuesta))
    except ConnectionRefusedError:
        print("No se pudo conectar. Inicie primero el servidor.")
    except TimeoutError:
        print("Se agotó el tiempo de espera de la conexión o respuesta.")
    except (OSError, ValueError) as error:
        print("Error de comunicación:", error)
    except (KeyboardInterrupt, EOFError):
        print("\nCliente finalizado.")


if __name__ == "__main__":
    ejecutar_cliente()
