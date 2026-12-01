import random

def xor(text: bytes, mask: bytes) -> bytes:
    return bytes(
        a ^ b for a, b
        in zip(text, mask)
    )

def get_xormask(text: bytes, ciphertext: bytes) -> bytes:
    return xor(text, ciphertext)

flag: bytes = b"HL4{PC4p_Gu4Rd4_SeCRet05}"
random_bytes: bytes = bytes(
    random.randint(0, 255) for _ in range(len(flag))
)

print(len(flag))