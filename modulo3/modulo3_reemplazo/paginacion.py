"""Paginación bajo demanda para un proceso; no elige víctimas de reemplazo."""

from tabla_paginas import TablaPaginas, validar_entero


class FalloPagina(Exception):
    def __init__(self, pagina):
        self.pagina = pagina
        super().__init__(f"La página {pagina} no está en memoria física.")


class MemoriaLlena(Exception):
    pass


class Paginacion:
    def __init__(self, tamano_pagina, cantidad_paginas, cantidad_marcos):
        validar_entero(tamano_pagina, "Tamaño de página", 1)
        self.tabla = TablaPaginas(cantidad_paginas, cantidad_marcos)
        self.tamano_pagina = tamano_pagina
        self.tamano_logico = tamano_pagina * cantidad_paginas
        self.fallos_pagina = 0
        self.accesos = 0

    def separar_direccion(self, direccion_logica):
        validar_entero(direccion_logica, "Dirección lógica", 0,
                       self.tamano_logico - 1)
        # Página = dirección // tamaño; desplazamiento = dirección % tamaño.
        return divmod(direccion_logica, self.tamano_pagina)

    def traducir(self, direccion_logica):
        """Consulta la tabla; no carga páginas ni modifica estadísticas."""
        pagina, desplazamiento = self.separar_direccion(direccion_logica)
        marco = self.tabla.obtener_marco(pagina)
        if marco is None:
            raise FalloPagina(pagina)
        # Dirección física = marco * tamaño + desplazamiento.
        return marco * self.tamano_pagina + desplazamiento

    def cargar_pagina(self, pagina, marco=None):
        """Carga en un marco libre o en el marco elegido por el compañero 3.

        Si se indica un marco ocupado, se invalida la página anterior.
        Devuelve la página desalojada o None. No cuenta un nuevo acceso.
        """
        actual = self.tabla.obtener_marco(pagina)
        if actual is not None:
            if marco is not None:
                validar_entero(marco, "Marco", 0,
                               self.tabla.cantidad_marcos - 1)
                if actual != marco:
                    raise ValueError("La página ya está cargada en otro marco.")
            return None
        if marco is None:
            marco = self.tabla.primer_marco_libre()
        if marco is None:
            raise MemoriaLlena("No hay marcos libres; elige un marco de reemplazo.")
        return self.tabla.asignar(pagina, marco)

    def acceder(self, direccion_logica):
        """Cuenta el acceso y carga la página si existe un marco libre.

        Con memoria llena devuelve direccion_fisica=None. El llamador debe
        elegir un marco, cargar la página y usar traducir para completar
        ese mismo acceso sin contarlo dos veces.
        """
        pagina, desplazamiento = self.separar_direccion(direccion_logica)
        self.accesos += 1
        fallo = self.tabla.obtener_marco(pagina) is None
        if fallo:
            self.fallos_pagina += 1
            try:
                self.cargar_pagina(pagina)
            except MemoriaLlena:
                return {"pagina": pagina, "desplazamiento": desplazamiento,
                        "marco": None, "direccion_fisica": None,
                        "fallo_pagina": True, "requiere_reemplazo": True}
        return {"pagina": pagina, "desplazamiento": desplazamiento,
                "marco": self.tabla.obtener_marco(pagina),
                "direccion_fisica": self.traducir(direccion_logica),
                "fallo_pagina": fallo, "requiere_reemplazo": False}


def demostracion():
    # Valores didácticos configurables, expresados en bytes.
    memoria = Paginacion(tamano_pagina=100, cantidad_paginas=5,
                         cantidad_marcos=3)
    direcciones = [15, 125, 230, 140, 325]
    for direccion in direcciones:
        resultado = memoria.acceder(direccion)
        print(f"\nDirección lógica: {direccion}")
        print(f"Página: {resultado['pagina']}; "
              f"desplazamiento: {resultado['desplazamiento']}")
        print(f"Fallo de página: {resultado['fallo_pagina']}")
        if resultado["requiere_reemplazo"]:
            print("Memoria llena: el algoritmo debe elegir un marco.")
            # Elección manual exclusivamente para demostrar la integración.
            # Sustituir por el marco elegido por FIFO, LRU u Óptimo.
            desalojada = memoria.cargar_pagina(resultado["pagina"], marco=0)
            print(f"Ejemplo manual: se desaloja la página {desalojada}.")
            print(f"Dirección física: {memoria.traducir(direccion)}")
        else:
            print(f"Dirección física: {resultado['direccion_fisica']}")
        memoria.tabla.mostrar()
    print(f"\nAccesos: {memoria.accesos}; fallos: {memoria.fallos_pagina}")


if __name__ == "__main__":
    demostracion()
