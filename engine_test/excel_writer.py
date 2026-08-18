from datetime import datetime
from difflib import SequenceMatcher
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill,
    Font,
    Border,
    Side,
    Alignment
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import (
    PieChart,
    BarChart,
    Reference
)
from openpyxl.chart.label import DataLabelList

class ExcelWriter:
    def __init__(self):
        # ---------------------------------------------------
        # Fonts
        # ---------------------------------------------------
        self.header_font = Font(
            bold=True,
            color="FFFFFF",
            size=11
        )
        self.title_font = Font(
            bold=True,
            size=16,
            color="1F2937"
        )
        self.normal_font = Font(
            size=10
        )
        # ---------------------------------------------------
        # Borders
        # ---------------------------------------------------
        thin = Side(
            style="thin",
            color="CFCFCF"
        )
        self.border = Border(
            left=thin,
            right=thin,
            top=thin,
            bottom=thin
        )
        # ---------------------------------------------------
        # Alignment
        # ---------------------------------------------------
        self.center = Alignment(
            horizontal="center",
            vertical="center"
        )
        self.left = Alignment(
            horizontal="left",
            vertical="top",
            wrap_text=True
        )
        # ---------------------------------------------------
        # Header Fill
        # ---------------------------------------------------
        self.header_fill = PatternFill(
            fill_type="solid",
            start_color="1F4E78",
            end_color="1F4E78"
        )
        # ---------------------------------------------------
        # Status Colors
        # ---------------------------------------------------
        self.equal_fill = PatternFill(
            fill_type="solid",
            start_color="FFFFFF",
            end_color="FFFFFF"
        )
        self.add_fill = PatternFill(
            fill_type="solid",
            start_color="C6EFCE",
            end_color="C6EFCE"
        )
        self.delete_fill = PatternFill(
            fill_type="solid",
            start_color="FFC7CE",
            end_color="FFC7CE"
        )
        self.modify_fill = PatternFill(
            fill_type="solid",
            start_color="FFF2CC",
            end_color="FFF2CC"
        )
        # ---------------------------------------------------
        # Line Highlight Colors
        # ---------------------------------------------------
        self.old_changed_fill = PatternFill(
            fill_type="solid",
            start_color="F4CCCC",
            end_color="F4CCCC"
        )
        self.new_changed_fill = PatternFill(
            fill_type="solid",
            start_color="D9EAD3",
            end_color="D9EAD3"
        )
        # ---------------------------------------------------
        # Summary Colors
        # ---------------------------------------------------
        self.summary_fill = PatternFill(
            fill_type="solid",
            start_color="D9EAF7",
            end_color="D9EAF7"
        )
        self.metric_fill = PatternFill(
            fill_type="solid",
            start_color="E2F0D9",
            end_color="E2F0D9"
        ) 
    # ============================================================
    # Main Entry
    # ============================================================

    def write(self, rows, summary, output_file):

        wb = Workbook()

        ws = wb.active
        ws.title = "Comparison"

        self.create_comparison_sheet(
            ws,
            rows
        )

        self.create_summary_sheet(
            wb,
            summary
        )

        self.create_statistics_sheet(
            wb,
            summary
        )
        
        self.finalize_workbook(wb)
        
        self.optimize_workbook(wb)

        wb.save(output_file)


    # ============================================================
    # Comparison Sheet
    # ============================================================

    def create_comparison_sheet(self, ws, rows):

        self.write_report_title(ws)

        self.write_metadata(ws)

        self.write_headers(ws)

        self.write_rows(ws, rows)

        self.freeze_sheet(ws)

        self.enable_filter(ws)

        self.auto_size_columns(ws)


    # ============================================================
    # Report Title
    # ============================================================

    def write_report_title(self, ws):

        ws.merge_cells("A1:G1")

        cell = ws["A1"]

        cell.value = "AI DEVICE LOG COMPARISON REPORT"

        cell.font = self.title_font

        cell.alignment = self.center


    # ============================================================
    # Metadata
    # ============================================================

    def write_metadata(self, ws):

        ws["A2"] = "Generated"

        ws["B2"] = datetime.now().strftime(
            "%d-%b-%Y %H:%M:%S"
        )

        ws["D2"] = "Generated By"

        ws["E2"] = "AI Device Log Analyzer"

        ws["A3"] = "Comparison Type"

        ws["B3"] = "Configuration Difference"

        ws["D3"] = "Version"

        ws["E3"] = "1.0"

        for row in range(2, 4):

            for col in [1, 4]:
                c = ws.cell(row, col)

                c.font = Font(bold=True)

                c.fill = self.summary_fill

                c.border = self.border

            for col in [2, 5]:

                c = ws.cell(row, col)

                c.border = self.border


    # ============================================================
    # Headers
    # ============================================================

    def write_headers(self, ws):
        headers = [
            "Old Line",
            "Previous Configuration",
            "New Line",
            "Current Configuration",
            "Status",
            "Similarity (%)",
            "changed Words",
            "AI Explanation"
        ]
        header_row = 5

        for col, text in enumerate(headers, 1):
            cell = ws.cell(
                row=header_row,
                column=col,
                value=text
            )
            cell.fill = self.header_fill
            cell.font = self.header_font
            cell.border = self.border
            cell.alignment = self.center


    # ============================================================
    # Freeze Panes
    # ============================================================

    def freeze_sheet(self, ws):
        ws.freeze_panes = "A6"


    # ============================================================
    # Auto Filter
    # ============================================================

    def enable_filter(self, ws):
        ws.auto_filter.ref = f"A5:G{ws.max_row}"
            
    # ============================================================
    # Write Comparison Rows
    # ============================================================

    def write_rows(self, ws, rows):

        excel_row = 7

        for diff in rows:

            ws.cell(excel_row, 1).value = (
                diff.old_number if diff.old_number else ""
            )

            ws.cell(excel_row, 2).value = diff.old_line

            ws.cell(excel_row, 3).value = (
                diff.new_number if diff.new_number else ""
            )

            ws.cell(excel_row, 4).value = diff.new_line

            ws.cell(excel_row, 5).value = diff.status

            ws.cell(excel_row, 6).value = diff.similarity

            changed = ""

            if diff.status == "Modified":

                changed = self.get_changed_words(

                    diff.old_line,

                    diff.new_line

                )

            ws.cell(excel_row,7).value = changed

            ws.cell(excel_row,8).value = diff.ai_explanation

            self.style_data_row(
                ws,
                excel_row,
                diff
            )

            excel_row += 1


    # ============================================================
    # Apply Formatting
    # ============================================================

    def style_data_row(self, ws, row_no, diff):
        if diff.status == "Added":
            fill = self.add_fill

        elif diff.status == "Deleted":
            fill = self.delete_fill

        elif diff.status == "Modified":
            fill = self.modify_fill

        else:
            fill = self.equal_fill

        for col in range(1, 9):
            cell = ws.cell(row_no, col)
            cell.border = self.border
            cell.alignment = self.left
            cell.font = self.normal_font
            cell.fill = fill

        # ------------------------------------
        # Highlight only changed side
        # ------------------------------------

        if diff.status == "Added":
            ws.cell(row_no, 4).fill = self.new_changed_fill

        elif diff.status == "Deleted":
            ws.cell(row_no, 2).fill = self.old_changed_fill

        elif diff.status == "Modified":
            ws.cell(row_no, 2).fill = self.old_changed_fill
            ws.cell(row_no, 4).fill = self.new_changed_fill

        # ------------------------------------
        # Status color
        # ------------------------------------

        status = ws.cell(row_no, 5)

        if diff.status == "Added":
            status.font = Font(
                bold=True,
                color="006100"
            )

        elif diff.status == "Deleted":
            status.font = Font(
                bold=True,
                color="9C0006"
            )

        elif diff.status == "Modified":
            status.font = Font(
                bold=True,
                color="9C6500"
            )

        else:

            status.font = Font(
                bold=True,
                color="404040"
            )

        # ------------------------------------
        # Similarity formatting
        # ------------------------------------

        sim = ws.cell(row_no, 6)

        if diff.status == "Modified":

            sim.number_format = '0"%"'

        elif diff.status == "Equal":

            sim.number_format = '0"%"'

        # ------------------------------------
        # Row Height
        # ------------------------------------

        longest = max(

            len(str(diff.old_line)),

            len(str(diff.new_line))

        )

        if longest < 80:

            ws.row_dimensions[row_no].height = 22

        elif longest < 150:

            ws.row_dimensions[row_no].height = 40

        else:

            ws.row_dimensions[row_no].height = 70


    # ============================================================
    # Auto Column Width
    # ============================================================

    def auto_size_columns(self, ws):

        widths = {

            "A": 12,
            "B": 90,
            "C": 12,
            "D": 90,
            "E": 15,
            "F": 12,
            "G": 45,
            "H": 60

        }

        for col, width in widths.items():

            ws.column_dimensions[col].width = width


    # ============================================================
    # Zebra Striping
    # ============================================================

    def alternate_rows(self, ws):

        stripe = PatternFill(

            fill_type="solid",

            start_color="F9F9F9",

            end_color="F9F9F9"

        )

        for row in range(6, ws.max_row + 1):

            if row % 2 == 0:

                for cell in ws[row]:

                    if cell.fill == self.equal_fill:

                        cell.fill = stripe


    # ============================================================
    # Changed Words
    # ============================================================

    def get_changed_words(self, old_text, new_text):

        old_words = old_text.split()

        new_words = new_text.split()

        matcher = SequenceMatcher(

            None,

            old_words,

            new_words

        )

        changes = []

        for tag, i1, i2, j1, j2 in matcher.get_opcodes():

            if tag == "equal":

                continue

            old = " ".join(old_words[i1:i2])

            new = " ".join(new_words[j1:j2])

            if tag == "replace":

                changes.append(

                    f"{old} → {new}"

                )

            elif tag == "delete":

                changes.append(

                    f"Removed: {old}"

                )

            elif tag == "insert":

                changes.append(

                    f"Added: {new}"

                )

        return "\n".join(changes)
        
    # ============================================================
    # Summary Sheet
    # ============================================================

    def create_summary_sheet(self, wb, summary):

        ws = wb.create_sheet("Summary")

        # -------------------------------------------------------
        # Title
        # -------------------------------------------------------

        ws.merge_cells("A1:D1")

        cell = ws["A1"]

        cell.value = "AI DEVICE LOG ANALYZER SUMMARY"

        cell.font = Font(
            bold=True,
            size=18,
            color="1F2937"
        )

        cell.alignment = self.center

        # -------------------------------------------------------
        # Report Information
        # -------------------------------------------------------

        ws["A3"] = "Generated On"
        ws["B3"] = datetime.now().strftime("%d-%b-%Y %H:%M:%S")

        ws["A4"] = "Generated By"
        ws["B4"] = "AI Device Log Analyzer"

        ws["A5"] = "Report Type"
        ws["B5"] = "Configuration Comparison"

        for row in range(3, 6):

            ws[f"A{row}"].font = Font(bold=True)

            ws[f"A{row}"].fill = self.summary_fill

            ws[f"A{row}"].border = self.border

            ws[f"B{row}"].border = self.border

        # -------------------------------------------------------
        # Statistics
        # -------------------------------------------------------

        start = 8

        metrics = [

            ("Day 1 Logs", summary.day1),

            ("Day 2 Logs", summary.day2),

            ("Added", summary.added),

            ("Deleted", summary.deleted),

            ("Modified", summary.modified),

            ("Unchanged", summary.unchanged)

        ]

        for index, (title, value) in enumerate(metrics):

            r = start + index

            ws.cell(r, 1).value = title

            ws.cell(r, 2).value = value

            ws.cell(r, 1).font = Font(bold=True)

            ws.cell(r, 1).fill = self.metric_fill

            ws.cell(r, 1).border = self.border

            ws.cell(r, 2).border = self.border

        # -------------------------------------------------------
        # Percentages
        # -------------------------------------------------------

        total_changes = (

            summary.added +
            summary.deleted +
            summary.modified

        )

        change_percent = 0

        similarity = 100

        if summary.day1 > 0:

            change_percent = round(

                total_changes /
                summary.day1 * 100,

                2

            )

            similarity = round(

                summary.unchanged /
                summary.day1 * 100,

                2

            )

        ws["A16"] = "Change %"

        ws["B16"] = change_percent

        ws["A17"] = "Similarity %"

        ws["B17"] = similarity

        ws["B16"].number_format = '0.00"%"'

        ws["B17"].number_format = '0.00"%"'

        for row in [16, 17]:

            ws[f"A{row}"].font = Font(bold=True)

            ws[f"A{row}"].fill = self.metric_fill

            ws[f"A{row}"].border = self.border

            ws[f"B{row}"].border = self.border

        # -------------------------------------------------------
        # Legend
        # -------------------------------------------------------

        self.create_legend(ws)

        # -------------------------------------------------------
        # Column Width
        # -------------------------------------------------------

        ws.column_dimensions["A"].width = 28
        ws.column_dimensions["B"].width = 20
        ws.column_dimensions["D"].width = 20
        ws.column_dimensions["E"].width = 30


    # ============================================================
    # Legend
    # ============================================================

    def create_legend(self, ws):

        ws["D3"] = "Legend"

        ws["D3"].font = Font(
            bold=True,
            size=13
        )

        legend = [

            ("Added", self.add_fill),

            ("Deleted", self.delete_fill),

            ("Modified", self.modify_fill),

            ("Equal", self.equal_fill)

        ]

        row = 5

        for status, fill in legend:

            color = ws.cell(row, 4)

            color.fill = fill

            color.border = self.border

            text = ws.cell(row, 5)

            text.value = status

            text.border = self.border

            row += 1

    # ============================================================
    # Statistics Sheet
    # ============================================================

    def create_statistics_sheet(self, wb, summary):

        ws = wb.create_sheet("Statistics")

        # ----------------------------------------------------
        # Title
        # ----------------------------------------------------

        ws.merge_cells("A1:D1")

        title = ws["A1"]

        title.value = "COMPARISON STATISTICS"

        title.font = Font(
            size=18,
            bold=True,
            color="1F2937"
        )

        title.alignment = self.center

        # ----------------------------------------------------
        # Data
        # ----------------------------------------------------

        ws["A3"] = "Status"
        ws["B3"] = "Count"

        ws["A4"] = "Added"
        ws["B4"] = summary.added

        ws["A5"] = "Deleted"
        ws["B5"] = summary.deleted

        ws["A6"] = "Modified"
        ws["B6"] = summary.modified

        ws["A7"] = "Unchanged"
        ws["B7"] = summary.unchanged

        # Style headers

        for cell in ws[3]:

            cell.fill = self.header_fill

            cell.font = self.header_font

            cell.border = self.border

            cell.alignment = self.center

        # Style data rows

        for row in range(4, 8):

            ws.cell(row,1).border = self.border
            ws.cell(row,2).border = self.border

        ws["A4"].fill = self.add_fill
        ws["A5"].fill = self.delete_fill
        ws["A6"].fill = self.modify_fill
        ws["A7"].fill = self.equal_fill

        # ----------------------------------------------------
        # KPI Section
        # ----------------------------------------------------

        total_changes = (

            summary.added +

            summary.deleted +

            summary.modified

        )

        similarity = 100

        if summary.day1:

            similarity = round(

                summary.unchanged *

                100 /

                summary.day1,

                2

            )

        ws["D3"] = "Total Day1"
        ws["E3"] = summary.day1

        ws["D4"] = "Total Day2"
        ws["E4"] = summary.day2

        ws["D5"] = "Total Changes"
        ws["E5"] = total_changes

        ws["D6"] = "Similarity %"
        ws["E6"] = similarity

        ws["E6"].number_format = '0.00"%"'

        for row in range(3,7):

            ws.cell(row,4).fill = self.summary_fill

            ws.cell(row,4).font = Font(bold=True)

            ws.cell(row,4).border = self.border

            ws.cell(row,5).border = self.border

        # ----------------------------------------------------
        # Column Widths
        # ----------------------------------------------------

        ws.column_dimensions["A"].width = 22
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["D"].width = 22
        ws.column_dimensions["E"].width = 18

        # ----------------------------------------------------
        # Charts
        # ----------------------------------------------------

        self.add_pie_chart(ws)

        self.add_bar_chart(ws)


    # ============================================================
    # Pie Chart
    # ============================================================

    def add_pie_chart(self, ws):

        pie = PieChart()

        labels = Reference(

            ws,

            min_col=1,

            min_row=4,

            max_row=7

        )

        data = Reference(

            ws,

            min_col=2,

            min_row=3,

            max_row=7

        )

        pie.add_data(

            data,

            titles_from_data=True

        )

        pie.set_categories(labels)

        pie.title = "Change Distribution"

        pie.height = 8

        pie.width = 10

        pie.dataLabels = DataLabelList()

        pie.dataLabels.showPercent = True

        pie.dataLabels.showVal = True

        ws.add_chart(

            pie,

            "A10"

        )
        

    # ============================================================
    # Bar Chart
    # ============================================================

    def add_bar_chart(self, ws):

        chart = BarChart()

        labels = Reference(

            ws,

            min_col=1,

            min_row=4,

            max_row=7

        )

        data = Reference(

            ws,

            min_col=2,

            min_row=3,

            max_row=7

        )

        chart.add_data(

            data,

            titles_from_data=True

        )

        chart.set_categories(labels)

        chart.title = "Configuration Changes"

        chart.height = 8

        chart.width = 14

        chart.y_axis.title = "Count"

        chart.x_axis.title = "Status"

        ws.add_chart(

            chart,

            "J10"

        )
            
    # ============================================================
    # Auto Row Heights
    # ============================================================

    def auto_row_heights(self, ws):

        for row in range(6, ws.max_row + 1):

            old_text = str(ws.cell(row, 2).value or "")
            new_text = str(ws.cell(row, 4).value or "")
            ai_text = str(ws.cell(row, 8).value or "")

            longest = max(
                len(old_text),
                len(new_text),
                len(ai_text)
            )

            if longest < 80:
                height = 22

            elif longest < 150:
                height = 40

            elif longest < 250:
                height = 65

            else:
                height = 90

            ws.row_dimensions[row].height = height


    # ============================================================
    # Alternate Rows
    # ============================================================

    def apply_zebra_rows(self, ws):

        stripe = PatternFill(
            fill_type="solid",
            start_color="F8F9FA",
            end_color="F8F9FA"
        )

        for row in range(6, ws.max_row + 1):

            if row % 2 == 0:

                status = ws.cell(row, 5).value

                if status == "Equal":

                    for col in range(1, 9):

                        ws.cell(row, col).fill = stripe
                        

    # ============================================================
    # Print Settings
    # ============================================================

    def configure_print(self, ws):

        ws.page_setup.orientation = "landscape"

        ws.page_setup.paperSize = ws.PAPERSIZE_A4

        ws.page_setup.fitToWidth = 1

        ws.page_setup.fitToHeight = False

        ws.print_title_rows = "1:5"

        ws.sheet_view.showGridLines = True

        ws.print_options.gridLines = False


    # ============================================================
    # Header Footer
    # ============================================================

    def add_header_footer(self, ws):

        ws.oddHeader.center.text = (
            "AI Device Log Analyzer"
        )

        ws.oddHeader.center.size = 12

        ws.oddHeader.center.font = "Arial,Bold"

        ws.oddFooter.left.text = (
            "Generated by AI Device Log Analyzer"
        )

        ws.oddFooter.right.text = (
            "Page &[Page] of &[Pages]"
        )
            
    # ============================================================
    # Workbook Properties
    # ============================================================

    def set_workbook_properties(self, wb):

        wb.properties.creator = "AI Device Log Analyzer"

        wb.properties.title = "Configuration Comparison Report"

        wb.properties.subject = "Device Configuration Comparison"

        wb.properties.description = (
            "Generated automatically by AI Device Log Analyzer."
        )

        wb.properties.company = "AI Device Log Analyzer"
            
    # ============================================================
    # Hyperlinks
    # ============================================================

    def add_navigation_links(self, wb):

        summary = wb["Summary"]

        stats = wb["Statistics"]

        summary["D12"] = "Open Comparison"

        summary["D12"].hyperlink = (
            "#Comparison!A1"
        )

        summary["D12"].style = "Hyperlink"

        stats["D8"] = "Open Comparison"

        stats["D8"].hyperlink = (
            "#Comparison!A1"
        )

        stats["D8"].style = "Hyperlink"
        

    # ============================================================
    # Protect Sheets
    # ============================================================

    def protect_sheet(self, ws):

        ws.protection.sheet = True

        ws.protection.enable()

        ws.protection.sort = True

        ws.protection.autoFilter = True
            
    # ============================================================
    # Final Formatting
    # ============================================================

    def finalize_workbook(self, wb):

        self.set_workbook_properties(wb)

        self.add_navigation_links(wb)

        for ws in wb.worksheets:

            self.configure_print(ws)

            self.add_header_footer(ws)

            self.protect_sheet(ws)

    # ============================================================
    # Remove Empty Rows
    # ============================================================

    def remove_empty_rows(self, ws):

        row = ws.max_row

        while row > 1:

            empty = True

            for cell in ws[row]:

                if cell.value not in ("", None):
                    empty = False
                    break

            if empty:
                ws.delete_rows(row)

            row -= 1
            
    # ============================================================
    # Remove Empty Columns
    # ============================================================

    def remove_empty_columns(self, ws):

        col = ws.max_column

        while col > 1:

            empty = True

            for row in range(1, ws.max_row + 1):

                if ws.cell(row, col).value not in ("", None):

                    empty = False

                    break

            if empty:

                ws.delete_cols(col)

            col -= 1

    # ============================================================
    # Freeze View
    # ============================================================

    def setup_view(self, ws):

        ws.freeze_panes = "A6"

        ws.sheet_view.zoomScale = 90

        ws.sheet_view.showGridLines = True
        
        
    # ============================================================
    # Highlight Summary Cards
    # ============================================================

    def beautify_summary(self, ws):

        for row in range(8, 18):

            ws.cell(row, 1).font = Font(

                bold=True,

                size=11

            )

            ws.cell(row, 2).font = Font(

                bold=True,

                size=12

            )
            
    # ============================================================
    # Optimize Workbook
    # ============================================================

    def optimize_workbook(self, wb):

        for ws in wb.worksheets:

            self.remove_empty_rows(ws)

            self.remove_empty_columns(ws)

            self.setup_view(ws)

        if "Summary" in wb.sheetnames:

            self.beautify_summary(

                wb["Summary"]

            )
            
