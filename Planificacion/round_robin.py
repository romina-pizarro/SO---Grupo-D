#Este algoritmo se llama asi porque reparte como un torta de pastel en parte, round robin trabaja con un quantum,
#el cual es la cantidad maxima de tiempo que un proceso puede utilizar la CPU en cada turno

def ejecutar_round_robin(procesos, quantum):

 # Guardamos la ráfaga restante de cada proceso
    tiempo_restante = {}

    for proceso in procesos:
        tiempo_restante[proceso.pid] = proceso.burst
        proceso.inicio = -1
        proceso.fin = -1

    # Ordenamos los procesos según su tiempo de llegada
    procesos = sorted(
        procesos,
        key=lambda proceso: proceso.llegada
    )

    cola_listos = []
    tiempo_actual = 0
    indice_proceso = 0

    while indice_proceso < len(procesos) or cola_listos:

        # Agregamos a la cola los procesos que ya llegaron
        while (
            indice_proceso < len(procesos)
            and procesos[indice_proceso].llegada <= tiempo_actual
        ):
            cola_listos.append(procesos[indice_proceso])
            indice_proceso += 1

        # Si no hay procesos listos, avanzamos hasta
        # la llegada del siguiente proceso
        if not cola_listos:
            tiempo_actual = procesos[indice_proceso].llegada
            continue

        # Sacamos el primer proceso de la cola
        proceso = cola_listos.pop(0)

        # Guardamos la primera vez que el proceso utiliza CPU
        if proceso.inicio == -1:
            proceso.inicio = tiempo_actual

        # Calculamos cuánto tiempo va a ejecutarse
        tiempo_ejecucion = min(
            quantum,
            tiempo_restante[proceso.pid]
        )

        # Restamos el tiempo ejecutado
        tiempo_restante[proceso.pid] -= tiempo_ejecucion

        # Avanzamos el reloj
        tiempo_actual += tiempo_ejecucion

        # Agregamos los procesos que llegaron durante la ejecución
        while (
            indice_proceso < len(procesos)
            and procesos[indice_proceso].llegada <= tiempo_actual
        ):
            cola_listos.append(procesos[indice_proceso])
            indice_proceso += 1

        # Si todavía le falta tiempo de CPU,
        # vuelve al final de la cola
        if tiempo_restante[proceso.pid] > 0:
            cola_listos.append(proceso)

        # Si terminó, guardamos su tiempo de finalización
        else:
            proceso.fin = tiempo_actual

    return procesos
