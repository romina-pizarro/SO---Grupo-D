import math
import threading
import time


def validar(duracion, periodo):
    if not all(math.isfinite(x) and x > 0 for x in (duracion, periodo)):
        raise ValueError("Duracion y periodo deben ser positivos y finitos.")
    # Se incluyen los avisos anteriores al final de la ventana.
    return [k * periodo for k in range(1, math.ceil(duracion / periodo))
            if k * periodo < duracion]


def simular_interrupciones(duracion=3.25, periodo=0.5, mostrar=True):
    instantes = validar(duracion, periodo)
    cpu = threading.Lock()  # Exclusión entre trabajo e ISR simulada.
    contexto = {"bloques": 0, "suma": 0}
    memoria = []
    eventos = []
    contextos = []
    inicio = time.perf_counter()

    def isr(dato):
        # Se ejecuta desde el hilo del dispositivo, entre bloques de trabajo.
        # El candado impide que el trabajo útil y la ISR usen la CPU simulada
        # a la vez. Esto NO es una interrupción real del procesador.
        with cpu:
            guardado = contexto.copy()  # Guardar el contexto del programa.
            instante = time.perf_counter() - inicio
            if mostrar:
                print(f"[{instante:.2f} s] IRQ: pausar y guardar contexto.")
            memoria.append(dato)  # La CPU simulada copia el dato en la ISR.
            eventos.append(instante)
            contexto.update(guardado)  # Restaurar el contexto del programa.
            contextos.append(guardado)
            if mostrar:
                print(f"  ISR copia {dato}. Contexto restaurado; reanudar.")

    def dispositivo():
        for numero, instante in enumerate(instantes, start=1):
            time.sleep(max(0, inicio + instante - time.perf_counter()))
            isr(numero * 10)  # El dispositivo inicia el aviso.

    hilo = threading.Thread(target=dispositivo)
    hilo.start()
    if mostrar:
        print("INTERRUPCIONES: CPU realizando calculos...")
    # Solo consulta el reloj para limitar su trabajo
    while time.perf_counter() - inicio < duracion:
        with cpu:
            contexto["suma"] += sum(n * n for n in range(1000))
            contexto["bloques"] += 1
        time.sleep(0)  # Cede ejecución para que el hilo del aviso pueda atenderse.

    hilo.join()  # Espera bloqueante si quedan avisos retrasados por el SO.
    resultado = {
        "mecanismo": "Interrupciones",
        "tiempo_es": eventos[-1] if eventos else 0.0,
        "consultas": 0, "interrupciones": len(eventos),
        "trabajo_util": contexto["bloques"], "datos": memoria,
        "eventos": eventos, "avisos_programados": instantes,
        "resultado_calculo": contexto["suma"], "contextos": contextos,
    }
    if mostrar:
        print(f"Datos: {memoria}")
        print(f"Avisos atendidos: {len(eventos)}; tiempos: {[round(t, 2) for t in eventos]}")
        print(f"Consultas: 0 | Trabajo util: {contexto['bloques']} bloques")
        print(f"Resultado del calculo: {contexto['suma']}")
    return resultado


if __name__ == "__main__":
    simular_interrupciones()
