"""Modelo didáctico de tiempos; todas las duraciones se expresan en ms.

Las demostraciones originales no reciben tamaños en bytes ni devuelven tiempos
de servicio de CPU. Estas estimaciones complementan esas demostraciones; no son
mediciones del consumo de CPU del intérprete de Python.
"""

from dataclasses import dataclass
from math import ceil, isfinite


def mostrar_tabla(encabezados, filas, columnas_numericas=()):
    """Imprime una tabla con bordes y anchos ajustados al contenido."""
    filas = [[str(valor) for valor in fila] for fila in filas]
    anchos = [
        max(len(titulo), max((len(fila[i]) for fila in filas), default=0))
        for i, titulo in enumerate(encabezados)
    ]
    borde = "+" + "+".join("-" * (ancho + 2) for ancho in anchos) + "+"

    def imprimir_fila(fila, numericas=()):
        celdas = [
            valor.rjust(anchos[i]) if i in numericas else valor.ljust(anchos[i])
            for i, valor in enumerate(fila)
        ]
        print("| " + " | ".join(celdas) + " |")

    print(borde)
    imprimir_fila(encabezados)
    print(borde)
    for fila in filas:
        imprimir_fila(fila, columnas_numericas)
        print(borde)


def validar_positivo(nombre, valor):
    if not isfinite(valor) or valor <= 0:
        raise ValueError(f"{nombre} debe ser un número positivo y finito.")


def validar_entero_positivo(nombre, valor):
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise ValueError(f"{nombre} debe ser un entero positivo.")


@dataclass(frozen=True)
class ParametrosES:
    """Supuestos configurables, independientes de los retardos de las demos."""

    tiempo_byte_ms: float = 0.01
    copia_byte_ms: float = 0.001
    atencion_interrupcion_ms: float = 0.002
    configuracion_dma_ms: float = 0.05
    bytes_por_interrupcion: int = 1

    def __post_init__(self):
        for nombre in (
            "tiempo_byte_ms", "copia_byte_ms",
            "atencion_interrupcion_ms", "configuracion_dma_ms",
        ):
            validar_positivo(nombre, getattr(self, nombre))
        validar_entero_positivo(
            "bytes_por_interrupcion", self.bytes_por_interrupcion
        )


def comparar_mecanismos(n_bytes, parametros=None):
    """Estima CPU dedicada a E/S y duración de una transferencia.

    Modelo sin solapamiento entre transferencia y servicio de CPU:
    - Sondeo: CPU ocupada durante toda la espera y la copia.
    - Interrupciones: CPU copia N bytes y atiende cada aviso.
    - DMA: CPU configura el controlador y atiende un aviso final.
    El trabajo útil que ejecutan las demos durante la espera no se cuenta
    como CPU dedicada a E/S.
    """
    validar_entero_positivo("n_bytes", n_bytes)
    parametros = parametros if parametros is not None else ParametrosES()
    transferencia = n_bytes * parametros.tiempo_byte_ms
    copia = n_bytes * parametros.copia_byte_ms
    avisos = ceil(n_bytes / parametros.bytes_por_interrupcion)
    cpu_interrupciones = copia + avisos * parametros.atencion_interrupcion_ms
    cpu_dma = (
        parametros.configuracion_dma_ms + parametros.atencion_interrupcion_ms
    )

    resultados = []
    for mecanismo, cpu, total in (
        ("Sondeo/Votación", transferencia + copia, transferencia + copia),
        ("Interrupciones", cpu_interrupciones, transferencia + cpu_interrupciones),
        ("DMA", cpu_dma, transferencia + cpu_dma),
    ):
        resultados.append({
            "mecanismo": mecanismo,
            "n_bytes": n_bytes,
            "tiempo_cpu_ms": cpu,
            "tiempo_total_ms": total,
            "porcentaje_cpu": 100 * cpu / total,
        })
    return resultados


def comparar_buffering(bloques, lectura_ms, proceso_ms):
    """Tiempos para bloques iguales, con dos búferes y etapas independientes.

    Sin búfer: cada lectura termina antes del proceso y del siguiente bloque.
    Doble búfer: se lee el siguiente bloque mientras se procesa el anterior;
    se incluyen la primera lectura y el procesamiento del último bloque.
    No se modela costo adicional de coordinación.
    """
    validar_entero_positivo("bloques", bloques)
    validar_positivo("lectura_ms", lectura_ms)
    validar_positivo("proceso_ms", proceso_ms)
    return {
        "bloques": bloques,
        "lectura_ms": lectura_ms,
        "proceso_ms": proceso_ms,
        "sin_buffer_ms": bloques * (lectura_ms + proceso_ms),
        "doble_buffer_ms": (
            lectura_ms + proceso_ms + (bloques - 1) * max(lectura_ms, proceso_ms)
        ),
    }
