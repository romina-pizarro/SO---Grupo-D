"""Compara tiempos estimados y permite ejecutar las demos sin modificarlas."""

import sys

from buffering import ejecutar_buffering
from dma import simular_dma
from interrupciones import simular_interrupciones
from sondeo import simular_sondeo
from utilidades import (
    ParametrosES, comparar_buffering, comparar_mecanismos,
)


def mostrar_comparacion_es():
    """Presenta los tiempos estimados de CPU en ms para ambos tamaños."""
    parametros = ParametrosES()
    resultados_4096 = comparar_mecanismos(4096, parametros)
    resultados_65536 = {
        resultado["mecanismo"]: resultado
        for resultado in comparar_mecanismos(65536, parametros)
    }

    print("=" * 69)
    print("COMPARACIÓN DE MÉTODOS DE ENTRADA/SALIDA")
    print("=" * 69)
    print()
    print(f"{'Método':<16}{'CPU N=4096':<14}{'% CPU':<11}"
          f"{'CPU N=65536':<15}{'% CPU'}")
    print("-" * 69)
    for resultado in resultados_4096:
        otro = resultados_65536[resultado["mecanismo"]]
        metodo = (
            "Sondeo" if resultado["mecanismo"] == "Sondeo/Votación"
            else resultado["mecanismo"]
        )
        cpu_4096 = f"{resultado['tiempo_cpu_ms']:.3f} ms"
        cpu_65536 = f"{otro['tiempo_cpu_ms']:.3f} ms"
        print(f"{metodo:<16}{cpu_4096:<14}"
              f"{resultado['porcentaje_cpu']:<11.3f}"
              f"{cpu_65536:<15}{otro['porcentaje_cpu']:.3f}")
    print("=" * 69)


def mostrar_comparacion_buffering():
    """Presenta los tiempos estimados para diez bloques iguales, en ms."""
    bloques = 10
    print()
    print("=" * 60)
    print("COMPARACIÓN DE BUFFERING")
    print("=" * 60)
    print()
    print(f"{'Escenario':<32}{'Sin búfer':<14}{'Doble búfer'}")
    print("-" * 60)
    for lectura_ms, proceso_ms in ((12, 5), (5, 12)):
        resultado = comparar_buffering(bloques, lectura_ms, proceso_ms)
        escenario = f"Lectura {lectura_ms} ms / proceso {proceso_ms} ms"
        sin_buffer = f"{resultado['sin_buffer_ms']:.3f} ms"
        doble_buffer = f"{resultado['doble_buffer_ms']:.3f} ms"
        print(f"{escenario:<32}{sin_buffer:<14}{doble_buffer}")
    print("=" * 60)


def ejecutar_demostraciones():
    """Respeta las firmas originales, incluida la demo interactiva de búfer."""
    print("\n=== DEMOSTRACIONES ORIGINALES ===")
    print("Sondeo e Interrupciones usan seis datos; DMA usa cinco bloques.")
    print("Estos ejemplos no reciben N ni proporcionan las métricas de la tabla.")
    simular_sondeo(mostrar=True)
    simular_interrupciones(mostrar=True)
    simular_dma()
    ejecutar_buffering()


def main():
    mostrar_comparacion_es()
    mostrar_comparacion_buffering()
    if "--demostraciones" in sys.argv[1:]:
        ejecutar_demostraciones()


if __name__ == "__main__":
    main()
