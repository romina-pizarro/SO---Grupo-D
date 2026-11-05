import threading
import time

DURACION = 3.25
PERIODO = 0.5


def simular_interrupciones(mostrar=True):
    cpu = threading.Lock()  # ISR y trabajo no usan la CPU simulada a la vez.
    contexto = {"bloques": 0, "suma": 0}
    memoria, eventos = [], []
    inicio = time.perf_counter()

    def isr(dato):
        # La ISR corre en el hilo del dispositivo, no es una IRQ real.
        with cpu:
            guardado = contexto.copy()  # Representa guardar el contexto.
            instante = time.perf_counter() - inicio
            memoria.append(dato)       # La CPU simulada copia el dato.
            eventos.append(instante)
            contexto.update(guardado)  # Representa restaurar el contexto.
            if mostrar:
                print(f"[{instante:.2f} s] Dispositivo avisó; CPU recibió el dato {dato}")

    def dispositivo():
        for numero in range(1, 7):
            time.sleep(max(0, inicio + numero * PERIODO - time.perf_counter()))
            isr(numero * 10)  # El dispositivo inicia el aviso.

    hilo = threading.Thread(target=dispositivo)
    hilo.start()
    if mostrar:
        print("INTERRUPCIONES: la CPU calcula mientras espera avisos.")

    while time.perf_counter() - inicio < DURACION:
        with cpu:
            contexto["suma"] += sum(n * n for n in range(1000))
            contexto["bloques"] += 1
        time.sleep(0)  # Permite que el hilo del dispositivo atienda el aviso.

    hilo.join()
    resultado = {
        "mecanismo": "Interrupciones", "tiempo_es": eventos[-1],
        "consultas": 0, "interrupciones": len(eventos),
        "trabajo_util": contexto["bloques"], "datos": memoria,
        "eventos": eventos, "resultado_calculo": contexto["suma"],
    }
    if mostrar:
        print(f"Datos: {memoria}")
        print(f"Avisos: {len(eventos)} | Consultas al dispositivo: 0 | "
              f"Trabajo útil: {contexto['bloques']} bloques")
    return resultado


if __name__ == "__main__":
    simular_interrupciones()
