def analizar_fragmentacion(bloques, solicitud=None):
    # Buscamos los espacios libres
    libres = [
        b["tamano"] for b in bloques
        if b["pid"] is None
    ]

    total_libre = sum(libres)
    mayor_hueco = max(libres, default=0)

    # Fragmentación externa
    externa = total_libre - mayor_hueco

    resultado = {
        "memoria_libre": total_libre,
        "mayor_bloque_libre": mayor_hueco,
        "fragmentacion_externa": externa,
        "fragmentacion_interna": 0
    }

    if solicitud is not None:
        resultado["puede_asignarse"] = ( mayor_hueco >= solicitud)

        resultado["bloqueada_por_fragmentacion_externa"] = (total_libre >= solicitud > mayor_hueco)

    return resultado


def fragmentacion_interna(particiones, procesos):
    total = 0

    for i in range(len(particiones)):
        espacio = particiones[i] - procesos[i]

        if espacio < 0:
            raise ValueError("El proceso no cabe")

        total += espacio

    return total


def mostrar_fragmentacion(resultado):
    print("\n--- FRAGMENTACIÓN ---")
    print("Memoria libre:", resultado["memoria_libre"])
    print("Mayor bloque libre:", resultado["mayor_bloque_libre"])
    print("Fragmentación externa:", resultado["fragmentacion_externa"])

    if "puede_asignarse" in resultado:
        print("¿Puede asignarse?", resultado["puede_asignarse"])


if __name__ == "__main__":
    from Modulo3.GestionMemoria.asignacion_contigua import (asignacion_contigua, liberar_memoria)

    resultado = asignacion_contigua(100, [("P1", 20), ("P2", 30), ("P3", 20)])

    # Liberamos P2 para crear dos huecos libres
    liberar_memoria(resultado["bloques"], "P2")

    analisis = analizar_fragmentacion(resultado["bloques"], 45)

    mostrar_fragmentacion(analisis)

    interna = fragmentacion_interna([20, 30], [18, 25])

    print("Fragmentación interna:", interna)
