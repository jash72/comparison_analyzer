from engine_test.reader import FileReader
from engine_test.normalizer import Normalizer
from engine_test.matcher import Matcher
from engine_test.summary import SummaryGenerator


class DiffEngine:

    def __init__(self):

        self.reader = FileReader()

        self.normalizer = Normalizer()

        self.matcher = Matcher()

        self.summary = SummaryGenerator()

    # =====================================================

    def compare(self, old_file, new_file):

        # -------------------------
        # Read files
        # -------------------------

        old_lines = self.reader.read(old_file)

        new_lines = self.reader.read(new_file)

        # -------------------------
        # Normalize
        # -------------------------

        old_lines = self.normalizer.normalize(old_lines)

        new_lines = self.normalizer.normalize(new_lines)

        # -------------------------
        # Compare
        # -------------------------

        rows = self.matcher.compare(

            old_lines,

            new_lines

        )

        # -------------------------
        # Summary
        # -------------------------

        summary = self.summary.generate(rows)

        return {

            "rows": rows,

            "summary": summary

        }