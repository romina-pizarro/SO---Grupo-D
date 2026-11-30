

TOTAL_BLOQUES = 10


class SistemaArchivosEnlazado:
    def __init__(self, total_bloques=TOTAL_BLOQUES):
        if not isinstance(total_bloques, int) or total_bloques <= 0:
            raise ValueError("El número de bloques debe ser un entero positivo.")
        self.total_bloques = total_bloques
        self.disco = [None] * total_bloques
        self.archivos = {}

    def crear_archivo(self, nombre, cantidad):
        nombre = nombre.strip() if isinstance(nombre, str) else ""
        if not nombre:
            raise ValueError("El nombre del archivo no puede estar vacío.")
        if nombre in self.archivos:
            raise ValueError("Ya existe un archivo con ese nombre.")
        if isinstance(cantidad, bool) or not isinstance(cantidad, int) or cantidad <= 0:
            raise ValueError("La cantidad de bloques debe ser un entero mayor que cero.")
        libres = [i for i, bloque in enumerate(self.disco) if bloque is None]
        if len(libres) < cantidad:
            raise ValueError(f"Espacio insuficiente: se necesitan {cantidad} bloques y solo hay {len(libres)} libres.")

        bloques = libres[:cantidad]
        for posicion, numero in enumerate(bloques):
            siguiente = bloques[posicion + 1] if posicion + 1 < len(bloques) else None
            self.disco[numero] = {"archivo": nombre, "siguiente": siguiente}
        self.archivos[nombre] = {"inicio": bloques[0], "fin": bloques[-1],
                                 "bloques": bloques.copy(), "tamaño": cantidad}
        return bloques

    def eliminar_archivo(self, nombre):
        if nombre not in self.archivos:
            raise ValueError("El archivo no existe.")
        bloques = self.archivos[nombre]["bloques"]
        for numero in bloques:
            self.disco[numero] = None
        del self.archivos[nombre]
        return bloques

    def consultar_archivo(self, nombre):
        if nombre not in self.archivos:
            raise ValueError("El archivo no existe.")
        datos = self.archivos[nombre].copy()
        cadena = []
        actual = datos["inicio"]
        visitados = set()
        while actual is not None:
            if actual in visitados or not (0 <= actual < self.total_bloques):
                raise RuntimeError("Se detectó un enlace inválido en la cadena de bloques.")
            visitados.add(actual)
            bloque = self.disco[actual]
            if bloque is None or bloque["archivo"] != nombre:
                raise RuntimeError("La cadena de bloques del archivo está dañada.")
            cadena.append(actual)
            actual = bloque["siguiente"]
        datos["cadena"] = cadena
        return datos


def mostrar_disco(sistema):
    print("\nESTADO DEL DISCO - ASIGNACIÓN ENLAZADA")
    print("-" * 65)
    for i, bloque in enumerate(sistema.disco):
        if bloque is None:
            print(f"Bloque {i:02}: LIBRE")
        else:
            siguiente = "FIN" if bloque["siguiente"] is None else bloque["siguiente"]
            print(f"Bloque {i:02}: ARCHIVO {bloque['archivo']} | Siguiente: {siguiente}")
    ocupados = sistema.total_bloques - sistema.disco.count(None)
    print(f"\nTotal: {sistema.total_bloques} | Ocupados: {ocupados} | Libres: {sistema.disco.count(None)}")


def menu():
    sistema = SistemaArchivosEnlazado()
    while True:
        print("\n" + "=" * 55)
        print("ASIGNACIÓN ENLAZADA DE ARCHIVOS")
        print("=" * 55)
        print("1. Crear archivo")
        print("2. Consultar archivo y recorrer sus enlaces")
        print("3. Mostrar estado del disco")
        print("4. Eliminar archivo")
        print("0. Volver")
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            nombre = input("Nombre del archivo: ").strip()
            try:
                cantidad = int(input("Cantidad de bloques requeridos: "))
                bloques = sistema.crear_archivo(nombre, cantidad)
                print(f"Archivo creado. Bloques asignados: {bloques}")
                print("Cadena de enlaces: " + " -> ".join(map(str, bloques)) + " -> FIN")
            except ValueError as error:
                print(f"No se pudo crear: {error}")
        elif opcion == "2":
            nombre = input("Nombre del archivo: ").strip()
            try:
                datos = sistema.consultar_archivo(nombre)
                print(f"Archivo: {nombre}\nBloque inicial: {datos['inicio']}\nBloque final: {datos['fin']}\n"
                      f"Cadena: {' -> '.join(map(str, datos['cadena']))} -> FIN\n"
                      f"Total de bloques utilizados: {datos['tamaño']}")
            except (ValueError, RuntimeError) as error:
                print(error)
        elif opcion == "3":
            mostrar_disco(sistema)
        elif opcion == "4":
            nombre = input("Nombre del archivo a eliminar: ").strip()
            try:
                liberados = sistema.eliminar_archivo(nombre)
                print(f"Archivo eliminado. Bloques liberados: {liberados}")
            except ValueError as error:
                print(error)
        elif opcion == "0":
            break
        else:
            print("Opción inválida.")


if __name__ == "__main__":
    menu()
