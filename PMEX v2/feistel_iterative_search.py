
import csv
import os
from concurrent.futures import ProcessPoolExecutor

from feistel_sbox import generate_feistel_sbox
from sbox_research import analyze_sbox, analyze_extended


SOURCE_CSV = "feistel_local_search_results.csv"
HISTORY_CSV = "feistel_iterative_history.csv"

WORKERS = max(1, (os.cpu_count() or 2) - 1)
CHUNKSIZE = 4
MAX_ITERATIONS = 20

# The mutation that produced our improved incumbent.
INITIAL_MUTATION = {
    "round": 3,
    "input": 13,
    "old_value": 3,
    "new_value": 5,
}

METRIC_NAMES = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


def parse_round_functions(value):
    functions = tuple(
        tuple(int(character, 16) for character in table)
        for table in value.split(";")
    )

    if len(functions) != 6 or any(len(table) != 16 for table in functions):
        raise ValueError("Expected six round functions of sixteen entries.")

    return functions


def serialize_round_functions(functions):
    return ";".join(
        "".join(format(value, "x") for value in function)
        for function in functions
    )


def calculate_metrics(functions):
    sbox = generate_feistel_sbox(functions)

    metrics = analyze_sbox(sbox)
    metrics.update(analyze_extended(sbox))

    if not metrics["bijective"]:
        raise ValueError("Generated Feistel S-box is not bijective.")

    return {name: metrics[name] for name in METRIC_NAMES}


def load_initial_candidate():
    with open(SOURCE_CSV, newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            matches = all(
                int(row[field]) == value
                for field, value in INITIAL_MUTATION.items()
            )

            if not matches:
                continue

            functions = parse_round_functions(row["round_functions"])

            round_index = INITIAL_MUTATION["round"] - 1
            input_index = INITIAL_MUTATION["input"]

            if functions[round_index][input_index] != INITIAL_MUTATION["new_value"]:
                raise ValueError("Initial mutation does not match its round table.")

            metrics = calculate_metrics(functions)

            # Verify that the saved CSV metrics agree with recomputation.
            for name in METRIC_NAMES:
                if metrics[name] != int(row[name]):
                    raise ValueError(f"Metric mismatch for {name}.")

            return functions, metrics

    raise ValueError("Could not find the specified initial mutation.")


def generate_mutations(functions):
    tasks = []

    for round_index, function in enumerate(functions):
        for input_index, old_value in enumerate(function):
            for new_value in range(16):
                if new_value == old_value:
                    continue

                mutated = [list(table) for table in functions]
                mutated[round_index][input_index] = new_value

                mutated = tuple(tuple(table) for table in mutated)

                tasks.append((
                    mutated,
                    round_index + 1,
                    input_index,
                    old_value,
                    new_value,
                ))

    return tasks


def evaluate_candidate(task):
    functions, round_number, input_index, old_value, new_value = task

    metrics = calculate_metrics(functions)

    return {
        "round": round_number,
        "input": input_index,
        "old_value": old_value,
        "new_value": new_value,
        "round_functions": serialize_round_functions(functions),
        **metrics,
    }


def dominates(first, second):
    """Does first strictly Pareto-dominate second?"""
    first_values = (
        first["differential_uniformity"],
        -first["nonlinearity"],
        first["boomerang_uniformity"],
    )

    second_values = (
        second["differential_uniformity"],
        -second["nonlinearity"],
        second["boomerang_uniformity"],
    )

    return (
        all(a <= b for a, b in zip(first_values, second_values))
        and any(a < b for a, b in zip(first_values, second_values))
    )


def save_history(history):
    fields = [
        "iteration",
        "round",
        "input",
        "old_value",
        "new_value",
        "round_functions",
        *METRIC_NAMES,
    ]

    with open(HISTORY_CSV, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(history)


def print_metrics(metrics):
    for name in METRIC_NAMES:
        print(f"{name:32}: {metrics[name]}")


def main():
    functions, metrics = load_initial_candidate()

    incumbent = {
        "round_functions": serialize_round_functions(functions),
        **metrics,
    }

    history = [{
        "iteration": 0,
        "round": "",
        "input": "",
        "old_value": "",
        "new_value": "",
        **incumbent,
    }]

    print("INITIAL INCUMBENT")
    print_metrics(metrics)
    print(f"\nWorker processes: {WORKERS}")

    with ProcessPoolExecutor(max_workers=WORKERS) as executor:
        for iteration in range(1, MAX_ITERATIONS + 1):
            tasks = generate_mutations(functions)

            print(f"\n{'=' * 60}")
            print(f"ITERATION {iteration}")
            print(f"Evaluating {len(tasks)} mutations...")

            results = list(
                executor.map(
                    evaluate_candidate,
                    tasks,
                    chunksize=CHUNKSIZE,
                )
            )

            # Keep only candidates that dominate the current incumbent.
            improvements = [
                result for result in results
                if dominates(result, incumbent)
            ]

            print(f"Dominating candidates: {len(improvements)}")

            if not improvements:
                print("\nNo improving single-entry mutation found.")
                print("Local search converged.")
                break

            # Deterministic selection:
            # prioritize DU, then NL, then BU.
            improvements.sort(
                key=lambda candidate: (
                    candidate["differential_uniformity"],
                    -candidate["nonlinearity"],
                    candidate["boomerang_uniformity"],
                    candidate["round"],
                    candidate["input"],
                    candidate["new_value"],
                )
            )

            best = improvements[0]

            print("\nPROMOTING CANDIDATE")
            print(
                f"Mutation: round {best['round']}, "
                f"input {best['input']}, "
                f"{best['old_value']:x} -> {best['new_value']:x}"
            )
            print_metrics(best)

            functions = parse_round_functions(best["round_functions"])
            incumbent = best

            history.append({
                "iteration": iteration,
                **best,
            })

            save_history(history)

    save_history(history)

    print(f"\nSearch history saved to {HISTORY_CSV}")
    print(f"Total improvements: {len(history) - 1}")

    print("\nFINAL INCUMBENT")
    print_metrics(incumbent)


if __name__ == "__main__":
    main()
