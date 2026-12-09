
from matrix import generate_alphabet
import pytest

from encryption import encrypt
from decryption import decrypt



from alphabet import ALPHABET

TEST_ALPHABET = [
    {
        "ID": f"0x{i:02X}",
        "Letter": character,
        "Determinant": (i + 1) * (-1 if i % 2 else 1) * 12345
    }
    for i, character in enumerate(ALPHABET)
]



MULTIPLIER = 123456789


@pytest.mark.parametrize(
    "message",
    [
        "hello",
        "abcdefghijklmnopqrstuvwxyz",
        "aaaaaaaaaa",
        "research",
        "",
    ]
)
def test_round_trip(message):
    ciphertext = encrypt(
        message,
        TEST_ALPHABET,
        MULTIPLIER
    )

    recovered = decrypt(
        ciphertext,
        TEST_ALPHABET,
        MULTIPLIER
    )

    assert recovered == message


def test_invalid_multiplier():
    with pytest.raises(ValueError):
        encrypt("hello", TEST_ALPHABET, 0)

    with pytest.raises(ValueError):
        decrypt(b"invalid", TEST_ALPHABET, -5)


def test_wrong_multiplier():
    ciphertext = encrypt(
        "hello",
        TEST_ALPHABET,
        MULTIPLIER
    )

    with pytest.raises(ValueError):
        decrypt(
            ciphertext,
            TEST_ALPHABET,
            MULTIPLIER + 1
        )


def test_unsupported_character():
    with pytest.raises(ValueError):
        encrypt("Hello!", TEST_ALPHABET, MULTIPLIER)


def test_corrupted_ciphertext():
    ciphertext = bytearray(
        encrypt("hello", TEST_ALPHABET, MULTIPLIER)
    )

    ciphertext[0] ^= 0xFF

    with pytest.raises(ValueError):
        decrypt(
            bytes(ciphertext),
            TEST_ALPHABET,
            MULTIPLIER
        )


def test_duplicate_determinants():
    duplicate_alphabet = [
        {
            "ID": "0x00",
            "Determinant": 123
        },
        {
            "ID": "0x01",
            "Determinant": 123
        }
    ]

    with pytest.raises(ValueError):
        encrypt("ab", duplicate_alphabet, MULTIPLIER)

def test_modified_ciphertext_integer():
    ciphertext = bytearray(
        encrypt("hello", TEST_ALPHABET, MULTIPLIER)
    )

    # Locate the encrypted integer.
    integer_start = 13
    integer_length = int.from_bytes(
        ciphertext[9:13], "big"
    )

    encrypted_integer = int.from_bytes(
        ciphertext[integer_start:integer_start + integer_length],
        "big"
    )

    # Change the integer by adding another multiple
    # of the multiplier.
    modified_integer = encrypted_integer + MULTIPLIER

    modified_bytes = modified_integer.to_bytes(
        (modified_integer.bit_length() + 7) // 8,
        "big"
    )

    modified_ciphertext = (
        ciphertext[:5]
        + ciphertext[5:9]
        + len(modified_bytes).to_bytes(4, "big")
        + modified_bytes
        + ciphertext[-8:]
    )

    try:
        recovered = decrypt(
            modified_ciphertext,
            TEST_ALPHABET,
            MULTIPLIER
        )
    except ValueError:
        pass
    else:
        assert recovered != "hello"
    
    from matrix import generate_alphabet


def test_real_generated_alphabet_round_trip():
    alphabet_data = generate_alphabet()

    message = "prime matrices are interesting"

    # Spaces aren't supported yet, so use a compatible message.
    message = "primematricesareinteresting"

    ciphertext = encrypt(
        message,
        alphabet_data,
        MULTIPLIER
    )

    recovered = decrypt(
        ciphertext,
        alphabet_data,
        MULTIPLIER
    )

    assert recovered == message
    

@pytest.mark.parametrize(
    "message",
    [
        "hello, world!",
        "what's up?",
        "this is a test.",
        "(hello)",
        "wait... really?!",
        "it's working; isn't it?",
        'he said "hello"',
    ]
)
def test_punctuation_round_trip(message):
    encrypted = encrypt(message, TEST_ALPHABET, MULTIPLIER)
    decrypted = decrypt(encrypted, TEST_ALPHABET, MULTIPLIER)

    assert decrypted == message