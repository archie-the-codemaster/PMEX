
"""Analyze correlations between individual Feistel round positions
and the metrics of the resulting 8-bit permutation.

Reads feistel_experiment_results.csv.
Uses Spearman rank correlation to reduce sensitivity to scale.
"""

import csv
from collections import defaultdict
from math import sqrt
from statistics import mean


INPUT_FILE = "feistel_experiment_results.csv"

ROUND_METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
)

FINAL_METRICS = (
    "differential_uniformity",
    "nonlinearity",
    "algebraic_degree",
    "maximum_walsh_coefficient",
    "boomerang_uniformity",
)


def rank(values):
    """Calculate average ranks, handling tied values."""
    indexed = sorted(enumerate(values), key=lambda item: item[1])
    ranks = [0.0] * len(values)

    i = 0

    while i < len(indexed):
        j = i + 1

        while j < len(indexed) and indexed[j][1] == indexed[i][1]:
            j += 1

        # Average of the occupied 1-based rank positions.
        average_rank = (i + 1 + j) / 2

        for k in range(i, j):
            original_index = indexed[k][0]
            ranks[original_index] = average_rank

        i = j

    return ranks


def spearman_correlation(x, y):
    """Calculate Spearman's rank correlation coefficient."""
    if len(x) != len(y):
        raise ValueError("Input sequences must have equal lengths.")

    if len(x) < 2:
        return None

    rx = rank(x)
    ry = rank(y)

    mean_x = mean(rx)
    mean_y = mean(ry)

    numerator = sum(
        (a - mean_x) * (b - mean_y)
        for a, b in zip(rx, ry)
    )

    denominator_x = sqrt(sum((a - mean_x) ** 2 for a in rx))
    denominator_y = sqrt(sum((b - mean_y) ** 2 for b in ry))

    if denominator_x == 0 or denominator_y == 0:
        return None

    return numerator / (denominator_x * denominator_y)


def load_results(filename):
    """Load experimental results from CSV."""
    with open(filename, newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    if not rows:
        raise ValueError("The experiment CSV contains no results.")

    required_columns = {"kind", "rounds"}

    for metric in FINAL_METRICS:
        required_columns.add(metric)

    missing = required_columns - set(rows[0].keys())

    if missing:
        raise ValueError(
            f"CSV is missing required columns: {sorted(missing)}"
        )

    return rows



def analyze_position(rows, position, round_metric, final_metric):
    """Compare one round position's metric against a final metric."""
    round_column = f"round_{position}_{round_metric}"

    if round_column not in rows[0]:
        return None, 0

    x = []
    y = []

    for row in rows:
        round_value = row.get(round_column, "")

        if round_value == "":
            continue

        x.append(float(round_value))
        y.append(float(row[final_metric]))

    unique_values = len(set(x))
    correlation = spearman_correlation(x, y)

    return correlation, unique_values

def format_correlation(correlation):
    if correlation is None:
        return "undefined"

    return f"{correlation:+.3f}"

def analyze_group(kind, rounds, rows):
    """Analyze every individual round position in one candidate group."""
    headers = [
        "Round position",
        "Round metric",
        "Unique",
        *FINAL_METRICS,
    ]

    print(f"\n=== {kind.upper()}, {rounds} rounds ===")
    print(" | ".join(f"{header:>28}" for header in headers))
    print("-" * (31 * len(headers)))

    for position in range(1, rounds + 1):
        for round_metric in ROUND_METRICS:
            correlations = []
            unique_count = 0

            for final_metric in FINAL_METRICS:
                correlation, unique_values = analyze_position(
                    rows,
                    position,
                    round_metric,
                    final_metric,
                )

                correlations.append(
                format_correlation(correlation)
                )
                unique_count = unique_values

            values = [
                str(position),
                round_metric,
                str(unique_count),
                *correlations,
            ]

            print(
                " | ".join(
                    f"{value:>28}" for value in values
                )
            )



def main():
    results = load_results(INPUT_FILE)

    groups = defaultdict(list)

    for row in results:
        key = (row["kind"], int(row["rounds"]))
        groups[key].append(row)

    for (kind, rounds), rows in sorted(groups.items()):
        analyze_group(kind, rounds, rows)


if __name__ == "__main__":
    main()
