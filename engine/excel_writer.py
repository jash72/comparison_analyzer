from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter


class ExcelWriter:

    def __init__(self, output_path):

        self.output_path = output_path


    def write(
        self,
        diff_rows,
        ai_explanations=None
    ):

        wb = Workbook()

        ws = wb.active

        ws.title = "Comparison"


        # =================================================
        # COLORS
        # =================================================

        header_fill = PatternFill(
            fill_type="solid",
            start_color="1F4E78",
            end_color="1F4E78"
        )


        added_fill = PatternFill(
            fill_type="solid",
            start_color="C6EFCE",
            end_color="C6EFCE"
        )


        deleted_fill = PatternFill(
            fill_type="solid",
            start_color="FFC7CE",
            end_color="FFC7CE"
        )


        modified_fill = PatternFill(
            fill_type="solid",
            start_color="FFF2CC",
            end_color="FFF2CC"
        )


        equal_fill = PatternFill(
            fill_type="solid",
            start_color="FFFFFF",
            end_color="FFFFFF"
        )


        # =================================================
        # HEADER
        # =================================================

        headers = [

            "Old Config",

            "New Config",

            "Status",

            "Similarity",

            "AI Explanation"

        ]


        ws.append(headers)


        for cell in ws[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = header_fill

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )


        # =================================================
        # DATA
        # =================================================

        for index, row in enumerate(diff_rows):

            # ---------------------------------------------
            # Get explanation
            # ---------------------------------------------

            if (
                ai_explanations is not None
                and index < len(ai_explanations)
            ):

                explanation = (
                    ai_explanations[index]
                    or "No explanation available."
                )

            else:

                explanation = (
                    "No explanation available."
                )


            # ---------------------------------------------
            # Write row
            # ---------------------------------------------

            ws.append([

                row.old_line,

                row.new_line,

                row.status,

                row.similarity,

                explanation

            ])


            current = ws.max_row


            # ---------------------------------------------
            # Wrap text
            # ---------------------------------------------

            ws[f"A{current}"].alignment = Alignment(
                vertical="top",
                wrap_text=True
            )


            ws[f"B{current}"].alignment = Alignment(
                vertical="top",
                wrap_text=True
            )


            ws[f"E{current}"].alignment = Alignment(
                vertical="top",
                wrap_text=True
            )


            # ---------------------------------------------
            # Status colors
            # ---------------------------------------------

            if row.status == "Added":

                ws[f"B{current}"].fill = added_fill

                ws[f"C{current}"].fill = added_fill


            elif row.status == "Deleted":

                ws[f"A{current}"].fill = deleted_fill

                ws[f"C{current}"].fill = deleted_fill


            elif row.status == "Modified":

                ws[f"A{current}"].fill = modified_fill

                ws[f"B{current}"].fill = modified_fill

                ws[f"C{current}"].fill = modified_fill


            else:

                ws[f"A{current}"].fill = equal_fill

                ws[f"B{current}"].fill = equal_fill


        # =================================================
        # COLUMN WIDTHS
        # =================================================

        ws.column_dimensions["A"].width = 45

        ws.column_dimensions["B"].width = 45

        ws.column_dimensions["C"].width = 15

        ws.column_dimensions["D"].width = 15

        ws.column_dimensions["E"].width = 65


        # =================================================
        # ROW HEIGHT
        # =================================================

        for row in ws.iter_rows(
            min_row=2
        ):

            for cell in row:

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )


        # =================================================
        # FREEZE HEADER
        # =================================================

        ws.freeze_panes = "A2"


        # =================================================
        # FILTER
        # =================================================

        ws.auto_filter.ref = (
            f"A1:E{ws.max_row}"
        )


        # =================================================
        # SAVE
        # =================================================

        wb.save(self.output_path)