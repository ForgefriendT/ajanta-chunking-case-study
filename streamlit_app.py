"""
streamlit_app.py - the interactive website for this case study
==============================================================
Run it on your laptop:      streamlit run streamlit_app.py
Deploy it for free:         share.streamlit.io  (see README, section "Website")

The app has 7 tabs:
    1. Overview          - the story and the recommendation
    2. Case Study Maths  - Tasks 85.2 and 85.3 (a) with charts
    3. Cost Calculator   - Task 85.3 (b), with sliders you can move
    4. Chunking Lab      - cut the sample SOPs yourself and see the bad cuts (Task 85.1)
    5. Ask a Question    - see which chunks each strategy finds (Task 85.4)
    6. Fairness          - Task 85.5
    7. Viva Prep         - the most important questions

It uses the SAME helper library (chunking_lab/) as the command-line scripts.
"""

import altair as alt
import pandas as pd
import streamlit as st

from chunking_lab import settings
from chunking_lab.boundary_auditor import ALL_DEFECT_NAMES, find_defects_in_chunk
from chunking_lab.case_study_data import (
    STRATEGY_NAMES,
    TABLE_85_1_STRATEGIES,
    TABLE_85_2_RESULTS,
    TABLE_85_3_S1_BOUNDARY_DEFECTS,
    TABLE_85_3_S1_TOTAL_CHUNKS,
)
from chunking_lab.corpus_loader import load_all_sops_as_one_word_list
from chunking_lab.fixed_chunker import split_into_fixed_size_chunks
from chunking_lab.heading_aware_chunker import split_into_heading_aware_chunks
from chunking_lab.keyword_search import KeywordSearchEngine
from chunking_lab.recursive_chunker import split_into_recursive_chunks
from chunking_lab.statistics_helpers import fisher_exact_test_p_value, wilson_confidence_interval
from data.demo_questions import DEMO_QUESTIONS

# ---------------------------------------------------------------------------
# Page setup and shared look
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Chunking Strategies - Ajanta Cement Works", page_icon="✂️", layout="wide")

STRATEGY_COLOURS = {"S1 Fixed": "#257de0", "S2 Recursive": "#f47230", "S3 Heading-aware": "#00b894"}
STRATEGY_LABELS = [f"{code} {name}" for code, name in STRATEGY_NAMES.items()]   # "S1 Fixed", ...
TOTAL_QUESTIONS = settings.CASE_STUDY_NUMBER_OF_QUESTIONS


def draw_strategy_bar_chart(table: pd.DataFrame, value_column: str, value_format: str, title: str):
    """One bar per strategy, always the same colour per strategy, value written on each bar."""
    # Copy into two simple column names: names with dots or brackets confuse the chart library.
    chart_data = pd.DataFrame({"strategy": table["Strategy"], "value": table[value_column]})
    colour_scale = alt.Scale(domain=list(STRATEGY_COLOURS), range=list(STRATEGY_COLOURS.values()))
    base = alt.Chart(chart_data).encode(
        y=alt.Y("strategy:N", sort=STRATEGY_LABELS, title=None, axis=alt.Axis(labelOverlap=False, labelLimit=160)),
        x=alt.X("value:Q", title=None, axis=alt.Axis(grid=True, gridOpacity=0.3, format=value_format)),
    )
    bars = base.mark_bar(cornerRadiusEnd=4).encode(
        color=alt.Color("strategy:N", scale=colour_scale, legend=None),
        tooltip=[alt.Tooltip("strategy:N", title="Strategy"),
                 alt.Tooltip("value:Q", title=value_column, format=value_format)],
    )
    labels = base.mark_text(align="left", dx=5, color="#1d1f23").encode(
        text=alt.Text("value:Q", format=value_format))
    st.altair_chart((bars + labels).properties(title=title, height=170), use_container_width=True)


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("✂️ Comparing Chunking Strategies on Cement Plant Safety SOPs")
st.caption("LLMs, RAG & Agentic AI · Case Study 65 (Tasks 85.1–85.5) · "
           "Fauzan Baig · Roll No. 150096724092 · B.Tech CSE Sem 5 · Cohort: Elon Musk")

