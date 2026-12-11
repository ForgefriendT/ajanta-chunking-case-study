"""
settings.py
-----------
Every number the project uses lives here, in ONE place, so you never have to
hunt through the code to change something.

There are two groups of settings:

1. CASE STUDY settings  -> the real numbers from the exam question (Tables 85.1-85.3).
2. DEMO settings        -> smaller numbers for our own working demo.

Why are the demo numbers smaller?
    The real plant has 310 SOPs. Our demo has only 4 short invented SOPs
    (about 250 words each). A 300-token chunk would swallow a whole SOP, so we
    shrink every size by the same factor (about 5x). The RATIOS between the
    strategies stay the same as in the case study:
        fixed size      300 -> 60
        recursive size  300 -> 60, overlap 50 -> 10
        heading limit   600 -> 120
"""

from pathlib import Path

# --------------------------------------------------------------------------
# Folders
# --------------------------------------------------------------------------
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
SAMPLE_SOP_FOLDER = PROJECT_FOLDER / "data" / "sample_sops"
OUTPUT_FOLDER = PROJECT_FOLDER / "outputs"

# --------------------------------------------------------------------------
# Case study settings (from the exam question)
# --------------------------------------------------------------------------
CASE_STUDY_NUMBER_OF_QUESTIONS = 90
CASE_STUDY_TOP_K = 5
QUESTIONS_PER_MONTH = 15_000
RUPEES_PER_MILLION_INPUT_TOKENS = 30

# --------------------------------------------------------------------------
# Demo settings (scaled down for our 4 small sample SOPs)
# --------------------------------------------------------------------------
DEMO_FIXED_CHUNK_SIZE_TOKENS = 60           # S1: cut every 60 tokens
DEMO_RECURSIVE_MAX_CHUNK_TOKENS = 60        # S2: at most 60 tokens per chunk
DEMO_RECURSIVE_OVERLAP_TOKENS = 10          # S2: repeat about 10 tokens between chunks
DEMO_HEADING_AWARE_MAX_SECTION_TOKENS = 120 # S3: longer sections get split by sub-step

DEMO_TOP_K = 3                              # how many chunks the search returns
DEMO_TOKEN_BUDGET = 180                     # used by the "token-matched" fair test (Task 85.5)
