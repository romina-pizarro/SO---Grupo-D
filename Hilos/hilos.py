import threading
import time


def tarea(nombre, duracion):
    print(f"{nombre} ha iniciado")

    for i in range(duracion):
        print(f"{nombre}: ejecutando {i + 1}/{duracion}")
        time.sleep(1)

    print(f"{nombre} ha terminado")


datos_hilos = [
    ("Hilo 1", 3),
    ("Hilo 2", 2),
    ("Hilo 3", 4)
]

hilos = []

print("=== SIMULADOR DE HILOS ===")

# Crear e iniciar los hilos
for nombre, duracion in datos_hilos:
    hilo = threading.Thread(
        target=tarea,
        args=(nombre, duracion)
    )

    hilos.append(hilo)
    hilo.start()

# Esperar a que todos terminen
for hilo in hilos:
    hilo.join()

print("Todos los hilos han terminado")