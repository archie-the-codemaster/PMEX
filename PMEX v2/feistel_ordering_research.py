
import csv
import random
import statistics
from collections import defaultdict
import os
from concurrent.futures import ProcessPoolExecutor

from feistel_sbox import (
    generate_experimental_round_functions,
    generate_feistel_sbox,
)
from sbox_research import analyze_sbox, analyze_extended

def evaluate_candidate_worker(task):
    """Evaluate one candidate in a separate process."""

    return evaluate_candidate(*task)
# ------------------------------------------------------------
# Experiment configuration
# ------------------------------------------------------------

ROUND_COUNT = 6
SEEDS = range(20)

KINDS = ("permutation", "random", "affine")

RANDOM_ORDERS_PER_SEED = 20

OUTPUT_FILE = "feistel_ordering_results.csv"

METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


# ------------------------------------------------------------
# Ordering generation
# ------------------------------------------------------------

def generate_orderings(round_count, seed, random_count):
    """Generate reproducible round orderings.

    The first three arrangements are:
        original
        reversed
        rotated

    The remaining arrangements are unique random permutations.
    Random permutations that duplicate a fixed arrangement
    are discarded.
    """

    original = tuple(range(round_count))
    reversed_order = tuple(reversed(original))
    rotated = original[1:] + original[:1]

    orderings = [
        ("original", original),
        ("reversed", reversed_order),
        ("rotated", rotated),
    ]

    used = {original, reversed_order, rotated}

    rng = random.Random(seed)

    while len(orderings) < 3 + random_count:
        candidate = list(original)
        rng.shuffle(candidate)
        candidate = tuple(candidate)

        if candidate in used:
            continue

        used.add(candidate)

        label = f"random_{len(orderings) - 2:02d}"
        orderings.append((label, candidate))

    return orderings


# ------------------------------------------------------------
# Serialization
# ------------------------------------------------------------

def serialize_functions(functions):
    """Serialize the original round functions as hexadecimal."""

    return ";".join(
        "".join(f"{value:x}" for value in function)
        for function in functions
    )


def serialize_order(order):
    """Serialize an ordering using one-based round numbers."""

    return "-".join(str(index + 1) for index in order)


def serialize_sbox(sbox):
    """Serialize the resulting 8-bit permutation."""

    return "".join(f"{value:02x}" for value in sbox)


# ------------------------------------------------------------
# Candidate evaluation
# ------------------------------------------------------------

def evaluate_candidate(
    kind,
    seed,
    arrangement,
    order,
    base_functions,
):
    """Evaluate one ordering of a fixed set of round functions."""

    ordered_functions = tuple(
        base_functions[index]
        for index in order
    )

    sbox = generate_feistel_sbox(ordered_functions)
    metrics = analyze_sbox(sbox)
    metrics.update(analyze_extended(sbox))

    result = {
        "kind": kind,
        "seed": seed,
        "arrangement": arrangement,
        "order": serialize_order(order),
        "base_functions": serialize_functions(base_functions),
        "sbox": serialize_sbox(sbox),
    }

    for metric in METRICS:
        result[metric] = metrics[metric]

    return result


# ------------------------------------------------------------
# Experiment execution
# ------------------------------------------------------------

def run_experiment():
    tasks = []

    # Generate all candidates.
    for kind in KINDS:
        for seed in SEEDS:
            functions = generate_experimental_round_functions(
                ROUND_COUNT,
                seed=seed,
                kind=kind,
            )
    
            orderings = generate_orderings(
                ROUND_COUNT,
                seed,
                RANDOM_ORDERS_PER_SEED,
                )
    
            for arrangement, order in orderings:
                ordered_functions = tuple(
                    functions[index] for index in order
                )
    
                tasks.append((
                    kind,
                    seed,
                    arrangement,
                    order,
                    ordered_functions,
                ))

    worker_count = max(1, (os.cpu_count() or 2) - 1)

    print(f"Evaluating {len(tasks)} candidates")
    print(f"Using {worker_count} worker processes")

    with ProcessPoolExecutor(max_workers=worker_count) as executor:
        results = list(
            executor.map(
                evaluate_candidate_worker,
                tasks,
                chunksize=4,
            )
        )

    return results

    completed = 0

    print("=" * 72)
    print("FEISTEL ROUND ORDERING RESEARCH")
    print("=" * 72)
    print(f"Round count:       {ROUND_COUNT}")
    print(f"Seeds:             {len(SEEDS)}")
    print(f"Function families: {len(KINDS)}")
    print(f"Random orderings:  {RANDOM_ORDERS_PER_SEED}")
    print(f"Total candidates:  {total}")
    print()

    for kind_index, kind in enumerate(KINDS):
        for seed in SEEDS:

            # Generate the functions exactly once.
            base_functions = (
                generate_experimental_round_functions(
                    ROUND_COUNT,
                    seed=seed,
                    kind=kind,
                )
            )

            # Separate deterministic random stream for ordering.
            ordering_seed = (
                (seed << 8)
                ^ (kind_index << 4)
                ^ 0x0A17
            )

            orderings = generate_orderings(
                ROUND_COUNT,
                ordering_seed,
                RANDOM_ORDERS_PER_SEED,
            )

            for arrangement, order in orderings:
                result = evaluate_candidate(
                    kind,
                    seed,
                    arrangement,
                    order,
                    base_functions,
                )

                results.append(result)
                completed += 1

            if seed % 5 == 0:
                print(
                    f"[{kind.upper():11}] "
                    f"seed {seed:02d} complete "
                    f"({completed}/{total})"
                )

    return results


