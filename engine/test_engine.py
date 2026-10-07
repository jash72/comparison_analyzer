from dataclasses import dataclass
from rapidfuzz import fuzz

@dataclass
class DiffRow:
    old_line: str
    new_line: str
    status: str
    similarity: int = 100

class HirschbergDiff:
    def compare(self, old_lines, new_lines):
        # Generate the raw structural diff using linear space
        raw_rows = self._hirschberg(old_lines, new_lines)
        # Your clean fuzzy matching logic can remain exactly the same!
        return self.merge_modifications(raw_rows)

    def _get_lcs_row(self, X, Y):
        """Returns only the last row of an LCS matrix using 2 rows of space."""
        n = len(Y)
        prev_row = [0] * (n + 1)
        curr_row = [0] * (n + 1)
        
        for x_val in X:
            for j in range(1, n + 1):
                if x_val == Y[j - 1]:
                    curr_row[j] = prev_row[j - 1] + 1
                else:
                    curr_row[j] = max(curr_row[j - 1], prev_row[j])
            prev_row = list(curr_row)
        return curr_row

    def _hirschberg(self, X, Y):
        """Recursively breaks down strings to find alignment pathways."""
        m, n = len(X), len(Y)
        rows = []

        # Base cases
        if m == 0:
            for y_val in Y:
                rows.append(DiffRow("", y_val, "Added", 0))
            return rows
        elif m == 1:
            if X[0] in Y:
                idx = Y.index(X[0])
                for y_val in Y[:idx]:
                    rows.append(DiffRow("", y_val, "Added", 0))
                rows.append(DiffRow(X[0], X[0], "Equal", 100))
                for y_val in Y[idx + 1:]:
                    rows.append(DiffRow("", y_val, "Added", 0))
            else:
                rows.append(DiffRow(X[0], "", "Deleted", 0))
                for y_val in Y:
                    rows.append(DiffRow("", y_val, "Added", 0))
            return rows

        # Divide and conquer step
        mid_x = m // 2
        X_left = X[:mid_x]
        X_right = X[mid_x:]

        # Forward pass on left, Backward pass on right
        L1 = self._get_lcs_row(X_left, Y)
        L2 = self._get_lcs_row(X_right[::-1], Y[::-1])[::-1]

        # Find the optimal split index k in Y
        max_val = -1
        split_k = 0
        for k in range(n + 1):
            if L1[k] + L2[k] > max_val:
                max_val = L1[k] + L2[k]
                split_k = k

        # Recurse on top-left and bottom-right subproblems
        left_rows = self._hirschberg(X_left, Y[:split_k])
        right_rows = self._hirschberg(X_right, Y[split_k:])
        
        return left_rows + right_rows

    def merge_modifications(self, rows):
        # Keep your existing logic intact here...
        pass
