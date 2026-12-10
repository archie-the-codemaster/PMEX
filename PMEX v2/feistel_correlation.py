
"""Analyze correlations between round-function and Feistel metrics."""

import csv
from collections import defaultdict
from math import sqrt
from statistics import mean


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

        average_rank = (i + 1 + j) / 2

        for k in range(i, j):
            original_index = indexed[k][0]
            ranks[original_index] = average_rank

        i = j

    return ranks


def spearman_correlation(x, y):
    """Calculate Spearman's rank correlation coefficient."""
    if len(x) != len(y):
        raise ValueError("x and y must have equal lengths")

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

    denominator_x = sqrt(
        sum((a - mean_x) ** 2 for a in rx)
    )

    denominator_y = sqrt(
        sum((b - mean_y) ** 2 for b in ry)
    )

    if denominator_x == 0 or denominator_y == 0:
        return None

    return numerator / (denominator_x * denominator_y)


def load_results(filename):
    with open(filename, newline="") as file:
        return list(csv.DictReader(file))


def analyze_candidate(row):
    rounds = int(row["rounds"])

    result = {}

    for metric in ROUND_METRICS:
        values = [
            float(row[f"round_{index}_{metric}"])
            for index in range(1, rounds + 1)
        ]

        result[f"mean_{metric}"] = mean(values)
        result[f"worst_{metric}"] = (
            max(values)
            if metric != "nonlinearity"
            else min(values)
        )

    return result


def main():
    results = load_results("feistel_experiment_results.csv")

    groups = defaultdict(list)

    for row in results:
        key = (row["kind"], int(row["rounds"]))
        groups[key].append(row)

    for (kind, rounds), rows in sorted(groups.items()):
        print(f"\n=== {kind.upper()}, {rounds} ROUNDS ===")

        if len(rows) < 2:
            continue

        candidate_metrics = [
            analyze_candidate(row)
            for row in rows
        ]

        for round_metric in ROUND_METRICS:
            for aggregation in ("mean", "worst"):
                source = f"{aggregation}_{round_metric}"

                x = [
                    candidate[source]
                    for candidate in candidate_metrics
                ]

                for final_metric in FINAL_METRICS:
                    y = [
                        float(row[final_metric])
                        for row in rows
                    ]

                    correlation = spearman_correlation(x, y)

                    if correlation is None:
                        continue

                    print(
                        f"{source:42} -> "
                        f"{final_metric:30} "
                        f"rho={correlation:+.3f}"
                    )


if __name__ == "__main__":
    main()
