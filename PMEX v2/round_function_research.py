
"""Cryptographic analysis tools for 4-bit round functions."""

from collections import Counter


DOMAIN_SIZE = 16
VALUE_MASK = 0x0F


def _validate_table(table):
    """Validate a complete 4-bit lookup table."""
    if not isinstance(table, (list, tuple)):
        raise TypeError("table must be a list or tuple")

    if len(table) != DOMAIN_SIZE:
        raise ValueError("table must contain exactly 16 entries")

    for value in table:
        if type(value) is not int:
            raise TypeError("table entries must be integers")
        if not 0 <= value <= VALUE_MASK:
            raise ValueError("table entries must be between 0 and 15")


def is_permutation_4bit(table):
    """Return whether the table defines a bijection."""
    _validate_table(table)
    return len(set(table)) == DOMAIN_SIZE


def differential_uniformity_4bit(table):
    """
    Calculate differential uniformity.

    For every nonzero input difference a, count:

        D[a][b] = #{x : S(x) XOR S(x XOR a) == b}

    Return the largest count.
    """
    _validate_table(table)

    maximum = 0

    for input_difference in range(1, DOMAIN_SIZE):
        counts = Counter(
            table[x] ^ table[x ^ input_difference]
            for x in range(DOMAIN_SIZE)
        )

        maximum = max(maximum, max(counts.values()))

    return maximum


def _parity(value):
    return value.bit_count() & 1


def maximum_walsh_coefficient_4bit(table):
    """
    Return the largest absolute Walsh coefficient over all
    nonzero output masks and all input masks.
    """
    _validate_table(table)

    maximum = 0

    for output_mask in range(1, DOMAIN_SIZE):
        for input_mask in range(DOMAIN_SIZE):
            coefficient = sum(
                1 if _parity(output_mask & table[x])
                == _parity(input_mask & x)
                else -1
                for x in range(DOMAIN_SIZE)
            )

            maximum = max(maximum, abs(coefficient))

    return maximum


def component_nonlinearity_4bit(table):
    """Return the minimum nonlinearity of its nonzero components."""
    maximum = maximum_walsh_coefficient_4bit(table)
    return 8 - maximum // 2


def _anf_degree(values):
    """
    Calculate the algebraic degree of a 4-variable Boolean function.

    Uses the Möbius transform to convert truth-table values
    into algebraic normal form coefficients.
    """
    coefficients = list(values)

    for bit in range(4):
        for mask in range(DOMAIN_SIZE):
            if mask & (1 << bit):
                coefficients[mask] ^= coefficients[mask ^ (1 << bit)]

    degrees = [
        mask.bit_count()
        for mask, coefficient in enumerate(coefficients)
        if coefficient
    ]

    return max(degrees, default=0)


def component_algebraic_degree_4bit(table):
    """Return the maximum algebraic degree among nonzero components."""
    _validate_table(table)

    maximum = 0

    for output_mask in range(1, DOMAIN_SIZE):
        component = [
            _parity(output_mask & table[x])
            for x in range(DOMAIN_SIZE)
        ]

        maximum = max(maximum, _anf_degree(component))

    return maximum


def analyze_round_function(table):
    """Calculate a collection of cryptographic properties."""
    _validate_table(table)

    walsh = maximum_walsh_coefficient_4bit(table)

    return {
        "bijective": is_permutation_4bit(table),
        "differential_uniformity": differential_uniformity_4bit(table),
        "nonlinearity": 8 - walsh // 2,
        "algebraic_degree": component_algebraic_degree_4bit(table),
        "maximum_walsh_coefficient": walsh,
    }
