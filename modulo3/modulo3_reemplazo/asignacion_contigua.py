def asignacion_contigua(capacidad, procesos):
    if capacidad <= 0:
        raise ValueError("La memoria debe ser positiva")

    # Al inicio toda la memoria está libre
    bloques = [{"inicio": 0, "tamano": capacidad, "pid": None}]

    historial = []

    for pid, tamano in procesos:
        asignado = False

        if tamano <= 0:
            raise ValueError("Tamaño de proceso no válido")

        for i, bloque in enumerate(bloques):
            if bloque["pid"] is None and bloque["tamano"] >= tamano:
                inicio = bloque["inicio"]
                sobrante = bloque["tamano"] - tamano

                bloques[i] = {"inicio": inicio, "tamano": tamano, "pid": pid}

                if sobrante > 0:
                    bloques.insert(i + 1, {"inicio": inicio + tamano, "tamano": sobrante, "pid": None})

                asignado = True
                break

        historial.append({"pid": pid, "tamano": tamano, "asignado": asignado})

    libre = sum(b["tamano"] for b in bloques if b["pid"] is None)

    return {
        "capacidad": capacidad,
        "bloques": bloques,
        "memoria_libre": libre,
        "memoria_ocupada": capacidad - libre,
        "historial": historial
    }


def liberar_memoria(bloques, pid):
    for bloque in bloques:
        if bloque["pid"] == pid:
            bloque["pid"] = None
            break
    else:
        return False

    # Unir espacios libres consecutivos
    i = 0
    while i < len(bloques) - 1:
        if bloques[i]["pid"] is None and bloques[i + 1]["pid"] is None:
            bloques[i]["tamano"] += bloques[i + 1]["tamano"]
            bloques.pop(i + 1)
        else:
            i += 1

    return True


def mostrar_asignacion(resultado):
    print("\n--- ASIGNACIÓN CONTIGUA ---")

    for bloque in resultado["bloques"]:
        nombre = bloque["pid"] or "LIBRE"
        print(f"{nombre}: {bloque['tamano']} unidades")

    print("Memoria libre:", resultado["memoria_libre"])
    print("Memoria ocupada:", resultado["memoria_ocupada"])


if __name__ == "__main__":
    procesos = [("P1", 20), ("P2", 30), ("P3", 20)]

    resultado = asignacion_contigua(100, procesos)
    mostrar_asignacion(resultado)
