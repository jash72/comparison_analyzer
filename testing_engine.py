from dataclasses import dataclass, field
from typing import List
import pandas as pd
from rapidfuzz import fuzz
from difflib import SequenceMatcher


# ==========================================================
# Data Model
# ==========================================================

@dataclass
class DiffRow:

    old_number: int = 0
    new_number: int = 0

    old_line: str = ""
    new_line: str = ""

    status: str = "Equal"

    similarity: float = 100.0

    ai_explanation: str = ""

    word_changes: list = field(default_factory=list)

    def to_dict(self):

        return {

            "old_number": self.old_number,

            "new_number": self.new_number,

            "old_line": self.old_line,

            "new_line": self.new_line,

            "status": self.status,

            "similarity": self.similarity,

            "ai_explanation": self.ai_explanation,

            "word_changes": self.word_changes

        }
# ==========================================================
# Diff Engine
# ==========================================================

class LCSDiff:

    def __init__(self, similarity_threshold=70):

        self.similarity_threshold = similarity_threshold

    # ======================================================
    # Read Excel / CSV
    # ======================================================

    def read_file(self, path):

        if path.lower().endswith(".csv"):

            df = pd.read_csv(
                path,
                header=None,
                dtype=str,
                keep_default_na=False
            )

        else:

            df = pd.read_excel(
                path,
                header=None,
                dtype=str
            ).fillna("")

        return self.normalize(
            df.iloc[:, 0].tolist()
        )

    # ======================================================
    # Normalize Lines
    # ======================================================

    def normalize(self, lines):

        cleaned = []

        for line in lines:

            if line is None:
                continue

            line = str(line)

            line = line.replace("\t", " ")

            line = line.rstrip()

            if line.strip() == "":
                continue

            cleaned.append(line)

        return cleaned

    # ======================================================
    # Longest Common Subsequence
    # ======================================================

    def build_lcs_matrix(self, old_lines, new_lines):

        m = len(old_lines)
        n = len(new_lines)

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

        return dp

    # ======================================================
    # Backtracking
    # ======================================================

    def backtrack(self, old_lines, new_lines, dp):

        m = len(old_lines)
        n = len(new_lines)

        i = 0
        j = 0

        old_no = 1
        new_no = 1

        rows = []

        while i < m and j < n:

            # ----------------------------------
            # Equal
            # ----------------------------------

            if old_lines[i] == new_lines[j]:

                rows.append(

                    DiffRow(

                        old_number=old_no,

                        new_number=new_no,

                        old_line=old_lines[i],

                        new_line=new_lines[j],

                        status="Equal",

                        similarity=100

                    )

                )

                i += 1
                j += 1

                old_no += 1
                new_no += 1

            # ----------------------------------
            # Deleted
            # ----------------------------------

            elif dp[i+1][j] >= dp[i][j+1]:

                rows.append(

                    DiffRow(

                        old_number=old_no,

                        new_number=0,

                        old_line=old_lines[i],

                        new_line="",

                        status="Deleted",

                        similarity=0

                    )

                )

                i += 1
                old_no += 1

            # ----------------------------------
            # Added
            # ----------------------------------

            else:

                rows.append(

                    DiffRow(

                        old_number=0,

                        new_number=new_no,

                        old_line="",

                        new_line=new_lines[j],

                        status="Added",

                        similarity=0

                    )

                )

                j += 1
                new_no += 1

        # --------------------------------------
        # Remaining Deleted
        # --------------------------------------

        while i < m:

            rows.append(

                DiffRow(

                    old_number=old_no,

                    new_number=0,

                    old_line=old_lines[i],

                    new_line="",

                    status="Deleted",

                    similarity=0

                )

            )

            i += 1
            old_no += 1

        # --------------------------------------
        # Remaining Added
        # --------------------------------------

        while j < n:

            rows.append(

                DiffRow(

                    old_number=0,

                    new_number=new_no,

                    old_line="",

                    new_line=new_lines[j],

                    status="Added",

                    similarity=0

                )

            )

            j += 1
            new_no += 1

        return rows

    # ======================================================
    # Helper
    # ======================================================

    def compare_raw(self, old_lines, new_lines):

        dp = self.build_lcs_matrix(
            old_lines,
            new_lines
        )

        return self.backtrack(
            old_lines,
            new_lines,
            dp
        )

    # ======================================================
    # Public API (temporary)
    # ======================================================

    def compare(self, old_file, new_file):

        old_lines = self.read_file(old_file)

        new_lines = self.read_file(new_file)

        rows = self.compare_raw(
            old_lines,
            new_lines
        )
        
        rows = self.merge_modifications(rows)
        
        rows = self.attach_ai(rows)

        summary = self.generate_summary(rows)
        
        return {
            
            "rows": rows,
            
            "summary": summary
            
        }
    
    # ======================================================
    # Similarity Score
    # ======================================================

    def similarity(self, old_line, new_line):

        if not old_line or not new_line:
            return 0

        score1 = fuzz.ratio(old_line, new_line)

        score2 = fuzz.partial_ratio(old_line, new_line)

        score3 = fuzz.token_sort_ratio(old_line, new_line)

        score4 = fuzz.token_set_ratio(old_line, new_line)

        return max(
            score1,
            score2,
            score3,
            score4
        )
    
    # ======================================================
    # Word Difference
    # ======================================================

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

            if tag == "equal":

                for word in old_words[i1:i2]:

                    changes.append(
                        ("equal", word)
                    )

            elif tag == "replace":

                for word in old_words[i1:i2]:

                    changes.append(
                        ("delete", word)
                    )

                for word in new_words[j1:j2]:

                    changes.append(
                        ("insert", word)
                    )

            elif tag == "delete":

                for word in old_words[i1:i2]:

                    changes.append(
                        ("delete", word)
                    )

            elif tag == "insert":

                for word in new_words[j1:j2]:

                    changes.append(
                        ("insert", word)
                    )

        return changes
        
    # ======================================================
    # Merge Modifications
    # ======================================================

    def merge_modifications(self, rows):

        result = []

        i = 0

        while i < len(rows):

            current = rows[i]

            if current.status == "Equal":

                result.append(current)

                i += 1

                continue

            if current.status != "Deleted":

                result.append(current)

                i += 1

                continue

            deleted_block = []

            while i < len(rows) and rows[i].status == "Deleted":

                deleted_block.append(rows[i])

                i += 1

            added_block = []

            while i < len(rows) and rows[i].status == "Added":

                added_block.append(rows[i])

                i += 1

            used = set()

            for deleted in deleted_block:

                best_index = None

                best_score = 0

                for idx, added in enumerate(added_block):

                    if idx in used:
                        continue

                    score = self.similarity(

                        deleted.old_line,

                        added.new_line

                    )

                    if score > best_score:

                        best_score = score

                        best_index = idx

                if best_index is not None and best_score >= self.similarity_threshold:

                    added = added_block[best_index]

                    used.add(best_index)

                    result.append(

                        DiffRow(

                            old_number=deleted.old_number,

                            new_number=added.new_number,

                            old_line=deleted.old_line,

                            new_line=added.new_line,

                            status="Modified",

                            similarity=round(best_score,1),

                            word_changes=self.word_diff(

                                deleted.old_line,

                                added.new_line

                            )

                        )

                    )

                else:

                    result.append(deleted)

            for idx, added in enumerate(added_block):

                if idx not in used:

                    result.append(added)

        return result

    # ======================================================
    # Dashboard Summary
    # ======================================================

    def generate_summary(self, rows):

        summary = {

            "day1":0,

            "day2":0,

            "added":0,

            "deleted":0,

            "modified":0,

            "unchanged":0

        }

        for row in rows:

            if row.old_line:
                summary["day1"] += 1

            if row.new_line:
                summary["day2"] += 1

            if row.status == "Added":

                summary["added"] += 1

            elif row.status == "Deleted":

                summary["deleted"] += 1

            elif row.status == "Modified":

                summary["modified"] += 1

            else:

                summary["unchanged"] += 1

        return summary
    
    # ======================================================
    # JSON Output
    # ======================================================

    def rows_to_json(self, rows):

        return [

            row.to_dict()

            for row in rows

        ]
    
    
    # ======================================================
    # AI Explanation
    # ======================================================

    def attach_ai(self, rows):

        for row in rows:

            if row.status == "Added":

                row.ai_explanation = "New configuration command added."

            elif row.status == "Deleted":

                row.ai_explanation = "Configuration command removed."

            elif row.status == "Modified":

                row.ai_explanation = "Configuration command modified."

            else:

                row.ai_explanation = ""

        return rows
        
    # ======================================================
    # Excel Export
    # ======================================================

    def export_rows(self, rows):

        export = []

        for row in rows:

            export.append({

                "Old Line No": row.old_number,

                "Previous Config": row.old_line,

                "New Line No": row.new_number,

                "Current Config": row.new_line,

                "Status": row.status,

                "Similarity": row.similarity,

                "AI Explanation": row.ai_explanation

            })

        return export
    
    def search(self, rows, keyword):

        keyword = keyword.lower()

        result = []

        for row in rows:

            if keyword in row.old_line.lower():

                result.append(row)

                continue

            if keyword in row.new_line.lower():

                result.append(row)

        return result
    
    def filter_status(self, rows, status):

        return [

            row

            for row in rows

            if row.status == status

        ]