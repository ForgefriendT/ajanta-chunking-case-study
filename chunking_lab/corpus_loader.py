"""
corpus_loader.py
----------------
Reads the SOP files and turns ALL of them into ONE long list of "labelled words".

What is a labelled word?
    A normal word ("helmet.") plus a few labels that remember where it came from:
        - which SOP it belongs to         (e.g. "SOP-014: Kiln Entry ...")
        - which numbered section          (e.g. "3. PPE")
        - its position in the joined text (0, 1, 2, 3 ...)
        - does it end a sentence?         (True / False)
        - does it end a line?             (True / False) - every step / bullet is one line

Why do we need labels?
    The chunkers themselves do NOT look at the labels when they cut
    (except heading-aware chunking, which is allowed to use structure).
    The labels let us CHECK each chunk afterwards: "does this chunk contain
    words from two different SOPs?" becomes a simple question.

About tokens:
    Real LLMs count "tokens" (pieces of words). To keep the project
    dependency-free we treat 1 word = 1 token. Real tokenisers give roughly
    1.3 tokens per English word, but the comparison between strategies is unaffected.

SOP file format (Markdown):
    # SOP-014: Kiln Entry for Internal Inspection      <- SOP title  (one "#")
    ## 3. PPE                                           <- section heading (two "#")
    Aluminised heat-resistant suit.                     <- normal text line
"""

from dataclasses import dataclass
from pathlib import Path

TITLE_SECTION_NAME = "0. Title"   # the pretend "section" that holds the SOP title line
SENTENCE_ENDING_CHARACTERS = (".", "!", "?")


@dataclass
class LabelledWord:
    text: str                  # the word itself, e.g. "helmet."
    sop_title: str             # the SOP this word came from
    section_title: str         # the numbered section, e.g. "3. PPE"
    position_in_corpus: int    # 0, 1, 2 ... counted across ALL files joined together
    ends_sentence: bool        # True if a sentence finishes after this word
    ends_line: bool            # True if this is the last word on its line


def count_tokens(text: str) -> int:
    """Approximate token counter: 1 word = 1 token."""
    return len(text.split())


def load_all_sops_as_one_word_list(sop_folder: Path) -> list[LabelledWord]:
    """Read every .md file in the folder (in name order) and join them into one word list."""
    all_words: list[LabelledWord] = []

    for sop_file in sorted(sop_folder.glob("*.md")):
        current_sop_title = ""
        current_section_title = TITLE_SECTION_NAME

        for raw_line in sop_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line:
                continue  # skip blank lines

            # Step 1: work out if this line is a title, a heading, or normal text.
            if line.startswith("## "):
                line = line[3:]                     # remove the "## " marker
                current_section_title = line        # e.g. "3. PPE"
            elif line.startswith("# "):
                line = line[2:]                     # remove the "# " marker
                current_sop_title = line            # e.g. "SOP-014: Kiln Entry ..."
                current_section_title = TITLE_SECTION_NAME

            # Step 2: turn the line into labelled words.
            words_on_this_line = line.split()
            for index, word in enumerate(words_on_this_line):
                is_last_word_on_line = index == len(words_on_this_line) - 1
                all_words.append(
                    LabelledWord(
                        text=word,
                        sop_title=current_sop_title,
                        section_title=current_section_title,
                        position_in_corpus=len(all_words),
                        # A heading or bullet line without a full stop still counts
                        # as a finished "sentence" when the line ends.
                        ends_sentence=word.endswith(SENTENCE_ENDING_CHARACTERS) or is_last_word_on_line,
                        ends_line=is_last_word_on_line,
                    )
                )

    return all_words


def group_words_into_lines(words: list[LabelledWord]) -> list[list[LabelledWord]]:
    """Split a word list wherever a line ends. Each line = one paragraph / step / bullet."""
    lines, current_line = [], []
    for word in words:
        current_line.append(word)
        if word.ends_line:
            lines.append(current_line)
            current_line = []
    if current_line:
        lines.append(current_line)
    return lines


def group_words_into_sentences(words: list[LabelledWord]) -> list[list[LabelledWord]]:
    """Split a word list wherever a sentence ends."""
    sentences, current_sentence = [], []
    for word in words:
        current_sentence.append(word)
        if word.ends_sentence:
            sentences.append(current_sentence)
            current_sentence = []
    if current_sentence:
        sentences.append(current_sentence)
    return sentences
