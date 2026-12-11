"""
fixed_chunker.py  -  Strategy S1: FIXED-SIZE chunking
-----------------------------------------------------
Rule from the case study:
    "Fixed 300 tokens, no overlap, over all files joined into one text"

How it works (like cutting a long ribbon with scissors every 30 cm):
    1. Join all SOP files into one long text.
    2. Count tokens and cut after every N tokens.
    3. It never looks at sentences, steps, sections or SOP boundaries.

That is why a cut can land in the middle of a sentence, between step 4.4 and
step 4.5, or even across the end of one SOP and the start of the next.
"""

from chunking_lab.chunk_model import Chunk
from chunking_lab.corpus_loader import LabelledWord

STRATEGY_NAME = "S1 Fixed"


def split_into_fixed_size_chunks(all_words: list[LabelledWord], chunk_size_tokens: int) -> list[Chunk]:
    chunks = []
    for start_position in range(0, len(all_words), chunk_size_tokens):
        words_for_this_chunk = all_words[start_position:start_position + chunk_size_tokens]
        chunks.append(Chunk(STRATEGY_NAME, len(chunks) + 1, words_for_this_chunk))
    return chunks
