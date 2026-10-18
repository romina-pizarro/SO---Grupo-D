from asignacion_contigua import asignacion_contigua, liberar_memoria
from fragmentacion import analizar_fragmentacion, fragmentacion_interna
from paginacion import Paginacion


def main():

    print("\n=== COMPARACIÓN DE GESTIÓN DE MEMORIA ===")

    # =====================================================
    # 1. ASIGNACIÓN CONTIGUA
    # =====================================================

    procesos = [
        ("P1", 20),
        ("P2", 30),
        ("P3", 20)
    ]

    resultado_contigua = asignacion_contigua(
        100,
        procesos
    )

    # =====================================================
    # 2. FRAGMENTACIÓN EXTERNA
    # =====================================================

    # Liberamos P2 para generar huecos libres
    liberar_memoria(
        resultado_contigua["bloques"],
        "P2"
    )

    resultado_externa = analizar_fragmentacion(
        resultado_contigua["bloques"],
        45
    )

    # =====================================================
    # 3. FRAGMENTACIÓN INTERNA
    # =====================================================

    resultado_interna = fragmentacion_interna(
        [20, 30],
        [18, 25]
    )

    # =====================================================
    # 4. PAGINACIÓN Y TABLA DE PÁGINAS
    # =====================================================

    memoria = Paginacion(
        tamano_pagina=100,
        cantidad_paginas=5,
        cantidad_marcos=3
    )

    direcciones = [
        15,
        125,
        230,
        140,
        325
    ]

    for direccion in direcciones:

        pagina, desplazamiento, fisica = memoria.acceder(
            direccion
        )

        if fisica is None:
            memoria.tabla.asignar(
                pagina,
                0
            )

    # =====================================================
    # TABLA COMPARATIVA
    # =====================================================

    print("\n" + "-" * 95)

    print(
        f"{'TEMA':<28}"
        f"{'RESULTADO':<38}"
        f"{'VALOR':<20}"
    )

    print("-" * 95)

    print(
        f"{'Asignación contigua':<28}"
        f"{'Memoria ocupada':<38}"
        f"{resultado_contigua['memoria_ocupada']:<20}"
    )

    print(
        f"{'Asignación contigua':<28}"
        f"{'Memoria libre inicial':<38}"
        f"{resultado_contigua['memoria_libre']:<20}"
    )

    print(
        f"{'Fragmentación externa':<28}"
        f"{'Memoria libre total':<38}"
        f"{resultado_externa['memoria_libre']:<20}"
    )

    print(
        f"{'Fragmentación externa':<28}"
        f"{'Mayor bloque libre':<38}"
        f"{resultado_externa['mayor_bloque_libre']:<20}"
    )

    print(
        f"{'Fragmentación externa':<28}"
        f"{'Fragmentación externa':<38}"
        f"{resultado_externa['fragmentacion_externa']:<20}"
    )

    print(
        f"{'Fragmentación externa':<28}"
        f"{'¿Puede asignarse proceso de 45?':<38}"
        f"{str(resultado_externa['puede_asignarse']):<20}"
    )

    print(
        f"{'Fragmentación interna':<28}"
        f"{'Espacio desperdiciado':<38}"
        f"{resultado_interna:<20}"
    )

    print(
        f"{'Tabla de páginas':<28}"
        f"{'Cantidad de páginas':<38}"
        f"{len(memoria.tabla.marcos):<20}"
    )

    print(
        f"{'Tabla de páginas':<28}"
        f"{'Cantidad de marcos':<38}"
        f"{memoria.tabla.cantidad_marcos:<20}"
    )

    print(
        f"{'Paginación':<28}"
        f"{'Accesos realizados':<38}"
        f"{memoria.accesos:<20}"
    )

    print(
        f"{'Paginación':<28}"
        f"{'Fallos de página':<38}"
        f"{memoria.fallos:<20}"
    )

    print("-" * 95)

    # =====================================================
    # MOSTRAR TABLA DE PÁGINAS FINAL
    # =====================================================

    print("\n=== TABLA DE PÁGINAS FINAL ===")

    memoria.tabla.mostrar()


if __name__ == "__main__":
    main()