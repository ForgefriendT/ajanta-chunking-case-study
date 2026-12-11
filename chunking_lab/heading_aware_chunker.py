"""
heading_aware_chunker.py  -  Strategy S3: HEADING-AWARE (structure-aware) chunking
----------------------------------------------------------------------------------
Rule from the case study:
    "One chunk per numbered section; sections above 600 tokens split by sub-step;
     SOP title and section path added at the top"

How it works:
    1. Read each SOP separately (never joins two SOPs together).
    2. Make ONE chunk for each numbered section: 1. Purpose, 2. Hazards, 3. PPE ...
    3. If a section is too long, split it only between sub-steps (4.1, 4.2 ...),
       never in the middle of a step. The parts are labelled "part 1 of 2" etc.
    4. Put a header on top of every chunk, for example:
           [SOP-014: Kiln Entry for Internal Inspection > 3. PPE]
       so the chunk always says which procedure and which section it belongs to.
"""

from chunking_lab.chunk_model import Chunk
from chunking_lab.corpus_loader import (
    TITLE_SECTION_NAME,
    LabelledWord,
    count_tokens,
    group_words_into_lines,
)

STRATEGY_NAME = "S3 Heading-aware"


def group_words_by_section(all_words):
    """Return an ordered dict: (sop_title, section_title) -> list of words."""
    sections = {}
    for word in all_words:
        sections.setdefault((word.sop_title, word.section_title), []).append(word)
    return sections


def make_section_path_header(sop_title, section_title, part_label=""):
    return f"[{sop_title} > {section_title}{part_label}]"


def pack_sub_steps_into_parts(section_words, max_body_tokens):
    """Split a long section between lines (sub-steps), never inside a step."""
    parts, current_part = [], []
    for sub_step_line in group_words_into_lines(section_words):
        if current_part and len(current_part) + len(sub_step_line) > max_body_tokens:
            parts.append(current_part)
            current_part = []
        current_part = current_part + sub_step_line
    if current_part:
        parts.append(current_part)
    return parts


def split_into_heading_aware_chunks(all_words: list[LabelledWord], max_section_tokens: int) -> list[Chunk]:
    chunks = []

    for (sop_title, section_title), section_words in group_words_by_section(all_words).items():
        if section_title == TITLE_SECTION_NAME:
            continue  # the title line alone is not useful; it goes into every header instead

        header = make_section_path_header(sop_title, section_title)
        section_fits_in_one_chunk = count_tokens(header) + len(section_words) <= max_section_tokens

        if section_fits_in_one_chunk:
            chunks.append(Chunk(STRATEGY_NAME, len(chunks) + 1, section_words, header=header))
            continue

        # Long section: split by sub-step. Leave room for the header inside the limit.
        longest_header = make_section_path_header(sop_title, section_title, " (part 9 of 9)")
        parts = pack_sub_steps_into_parts(section_words, max_section_tokens - count_tokens(longest_header))
        for part_number, part_words in enumerate(parts, start=1):
            part_label = f" (part {part_number} of {len(parts)})"
            header = make_section_path_header(sop_title, section_title, part_label)
            chunks.append(Chunk(STRATEGY_NAME, len(chunks) + 1, part_words, header=header))

    return chunks
