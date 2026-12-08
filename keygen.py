# keygen.py

import struct
from pathlib import Path

from pmex_format import (
    MAGIC_START,
    MAGIC_END,
    VERSION,
    MAX_ENTRIES,
    MAX_DETERMINANT_BYTES
)


def keygen(alphabet_data):
    if not 1 <= len(alphabet_data) <= MAX_ENTRIES:
        raise ValueError("Invalid number of alphabet entries")

    key = bytearray()

    # === HEADER ===

    key += MAGIC_START
    key += struct.pack(">B", VERSION)
    key += struct.pack(">H", len(alphabet_data))

    used_ids = set()

    # === RECORDS ===

    for entry in alphabet_data:

        identifier = int(entry["ID"], 16)
        determinant = entry["Determinant"]

        if not 0 <= identifier <= 255:
            raise ValueError("ID must fit in one byte")

        if identifier in used_ids:
            raise ValueError(f"Duplicate ID: {identifier}")

        used_ids.add(identifier)

        if not isinstance(determinant, int):
            raise TypeError("Determinant must be an integer")

        sign = 1 if determinant < 0 else 0
        magnitude = abs(determinant)

        byte_length = max(1, (magnitude.bit_length() + 7) // 8)

        if byte_length > MAX_DETERMINANT_BYTES:
            raise ValueError("Determinant is too large")

        magnitude_bytes = magnitude.to_bytes(byte_length, "big")

        key += struct.pack(
            ">BBH",
            identifier,
            sign,
            byte_length
        )

        key += magnitude_bytes

    # === FOOTER ===

    key += MAGIC_END

    return bytes(key)


def keywrite(key, filename="keys/pmex.key"):
    if not isinstance(key, bytes):
        raise TypeError("Key must be bytes")

    filepath = Path(filename)

    # Create the destination directory if necessary.
    filepath.parent.mkdir(parents=True, exist_ok=True)

    if filepath.exists():
        raise FileExistsError(f"Keyfile already exists: {filepath}")

    filepath.write_bytes(key)

    return filepath