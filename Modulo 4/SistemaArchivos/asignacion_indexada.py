TOTAL_BLOQUES = 10

# Cada posición representa un bloque del disco
disco = [None] * TOTAL_BLOQUES

# Almacena la información de los archivos creados
archivos = {}

def crea_archivo():
    print("\n" + "=" * 55)
    print("CREAR ARCHIVO - ASIGNACIÓN INDEXADA")
    print("=" * 55)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre == "":
        print("El nombre del archivo no puede estar vacio.")
        return

    if nombre in archivos:
        print("Ya existe un archivo con ese nombre.")
        return

    try: 
        cantidad = int(input("Canntidad de bloques de datos necesarios: "))
    except ValueError:
        print("Ingrese una cantidad numérica válida.")
        return

    if cantidad <= 0:
        print("La cantidad de bloques debe ser mayor que cero.")
        return

    bloques_libres = []

    for i in range(TOTAL_BLOQUES):
        if disco[i] is None:
            bloques_libres.append(i)

    # Se necesita un bloque adicional para el indice
    if len(bloques_libres) < cantidad + 1:
        print("\nNo hay espacio suficiente en el disco.")
        print("Se necesitan", cantidad + 1, "bloques en total.")
        print("Bloques desponibles: ", len(bloques_libres))
        return

    # Reservar el primer bloque libre para el indice
    bloques_indice = bloques_libres[0]

    # Reservar los bloques restantes para los datos
    bloques_datos = bloques_libres[1 : cantidad + 1]

    # Registrar el bloque indice y sus direcciones
    disco[bloques_indice] = {
        "tipo" : "indice",
        "archivo" : nombre,
        "bloques" : bloques_datos
    }

    # Marcar los bloques de datos como ocupados
    for bloque in bloques_datos:
        disco[bloque] = {
            "tipo" : "datos",
            "archivo": nombre
        }

    # Guardar la información del archivo
    archivos[nombre] = {
        "indice": bloques_indice,
        "datos": bloques_datos
    }

    print("\nArchivo creado correctamente.")
    print("Bloque indice: ", bloques_indice)
    print("Bloques de datos: ", bloques_datos)


def consultar_archivos():
    print("\n" + "=" * 55)
    print("cONSULTAR ARCHIVOS")
    print("=" * 55)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre not in archivos:
        print("El archivo no existe.")
        return

    datos = archivos[nombre]

    print("\nNombre del archivo: ", nombre)
    print("Bloque índice: ", datos["indice"])
    print("Bloques de datos:", datos["datos"])
    print("Total de bloques utilizados:"), len(datos["datos"] + 1)


def mostrar_disco():
    print("\n" + "=" * 55)
    print("ESTADO DE DISCO")
    print("=" * 55)

    for i in range(TOTAL_BLOQUES):
        if disco[i] is None:
            print("Bloque ", i,": LIBRE")

        elif disco[i]["tipo"] == "indice":
            print("Bloque ", i, ": INDICE -", disco[i]["archivo"], "| Direcciones: ", disco[i]["bloques"])

        else:
            print("Bloque ", i, ": DATOS - ", disco[i]["archivos"])

        ocupados = TOTAL_BLOQUES - disco.count(None)

        print("\nTotal de bloques: ", TOTAL_BLOQUES)
        print("Bloques ocupados: ", ocupados)
        print("Bloques libres: ", disco.count(None))


def eliminar_archivo():
    print("\n" + "="  * 55)
    print("ELIMINAR ARCHIVO")
    print("=" * 55)

    nombre = input("Ingrese el nombre del archivo: ").strip()

    if nombre not in archivos: 
        print ("El archivo no existe.")
        return

    datos = archivos[nombre]

    # Liberar el bloque indice
    disco[datos["indice"]] = None

    # Liberar los bloques de datos
    for bloque in datos["datos"]:
        disco[bloque] = None

    del archivos[nombre]

    print("Archivo eliminado correctamente.")
    print("Sus bloques han sido liberados.")


def asignacion_indexada():
    while True:
        print("\n" + "=" * 55)
        print("ASIGNACION INDEXADA DE ARCHIVOS")
        print("=" * 55)
        print("1. Crear archivo")
        print("2. Consultar archivo")
        print("3. Mostrar estado del disco")
        print("4. Eliminar archivo")
        print("0. Volver")

        opcion = input("\nSeleccione una opción: ")

        if opcion == "1":
            crea_archivo()

        elif opcion == "2":
            consultar_archivos()

        elif opcion == "3":
            mostrar_disco()

        elif opcion == "4":
            eliminar_archivo()

        elif opcion == "0":
            break

        else: 
            print("Opción inválida.")


if __name__ == "_main_":
    asignacion_indexada()