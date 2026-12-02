"""
Fuerza bruta sobre los parámetros de la variante de AES.

Recorre los pares (mod, atc) válidos de candidates.find_candidates y los
255 valores posibles de rcon_init, descifra el ciphertext en modo ECB
con cada combinación y se detiene cuando el plaintext empieza por PREFIX.
"""

from functools import lru_cache

import aes
from candidates import find_candidates
from sbox import build_sbox as _build_sbox

# ---------------------------------------------------------------------------
# Constantes del reto
# ---------------------------------------------------------------------------

KEY = b"zYhuahvbPk9uxCMe"
CIPHERTEXT = bytes.fromhex(
    "591f45cae7e9c33998143ed47052af4186525646ba5bcd9aa7d92635e484e933"
    "5c99f5e9bfed2501eb6e744422d08e82"
)
PREFIX = b"C3TF{"
BLOCK_SIZE = 16

# ---------------------------------------------------------------------------
# Parche de rendimiento
# ---------------------------------------------------------------------------
# AES.__init__ llama a build_sbox en cada instancia. Cachearlo evita
# reconstruir la S-box 255 veces por cada par (mod, atc), una por cada
# valor de rcon_init. candidates.find_candidates ya cachea build_sbox al
# generar la lista, pero AES lo vuelve a llamar en tiempo de ejecución;
# este parche reutiliza esa caché.

aes.build_sbox = lru_cache(maxsize=None)(_build_sbox)
AES = aes.AES
unpad = aes.unpad

# ---------------------------------------------------------------------------
# Descifrado
# ---------------------------------------------------------------------------

def decrypt_with(
    key: bytes,
    ciphertext: bytes,
    mod: int,
    atc: int,
    rcon_init: int,
) -> bytes:
    """
    Descifra el ciphertext con (mod, atc, rcon_init).

    Lanza AssertionError si el padding PKCS#7 es inválido, para que el
    caller descarte la combinación.
    """
    cipher = AES(key, mod=mod, atc=atc, rcon_init=rcon_init)
    decrypted = b"".join(
        cipher.decrypt_block(ciphertext[i: (i + BLOCK_SIZE)])
        for i in range(0, len(ciphertext), BLOCK_SIZE)
    )
    return unpad(decrypted)

# ---------------------------------------------------------------------------
# Fuerza bruta
# ---------------------------------------------------------------------------

def brute_force(
    key: bytes,
    ciphertext: bytes,
    prefix: bytes,
    verbose: bool = True,
) -> tuple[int, int, int, bytes, int] | None:
    """
    Recorre (mod, atc, rcon_init) y devuelve el primer acierto.

    Parámetros
    ----------
    key, ciphertext, prefix:
        Entrada del reto.
    verbose:
        Si True, imprime una línea por intento. Ralentiza la ejecución
        porque la salida se vuelve el cuello de botella; úsalo solo
        para depurar combinaciones concretas.

    Devuelve (mod, atc, rcon_init, plaintext, intentos) o None si
    ninguna combinación produce un plaintext que empiece por prefix.
    """
    tried = 0

    for mod, atc_candidates in find_candidates().items():
        for atc in atc_candidates:
            for rcon_init in range(1, 256):
                tried += 1

                try:
                    pt = decrypt_with(key, ciphertext, int(mod), int(atc), rcon_init)
                except AssertionError:
                    # unpad() valida el padding con assert.
                    if verbose:
                        print(
                            f"[{tried:>7}] mod={mod:#05x} "
                            f"atc={atc:#04x} rcon={rcon_init:#04x} "
                            f"-> padding inválido"
                        )
                        continue
                else:
                    if verbose:
                        print(
                            f"[{tried:>7}] mod={mod:#05x} "
                            f"atc={atc:#04x} rcon={rcon_init:#04x} "
                            f"-> {pt!r}"
                        )
                    if pt.startswith(prefix):
                        return mod, atc, rcon_init, pt, tried

    return None

# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------

def main() -> None:
    result = brute_force(KEY, CIPHERTEXT, PREFIX)
    if result is None:
        print("No se encontró ninguna coincidencia.")
        return

    mod, atc, rcon_init, pt, tried = result
    print(f"mod={mod:#x}  atc={atc:#x}  rcon_init={rcon_init:#x}")
    print(f"plaintext={pt!r}")
    print(f"intentos={tried}")


if __name__ == "__main__":
    main()
