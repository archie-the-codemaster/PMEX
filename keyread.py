# keyread.py

import struct
from pathlib import Path

from pmex_format import (
    MAGIC_START,
    MAGIC_END,
    VERSION,
    MAX_ENTRIES,
    MAX_DETERMINANT_BYTES
)


def keyread(filename="keys/pmex.key"):
    """
    Read and validate a PMEX binary keyfile.

    Returns:
        list: Reconstructed alphabet records.
    """

    filepath = Path(filename)
    data = filepath.read_bytes()

    offset = 0

    # === HEADER ===

    if data[:len(MAGIC_START)] != MAGIC_START:
        raise ValueError("Invalid PMEX file signature")

    offset += len(MAGIC_START)

    if len(data) < offset + 3:
        raise ValueError("Incomplete PMEX header")

    version = struct.unpack_from(">B", data, offset)[0]
    offset += 1

    if version != VERSION:
        raise ValueError(f"Unsupported PMEX version: {version}")

    entry_count = struct.unpack_from(">H", data, offset)[0]
    offset += 2

    if not 1 <= entry_count <= MAX_ENTRIES:
        raise ValueError("Invalid number of alphabet entries")

    # === RECORDS ===

    alphabet_data = []
    used_ids = set()

    for _ in range(entry_count):

        # Each record begins with:
        # ID (1 byte), Sign (1 byte), Magnitude length (2 bytes)

        if len(data) < offset + 4:
            raise ValueError("Incomplete PMEX record header")

        identifier, sign, byte_length = struct.unpack_from(
            ">BBH", data, offset
        )

        offset += 4

        if identifier in used_ids:
            raise ValueError(f"Duplicate ID: {identifier}")

        used_ids.add(identifier)

        if sign not in (0, 1):
            raise ValueError("Invalid determinant sign")

        if not 1 <= byte_length <= MAX_DETERMINANT_BYTES:
            raise ValueError("Invalid determinant length")

        if len(data) < offset + byte_length:
            raise ValueError("Incomplete determinant data")

        magnitude_bytes = data[offset:offset + byte_length]
        offset += byte_length

        # Reject non-canonical integer representations.
        if byte_length > 1 and magnitude_bytes[0] == 0:
            raise ValueError("Non-canonical determinant encoding")

        magnitude = int.from_bytes(magnitude_bytes, "big")

        if magnitude == 0 and sign == 1:
            raise ValueError("Negative zero is not valid")

        determinant = -magnitude if sign == 1 else magnitude

        alphabet_data.append({
            "ID": f"0x{identifier:02X}",
            "Determinant": determinant
        })

    # === FOOTER ===

    if data[offset:offset + len(MAGIC_END)] != MAGIC_END:
        raise ValueError("Invalid or missing PMEX footer")

    offset += len(MAGIC_END)

    if offset != len(data):
        raise ValueError("Unexpected trailing data in PMEX file")

    return alphabet_data