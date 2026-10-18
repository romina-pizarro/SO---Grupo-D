from reemplazo_fifo import reemplazo_fifo
from reemplazo_lru import reemplazo_lru
from reemplazo_optimo import reemplazo_optimo


CADENA_A = [
    2, 3, 2, 1, 5, 2, 4, 5,
    3, 2, 5, 2, 6, 1, 3, 6
]

CADENA_B = [
    1, 2, 3, 4, 1, 2,
    5, 1, 2, 3, 4, 5
]


def obtener_fallos(resultado):

    if isinstance(resultado, int):
        return resultado

    if isinstance(resultado, dict):
        return resultado["fallos"]

    raise ValueError("Resultado no válido")


def tasa_aciertos(referencias, fallos):

    aciertos = len(referencias) - fallos

    return (
        aciertos / len(referencias)
    ) * 100


def comparar_cadena(nombre, referencias):

    print(f"\n=== CADENA {nombre} ===")

    print("-" * 60)

    print(
        f"{'Algoritmo':<12}"
        f"{'Marcos':<10}"
        f"{'Fallos':<10}"
        f"{'Aciertos':<10}"
        f"{'Tasa':<10}"
    )

    print("-" * 60)

    algoritmos = [
        ("FIFO", reemplazo_fifo),
        ("LRU", reemplazo_lru),
        ("Óptimo", reemplazo_optimo)
    ]

    for marcos in [3, 4]:

        for nombre_algoritmo, algoritmo in algoritmos:

            resultado = algoritmo(
                referencias,
                marcos
            )

            fallos = obtener_fallos(
                resultado
            )

            aciertos = (
                len(referencias)
                - fallos
            )

            tasa = tasa_aciertos(
                referencias,
                fallos
            )

            print(
                f"{nombre_algoritmo:<12}"
                f"{marcos:<10}"
                f"{fallos:<10}"
                f"{aciertos:<10}"
                f"{tasa:.2f}%"
            )

        print("-" * 60)


def analizar_belady():

    resultado_3 = reemplazo_fifo(
        CADENA_B,
        3
    )

    resultado_4 = reemplazo_fifo(
        CADENA_B,
        4
    )

    fifo_3 = obtener_fallos(
        resultado_3
    )

    fifo_4 = obtener_fallos(
        resultado_4
    )

    print("\n=== ANOMALÍA DE BELADY ===")

    print(
        f"FIFO con 3 marcos: {fifo_3} fallos"
    )

    print(
        f"FIFO con 4 marcos: {fifo_4} fallos"
    )

    if fifo_4 > fifo_3:
        print(
            "Se presenta anomalía de Belady."
        )
    else:
        print(
            "No se presenta anomalía de Belady."
        )


def main():

    comparar_cadena(
        "A",
        CADENA_A
    )

    comparar_cadena(
        "B",
        CADENA_B
    )

    analizar_belady()


if __name__ == "__main__":
    main()