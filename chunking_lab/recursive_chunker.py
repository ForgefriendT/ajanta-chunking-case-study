"""
recursive_chunker.py  -  Strategy S2: RECURSIVE chunking
--------------------------------------------------------
Rule from the case study:
    "Split on paragraphs, then sentences; at most 300 tokens; 50-token overlap"

How it works:
    1. Break the text at the most natural place first: paragraphs (here: lines).
    2. If a paragraph is still too big, break it again at sentences ("recursive" =
       try the next, smaller separator only when needed).
    3. Pack these pieces one after another into a chunk until the next piece
       would push it over the size limit, then start a new chunk.
    4. Overlap: the new chunk begins with the last few sentences (about 50 tokens)
       of the previous chunk, so a fact sitting on the border appears in both.

Assumption: like S1, we run it over all files joined together. Small pieces
from the end of one SOP and the start of the next can therefore still land
in the same chunk - this explains why S2 still has some "mixed SOP" answers.
"""

from chunking_lab.chunk_model import Chunk
from chunking_lab.corpus_loader import (
    LabelledWord,
    group_words_into_lines,
    group_words_into_sentences,
)

STRATEGY_NAME = "S2 Recursive"


def break_text_into_natural_pieces(all_words, max_chunk_tokens):
    """Level 1: paragraphs. Level 2 (only if too long): sentences. Level 3: hard cut."""
    pieces = []
    for paragraph in group_words_into_lines(all_words):
        if len(paragraph) <= max_chunk_tokens:
            pieces.append(paragraph)
            continue
        for sentence in group_words_into_sentences(paragraph):
            if len(sentence) <= max_chunk_tokens:
                pieces.append(sentence)
            else:  # a single giant sentence: last resort, cut it by size
                for start in range(0, len(sentence), max_chunk_tokens):
                    pieces.append(sentence[start:start + max_chunk_tokens])
    return pieces


def take_last_sentences_as_overlap(chunk_words, overlap_tokens):
    """Return the last whole sentences of a chunk whose total size fits in the overlap."""
    overlap_words = []
    for sentence in reversed(group_words_into_sentences(chunk_words)):
        if len(overlap_words) + len(sentence) > overlap_tokens:
            break
        overlap_words = sentence + overlap_words
    return overlap_words


def split_into_recursive_chunks(all_words: list[LabelledWord], max_chunk_tokens: int,
                                overlap_tokens: int) -> list[Chunk]:
    pieces = break_text_into_natural_pieces(all_words, max_chunk_tokens)

    chunk_word_lists = []
    current_chunk_words = []
    current_overlap_size = 0   # how many words at the start of current chunk are overlap

    for piece in pieces:
        chunk_would_be_too_big = len(current_chunk_words) + len(piece) > max_chunk_tokens
        chunk_has_new_content = len(current_chunk_words) > current_overlap_size

        if chunk_would_be_too_big and chunk_has_new_content:
            chunk_word_lists.append((current_chunk_words, current_overlap_size))
            overlap_words = take_last_sentences_as_overlap(current_chunk_words, overlap_tokens)
            if len(overlap_words) + len(piece) > max_chunk_tokens:
                overlap_words = []   # no room for overlap with this big piece
            current_chunk_words = list(overlap_words)
            current_overlap_size = len(overlap_words)

        current_chunk_words = current_chunk_words + piece

    if len(current_chunk_words) > current_overlap_size:
        chunk_word_lists.append((current_chunk_words, current_overlap_size))

    chunks = []
    for words, overlap_size in chunk_word_lists:
        overlap_flags = [index < overlap_size for index in range(len(words))]
        chunks.append(Chunk(STRATEGY_NAME, len(chunks) + 1, words, is_overlap_word=overlap_flags))
    return chunks
