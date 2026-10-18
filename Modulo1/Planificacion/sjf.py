def ejecutar_sjf(procesos):

    tiempo_actual = 0
    procesos_terminados = 0

    while (procesos_terminados < len(procesos)) :
        proceso_elegido = None

        for proceso in procesos:
            if (proceso.fin == -1 and proceso.llegada <= tiempo_actual) :
                if (proceso_elegido == None) :
                    proceso_elegido = proceso
                elif (proceso.burst < proceso_elegido.burst) :
                    proceso_elegido = proceso

        if (proceso_elegido == None) :
            tiempo_actual = tiempo_actual + 1

        else :
            proceso_elegido.inicio = tiempo_actual
            proceso_elegido.fin = tiempo_actual + proceso_elegido.burst
            tiempo_actual = proceso_elegido.fin
            procesos_terminados = procesos_terminados + 1

    return procesos