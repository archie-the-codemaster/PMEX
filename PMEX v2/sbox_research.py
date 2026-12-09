
"""
PMEX v2 — S-box Research

This module generates and evaluates experimental
substitution functions over GF(2^8).

Nothing in this module is yet approved for production
encryption.
"""

from math import gcd
from collections import Counter
from finite_field import power, FIELD_SIZE


FIELD_BITS = 8
FIELD_ORDER = FIELD_SIZE - 1


def generate_power_sbox(exponent: int) -> tuple[int, ...]:
    """
    Generate the permutation S(x) = x^exponent.

    The exponent must be coprime to 255 to ensure
    that the resulting function is bijective.
    """
    if isinstance(exponent, bool) or not isinstance(exponent, int):
        raise TypeError("Exponent must be an integer.")

    if exponent <= 0:
        raise ValueError("Exponent must be positive.")

    if gcd(exponent, FIELD_ORDER) != 1:
        raise ValueError(
            "Exponent must be coprime to 255 "
            "for this power function to be bijective."
        )

    return tuple(
        power(x, exponent)
        for x in range(FIELD_SIZE)
    )


def generate_inverse_sbox(sbox: tuple[int, ...]) -> tuple[int, ...]:
    """Generate the inverse lookup table of a permutation."""
    if len(sbox) != FIELD_SIZE:
        raise ValueError("S-box must contain exactly 256 entries.")

    if set(sbox) != set(range(FIELD_SIZE)):
        raise ValueError("S-box must be a permutation of 0..255.")

    inverse = [0] * FIELD_SIZE

    for x, y in enumerate(sbox):
        inverse[y] = x

    return tuple(inverse)


def differential_uniformity(sbox: tuple[int, ...]) -> int:
    """Calculate the maximum entry in the difference distribution table."""
    if len(sbox) != FIELD_SIZE:
        raise ValueError("S-box must contain 256 entries.")

    if set(sbox) != set(range(FIELD_SIZE)):
        raise ValueError("S-box must be bijective.")

    maximum = 0

    for input_difference in range(1, FIELD_SIZE):
        counts = [0] * FIELD_SIZE

        for x in range(FIELD_SIZE):
            output_difference = (
                sbox[x] ^ sbox[x ^ input_difference]
            )
            counts[output_difference] += 1

        maximum = max(maximum, max(counts))

    return maximum


def component_nonlinearity(sbox: tuple[int, ...]) -> int:
    """
    Calculate the minimum nonlinearity among the eight
    component Boolean functions using Walsh transforms.
    """
    if len(sbox) != FIELD_SIZE:
        raise ValueError("S-box must contain 256 entries.")

    if set(sbox) != set(range(FIELD_SIZE)):
        raise ValueError("S-box must be bijective.")

    minimum = FIELD_SIZE

    for output_mask in range(1, FIELD_SIZE):
        maximum_walsh = 0

        for input_mask in range(FIELD_SIZE):
            walsh = 0

            for x in range(FIELD_SIZE):
                output_parity = (
                    output_mask & sbox[x]
                ).bit_count() & 1

                input_parity = (
                    input_mask & x
                ).bit_count() & 1

                walsh += 1 if output_parity == input_parity else -1

            maximum_walsh = max(maximum_walsh, abs(walsh))

        nonlinearity = FIELD_SIZE // 2 - maximum_walsh // 2
        minimum = min(minimum, nonlinearity)

    return minimum


def component_algebraic_degree(sbox: tuple[int, ...]) -> int:
    """
    Calculate the maximum algebraic degree among
    all nonzero linear combinations of output bits.
    """
    if len(sbox) != FIELD_SIZE:
        raise ValueError("S-box must contain 256 entries.")

    if set(sbox) != set(range(FIELD_SIZE)):
        raise ValueError("S-box must be bijective.")

    maximum_degree = 0

    for output_mask in range(1, FIELD_SIZE):
        # Truth table of one component Boolean function.
        coefficients = [
            (output_mask & sbox[x]).bit_count() & 1
            for x in range(FIELD_SIZE)
        ]

        # Möbius transform: convert truth table to ANF.
        for bit in range(FIELD_BITS):
            bit_mask = 1 << bit

            for index in range(FIELD_SIZE):
                if index & bit_mask:
                    coefficients[index] ^= coefficients[
                        index ^ bit_mask
                    ]

        degree = max(
            (
                index.bit_count()
                for index, coefficient in enumerate(coefficients)
                if coefficient
            ),
            default=0
        )

        maximum_degree = max(maximum_degree, degree)

    return maximum_degree


def analyze_sbox(sbox: tuple[int, ...]) -> dict[str, int | bool]:
    """Return the main evaluation metrics for an S-box."""
    is_permutation = (
        len(sbox) == FIELD_SIZE
        and set(sbox) == set(range(FIELD_SIZE))
    )

    if not is_permutation:
        raise ValueError("Cannot analyze a non-permutation S-box.")

    return {
        "bijective": True,
        "differential_uniformity": differential_uniformity(sbox),
        "nonlinearity": component_nonlinearity(sbox),
        "algebraic_degree": component_algebraic_degree(sbox),
    }


