# main.py

from matrix import generate_alphabet
from keygen import keygen, keywrite
from keyread import keyread


def main():

    # === GENERATE ALPHABET ===

    alphabet_data = generate_alphabet()

    print("=== GENERATED ALPHABET ===")

    for entry in alphabet_data:
        print(
            f"{entry['ID']} | "
            f"{entry['Letter']} | "
            f"{entry['Determinant']}"
        )

    print(f"\nGenerated {len(alphabet_data)} unique entries.")

    # === GENERATE KEY ===

    key = keygen(alphabet_data)

    print("\n=== PMEX KEY ===")
    print(key.hex())

    # === WRITE KEYFILE ===

    filepath = keywrite(key)

    print(f"\nKey saved to: {filepath.resolve()}")
    print(f"Key size: {len(key)} bytes")

    # === READ KEYFILE ===

    loaded_alphabet = keyread(filepath)

    # === VERIFY ROUND TRIP ===

    assert len(loaded_alphabet) == len(alphabet_data)

    for original, loaded in zip(alphabet_data, loaded_alphabet):
        assert original["ID"] == loaded["ID"]
        assert original["Determinant"] == loaded["Determinant"]

    print("\nPMEX key round-trip successful!")


if __name__ == "__main__":
    main()