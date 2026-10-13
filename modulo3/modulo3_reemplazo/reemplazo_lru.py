"""Algoritmo LRU (Least Recently Used) para reemplazo de páginas."""

from typing import Any, Hashable, Iterable


def _validar_entrada(referencias: Iterable[Hashable], num_marcos: int) -> list[Hashable]:
    """Valida y convierte las referencias a una lista."""
    if isinstance(num_marcos, bool) or not isinstance(num_marcos, int) or num_marcos <= 0:
        raise ValueError("La cantidad de marcos debe ser un entero mayor que cero.")

    try:
        paginas = list(referencias)
    except TypeError as exc:
        raise ValueError("Las referencias deben ser una secuencia de páginas.") from exc

    for pagina in paginas:
        if pagina is None:
            raise ValueError("None está reservado para representar un marco vacío.")
        try:
            hash(pagina)
        except TypeError as exc:
            raise ValueError("Cada página debe ser un valor hashable, por ejemplo un número o texto.") from exc

    return paginas


def reemplazo_lru(referencias: Iterable[Hashable], num_marcos: int) -> dict[str, Any]:
    
    paginas = _validar_entrada(referencias, num_marcos)
    marcos: list[Hashable | None] = [None] * num_marcos
    ultimo_uso: dict[Hashable, int] = {}
    fallos = 0
    aciertos = 0
    historial: list[dict[str, Any]] = []

    for paso, pagina in enumerate(paginas, start=1):
        reemplazada = None

        if pagina in marcos:
            resultado = "ACIERTO"
            aciertos += 1
        else:
            resultado = "FALLO"
            fallos += 1

            if None in marcos:
                indice = marcos.index(None)
                marcos[indice] = pagina
            else:
                # La página con el uso más antiguo es la menos recientemente usada.
                victima = min(marcos, key=lambda p: ultimo_uso[p])
                indice = marcos.index(victima)
                reemplazada = victima
                marcos[indice] = pagina
                ultimo_uso.pop(victima, None)

        # También se actualiza en los aciertos, porque LRU depende del uso más reciente.
        ultimo_uso[pagina] = paso

        historial.append({
            "paso": paso,
            "pagina": pagina,
            "marcos": marcos.copy(),
            "resultado": resultado,
            "reemplazada": reemplazada,
        })

    return {
        "algoritmo": "LRU",
        "referencias": paginas,
        "num_marcos": num_marcos,
        "fallos": fallos,
        "aciertos": aciertos,
        "historial": historial,
        "marcos_finales": marcos.copy(),
    }
