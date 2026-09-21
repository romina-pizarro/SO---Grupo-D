def ejecutar_prioridad(procesos, prioridades):
    """
    Ejecuta planificación por prioridad no apropiativa.

    Un número menor representa una prioridad mayor.
    """

    tiempo_actual = 0
    procesos_terminados = 0

    while procesos_terminados < len(procesos):

        procesos_disponibles = []

        # Buscamos los procesos que ya llegaron
        for proceso in procesos:
            if (
                proceso.fin == -1
                and proceso.llegada <= tiempo_actual
            ):
                procesos_disponibles.append(proceso)

        # Si todavía no llegó ningún proceso,
        # avanzamos el tiempo
        if not procesos_disponibles:
            tiempo_actual += 1
            continue

        # Buscamos el proceso con mayor prioridad
        proceso_elegido = procesos_disponibles[0]

        for proceso in procesos_disponibles:
            if (
                prioridades[proceso.pid]
                < prioridades[proceso_elegido.pid]
            ):
                proceso_elegido = proceso

        # Ejecutamos el proceso completo
        proceso_elegido.inicio = tiempo_actual

        proceso_elegido.fin = (
            tiempo_actual + proceso_elegido.burst
        )

        tiempo_actual = proceso_elegido.fin
        procesos_terminados += 1

    return procesos