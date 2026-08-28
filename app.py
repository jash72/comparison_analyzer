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
from engine_test.ai_explainer import explain_change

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
    ai_explanations = []

    for row in result:
        
        ai_explanation = ""

        if row.status == "Added":
            added += 1
            try:
                ai_explanation = explain_change(
                    row.old_line,
                    row.new_line
                )
            except Exception as e:
                print("ollama error:", str(e))
                ai_explanation = "Error generating AI explanation."

        elif row.status == "Deleted":
            deleted += 1
            try:
                ai_explanation = explain_change(
                    row.old_line,
                    row.new_line
                )
            except Exception as e:
                print("ollama error:", str(e))
                ai_explanation = "Error generating AI explanation."

        elif row.status == "Modified":
            modified += 1
            try:
                ai_explanation = explain_change(
                    row.old_line,
                    row.new_line
                )
            except Exception as e:
                print("ollama error:", str(e))
                ai_explanation = "Error generating AI explanation."
            

        else:
            equal += 1
            ai_explanation = "No change in configuration line."

        ai_explanations.append(ai_explanation)
        
        preview.append({

            "old": row.old_line,
            "new": row.new_line,
            "status": row.status,
            "similarity": row.similarity,
            "ai": ai_explanation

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

    writer.write(result, ai_explanations)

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