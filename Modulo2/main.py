from threading import Thread
import productor_consumidor as pc
from utilidades import pedir_entero


def main():
    print("=" * 50)
    print("   SIMULADOR PRODUCTOR-CONSUMIDOR")
    print("=" * 50)

    num_productores = pedir_entero("Ingrese la cantidad de productores: ")
    num_consumidores = pedir_entero("Ingrese la cantidad de consumidores: ")

    pc.total_producidos = 0
    pc.total_consumidos = 0

    print("\nConfiguracion de la simulacion")
    print(f"Capacidad del almacen: {pc.CAPACIDAD}")
    print(f"Productores: {num_productores}")
    print(f"Consumidores: {num_consumidores}")
    print(f"Insumos por productor: {pc.INSUMOS_POR_PRODUCTOR}")
    print(f"Total esperado de insumos: {num_productores * pc.INSUMOS_POR_PRODUCTOR}")
    print("-" * 50)

    consumidores = [
        Thread(target=pc.cocinero, args=(f"Cocinero {i + 1}",))
        for i in range(num_consumidores)
    ]

    productores = [
        Thread(target=pc.proveedor, args=(f"Proveedor {i + 1}", pc.INSUMOS_POR_PRODUCTOR))
        for i in range(num_productores)
    ]

    for hilo in consumidores:
        hilo.start()
    for hilo in productores:
        hilo.start()

    for hilo in productores:
        hilo.join()

    for _ in consumidores:
        pc.finalizar_consumidor()

    for hilo in consumidores:
        hilo.join()

    print("\n" + "=" * 50)
    print("   RESULTADOS DE LA SIMULACION")
    print("=" * 50)
    print(f"Total producido: {pc.total_producidos}")
    print(f"Total consumido: {pc.total_consumidos}")
    print(f"Elementos restantes: {len(pc.almacen)}")
    print(f"Capacidad maxima: {pc.CAPACIDAD}")

    if pc.total_producidos == pc.total_consumidos and len(pc.almacen) == 0:
        print("Resultado: simulacion finalizada correctamente.")
    else:
        print("Resultado: se debe revisar la ejecucion.")


if __name__ == "__main__":
    main()
