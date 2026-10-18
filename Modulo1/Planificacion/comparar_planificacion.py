from proceso import Proceso
from fcfs import ejecutar_fcfs
from sjf import ejecutar_sjf
from round_robin import ejecutar_round_robin
from prioridad import ejecutar_prioridad
from metricas import calcular_metricas, promedio_espera, promedio_respuesta


def crear_procesos():
    """
    Todos los algoritmos reciben exactamente
    el mismo conjunto de procesos.
    """
    return [
        Proceso("P1", 0, 8),
        Proceso("P2", 1, 4),
        Proceso("P3", 2, 2),
        Proceso("P4", 3, 5),
    ]


def ejecutar_fcfs_comparacion():
    procesos = crear_procesos()

    resultado = ejecutar_fcfs(procesos)
    calcular_metricas(resultado)

    return {
        "algoritmo": "FCFS",
        "espera": promedio_espera(resultado),
        "respuesta": promedio_respuesta(resultado),
    }


def ejecutar_sjf_comparacion():
    procesos = crear_procesos()

    resultado = ejecutar_sjf(procesos)
    calcular_metricas(resultado)

    return {
        "algoritmo": "SJF",
        "espera": promedio_espera(resultado),
        "respuesta": promedio_respuesta(resultado),
    }


def ejecutar_rr_comparacion():
    procesos = crear_procesos()

    resultado = ejecutar_round_robin(
        procesos,
        quantum=2
    )

    calcular_metricas(resultado)

    return {
        "algoritmo": "Round Robin",
        "espera": promedio_espera(resultado),
        "respuesta": promedio_respuesta(resultado),
    }


def ejecutar_prioridad_comparacion():
    procesos = crear_procesos()

    prioridades = {
        "P1": 3,
        "P2": 1,
        "P3": 4,
        "P4": 2,
    }

    resultado = ejecutar_prioridad(
        procesos,
        prioridades
    )

    calcular_metricas(resultado)

    return {
        "algoritmo": "Prioridad",
        "espera": promedio_espera(resultado),
        "respuesta": promedio_respuesta(resultado),
    }


def main():

    resultados = [
        ejecutar_fcfs_comparacion(),
        ejecutar_sjf_comparacion(),
        ejecutar_rr_comparacion(),
        ejecutar_prioridad_comparacion(),
    ]

    print("=" * 65)
    print("COMPARACION DE ALGORITMOS DE PLANIFICACION")
    print("=" * 65)

    print(
        f"{'Algoritmo':<20}"
        f"{'Espera promedio':<20}"
        f"{'Respuesta promedio':<20}"
    )

    print("-" * 65)

    for r in resultados:
        print(
            f"{r['algoritmo']:<20}"
            f"{r['espera']:<20.2f}"
            f"{r['respuesta']:<20.2f}"
        )


if __name__ == "__main__":
    main()