
import pytest

from finite_field import power
from sbox_research import generate_power_sbox

from affine_equivalence import (
    is_invertible,
    apply_linear,
    apply_affine,
    frobenius_matrix,
    verify_affine_equivalence,
)


IDENTITY = tuple(1 << bit for bit in range(8))


def test_identity_matrix_is_invertible():
    assert is_invertible(IDENTITY)


def test_zero_matrix_is_not_invertible():
    assert not is_invertible((0,) * 8)


def test_identity_transformation():
    for value in range(256):
        assert apply_linear(IDENTITY, value) == value


def test_affine_offset():
    for value in range(256):
        assert apply_affine(IDENTITY, 0xA5, value) == (
            value ^ 0xA5
        )


def test_frobenius_matrix_is_invertible():
    for index in range(8):
        assert is_invertible(frobenius_matrix(index))


def test_squaring_is_linear():
    rows = frobenius_matrix(1)

    for x in range(256):
        assert apply_linear(rows, x) == power(x, 2)


def test_inverse_and_squared_inverse_are_equivalent():
    reference = generate_power_sbox(254)
    candidate = generate_power_sbox(253)

    square = frobenius_matrix(1)

    assert verify_affine_equivalence(
        reference,
        candidate,
        IDENTITY,
        0,
        square,
        0,
    )


def test_identical_sboxes_are_equivalent():
    sbox = generate_power_sbox(254)

    assert verify_affine_equivalence(
        sbox,
        sbox,
        IDENTITY,
        0,
        IDENTITY,
        0,
    )


def test_singular_matrix_is_rejected():
    sbox = generate_power_sbox(254)

    with pytest.raises(ValueError):
        verify_affine_equivalence(
            sbox,
            sbox,
            (0,) * 8,
            0,
            IDENTITY,
            0,
        )


def test_non_permutation_is_rejected():
    sbox = generate_power_sbox(254)
    invalid = tuple(range(256))

    invalid = invalid[:-1] + (254,)

    with pytest.raises(ValueError):
        verify_affine_equivalence(
            sbox,
            invalid,
            IDENTITY,
            0,
            IDENTITY,
            0,
        )
