
import pytest

from sbox_research import (
    generate_power_sbox,
    generate_inverse_sbox,
    analyze_sbox,
)


def test_power_sbox_is_bijective():
    sbox = generate_power_sbox(7)

    assert len(sbox) == 256
    assert len(set(sbox)) == 256


def test_inverse_sbox():
    sbox = generate_power_sbox(7)
    inverse = generate_inverse_sbox(sbox)

    for x in range(256):
        assert inverse[sbox[x]] == x


def test_power_sbox_rejects_non_permutation_exponent():
    with pytest.raises(ValueError):
        generate_power_sbox(3)


def test_invalid_exponents():
    for exponent in (0, -1):
        with pytest.raises(ValueError):
            generate_power_sbox(exponent)

    for exponent in (1.5, "7", True):
        with pytest.raises(TypeError):
            generate_power_sbox(exponent)


def test_power_seven_metrics():
    sbox = generate_power_sbox(7)
    metrics = analyze_sbox(sbox)

    assert metrics == {
        "bijective": True,
        "differential_uniformity": 6,
        "nonlinearity": 96,
        "algebraic_degree": 3,
    }


from sbox_research import (
    generate_power_sbox,
    maximum_walsh_coefficient,
    boomerang_uniformity,
)


def test_inverse_function_walsh_coefficient():
    sbox = generate_power_sbox(254)

    assert maximum_walsh_coefficient(sbox) == 32


def test_inverse_function_boomerang_uniformity():
    sbox = generate_power_sbox(254)

    assert boomerang_uniformity(sbox) == 6


def test_walsh_coefficient_rejects_invalid_sbox():
    invalid = tuple(range(255)) + (0,)

    try:
        maximum_walsh_coefficient(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid S-box was accepted")


def test_boomerang_uniformity_rejects_invalid_sbox():
    invalid = tuple(range(255)) + (0,)

    try:
        boomerang_uniformity(invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid S-box was accepted")
