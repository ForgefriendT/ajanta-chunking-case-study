"""
STEP 1 - Case study calculations (Tasks 85.2, 85.3 and 85.5)
=============================================================
Uses ONLY the numbers given in the exam question (chunking_lab/case_study_data.py)
and prints every calculation, step by step, so each answer can be checked by hand.

Run it:   python step1_case_study_calculations.py
Output:   printed on screen + saved to outputs/step1_case_study_results.md
"""

from chunking_lab import settings
from chunking_lab.case_study_data import (
    STRATEGY_NAMES,
    TABLE_85_1_STRATEGIES,
    TABLE_85_2_RESULTS,
    TABLE_85_3_S1_BOUNDARY_DEFECTS,
    TABLE_85_3_S1_TOTAL_CHUNKS,
)
from chunking_lab.statistics_helpers import fisher_exact_test_p_value, wilson_confidence_interval
from chunking_lab.table_printer import make_markdown_table, percent, rupees

TOTAL_QUESTIONS = settings.CASE_STUDY_NUMBER_OF_QUESTIONS
report_sections = []   # every result is added here, then saved to one Markdown file


def add_to_report(title: str, body: str) -> None:
    text = f"## {title}\n\n{body}\n"
    print(text)
    report_sections.append(text)


# ---------------------------------------------------------------------------
# Task 85.2 (a) - Percentage of S1 chunks with each boundary defect
# Formula: defect percentage = defective chunks / total S1 chunks x 100
# ---------------------------------------------------------------------------
def calculate_boundary_defect_percentages():
    rows = []
    for defect_name, defective_chunks in TABLE_85_3_S1_BOUNDARY_DEFECTS.items():
        share = defective_chunks / TABLE_85_3_S1_TOTAL_CHUNKS
        rows.append([defect_name, f"{defective_chunks:,}",
                     f"{defective_chunks:,} / {TABLE_85_3_S1_TOTAL_CHUNKS:,}", percent(share, 2)])
    add_to_report("Task 85.2 (a) - Boundary defects in the 9,800 S1 chunks",
                  make_markdown_table(["Defect", "Chunks", "Calculation", "Percentage"], rows))


# ---------------------------------------------------------------------------
# Task 85.2 (b) - How often does a defective chunk reach the LLM?
# The LLM reads 5 chunks per question. If a share p of chunks is defective,
# the chance that AT LEAST ONE of the 5 is defective = 1 - (1 - p) ^ 5
# (simple estimate that treats the 5 chunks as random picks)
# ---------------------------------------------------------------------------
def estimate_chance_a_defective_chunk_reaches_the_llm():
    k = settings.CASE_STUDY_TOP_K
    rows = []
    for defect_name, defective_chunks in TABLE_85_3_S1_BOUNDARY_DEFECTS.items():
        share = defective_chunks / TABLE_85_3_S1_TOTAL_CHUNKS
        chance = 1 - (1 - share) ** k
        rows.append([defect_name, percent(share, 2), f"1 - (1 - {share:.4f})^{k}", percent(chance)])
    add_to_report("Task 85.2 (b) - Chance that at least one of the 5 retrieved S1 chunks has the defect",
                  make_markdown_table(["Defect", "Share of chunks", "Calculation", "Chance per question"], rows))

    # Sanity check: with 310 SOP files joined, there are only 309 joins between files.
    # Each join can fall inside at most one chunk, so at most 309 chunks can span two SOPs.
    possible_joins = 310 - 1
    add_to_report("Task 85.2 - Data sanity check",
                  f"310 SOPs joined into one text have only {possible_joins} joins between files, so at most "
                  f"{possible_joins} fixed chunks can contain two SOPs. The audit reports 410. Possible reasons: "
                  f"some files hold more than one SOP, or the audit also counted cross-references "
                  f"(e.g. 'see SOP-027'). This should be checked with the safety team.")


