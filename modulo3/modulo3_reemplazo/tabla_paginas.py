class TablaPaginas:
    """Guarda qué marco físico ocupa cada página lógica."""

    def __init__(self, cantidad_paginas, cantidad_marcos):
        # Comprueba que las cantidades sean enteros positivos.
        if type(cantidad_paginas) is not int or cantidad_paginas < 1:
            raise ValueError("La cantidad de páginas debe ser un entero positivo.")
        if type(cantidad_marcos) is not int or cantidad_marcos < 1:
            raise ValueError("La cantidad de marcos debe ser un entero positivo.")

        # El índice de esta lista representa una página.
        # Su contenido es el marco asignado, o None si está ausente.
        # Ejemplo: [0, None, 2] indica página 0 en marco 0,
        # página 1 ausente y página 2 en marco 2.
        self.marcos = [None] * cantidad_paginas
        self.cantidad_marcos = cantidad_marcos

    def obtener_marco(self, pagina):
        """Devuelve el marco de la página; None significa que no está cargada."""
        self._validar_pagina(pagina)
        return self.marcos[pagina]

    def marco_libre(self):
        """Devuelve el primer marco sin usar, o None si todos están ocupados."""
        for marco in range(self.cantidad_marcos):
            # Un marco está ocupado si alguna página lo tiene asignado.
            if marco not in self.marcos:
                return marco
        return None

    def asignar(self, pagina, marco):
        """Asigna la página al marco y devuelve la página desalojada, si hubo."""
        self._validar_pagina(pagina)

        # Comprueba que el marco pertenezca al rango válido, desde 0.
        if type(marco) is not int or not 0 <= marco < self.cantidad_marcos:
            raise ValueError("El número de marco está fuera del rango permitido.")

        # Si la página ya está cargada en otro marco, no se reasigna aquí.
        actual = self.marcos[pagina]
        if actual is not None and actual != marco:
            raise ValueError("La página ya está cargada en otro marco.")

        # Si el marco lo ocupa otra página, esa página queda ausente.
        desalojada = None
        for otra_pagina, otro_marco in enumerate(self.marcos):
            if otro_marco == marco and otra_pagina != pagina:
                desalojada = otra_pagina
                self.marcos[otra_pagina] = None
                break

        # Actualiza la tabla con la nueva correspondencia página -> marco.
        self.marcos[pagina] = marco
        return desalojada

    def _validar_pagina(self, pagina):
        """Evita páginas inválidas y los índices negativos de Python."""
        if type(pagina) is not int or not 0 <= pagina < len(self.marcos):
            raise ValueError("El número de página está fuera del rango permitido.")

    def mostrar(self):
        """Imprime la página, su marco y el bit de presencia."""
        print("\nPágina | Marco | Presente")
        for pagina, marco in enumerate(self.marcos):
            presente = 1 if marco is not None else 0
            texto_marco = str(marco) if marco is not None else "-"
            print(f"{pagina:>6} | {texto_marco:>5} | {presente}")
