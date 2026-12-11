"""
chunk_model.py
--------------
Defines what a "chunk" is. Every chunking strategy returns a list of these.

A chunk = some labelled words + (optionally) a header line on top.
Only heading-aware chunking (S3) adds a header such as:
    [SOP-014: Kiln Entry for Internal Inspection > 3. PPE]
"""

from dataclasses import dataclass, field

from chunking_lab.corpus_loader import LabelledWord, count_tokens


@dataclass
class Chunk:
    strategy_name: str                  # e.g. "S1 Fixed"
    chunk_number: int                   # 1, 2, 3 ...
    words: list[LabelledWord]           # the body of the chunk
    header: str = ""                    # S3 only: SOP title + section path
    is_overlap_word: list[bool] = field(default_factory=list)  # S2 only (for display)

    @property
    def body_text(self) -> str:
        """The chunk's words, keeping the original line breaks so it is easy to read."""
        pieces = []
        for word in self.words:
            pieces.append(word.text + ("\n" if word.ends_line else " "))
        return "".join(pieces).strip()

    @property
    def full_text(self) -> str:
        """What the search engine and the LLM actually see: header (if any) + body."""
        if self.header:
            return self.header + "\n" + self.body_text
        return self.body_text

    @property
    def token_count(self) -> int:
        return count_tokens(self.full_text)

    @property
    def sop_titles_inside(self) -> list[str]:
        """Every different SOP that has at least one word inside this chunk."""
        return list(dict.fromkeys(word.sop_title for word in self.words))

    @property
    def sections_inside(self) -> list[tuple[str, str]]:
        """Every different (SOP, section) pair that has words inside this chunk."""
        return list(dict.fromkeys((word.sop_title, word.section_title) for word in self.words))