# ---------------------------------------------------------------------------
# Task 85.3 (a) - Error rates and relative reduction
# Formula: error rate         = wrong answers / 90
#          relative reduction = (S1 errors - S3 errors) / S1 errors
# ---------------------------------------------------------------------------
def calculate_error_rates_and_reductions():
    rows = []
    for code, results in TABLE_85_2_RESULTS.items():
        missing, mixed = results["missing_step_answers"], results["mixed_sop_answers"]
        rows.append([f"{code} {STRATEGY_NAMES[code]}",
                     f"{missing}/{TOTAL_QUESTIONS} = {percent(missing / TOTAL_QUESTIONS)}",
                     f"{mixed}/{TOTAL_QUESTIONS} = {percent(mixed / TOTAL_QUESTIONS)}",
                     f"{missing + mixed}/{TOTAL_QUESTIONS} = {percent((missing + mixed) / TOTAL_QUESTIONS)}"])
    add_to_report("Task 85.3 (a) - Error rate of each strategy",
                  make_markdown_table(["Strategy", "Missing-step rate", "Mixed-SOP rate",
                                       "Either error (upper bound)"], rows))

    reduction_rows = []
    for error_key, error_label in [("missing_step_answers", "Missing step"),
                                   ("mixed_sop_answers", "Mixed SOP")]:
        for from_code, to_code in [("S1", "S3"), ("S1", "S2"), ("S2", "S3")]:
            before = TABLE_85_2_RESULTS[from_code][error_key]
            after = TABLE_85_2_RESULTS[to_code][error_key]
            reduction = (before - after) / before
            reduction_rows.append([error_label, f"{from_code} -> {to_code}",
                                   f"({before} - {after}) / {before}", percent(reduction)])
    add_to_report("Task 85.3 (a) - Relative reduction in errors",
                  make_markdown_table(["Error type", "Change", "Calculation", "Relative reduction"],
                                      reduction_rows))


# ---------------------------------------------------------------------------
# Task 85.3 (b) - Monthly input cost
# Formula: monthly tokens = questions per month x average prompt tokens
#          monthly cost   = monthly tokens / 1,000,000 x Rs. 30
# ---------------------------------------------------------------------------
def calculate_monthly_cost():
    rows, monthly_cost = [], {}
    for code, results in TABLE_85_2_RESULTS.items():
        monthly_tokens = settings.QUESTIONS_PER_MONTH * results["average_prompt_tokens"]
        cost = monthly_tokens / 1_000_000 * settings.RUPEES_PER_MILLION_INPUT_TOKENS
        monthly_cost[code] = cost
        rows.append([f"{code} {STRATEGY_NAMES[code]}", f"{results['average_prompt_tokens']:,}",
                     f"{monthly_tokens:,}", f"{monthly_tokens / 1_000_000:.2f}",
                     rupees(cost), rupees(cost / settings.QUESTIONS_PER_MONTH * 1000),
                     rupees(cost * 12)])
    add_to_report("Task 85.3 (b) - Monthly input cost (15,000 questions, Rs. 30 per million tokens)",
                  make_markdown_table(["Strategy", "Prompt tokens / question", "Tokens / month",
                                       "Million tokens", "Cost / month", "Cost per 1,000 questions",
                                       "Cost / year"], rows))

    # Is S3 worth it? Compare extra money with errors avoided.
    value_rows = []
    for baseline in ["S1", "S2"]:
        extra_cost = monthly_cost["S3"] - monthly_cost[baseline]
        extra_percent = extra_cost / monthly_cost[baseline]
        missing_avoided_rate = (TABLE_85_2_RESULTS[baseline]["missing_step_answers"]
                                - TABLE_85_2_RESULTS["S3"]["missing_step_answers"]) / TOTAL_QUESTIONS
        mixed_avoided_rate = (TABLE_85_2_RESULTS[baseline]["mixed_sop_answers"]
                              - TABLE_85_2_RESULTS["S3"]["mixed_sop_answers"]) / TOTAL_QUESTIONS
        missing_avoided_per_month = missing_avoided_rate * settings.QUESTIONS_PER_MONTH
        mixed_avoided_per_month = mixed_avoided_rate * settings.QUESTIONS_PER_MONTH
        total_avoided = missing_avoided_per_month + mixed_avoided_per_month
        value_rows.append([f"S3 vs {baseline}", rupees(extra_cost), percent(extra_percent),
                           f"{missing_avoided_per_month:,.0f}", f"{mixed_avoided_per_month:,.0f}",
                           f"Rs. {extra_cost / total_avoided:.3f}"])
    add_to_report("Task 85.3 (b) - Is S3 worth the extra cost?",
                  make_markdown_table(["Comparison", "Extra cost / month", "Extra %",
                                       "Missing-step answers avoided / month",
                                       "Mixed-SOP answers avoided / month",
                                       "Extra cost per bad answer avoided"], value_rows))


