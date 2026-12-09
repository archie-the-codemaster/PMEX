
import pytest

from finite_field import (
    FIELD_SIZE,
    IRREDUCIBLE_POLYNOMIAL,
    add,
    multiply,
    power,
    inverse,
    divide,
)


def polynomial_multiply(a, b):
    """Reference polynomial multiplication over GF(2)."""
    result = 0

    while b:
        if b & 1:
            result ^= a

        a <<= 1
        b >>= 1

    return result


def polynomial_remainder(dividend, divisor):
    """Polynomial long division over GF(2)."""
    while dividend.bit_length() >= divisor.bit_length():
        shift = dividend.bit_length() - divisor.bit_length()
        dividend ^= divisor << shift

    return dividend


def reference_multiply(a, b):
    """Slow, independent reference implementation."""
    product = polynomial_multiply(a, b)

    return polynomial_remainder(
        product,
        IRREDUCIBLE_POLYNOMIAL
    )


def polynomial_gcd(a, b):
    """Euclidean algorithm for binary polynomials."""
    while b:
        a, b = b, polynomial_remainder(a, b)

    return a


def test_addition():
    assert add(0x53, 0xCA) == 0x99
    assert add(0x00, 0x53) == 0x53
    assert add(0x53, 0x53) == 0x00


def test_multiplication_examples():
    assert multiply(0x01, 0x53) == 0x53
    assert multiply(0x00, 0x53) == 0x00
    assert multiply(0x01, 0x01) == 0x01


def test_multiplication_by_x_reduction():
    # x * x^7 = x^8
    # x^8 = x^7 + x^2 + x + 1

    assert multiply(0x80, 0x02) == 0x87


def test_all_multiplication_pairs():
    """Compare every pair against the reference implementation."""
    for a in range(FIELD_SIZE):
        for b in range(FIELD_SIZE):
            assert multiply(a, b) == reference_multiply(a, b)


def test_multiplication_commutativity():
    for a in range(FIELD_SIZE):
        for b in range(FIELD_SIZE):
            assert multiply(a, b) == multiply(b, a)


def test_addition_commutativity():
    for a in range(FIELD_SIZE):
        for b in range(FIELD_SIZE):
            assert add(a, b) == add(b, a)


def test_multiplicative_identity():
    for a in range(FIELD_SIZE):
        assert multiply(a, 0x01) == a


def test_additive_identity():
    for a in range(FIELD_SIZE):
        assert add(a, 0x00) == a


def test_all_nonzero_inverses():
    for a in range(1, FIELD_SIZE):
        result = inverse(a)

        assert multiply(a, result) == 0x01


def test_division():
    for a in range(FIELD_SIZE):
        for b in range(1, FIELD_SIZE):
            assert multiply(divide(a, b), b) == a


def test_exponentiation():
    for a in range(1, FIELD_SIZE):
        assert power(a, 0) == 1
        assert power(a, 1) == a
        assert power(a, 255) == 1
        assert power(a, 254) == inverse(a)


def test_zero_inverse_rejected():
    with pytest.raises(ZeroDivisionError):
        inverse(0)


def test_zero_division_rejected():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)


def test_invalid_elements_rejected():
    for invalid in (-1, 256, 1000):
        with pytest.raises(ValueError):
            multiply(invalid, 1)

    for invalid in (1.5, "12", True):
        with pytest.raises(TypeError):
            multiply(invalid, 1)


def test_polynomial_irreducibility():
    """
    Verify the degree-eight Rabin criterion.

    x^(2^8) = x mod f(x)
    gcd(x^(2^4) - x, f(x)) = 1
    """
    x = 0x02
    result = x

    for i in range(1, 9):
        result = reference_multiply(result, result)

        if i == 4:
            assert polynomial_gcd(
                result ^ x,
                IRREDUCIBLE_POLYNOMIAL
            ) == 1

    assert result == x


def test_addition_associativity():
    for a in range(FIELD_SIZE):
        for b in range(FIELD_SIZE):
            for c in range(FIELD_SIZE):
                assert add(add(a, b), c) == add(a, add(b, c))


def test_additive_inverse():
    for a in range(FIELD_SIZE):
        assert add(a, a) == 0


def test_multiplication_associativity():
    # Deterministic sample of triples.
    samples = (0, 1, 2, 7, 15, 31, 63, 127, 128, 255)

    for a in samples:
        for b in samples:
            for c in samples:
                assert multiply(multiply(a, b), c) == \
                       multiply(a, multiply(b, c))


def test_distributivity():
    for a in range(FIELD_SIZE):
        for b in range(FIELD_SIZE):
            for c in (0, 1, 2, 7, 127, 128, 255):
                left = multiply(a, add(b, c))
                right = add(multiply(a, b), multiply(a, c))

                assert left == right
