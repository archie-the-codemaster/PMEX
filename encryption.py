
import struct

from alphabet import ALPHABET
from pmex_format import (
    CIPHER_MAGIC_START,
    CIPHER_MAGIC_END,
    CIPHER_VERSION
)


def build_id_map(alphabet_data):
    """
    Build a mapping from character IDs to determinants.
    Reject duplicate IDs and determinant collisions.
    """

    id_to_det = {}
    used_determinants = set()

    for entry in alphabet_data:
        identifier = int(entry["ID"], 16)
        determinant = entry["Determinant"]

        if not 0 <= identifier < len(ALPHABET):
            raise ValueError(f"Invalid alphabet ID: {identifier}")

        if identifier in id_to_det:
            raise ValueError(f"Duplicate ID: {identifier}")

        if determinant in used_determinants:
            raise ValueError(
                f"Duplicate determinant: {determinant}"
            )

        id_to_det[identifier] = determinant
        used_determinants.add(determinant)

    return id_to_det


def encode_determinant(determinant):
    """
    Encode a signed determinant as:
    Sign (1 byte) + Length (2 bytes) + Magnitude.
    """

    sign = 1 if determinant < 0 else 0
    magnitude = abs(determinant)

    byte_length = max(1, (magnitude.bit_length() + 7) // 8)

    if byte_length > 65535:
        raise ValueError("Determinant is too large")

    magnitude_bytes = magnitude.to_bytes(byte_length, "big")

    return (
        struct.pack(">BH", sign, byte_length)
        + magnitude_bytes
    )


def encrypt(plaintext, alphabet_data, multiplier):
    """
    Encrypt plaintext using the PMEX determinant substitution
    and integer multiplication transformation.

    Returns:
        bytes: Serialized PMEX ciphertext.
    """

    if not isinstance(plaintext, str):
        raise TypeError("Plaintext must be a string")

    if isinstance(multiplier, bool) or not isinstance(multiplier, int):
        raise TypeError("Multiplier must be an integer")

    if multiplier <= 0:
        raise ValueError("Multiplier must be positive")

    if len(plaintext) > 0xFFFFFFFF:
        raise ValueError("Plaintext is too long")

    id_to_det = build_id_map(alphabet_data)

    # === SUBSTITUTION AND SERIALIZATION ===

    payload = bytearray()

    # Store the character count first.
    payload += struct.pack(">I", len(plaintext))

    for character in plaintext:

        if character not in ALPHABET:
            raise ValueError(
                f"Unsupported character: {character!r}"
            )

        identifier = ALPHABET.index(character)

        if identifier not in id_to_det:
            raise ValueError(
                f"No key entry exists for character: {character!r}"
            )

        determinant = id_to_det[identifier]

        payload += encode_determinant(determinant)

    payload = bytes(payload)

    # === NUMERIC TRANSFORMATION ===

    original_length = len(payload)

    payload_integer = int.from_bytes(payload, "big")
    ciphertext_integer = payload_integer * multiplier

    ciphertext_length = max(
        1,
        (ciphertext_integer.bit_length() + 7) // 8
    )

    ciphertext_bytes = ciphertext_integer.to_bytes(
        ciphertext_length,
        "big"
    )

    # === CIPHERTEXT FILE ===

    ciphertext = bytearray()

    ciphertext += CIPHER_MAGIC_START
    ciphertext += struct.pack(">B", CIPHER_VERSION)

    # Original payload length and encrypted integer length.
    ciphertext += struct.pack(
        ">II",
        original_length,
        ciphertext_length
    )

    ciphertext += ciphertext_bytes
    ciphertext += CIPHER_MAGIC_END

    return bytes(ciphertext)
