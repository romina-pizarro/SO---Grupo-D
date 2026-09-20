class Proceso :
    def __init__(self, pid, llegada, burst):
        self.pid = pid
        self.llegada = llegada
        self.burst = burst

        self.inicio = -1
        self.fin = -1
        self.espera = 0
        self.respuesta = 0