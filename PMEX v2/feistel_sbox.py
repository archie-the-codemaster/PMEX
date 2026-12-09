
"""Experimental 8-bit Feistel S-box construction.

The input and output are each split into two 4-bit halves.
This is a research implementation, not a production cipher.
"""

from collections.abc import Sequence
import random

HALF_MASK = 0x0F
BYTE_MASK = 0xFF
HALF_SIZE = 16


def _validate_round_functions(round_functions):
    if not isinstance(round_functions, Sequence) or isinstance(
        round_functions, (str, bytes)
    ):
        raise TypeError("round_functions must be a sequence of lookup tables")

    if len(round_functions) == 0:
        raise ValueError("at least one Feistel round is required")

    validated = []

    for round_index, table in enumerate(round_functions):
        if not isinstance(table, Sequence) or isinstance(table, (str, bytes)):
            raise TypeError(f"round {round_index} must be a sequence")

        if len(table) != HALF_SIZE:
            raise ValueError(
                f"round {round_index} must contain exactly 16 entries"
            )

        for value in table:
            if type(value) is not int:
                raise TypeError("round-function outputs must be integers")
            if not 0 <= value <= HALF_MASK:
                raise ValueError("round-function outputs must be 4-bit values")

        validated.append(tuple(table))

    return tuple(validated)


def _validate_byte(value):
    if type(value) is not int:
        raise TypeError("input must be an integer")
    if not 0 <= value <= BYTE_MASK:
        raise ValueError("input must be between 0 and 255")


def feistel_forward(value, round_functions):
    """Apply the configured Feistel rounds to one byte."""
    _validate_byte(value)
    tables = _validate_round_functions(round_functions)

    left = (value >> 4) & HALF_MASK
    right = value & HALF_MASK

    for table in tables:
        left, right = right, left ^ table[right]

    return (left << 4) | right


def feistel_inverse(value, round_functions):
    """Reverse the configured Feistel rounds for one byte."""
    _validate_byte(value)
    tables = _validate_round_functions(round_functions)

    left = (value >> 4) & HALF_MASK
    right = value & HALF_MASK

    for table in reversed(tables):
        left, right = right ^ table[left], left

    return (left << 4) | right


def generate_feistel_sbox(round_functions):
    """Generate the complete 256-entry Feistel permutation."""
    tables = _validate_round_functions(round_functions)

    return [
        feistel_forward(value, tables)
        for value in range(BYTE_MASK + 1)
    ]


def generate_experimental_round_functions(
    round_count,
    seed=20261209,
    kind="permutation",
):
    """Generate deterministic experimental 4-bit round functions.

    Supported kinds:
        permutation: random permutation of 0..15
        random:      unrestricted random 4-bit mapping
        affine:      random affine Boolean mapping

    These tables are experimental inputs, not cryptographic keys.
    """
    if type(round_count) is not int:
        raise TypeError("round_count must be an integer")
    if round_count < 1:
        raise ValueError("round_count must be positive")

    if type(seed) is not int:
        raise TypeError("seed must be an integer")

    if kind not in ("permutation", "random", "affine"):
        raise ValueError(f"Unknown round-function kind: {kind}")

    rng = random.Random(seed)
    tables = []

    for _ in range(round_count):
        if kind == "permutation":
            table = list(range(16))
            rng.shuffle(table)

        elif kind == "random":
            table = [
                rng.randrange(16)
                for _ in range(16)
            ]

        else:
            masks = [
                rng.randrange(16)
                for _ in range(4)
            ]
            offsets = [
                rng.randrange(2)
                for _ in range(4)
            ]

            table = []

            for x in range(16):
                output = 0

                for bit in range(4):
                    value = (
                        (masks[bit] & x).bit_count() & 1
                    ) ^ offsets[bit]

                    output |= value << bit

                table.append(output)

        tables.append(tuple(table))

    return tuple(tables)