tab_overview, tab_maths, tab_cost, tab_lab, tab_ask, tab_fair, tab_viva = st.tabs(
    ["🏠 Overview", "📊 Case Study Maths", "💰 Cost Calculator", "✂️ Chunking Lab",
     "🔍 Ask a Question", "⚖️ Fairness", "🎓 Viva Prep"])

# ===========================================================================
# TAB 1 - Overview
# ===========================================================================
with tab_overview:
    col_problem, col_cause, col_fix = st.columns(3)
    col_problem.warning("**Problem**\n\nThe plant's safety chatbot sometimes **leaves out a step** or "
                        "**mixes the PPE of two procedures**.")
    col_cause.info("**Cause**\n\nBefore searching, the 310 SOPs are cut into chunks. "
                   "Cutting in the wrong places breaks procedures apart.")
    col_fix.success("**Fix**\n\nCut along the SOP's own numbered sections and label every chunk "
                    "with its SOP title (strategy **S3**).")

    st.subheader("How a RAG chatbot works")
    st.markdown("📄 **310 SOP files** → ✂️ **cut into chunks** *(what we compare)* → 🔢 **embedding** "
                "→ 🔍 **find the best 5 chunks** → 🤖 **LLM writes the answer from those 5**")
    st.info("💡 The LLM can only use what is inside the 5 chunks it is given. "
            "If a step is in a chunk that wasn't found, the answer **will** miss that step.")

    st.subheader("Result in four numbers")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Missing-step answers", "5.6%", "-15.5 pts vs S1", delta_color="inverse")
    m2.metric("Mixed-SOP answers", "2.2%", "-10.0 pts vs S1", delta_color="inverse")
    m3.metric("Recall@5", "0.86", "+0.24 vs S1")
    m4.metric("Monthly input cost", "Rs. 922.50", "+Rs. 247.50 vs S1", delta_color="inverse")

    st.success("### ✅ Recommendation: adopt S3 Heading-aware chunking\n"
               "It cuts missing-step answers by **73.7%** and mixed-SOP answers by **81.8%** "
               "for about **Rs. 0.065 per bad answer avoided**. Confirm it with a token-matched re-run "
               "and an expert-graded pilot (see the Fairness tab).")

    st.subheader("The three strategies (Table 85.1)")
    st.dataframe(pd.DataFrame([
        {"Strategy": f"{code} {STRATEGY_NAMES[code]}", "Rule": row["rule"],
         "Chunks created": row["chunks_created"], "Avg tokens / chunk": row["average_tokens_per_chunk"]}
        for code, row in TABLE_85_1_STRATEGIES.items()]), hide_index=True, use_container_width=True)

