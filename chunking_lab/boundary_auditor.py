"""
boundary_auditor.py
-------------------
Checks every chunk for the three boundary defects from Table 85.3:

    1. Starts in the middle of a sentence
    2. Contains text from two different sections
    3. Contains text from two different SOPs

Because every word is labelled (see corpus_loader.py), each check is one line.
"""

from chunking_lab.chunk_model import Chunk
from chunking_lab.corpus_loader import LabelledWord

DEFECT_STARTS_MID_SENTENCE = "Starts in the middle of a sentence"
DEFECT_TWO_SECTIONS = "Contains text from two different sections"
DEFECT_TWO_SOPS = "Contains text from two different SOPs"
ALL_DEFECT_NAMES = [DEFECT_STARTS_MID_SENTENCE, DEFECT_TWO_SECTIONS, DEFECT_TWO_SOPS]


def chunk_starts_mid_sentence(chunk: Chunk, all_words: list[LabelledWord]) -> bool:
    first_position = chunk.words[0].position_in_corpus
    if first_position == 0:
        return False                                  # the very first word of the corpus
    word_just_before_chunk = all_words[first_position - 1]
    return not word_just_before_chunk.ends_sentence   # previous sentence was not finished


def find_defects_in_chunk(chunk: Chunk, all_words: list[LabelledWord]) -> list[str]:
    defects = []
    if chunk_starts_mid_sentence(chunk, all_words):
        defects.append(DEFECT_STARTS_MID_SENTENCE)
    if len(chunk.sections_inside) > 1:
        defects.append(DEFECT_TWO_SECTIONS)
    if len(chunk.sop_titles_inside) > 1:
        defects.append(DEFECT_TWO_SOPS)
    return defects


def count_defects_for_all_chunks(chunks: list[Chunk], all_words: list[LabelledWord]) -> dict[str, int]:
    defect_counts = {name: 0 for name in ALL_DEFECT_NAMES}
    for chunk in chunks:
        for defect in find_defects_in_chunk(chunk, all_words):
            defect_counts[defect] += 1
    return defect_counts
