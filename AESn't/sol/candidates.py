"""
Generación de la lista de candidatos (mod, atc) para la fuerza bruta.

Un candidato es un par (polinomio irreducible, constante afín) tal que:

    - mod define un cuerpo GF(2^8), es decir, es irreducible de grado 8.
    - atc genera una S-box sin puntos fijos S(x)=x ni opuestos S(x)=~x.

Los mods provienen de modules.find_modules, que ya filtra irreducibles.
Los atc se filtran llamando a sbox.build_sbox: si no lanza
FixedPointError, el par es válido.

El resultado se puede persistir en JSON para reutilizarlo sin depender
de Sage en sesiones posteriores.
"""

import json
from functools import lru_cache
from pathlib import Path

from modules import find_modules
from sbox import build_sbox as _build_sbox


@lru_cache(maxsize=1)
def find_candidates() -> dict[int, list[int]]:
    """Devuelve {mod: [atc válidos]}.

    Un atc es válido si build_sbox no lanza FixedPointError (que hereda
    de ValueError). Los mods provienen de find_modules, así que ya son
    irreducibles; no hace falta filtrarlos aquí.
    """
    candidates: dict[int, list[int]] = {mod: [] for mod in find_modules()}

    for mod in candidates:
        for atc in range(256):
            try:
                _build_sbox(mod, atc)
            except ValueError:
                continue
            candidates[mod].append(atc)

    return candidates


def save_candidates(dest: str = "candidates.json") -> None:
    """Serializa los candidatos a JSON con claves hexadecimales legibles.

    JSON no admite claves int, así que se guardan como "0xXXXX". Para
    recargarlas: {int(k, 0): v for k, v in data["mods"].items()}.
    """
    candidates = find_candidates()
    payload = {
        "mods": {f"0x{mod:04X}": atcs for mod, atcs in candidates.items()},
        "summary": {
            "num_mods": len(candidates),
            "num_pairs": sum(len(v) for v in candidates.values()),
        },
    }
    Path(dest).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    from pprint import pprint
    pprint(find_candidates())
    save_candidates()
