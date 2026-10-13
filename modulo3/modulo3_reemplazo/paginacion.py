from tabla_paginas import TablaPaginas


class Paginacion:
    """Simula la traducción de direcciones para un proceso."""

    def __init__(self, tamano_pagina, cantidad_paginas, cantidad_marcos):
        # El tamaño debe ser entero positivo para poder dividir direcciones.
        if type(tamano_pagina) is not int or tamano_pagina < 1:
            raise ValueError("El tamaño de página debe ser un entero positivo.")

        # Crea la tabla que relaciona páginas con marcos.
        self.tamano = tamano_pagina
        self.tabla = TablaPaginas(cantidad_paginas, cantidad_marcos)

        # El tamaño lógico es el espacio de direcciones del proceso.
        self.tamano_logico = tamano_pagina * cantidad_paginas

        # Estadísticas de accesos y fallos de página.
        self.accesos = 0
        self.fallos = 0

    def acceder(self, direccion):
        """Simula un acceso; devuelve página, desplazamiento y dirección física.

        Si la página falta y hay un marco libre, la carga automáticamente.
        Si todos están ocupados, devuelve None como dirección física; el
        algoritmo de reemplazo debe elegir un marco y cargar allí la página.
        """
        # Comprueba que la dirección lógica esté dentro del espacio del proceso.
        if type(direccion) is not int or not 0 <= direccion < self.tamano_logico:
            raise ValueError("La dirección lógica está fuera del rango permitido.")

        # divmod calcula (cociente, residuo): página y desplazamiento.
        pagina, desplazamiento = divmod(direccion, self.tamano)
        self.accesos += 1

        # Consulta la tabla para ver si esa página ya está en memoria.
        marco = self.tabla.obtener_marco(pagina)
        fallo = marco is None

        if fallo:
            self.fallos += 1
            marco = self.tabla.marco_libre()

            # Si hay espacio, carga la página en el marco libre encontrado.
            if marco is not None:
                self.tabla.asignar(pagina, marco)
            # Si no hay espacio, dejamos la física como None para que el
            # algoritmo FIFO, LRU u Óptimo seleccione qué marco reemplazar.

        # Si la página está cargada, se calcula la dirección física.
        # Si no, todavía no se puede calcular y se devuelve None.
        direccion_fisica = (
            marco * self.tamano + desplazamiento if marco is not None else None
        )
        return pagina, desplazamiento, direccion_fisica


def demostracion():
    # Valores de ejemplo: 5 páginas de 100 bytes y 3 marcos de 100 bytes.
    memoria = Paginacion(tamano_pagina=100, cantidad_paginas=5,
                         cantidad_marcos=3)

    # Cada elemento es una dirección lógica que se va a consultar.
    for direccion in [15, 125, 230, 140, 325]:
        pagina, desplazamiento, fisica = memoria.acceder(direccion)
        print(f"\nDirección lógica: {direccion}")
        print(f"Página: {pagina}; desplazamiento: {desplazamiento}")

        if fisica is None:
            # Ejemplo manual para mostrar cómo se integra el reemplazo.
            # En el simulador integrado, el marco lo debe decidir FIFO, LRU
            # u Óptimo. Aquí elegimos el marco 0 para la demostración.
            desalojada = memoria.tabla.asignar(pagina, 0)
            print(f"Memoria llena; se reemplaza en marco 0 (página {desalojada}).")

            # Al cargar la página, se completa la traducción del mismo acceso.
            fisica = memoria.tabla.obtener_marco(pagina) * memoria.tamano + desplazamiento

        print(f"Dirección física: {fisica}")
        memoria.tabla.mostrar()

    # Muestra los contadores de toda la secuencia.
    print(f"\nAccesos: {memoria.accesos}; fallos: {memoria.fallos}")


# Ejecuta el ejemplo solo si se inicia este archivo directamente.
# Si otro archivo importa Paginacion, no ejecuta la demostración.
if __name__ == "__main__":
    demostracion()
