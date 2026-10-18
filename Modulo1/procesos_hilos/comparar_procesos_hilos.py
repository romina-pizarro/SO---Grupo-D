import subprocess
import os

from hilos import ejecutar_secuencial, ejecutar_concurrente


BASE = os.path.dirname(
    os.path.abspath(__file__)
)

def ejecutar_procesos():
    print("\n=== EJECUCIÓN DE PROCESOS ===\n")

    subprocess.run([
        "wsl",
        "./simulador_procesos"
    ])

def mostrar_comparacion_procesos_hilos():

    print("\n=== COMPARACIÓN PROCESOS VS HILOS ===")

    print("-" * 80)

    print(
        f"{'Característica':<25}"
        f"{'Procesos':<27}"
        f"{'Hilos':<27}"
    )

    print("-" * 80)

    datos = [
        ("Creación", "fork()", "threading.Thread()"),
        ("Ejecución", "exec()", "start()"),
        ("Espera", "wait()", "join()"),
        ("Identificador", "PID", "Hilo"),
        ("Memoria", "Independiente", "Compartida"),
        ("Concurrencia", "Sí", "Sí")
    ]

    for caracteristica, proceso, hilo in datos:
        print(
            f"{caracteristica:<25}"
            f"{proceso:<27}"
            f"{hilo:<27}"
        )

    print("-" * 80)


def mostrar_comparacion_tiempos(
    tiempo_secuencial,
    tiempo_concurrente
):

    mejora = (
        tiempo_secuencial
        / tiempo_concurrente
    )

    print("\n=== COMPARACIÓN DE TIEMPOS ===")

    print("-" * 55)

    print(
        f"{'Ejecución':<25}"
        f"{'Tiempo':<20}"
    )

    print("-" * 55)

    print(
        f"{'Secuencial':<25}"
        f"{tiempo_secuencial:.2f} s"
    )

    print(
        f"{'Concurrente (hilos)':<25}"
        f"{tiempo_concurrente:.2f} s"
    )

    print("-" * 55)

    print(
        f"Mejora aproximada: "
        f"{mejora:.2f} veces"
    )


def main():

    # 1. Ejecutar procesos
    ejecutar_procesos()

    # 2. Ejecutar tareas secuenciales
    tiempo_secuencial = ejecutar_secuencial()

    # 3. Ejecutar tareas con hilos
    tiempo_concurrente = ejecutar_concurrente()

    # 4. Comparación conceptual
    mostrar_comparacion_procesos_hilos()

    # 5. Comparación de tiempos
    mostrar_comparacion_tiempos(
        tiempo_secuencial,
        tiempo_concurrente
    )


if __name__ == "__main__":
    main()