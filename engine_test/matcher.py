"""
engine/matcher.py

Professional Configuration Comparison Engine

Features
--------
✓ SequenceMatcher alignment
✓ RapidFuzz modification detection
✓ Word-level differences
✓ Preserves original line numbers
✓ Produces DiffRow objects
"""

from difflib import SequenceMatcher
from rapidfuzz import fuzz

from engine.models import DiffRow


class Matcher:

    def __init__(self, similarity_threshold: int = 70):
        self.similarity_threshold = similarity_threshold

    # ==========================================================
    # Public API
    # ==========================================================

    def compare(self, old_lines, new_lines):
        """
        Parameters
        ----------
        old_lines :
            [
                (1,"hostname RTR01"),
                (2,"version 17.6")
            ]

        new_lines :
            [
                (1,"hostname RTR01"),
                (2,"version 17.7")
            ]

        Returns
        -------
        List[DiffRow]
        """

        results = []

        old_text = [line for _, line in old_lines]
        new_text = [line for _, line in new_lines]

        matcher = SequenceMatcher(
            None,
            old_text,
            new_text
        )

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():

            if tag == "equal":

                results.extend(
                    self._handle_equal(
                        old_lines[i1:i2],
                        new_lines[j1:j2]
                    )
                )

            elif tag == "replace":

                results.extend(
                    self._handle_replace(
                        old_lines[i1:i2],
                        new_lines[j1:j2]
                    )
                )

            elif tag == "delete":

                results.extend(
                    self._handle_delete(
                        old_lines[i1:i2]
                    )
                )

            elif tag == "insert":

                results.extend(
                    self._handle_insert(
                        new_lines[j1:j2]
                    )
                )

        return results

    # ==========================================================
    # Equal
    # ==========================================================

    def _handle_equal(self, old_block, new_block):

        rows = []

        for (old_no, old_line), (new_no, new_line) in zip(
                old_block,
                new_block
        ):

            rows.append(

                DiffRow(

                    old_number=old_no,

                    new_number=new_no,

                    old_line=old_line,

                    new_line=new_line,

                    status="Equal",

                    similarity=100,

                    word_changes=[]

                )

            )

        return rows

    # ==========================================================
    # Delete
    # ==========================================================

    def _handle_delete(self, block):

        rows = []

        for old_no, old_line in block:

            rows.append(

                DiffRow(

                    old_number=old_no,

                    new_number=0,

                    old_line=old_line,

                    new_line="",

                    status="Deleted",

                    similarity=0,

                    word_changes=[]

                )

            )

        return rows

    # ==========================================================
    # Insert
    # ==========================================================

    def _handle_insert(self, block):

        rows = []

        for new_no, new_line in block:

            rows.append(

                DiffRow(

                    old_number=0,

                    new_number=new_no,

                    old_line="",

                    new_line=new_line,

                    status="Added",

                    similarity=0,

                    word_changes=[]

                )

            )

        return rows

    # ==========================================================
    # Replace
    # ==========================================================

    def _handle_replace(self, old_block, new_block):

        rows = []

        used_new = set()

        # ---------------------------------------------
        # Match old lines with best new lines
        # ---------------------------------------------

        for old_no, old_line in old_block:

            best_score = -1
            best_index = -1

            for idx, (new_no, new_line) in enumerate(new_block):

                if idx in used_new:
                    continue

                score = fuzz.ratio(
                    old_line,
                    new_line
                )

                if score > best_score:

                    best_score = score
                    best_index = idx

            if (
                best_index != -1 and
                best_score >= self.similarity_threshold
            ):

                new_no, new_line = new_block[best_index]

                used_new.add(best_index)

                rows.append(

                    DiffRow(

                        old_number=old_no,

                        new_number=new_no,

                        old_line=old_line,

                        new_line=new_line,

                        status="Modified",

                        similarity=round(best_score, 2),

                        word_changes=self.word_diff(
                            old_line,
                            new_line
                        )

                    )

                )

            else:

                rows.append(

                    DiffRow(

                        old_number=old_no,

                        new_number=0,

                        old_line=old_line,

                        new_line="",

                        status="Deleted",

                        similarity=0,

                        word_changes=[]

                    )

                )

        # ---------------------------------------------
        # Remaining new lines
        # ---------------------------------------------

        for idx, (new_no, new_line) in enumerate(new_block):

            if idx in used_new:
                continue

            rows.append(

                DiffRow(

                    old_number=0,

                    new_number=new_no,

                    old_line="",

                    new_line=new_line,

                    status="Added",

                    similarity=0,

                    word_changes=[]

                )

            )

        return rows

    # ==========================================================
    # Word Difference
    # ==========================================================

    def word_diff(self, old_line, new_line):

        old_words = old_line.split()
        new_words = new_line.split()

        matcher = SequenceMatcher(
            None,
            old_words,
            new_words
        )

        changes = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():

            changes.append({

                "type": tag,

                "old": old_words[i1:i2],

                "new": new_words[j1:j2]

            })

        return changes

    # ==========================================================
    # Utility
    # ==========================================================

    def similarity(self, old_line, new_line):

        return round(
            fuzz.ratio(old_line, new_line),
            2
        )