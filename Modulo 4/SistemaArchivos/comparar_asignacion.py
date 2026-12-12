"""Compara los métodos con idéntica ocupación inicial del disco."""
from asignacion_contigua import SistemaArchivosContiguo
from asignacion_enlazada import SistemaArchivosEnlazado
from asignacion_indexada import SistemaArchivosIndexado

METODOS = (("Contigua", SistemaArchivosContiguo),
           ("Enlazada", SistemaArchivosEnlazado),
           ("Indexada", SistemaArchivosIndexado))


def comparar(total, ocupados, cantidad):
    if type(total) is not int or total <= 0 or type(cantidad) is not int or cantidad <= 0:
        raise ValueError("Capacidad y solicitud deben ser enteros positivos.")
    ocupados = set(ocupados)
    if any(type(i) is not int or not 0 <= i < total for i in ocupados):
        raise ValueError("Bloque ocupado fuera del rango.")
    resultados = []
    for nombre, clase in METODOS:
        sistema = clase(total)
        # Los bloques reservados no pertenecen al archivo de prueba.
        # Se usa la misma máscara para los tres discos independientes.
        for i in ocupados:
            sistema.disco[i] = "RESERVADO" if nombre == "Contigua" else {"archivo": "RESERVADO", "tipo": "datos", "siguiente": None}
        error = ""
        try:
            bloques = sistema.crear_archivo("Prueba", cantidad)
        except ValueError as exc:
            bloques = []
            error = str(exc)
        resultados.append({"metodo": nombre, "exito": not error,
                           "solicitados": cantidad, "datos": cantidad if not error else 0,
                           "utilizados": len(bloques), "libres": sistema.disco.count(None),
                           "bloques": bloques, "error": error})
    return resultados


def mostrar_comparacion():
    escenarios = [("Espacio continuo", 12, {0, 1, 2, 3}, 4),
                  ("Disco fragmentado", 12, {2, 3, 6, 7, 10, 11}, 4),
                  ("Sin espacio para índice", 10, {0, 1, 2, 3, 4, 5}, 4)]
    for titulo, total, ocupados, cantidad in escenarios:
        print(f"\n=== {titulo.upper()} ===")
        print(f"Disco: {total} bloques | Libres iniciales: {total-len(ocupados)} | Datos solicitados: {cantidad}")
        print("Mapa inicial (X: ocupado, .: libre): " + " ".join("X" if i in ocupados else "." for i in range(total)))
        print(f"{'Método':<12}{'Éxito':<9}{'Datos':<9}{'Usados':<9}{'Libres':<9}Bloques asignados")
        print("-" * 80)
        resultados = comparar(total, ocupados, cantidad)
        for r in resultados:
            print(f"{r['metodo']:<12}{('Sí' if r['exito'] else 'No'):<9}{r['datos']:<9}{r['utilizados']:<9}{r['libres']:<9}{r['bloques']}")
        for r in resultados:
            if r['error']:
                print(f"{r['metodo']}: {r['error']}")
    print("\nContigua: requiere espacio consecutivo. Enlazada: usa enlaces entre bloques.")
    print("Indexada: usa un bloque adicional de índice. Se supone que el índice tiene capacidad suficiente.")
    print("El modelo no contabiliza bytes de punteros ni tiempos físicos de disco.")


if __name__ == "__main__":
    mostrar_comparacion()