if __name__ == "__main__":
    exponent = 7

    sbox = generate_power_sbox(exponent)
    inverse_sbox = generate_inverse_sbox(sbox)

    print(f"Candidate: S(x) = x^{exponent}")
    print(f"Inverse exponent: {pow(exponent, -1, FIELD_ORDER)}")
    print()

    print("Metrics:")

    for name, value in analyze_sbox(sbox).items():
        print(f"  {name}: {value}")

    print()
    print("Inverse verification:")

    assert all(
        inverse_sbox[sbox[x]] == x
        for x in range(FIELD_SIZE)
    )

    print("  All 256 inputs successfully recovered.")


def parity(value):
    """Return the parity of the set bits."""
    return value.bit_count() & 1


def maximum_walsh_coefficient(sbox):
    """
    Calculate the maximum absolute Walsh coefficient
    over all nonzero output masks and all input masks.
    """
    if len(sbox) != 256 or len(set(sbox)) != 256:
        raise ValueError("S-box must be a permutation of 0..255")

    maximum = 0

    for output_mask in range(1, 256):
        for input_mask in range(256):
            coefficient = sum(
                1 if (
                    parity(input_mask & x)
                    == parity(output_mask & sbox[x])
                ) else -1
                for x in range(256)
            )

            maximum = max(maximum, abs(coefficient))

    return maximum


def boomerang_uniformity(sbox):
    """
    Calculate the boomerang uniformity of an 8-bit permutation.
    """
    if len(sbox) != 256 or set(sbox) != set(range(256)):
        raise ValueError("S-box must be a permutation of 0..255")

    inverse = generate_inverse_sbox(sbox)
    maximum = 0

    for a in range(1, 256):
        for b in range(1, 256):
            count = 0

            for x in range(256):
                left = inverse[sbox[x] ^ b]
                right = inverse[sbox[x ^ a] ^ b]

                if (left ^ right) == a:
                    count += 1

            maximum = max(maximum, count)

    return maximum


def analyze_extended(sbox):
    """Return additional linear and boomerang metrics."""
    return {
        "maximum_walsh_coefficient":
            maximum_walsh_coefficient(sbox),

        "boomerang_uniformity":
            boomerang_uniformity(sbox),
    }


def linear_spectrum(sbox):
    """
    Count the occurrences of each absolute Walsh
    coefficient for nonzero input and output masks.
    """
    if len(sbox) != 256 or set(sbox) != set(range(256)):
        raise ValueError("S-box must be a permutation of 0..255")

    spectrum = Counter()

    for a in range(1, 256):
        for b in range(1, 256):
            coefficient = sum(
                1 if (
                    parity(a & x) == parity(b & sbox[x])
                ) else -1
                for x in range(256)
            )

            spectrum[abs(coefficient)] += 1

    return spectrum


def boomerang_spectrum(sbox):
    """
    Count the occurrences of each BCT entry
    for nonzero input and output differences.
    """
    if len(sbox) != 256 or set(sbox) != set(range(256)):
        raise ValueError("S-box must be a permutation of 0..255")

    inverse = generate_inverse_sbox(sbox)
    spectrum = Counter()

    for a in range(1, 256):
        for b in range(1, 256):
            count = 0

            for x in range(256):
                left = inverse[sbox[x] ^ b]
                right = inverse[sbox[x ^ a] ^ b]

                if (left ^ right) == a:
                    count += 1

            spectrum[count] += 1

    return spectrum



def _default_triangular_function(a: int) -> int:
    """
    A nonlinear 4-bit function used by the triangular S-box.

    This is an experimental function, not a cryptographically
    vetted 4-bit S-box.
    """
    x0 = (a >> 0) & 1
    x1 = (a >> 1) & 1
    x2 = (a >> 2) & 1
    x3 = (a >> 3) & 1

    y0 = x0 ^ (x1 & x2)
    y1 = x1 ^ (x2 & x3)
    y2 = x2 ^ (x3 & x0)
    y3 = x3 ^ (x0 & x1)

    return (
        y0
        | (y1 << 1)
        | (y2 << 2)
        | (y3 << 3)
    )


def generate_triangular_sbox(g=None) -> list[int]:
    """
    Generate an 8-bit triangular permutation S-box.

    Split each input byte into two 4-bit values:

        x = (a, b)

    Apply:

        P(a, b) = (a, b XOR g(a))

    The construction is always bijective, provided g maps
    4-bit values to 4-bit values.

    It is also an involution: P(P(x)) = x.

    Args:
        g: Optional callable accepting an integer in [0, 15]
           and returning an integer in [0, 15].

    Returns:
        A list containing the 256 S-box outputs.
    """
    if g is None:
        g = _default_triangular_function

    if not callable(g):
        raise TypeError("g must be callable")

    sbox = []

    for value in range(256):
        a = (value >> 4) & 0x0F
        b = value & 0x0F

        g_value = g(a)

        if isinstance(g_value, bool) or not isinstance(g_value, int):
            raise TypeError("g(a) must return an integer")

        if not 0 <= g_value <= 0x0F:
            raise ValueError("g(a) must return a 4-bit value")

        output = (a << 4) | (b ^ g_value)
        sbox.append(output)

    return sbox
