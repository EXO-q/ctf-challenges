"""
Operaciones en GF(2^8) parametrizadas por el polinomio irreducible.

Cada byte se interpreta como un polinomio de grado <= 7 con coeficientes
en GF(2): el bit k es el coeficiente de a^k, donde a es una raíz del
polinomio irreducible que define el cuerpo.

El módulo se representa como un entero de 9 bits cuyo bit k es el
coeficiente de x^k en el polinomio irreducible. Para el estándar de AES:

    mod = 0x11B  ->  x^8 + x^4 + x^3 + x + 1
"""


from functools import lru_cache
from sage.all import GF


class FixedPointError(ValueError):
    """La constante afín produce un punto fijo o un punto fijo opuesto."""


# ---------------------------------------------------------------------------
# Construcción del cuerpo
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def make_field(mod: int):
    """
    Construye GF(2^8) definido por mod (entero de 9 bits).

    - El bit k de mod es el coeficiente de x^k en el polinomio irreducible.
    - GF() valida la irreducibilidad; con un mod reducible lanza error.
    - lru_cache devuelve el mismo objeto para el mismo mod, así que el
      generador y las tablas internas de Sage se construyen una sola vez.
    """
    if not (0x100 <= mod <= 0x1FF):
        raise ValueError(f"{mod:#x} no es un polinomio de grado 8.")

    # Coeficientes en orden creciente de grado: [c_0, c_1, ..., c_8].
    coeffs = [(mod >> k) & 1 for k in range(9)]
    return GF(2 ** 8, "a", modulus=coeffs)


# ---------------------------------------------------------------------------
# Conversión byte <-> elemento del cuerpo
# ---------------------------------------------------------------------------
# El S-box es una función byte -> byte, pero la inversa y el producto
# viven en GF(2^8). Estas dos funciones son la frontera entre ambos
# mundos: no mezclar operaciones bit a bit con elementos de cuerpo.

def _to_int(e) -> int:
    """
    Elemento de GF(2^8) -> byte.

    El bit k del byte resultante es el coeficiente de a^k del elemento.
    Se usa .polynomial().list() en lugar de .list() por portabilidad
    entre versiones de Sage.
    """
    return sum(int(c) << k for k, c in enumerate(e.polynomial().list()))


def _from_int(F, n: int):
    """
    Byte -> elemento de GF(2^8).

    El bit k de n se interpreta como el coeficiente de a^k. La suma
    arranca en F(0) para que n=0 devuelva un elemento de cuerpo y no
    un int de Python (lo que rompería ~ y *).
    """
    g = F.gen()
    return sum((((n >> k) & 1) * g**k for k in range(8)), F(0))


# ---------------------------------------------------------------------------
# Tabla de inversas
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def inv_table(mod: int) -> list[int]:
    """
    Inversas multiplicativas en GF(2^8) definido por mod.

    Convención de AES: 0^-1 = 0, para que la S-box esté definida en 0.
    Devuelve 256 enteros de Python (no elementos de cuerpo), listos
    para alimentar rotl8 y las operaciones bit a bit de la S-box.
    """
    F = make_field(mod)
    return [0 if i == 0 else int(_to_int(~_from_int(F, i))) for i in range(256)]


# ---------------------------------------------------------------------------
# Operaciones sobre bytes
# ---------------------------------------------------------------------------

def rotl8(a: int, n: int) -> int:
    """
    Rotación circular a la izquierda de un byte.

    n se reduce módulo 8, así que acepta cualquier entero (los negativos
    rotan a la derecha).
    """
    if not (0 <= a <= 0xFF):
        raise ValueError(f"rotl8 requiere a en [0, 255], se recibió {a!r}.")
    n %= 8
    return ((a << n) | (a >> (8 - n))) & 0xFF


def xtimes(b: int, mod: int) -> int:
    """
    Multiplica b por a (el generador) en GF(2^8) definido por mod.

    Equivalente a xtime de AES, pero sin el atajo bit-shift con reducción
    fija 0x1B: usa el módulo de la instancia.
    """
    F = make_field(mod)
    return int(_to_int(_from_int(F, b) * F.gen()))


# ---------------------------------------------------------------------------
# Utilidades de depuración
# ---------------------------------------------------------------------------

def clear_caches() -> None:
    """
    Limpia las cachés de make_field e inv_table.
    """
    make_field.cache_clear()
    inv_table.cache_clear()
