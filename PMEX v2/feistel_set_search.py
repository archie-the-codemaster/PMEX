
import csv
import os
import statistics

from concurrent.futures import ProcessPoolExecutor

from feistel_sbox import (
    generate_feistel_sbox,
    generate_experimental_round_functions,
)
from sbox_research import analyze_sbox, analyze_extended


# ------------------------------------------------------------
# Experiment configuration
# ------------------------------------------------------------

ROUND_COUNT = 6
SEEDS = range(100)

KINDS = (
    "permutation",
    "random",
)

WORKER_COUNT = max(1, (os.cpu_count() or 2) - 1)

OUTPUT_FILE = "feistel_set_search_results.csv"

METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


# ------------------------------------------------------------
# Serialization
# ------------------------------------------------------------

def serialize_functions(functions):
    """Serialize all round-function tables."""

    return ";".join(
        "".join(f"{value:x}" for value in function)
        for function in functions
    )


def serialize_sbox(sbox):
    """Serialize an 8-bit permutation."""

    return "".join(f"{value:02x}" for value in sbox)


# ------------------------------------------------------------
# Candidate evaluation
# ------------------------------------------------------------

def evaluate_candidate(task):
    """Generate and evaluate one six-round candidate."""

    kind, seed = task

    functions = generate_experimental_round_functions(
        ROUND_COUNT,
        seed=seed,
        kind=kind,
    )

    sbox = generate_feistel_sbox(functions)

    metrics = analyze_sbox(sbox)
    metrics.update(analyze_extended(sbox))

    result = {
        "kind": kind,
        "seed": seed,
        "round_count": ROUND_COUNT,
        "round_functions": serialize_functions(functions),
        "sbox": serialize_sbox(sbox),
    }

    for metric in METRICS:
        result[metric] = metrics[metric]

    return result


# ------------------------------------------------------------
# Pareto optimization
# ------------------------------------------------------------

def dominates(a, b):
    """Return True if candidate a Pareto-dominates candidate b."""

    no_worse = (
        a["differential_uniformity"]
        <= b["differential_uniformity"]
        and
        a["nonlinearity"]
        >= b["nonlinearity"]
        and
        a["boomerang_uniformity"]
        <= b["boomerang_uniformity"]
    )

    strictly_better = (
        a["differential_uniformity"]
        < b["differential_uniformity"]
        or
        a["nonlinearity"]
        > b["nonlinearity"]
        or
        a["boomerang_uniformity"]
        < b["boomerang_uniformity"]
    )

    return no_worse and strictly_better


def find_pareto_front(results):
    """Return all candidates not dominated by another candidate."""

    frontier = []

    for candidate in results:
        if not any(
            dominates(other, candidate)
            for other in results
            if other is not candidate
        ):
            frontier.append(candidate)

    return frontier


# ------------------------------------------------------------
# Reporting
# ------------------------------------------------------------

def print_summary(results):
    print("\n" + "=" * 90)
    print("CANDIDATE SEARCH SUMMARY")
    print("=" * 90)

    for kind in KINDS:
        group = [
            result for result in results
            if result["kind"] == kind
        ]

        print(f"\n{kind.upper()} (n={len(group)})")

        for metric in METRICS:
            values = [row[metric] for row in group]

            print(
                f"{metric:32s}"
                f" mean={statistics.mean(values):8.2f}"
                f" median={statistics.median(values):8.2f}"
                f" min={min(values):8}"
                f" max={max(values):8}"
            )


def print_frontier(frontier):
    print("\n" + "=" * 90)
    print(f"PARETO FRONTIER ({len(frontier)} candidates)")
    print("=" * 90)

    ordered = sorted(
        frontier,
        key=lambda row: (
            row["differential_uniformity"],
            row["boomerang_uniformity"],
            -row["nonlinearity"],
        ),
    )

    for index, candidate in enumerate(ordered, start=1):
        print(
            f"\n#{index} "
            f"{candidate['kind']} "
            f"seed={candidate['seed']}"
        )

        for metric in METRICS:
            print(f"  {metric:32s}: {candidate[metric]}")

        print(f"  Round functions: {candidate['round_functions']}")


def save_results(results):
    fieldnames = [
        "kind",
        "seed",
        "round_count",
        "round_functions",
        "sbox",
        *METRICS,
    ]

    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to {OUTPUT_FILE}")


# ------------------------------------------------------------
# Main experiment
# ------------------------------------------------------------

def run_experiment():
    tasks = [
        (kind, seed)
        for kind in KINDS
        for seed in SEEDS
    ]

    print(f"Candidates: {len(tasks)}")
    print(f"Rounds per candidate: {ROUND_COUNT}")
    print(f"Worker processes: {WORKER_COUNT}")

    with ProcessPoolExecutor(
        max_workers=WORKER_COUNT
    ) as executor:

        results = list(
            executor.map(
                evaluate_candidate,
                tasks,
                chunksize=1,
            )
        )

    return results


def main():
    results = run_experiment()

    save_results(results)
    print_summary(results)

    frontier = find_pareto_front(results)
    print_frontier(frontier)


if __name__ == "__main__":
    main()
