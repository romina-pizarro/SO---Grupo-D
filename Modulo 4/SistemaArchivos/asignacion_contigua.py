

TOTAL_BLOQUES = 10


class SistemaArchivosContiguo:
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
        if cantidad > self.total_bloques:
            raise ValueError("El archivo supera la capacidad total del disco.")

        inicio = None
        consecutivos = 0
        for indice, bloque in enumerate(self.disco):
            if bloque is None:
                if consecutivos == 0:
                    inicio = indice
                consecutivos += 1
                if consecutivos == cantidad:
                    bloques = list(range(inicio, inicio + cantidad))
                    for numero in bloques:
                        self.disco[numero] = nombre
                    self.archivos[nombre] = {"inicio": inicio, "fin": inicio + cantidad - 1,
                                             "bloques": bloques, "tamaño": cantidad}
                    return bloques
            else:
                consecutivos = 0
                inicio = None

        libres = self.disco.count(None)
        if libres >= cantidad:
            raise ValueError(
                f"Hay {libres} bloques libres, pero no están juntos. "
                "La asignación contigua requiere espacio consecutivo."
            )
        raise ValueError(f"Espacio insuficiente: se necesitan {cantidad} bloques y solo hay {libres} libres.")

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
        return self.archivos[nombre].copy()

    def estado_disco(self):
        return ["LIBRE" if dueño is None else dueño for dueño in self.disco]


def leer_entero(mensaje):
    try:
        return int(input(mensaje))
    except ValueError:
        print("Ingrese un número entero válido.")
        return None


def mostrar_disco(sistema):
    print("\nESTADO DEL DISCO - ASIGNACIÓN CONTIGUA")
    print("-" * 55)
    for i, dueño in enumerate(sistema.disco):
        estado = "LIBRE" if dueño is None else f"OCUPADO - {dueño}"
        print(f"Bloque {i:02}: {estado}")
    ocupados = sistema.total_bloques - sistema.disco.count(None)
    print(f"\nTotal: {sistema.total_bloques} | Ocupados: {ocupados} | Libres: {sistema.disco.count(None)}")


def menu():
    sistema = SistemaArchivosContiguo()
    while True:
        print("\n" + "=" * 55)
        print("ASIGNACIÓN CONTIGUA DE ARCHIVOS")
        print("=" * 55)
        print("1. Crear archivo")
        print("2. Consultar archivo")
        print("3. Mostrar estado del disco")
        print("4. Eliminar archivo")
        print("0. Volver")
        opcion = input("\nSeleccione una opción: ").strip()

        if opcion == "1":
            nombre = input("Nombre del archivo: ").strip()
            cantidad = leer_entero("Cantidad de bloques requeridos: ")
            if cantidad is not None:
                try:
                    bloques = sistema.crear_archivo(nombre, cantidad)
                    print(f"Archivo creado. Bloques asignados: {bloques}")
                    print(f"Bloque inicial: {bloques[0]} | Bloque final: {bloques[-1]}")
                except ValueError as error:
                    print(f"No se pudo crear: {error}")
        elif opcion == "2":
            nombre = input("Nombre del archivo: ").strip()
            try:
                datos = sistema.consultar_archivo(nombre)
                print(f"Archivo: {nombre}\nInicio: {datos['inicio']}\nFin: {datos['fin']}\n"
                      f"Bloques: {datos['bloques']}\nTotal utilizado: {datos['tamaño']}")
            except ValueError as error:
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
