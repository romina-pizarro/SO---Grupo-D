from threading import Lock, Semaphore, get_ident
from time import sleep
from utilidades import hora_actual

CAPACIDAD = 5
INSUMOS_POR_PRODUCTOR = 10

almacen = []
mutex = Lock()
vacios = Semaphore(CAPACIDAD)
llenos = Semaphore(0)

total_producidos = 0
total_consumidos = 0


def proveedor(nombre, cantidad_insumos):
    global total_producidos
    for i in range(cantidad_insumos):
        insumo = (nombre, i + 1)
        print(f"[{hora_actual()}] [Hilo: {get_ident()}] {nombre} espera un espacio libre.")
        vacios.acquire()
        with mutex:
            almacen.append(insumo)
            total_producidos += 1
            print(f"[{hora_actual()}] {nombre} produjo el insumo {i + 1}.")
            print(f"Almacen: {almacen}")
        llenos.release()
        sleep(0.1)
    print(f"{nombre} termino de producir.")


def cocinero(nombre):
    global total_consumidos
    while True:
        print(f"[{hora_actual()}] [Hilo: {get_ident()}] {nombre} espera un insumo.")
        llenos.acquire()
        with mutex:
            insumo = almacen.pop(0)
            if insumo is not None:
                total_consumidos += 1
                print(f"[{hora_actual()}] {nombre} consumio el insumo {insumo[1]} de {insumo[0]}.")
                print(f"Almacen: {almacen}")
        vacios.release()
        if insumo is None:
            print(f"{nombre} termino de consumir.")
            break
        sleep(0.2)


def finalizar_consumidor():
    vacios.acquire()
    with mutex:
        almacen.append(None)
    llenos.release()
