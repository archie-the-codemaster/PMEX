
import csv
import os
import statistics

from concurrent.futures import ProcessPoolExecutor

from feistel_sbox import generate_feistel_sbox
from sbox_research import analyze_sbox, analyze_extended


INPUT_FILE = "feistel_set_search_results.csv"
OUTPUT_FILE = "feistel_local_search_results.csv"

TARGET_KIND = "random"
TARGET_SEED = 51

WORKER_COUNT = max(1, (os.cpu_count() or 2) - 1)

METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


def load_candidate():
    with open(INPUT_FILE, newline="") as file:
        for row in csv.DictReader(file):
            if (
                row["kind"] == TARGET_KIND
                and int(row["seed"]) == TARGET_SEED
            ):
                functions = tuple(
                    tuple(int(value, 16) for value in table)
                    for table in row["round_functions"].split(";")
                )

                return functions

    raise ValueError("Target candidate not found in CSV")


def serialize_functions(functions):
    return ";".join(
        "".join(f"{value:x}" for value in function)
        for function in functions
    )


def evaluate_candidate(task):
    functions, round_index, input_index, old_value, new_value = task

    sbox = generate_feistel_sbox(functions)

    metrics = analyze_sbox(sbox)
    metrics.update(analyze_extended(sbox))

    return {
        "round": round_index + 1,
        "input": input_index,
        "old_value": old_value,
        "new_value": new_value,
        "round_functions": serialize_functions(functions),
        **{metric: metrics[metric] for metric in METRICS},
    }


def generate_mutations(functions):
    tasks = []

    for round_index, function in enumerate(functions):
        for input_index, old_value in enumerate(function):
            for new_value in range(16):
                if new_value == old_value:
                    continue

                mutated = [list(table) for table in functions]
                mutated[round_index][input_index] = new_value

                mutated = tuple(
                    tuple(table) for table in mutated
                )

                tasks.append((
                    mutated,
                    round_index,
                    input_index,
                    old_value,
                    new_value,
                ))

    return tasks


def dominates(a, b):
    no_worse = (
        a["differential_uniformity"]
        <= b["differential_uniformity"]
        and a["nonlinearity"]
        >= b["nonlinearity"]
        and a["boomerang_uniformity"]
        <= b["boomerang_uniformity"]
    )

    strictly_better = (
        a["differential_uniformity"]
        < b["differential_uniformity"]
        or a["nonlinearity"]
        > b["nonlinearity"]
        or a["boomerang_uniformity"]
        < b["boomerang_uniformity"]
    )

    return no_worse and strictly_better


def find_pareto_front(results):
    return [
        candidate
        for candidate in results
        if not any(
            dominates(other, candidate)
            for other in results
            if other is not candidate
        )
    ]


def save_results(results):
    fieldnames = [
        "round",
        "input",
        "old_value",
        "new_value",
        "round_functions",
        *METRICS,
    ]

    with open(OUTPUT_FILE, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    print(f"Saved results to {OUTPUT_FILE}")


def print_summary(results, baseline):
    print("\nBASELINE")
    for metric in METRICS:
        print(f"{metric:32s}: {baseline[metric]}")

    print("\nNEIGHBORHOOD SUMMARY")

    for metric in METRICS:
        values = [row[metric] for row in results]

        print(
            f"{metric:32s}"
            f" mean={statistics.mean(values):8.2f}"
            f" median={statistics.median(values):8.2f}"
            f" min={min(values):8}"
            f" max={max(values):8}"
        )


def main():
    functions = load_candidate()

    baseline_sbox = generate_feistel_sbox(functions)
    baseline = analyze_sbox(baseline_sbox)
    baseline.update(analyze_extended(baseline_sbox))

    tasks = generate_mutations(functions)

    print(f"Baseline: {TARGET_KIND} seed {TARGET_SEED}")
    print(f"Mutations: {len(tasks)}")
    print(f"Worker processes: {WORKER_COUNT}")

    with ProcessPoolExecutor(
        max_workers=WORKER_COUNT
    ) as executor:
        results = list(
            executor.map(
                evaluate_candidate,
                tasks,
                chunksize=4,
            )
        )

    save_results(results)
    print_summary(results, baseline)

    frontier = find_pareto_front(results)

    print(f"\nPARETO FRONTIER: {len(frontier)} candidates")

    for index, candidate in enumerate(frontier, start=1):
        print(f"\n#{index}")

        for metric in METRICS:
            print(f"  {metric:32s}: {candidate[metric]}")

        print(
            f"  Mutation: round {candidate['round']}, "
            f"input {candidate['input']}, "
            f"{candidate['old_value']:x} -> "
            f"{candidate['new_value']:x}"
        )


if __name__ == "__main__":
    main()
