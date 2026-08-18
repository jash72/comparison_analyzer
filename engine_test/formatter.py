"""
engine/formatter.py

Converts DiffRow objects into
frontend/API friendly JSON.
"""

from math import ceil


class Formatter:

    # ==========================================================
    # Convert DiffRow -> dict
    # ==========================================================

    def row_to_dict(self, row):

        return {

            "old_number": row.old_number,

            "new_number": row.new_number,

            "old_line": row.old_line,

            "new_line": row.new_line,

            "status": row.status,

            "similarity": row.similarity,

            "ai_explanation": row.ai_explanation,

            "word_changes": row.word_changes

        }

    # ==========================================================
    # Convert List[DiffRow]
    # ==========================================================

    def rows_to_json(self, rows):

        return [

            self.row_to_dict(row)

            for row in rows

        ]

    # ==========================================================
    # Search
    # ==========================================================

    def search(self, rows, keyword):

        keyword = keyword.lower().strip()

        if keyword == "":
            return rows

        filtered = []

        for row in rows:

            if keyword in row.old_line.lower():

                filtered.append(row)

                continue

            if keyword in row.new_line.lower():

                filtered.append(row)

                continue

            if keyword in row.status.lower():

                filtered.append(row)

        return filtered

    # ==========================================================
    # Filter by Status
    # ==========================================================

    def filter_status(self, rows, status):

        status = status.lower()

        if status == "all":
            return rows

        return [

            row

            for row in rows

            if row.status.lower() == status

        ]

    # ==========================================================
    # Pagination
    # ==========================================================

    def paginate(

            self,

            rows,

            page=1,

            page_size=100

    ):

        total = len(rows)

        total_pages = max(

            1,

            ceil(total / page_size)

        )

        page = max(

            1,

            min(page, total_pages)

        )

        start = (page - 1) * page_size

        end = start + page_size

        return {

            "page": page,

            "page_size": page_size,

            "total_rows": total,

            "total_pages": total_pages,

            "rows": self.rows_to_json(

                rows[start:end]

            )

        }

    # ==========================================================
    # Dashboard Response
    # ==========================================================

    def dashboard_response(

            self,

            rows,

            summary,

            page=1,

            page_size=100

    ):

        paged = self.paginate(

            rows,

            page,

            page_size

        )

        return {

            "summary": summary.to_dict(),

            "table": paged

        }

    # ==========================================================
    # Export
    # ==========================================================

    def export(self, rows):

        export = []

        for row in rows:

            export.append({

                "Old Line No": row.old_number,

                "Old Configuration": row.old_line,

                "New Line No": row.new_number,

                "New Configuration": row.new_line,

                "Status": row.status,

                "Similarity": row.similarity,

                "AI Explanation": row.ai_explanation

            })

        return export