# ===========================================================================
# TAB 2 - Case study maths (Tasks 85.2 and 85.3 a)
# ===========================================================================
with tab_maths:
    st.header("Task 85.2 (a): boundary defects in the 9,800 S1 chunks")
    st.markdown("Formula: `defect % = defective chunks ÷ 9,800 × 100`. "
                "The last column is the chance that at least one of the 5 retrieved chunks has the defect: "
                "`1 − (1 − share)^5`.")
    defect_rows = []
    for defect_name, defective_chunks in TABLE_85_3_S1_BOUNDARY_DEFECTS.items():
        share = defective_chunks / TABLE_85_3_S1_TOTAL_CHUNKS
        defect_rows.append({"Defect": defect_name, "Chunks": defective_chunks,
                            "Percentage": f"{share:.2%}",
                            "Chance in top 5": f"{1 - (1 - share) ** settings.CASE_STUDY_TOP_K:.1%}"})
    st.dataframe(pd.DataFrame(defect_rows), hide_index=True, use_container_width=True)
    st.caption("⚠️ Sanity check: 310 SOPs joined together have only 309 joins, so at most 309 chunks can contain "
               "two SOPs, but the audit reports 410. This data should be checked with the safety team.")

    st.header("Task 85.3 (a): error rates and relative reduction")
    results_table = pd.DataFrame([
        {"Strategy": f"{code} {STRATEGY_NAMES[code]}",
         "Missing-step rate": row["missing_step_answers"] / TOTAL_QUESTIONS,
         "Mixed-SOP rate": row["mixed_sop_answers"] / TOTAL_QUESTIONS,
         "Recall@5": row["recall_at_5"], "Faithfulness": row["faithfulness"]}
        for code, row in TABLE_85_2_RESULTS.items()])

    left, right = st.columns(2)
    with left:
        draw_strategy_bar_chart(results_table, "Missing-step rate", ".1%", "Missing-step answers (lower is better)")
        draw_strategy_bar_chart(results_table, "Recall@5", ".2f", "Recall@5 (higher is better)")
    with right:
        draw_strategy_bar_chart(results_table, "Mixed-SOP rate", ".1%", "Mixed-SOP answers (lower is better)")
        draw_strategy_bar_chart(results_table, "Faithfulness", ".2f", "Faithfulness (higher is better)")

    reduction_rows = []
    for error_key, error_label in [("missing_step_answers", "Missing step"), ("mixed_sop_answers", "Mixed SOP")]:
        row = {"Error type": error_label}
        for before, after in [("S1", "S2"), ("S2", "S3"), ("S1", "S3")]:
            b, a = TABLE_85_2_RESULTS[before][error_key], TABLE_85_2_RESULTS[after][error_key]
            row[f"{before} → {after}"] = f"({b} − {a}) ÷ {b} = {(b - a) / b:.1%}"
        reduction_rows.append(row)
    st.markdown("Formula: `relative reduction = (errors before − errors after) ÷ errors before`")
    st.dataframe(pd.DataFrame(reduction_rows), hide_index=True, use_container_width=True)

# ===========================================================================
# TAB 3 - Cost calculator (Task 85.3 b)
# ===========================================================================
with tab_cost:
    st.header("Task 85.3 (b): monthly input cost")
    slider_left, slider_right = st.columns(2)
    questions_per_month = slider_left.slider("Questions per month", 1_000, 100_000,
                                             settings.QUESTIONS_PER_MONTH, step=1_000)
    rupees_per_million = slider_right.slider("Rupees per million input tokens", 5, 200,
                                             settings.RUPEES_PER_MILLION_INPUT_TOKENS)
    st.markdown("Formula: `monthly cost = questions × prompt tokens ÷ 1,000,000 × price`")

    cost_rows, monthly_cost = [], {}
    for code, row in TABLE_85_2_RESULTS.items():
        tokens_per_month = questions_per_month * row["average_prompt_tokens"]
        monthly_cost[code] = tokens_per_month / 1_000_000 * rupees_per_million
        cost_rows.append({"Strategy": f"{code} {STRATEGY_NAMES[code]}",
                          "Prompt tokens / question": row["average_prompt_tokens"],
                          "Tokens / month": tokens_per_month,
                          "Cost / month (Rs.)": round(monthly_cost[code], 2),
                          "Cost / year (Rs.)": round(monthly_cost[code] * 12, 2)})
    cost_table = pd.DataFrame(cost_rows)
    st.dataframe(cost_table, hide_index=True, use_container_width=True)
    draw_strategy_bar_chart(cost_table, "Cost / month (Rs.)", ",.2f", "Monthly input cost (Rs.)")

    st.subheader("Is S3 worth the extra cost?")
    extra_cost = monthly_cost["S3"] - monthly_cost["S1"]
    errors_avoided_per_question = ((19 - 5) + (11 - 2)) / TOTAL_QUESTIONS
    bad_answers_avoided = errors_avoided_per_question * questions_per_month
    c1, c2, c3 = st.columns(3)
    c1.metric("Extra cost per month (S3 vs S1)", f"Rs. {extra_cost:,.2f}")
    c2.metric("Bad answers avoided per month", f"{bad_answers_avoided:,.0f}")
    c3.metric("Cost per bad answer avoided", f"Rs. {extra_cost / bad_answers_avoided:.3f}")
    st.success("**Yes.** One missed isolation step before kiln entry, or the wrong PPE near 800 °C hot meal, "
               "can cause a serious injury. The extra token cost is tiny compared with that risk.")

