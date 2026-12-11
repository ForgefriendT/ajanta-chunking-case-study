"""
STEP 2 - Working demo: build all three chunk indexes and compare them
======================================================================
This is a small, real version of what the Ajanta safety team did:

    1. Load 4 invented cement-plant SOPs        (data/sample_sops/)
    2. Chunk them with S1 Fixed, S2 Recursive and S3 Heading-aware
    3. Audit chunk boundaries                    (same 3 defects as Table 85.3)
    4. Show a live example of a fixed cut through a procedure (Task 85.1 a)
    5. Ask 8 test questions with top-k search    (same idea as Table 85.2)
    6. Repeat with a token-matched budget        (the fair test from Task 85.5)

No LLM or internet is needed: we measure what the LLM WOULD receive. If a
required step is not in the retrieved text, the LLM cannot include it.

Run it:   python step2_chunking_demo.py
Output:   printed on screen + outputs/step2_demo_results.md + outputs/chunks_*.txt
"""

from chunking_lab import settings
from chunking_lab.boundary_auditor import ALL_DEFECT_NAMES, count_defects_for_all_chunks
from chunking_lab.corpus_loader import load_all_sops_as_one_word_list
from chunking_lab.fixed_chunker import split_into_fixed_size_chunks
from chunking_lab.heading_aware_chunker import split_into_heading_aware_chunks
from chunking_lab.keyword_search import KeywordSearchEngine
from chunking_lab.recursive_chunker import split_into_recursive_chunks
from chunking_lab.table_printer import make_markdown_table, percent
from data.demo_questions import DEMO_QUESTIONS

report_sections = []


def add_to_report(title: str, body: str) -> None:
    text = f"## {title}\n\n{body}\n"
    print(text)
    report_sections.append(text)


# ---------------------------------------------------------------------------
# 1 + 2. Load the SOPs and build the three chunk indexes
# ---------------------------------------------------------------------------
def build_all_three_chunk_indexes(all_words):
    return {
        "S1 Fixed": split_into_fixed_size_chunks(all_words, settings.DEMO_FIXED_CHUNK_SIZE_TOKENS),
        "S2 Recursive": split_into_recursive_chunks(all_words, settings.DEMO_RECURSIVE_MAX_CHUNK_TOKENS,
                                                    settings.DEMO_RECURSIVE_OVERLAP_TOKENS),
        "S3 Heading-aware": split_into_heading_aware_chunks(all_words,
                                                            settings.DEMO_HEADING_AWARE_MAX_SECTION_TOKENS),
    }


def save_every_chunk_to_a_text_file(strategy_name, chunks):
    """So you can open outputs/chunks_S1_Fixed.txt and SEE every chunk."""
    file_name = "chunks_" + strategy_name.replace(" ", "_").replace("-", "_") + ".txt"
    lines = []
    for chunk in chunks:
        lines.append(f"===== {strategy_name} | chunk {chunk.chunk_number} | {chunk.token_count} tokens "
                     f"| SOPs inside: {len(chunk.sop_titles_inside)} =====")
        lines.append(chunk.full_text)
        lines.append("")
    (settings.OUTPUT_FOLDER / file_name).write_text("\n".join(lines), encoding="utf-8")


def describe_chunk_sizes(indexes):
    rows = []
    for strategy_name, chunks in indexes.items():
        sizes = [chunk.token_count for chunk in chunks]
        rows.append([strategy_name, len(chunks), f"{sum(sizes) / len(sizes):.1f}", min(sizes), max(sizes)])
    add_to_report("Demo 1 - Chunks created (1 word = 1 token)",
                  make_markdown_table(["Strategy", "Chunks", "Avg tokens", "Smallest", "Largest"], rows))


# ---------------------------------------------------------------------------
# 3. Boundary audit (same defects as Table 85.3, but for all three strategies)
# ---------------------------------------------------------------------------
def audit_boundaries_of_all_strategies(indexes, all_words):
    rows = []
    for strategy_name, chunks in indexes.items():
        defect_counts = count_defects_for_all_chunks(chunks, all_words)
        rows.append([strategy_name] + [f"{defect_counts[name]} ({percent(defect_counts[name] / len(chunks), 0)})"
                                       for name in ALL_DEFECT_NAMES])
    add_to_report("Demo 2 - Boundary audit of every chunk",
                  make_markdown_table(["Strategy"] + ALL_DEFECT_NAMES, rows))


