"""Algoritmo Óptimo para reemplazo de páginas."""

from math import inf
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


def reemplazo_optimo(referencias: Iterable[Hashable], num_marcos: int) -> dict[str, Any]:
    
    paginas = _validar_entrada(referencias, num_marcos)
    marcos: list[Hashable | None] = [None] * num_marcos
    fallos = 0
    aciertos = 0
    historial: list[dict[str, Any]] = []

    for indice_actual, pagina in enumerate(paginas):
        paso = indice_actual + 1
        reemplazada = None

        if pagina in marcos:
            resultado = "ACIERTO"
            aciertos += 1
        else:
            resultado = "FALLO"
            fallos += 1

            if None in marcos:
                indice_vacio = marcos.index(None)
                marcos[indice_vacio] = pagina
            else:
                futuro = paginas[indice_actual + 1:]
                siguiente_uso: dict[Hashable, float | int] = {}

                for residente in marcos:
                    try:
                        siguiente_uso[residente] = futuro.index(residente)
                    except ValueError:
                        siguiente_uso[residente] = inf

                # En caso de empate, se reemplaza la primera página en el orden de marcos.
                victima = max(marcos, key=lambda p: siguiente_uso[p])
                indice_victima = marcos.index(victima)
                reemplazada = victima
                marcos[indice_victima] = pagina

        historial.append({
            "paso": paso,
            "pagina": pagina,
            "marcos": marcos.copy(),
            "resultado": resultado,
            "reemplazada": reemplazada,
        })

    return {
        "algoritmo": "OPTIMO",
        "referencias": paginas,
        "num_marcos": num_marcos,
        "fallos": fallos,
        "aciertos": aciertos,
        "historial": historial,
        "marcos_finales": marcos.copy(),
    }
