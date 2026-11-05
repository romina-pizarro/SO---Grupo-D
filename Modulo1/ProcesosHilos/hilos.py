import threading
import time


def tarea(nombre, duracion):
    time.sleep(duracion)
    print(f"{nombre} completada")


def ejecutar_secuencial():
    tareas = ["cortar", "freír", "emplatar"]

    print("\nEJECUCIÓN SECUENCIAL")

    inicio = time.time()

    for t in tareas:
        tarea(t, 2)

    tiempo = time.time() - inicio

    return tiempo


def ejecutar_concurrente():
    tareas = ["cortar", "freír", "emplatar"]

    print("\nEJECUCIÓN CONCURRENTE")

    inicio = time.time()

    hilos = [
        threading.Thread(
            target=tarea,
            args=(t, 2)
        )
        for t in tareas
    ]

    for h in hilos:
        h.start()

    for h in hilos:
        h.join()

    tiempo = time.time() - inicio

    return tiempo