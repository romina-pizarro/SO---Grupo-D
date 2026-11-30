import os
import subprocess
import sys


BASE = os.path.dirname(os.path.abspath(__file__))


def ejecutar(carpeta, archivo):
    ruta = os.path.join(BASE, carpeta)

    subprocess.run(
        [sys.executable, archivo],
        cwd=ruta
    )


def modulo1():
    while True:
        print("\n" + "=" * 55)
        print("MÓDULO 1 - PROCESOS, HILOS Y PLANIFICACIÓN")
        print("=" * 55)
        print("1. Procesos e hilos")
        print("2. Planificación")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            ejecutar(
                "Modulo1/ProcesosHilos",
                "comparar_procesos_hilos.py"
            )

        elif opcion == "2":
            ejecutar(
                "Modulo1/Planificacion",
                "comparar_planificacion.py"
            )

        elif opcion == "0":
            break

        else:
            print("Opción inválida.")


def modulo2():
    while True:
        print("\n" + "=" * 55)
        print("MÓDULO 2 - SINCRONIZACIÓN")
        print("=" * 55)
        print("1. Productor-Consumidor")
        print("2. Comparar sincronización")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            ejecutar(
                "Modulo2",
                "simulacion_sincronizacion.py"
            )

        elif opcion == "2":
            ejecutar(
                "Modulo2",
                "comparar_sincronizacion.py"
            )

        elif opcion == "0":
            break

        else:
            print("Opción inválida.")


def modulo3():
    while True:
        print("\n" + "=" * 55)
        print("MÓDULO 3 - GESTIÓN DE MEMORIA")
        print("=" * 55)
        print("1. Gestión de memoria")
        print("2. Reemplazo de páginas")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            ejecutar(
                "Modulo3/GestionMemoria",
                "comparar_gestion.py"
            )

        elif opcion == "2":
            ejecutar(
                "Modulo3/ReemplazoMemoria",
                "comparar_reemplazo.py"
            )

        elif opcion == "0":
            break

        else:
            print("Opción inválida.")

def sistema_archivo():
    while True:
        print("\n" + "=" * 55)
        print("SISTEMA DE ARCHIVOS")
        print("=" * 55)
        print("1. Asignación contigua")
        print("2. Asignación enlazada")
        print("3. Asignación indexada")
        print("4. Gestión de permisos")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            print("Asignación contigua: pendiente de implementación")

        elif opcion == "2":
            print("Asingnación enlazada: pendiente de implementación")

        elif opcion == "3":
            ejecutar(
                "Modulo 4/SistemaArchivos",
                "asignacion_indexada.py"
            )

        elif opcion == "4":
            print("Gestión de permisos: pendiente de implementación")

        elif opcion == "0":
            break

        else: 
            print("Opción inválida.")

def modulo4():
    while True:
        print("\n" + "=" * 55)
        print("MÓDULO 4 - ENTRADA/SALIDA Y ARCHIVOS")
        print("=" * 55)
        print("1. Entrada/Salida")
        print("2. Sistema de archivos")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            ejecutar(
                "Modulo 4/EntradaSalida",
                "comparar_es.py"
            )

        elif opcion == "2":
            sistema_archivo()

        elif opcion == "0":
            break

        else:
            print("Opción inválida.")


def main():
    while True:
        print("\n" + "=" * 55)
        print("       SIMULADOR DE SISTEMAS OPERATIVOS")
        print("=" * 55)
        print("1. Módulo 1 - Procesos, hilos y planificación")
        print("2. Módulo 2 - Sincronización")
        print("3. Módulo 3 - Gestión de memoria")
        print("4. Módulo 4 - Entrada/Salida y archivos")
        print("0. Salir")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            modulo1()

        elif opcion == "2":
            modulo2()

        elif opcion == "3":
            modulo3()

        elif opcion == "4":
            modulo4()

        elif opcion == "0":
            print("\nPrograma finalizado.")
            break

        else:
            print("Opción inválida.")


if __name__ == "__main__":
    main()
