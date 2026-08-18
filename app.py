import os
import time
from datetime import datetime

import pandas as pd
from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_file
)

from diff_engine import LCSDiff
from excel_writer import ExcelWriter

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Store latest generated file
LATEST_REPORT = None


# =====================================================
# HOME
# =====================================================

@app.route("/")
def index():
    return render_template("index.html")


# =====================================================
# READ FILE
# =====================================================

def read_lines(path):

    ext = os.path.splitext(path)[1].lower()

    if ext == ".csv":

        df = pd.read_csv(path, header=None)

        return (
            df.iloc[:, 0]
            .fillna("")
            .astype(str)
            .str.rstrip()
            .tolist()
        )

    else:

        df = pd.read_excel(path, header=None)

        return (
            df.iloc[:, 0]
            .fillna("")
            .astype(str)
            .str.rstrip()
            .tolist()
        )


# =====================================================
# COMPARE
# =====================================================

@app.route("/compare", methods=["POST"])
def compare():

    global LATEST_REPORT

    start = time.time()

    old_file = request.files.get("log_last_month")
    new_file = request.files.get("log_today")

    if not old_file or not new_file:

        return jsonify({

            "success": False,
            "message": "Please upload both files."

        })

    old_path = os.path.join(
        UPLOAD_FOLDER,
        old_file.filename
    )

    new_path = os.path.join(
        UPLOAD_FOLDER,
        new_file.filename
    )

    old_file.save(old_path)
    new_file.save(new_path)

    old_lines = read_lines(old_path)
    new_lines = read_lines(new_path)

    # Remove empty lines
    old_lines = [x.strip() for x in old_lines if x.strip()]
    new_lines = [x.strip() for x in new_lines if x.strip()]

    diff = LCSDiff()

    result = diff.compare(
        old_lines,
        new_lines
    )

    # -------------------------------------------------
    # Summary
    # -------------------------------------------------

    added = 0
    deleted = 0
    modified = 0
    equal = 0

    preview = []

    for row in result:

        if row.status == "Added":
            added += 1

        elif row.status == "Deleted":
            deleted += 1

        elif row.status == "Modified":
            modified += 1

        else:
            equal += 1

        preview.append({

            "old": row.old_line,
            "new": row.new_line,
            "status": row.status,
            "similarity": row.similarity,
            "ai": ""

        })

    # -------------------------------------------------
    # Save Excel
    # -------------------------------------------------

    filename = (
        "Comparison_" +
        datetime.now().strftime("%Y%m%d_%H%M%S") +
        ".xlsx"
    )

    output_path = os.path.join(
        OUTPUT_FOLDER,
        filename
    )

    writer = ExcelWriter(output_path)

    writer.write(result)

    LATEST_REPORT = output_path

    elapsed = round(
        time.time() - start,
        2
    )

    return jsonify({

        "success": True,

        "summary": {

            "day1": len(old_lines),
            "day2": len(new_lines),

            "added": added,
            "deleted": deleted,
            "modified": modified,
            "equal": equal

        },

        "rows": preview[:100],

        "system": {

            "engine": "LCS + RapidFuzz",

            "execution": elapsed,

            "generated": datetime.now().strftime(
                "%d-%b-%Y %H:%M:%S"
            )

        },

        "download": filename

    })


# =====================================================
# DOWNLOAD
# =====================================================

@app.route("/download")
def download():

    global LATEST_REPORT

    if LATEST_REPORT is None:

        return "No report generated."

    return send_file(

        LATEST_REPORT,

        as_attachment=True

    )


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )