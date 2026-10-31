def ejecutar_buffering():
    print("\n<==== Simulación de Buffering ====>\n")

    capacidad = int(input("Ingrese la capacidad del buffer: "))

    # Lista que representa al buffer
    buffer = []
    producidos = 0
    consumidos = 0

    while True:
        print("\n=== Menu ===")
        print("1. Agregar dato al buffer")
        print("2. Procesar dato al buffer")
        print("3. Mostrar estado del buffer")
        print("4. Mostrar resumen")
        print("0. Salir")

        opcion = int(input("Seleccione una opcion: "))

        match opcion:
            case 1:
                if len(buffer) < capacidad :
                    dato = input("Ingrese el dato: ")
                    buffer.append(dato)
                    producidos += 1

                    print("Dato almacenado correctamente")
                    print("Buffer actual: ", buffer)
                else: 
                    print("El buffer esta lleno.")
                    print("El productor debe esperar...")
            case 2:
                if len(buffer) > 0 :
                    dato = buffer.pop(0)
                    consumidos += 1

                    print("Dato procesado: ", dato)
                    print("Buffer actual: ", buffer)
                else:
                    print("El buffer esta vacio")
                    print("El consumidor debe esperar...")
            case 3:
                print("\n=== Estado del Buffer ===")
                print("Capacidad maxima: ", capacidad)
                print("Espacios ocupados: ", len(buffer))
                print("Espacios libres: ", capacidad - len(buffer))
                print("Datos almacenados: ", buffer)
            case 4:
                print("\n=== Resumen ===")
                print("Datos producidos: ", producidos)
                print("Datos consumidos: ", consumidos)
                print("Datos pendientes: ", len(buffer))
            case 0:
                print("Saliendo de la simulacion...")
                break

            case _:
                print("Opción inválida")

if __name__ == "__main__":
    ejecutar_buffering()