from threading import Thread
import productor_consumidor as pc


def ejecutar_simulacion(num_productores=2, num_consumidores=2):

    pc.almacen.clear()
    pc.total_producidos = 0
    pc.total_consumidos = 0

    consumidores = [
        Thread(
            target=pc.cocinero,
            args=(f"Cocinero {i + 1}",)
        )
        for i in range(num_consumidores)
    ]

    productores = [
        Thread(
            target=pc.proveedor,
            args=(
                f"Proveedor {i + 1}",
                pc.INSUMOS_POR_PRODUCTOR
            )
        )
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

    esperado = (
        num_productores
        * pc.INSUMOS_POR_PRODUCTOR
    )

    correcto = (
        pc.total_producidos == esperado
        and pc.total_consumidos == esperado
        and len(pc.almacen) == 0
    )

    return {
        "producidos": pc.total_producidos,
        "consumidos": pc.total_consumidos,
        "restantes": len(pc.almacen),
        "carreras": 0,
        "correcto": correcto
    }


def main():
    print("=" * 50)
    print("   SIMULADOR PRODUCTOR-CONSUMIDOR")
    print("=" * 50)

    resultado = ejecutar_simulacion(2, 2)

    print("\n" + "=" * 50)
    print("   RESULTADOS DE LA SIMULACION")
    print("=" * 50)
    print(f"Total producido: {resultado['producidos']}")
    print(f"Total consumido: {resultado['consumidos']}")
    print(f"Elementos restantes: {resultado['restantes']}")

    if resultado["correcto"]:
        print("Resultado: simulacion finalizada correctamente.")
    else:
        print("Resultado: se debe revisar la ejecucion.")


if __name__ == "__main__":
    main()