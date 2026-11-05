import threading
import time
from collections import deque

DURACION = 3.25
PERIODO = 0.5


def simular_sondeo(mostrar=True):
    pendientes = deque()  # Registro de datos del controlador simulado.
    registro = threading.Lock()
    memoria, eventos = [], []
    consultas = 0
    inicio = time.perf_counter()

    def dispositivo():
        for numero in range(1, 7):
            # Plazos 0.5, 1.0, ..., 3.0 s: seis datos antes de 3.25 s.
            time.sleep(max(0, inicio + numero * PERIODO - time.perf_counter()))
            with registro:
                pendientes.append(numero * 10)

    hilo = threading.Thread(target=dispositivo)
    hilo.start()
    if mostrar:
        print("SONDEO: la CPU consulta si el dispositivo tiene datos.")

    while len(memoria) < 6:
        consultas += 1
        with registro:
            dato = pendientes.popleft() if pendientes else None
        if dato is not None:
            memoria.append(dato)  # La CPU copia el dato.
            instante = time.perf_counter() - inicio
            eventos.append(instante)
            if mostrar:
                print(f"[{instante:.2f} s] CPU detecta listo y copia: {dato}")
        # Espera activa: no realiza otro trabajo útil.

    hilo.join()
    resultado = {
        "mecanismo": "Sondeo", "tiempo_es": eventos[-1],
        "consultas": consultas, "interrupciones": 0,
        "trabajo_util": 0, "datos": memoria, "eventos": eventos,
    }
    if mostrar:
        print(f"Datos: {memoria}")
        print(f"Consultas: {consultas} | Avisos: 0 | Trabajo útil: 0")
    return resultado


if __name__ == "__main__":
    simular_sondeo()
