"""
Construcción parametrizada del S-box de AES.

El S-box combina tres piezas:

    1. La inversa multiplicativa en GF(2^8), con la convención 0^-1 = 0.
    2. Una transformación afín circulante sobre los 8 bits del byte.
    3. Un XOR final con la constante afín (atc).

La matriz de la transformación afín es la de AES y no se modifica.
Lo que varía por parámetro es el cuerpo (mod) y la constante (atc).
"""


from utils import FixedPointError, inv_table, rotl8


# ---------------------------------------------------------------------------
# S-box
# ---------------------------------------------------------------------------

def build_sbox(mod: int, atc: int) -> tuple[list[int], list[int]]:
    """
    Construye la S-box y su inversa para (mod, atc).

    Parámetros
    ----------
    mod:
        Entero de 9 bits que define el polinomio irreducible de GF(2^8).
    atc:
        Constante afín que se aplica al final de la transformación.

    Devuelve
    --------
    (sbox, inv_sbox), ambas listas de 256 enteros.

    Lanza
    -----
    ValueError:
        Si atc no está en [0, 255] o si mod no define un cuerpo.
    FixedPointError:
        Si la constante produce un punto fijo S(x)=x o un punto fijo
        opuesto S(x)=~x. El caller debe tratar esta excepción como
        "combinación descartada", no como error fatal.
    """
    if not (0 <= atc <= 0xFF):
        raise ValueError(f"atc debe estar en [0, 255], se recibió {atc!r}.")

    inv = inv_table(mod)

    sbox = [-1] * 256
    inv_sbox = [-1] * 256

    for i in range(256):
        a = int(inv[i])
        b = (
            a
            ^ rotl8(a, 1)
            ^ rotl8(a, 2)
            ^ rotl8(a, 3)
            ^ rotl8(a, 4)
            ^ atc
        )

        if b == i or b == (i ^ 0xFF):
            raise FixedPointError(
                f"La constante {atc:#04x} produce un punto fijo en {i:#04x}"
            )

        sbox[i] = b
        inv_sbox[b] = i

    return sbox, inv_sbox


# ---------------------------------------------------------------------------
# Autocomprobación
# ---------------------------------------------------------------------------

def _self_test() -> None:
    """Verifica que los parámetros de AES reproducen la S-box de FIPS-197.

    También comprueba que el S-box resultante es una permutación: si la
    transformación afín no fuera inyectiva (por un mod o un atc mal
    elegido), inv_sbox tendría huecos -1 y los cifrados fallarían de
    forma silenciosa más adelante.
    """
    std, inv_std = build_sbox(mod=0x11B, atc=0x63)
    assert std[0x00] == 0x63, f"S(0x00)={std[0x00]:#04x}, esperado 0x63"
    assert std[0x01] == 0x7C, f"S(0x01)={std[0x01]:#04x}, esperado 0x7C"
    assert std[0x53] == 0xED, f"S(0x53)={std[0x53]:#04x}, esperado 0xED"
    assert -1 not in inv_std, "La S-box estándar no es una permutación."
    assert all(inv_std[std[x]] == x for x in range(256)), (
        "inv_sbox no deshace sbox en la S-box estándar."
    )


if __name__ == "__main__":
    _self_test()

    # Volcado de la S-box para el par (mod, atc) del reto.
    sbox, _ = build_sbox(mod=0x1BD, atc=0xB8)
    for i in range(0, 0x100, 16):
        print(" ".join(f"{v:02x}" for v in sbox[i : i + 16]))
