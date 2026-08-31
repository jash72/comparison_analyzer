from dataclasses import dataclass
from rapidfuzz import fuzz


@dataclass
class DiffRow:
    old_line: str
    new_line: str
    status: str
    similarity: int = 100


class LCSDiff:

    def compare(self, old_lines, new_lines):

        m = len(old_lines)
        n = len(new_lines)

        # -----------------------
        # Build LCS Matrix
        # -----------------------

        dp = [[0]*(n+1) for _ in range(m+1)]

        for i in range(m-1, -1, -1):
            for j in range(n-1, -1, -1):

                if old_lines[i] == new_lines[j]:
                    dp[i][j] = dp[i+1][j+1] + 1

                else:
                    dp[i][j] = max(
                        dp[i+1][j],
                        dp[i][j+1]
                    )

        # -----------------------
        # Backtrack
        # -----------------------

        i = 0
        j = 0

        rows = []

        while i < m and j < n:

            if old_lines[i] == new_lines[j]:

                rows.append(
                    DiffRow(
                        old_lines[i],
                        new_lines[j],
                        "Equal",
                        100
                    )
                )

                i += 1
                j += 1

            elif dp[i+1][j] >= dp[i][j+1]:

                rows.append(
                    DiffRow(
                        old_lines[i],
                        "",
                        "Deleted",
                        0
                    )
                )

                i += 1

            else:

                rows.append(
                    DiffRow(
                        "",
                        new_lines[j],
                        "Added",
                        0
                    )
                )

                j += 1

        while i < m:

            rows.append(
                DiffRow(
                    old_lines[i],
                    "",
                    "Deleted",
                    0
                )
            )

            i += 1

        while j < n:

            rows.append(
                DiffRow(
                    "",
                    new_lines[j],
                    "Added",
                    0
                )
            )

            j += 1

        return self.merge_modifications(rows)

    # -------------------------------------------------

    def merge_modifications(self, rows):

        result = []

        i = 0

        while i < len(rows):

            current = rows[i]

            # Equal line
            if current.status == "Equal":
                result.append(current)
                i += 1
                continue

            # Deleted block
            if current.status == "Deleted":

                deleted = []

                while i < len(rows) and rows[i].status == "Deleted":
                    deleted.append(rows[i])
                    i += 1

                added = []

                while i < len(rows) and rows[i].status == "Added":
                    added.append(rows[i])
                    i += 1

                used = set()

                # Match deleted with added
                for d in deleted:

                    best_score = 0
                    best_index = -1

                    for idx, a in enumerate(added):

                        if idx in used:
                            continue

                        score = fuzz.ratio(
                            d.old_line,
                            a.new_line
                        )

                        if score > best_score:
                            best_score = score
                            best_index = idx

                    if best_score >= 50:

                        used.add(best_index)

                        result.append(
                            DiffRow(
                                d.old_line,
                                added[best_index].new_line,
                                "Modified",
                                int(best_score)
                            )
                        )

                    else:

                        result.append(
                            DiffRow(
                                d.old_line,
                                "",
                                "Deleted",
                                0
                            )
                        )

                # Remaining added lines
                for idx, a in enumerate(added):

                    if idx not in used:

                        result.append(
                            DiffRow(
                                "",
                                a.new_line,
                                "Added",
                                0
                            )
                        )

                continue

            # Standalone Added
            if current.status == "Added":

                result.append(current)

                i += 1

        return result