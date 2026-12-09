
import pytest

from sbox_research import generate_power_sbox
from affine_equivalence import (
    frobenius_matrix,
    verify_affine_equivalence,
)

IDENTITY = tuple(1 << bit for bit in range(8))


@pytest.mark.parametrize("power_index", range(8))
def test_inverse_frobenius_family(power_index):
    reference = generate_power_sbox(254)

    exponent = (254 * (2 ** power_index)) % 255
    candidate = generate_power_sbox(exponent)

    matrix = frobenius_matrix(power_index)

    assert verify_affine_equivalence(
        reference,
        candidate,
        IDENTITY,
        0,
        matrix,
        0,
    )
