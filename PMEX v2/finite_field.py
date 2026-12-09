
"""
PMEX v2 — Finite Field Arithmetic

Field:
    GF(2^8) = GF(2)[x] / (x^8 + x^7 + x^2 + x + 1)

Representation:
    Each field element is an unsigned 8-bit integer.

Operations:
    Addition       -> XOR
    Multiplication -> Carryless multiplication + reduction
    Inversion      -> Exponentiation by 254
"""

FIELD_SIZE = 256
FIELD_MASK = 0xFF

# x^8 + x^7 + x^2 + x + 1
IRREDUCIBLE_POLYNOMIAL = 0x187

# The lower eight bits of the polynomial.
# Used when reducing after a left shift.
REDUCTION_CONSTANT = 0x87

MULTIPLICATIVE_IDENTITY = 0x01
ADDITIVE_IDENTITY = 0x00


def _validate_element(value: int) -> None:
    """Ensure that value is a valid GF(2^8) element."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("Field elements must be integers.")

    if not 0 <= value < FIELD_SIZE:
        raise ValueError("Field elements must be between 0 and 255.")


def add(a: int, b: int) -> int:
    """Add two field elements."""
    _validate_element(a)
    _validate_element(b)

    return a ^ b


def multiply(a: int, b: int) -> int:
    """
    Multiply two field elements using carryless multiplication.

    Each bit represents a polynomial coefficient over GF(2).
    """
    _validate_element(a)
    _validate_element(b)

    result = 0

    while b:
        # If the lowest bit of b is set, add a to the result.
        if b & 1:
            result ^= a

        # Multiply a by x.
        carry = a & 0x80
        a = (a << 1) & FIELD_MASK

        # Reduce if the degree reaches eight.
        if carry:
            a ^= REDUCTION_CONSTANT

        # Process the next coefficient of b.
        b >>= 1

    return result


def power(base: int, exponent: int) -> int:
    """
    Raise a field element to a non-negative integer power.

    Uses exponentiation by squaring.
    """
    _validate_element(base)

    if isinstance(exponent, bool) or not isinstance(exponent, int):
        raise TypeError("Exponent must be an integer.")

    if exponent < 0:
        raise ValueError("Exponent must be non-negative.")

    result = MULTIPLICATIVE_IDENTITY

    while exponent:
        if exponent & 1:
            result = multiply(result, base)

        base = multiply(base, base)
        exponent >>= 1

    return result


def inverse(a: int) -> int:
    """
    Calculate the multiplicative inverse of a field element.

    Fermat's Little Theorem for GF(2^8):

        a^255 = 1, for a != 0

    Therefore:

        a^(-1) = a^254
    """
    _validate_element(a)

    if a == ADDITIVE_IDENTITY:
        raise ZeroDivisionError("Zero has no multiplicative inverse.")

    return power(a, 254)


def divide(a: int, b: int) -> int:
    """Divide one field element by another."""
    _validate_element(a)
    _validate_element(b)

    if b == ADDITIVE_IDENTITY:
        raise ZeroDivisionError("Cannot divide by zero.")

    return multiply(a, inverse(b))
