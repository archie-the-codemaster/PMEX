
import pytest

from sbox_research import (
    generate_triangular_sbox,
    analyze_sbox,
    analyze_extended,
)


def test_triangular_sbox_is_bijective():
    sbox = generate_triangular_sbox()

    assert len(sbox) == 256
    assert sorted(sbox) == list(range(256))


def test_triangular_sbox_is_involution():
    sbox = generate_triangular_sbox()

    for value in range(256):
        assert sbox[sbox[value]] == value


def test_triangular_sbox_with_zero_function():
    sbox = generate_triangular_sbox(lambda a: 0)

    # With g(a) = 0, the transformation is the identity.
    assert sbox == list(range(256))


def test_triangular_sbox_with_custom_function():
    def custom_g(a):
        return (a * a + 3 * a + 5) & 0x0F

    sbox = generate_triangular_sbox(custom_g)

    assert sorted(sbox) == list(range(256))

    for value in range(256):
        assert sbox[sbox[value]] == value


def test_triangular_sbox_rejects_non_callable():
    with pytest.raises(TypeError):
        generate_triangular_sbox(123)


def test_triangular_sbox_rejects_invalid_output():
    with pytest.raises(ValueError):
        generate_triangular_sbox(lambda a: 16)


def test_triangular_sbox_rejects_non_integer_output():
    with pytest.raises(TypeError):
        generate_triangular_sbox(lambda a: "invalid")


def test_triangular_sbox_analysis():
    sbox = generate_triangular_sbox()

    basic = analyze_sbox(sbox)
    extended = analyze_extended(sbox)

    assert basic["bijective"] is True
    assert basic["differential_uniformity"] >= 1
    assert basic["nonlinearity"] >= 0
    assert basic["algebraic_degree"] >= 1

    assert "maximum_walsh_coefficient" in extended
    assert "boomerang_uniformity" in extended