# ---------------------------------------------------------------------------
# Task 85.5 - Fairness: how much context did each strategy really get?
# Formula: context tokens = k x average chunk size  (5 x 300 = 1,500 etc.)
# ---------------------------------------------------------------------------
def analyse_fairness_of_the_experiment():
    k = settings.CASE_STUDY_TOP_K
    rows = []
    s1_context = k * TABLE_85_1_STRATEGIES["S1"]["average_tokens_per_chunk"]
    for code, strategy in TABLE_85_1_STRATEGIES.items():
        context = k * strategy["average_tokens_per_chunk"]
        rows.append([f"{code} {STRATEGY_NAMES[code]}", strategy["average_tokens_per_chunk"],
                     f"{k} x {strategy['average_tokens_per_chunk']} = {context:,}",
                     f"{TABLE_85_2_RESULTS[code]['average_prompt_tokens']:,}",
                     percent(context / s1_context - 1) if code != "S1" else "baseline"])
    add_to_report("Task 85.5 (a) - Context size each strategy received with k = 5",
                  make_markdown_table(["Strategy", "Avg tokens / chunk", "k x chunk size",
                                       "Reported prompt tokens", "More context than S1"], rows))

    budget_rows = []
    for budget in [1_500, 2_050]:
        for code, strategy in TABLE_85_1_STRATEGIES.items():
            chunk_size = strategy["average_tokens_per_chunk"]
            chunks_that_fit = budget // chunk_size
            budget_rows.append([f"{budget:,}", f"{code} {STRATEGY_NAMES[code]}",
                                f"{budget:,} / {chunk_size} = {budget / chunk_size:.2f}",
                                chunks_that_fit, f"{chunks_that_fit * chunk_size:,}"])
    add_to_report("Task 85.5 (b) - Token-matched design: chunks that fit in the same budget",
                  make_markdown_table(["Token budget", "Strategy", "Budget / chunk size",
                                       "Chunks retrieved (k)", "Tokens actually used"], budget_rows))

    significance_rows = []
    for error_key, error_label in [("missing_step_answers", "Missing step"),
                                   ("mixed_sop_answers", "Mixed SOP")]:
        for code in ["S1", "S2", "S3"]:
            errors = TABLE_85_2_RESULTS[code][error_key]
            low, high = wilson_confidence_interval(errors, TOTAL_QUESTIONS)
            significance_rows.append([error_label, code, f"{errors}/{TOTAL_QUESTIONS}",
                                      f"{percent(low)} to {percent(high)}"])
    add_to_report("Task 85.5 - 95% confidence range of each error rate (only 90 questions)",
                  make_markdown_table(["Error type", "Strategy", "Errors", "95% range (Wilson)"],
                                      significance_rows))

    p_value_rows = []
    for error_key, error_label in [("missing_step_answers", "Missing step"),
                                   ("mixed_sop_answers", "Mixed SOP")]:
        for a, b in [("S1", "S3"), ("S2", "S3"), ("S1", "S2")]:
            p_value = fisher_exact_test_p_value(TABLE_85_2_RESULTS[a][error_key], TOTAL_QUESTIONS,
                                                TABLE_85_2_RESULTS[b][error_key], TOTAL_QUESTIONS)
            verdict = "real difference (p < 0.05)" if p_value < 0.05 else "could be luck (p >= 0.05)"
            p_value_rows.append([error_label, f"{a} vs {b}", f"{p_value:.4f}", verdict])
    add_to_report("Task 85.5 - Is the difference bigger than luck? (Fisher exact test)",
                  make_markdown_table(["Error type", "Comparison", "p-value", "Verdict"], p_value_rows))


if __name__ == "__main__":
    print("=" * 78)
    print("STEP 1 - Ajanta Cement Works: chunking case study calculations")
    print("=" * 78 + "\n")

    calculate_boundary_defect_percentages()
    estimate_chance_a_defective_chunk_reaches_the_llm()
    calculate_error_rates_and_reductions()
    calculate_monthly_cost()
    analyse_fairness_of_the_experiment()

    settings.OUTPUT_FOLDER.mkdir(exist_ok=True)
    output_file = settings.OUTPUT_FOLDER / "step1_case_study_results.md"
    output_file.write_text("# Step 1 - Case study calculations\n\n" + "\n".join(report_sections),
                           encoding="utf-8")
    print(f"Saved: {output_file.relative_to(settings.PROJECT_FOLDER)}")
