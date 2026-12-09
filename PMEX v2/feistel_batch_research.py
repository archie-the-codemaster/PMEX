
from concurrent.futures import ProcessPoolExecutor, as_completed
from statistics import mean, median
import csv
import os

from feistel_sbox import (
    generate_experimental_round_functions,
    generate_feistel_sbox,
)
from sbox_research import analyze_sbox, analyze_extended


ROUND_COUNTS = (3, 4, 6, 8)
SEEDS = range(20)

KINDS = (
    "permutation",
    "random",
    "affine",
)

METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


def evaluate(task):
    kind, round_count, seed = task

    functions = generate_experimental_round_functions(
        round_count,
        seed=seed,
        kind=kind,
    )

    sbox = generate_feistel_sbox(functions)

    standard = analyze_sbox(sbox)
    extended = analyze_extended(sbox)

    return {
        "kind": kind,
        "rounds": round_count,
        "seed": seed,
        "differential_uniformity":
            standard["differential_uniformity"],
        "nonlinearity":
            standard["nonlinearity"],
        "algebraic_degree":
            standard["algebraic_degree"],
        "maximum_walsh_coefficient":
            extended["maximum_walsh_coefficient"],
        "boomerang_uniformity":
            extended["boomerang_uniformity"],
    }


def save_csv(results, filename="feistel_experiment_results.csv"):
    fieldnames = [
        "kind",
        "rounds",
        "seed",
        *METRICS,
    ]

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to {filename}")


def print_summary(results):
    for kind in KINDS:
        for rounds in ROUND_COUNTS:
            subset = [
                result for result in results
                if result["kind"] == kind
                and result["rounds"] == rounds
            ]

            print(
                f"\n=== {kind.upper()}, "
                f"{rounds} rounds, "
                f"{len(subset)} seeds ==="
            )

            for metric in METRICS:
                values = [
                    result[metric] for result in subset
                ]

                print(f"\n{metric}")
                print(f"  Minimum: {min(values)}")
                print(f"  Median:  {median(values)}")
                print(f"  Mean:    {mean(values):.2f}")
                print(f"  Maximum: {max(values)}")


def print_paired_comparisons(results):
    results_by_key = {
        (result["kind"], result["rounds"], result["seed"]):
            result
        for result in results
    }

    comparisons = (
        (3, 4),
        (4, 6),
        (6, 8),
    )

    for kind in KINDS:
        print(f"\n=== PAIRED COMPARISONS: {kind.upper()} ===")

        for lower, upper in comparisons:
            print(f"\n{lower} -> {upper} rounds")

            for metric in METRICS:
                differences = []

                for seed in SEEDS:
                    before = results_by_key[
                        (kind, lower, seed)
                    ][metric]

                    after = results_by_key[
                        (kind, upper, seed)
                    ][metric]

                    differences.append(after - before)

                print(
                    f"  {metric}: "
                    f"mean change={mean(differences):+.2f}, "
                    f"median change={median(differences):+.2f}"
                )


def main():
    tasks = [
        (kind, rounds, seed)
        for kind in KINDS
        for rounds in ROUND_COUNTS
        for seed in SEEDS
    ]

    workers = max(1, (os.cpu_count() or 2) - 1)

    print(f"Evaluating {len(tasks)} candidates")
    print(f"Using {workers} worker processes\n")

    results = []

    with ProcessPoolExecutor(
        max_workers=workers
    ) as executor:

        futures = [
            executor.submit(evaluate, task)
            for task in tasks
        ]

        for completed, future in enumerate(
            as_completed(futures), 1
        ):
            results.append(future.result())

            if completed % 10 == 0 or completed == len(tasks):
                print(
                    f"Progress: {completed}/{len(tasks)}"
                )

    results.sort(
        key=lambda result: (
            result["kind"],
            result["rounds"],
            result["seed"],
        )
    )

    save_csv(results)
    print_summary(results)
    print_paired_comparisons(results)


if __name__ == "__main__":
    main()