# ===========================================================================
# TAB 4 - Chunking lab (Task 85.1) - cut the sample SOPs live
# ===========================================================================
@st.cache_resource
def load_sample_words():
    return load_all_sops_as_one_word_list(settings.SAMPLE_SOP_FOLDER)


def build_chunks(strategy: str, fixed_size: int, recursive_size: int, overlap: int, heading_limit: int):
    words = load_sample_words()
    if strategy == "S1 Fixed":
        return split_into_fixed_size_chunks(words, fixed_size)
    if strategy == "S2 Recursive":
        return split_into_recursive_chunks(words, recursive_size, overlap)
    return split_into_heading_aware_chunks(words, heading_limit)


with tab_lab:
    st.header("Chunking Lab: cut 4 sample SOPs yourself")
    st.caption("The 4 SOPs are invented for teaching. Sizes are scaled down ~5× (300 → 60) because they are short. "
               "1 word is counted as 1 token.")

    with st.expander("📄 Look at the sample SOPs first"):
        for sop_file in sorted(settings.SAMPLE_SOP_FOLDER.glob("*.md")):
            st.markdown(f"**{sop_file.name}**")
            st.code(sop_file.read_text(encoding="utf-8"), language="markdown")

    settings_col, results_col = st.columns([1, 2])
    with settings_col:
        chosen_strategy = st.radio("Strategy", list(STRATEGY_COLOURS), horizontal=False)
        fixed_size = st.slider("S1 chunk size (tokens)", 20, 150, settings.DEMO_FIXED_CHUNK_SIZE_TOKENS, 5)
        recursive_size = st.slider("S2 max chunk size (tokens)", 20, 150, settings.DEMO_RECURSIVE_MAX_CHUNK_TOKENS, 5)
        overlap = st.slider("S2 overlap (tokens)", 0, 30, settings.DEMO_RECURSIVE_OVERLAP_TOKENS)
        heading_limit = st.slider("S3 max section size (tokens)", 40, 250, settings.DEMO_HEADING_AWARE_MAX_SECTION_TOKENS, 10)

    chunks = build_chunks(chosen_strategy, fixed_size, recursive_size, overlap, heading_limit)
    all_words = load_sample_words()
    defects_per_chunk = [find_defects_in_chunk(chunk, all_words) for chunk in chunks]

    with results_col:
        a, b, c, d = st.columns(4)
        a.metric("Chunks", len(chunks))
        b.metric("Start mid-sentence", sum(ALL_DEFECT_NAMES[0] in d_ for d_ in defects_per_chunk))
        c.metric("Two sections", sum(ALL_DEFECT_NAMES[1] in d_ for d_ in defects_per_chunk))
        d.metric("Two SOPs", sum(ALL_DEFECT_NAMES[2] in d_ for d_ in defects_per_chunk))
        only_bad = st.checkbox("Show only chunks with a defect")

        for chunk, defects in zip(chunks, defects_per_chunk):
            if only_bad and not defects:
                continue
            badge = "🔴 " + " · ".join(defects) if defects else "🟢 clean"
            with st.container(border=True):
                st.markdown(f"**Chunk {chunk.chunk_number}** · {chunk.token_count} tokens · {badge}")
                st.text(chunk.full_text)

