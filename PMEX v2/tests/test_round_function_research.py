
import pytest

from round_function_research import (
    is_permutation_4bit,
    differential_uniformity_4bit,
    component_nonlinearity_4bit,
    component_algebraic_degree_4bit,
    maximum_walsh_coefficient_4bit,
    analyze_round_function,
)


IDENTITY = tuple(range(16))
CONSTANT = (0,) * 16


def test_identity_is_permutation():
    assert is_permutation_4bit(IDENTITY)


def test_constant_is_not_permutation():
    assert not is_permutation_4bit(CONSTANT)


def test_identity_differential_uniformity():
    assert differential_uniformity_4bit(IDENTITY) == 16


def test_constant_differential_uniformity():
    assert differential_uniformity_4bit(CONSTANT) == 16


def test_identity_nonlinearity():
    assert component_nonlinearity_4bit(IDENTITY) == 0


def test_constant_nonlinearity():
    assert component_nonlinearity_4bit(CONSTANT) == 0


def test_identity_algebraic_degree():
    assert component_algebraic_degree_4bit(IDENTITY) == 1


def test_constant_algebraic_degree():
    assert component_algebraic_degree_4bit(CONSTANT) == 0


def test_identity_walsh_coefficient():
    assert maximum_walsh_coefficient_4bit(IDENTITY) == 16


def test_analyzer_returns_all_metrics():
    result = analyze_round_function(IDENTITY)

    assert result == {
        "bijective": True,
        "differential_uniformity": 16,
        "nonlinearity": 0,
        "algebraic_degree": 1,
        "maximum_walsh_coefficient": 16,
    }


@pytest.mark.parametrize(
    "table",
    [
        tuple(range(15)),
        tuple(range(17)),
        (0,) * 15 + (16,),
    ],
)
def test_invalid_tables_rejected(table):
    with pytest.raises(ValueError):
        analyze_round_function(table)


def test_non_integer_entry_rejected():
    table = list(range(16))
    table[0] = "0"

    with pytest.raises(TypeError):
        analyze_round_function(table)
