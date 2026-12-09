
import pytest

from feistel_sbox import (
    feistel_forward,
    feistel_inverse,
    generate_experimental_round_functions,
    generate_feistel_sbox,
)


@pytest.mark.parametrize("round_count", [1, 2, 3, 4, 6, 8])
def test_feistel_sbox_is_bijective(round_count):
    functions = generate_experimental_round_functions(round_count)
    sbox = generate_feistel_sbox(functions)

    assert len(sbox) == 256
    assert len(set(sbox)) == 256


@pytest.mark.parametrize("round_count", [1, 2, 3, 4, 6, 8])
def test_feistel_inverse_recovers_every_input(round_count):
    functions = generate_experimental_round_functions(round_count)

    for value in range(256):
        encrypted = feistel_forward(value, functions)
        decrypted = feistel_inverse(encrypted, functions)

        assert decrypted == value


def test_generated_sbox_matches_forward_function():
    functions = generate_experimental_round_functions(4)
    sbox = generate_feistel_sbox(functions)

    for value in range(256):
        assert sbox[value] == feistel_forward(value, functions)


def test_inverse_matches_generated_sbox():
    functions = generate_experimental_round_functions(4)
    sbox = generate_feistel_sbox(functions)

    for value in range(256):
        assert feistel_inverse(sbox[value], functions) == value


def test_custom_round_function():
    identity = tuple(range(16))
    functions = (identity,)

    sbox = generate_feistel_sbox(functions)

    assert len(set(sbox)) == 256


def test_empty_round_functions_rejected():
    with pytest.raises(ValueError):
        generate_feistel_sbox(())


def test_invalid_round_function_size_rejected():
    with pytest.raises(ValueError):
        generate_feistel_sbox(((0, 1, 2),))


def test_invalid_round_function_output_rejected():
    invalid = tuple(range(15)) + (16,)

    with pytest.raises(ValueError):
        generate_feistel_sbox((invalid,))


def test_invalid_input_rejected():
    functions = generate_experimental_round_functions(3)

    with pytest.raises(ValueError):
        feistel_forward(256, functions)

    with pytest.raises(TypeError):
        feistel_forward("42", functions)


def test_invalid_round_count_rejected():
    with pytest.raises(ValueError):
        generate_experimental_round_functions(0)

    with pytest.raises(TypeError):
        generate_experimental_round_functions(2.5)


def test_experimental_round_functions_are_permutations():
    for round_count in (1, 3, 4, 6):
        functions = generate_experimental_round_functions(round_count)

        for table in functions:
            assert len(set(table)) == 16
            assert sorted(table) == list(range(16))


def test_experimental_round_functions_are_reproducible():
    first = generate_experimental_round_functions(6, seed=12345)
    second = generate_experimental_round_functions(6, seed=12345)

    assert first == second


def test_different_seeds_produce_different_tables():
    first = generate_experimental_round_functions(6, seed=12345)
    second = generate_experimental_round_functions(6, seed=54321)

    assert first != second



@pytest.mark.parametrize(
    "kind",
    ("permutation", "random", "affine"),
)
def test_round_functions_are_deterministic(kind):
    first = generate_experimental_round_functions(
        6, seed=12345, kind=kind
    )
    second = generate_experimental_round_functions(
        6, seed=12345, kind=kind
    )

    assert first == second


@pytest.mark.parametrize(
    "kind",
    ("permutation", "random", "affine"),
)

def test_round_functions_have_valid_outputs(kind):
    functions = generate_experimental_round_functions(
        6, seed=12345, kind=kind
    )

    assert len(functions) == 6

    for table in functions:
        assert len(table) == 16
        assert all(0 <= value <= 15 for value in table)


def test_permutation_round_functions_are_bijective():
    functions = generate_experimental_round_functions(
        6, seed=12345, kind="permutation"
    )

    for table in functions:
        assert sorted(table) == list(range(16))


@pytest.mark.parametrize(
    "kind",
    ("permutation", "random", "affine"),
)
def test_round_functions_preserve_prefix(kind):
    four_rounds = generate_experimental_round_functions(
        4, seed=98765, kind=kind
    )
    eight_rounds = generate_experimental_round_functions(
        8, seed=98765, kind=kind
    )

    assert eight_rounds[:4] == four_rounds