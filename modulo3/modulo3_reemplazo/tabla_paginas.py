
""" verifica que el valor es entero y esta dentro del rango permitido""'
def validar_entero(valor, nombre, minimo, maximo=None):
    if type(valor) is not int:
        raise ValueError(f"{nombre} debe ser un entero.")
    if valor < minimo or (maximo is not None and valor > maximo):
        raise ValueError(f"{nombre} está fuera del rango permitido.")
"

class TablaPaginas:

"""Guarda la correspondencia entre páginas lógicas y marcos físicos."""

    def __init__(self, cantidad_paginas, cantidad_marcos):
        validar_entero(cantidad_paginas, "Cantidad de páginas", 1)
        validar_entero(cantidad_marcos, "Cantidad de marcos", 1)
        # Guarda cuántos marcos físicos tiene la memoria.
        self.cantidad_marcos = cantidad_marcos
        # None significa que la página no está en memoria física.
        self._entradas = [None] * cantidad_paginas

    def obtener_marco(self, pagina):
        # Valida el número de página.
        # Con 5 entradas, las paginas válidas son de 0 a 4.
        validar_entero(pagina, "Página", 0, len(self._entradas) - 1)
        return self._entradas[pagina]

    def primer_marco_libre(self):
        for marco in range(self.cantidad_marcos):
            if marco not in self._entradas:
                return marco
        return None

    def asignar(self, pagina, marco):
        """Asigna un marco y devuelve la página desalojada, si existe."""
        actual = self.obtener_marco(pagina)
        validar_entero(marco, "Marco", 0, self.cantidad_marcos - 1)
        if actual is not None and actual != marco:
            raise ValueError("La página ya está cargada en otro marco.")

        desalojada = None
        for otra_pagina, otro_marco in enumerate(self._entradas):
            if otro_marco == marco and otra_pagina != pagina:
                desalojada = otra_pagina
                self._entradas[otra_pagina] = None
                break
        self._entradas[pagina] = marco
        return desalojada

    def liberar(self, pagina):
        marco = self.obtener_marco(pagina)
        self._entradas[pagina] = None
        return marco

    def mostrar(self):
        print("\nTABLA DE PÁGINAS")
        print(f"{'Página':<10}{'Marco':<10}{'Presente':<10}")
        for pagina, marco in enumerate(self._entradas):
            print(f"{pagina:<10}{str(marco) if marco is not None else '-':<10}"
                  f"{1 if marco is not None else 0:<10}")
