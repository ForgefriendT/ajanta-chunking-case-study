"""
keyword_search.py
-----------------
A tiny search engine that finds the chunks most relevant to a question.

The real case study uses an EMBEDDING model (it turns text into numbers that
capture meaning). To keep this project free of downloads and API keys we use
BM25 instead - the classic keyword-scoring formula used by search engines.
The idea is the same: give every chunk a relevance score, return the top k.

BM25 in plain words:
    - a chunk scores higher when it contains the question's words,
    - rare words (like "kiln") count more than common words (like "safety"),
    - very long chunks are slightly penalised so they don't win just by being long.
"""

import math
import re
from collections import Counter

from chunking_lab.chunk_model import Chunk

COMMON_WORDS_TO_IGNORE = {
    "a", "an", "and", "are", "as", "at", "be", "by", "do", "for", "from", "how", "i",
    "if", "in", "is", "it", "of", "on", "or", "the", "to", "what", "when", "which",
    "with", "all", "should", "be", "needed", "required", "list", "must",
}

BM25_TERM_SATURATION = 1.5   # "k1": how quickly repeating a word stops adding score
BM25_LENGTH_PENALTY = 0.75   # "b": how strongly long chunks are penalised


def turn_text_into_search_words(text: str) -> list[str]:
    """Lower-case, keep letters/numbers only, drop common words, cut a plural 's'."""
    search_words = []
    for word in re.findall(r"[a-z0-9]+", text.lower()):
        if word in COMMON_WORDS_TO_IGNORE:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]          # "steps" -> "step", "bricks" -> "brick"
        search_words.append(word)
    return search_words


class KeywordSearchEngine:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.words_per_chunk = [Counter(turn_text_into_search_words(c.full_text)) for c in chunks]
        self.chunk_lengths = [sum(words.values()) for words in self.words_per_chunk]
        self.average_chunk_length = sum(self.chunk_lengths) / len(chunks)

        # How many chunks contain each word? (used to find rare, important words)
        chunks_containing_word = Counter()
        for words in self.words_per_chunk:
            chunks_containing_word.update(words.keys())
        total = len(chunks)
        self.word_rarity = {
            word: math.log(1 + (total - count + 0.5) / (count + 0.5))
            for word, count in chunks_containing_word.items()
        }

    def score_one_chunk(self, question_words: list[str], chunk_index: int) -> float:
        chunk_words = self.words_per_chunk[chunk_index]
        length_ratio = self.chunk_lengths[chunk_index] / self.average_chunk_length
        score = 0.0
        for word in question_words:
            times_in_chunk = chunk_words.get(word, 0)
            if times_in_chunk == 0:
                continue
            saturation = (times_in_chunk * (BM25_TERM_SATURATION + 1)) / (
                times_in_chunk + BM25_TERM_SATURATION * (1 - BM25_LENGTH_PENALTY + BM25_LENGTH_PENALTY * length_ratio)
            )
            score += self.word_rarity.get(word, 0.0) * saturation
        return score

    def rank_all_chunks(self, question: str) -> list[Chunk]:
        question_words = turn_text_into_search_words(question)
        scores = [self.score_one_chunk(question_words, index) for index in range(len(self.chunks))]
        best_first = sorted(range(len(self.chunks)), key=lambda index: scores[index], reverse=True)
        return [self.chunks[index] for index in best_first]

    def search_top_k(self, question: str, top_k: int) -> list[Chunk]:
        """Same rule as the case study: always return exactly k chunks."""
        return self.rank_all_chunks(question)[:top_k]

    def search_within_token_budget(self, question: str, token_budget: int) -> list[Chunk]:
        """Fair rule for Task 85.5: keep adding the next best chunk while it still fits the budget."""
        selected, tokens_used = [], 0
        for chunk in self.rank_all_chunks(question):
            if tokens_used + chunk.token_count > token_budget:
                break
            selected.append(chunk)
            tokens_used += chunk.token_count
        return selected
