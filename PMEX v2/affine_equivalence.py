
from finite_field import power


def validate_matrix(rows):
    """Validate an 8x8 binary matrix represented by row masks."""
    if len(rows) != 8:
        raise ValueError("Matrix must contain exactly 8 rows")

    if any(type(row) is not int or not 0 <= row <= 255 for row in rows):
        raise ValueError("Each matrix row must be an 8-bit integer")


def is_invertible(rows):
    """Check whether an 8x8 binary matrix is invertible over GF(2)."""
    validate_matrix(rows)
    matrix = list(rows)
    pivot_row = 0

    for column in range(8):
        pivot = None

        for row in range(pivot_row, 8):
            if (matrix[row] >> column) & 1:
                pivot = row
                break

        if pivot is None:
            continue

        matrix[pivot_row], matrix[pivot] = (
            matrix[pivot],
            matrix[pivot_row],
        )

        for row in range(8):
            if row != pivot_row and (
                (matrix[row] >> column) & 1
            ):
                matrix[row] ^= matrix[pivot_row]

        pivot_row += 1

    return pivot_row == 8


def apply_linear(rows, value):
    """Apply a binary matrix to an 8-bit vector."""
    validate_matrix(rows)

    if type(value) is not int or not 0 <= value <= 255:
        raise ValueError("Value must be an 8-bit integer")

    result = 0

    for output_bit, row in enumerate(rows):
        bit = (row & value).bit_count() & 1
        result |= bit << output_bit

    return result


def apply_affine(rows, offset, value):
    """Apply M*x XOR offset."""
    if type(offset) is not int or not 0 <= offset <= 255:
        raise ValueError("Offset must be an 8-bit integer")

    return apply_linear(rows, value) ^ offset


def frobenius_matrix(power_index):
    """
    Construct the binary matrix for the field map:

        x -> x^(2^power_index)

    The field representation comes from finite_field.py.
    """
    if type(power_index) is not int or not 0 <= power_index <= 7:
        raise ValueError("Frobenius power index must be between 0 and 7")

    exponent = 2 ** power_index

    columns = [
        power(1 << bit, exponent)
        for bit in range(8)
    ]

    rows = []

    for output_bit in range(8):
        row = 0

        for input_bit in range(8):
            bit = (columns[input_bit] >> output_bit) & 1
            row |= bit << input_bit

        rows.append(row)

    return tuple(rows)


def verify_affine_equivalence(
    reference,
    candidate,
    input_matrix,
    input_offset,
    output_matrix,
    output_offset,
):
    """
    Verify:

        candidate(x) =
            output_affine(reference(input_affine(x)))

    The supplied matrices must both be invertible.
    """
    for name, sbox in (
        ("Reference", reference),
        ("Candidate", candidate),
    ):
        if len(sbox) != 256 or set(sbox) != set(range(256)):
            raise ValueError(f"{name} must be an 8-bit permutation")

    validate_matrix(input_matrix)
    validate_matrix(output_matrix)

    if not is_invertible(input_matrix):
        raise ValueError("Input matrix must be invertible")

    if not is_invertible(output_matrix):
        raise ValueError("Output matrix must be invertible")

    for offset in (input_offset, output_offset):
        if type(offset) is not int or not 0 <= offset <= 255:
            raise ValueError("Affine offsets must be 8-bit integers")

    for x in range(256):
        transformed_input = apply_affine(
            input_matrix,
            input_offset,
            x,
        )

        reference_output = reference[transformed_input]

        transformed_output = apply_affine(
            output_matrix,
            output_offset,
            reference_output,
        )

        if candidate[x] != transformed_output:
            return False

    return True
