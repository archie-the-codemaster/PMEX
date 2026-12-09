
import time
import statistics

from matrix import generate_alphabet
from encryption import encrypt
from decryption import decrypt


MULTIPLIER = 123456789

MESSAGES = {
    10: "abcdefghij",
    50: "a" * 50,
    100: "a" * 100,
    500: "a" * 500,
    1000: "a" * 1000
}


def benchmark():
    print("Generating alphabet...")

    start = time.perf_counter()
    alphabet_data = generate_alphabet()
    generation_time = time.perf_counter() - start

    print(f"Generation time: {generation_time:.4f}s\n")

    for length, message in MESSAGES.items():

        encryption_times = []
        decryption_times = []

        ciphertext = None

        for _ in range(10):
            start = time.perf_counter()

            ciphertext = encrypt(
                message,
                alphabet_data,
                MULTIPLIER
            )

            encryption_times.append(
                time.perf_counter() - start
            )

            start = time.perf_counter()

            recovered = decrypt(
                ciphertext,
                alphabet_data,
                MULTIPLIER
            )

            decryption_times.append(
                time.perf_counter() - start
            )

            assert recovered == message

        print(f"Message length: {length}")
        print(
            f"Average encryption: "
            f"{statistics.mean(encryption_times):.6f}s"
        )
        print(
            f"Average decryption: "
            f"{statistics.mean(decryption_times):.6f}s"
        )
        print(f"Ciphertext size: {len(ciphertext)} bytes")
        print(f"Plaintext size: {len(message.encode())} bytes")
        print(
            f"Expansion ratio: "
            f"{len(ciphertext) / len(message.encode()):.2f}x"
        )
        print("-" * 40)


if __name__ == "__main__":
    benchmark()
