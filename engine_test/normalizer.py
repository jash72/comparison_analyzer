"""
normalizer.py

Cleans configuration files before comparison.

Responsibilities:
- Remove blank lines
- Normalize spaces
- Convert tabs to spaces
- Remove trailing spaces
- Preserve line order
- Preserve original line numbers
"""

import re
from typing import List, Tuple


class Normalizer:

    def __init__(
        self,
        remove_blank_lines=True,
        remove_comments=False,
        comment_symbols=None,
        tab_size=4,
    ):

        self.remove_blank_lines = remove_blank_lines
        self.remove_comments = remove_comments
        self.comment_symbols = comment_symbols or ["!", "#"]
        self.tab_size = tab_size

    # ---------------------------------------------------------

    def normalize(self, lines: List[str]) -> List[Tuple[int, str]]:
        """
        Returns:

        [
            (1, "hostname RTR01"),
            (2, "version 17.6"),
            ...
        ]
        """

        normalized = []

        for line_no, line in enumerate(lines, start=1):

            clean = self.clean_line(line)

            if self.remove_blank_lines and clean == "":
                continue

            if self.remove_comments:

                if any(
                    clean.startswith(symbol)
                    for symbol in self.comment_symbols
                ):
                    continue

            normalized.append(
                (
                    line_no,
                    clean
                )
            )

        return normalized

    # ---------------------------------------------------------

    def clean_line(self, line: str) -> str:

        if line is None:
            return ""

        line = str(line)

        # Replace tabs
        line = line.replace(
            "\t",
            " " * self.tab_size
        )

        # Remove trailing spaces
        line = line.rstrip()

        # Collapse multiple spaces
        line = re.sub(
            r"[ ]+",
            " ",
            line
        )

        return line