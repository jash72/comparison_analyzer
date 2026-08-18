"""
engine/summary.py

Generates dashboard statistics from DiffRow objects.
"""

from engine.models import Summary


class SummaryGenerator:

    def generate(self, rows):

        summary = Summary()

        summary.day1 = 0
        summary.day2 = 0

        summary.added = 0
        summary.deleted = 0
        summary.modified = 0
        summary.unchanged = 0

        for row in rows:

            if row.old_line:
                summary.day1 += 1

            if row.new_line:
                summary.day2 += 1

            if row.status == "Added":
                summary.added += 1

            elif row.status == "Deleted":
                summary.deleted += 1

            elif row.status == "Modified":
                summary.modified += 1

            elif row.status == "Equal":
                summary.unchanged += 1

        return summary

    # ======================================================

    def change_percentage(self, summary):

        if summary.day1 == 0:
            return 0

        changed = (

            summary.added +
            summary.deleted +
            summary.modified

        )

        return round(

            changed * 100 / summary.day1,

            2

        )

    # ======================================================

    def similarity_percentage(self, summary):

        if summary.day1 == 0:
            return 100

        return round(

            summary.unchanged * 100 / summary.day1,

            2

        )

    # ======================================================

    def chart_data(self, summary):

        return {

            "labels": [

                "Added",

                "Deleted",

                "Modified",

                "Unchanged"

            ],

            "values": [

                summary.added,

                summary.deleted,

                summary.modified,

                summary.unchanged

            ]

        }

    # ======================================================

    def statistics(self, summary):

        return {

            "day1": summary.day1,

            "day2": summary.day2,

            "added": summary.added,

            "deleted": summary.deleted,

            "modified": summary.modified,

            "unchanged": summary.unchanged,

            "change_percentage":

                self.change_percentage(summary),

            "similarity_percentage":

                self.similarity_percentage(summary)

        }