# ------------------------------------------------------------
# CSV output
# ------------------------------------------------------------

def save_results(results):
    fieldnames = [
        "kind",
        "seed",
        "arrangement",
        "order",
        "base_functions",
        "sbox",
        *METRICS,
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to {OUTPUT_FILE}")


# ------------------------------------------------------------
# Statistical summaries
# ------------------------------------------------------------

def print_summary(results):
    groups = defaultdict(list)

    for result in results:
        arrangement = result["arrangement"]

        if arrangement.startswith("random_"):
            arrangement = "random"

        groups[(result["kind"], arrangement)].append(result)

    print("\n" + "=" * 100)
    print("ARRANGEMENT SUMMARY")
    print("=" * 100)

    for kind in KINDS:
        print(f"\n{'=' * 30} {kind.upper()} {'=' * 30}")

        for arrangement in ("original", "reversed", "rotated", "random"):
            rows = groups[(kind, arrangement)]

            if not rows:
                continue

            print(f"\n{arrangement} (n={len(rows)})")

            for metric in METRICS:
                values = [
                    row[metric]
                    for row in rows
                ]

                print(
                    f"  {metric:30} "
                    f"mean={statistics.mean(values):7.2f} "
                    f"median={statistics.median(values):7.2f} "
                    f"min={min(values):4} "
                    f"max={max(values):4}"
                )


# ------------------------------------------------------------
# Paired comparison against original ordering
# ------------------------------------------------------------


def print_paired_deltas(results):
    """Compare each ordering against the same seed's original."""

    originals = {}
    grouped = defaultdict(lambda: defaultdict(list))

    # Index original candidates and group all arrangements.
    for row in results:
        kind = row["kind"]
        seed = int(row["seed"])
        arrangement = row["arrangement"]

        if arrangement == "original":
            originals[(kind, seed)] = row

        if arrangement.startswith("random_"):
            arrangement = "random"

        grouped[(kind, arrangement)][seed].append(row)

    deltas = defaultdict(list)

    for row in results:
        if row["arrangement"] == "original":
            continue

        key = (row["kind"], int(row["seed"]))
        original = originals[key]

        arrangement = row["arrangement"]
        if arrangement.startswith("random_"):
            arrangement = "random"

        group = (row["kind"], arrangement)

        delta = {
            metric: float(row[metric]) - float(original[metric])
            for metric in METRICS
        }

        deltas[group].append(delta)

    print("\n" + "=" * 100)
    print("PAIRED ORDERING DELTAS (relative to original)")
    print("=" * 100)

    for kind in KINDS:
        for arrangement in ("reversed", "rotated", "random"):
            group = (kind, arrangement)
            values = deltas[group]

            if not values:
                continue

            print(f"\n{kind.upper()} — {arrangement.upper()} (n={len(values)})")

            for metric in METRICS:
                differences = [item[metric] for item in values]
                mean_delta = statistics.mean(differences)
                median_delta = statistics.median(differences)

                print(
                    f"{metric:32s}"
                    f" mean={mean_delta:+8.2f}"
                    f" median={median_delta:+8.2f}"
                )


# ------------------------------------------------------------
# Main
# ------------------------------------------------------------

def main():
    results = run_experiment()

    save_results(results)
    print_summary(results)
    print_paired_deltas(results)

    print("\nExperiment completed.")


if __name__ == "__main__":
    main()
