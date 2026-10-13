def ejecutar_fcfs(procesos):

    procesos_ordenados = sorted(procesos, key = lambda proceso: proceso.llegada)
    tiempo_actual = 0

    for proceso in procesos_ordenados:
        if (tiempo_actual < proceso.llegada) :
            tiempo_actual = proceso.llegada

        proceso.inicio = tiempo_actual
        proceso.fin = tiempo_actual + proceso.burst
        tiempo_actual = proceso.fin

    return procesos