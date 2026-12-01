import os
import subprocess
import sys
import threading
from pathlib import Path

from Modulo5.autenticacion import (GestorAutenticacion, menu_autenticacion)
from Modulo5.control_acceso import solicitar_acceso
from Modulo5.cifrado import ( generar_clave, cifrar_archivo, descifrar_archivo)
from Modulo5.control_acceso import PERMISOS, solicitar_acceso
from Modulo6.servidor import ServidorTCP
from Modulo6.cliente import ejecutar_cliente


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


def modulo5():

    gestor = GestorAutenticacion()

    while True:
        print("\n" + "=" * 55)
        print("MÓDULO 5 - SEGURIDAD Y PROTECCIÓN")
        print("=" * 55)

        sesion = gestor.obtener_sesion_actual()

        if sesion is not None:
            print(f"Usuario: {sesion['usuario']}")
            print(f"Rol: {sesion['rol']}")
        else:
            print("Sin sesión activa")

        print("\n1. Autenticación de usuarios")
        print("2. Control de acceso")
        print("3. Cifrar archivo")
        print("4. Descifrar archivo")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":

            menu_autenticacion(gestor)

        elif opcion in ("2", "3", "4"):

            rol = gestor.obtener_rol_actual()

            if rol is None:
                print("Primero debe iniciar sesión.")
                continue

            try:
                
                if opcion == "2":

                    print("\n=== CONTROL DE ACCESO ===")
                    print(f"Usuario: {sesion['usuario']}")
                    print(f"Rol: {rol}")

                    operaciones = [
                        "consultar",
                        "cifrar",
                        "descifrar",
                        "eliminar",
                        "gestionar_usuarios"
                    ]

                    print("\nOperaciones disponibles:")

                    for i, operacion in enumerate(operaciones, 1):
                        print(f"{i}. {operacion}")

                    print("0. Volver")

                    seleccion = input("\nSeleccione una operación: ").strip()

                    if seleccion == "0":
                        continue

                    if (seleccion.isdigit() and 1 <= int(seleccion) <= len(operaciones)):

                        operacion = operaciones[int(seleccion) - 1]

                        print(f"\nOperación solicitada: {operacion}")
                        solicitar_acceso(rol, operacion)

                    else:
                        print("Opción inválida.")

                
                elif opcion == "3":

                    print("\n=== CIFRADO DE ARCHIVOS ===")

                    ruta_original = input("Ruta del archivo original: ").strip()

                    ruta_destino = input("Ruta del archivo cifrado: ").strip()

                    ruta_clave = input("Ruta de la clave: ").strip()

                    cifrar_archivo(
                        ruta_original, ruta_destino, ruta_clave, rol=rol)

                elif opcion == "4":

                    print("\n=== DESCIFRADO DE ARCHIVOS ===")

                    ruta_cifrada = input("Ruta del archivo cifrado: ").strip()

                    ruta_destino = input("Ruta del archivo recuperado: ").strip()

                    ruta_clave = input("Ruta de la clave: ").strip()

                    descifrar_archivo(ruta_cifrada, ruta_destino, ruta_clave, rol=rol)
                
            except Exception as error:
                print(f"Error: {error}")

        elif opcion == "0":
            gestor.cerrar_sesion()
            break

        else:
            print("Opción inválida.")



def modulo6():

    servidor = None
    hilo_servidor = None

    try:

        while True:

            activo = servidor is not None and servidor.activo

            print("\n" + "=" * 55)
            print("MÓDULO 6 - SISTEMAS DISTRIBUIDOS")
            print("=" * 55)

            if activo:
                print("Estado del servidor: ACTIVO")
            else:
                print("Estado del servidor: INACTIVO")

            print("\n1. Iniciar servidor TCP")
            print("2. Iniciar cliente TCP")
            print("3. Consultar estadísticas del servidor")
            print("4. Detener servidor TCP")
            print("0. Volver")

            opcion = input("\nSeleccione una opción: ")

            if opcion == "1":

                if activo:
                    print("El servidor ya está activo.")
                    continue

                try:

                    servidor = ServidorTCP(registrar_evento=None)

                    servidor.iniciar()

                    hilo_servidor = threading.Thread(target=servidor.atender_conexiones, daemon=True)

                    hilo_servidor.start()

                    print("Servidor iniciado correctamente.")
                    print(f"Dirección IP: {servidor.host}")
                    print(f"Puerto: {servidor.puerto_actual}")

                except OSError as error:

                    servidor = None
                    print(f"Error al iniciar el servidor: {error}")

            elif opcion == "2":

                if not activo:
                    print("Primero debe iniciar el servidor.")
                    continue

                print("\n=== CLIENTE TCP ===")

                ejecutar_cliente(host=servidor.host, puerto=servidor.puerto_actual)

            elif opcion == "3":

                if not activo:
                    print("El servidor no está activo.")
                    continue

                estadisticas = servidor.obtener_estadisticas()

                print("\n=== ESTADÍSTICAS DEL SERVIDOR ===")
                print("Estado: ACTIVO")

                print("Clientes conectados:", estadisticas["clientes_conectados"])

                print("Solicitudes atendidas:", estadisticas["solicitudes_atendidas"])

            elif opcion == "4":

                if not activo:
                    print("El servidor no está activo.")
                    continue

                servidor.detener()

                if hilo_servidor is not None:
                    hilo_servidor.join(timeout=2)

                servidor = None
                hilo_servidor = None

                print("Servidor detenido correctamente.")

            elif opcion == "0":
                break

            else:
                print("Opción inválida.")

    except KeyboardInterrupt:
        print("\nRegresando al menú principal.")

    finally:

        if servidor is not None:
            servidor.detener()

        if hilo_servidor is not None:
            hilo_servidor.join(timeout=2)

def main():
    while True:
        print("\n" + "=" * 55)
        print("       SIMULADOR DE SISTEMAS OPERATIVOS")
        print("=" * 55)
        print("1. Módulo 1 - Procesos, hilos y planificación")
        print("2. Módulo 2 - Sincronización")
        print("3. Módulo 3 - Gestión de memoria")
        print("4. Módulo 4 - Entrada/Salida y archivos")
        print("5. Módulo 5 - Seguridad")
        print("6. Módulo 6 - Sistemas distribuidos")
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

        elif opcion == "5":
            modulo5()

        elif opcion == "6":
            modulo6()

        elif opcion == "0":
            print("\nPrograma finalizado.")
            break

        else:
            print("Opción inválida.")


if __name__ == "__main__":
    main()
