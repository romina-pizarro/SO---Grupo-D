from threading import Thread

import productor_consumidor as pc
import productor_sin as ps


NUM_PRODUCTORES = 5
NUM_CONSUMIDORES = 5
RONDAS = 20


def ejecutar_con_sincronizacion():

    pc.almacen.clear()
    pc.total_producidos = 0
    pc.total_consumidos = 0

    consumidores = [
        Thread(
            target=pc.cocinero,
            args=(f"Cocinero {i + 1}",)
        )
        for i in range(NUM_CONSUMIDORES)
    ]

    productores = [
        Thread(
            target=pc.proveedor,
            args=(
                f"Proveedor {i + 1}",
                pc.INSUMOS_POR_PRODUCTOR
            )
        )
        for i in range(NUM_PRODUCTORES)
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
        NUM_PRODUCTORES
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


def ejecutar_sin_sincronizacion():

    ps.almacen.clear()
    ps.total_producidos = 0
    ps.total_consumidos = 0
    ps.condiciones_carrera = 0
    ps.produccion_finalizada = False

    consumidores = [
        Thread(
            target=ps.cocinero,
            args=(f"Cocinero {i + 1}",)
        )
        for i in range(NUM_CONSUMIDORES)
    ]

    productores = [
        Thread(
            target=ps.proveedor,
            args=(
                f"Proveedor {i + 1}",
                ps.INSUMOS_POR_PRODUCTOR
            )
        )
        for i in range(NUM_PRODUCTORES)
    ]

    for hilo in consumidores:
        hilo.start()

    for hilo in productores:
        hilo.start()

    for hilo in productores:
        hilo.join()

    ps.finalizar_produccion()

    for hilo in consumidores:
        hilo.join()

    esperado = (
        NUM_PRODUCTORES
        * ps.INSUMOS_POR_PRODUCTOR
    )

    correcto = (
        ps.total_producidos == esperado
        and ps.total_consumidos == esperado
        and len(ps.almacen) == 0
        and ps.condiciones_carrera == 0
    )

    return {
        "producidos": ps.total_producidos,
        "consumidos": ps.total_consumidos,
        "restantes": len(ps.almacen),
        "carreras": ps.condiciones_carrera,
        "correcto": correcto
    }


def main():

    print("=" * 90)
    print("COMPARACION PRODUCTOR-CONSUMIDOR")
    print("=" * 90)

    print(
        f"Productores: {NUM_PRODUCTORES} | "
        f"Consumidores: {NUM_CONSUMIDORES} | "
        f"Rondas: {RONDAS}"
    )

    correctas_con = 0
    correctas_sin = 0
    total_carreras = 0

    for ronda in range(1, RONDAS + 1):

        print("\n" + "=" * 90)
        print(f"RONDA {ronda}")
        print("=" * 90)

        resultado_con = ejecutar_con_sincronizacion()
        resultado_sin = ejecutar_sin_sincronizacion()

        if resultado_con["correcto"]:
            correctas_con += 1

        if resultado_sin["correcto"]:
            correctas_sin += 1

        total_carreras += resultado_sin["carreras"]

        estado_con = (
            "CORRECTO"
            if resultado_con["correcto"]
            else "ERROR"
        )

        if resultado_sin["carreras"] > 0:
            estado_sin = "CONDICION DE CARRERA"

        elif resultado_sin["correcto"]:
            estado_sin = "SIN ERROR VISIBLE"

        else:
            estado_sin = "ERROR"

        print(
            f"{'Version':<24}"
            f"{'Producidos':<12}"
            f"{'Consumidos':<12}"
            f"{'Restantes':<12}"
            f"{'Carreras':<10}"
            f"{'Resultado'}"
        )

        print("-" * 90)

        print(
            f"{'Con sincronizacion':<24}"
            f"{resultado_con['producidos']:<12}"
            f"{resultado_con['consumidos']:<12}"
            f"{resultado_con['restantes']:<12}"
            f"{resultado_con['carreras']:<10}"
            f"{estado_con}"
        )

        print(
            f"{'Sin sincronizacion':<24}"
            f"{resultado_sin['producidos']:<12}"
            f"{resultado_sin['consumidos']:<12}"
            f"{resultado_sin['restantes']:<12}"
            f"{resultado_sin['carreras']:<10}"
            f"{estado_sin}"
        )

    print("\n" + "=" * 90)
    print("RESUMEN FINAL")
    print("=" * 90)

    print(
        f"Con sincronizacion: "
        f"{correctas_con}/{RONDAS} ejecuciones correctas."
    )

    print(
        f"Sin sincronizacion: "
        f"{correctas_sin}/{RONDAS} ejecuciones sin problemas visibles."
    )

    print(
        f"Condiciones de carrera detectadas en las 20 rondas: "
        f"{total_carreras}"
    )


if __name__ == "__main__":
    main()