"""Servidor TCP concurrente que atiende múltiples nodos del sistema distribuido."""

import socket
import threading

# Compatible con ejecución directa desde Modulo6 e importación desde Main.py.
if __package__:
    from .comunicacion import enviar_mensaje, recibir_mensaje
else:
    from comunicacion import enviar_mensaje, recibir_mensaje

HOST = "127.0.0.1"
PUERTO = 5000
MAX_CONEXIONES_PENDIENTES = 10
TIMEOUT_ACEPTACION = 1.0


class ServidorTCP:
    """Servidor TCP concurrente basado en hilos para intercambio de mensajes JSON."""

    def __init__(self, host=HOST, puerto=PUERTO, registrar_evento=print):
        self.host = host
        self.puerto = puerto
        self._registrar_evento = registrar_evento
        self._socket_servidor = None
        self._activo = False
        self._lock = threading.Lock()
        self._conexiones_activas = {}
        self._hilos_clientes = []
        self._solicitudes_atendidas = 0

    @property
    def activo(self):
        """Indica si el servidor está escuchando conexiones."""
        return self._activo

    @property
    def puerto_actual(self):
        """Devuelve el puerto asignado al socket del servidor."""
        if self._socket_servidor is None:
            return self.puerto
        return self._socket_servidor.getsockname()[1]

    def _log(self, mensaje):
        """Imprime eventos del servidor de forma segura entre hilos."""
        if self._registrar_evento is None:
            return
        with self._lock:
            self._registrar_evento(mensaje)

    def iniciar(self):
        """Abre el socket TCP y lo deja listo para aceptar clientes."""
        if self._activo:
            return
        servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            servidor.bind((self.host, self.puerto))
            servidor.listen(MAX_CONEXIONES_PENDIENTES)
            servidor.settimeout(TIMEOUT_ACEPTACION)
        except OSError:
            servidor.close()
            raise

        self._socket_servidor = servidor
        self._activo = True
        self._log(
            f"Servidor TCP escuchando en {self.host}:{self.puerto_actual} "
            "(Ctrl+C para detener)."
        )

    def atender_conexiones(self):
        """Bucle principal que acepta clientes y asigna un hilo a cada uno."""
        if not self._activo or self._socket_servidor is None:
            raise RuntimeError("El servidor debe iniciarse antes de aceptar conexiones.")

        while self._activo:
            try:
                conexion, direccion = self._socket_servidor.accept()
            except TimeoutError:
                continue
            except OSError:
                break

            hilo = threading.Thread(
                target=self._atender_cliente,
                args=(conexion, direccion),
                daemon=True,
            )
            with self._lock:
                self._hilos_clientes = [h for h in self._hilos_clientes if h.is_alive()]
                self._hilos_clientes.append(hilo)
            hilo.start()

    def _atender_cliente(self, conexion, direccion):
        """Atiende en un hilo independiente las solicitudes de un cliente conectado."""
        etiqueta = f"{direccion[0]}:{direccion[1]}"
        with self._lock:
            self._conexiones_activas[conexion] = etiqueta
            total_clientes = len(self._conexiones_activas)

        self._log(f"[+] Cliente conectado desde {etiqueta} (activos: {total_clientes}).")

        try:
            with conexion, conexion.makefile("r", encoding="utf-8") as flujo:
                while self._activo:
                    try:
                        solicitud = recibir_mensaje(flujo)
                    except ValueError as error:
                        self._log(f"[!] Solicitud inválida de {etiqueta}: {error}")
                        respuesta_error = {
                            "estado": "error",
                            "respuesta": f"Solicitud inválida: {error}",
                        }
                        try:
                            enviar_mensaje(conexion, respuesta_error)
                        except OSError:
                            pass
                        break

                    if solicitud is None:
                        break

                    respuesta = self.procesar_solicitud(solicitud, direccion)
                    enviar_mensaje(conexion, respuesta)
        except (ConnectionResetError, BrokenPipeError, TimeoutError, OSError):
            pass
        finally:
            with self._lock:
                nodo_conocido = self._conexiones_activas.pop(conexion, etiqueta)
                restantes = len(self._conexiones_activas)
            self._log(
                f"[-] Cliente desconectado: {nodo_conocido} (activos: {restantes})."
            )

    def procesar_solicitud(self, solicitud, direccion):
        """Procesa una solicitud recibida y construye la respuesta en formato dict."""
        if not isinstance(solicitud, dict):
            return {
                "estado": "error",
                "respuesta": "La solicitud debe ser un objeto JSON.",
            }

        etiqueta_defecto = f"{direccion[0]}:{direccion[1]}"
        nodo = str(solicitud.get("nodo", "")).strip() or etiqueta_defecto
        operacion = str(solicitud.get("operacion", "")).strip().lower()

        if not operacion:
            return {
                "estado": "error",
                "nodo": nodo,
                "respuesta": "Falta el campo 'operacion' en la solicitud.",
            }

        with self._lock:
            self._solicitudes_atendidas += 1
            total_solicitudes = self._solicitudes_atendidas
            clientes_conectados = len(self._conexiones_activas)

        if operacion == "mensaje":
            if "contenido" not in solicitud:
                return {
                    "estado": "error",
                    "operacion": operacion,
                    "nodo": nodo,
                    "respuesta": "Falta el campo 'contenido' para la operación 'mensaje'.",
                }
            contenido = str(solicitud.get("contenido", ""))
            self._log(f"[{nodo}] {contenido}")
            texto_respuesta = (
                f"Mensaje vacío recibido de '{nodo}'."
                if not contenido.strip()
                else f"Servidor recibió de '{nodo}': {contenido}"
            )
            return {
                "estado": "ok",
                "operacion": operacion,
                "nodo": nodo,
                "respuesta": texto_respuesta,
            }

        if operacion == "ping":
            self._log(f"[{nodo}] ping")
            return {
                "estado": "ok",
                "operacion": operacion,
                "nodo": nodo,
                "respuesta": "pong",
            }

        if operacion == "estado":
            self._log(f"[{nodo}] consulta de estado")
            return {
                "estado": "ok",
                "operacion": operacion,
                "nodo": nodo,
                "clientes_conectados": clientes_conectados,
                "solicitudes_atendidas": total_solicitudes,
                "respuesta": (
                    f"Clientes conectados: {clientes_conectados} | "
                    f"Solicitudes atendidas: {total_solicitudes}"
                ),
            }

        return {
            "estado": "error",
            "operacion": operacion,
            "nodo": nodo,
            "respuesta": f"Operación no soportada: {operacion}",
        }

    def obtener_estadisticas(self):
        """Devuelve métricas actuales del servidor de forma segura entre hilos."""
        with self._lock:
            return {
                "activo": self._activo,
                "clientes_conectados": len(self._conexiones_activas),
                "solicitudes_atendidas": self._solicitudes_atendidas,
            }

    def detener(self):
        """Detiene el servidor y cierra de forma ordenada los sockets abiertos."""
        self._activo = False
        if self._socket_servidor is not None:
            try:
                self._socket_servidor.close()
            except OSError:
                pass
            self._socket_servidor = None

        with self._lock:
            conexiones = list(self._conexiones_activas.keys())
            hilos = list(self._hilos_clientes)

        for conexion in conexiones:
            try:
                conexion.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                conexion.close()
            except OSError:
                pass

        for hilo in hilos:
            hilo.join(timeout=1.0)


def ejecutar_servidor(host=HOST, puerto=PUERTO):
    """Inicia el servidor TCP interactivo en consola."""
    print("\n" + "=" * 55)
    print("MÓDULO 6 - SERVIDOR TCP (SISTEMA DISTRIBUIDO)")
    print("=" * 55)

    servidor = ServidorTCP(host=host, puerto=puerto)
    try:
        servidor.iniciar()
        servidor.atender_conexiones()
    except KeyboardInterrupt:
        print("\nInterrupción recibida. Cerrando servidor...")
    except OSError as error:
        print(f"No se pudo iniciar el servidor en {host}:{puerto}: {error}")
    finally:
        servidor.detener()
        print("Servidor TCP detenido.")


if __name__ == "__main__":
    ejecutar_servidor()
