from dataclasses import dataclass
from rapidfuzz import fuzz
import time


@dataclass
class DiffRow:
    old_line: str
    new_line: str
    status: str
    similarity: int = 100


class LCSDiff:
    
    def compare(self, old_lines, new_lines):

        old_lines = list(old_lines)
        new_lines = list(new_lines)

        total_old = len(old_lines)
        total_new = len(new_lines)

        print("\n" + "=" * 80)
        print("[DIFF] Starting comparison")
        print(f"[DIFF] OLD lines : {total_old:,}")
        print(f"[DIFF] NEW lines : {total_new:,}")
        print("=" * 80)

        start_time = time.perf_counter()

        rows = []

        # =========================================================
        # STEP 1 - Build NEW line index
        # =========================================================

        print("\n[DIFF] Building NEW line index...")

        index_start = time.perf_counter()

        new_index = {}

        for index, line in enumerate(new_lines):
            new_index.setdefault(line, []).append(index)

        index_elapsed = time.perf_counter() - index_start

        print(
            f"[DIFF] NEW index completed in "
            f"{self.format_time(index_elapsed)}"
        )

        print(
            f"[DIFF] Unique NEW lines: "
            f"{len(new_index):,}"
        )

        # =========================================================
        # STEP 2 - Match OLD lines
        # =========================================================

        print("\n[DIFF] Matching OLD lines...")

        old_positions = []
        new_positions = []

        used_new = set()

        last_new_position = -1

        progress_step = 10000
        next_progress = progress_step

        match_start = time.perf_counter()

        for old_position, old_line in enumerate(old_lines):

            positions = new_index.get(old_line)

            if positions:

                selected = None

                for position in positions:

                    if (
                        position > last_new_position
                        and position not in used_new
                    ):
                        selected = position
                        break

                if selected is not None:

                    old_positions.append(old_position)
                    new_positions.append(selected)

                    used_new.add(selected)

                    last_new_position = selected

            # =====================================================
            # Progress reporting
            # =====================================================

            processed = old_position + 1

            if processed >= next_progress:

                elapsed = (
                    time.perf_counter()
                    - match_start
                )

                lines_per_second = (
                    processed / elapsed
                    if elapsed > 0
                    else 0
                )

                remaining_lines = (
                    total_old - processed
                )

                estimated_remaining = (
                    remaining_lines / lines_per_second
                    if lines_per_second > 0
                    else 0
                )

                percentage = (
                    processed / total_old
                ) * 100

                print(
                    f"[DIFF] "
                    f"{processed:,}/{total_old:,} "
                    f"({percentage:6.2f}%) | "
                    f"Elapsed: {self.format_time(elapsed)} | "
                    f"Speed: {lines_per_second:,.0f} lines/sec | "
                    f"ETA: {self.format_time(estimated_remaining)}"
                )

                next_progress += progress_step

        match_elapsed = (
            time.perf_counter()
            - match_start
        )

        print(
            f"\n[DIFF] Matching completed: "
            f"{total_old:,}/{total_old:,} (100.00%)"
        )

        print(
            f"[DIFF] Matching time: "
            f"{self.format_time(match_elapsed)}"
        )

        print(
            f"[DIFF] Average speed: "
            f"{total_old / match_elapsed:,.0f} lines/sec"
        )

        print(
            f"[DIFF] Exact matching anchors: "
            f"{len(old_positions):,}"
        )

        # =========================================================
        # STEP 3 - Process changed sections
        # =========================================================

        print("\n[DIFF] Processing changed sections...")

        old_start = 0
        new_start = 0

        anchor_count = len(old_positions)

        section_start = time.perf_counter()

        next_anchor_progress = 1000

        if anchor_count > 0:

            for anchor_number, (
                old_anchor,
                new_anchor
            ) in enumerate(
                zip(
                    old_positions,
                    new_positions
                ),
                start=1
            ):

                old_block = old_lines[
                    old_start:old_anchor
                ]

                new_block = new_lines[
                    new_start:new_anchor
                ]

                rows.extend(
                    self.process_changed_block(
                        old_block,
                        new_block
                    )
                )

                rows.append(
                    DiffRow(
                        old_lines[old_anchor],
                        new_lines[new_anchor],
                        "Equal",
                        100
                    )
                )

                old_start = old_anchor + 1
                new_start = new_anchor + 1

                # =================================================
                # Section progress
                # =================================================

                if anchor_number >= next_anchor_progress:

                    elapsed = (
                        time.perf_counter()
                        - section_start
                    )

                    anchors_per_second = (
                        anchor_number / elapsed
                        if elapsed > 0
                        else 0
                    )

                    remaining_anchors = (
                        anchor_count
                        - anchor_number
                    )

                    estimated_remaining = (
                        remaining_anchors
                        / anchors_per_second
                        if anchors_per_second > 0
                        else 0
                    )

                    percentage = (
                        anchor_number
                        / anchor_count
                    ) * 100

                    print(
                        f"[DIFF] Sections "
                        f"{anchor_number:,}/"
                        f"{anchor_count:,} "
                        f"({percentage:6.2f}%) | "
                        f"Elapsed: "
                        f"{self.format_time(elapsed)} | "
                        f"Speed: "
                        f"{anchors_per_second:,.0f} sections/sec | "
                        f"ETA: "
                        f"{self.format_time(estimated_remaining)}"
                    )

                    next_anchor_progress += 1000

        # =========================================================
        # STEP 4 - Remaining section
        # =========================================================

        old_remaining = old_lines[old_start:]
        new_remaining = new_lines[new_start:]

        if old_remaining or new_remaining:

            print(
                "\n[DIFF] Processing final changed section..."
            )

            final_start = time.perf_counter()

            rows.extend(
                self.process_changed_block(
                    old_remaining,
                    new_remaining
                )
            )

            final_elapsed = (
                time.perf_counter()
                - final_start
            )

            print(
                f"[DIFF] Final section completed in "
                f"{self.format_time(final_elapsed)}"
            )

        # =========================================================
        # FINAL STATISTICS
        # =========================================================

        total_elapsed = (
            time.perf_counter()
            - start_time
        )

        print("\n" + "=" * 80)
        print("[DIFF] COMPARISON COMPLETED")
        print("=" * 80)

        print(
            f"[DIFF] OLD lines       : "
            f"{total_old:,}"
        )

        print(
            f"[DIFF] NEW lines       : "
            f"{total_new:,}"
        )

        print(
            f"[DIFF] Result rows     : "
            f"{len(rows):,}"
        )

        print(
            f"[DIFF] Total time      : "
            f"{self.format_time(total_elapsed)}"
        )

        print(
            f"[DIFF] Overall speed   : "
            f"{total_old / total_elapsed:,.0f} lines/sec"
        )

        print("=" * 80)

        return rows


    # =============================================================
    # TIME FORMATTER
    # =============================================================

    def format_time(self, seconds):

        seconds = max(0, int(seconds))

        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        secs = seconds % 60

        if hours > 0:

            return (
                f"{hours}h "
                f"{minutes:02d}m "
                f"{secs:02d}s"
            )

        if minutes > 0:

            return (
                f"{minutes}m "
                f"{secs:02d}s"
            )
        
        return f"{secs}s"
        


    # =============================================================
    # Process changed block
    # =============================================================

    def process_changed_block(self, old_block, new_block):

        result = []

        old_count = len(old_block)
        new_count = len(new_block)

        # ---------------------------------------------------------
        # Nothing in either side
        # ---------------------------------------------------------

        if old_count == 0 and new_count == 0:
            return result

        # ---------------------------------------------------------
        # Only OLD
        # ---------------------------------------------------------

        if new_count == 0:

            for line in old_block:

                result.append(
                    DiffRow(
                        line,
                        "",
                        "Deleted",
                        0
                    )
                )

            return result

        # ---------------------------------------------------------
        # Only NEW
        # ---------------------------------------------------------

        if old_count == 0:

            for line in new_block:

                result.append(
                    DiffRow(
                        "",
                        line,
                        "Added",
                        0
                    )
                )

            return result

        # ---------------------------------------------------------
        # Same number of lines
        #
        # Compare positionally.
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

                    similarity = fuzz.ratio(
                        old_line,
                        new_line
                    )

                    result.append(
                        DiffRow(
                            old_line,
                            new_line,
                            "Modified",
                            int(similarity)
                        )
                    )

            return result

        # ---------------------------------------------------------
        # Different number of lines
        #
        # Try to identify modified lines without comparing every
        # OLD line against every NEW line.
        # ---------------------------------------------------------

        result.extend(
            self.match_changed_lines(
                old_block,
                new_block
            )
        )

        return result

    # =============================================================
    # Match changed lines
    # =============================================================

    def match_changed_lines(self, old_block, new_block):

        result = []

        # ---------------------------------------------------------
        # Create fingerprints for NEW lines
        #
        # First try to find lines with similar structural content.
        # ---------------------------------------------------------

        new_used = set()

        # ---------------------------------------------------------
        # Exact lines inside changed block
        # ---------------------------------------------------------

        exact_map = {}

        for index, line in enumerate(new_block):

            exact_map.setdefault(
                line,
                []
            ).append(index)

        old_unmatched = []

        for old_index, old_line in enumerate(old_block):

            positions = exact_map.get(old_line)

            selected = None

            if positions:

                for position in positions:

                    if position not in new_used:

                        selected = position
                        break

            if selected is not None:

                new_used.add(selected)

                result.append(
                    (
                        old_index,
                        selected,
                        "Equal"
                    )
                )

            else:

                old_unmatched.append(
                    old_index
                )

        # ---------------------------------------------------------
        # Match remaining lines.
        #
        # IMPORTANT:
        #
        # We only compare each OLD line with a small window of NEW
        # lines rather than the entire block.
        # ---------------------------------------------------------

        unmatched_new = [
            index
            for index in range(len(new_block))
            if index not in new_used
        ]

        used_new = set(new_used)

        for old_index in old_unmatched:

            old_line = old_block[old_index]

            best_score = 0
            best_position = None

            # -----------------------------------------------------
            # Prefer nearby lines.
            #
            # Network configuration changes are normally local.
            # -----------------------------------------------------

            candidates = self.get_candidate_positions(
                old_index,
                unmatched_new,
                window=20
            )

            for new_index in candidates:

                if new_index in used_new:
                    continue

                new_line = new_block[new_index]

                # -------------------------------------------------
                # Quick length filter
                # -------------------------------------------------

                length_old = len(old_line)
                length_new = len(new_line)

                if length_old == 0 or length_new == 0:
                    continue

                length_ratio = min(
                    length_old,
                    length_new
                ) / max(
                    length_old,
                    length_new
                )

                if length_ratio < 0.35:
                    continue

                # -------------------------------------------------
                # Similarity
                # -------------------------------------------------

                score = fuzz.ratio(
                    old_line,
                    new_line
                )

                if score > best_score:

                    best_score = score
                    best_position = new_index

            # -----------------------------------------------------
            # Modified
            # -----------------------------------------------------

            if best_position is not None and best_score >= 50:

                used_new.add(best_position)

                result.append(
                    (
                        old_index,
                        best_position,
                        "Modified",
                        int(best_score)
                    )
                )

            else:

                result.append(
                    (
                        old_index,
                        None,
                        "Deleted"
                    )
                )

        # ---------------------------------------------------------
        # Convert matches into output
        # ---------------------------------------------------------

        matched_new = set()

        for item in result:

            old_index = item[0]
            new_index = item[1]
            status = item[2]

            old_line = old_block[old_index]

            if status == "Equal":

                new_line = new_block[new_index]

                matched_new.add(new_index)

                yield_row = DiffRow(
                    old_line,
                    new_line,
                    "Equal",
                    100
                )

                yield_result = yield_row

                # append below
                result_index = yield_result

            elif status == "Modified":

                new_line = new_block[new_index]

                matched_new.add(new_index)

                similarity = item[3]

                yield_result = DiffRow(
                    old_line,
                    new_line,
                    "Modified",
                    similarity
                )

            else:

                yield_result = DiffRow(
                    old_line,
                    "",
                    "Deleted",
                    0
                )

            # Store separately
            result_output = yield_result

            # We cannot append to the same tuple list safely here.
            # handled below

        # ---------------------------------------------------------
        # Rebuild output cleanly
        # ---------------------------------------------------------

        output = []

        processed_old = set()

        for item in result:

            old_index = item[0]
            new_index = item[1]
            status = item[2]

            processed_old.add(old_index)

            old_line = old_block[old_index]

            if status == "Equal":

                output.append(
                    DiffRow(
                        old_line,
                        new_block[new_index],
                        "Equal",
                        100
                    )
                )

            elif status == "Modified":

                output.append(
                    DiffRow(
                        old_line,
                        new_block[new_index],
                        "Modified",
                        item[3]
                    )
                )

                matched_new.add(new_index)

            else:

                output.append(
                    DiffRow(
                        old_line,
                        "",
                        "Deleted",
                        0
                    )
                )

        # ---------------------------------------------------------
        # Remaining NEW lines = Added
        # ---------------------------------------------------------

        for new_index, new_line in enumerate(new_block):

            if new_index not in matched_new:

                output.append(
                    DiffRow(
                        "",
                        new_line,
                        "Added",
                        0
                    )
                )

        return output

    # =============================================================
    # Candidate window
    # =============================================================

    def get_candidate_positions(
        self,
        old_index,
        positions,
        window=20
    ):

        candidates = []

        lower = old_index - window
        upper = old_index + window

        for position in positions:

            if lower <= position <= upper:

                candidates.append(position)

        # If nothing nearby, don't perform a huge search.
        return candidates