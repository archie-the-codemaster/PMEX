
from sbox_research import (
    generate_power_sbox,
    linear_spectrum,
    boomerang_spectrum,
)


def print_spectrum(title, spectrum):
    print(f"\n{title}")
    print("-" * 40)

    total = sum(spectrum.values())

    for value in sorted(spectrum):
        count = spectrum[value]
        percentage = count / total * 100

        print(
            f"{value:>5}: "
            f"{count:>8} entries "
            f"({percentage:>7.3f}%)"
        )

    print(f"\nTotal entries: {total}")


def main():
    sbox = generate_power_sbox(254)

    print("PMEX reference S-box: x^254")

    print_spectrum(
        "Linear approximation spectrum",
        linear_spectrum(sbox),
    )

    print_spectrum(
        "Boomerang connectivity spectrum",
        boomerang_spectrum(sbox),
    )


if __name__ == "__main__":
    main()
