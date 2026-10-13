from threading import get_ident
from time import sleep
from utilidades import hora_actual

CAPACIDAD = 5
INSUMOS_POR_PRODUCTOR = 10

almacen = []

total_producidos = 0
total_consumidos = 0
condiciones_carrera = 0

produccion_finalizada = False


def proveedor(nombre, cantidad_insumos):
    global total_producidos

    for i in range(cantidad_insumos):

        while len(almacen) >= CAPACIDAD:
            sleep(0.01)

        insumo = (nombre, i + 1)

        print(
            f"[{hora_actual()}] "
            f"[Hilo: {get_ident()}] "
            f"{nombre} intenta producir."
        )

        almacen.append(insumo)
        total_producidos += 1

        print(
            f"[{hora_actual()}] "
            f"{nombre} produjo el insumo {i + 1}."
        )

        print(f"Almacen: {almacen}")

        sleep(0.02)

    print(f"{nombre} termino de producir.")


def cocinero(nombre):
    global total_consumidos
    global condiciones_carrera

    while True:

        if len(almacen) > 0:

            # Pausa intencional para aumentar
            # la posibilidad de una condicion de carrera
            sleep(0.05)

            try:
                insumo = almacen.pop(0)

                total_consumidos += 1

                print(
                    f"[{hora_actual()}] "
                    f"[Hilo: {get_ident()}] "
                    f"{nombre} consumio el insumo "
                    f"{insumo[1]} de {insumo[0]}."
                )

                print(f"Almacen: {almacen}")

            except IndexError:
                condiciones_carrera += 1

                print(
                    f"[{hora_actual()}] "
                    f"CONDICION DE CARRERA: "
                    f"{nombre} intento consumir, "
                    f"pero otro hilo retiro el insumo primero."
                )

        elif produccion_finalizada:
            break

        sleep(0.01)

    print(f"{nombre} termino de consumir.")


def finalizar_produccion():
    global produccion_finalizada
    produccion_finalizada = True