# ---------------------------------------------------------------------------
# 4. Live example for Task 85.1 (a): a fixed cut that splits a numbered procedure
# ---------------------------------------------------------------------------
def show_a_fixed_cut_inside_a_steps_section(fixed_chunks):
    for left_chunk, right_chunk in zip(fixed_chunks, fixed_chunks[1:]):
        last_word, first_word = left_chunk.words[-1], right_chunk.words[0]
        cut_is_inside_steps = (last_word.sop_title == first_word.sop_title
                               and last_word.section_title == first_word.section_title == "4. Steps")
        if cut_is_inside_steps:
            end_of_left = " ".join(word.text for word in left_chunk.words[-18:])
            start_of_right = " ".join(word.text for word in right_chunk.words[:18])
            body = (f"SOP: **{last_word.sop_title}**, section **4. Steps**\n\n"
                    f"- End of chunk {left_chunk.chunk_number}: `... {end_of_left}`\n"
                    f"- Start of chunk {right_chunk.chunk_number}: `{start_of_right} ...`\n\n"
                    f"The procedure is now spread over two chunks. If the search returns only one of them, "
                    f"the answer will be missing steps.")
            add_to_report("Demo 3 - Live example: S1 cuts a 7-step procedure in two (Task 85.1 a)", body)
            return


# ---------------------------------------------------------------------------
# 5 + 6. Ask the test questions and measure what the LLM would receive
# ---------------------------------------------------------------------------
def check_one_answer_context(retrieved_chunks, test):
    """Return (is_complete, has_blended_chunk, has_unlabelled_other_sop_text, missing_phrases)."""
    words_from_correct_sop = [word.text for chunk in retrieved_chunks for word in chunk.words
                              if word.sop_title.startswith(test["correct_sop"])]
    correct_sop_text = " ".join(words_from_correct_sop).lower()
    missing_phrases = [phrase for phrase in test["must_contain"] if phrase not in correct_sop_text]

    has_blended_chunk = any(len(chunk.sop_titles_inside) > 1 for chunk in retrieved_chunks)
    has_unlabelled_other_sop_text = any(
        not chunk.header and any(not word.sop_title.startswith(test["correct_sop"]) for word in chunk.words)
        for chunk in retrieved_chunks
    )
    return not missing_phrases, has_blended_chunk, has_unlabelled_other_sop_text, missing_phrases


def evaluate_strategies(indexes, title, retrieve):
    summary_rows, detail_rows = [], []
    for strategy_name, chunks in indexes.items():
        search_engine = KeywordSearchEngine(chunks)
        complete = blended = unlabelled = total_tokens = total_chunks = 0
        for test in DEMO_QUESTIONS:
            retrieved = retrieve(search_engine, test["question"])
            is_complete, has_blend, has_unlabelled, missing = check_one_answer_context(retrieved, test)
            complete += is_complete
            blended += has_blend
            unlabelled += has_unlabelled
            total_tokens += sum(chunk.token_count for chunk in retrieved)
            total_chunks += len(retrieved)
            detail_rows.append([strategy_name, test["question"], "yes" if is_complete else "NO",
                                ", ".join(missing) if missing else "-"])
        n = len(DEMO_QUESTIONS)
        summary_rows.append([strategy_name, f"{complete}/{n} ({percent(complete / n, 0)})",
                             f"{n - complete}/{n}", f"{blended}/{n}", f"{unlabelled}/{n}",
                             f"{total_chunks / n:.1f}", f"{total_tokens / n:.0f}"])

    add_to_report(title, make_markdown_table(
        ["Strategy", "Complete context", "Missing info", "Blended chunk retrieved",
         "Unlabelled other-SOP text", "Chunks used", "Avg context tokens"], summary_rows))
    return detail_rows


if __name__ == "__main__":
    print("=" * 78)
    print("STEP 2 - Working demo on 4 sample SOPs")
    print("=" * 78 + "\n")
    settings.OUTPUT_FOLDER.mkdir(exist_ok=True)

    all_words = load_all_sops_as_one_word_list(settings.SAMPLE_SOP_FOLDER)
    print(f"Loaded {len(all_words)} words from {settings.SAMPLE_SOP_FOLDER.name}/\n")

    indexes = build_all_three_chunk_indexes(all_words)
    for strategy_name, chunks in indexes.items():
        save_every_chunk_to_a_text_file(strategy_name, chunks)

    describe_chunk_sizes(indexes)
    audit_boundaries_of_all_strategies(indexes, all_words)
    show_a_fixed_cut_inside_a_steps_section(indexes["S1 Fixed"])

    top_k_details = evaluate_strategies(
        indexes, f"Demo 4 - Same k for everyone (k = {settings.DEMO_TOP_K}), like the case study",
        lambda engine, question: engine.search_top_k(question, settings.DEMO_TOP_K))

    evaluate_strategies(
        indexes, f"Demo 5 - Token-matched: every strategy gets the same {settings.DEMO_TOKEN_BUDGET}-token budget",
        lambda engine, question: engine.search_within_token_budget(question, settings.DEMO_TOKEN_BUDGET))

    add_to_report("Demo 6 - Per-question detail (same k)",
                  make_markdown_table(["Strategy", "Question", "Complete?", "Missing phrases"], top_k_details))

    output_file = settings.OUTPUT_FOLDER / "step2_demo_results.md"
    output_file.write_text("# Step 2 - Working demo results\n\n" + "\n".join(report_sections), encoding="utf-8")
    print(f"Saved: {output_file.relative_to(settings.PROJECT_FOLDER)} and outputs/chunks_*.txt")
