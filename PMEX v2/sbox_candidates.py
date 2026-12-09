
from math import gcd

from sbox_research import (
    generate_power_sbox,
    analyze_sbox,
)


def evaluate_power_candidates():
    candidates = []

    for exponent in range(1, 255):
        if gcd(exponent, 255) != 1:
            continue

        sbox = generate_power_sbox(exponent)
        metrics = analyze_sbox(sbox)

        candidates.append({
            "exponent": exponent,
            **metrics,
        })

    return candidates


def main():
    candidates = evaluate_power_candidates()

    candidates.sort(
        key=lambda item: (
            -item["nonlinearity"],
            item["differential_uniformity"],
            -item["algebraic_degree"],
        )
    )

    print(f"Evaluated {len(candidates)} power permutations.\n")

    print(
        f"{'Exponent':>8} "
        f"{'DU':>5} "
        f"{'NL':>5} "
        f"{'Degree':>7}"
    )

    print("-" * 30)

    for candidate in candidates:
        print(
            f"{candidate['exponent']:>8} "
            f"{candidate['differential_uniformity']:>5} "
            f"{candidate['nonlinearity']:>5} "
            f"{candidate['algebraic_degree']:>7}"
        )


if __name__ == "__main__":
    main()
