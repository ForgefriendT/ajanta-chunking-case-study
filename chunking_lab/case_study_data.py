"""
case_study_data.py
------------------
The three tables from the exam question, copied exactly, as plain Python
dictionaries. Nothing is calculated here - this file is only the "given data".

S1 = Fixed chunking
S2 = Recursive chunking
S3 = Heading-aware chunking
"""

STRATEGY_NAMES = {
    "S1": "Fixed",
    "S2": "Recursive",
    "S3": "Heading-aware",
}

# ---------------------------------------------------------------------------
# Table 85.1 - Chunking strategies
# ---------------------------------------------------------------------------
TABLE_85_1_STRATEGIES = {
    "S1": {
        "rule": "Fixed 300 tokens, no overlap, over all files joined into one text",
        "chunks_created": 9_800,
        "average_tokens_per_chunk": 300,
    },
    "S2": {
        "rule": "Split on paragraphs, then sentences; at most 300 tokens; 50-token overlap",
        "chunks_created": 11_900,
        "average_tokens_per_chunk": 270,
    },
    "S3": {
        "rule": "One chunk per numbered section; sections above 600 tokens split by "
                "sub-step; SOP title and section path added at the top",
        "chunks_created": 7_400,
        "average_tokens_per_chunk": 410,
    },
}

# ---------------------------------------------------------------------------
# Table 85.2 - Results on 90 questions
# ---------------------------------------------------------------------------
TABLE_85_2_RESULTS = {
    "S1": {"recall_at_5": 0.62, "missing_step_answers": 19, "mixed_sop_answers": 11,
           "faithfulness": 0.84, "average_prompt_tokens": 1_500},
    "S2": {"recall_at_5": 0.71, "missing_step_answers": 13, "mixed_sop_answers": 9,
           "faithfulness": 0.88, "average_prompt_tokens": 1_350},
    "S3": {"recall_at_5": 0.86, "missing_step_answers": 5, "mixed_sop_answers": 2,
           "faithfulness": 0.93, "average_prompt_tokens": 2_050},
}

# ---------------------------------------------------------------------------
# Table 85.3 - Boundary audit of the 9,800 S1 chunks
# ---------------------------------------------------------------------------
TABLE_85_3_S1_TOTAL_CHUNKS = 9_800
TABLE_85_3_S1_BOUNDARY_DEFECTS = {
    "Starts in the middle of a sentence": 2_350,
    "Contains text from two different sections": 1_960,
    "Contains text from two different SOPs": 410,
}
