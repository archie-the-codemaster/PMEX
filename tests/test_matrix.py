
from matrix import (
    is_probable_prime,
    generate_prime,
    gen_matrix,
    calc_determinant,
    MATRIX_SIZE,
    PRIME_BITS
)


def test_primality():
    assert is_probable_prime(2)
    assert is_probable_prime(3)
    assert is_probable_prime(97)

    assert not is_probable_prime(1)
    assert not is_probable_prime(4)
    assert not is_probable_prime(561)  # Carmichael number


def test_generate_prime():
    prime = generate_prime(PRIME_BITS)

    assert prime.bit_length() == PRIME_BITS
    assert prime % 2 == 1
    assert is_probable_prime(prime)


def test_matrix_dimensions():
    matrix = gen_matrix()

    assert len(matrix) == MATRIX_SIZE

    for row in matrix:
        assert len(row) == MATRIX_SIZE


def test_matrix_entries_are_probable_primes():
    matrix = gen_matrix()

    for row in matrix:
        for number in row:
            assert is_probable_prime(number)


def test_determinant():
    matrix = [
        [2, 3, 5],
        [7, 11, 13],
        [17, 19, 23]
    ]

    assert calc_determinant(matrix) == -78
