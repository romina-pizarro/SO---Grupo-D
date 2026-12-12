"""Menú integrado del sistema de archivos del módulo 4."""
from asignacion_contigua import SistemaArchivosContiguo, menu as menu_contigua
from asignacion_enlazada import SistemaArchivosEnlazado, menu as menu_enlazada
from asignacion_indexada import SistemaArchivosIndexado, asignacion_indexada
from permisos import gestion_permisos
from comparar_asignacion import mostrar_comparacion


def menu():
    # Cada método simula un disco independiente. Se conserva el estado al
    # cambiar de submenú durante esta sesión; no se escribe al disco real.
    sistemas = {"1": SistemaArchivosContiguo(), "2": SistemaArchivosEnlazado(),
                "3": SistemaArchivosIndexado()}
    menus = {"1": menu_contigua, "2": menu_enlazada, "3": asignacion_indexada}
    while True:
        print("\n" + "=" * 55)
        print("SISTEMA DE ARCHIVOS")
        print("=" * 55)
        print("1. Asignación contigua")
        print("2. Asignación enlazada")
        print("3. Asignación indexada")
        print("4. Gestión de permisos")
        print("5. Comparar métodos de asignación")
        print("0. Volver")
        opcion = input("Seleccione una opción: ").strip()
        if opcion in menus:
            menus[opcion](sistemas[opcion])
        elif opcion == "4":
            print("Seleccione el disco del archivo: 1. Contigua | 2. Enlazada | 3. Indexada")
            metodo = input("Método: ").strip()
            if metodo in sistemas:
                gestion_permisos(sistemas[metodo])
            else:
                print("Opción inválida.")
        elif opcion == "5":
            mostrar_comparacion()
        elif opcion == "0":
            return
        else:
            print("Opción inválida.")


if __name__ == "__main__":
    menu()
