from dataclasses import dataclass, field
from typing import List


@dataclass
class DiffRow:
    old_number: int = 0
    new_number: int = 0

    old_line: str = ""
    new_line: str = ""

    status: str = "Equal"

    similarity: float = 100.0

    ai_explanation: str = ""

    word_changes: List = field(default_factory=list)

    def to_dict(self):
        return {
            "old_number": self.old_number,
            "new_number": self.new_number,
            "old_line": self.old_line,
            "new_line": self.new_line,
            "status": self.status,
            "similarity": self.similarity,
            "ai_explanation": self.ai_explanation,
            "word_changes": self.word_changes,
        }


@dataclass
class Summary:

    day1: int = 0
    day2: int = 0

    added: int = 0
    deleted: int = 0
    modified: int = 0
    unchanged: int = 0

    def to_dict(self):
        return {
            "day1": self.day1,
            "day2": self.day2,
            "added": self.added,
            "deleted": self.deleted,
            "modified": self.modified,
            "unchanged": self.unchanged,
        }