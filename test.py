
from dataclasses import dataclass
from rapidfuzz import fuzz
from rapidfuzz.distance import Levenshtein
import time


@dataclass
class DiffRow:
    old_line: str
    new_line: str
    status: str
    similarity: int = 100


class LCSDiff:
    def __init__(self, progress_interval=5000):
        self.progress_interval = max(1, progress_interval)

    @staticmethod
    def format_time(seconds):
        seconds = max(0, int(seconds))
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours:
            return f"{hours}h {minutes:02d}m {seconds:02d}s"
        if minutes:
            return f"{minutes}m {seconds:02d}s"

        return f"{seconds}s"

    @staticmethod
    def show_progress(processed, total, started, phase="Building results"):
        elapsed = time.perf_counter() - started

        percent = (processed / total * 100) if total else 100
        percent = min(100, percent)

        speed = processed / elapsed if elapsed > 0 else 0
        remaining = max(0, total - processed)
        eta = remaining / speed if speed > 0 else 0

        print(
            f"\r[DIFF] {phase}: "
            f"{processed:,}/{total:,} lines "
            f"({percent:.2f}%) | "
            f"Speed: {speed:,.0f} lines/sec | "
            f"Elapsed: {LCSDiff.format_time(elapsed)} | "
            f"ETA: {LCSDiff.format_time(eta)}",
            end="",
            flush=True
        )

    def compare(self, old_lines, new_lines):
        # Normalize input lines without changing their contents.
        old_lines = list(old_lines)
        new_lines = list(new_lines)

        total_old = len(old_lines)
        total_new = len(new_lines)
        total_work = max(total_old, total_new)

        started = time.perf_counter()

        print("\n" + "=" * 80)
        print("[DIFF] Starting configuration comparison")
        print(f"[DIFF] OLD file: {total_old:,} lines")
        print(f"[DIFF] NEW file: {total_new:,} lines")
        print(f"[DIFF] Total comparison size: {total_work:,} lines")
        print("[DIFF] Calculating ordered edit operations...")
        print("[DIFF] Waiting for the edit calculation to finish...")
        print("=" * 80)

        # Memory-efficient alternative to a full Python DP matrix.
        # This call itself does not provide live progress updates.
        opcodes = Levenshtein.opcodes(old_lines, new_lines)

        print(
            f"\n[DIFF] Edit calculation completed in "
            f"{self.format_time(time.perf_counter() - started)}"
        )
        print(f"[DIFF] Edit operations found: {len(opcodes):,}")
        print("[DIFF] Building comparison rows...")

        rows = []
        processed_lines = 0
        last_reported = 0

        for op in opcodes:
            tag = op.tag
            i1, i2 = op.src_start, op.src_end
            j1, j2 = op.dest_start, op.dest_end

            old_block = old_lines[i1:i2]
            new_block = new_lines[j1:j2]

            if tag == "equal":
                # These lines match in the ordered comparison.
                for old_line, new_line in zip(old_block, new_block):
                    rows.append(
                        DiffRow(
                            old_line=old_line,
                            new_line=new_line,
                            status="Equal",
                            similarity=100
                        )
                    )

            elif tag == "delete":
                for line in old_block:
                    rows.append(
                        DiffRow(
                            old_line=line,
                            new_line="",
                            status="Deleted",
                            similarity=0
                        )
                    )

            elif tag == "insert":
                for line in new_block:
                    rows.append(
                        DiffRow(
                            old_line="",
                            new_line=line,
                            status="Added",
                            similarity=0
                        )
                    )

            elif tag == "replace":
                # Pair lines by position only when block sizes match.
                if len(old_block) == len(new_block):
                    for old_line, new_line in zip(old_block, new_block):
                        if old_line == new_line:
                            rows.append(
                                DiffRow(
                                    old_line=old_line,
                                    new_line=new_line,
                                    status="Equal",
                                    similarity=100
                                )
                            )
                        else:
                            score = int(fuzz.ratio(old_line, new_line))

                            rows.append(
                                DiffRow(
                                    old_line=old_line,
                                    new_line=new_line,
                                    status="Modified",
                                    similarity=score
                                )
                            )
                else:
                    # Do not guess which lines correspond in blocks
                    # with different lengths.
                    for line in old_block:
                        rows.append(
                            DiffRow(
                                old_line=line,
                                new_line="",
                                status="Deleted",
                                similarity=0
                            )
                        )

                    for line in new_block:
                        rows.append(
                            DiffRow(
                                old_line="",
                                new_line=line,
                                status="Added",
                                similarity=0
                            )
                        )

            processed_lines += max(len(old_block), len(new_block))

            if (
                processed_lines - last_reported >= self.progress_interval
                or processed_lines >= total_work
            ):
                self.show_progress(
                    processed_lines,
                    total_work,
                    started
                )
                last_reported = processed_lines

        # Ensure the progress line finishes cleanly.
        self.show_progress(total_work, total_work, started)
        print()

        elapsed = time.perf_counter() - started

        equal_count = sum(row.status == "Equal" for row in rows)
        added_count = sum(row.status == "Added" for row in rows)
        deleted_count = sum(row.status == "Deleted" for row in rows)
        modified_count = sum(row.status == "Modified" for row in rows)

        print("\n" + "=" * 80)
        print("[DIFF] COMPARISON COMPLETED")
        print(f"[DIFF] OLD lines:      {total_old:,}")
        print(f"[DIFF] NEW lines:      {total_new:,}")
        print(f"[DIFF] Equal:          {equal_count:,}")
        print(f"[DIFF] Added:          {added_count:,}")
        print(f"[DIFF] Deleted:        {deleted_count:,}")
        print(f"[DIFF] Modified:       {modified_count:,}")
        print(f"[DIFF] Total rows:      {len(rows):,}")
        print(f"[DIFF] Elapsed time:    {self.format_time(elapsed)}")

        if elapsed > 0:
            print(
                f"[DIFF] Average speed:   "
                f"{(total_old + total_new) / elapsed:,.0f} input lines/sec"
            )

        print("=" * 80)

        return rows