# ===========================================================================
# TAB 5 - Ask a question (Task 85.4): what does each strategy retrieve?
# ===========================================================================
def check_completeness(retrieved_chunks, test):
    correct_sop_text = " ".join(word.text for chunk in retrieved_chunks for word in chunk.words
                                if word.sop_title.startswith(test["correct_sop"])).lower()
    return [phrase for phrase in test["must_contain"] if phrase not in correct_sop_text]


with tab_ask:
    st.header("Ask a question: what would the LLM receive?")
    st.caption("Search uses BM25 keyword scoring (stand-in for the embedding model). No LLM is called; we show the "
               "exact chunks the LLM would get. Uses the default demo sizes.")

    question_options = [q["question"] for q in DEMO_QUESTIONS] + ["✏️ Type my own question"]
    picked = st.selectbox("Pick a test question", question_options)
    question = st.text_input("Your question", "What PPE is needed for kiln entry?") \
        if picked == question_options[-1] else picked
    test = next((q for q in DEMO_QUESTIONS if q["question"] == question), None)

    mode = st.radio("Retrieval rule", ["Same k for everyone", "Same token budget for everyone (fair)"], horizontal=True)
    if mode.startswith("Same k"):
        top_k = st.slider("k (chunks returned)", 1, 6, settings.DEMO_TOP_K)
    else:
        budget = st.slider("Token budget", 60, 400, settings.DEMO_TOKEN_BUDGET, 10)

    strategy_columns = st.columns(3)
    for column, strategy in zip(strategy_columns, STRATEGY_COLOURS):
        default_chunks = build_chunks(strategy, settings.DEMO_FIXED_CHUNK_SIZE_TOKENS,
                                      settings.DEMO_RECURSIVE_MAX_CHUNK_TOKENS,
                                      settings.DEMO_RECURSIVE_OVERLAP_TOKENS,
                                      settings.DEMO_HEADING_AWARE_MAX_SECTION_TOKENS)
        engine = KeywordSearchEngine(default_chunks)
        retrieved = (engine.search_top_k(question, top_k) if mode.startswith("Same k")
                     else engine.search_within_token_budget(question, budget))
        with column:
            st.subheader(strategy)
            st.caption(f"{len(retrieved)} chunks · {sum(c.token_count for c in retrieved)} tokens")
            if test:
                missing = check_completeness(retrieved, test)
                if missing:
                    st.error("❌ Incomplete. Missing: " + ", ".join(missing))
                else:
                    st.success("✅ Everything needed reached the LLM")
            if any(len(c.sop_titles_inside) > 1 for c in retrieved):
                st.warning("⚠️ A retrieved chunk blends two SOPs")
            for rank, chunk in enumerate(retrieved, start=1):
                with st.expander(f"#{rank} · chunk {chunk.chunk_number} · {chunk.token_count} tokens", expanded=rank == 1):
                    st.text(chunk.full_text)

    st.info("💡 Try **'What PPE is needed for kiln entry?'**: S2 misses it because the PPE list never says "
            "'kiln entry'. S3's header `[SOP-014: Kiln Entry > 3. PPE]` adds those words (Task 85.4 a).")

