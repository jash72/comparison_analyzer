from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo


class ExcelWriter:

    def __init__(self, output_path):
        self.output_path = output_path

    def write(self, diff_rows):

        wb = Workbook()
        ws = wb.active
        ws.title = "Comparison"

        # -------------------------
        # Colors
        # -------------------------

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

        # -------------------------
        # Header
        # -------------------------

        headers = [
            "Old Config",
            "New Config",
            "Status",
            "Similarity"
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

        # -------------------------
        # Data
        # -------------------------

        for row in diff_rows:

            ws.append([
                row.old_line,
                row.new_line,
                row.status,
                row.similarity
            ])

            current = ws.max_row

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

        # -------------------------
        # Auto Width
        # -------------------------

        for column_cells in ws.columns:

            length = 0
            letter = get_column_letter(column_cells[0].column)

            for cell in column_cells:

                try:
                    if len(str(cell.value)) > length:
                        length = len(str(cell.value))
                except:
                    pass

            ws.column_dimensions[letter].width = min(length + 5, 100)

        # -------------------------
        # Freeze Header
        # -------------------------

        ws.freeze_panes = "A2"

        # -------------------------
        # Auto Filter
        # -------------------------

        ws.auto_filter.ref = f"A1:D{ws.max_row}"

        wb.save(self.output_path)