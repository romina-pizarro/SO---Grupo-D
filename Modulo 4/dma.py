import time
import threading

def controlador_dma(bloques, tiempo_transferencia):
    """Simula el controlador DMA transfiriendo datos a la memoria de forma independiente."""
    print("\n[DMA] Controlador DMA asume el control del bus de datos...")
    print("[DMA] Iniciando transferencia de datos hacia la memoria...")
    
    for i in range(1, bloques + 1):
        time.sleep(tiempo_transferencia)
        print(f"[DMA] Bloque {i}/{bloques} transferido a memoria exitosamente.")
        
    print("[DMA] Interrupción generada: Transferencia completada. Avisando a la CPU.\n")

def simular_dma():
    """Simula el proceso de la CPU delegando la transferencia al DMA."""
    print("--- INICIANDO SIMULACIÓN DE DMA ---")
    bloques_a_transferir = 5
    tiempo_por_bloque = 1.0

    print("[CPU] Configurando el controlador DMA para la transferencia...")
    print(f"[CPU] Parámetros configurados: Dirección de origen, destino y total de bloques ({bloques_a_transferir}).")
    print("[CPU] Delegando la operación de E/S al DMA...")
    hilo_dma = threading.Thread(target=controlador_dma, args=(bloques_a_transferir, tiempo_por_bloque))
    hilo_dma.start()
    for i in range(3):
        print("[CPU] Libre: Ejecutando otras instrucciones de usuario o del sistema...")
        time.sleep(1.5)
    hilo_dma.join()
    print("[CPU] Interrupción recibida. Retomando la ejecución de los datos ya transferidos.")
    print("--- FIN DE LA SIMULACIÓN ---")
if __name__ == "__main__":
    simular_dma()
