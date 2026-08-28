from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter


class ExcelWriter:

    def __init__(self, output_path):
        self.output_path = output_path

    def write(self, diff_rows, ai_explanations=None):

        wb = Workbook()
        ws = wb.active
        ws.title = "Comparison"

        # =====================================================
        # COLORS
        # =====================================================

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

        # =====================================================
        # HEADER
        # =====================================================

        headers = [
            "Old Config",
            "New Config",
            "Status",
            "Similarity",
            "AI Explainer"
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

        # =====================================================
        # DATA
        # =====================================================

        for index, row in enumerate(diff_rows):

            # -------------------------------------------------
            # Get AI explanation
            # -------------------------------------------------

            if (
                ai_explanations is not None
                and index < len(ai_explanations)
            ):

                explanation = ai_explanations[index]

            else:

                explanation = "error: no explanation"

            # -------------------------------------------------
            # Add row
            # -------------------------------------------------

            ws.append([
                row.old_line,
                row.new_line,
                row.status,
                row.similarity,
                explanation
            ])

            current = ws.max_row

            # -------------------------------------------------
            # Apply status colors
            # -------------------------------------------------

            if row.status == "Added":

                ws[f"B{current}"].fill = added_fill

            elif row.status == "Deleted":

                ws[f"A{current}"].fill = deleted_fill

            elif row.status == "Modified":

                ws[f"A{current}"].fill = modified_fill
                ws[f"B{current}"].fill = modified_fill

            else:

                ws[f"A{current}"].fill = equal_fill
                ws[f"B{current}"].fill = equal_fill

        # =====================================================
        # ALIGNMENT
        # =====================================================

        for row in ws.iter_rows(
            min_row=2,
            max_row=ws.max_row
        ):

            for cell in row:

                cell.alignment = Alignment(
                    vertical="top",
                    wrap_text=True
                )

        # =====================================================
        # COLUMN WIDTH
        # =====================================================

        for column_cells in ws.columns:

            length = 0

            letter = get_column_letter(
                column_cells[0].column
            )

            for cell in column_cells:

                try:

                    if cell.value is not None:

                        value_length = len(
                            str(cell.value)
                        )

                        if value_length > length:
                            length = value_length

                except Exception:
                    pass

            # AI explanation needs more space
            if letter == "E":

                ws.column_dimensions[letter].width = 60

            else:

                ws.column_dimensions[letter].width = min(
                    length + 5,
                    100
                )

        # =====================================================
        # HEADER HEIGHT
        # =====================================================

        ws.row_dimensions[1].height = 25

        # =====================================================
        # FREEZE HEADER
        # =====================================================

        ws.freeze_panes = "A2"

        # =====================================================
        # AUTO FILTER
        # =====================================================

        ws.auto_filter.ref = f"A1:E{ws.max_row}"

        # =====================================================
        # SAVE
        # =====================================================

        wb.save(self.output_path)

        print(
            f"Excel report created: {self.output_path}"
        )