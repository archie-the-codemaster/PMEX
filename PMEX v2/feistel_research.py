
from feistel_sbox import (
    generate_experimental_round_functions,
    generate_feistel_sbox,
)
from sbox_research import (
    analyze_sbox,
    analyze_extended,
    generate_power_sbox,
)


def analyze_candidate(name, sbox):
    print(f"\n=== {name} ===")

    print("Standard metrics:")
    for metric, result in analyze_sbox(sbox).items():
        print(f"  {metric}: {result}")

    print("Extended metrics:")
    for metric, result in analyze_extended(sbox).items():
        print(f"  {metric}: {result}")


def main():
    reference = generate_power_sbox(254)
    analyze_candidate("Inverse reference (x^254)", reference)

    for round_count in (1, 3, 4, 6):
        functions = generate_experimental_round_functions(round_count)
        sbox = generate_feistel_sbox(functions)

        analyze_candidate(
            f"Feistel construction ({round_count} rounds)",
            sbox,
        )


if __name__ == "__main__":
    main()