# ===========================================================================
# TAB 6 - Fairness (Task 85.5)
# ===========================================================================
with tab_fair:
    st.header("Task 85.5: was the comparison fair?")
    st.markdown("**Partly.** Same questions, model and k = 5, but chunks have different sizes, "
                "so each LLM read a different amount of text:")
    context_table = pd.DataFrame([
        {"Strategy": f"{code} {STRATEGY_NAMES[code]}",
         "Context tokens (5 × chunk size)": settings.CASE_STUDY_TOP_K * row["average_tokens_per_chunk"]}
        for code, row in TABLE_85_1_STRATEGIES.items()])
    draw_strategy_bar_chart(context_table, "Context tokens (5 × chunk size)", ",d", "Text given to the LLM per question")
    st.warning("S3 read **36.7% more** text than S1 and **51.9% more** than S2, so part of its gain may come from "
               "reading more, not from better cutting.")

    st.subheader("Fair version: the same token budget for everyone")
    budget = st.select_slider("Token budget", options=[1_000, 1_500, 2_000, 2_050, 2_500], value=1_500)
    st.dataframe(pd.DataFrame([
        {"Strategy": f"{code} {STRATEGY_NAMES[code]}",
         "Chunks that fit (k)": budget // row["average_tokens_per_chunk"],
         "Tokens used": (budget // row["average_tokens_per_chunk"]) * row["average_tokens_per_chunk"]}
        for code, row in TABLE_85_1_STRATEGIES.items()]), hide_index=True, use_container_width=True)

    st.subheader("Is 90 questions enough? (statistics)")
    stats_rows = []
    for error_key, label in [("missing_step_answers", "Missing step"), ("mixed_sop_answers", "Mixed SOP")]:
        for a, b in [("S1", "S3"), ("S2", "S3"), ("S1", "S2")]:
            p_value = fisher_exact_test_p_value(TABLE_85_2_RESULTS[a][error_key], TOTAL_QUESTIONS,
                                                TABLE_85_2_RESULTS[b][error_key], TOTAL_QUESTIONS)
            low, high = wilson_confidence_interval(TABLE_85_2_RESULTS[b][error_key], TOTAL_QUESTIONS)
            stats_rows.append({"Error": label, "Comparison": f"{a} vs {b}", "p-value": round(p_value, 4),
                               "Verdict": "✅ real difference" if p_value < 0.05 else "❓ could be luck"})
    st.dataframe(pd.DataFrame(stats_rows), hide_index=True, use_container_width=True)
    st.caption("p-value = chance of seeing a difference this big by luck alone. Below 0.05 = significant.")

    st.subheader("One more test before adoption")
    st.success("**Expert-graded pilot:** ~200 new real questions from supervisors, every answer checked step by step "
               "by a safety officer, two weeks in shadow mode before workers rely on it.")

# ===========================================================================
# TAB 7 - Viva prep
# ===========================================================================
VIVA_QUESTIONS = [
    ("What is RAG?", "The LLM first searches our documents, then answers only from what it found, like an "
                     "open-book exam. This stops it making things up."),
    ("What is chunking and why is it needed?", "Cutting documents into small pieces. Whole manuals are too big and "
                                               "costly to send, and small pieces make search more precise."),
    ("Why does fixed chunking cause missing steps?", "It cuts every 300 tokens blindly, so a step list is split. "
                                                     "The second half has no SOP name, isn't found, and its steps never reach the LLM."),
    ("Why does S1 mix two SOPs? Fix?", "All files are joined into one text, so a chunk can hold the end of one SOP and "
                                       "the start of the next. Fix: chunk each file separately."),
    ("Why do headings help?", "A PPE list never says 'kiln entry'. The header [Kiln Entry > PPE] adds those words, so "
                              "search finds it and the LLM knows which SOP it belongs to."),
    ("Is S3 worth the extra cost?", "Yes. Rs. 247.50 more per month prevents ~3,800 unsafe answers per month."),
    ("Was the comparison fair?", "Not fully. S3 chunks are bigger, so with k = 5 it read 36.7% more text. "
                                 "Fair test: same token budget for everyone."),
    ("Problem with long sections in S3?", "They get vague, costly and may be cut off by the embedding model. "
                                          "S3 splits them between steps and keeps the header on each part."),
    ("What does overlap fix?", "Facts sitting right on a cut. It does not stop chunks mixing sections or SOPs."),
    ("Are 90 questions enough?", "Enough to show S3 beats S1 (p < 0.05), not enough to prove S3 beats S2."),
]
with tab_viva:
    st.header("🎓 Most important viva questions")
    for number, (question_text, answer_text) in enumerate(VIVA_QUESTIONS, start=1):
        with st.expander(f"{number}. {question_text}"):
            st.write(answer_text)
    st.success("If you remember one sentence: **cut along the document's structure and label every chunk; "
               "the LLM can only answer from what it is given.**")
