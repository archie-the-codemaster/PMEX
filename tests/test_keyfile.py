
import struct
import pytest

from keygen import keygen, keywrite
from keyread import keyread
from pmex_format import MAGIC_START, MAGIC_END, VERSION
from alphabet import ALPHABET

# A small deterministic alphabet for testing.


TEST_ALPHABET = [
    {
        "ID": f"0x{i:02X}",
        "Letter": character,
        "Determinant": (i + 1) * (-1 if i % 2 else 1) * 12345
    }
    for i, character in enumerate(ALPHABET)
]


def make_record(identifier, sign, magnitude):
    """Build a single binary PMEX record."""
    length = max(1, (magnitude.bit_length() + 7) // 8)

    return (
        struct.pack(">BBH", identifier, sign, length)
        + magnitude.to_bytes(length, "big")
    )


def make_test_file(records, count=None):
    """Build a PMEX file without calling keygen()."""
    if count is None:
        count = len(records)

    return (
        MAGIC_START
        + struct.pack(">BH", VERSION, count)
        + b"".join(records)
        + MAGIC_END
    )


def test_key_round_trip(tmp_path):
    original_key = keygen(TEST_ALPHABET)

    keyfile = tmp_path / "test.key"
    keywrite(original_key, keyfile)

    loaded = keyread(keyfile)

    assert len(loaded) == len(TEST_ALPHABET)

    for original, recovered in zip(TEST_ALPHABET, loaded):
        assert original["ID"] == recovered["ID"]
        assert original["Determinant"] == recovered["Determinant"]


def test_wrong_magic(tmp_path):
    key = bytearray(keygen(TEST_ALPHABET))
    key[0] = 0xFF

    path = tmp_path / "wrong_magic.key"
    path.write_bytes(key)

    with pytest.raises(ValueError):
        keyread(path)


def test_unsupported_version(tmp_path):
    key = bytearray(keygen(TEST_ALPHABET))
    key[4] = VERSION + 1

    path = tmp_path / "wrong_version.key"
    path.write_bytes(key)

    with pytest.raises(ValueError):
        keyread(path)


def test_duplicate_ids(tmp_path):
    records = [
        make_record(0, 0, 123),
        make_record(0, 0, 456)
    ]

    path = tmp_path / "duplicate_ids.key"
    path.write_bytes(make_test_file(records))

    with pytest.raises(ValueError):
        keyread(path)


def test_invalid_sign(tmp_path):
    records = [
        make_record(0, 2, 123)
    ]

    path = tmp_path / "invalid_sign.key"
    path.write_bytes(make_test_file(records))

    with pytest.raises(ValueError):
        keyread(path)


def test_zero_length_determinant(tmp_path):
    record = struct.pack(">BBH", 0, 0, 0)

    path = tmp_path / "zero_length.key"
    path.write_bytes(make_test_file([record]))

    with pytest.raises(ValueError):
        keyread(path)


def test_truncated_record(tmp_path):
    records = [
        make_record(0, 0, 123456789)
    ]

    key = make_test_file(records)
    key = key[:-10]

    path = tmp_path / "truncated.key"
    path.write_bytes(key)

    with pytest.raises(ValueError):
        keyread(path)


def test_missing_footer(tmp_path):
    key = keygen(TEST_ALPHABET)
    key = key[:-len(MAGIC_END)]

    path = tmp_path / "missing_footer.key"
    path.write_bytes(key)

    with pytest.raises(ValueError):
        keyread(path)


def test_trailing_data(tmp_path):
    key = keygen(TEST_ALPHABET) + b"EXTRA"

    path = tmp_path / "trailing_data.key"
    path.write_bytes(key)

    with pytest.raises(ValueError):
        keyread(path)


def test_empty_alphabet_rejected(tmp_path):
    path = tmp_path / "empty.key"
    path.write_bytes(make_test_file([], count=0))

    with pytest.raises(ValueError):
        keyread(path)


def test_noncanonical_integer(tmp_path):
    # Magnitude 123 encoded with an unnecessary leading zero.
    record = struct.pack(">BBH", 0, 0, 2) + b"\x00\x7b"

    path = tmp_path / "noncanonical.key"
    path.write_bytes(make_test_file([record]))

    with pytest.raises(ValueError):
        keyread(path)
