"""
Búsqueda de los polinomios irreducibles de grado 8 sobre GF(2).

Cada polinomio irreducible define un cuerpo GF(2^8) isomorfo al de AES.
Hay 30 en total. Se representan como enteros de 9 bits: el bit k es el
coeficiente de x^k. Para AES, x^8 + x^4 + x^3 + x + 1 -> 0x11B.

El diccionario devuelto asocia cada entero con su objeto Polynomial de
Sage, útil para inspección o para operaciones algebraicas posteriores.
"""


from sage.all import GF, PolynomialRing
from sage.rings.polynomial.polynomial_element import Polynomial


# ---------------------------------------------------------------------------
# Búsqueda
# ---------------------------------------------------------------------------

def find_modules() -> dict[int, Polynomial]:
    """
    Devuelve {mod: polinomio} para los 30 irreducibles de grado 8.

    Se itera sobre los 256 polinomios mónicos de grado exactamente 8.
    La representación entera usa el bit k como coeficiente de x^k.
    """
    ring = PolynomialRing(GF(2), "x")
    candidates: dict[int, Polynomial] = {}

    for pol in ring.polynomials(of_degree=8):
        if not pol.is_irreducible():
            continue

        # pol[k] es el coeficiente de x^k.
        # Sumar int(coeff) << k empaqueta el polinomio como entero.
        numeric_value = sum(int(pol[k]) << k for k in range(9))
        candidates[numeric_value] = pol

    return candidates


# ---------------------------------------------------------------------------
# Autocomprobación
# ---------------------------------------------------------------------------

def _self_test() -> None:
    """Verifica el conteo y que 0x11B (el de AES) esté presente."""
    modules = find_modules()
    assert len(modules) == 30, f"Se esperaban 30 irreducibles, hay {len(modules)}."
    assert 0x11B in modules, "El polinomio de AES (0x11B) no está en la lista."
    assert str(modules[0x11B]) == "x^8 + x^4 + x^3 + x + 1", (
        f"Representación inesperada de 0x11B: {modules[0x11B]}"
    )


if __name__ == "__main__":
    _self_test()
    modules = find_modules()
    print("Módulos:", len(modules))
    for m, pol in modules.items():
        print(f"0x{m:03X} => {pol}")
