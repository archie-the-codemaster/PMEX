
import struct

from alphabet import ALPHABET
from pmex_format import (
    CIPHER_MAGIC_START,
    CIPHER_MAGIC_END,
    CIPHER_VERSION
)


def build_reverse_map(alphabet_data):
    """
    Build a determinant-to-character mapping.
    """

    reverse_map = {}

    for entry in alphabet_data:
        identifier = int(entry["ID"], 16)
        determinant = entry["Determinant"]

        if not 0 <= identifier < len(ALPHABET):
            raise ValueError(f"Invalid alphabet ID: {identifier}")

        if determinant in reverse_map:
            raise ValueError(
                f"Duplicate determinant: {determinant}"
            )

        reverse_map[determinant] = ALPHABET[identifier]

    return reverse_map


def decrypt(ciphertext, alphabet_data, multiplier):
    """
    Decrypt PMEX ciphertext.

    Returns:
        str: Recovered plaintext.
    """

    if not isinstance(ciphertext, (bytes, bytearray)):
        raise TypeError("Ciphertext must be bytes or bytearray")

    ciphertext = bytes(ciphertext)

    if isinstance(multiplier, bool) or not isinstance(multiplier, int):
        raise TypeError("Multiplier must be an integer")

    if multiplier <= 0:
        raise ValueError("Multiplier must be positive")

    reverse_map = build_reverse_map(alphabet_data)

    offset = 0

    # === HEADER ===

    if not ciphertext.startswith(CIPHER_MAGIC_START):
        raise ValueError("Invalid ciphertext signature")

    offset += len(CIPHER_MAGIC_START)

    header_size = struct.calcsize(">BII")

    if len(ciphertext) < offset + header_size:
        raise ValueError("Incomplete ciphertext header")

    version, original_length, ciphertext_length = struct.unpack_from(
        ">BII", ciphertext, offset
    )

    offset += header_size

    if version != CIPHER_VERSION:
        raise ValueError(f"Unsupported ciphertext version: {version}")

    if original_length < 4:
        raise ValueError("Invalid original payload length")

    if ciphertext_length < 1:
        raise ValueError("Invalid ciphertext integer length")

    expected_length = (
        offset + ciphertext_length + len(CIPHER_MAGIC_END)
    )

    if len(ciphertext) != expected_length:
        raise ValueError("Invalid ciphertext length or trailing data")

    # === ENCRYPTED INTEGER ===

    ciphertext_bytes = ciphertext[offset:offset + ciphertext_length]
    offset += ciphertext_length

    if ciphertext[offset:] != CIPHER_MAGIC_END:
        raise ValueError("Invalid or missing ciphertext footer")

    ciphertext_integer = int.from_bytes(ciphertext_bytes, "big")

    # === REVERSE MULTIPLICATION ===

    payload_integer, remainder = divmod(
        ciphertext_integer,
        multiplier
    )

    if remainder != 0:
        raise ValueError("Incorrect multiplier or corrupted ciphertext")

    try:
        payload = payload_integer.to_bytes(
            original_length,
            "big"
        )
    except OverflowError:
        raise ValueError("Recovered payload exceeds declared length")

    # === DECODE PAYLOAD ===

    if len(payload) < 4:
        raise ValueError("Incomplete plaintext payload")

    character_count = struct.unpack_from(">I", payload, 0)[0]

    offset = 4
    plaintext = []

    for _ in range(character_count):

        if len(payload) < offset + 3:
            raise ValueError("Incomplete determinant record")

        sign, byte_length = struct.unpack_from(
            ">BH", payload, offset
        )

        offset += 3

        if sign not in (0, 1):
            raise ValueError("Invalid determinant sign")

        if byte_length < 1:
            raise ValueError("Invalid determinant length")

        if len(payload) < offset + byte_length:
            raise ValueError("Incomplete determinant magnitude")

        magnitude_bytes = payload[offset:offset + byte_length]
        offset += byte_length

        if byte_length > 1 and magnitude_bytes[0] == 0:
            raise ValueError("Non-canonical determinant encoding")

        magnitude = int.from_bytes(magnitude_bytes, "big")

        if magnitude == 0 and sign == 1:
            raise ValueError("Negative zero is invalid")

        determinant = -magnitude if sign else magnitude

        if determinant not in reverse_map:
            raise ValueError(
                f"Unknown determinant: {determinant}"
            )

        plaintext.append(reverse_map[determinant])

    if offset != len(payload):
        raise ValueError("Unexpected trailing payload data")

    return "".join(plaintext)
