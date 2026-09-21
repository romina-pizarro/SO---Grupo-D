def calcular_metricas(procesos):
    """
    Calcula el tiempo de espera y el tiempo de respuesta.
    """

    for proceso in procesos:

        # Tiempo desde que llega hasta que comienza
        proceso.respuesta = (
            proceso.inicio - proceso.llegada
        )

        # Tiempo total que permaneció esperando
        proceso.espera = (
            proceso.fin
            - proceso.llegada
            - proceso.burst
        )

    return procesos


def promedio_espera(procesos):
    return sum(
        proceso.espera for proceso in procesos
    ) / len(procesos)


def promedio_respuesta(procesos):
    return sum(
        proceso.respuesta for proceso in procesos
    ) / len(procesos)