"""
statistics_helpers.py
---------------------
Two small statistics tools used for Task 85.5 ("is the experiment fair / trustworthy?").

1. wilson_confidence_interval(errors, total)
       With only 90 questions, "19 errors" is not an exact truth. This gives the
       range the true error rate probably lies in (95% confidence).

2. fisher_exact_test_p_value(errors_a, total_a, errors_b, total_b)
       Answers: "could S1 and S3 really be equally good, and the difference
       19 vs 5 just be luck?" A p-value below 0.05 means "very unlikely to be luck".
"""

import math


def wilson_confidence_interval(errors: int, total: int, z_score: float = 1.96) -> tuple[float, float]:
    observed_rate = errors / total
    denominator = 1 + z_score ** 2 / total
    centre = (observed_rate + z_score ** 2 / (2 * total)) / denominator
    margin = (z_score / denominator) * math.sqrt(
        observed_rate * (1 - observed_rate) / total + z_score ** 2 / (4 * total ** 2)
    )
    return max(0.0, centre - margin), min(1.0, centre + margin)


def fisher_exact_test_p_value(errors_a: int, total_a: int, errors_b: int, total_b: int) -> float:
    """Two-sided Fisher exact test on a 2x2 table (errors vs correct, strategy A vs B)."""
    total_errors = errors_a + errors_b
    grand_total = total_a + total_b

    def probability_of_table(errors_in_a):
        return (math.comb(total_a, errors_in_a) * math.comb(total_b, total_errors - errors_in_a)
                / math.comb(grand_total, total_errors))

    observed_probability = probability_of_table(errors_a)
    lowest_possible = max(0, total_errors - total_b)
    highest_possible = min(total_a, total_errors)
    p_value = sum(
        probability_of_table(x)
        for x in range(lowest_possible, highest_possible + 1)
        if probability_of_table(x) <= observed_probability * (1 + 1e-9)
    )
    return min(1.0, p_value)
