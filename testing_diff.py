from dataclasses import dataclass
from difflib import SequenceMatcher
from rapidfuzz import fuzz


@dataclass
class DiffRow:
    old_line: str
    new_line: str
    status: str
    similarity: int = 100


class LCSDiff:

    def compare(self, old_lines, new_lines):
        """
        Memory-efficient comparison for large files.

        Does NOT build an m x n LCS matrix.

        Returns:
            Equal
            Added
            Deleted
            Modified
        """

        # ---------------------------------------------------------
        # Normalize input
        # ---------------------------------------------------------

        old_lines = list(old_lines)
        new_lines = list(new_lines)

        # ---------------------------------------------------------
        # SequenceMatcher
        #
        # This replaces the huge LCS DP matrix.
        # ---------------------------------------------------------

        matcher = SequenceMatcher(
            None,
            old_lines,
            new_lines,
            autojunk=False
        )

        opcodes = matcher.get_opcodes()

        rows = []

        # ---------------------------------------------------------
        # Process matching blocks
        # ---------------------------------------------------------

        for tag, i1, i2, j1, j2 in opcodes:

            # =====================================================
            # EQUAL
            # =====================================================

            if tag == "equal":

                for old_line, new_line in zip(
                    old_lines[i1:i2],
                    new_lines[j1:j2]
                ):

                    rows.append(
                        DiffRow(
                            old_line=old_line,
                            new_line=new_line,
                            status="Equal",
                            similarity=100
                        )
                    )

            # =====================================================
            # DELETE
            # =====================================================

            elif tag == "delete":

                for old_line in old_lines[i1:i2]:

                    rows.append(
                        DiffRow(
                            old_line=old_line,
                            new_line="",
                            status="Deleted",
                            similarity=0
                        )
                    )

            # =====================================================
            # INSERT
            # =====================================================

            elif tag == "insert":

                for new_line in new_lines[j1:j2]:

                    rows.append(
                        DiffRow(
                            old_line="",
                            new_line=new_line,
                            status="Added",
                            similarity=0
                        )
                    )

            # =====================================================
            # REPLACE
            # =====================================================

            elif tag == "replace":

                old_block = old_lines[i1:i2]
                new_block = new_lines[j1:j2]

                rows.extend(
                    self.match_modified_blocks(
                        old_block,
                        new_block
                    )
                )

        return rows

    # -------------------------------------------------------------
    # Match modified blocks
    # -------------------------------------------------------------

    def match_modified_blocks(self, old_block, new_block):

        result = []

        old_count = len(old_block)
        new_count = len(new_block)

        # ---------------------------------------------------------
        # If only OLD exists -> deleted
        # ---------------------------------------------------------

        if new_count == 0:

            for old_line in old_block:

                result.append(
                    DiffRow(
                        old_line=old_line,
                        new_line="",
                        status="Deleted",
                        similarity=0
                    )
                )

            return result

        # ---------------------------------------------------------
        # If only NEW exists -> added
        # ---------------------------------------------------------

        if old_count == 0:

            for new_line in new_block:

                result.append(
                    DiffRow(
                        old_line="",
                        new_line=new_line,
                        status="Added",
                        similarity=0
                    )
                )

            return result

        # ---------------------------------------------------------
        # Fast path:
        #
        # If both blocks contain the same number of lines,
        # compare them positionally.
        # ---------------------------------------------------------

        if old_count == new_count:

            for old_line, new_line in zip(
                old_block,
                new_block
            ):

                if old_line == new_line:

                    result.append(
                        DiffRow(
                            old_line,
                            new_line,
                            "Equal",
                            100
                        )
                    )

                else:

                    score = fuzz.ratio(
                        old_line,
                        new_line
                    )

                    result.append(
                        DiffRow(
                            old_line,
                            new_line,
                            "Modified",
                            int(score)
                        )
                    )

            return result

        # ---------------------------------------------------------
        # Different number of lines.
        #
        # Use a smaller SequenceMatcher only for this changed
        # block instead of the entire file.
        # ---------------------------------------------------------

        matcher = SequenceMatcher(
            None,
            old_block,
            new_block,
            autojunk=False
        )

        for tag, oi1, oi2, nj1, nj2 in matcher.get_opcodes():

            # -----------------------------------------------------
            # Equal
            # -----------------------------------------------------

            if tag == "equal":

                for old_line, new_line in zip(
                    old_block[oi1:oi2],
                    new_block[nj1:nj2]
                ):

                    result.append(
                        DiffRow(
                            old_line,
                            new_line,
                            "Equal",
                            100
                        )
                    )

            # -----------------------------------------------------
            # Delete
            # -----------------------------------------------------

            elif tag == "delete":

                for old_line in old_block[oi1:oi2]:

                    result.append(
                        DiffRow(
                            old_line,
                            "",
                            "Deleted",
                            0
                        )
                    )

            # -----------------------------------------------------
            # Add
            # -----------------------------------------------------

            elif tag == "insert":

                for new_line in new_block[nj1:nj2]:

                    result.append(
                        DiffRow(
                            "",
                            new_line,
                            "Added",
                            0
                        )
                    )

            # -----------------------------------------------------
            # Replace
            # -----------------------------------------------------

            elif tag == "replace":

                old_part = old_block[oi1:oi2]
                new_part = new_block[nj1:nj2]

                result.extend(
                    self.pair_replace_block(
                        old_part,
                        new_part
                    )
                )

        return result

    # -------------------------------------------------------------
    # Pair replacement lines
    # -------------------------------------------------------------

    def pair_replace_block(self, old_block, new_block):

        result = []

        old_count = len(old_block)
        new_count = len(new_block)

        common_count = min(
            old_count,
            new_count
        )

        # ---------------------------------------------------------
        # Pair lines positionally first.
        #
        # This is much cheaper than comparing every OLD line
        # against every NEW line.
        # ---------------------------------------------------------

        for i in range(common_count):

            old_line = old_block[i]
            new_line = new_block[i]

            if old_line == new_line:

                result.append(
                    DiffRow(
                        old_line,
                        new_line,
                        "Equal",
                        100
                    )
                )

            else:

                score = fuzz.ratio(
                    old_line,
                    new_line
                )

                result.append(
                    DiffRow(
                        old_line,
                        new_line,
                        "Modified",
                        int(score)
                    )
                )

        # ---------------------------------------------------------
        # Remaining OLD lines
        # ---------------------------------------------------------

        if old_count > common_count:

            for old_line in old_block[common_count:]:

                result.append(
                    DiffRow(
                        old_line,
                        "",
                        "Deleted",
                        0
                    )
                )

        # ---------------------------------------------------------
        # Remaining NEW lines
        # ---------------------------------------------------------

        if new_count > common_count:

            for new_line in new_block[common_count:]:

                result.append(
                    DiffRow(
                        "",
                        new_line,
                        "Added",
                        0
                    )
                )

        return result