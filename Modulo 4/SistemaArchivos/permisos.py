archivos = {}

def registrar_archivo():
    print("\n" + "=" * 55)
    print("REGISTRAR ARCHIVO")
    print("=" * 55)

    nombre = input("Ingrese el nombre del archivo: "). strip()

    if nombre == "":
        print("El nombre no puede estar vacio.")
        return

    if nombre in archivos:
        print("El archivo ya esta registrado.")
        return

    archivos[nombre] = {
        "lectura": True,
        "escritura": True,
        "ejecutar": False
    }

    print("\nArchivo registrado correctamente.")
    print("Permisos iniciales:")
    print("Lectura: Permitida")
    print("Escritura: Permitida")
    print("Ejecucion: Denegada")


def consultar_permisos():
    print("\n" + "=" * 55)
    print("CONSULTAR PERMISOS")
    print("=" * 55)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre not in archivos:
        print("El archivo no esta registrado.")
        return

    permisos = archivos[nombre]

    print("\nArchivo:", nombre)
    print("Lectura:", "Permitida" if permisos["lectura"] else "Denegada")
    print("Escritura:", "Permitida" if permisos["escritura"] else "Denegada")
    print("Ejecucion:", "Permitida" if permisos["ejecucion"] else "Denegada")


def modificar_permisos():
    print("\n" + "=" * 50)
    print("MODIFICAR PERMISOS")
    print("=" * 50)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre not in archivos:
        print("El archivo no esta registrado.")
        return

    permisos = archivos[nombre]

    print("\nSeleccione el permiso que desea modificar:")
    print("1. Lectura")
    print("2. Escritura")
    print("3. Ejecucion")

    opcion = input("\nSeleccione una opcion: ")

    if opcion == "1":
        permiso = "lectura"

    elif opcion == "2":
        permiso = "escritura"

    elif opcion == "3":
        permiso = "ejecucion"

    else:
        print("Opcion invalida.")
        return

    print("\n1. Permitir")
    print("2. Denegar")

    estado = input("Seleccione el nuevo estado: ")

    if estado == "1":
        permisos[permiso] = True
        print("Permiso habilitado correctamente.")

    elif estado == "2":
        permisos[permiso] = False
        print("Permiso denegado correctamente.")

    else:
        print("Opcion invalida.")


def verificar_acceso():
    print("\n" + "=" * 50)
    print("VERIFICAR ACCESO A ARCHIVO")
    print("=" * 50)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre not in archivos:
        print("El archivo no esta registrado.")
        return

    print("\nSeleccione la operacion:")
    print("1. Leer archivo")
    print("2. Modificar archivo")
    print("3. Ejecutar archivo")

    opcion = input("\nSeleccione una opcion: ")

    if opcion == "1":
        permiso = "lectura"
        operacion = "leer"

    elif opcion == "2":
        permiso = "escritura"
        operacion = "modificar"

    elif opcion == "3":
        permiso = "ejecucion"
        operacion = "ejecutar"

    else:
        print("Opcion invalida.")
        return

    if archivos[nombre][permiso]:
        print("\nAcceso permitido.")
        print("Se puede", operacion, "el archivo.")
    else:
        print("\nAcceso denegado.")
        print("El archivo no tiene permiso para", operacion + ".")


def gestion_permisos():
    while True:
        print("\n" + "=" * 50)
        print("GESTION DE PERMISOS DE ARCHIVOS")
        print("=" * 50)
        print("1. Registrar archivo")
        print("2. Consultar permisos")
        print("3. Modificar permisos")
        print("4. Verificar acceso")
        print("0. Volver")

        opcion = input("\nSeleccione una opcion: ")

        if opcion == "1":
            registrar_archivo()

        elif opcion == "2":
            consultar_permisos()

        elif opcion == "3":
            modificar_permisos()

        elif opcion == "4":
            verificar_acceso()

        elif opcion == "0":
            break

        else:
            print("Opcion invalida.")


if __name__ == "__main__":
    gestion_permisos()