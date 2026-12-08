# matrix.py

import secrets
import string
from alphabet import ALPHABET
# General matrix configuration

PRIME_BITS = 256
MATRIX_SIZE = 3


# === PRIME NUMBER GENERATION ===

def is_probable_prime(n, k=40):
    if n < 2:
        return False

    small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]

    for sp in small_primes:
        if n % sp == 0:
            return n == sp

    # Write n-1 as 2^r * d
    r, d = 0, n - 1

    while d % 2 == 0:
        d //= 2
        r += 1

    for _ in range(k):
        a = secrets.randbelow(n - 3) + 2
        x = pow(a, d, n)

        if x in (1, n - 1):
            continue

        for _ in range(r - 1):
            x = pow(x, 2, n)

            if x == n - 1:
                break
        else:
            return False

    return True


def generate_prime(bits=PRIME_BITS):
    if bits < 2:
        raise ValueError("Prime size must be at least 2 bits")

    while True:
        # Force the top bit and bottom bit:
        # correct bit length and an odd candidate.
        candidate = secrets.randbits(bits) | (1 << (bits - 1)) | 1

        if is_probable_prime(candidate):
            return candidate


# === MATRIX GENERATION ===

def gen_matrix():
    return [
        [generate_prime(PRIME_BITS) for _ in range(MATRIX_SIZE)]
        for _ in range(MATRIX_SIZE)
    ]


# === DETERMINANT CALCULATION ===

def calc_determinant(matrix):
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError("Expected a 3x3 matrix")

    determinant = (
        matrix[0][0] * matrix[1][1] * matrix[2][2]
        + matrix[0][1] * matrix[1][2] * matrix[2][0]
        + matrix[0][2] * matrix[1][0] * matrix[2][1]
        - matrix[0][2] * matrix[1][1] * matrix[2][0]
        - matrix[0][1] * matrix[1][0] * matrix[2][2]
        - matrix[0][0] * matrix[1][2] * matrix[2][1]
    )

    return determinant


# === ALPHABET GENERATION ===

def generate_alphabet():
    entries = []
    used_determinants = set()

    for index, letter in enumerate(ALPHABET):

        if index > 255:
            raise ValueError("Alphabet exceeds the one-byte ID limit")

        for attempt in range(1000):
            matrix = gen_matrix()
            determinant = calc_determinant(matrix)

            if determinant in used_determinants:
                continue

            used_determinants.add(determinant)

            entries.append({
                "Letter": letter,
                "Determinant": determinant,
                "ID": f"0x{index:02X}",
                "Matrix": matrix
            })

            break
        else:
            raise RuntimeError(
                f"Could not generate a unique determinant for {letter!r}"
            )

    return entries