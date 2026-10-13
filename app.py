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

from werkzeug.utils import secure_filename

from engine.diff_engine import LCSDiff
from engine.excel_writer import ExcelWriter
from engine.ai_explainer import OllamaExplainer


# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)


# =========================================================
# FOLDERS
# =========================================================

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)


# =========================================================
# LATEST GENERATED REPORT
# =========================================================

LATEST_REPORT = None


# =========================================================
# OLLAMA AI EXPLAINER
# =========================================================

ai_explainer = OllamaExplainer()


# =========================================================
# HOME / DASHBOARD
# =========================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )


# =========================================================
# UPLOADED LOGS PAGE
# =========================================================

@app.route("/uploads")
def uploads():

    files = []

    try:

        for filename in os.listdir(
            UPLOAD_FOLDER
        ):

            path = os.path.join(
                UPLOAD_FOLDER,
                filename
            )

            if not os.path.isfile(path):
                continue

            files.append({

                "name": filename,

                "size": os.path.getsize(
                    path
                ),

                "modified": datetime.fromtimestamp(
                    os.path.getmtime(path)
                ).strftime(
                    "%d-%b-%Y %H:%M:%S"
                )

            })


        # Newest files first

        files.sort(
            key=lambda x: x["modified"],
            reverse=True
        )


        return render_template(
            "uploads.html",
            files=files
        )


    except Exception as e:

        app.logger.exception(
            "Error loading uploads page"
        )

        return (
            f"Error loading uploaded files: {e}"
        ), 500


# =========================================================
# DOWNLOAD UPLOADED LOG
# =========================================================

@app.route(
    "/download-upload/<filename>"
)
def download_upload(filename):

    filename = secure_filename(
        filename
    )


    if not filename:

        return (
            "Invalid filename."
        ), 400


    path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )


    if not os.path.isfile(path):

        return (
            "Uploaded file not found."
        ), 404


    return send_file(
        path,
        as_attachment=True
    )

@app.route("/logs-download")
def logs_download():
    return render_template("logs_download.html")
# =========================================================
# DELETE UPLOADED LOG
# =========================================================

@app.route(
    "/delete-upload/<filename>",
    methods=["POST"]
)
def delete_upload(filename):

    filename = secure_filename(
        filename
    )


    if not filename:

        return jsonify({

            "success": False,

            "message":
                "Invalid filename."

        }), 400


    path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )


    if not os.path.isfile(path):

        return jsonify({

            "success": False,

            "message":
                "Uploaded file not found."

        }), 404


    try:

        os.remove(path)


        return jsonify({

            "success": True,

            "message":
                f"{filename} deleted successfully."

        })


    except Exception as e:

        app.logger.exception(
            "Error deleting upload"
        )


        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# =========================================================
# REPORTS PAGE
# =========================================================

@app.route("/reports")
def reports():

    reports = []

    try:

        for filename in os.listdir(
            OUTPUT_FOLDER
        ):

            path = os.path.join(
                OUTPUT_FOLDER,
                filename
            )


            if not os.path.isfile(path):

                continue


            if not filename.lower().endswith(
                ".xlsx"
            ):

                continue


            reports.append({

                "name": filename,

                "size": os.path.getsize(
                    path
                ),

                "modified": datetime.fromtimestamp(
                    os.path.getmtime(path)
                ).strftime(
                    "%d-%b-%Y %H:%M:%S"
                )

            })


        # Newest report first

        reports.sort(
            key=lambda x: x["modified"],
            reverse=True
        )


        return render_template(
            "reports.html",
            reports=reports
        )


    except Exception as e:

        app.logger.exception(
            "Error loading reports page"
        )


        return (
            f"Error loading reports: {e}"
        ), 500


# =========================================================
# DOWNLOAD SPECIFIC REPORT
# =========================================================

@app.route(
    "/download/<filename>"
)
def download_report(filename):

    filename = secure_filename(
        filename
    )


    if not filename:

        return (
            "Invalid filename."
        ), 400


    path = os.path.join(
        OUTPUT_FOLDER,
        filename
    )


    if not os.path.isfile(path):

        return (
            "Report not found."
        ), 404


    return send_file(
        path,
        as_attachment=True
    )


# =========================================================
# DELETE REPORT
# =========================================================

@app.route(
    "/delete-report/<filename>",
    methods=["POST"]
)
def delete_report(filename):

    global LATEST_REPORT


    filename = secure_filename(
        filename
    )


    if not filename:

        return jsonify({

            "success": False,

            "message":
                "Invalid filename."

        }), 400


    path = os.path.join(
        OUTPUT_FOLDER,
        filename
    )


    if not os.path.isfile(path):

        return jsonify({

            "success": False,

            "message":
                "Report not found."

        }), 404


    try:

        os.remove(path)


        # Clear latest report if deleted

        if (
            LATEST_REPORT
            and os.path.abspath(
                LATEST_REPORT
            )
            == os.path.abspath(path)
        ):

            LATEST_REPORT = None


        return jsonify({

            "success": True,

            "message":
                f"{filename} deleted successfully."

        })


    except Exception as e:

        app.logger.exception(
            "Error deleting report"
        )


        return jsonify({

            "success": False,

            "message":
                str(e)

        }), 500


# =========================================================
# SETTINGS
# =========================================================

@app.route("/settings")
def settings():

    return render_template(
        "settings.html"
    )


# =========================================================
# READ EXCEL / CSV
# =========================================================

def read_lines(path):

    extension = os.path.splitext(
        path
    )[1].lower()


    # -----------------------------------------------------
    # CSV
    # -----------------------------------------------------

    if extension == ".csv":

        df = pd.read_csv(
            path,
            header=None
        )


    # -----------------------------------------------------
    # Excel
    # -----------------------------------------------------

    elif extension in [
        ".xlsx",
        ".xls"
    ]:

        df = pd.read_excel(
            path,
            header=None
        )


    else:

        raise ValueError(
            "Unsupported file type. "
            "Use .xlsx, .xls or .csv."
        )


    # -----------------------------------------------------
    # Empty file
    # -----------------------------------------------------

    if df.empty:

        return []


    # -----------------------------------------------------
    # First column
    # -----------------------------------------------------

    return (

        df.iloc[:, 0]

        .fillna("")

        .astype(str)

        .str.rstrip()

        .tolist()

    )


# =========================================================
# COMPARE LOGS
# =========================================================

@app.route(
    "/compare",
    methods=["POST"]
)
def compare():

    global LATEST_REPORT


    start = time.time()


    # =====================================================
    # GET FILES
    # =====================================================

    old_file = request.files.get(
        "log_last_month"
    )

    new_file = request.files.get(
        "log_today"
    )


    # =====================================================
    # VALIDATE FILES
    # =====================================================

    if (
        not old_file
        or not new_file
    ):

        return jsonify({

            "success": False,

            "message":
                "Please upload both files."

        }), 400


    if not old_file.filename:

        return jsonify({

            "success": False,

            "message":
                "Previous Log file is missing."

        }), 400


    if not new_file.filename:

        return jsonify({

            "success": False,

            "message":
                "Current Log file is missing."

        }), 400


    # =====================================================
    # SECURE FILENAMES
    # =====================================================

    old_filename = secure_filename(
        old_file.filename
    )

    new_filename = secure_filename(
        new_file.filename
    )


    if not old_filename:

        return jsonify({

            "success": False,

            "message":
                "Invalid previous log filename."

        }), 400


    if not new_filename:

        return jsonify({

            "success": False,

            "message":
                "Invalid current log filename."

        }), 400


    # =====================================================
    # FILE PATHS
    # =====================================================

    old_path = os.path.join(
        UPLOAD_FOLDER,
        old_filename
    )

    new_path = os.path.join(
        UPLOAD_FOLDER,
        new_filename
    )


    # =====================================================
    # SAVE UPLOADED FILES
    # =====================================================

    try:

        old_file.save(
            old_path
        )

        new_file.save(
            new_path
        )

    except Exception as e:

        app.logger.exception(
            "Error saving uploaded files"
        )


        return jsonify({

            "success": False,

            "message":
                f"Could not save files: {e}"

        }), 500


    # =====================================================
    # READ FILES
    # =====================================================

    try:

        old_lines = read_lines(
            old_path
        )

        new_lines = read_lines(
            new_path
        )


    except Exception as e:

        app.logger.exception(
            "Error reading files"
        )


        return jsonify({

            "success": False,

            "message":
                f"Could not read uploaded files: {e}"

        }), 400


    # =====================================================
    # REMOVE EMPTY LINES
    # =====================================================

    old_lines = [

        x.strip()

        for x in old_lines

        if x.strip()

    ]


    new_lines = [

        x.strip()

        for x in new_lines

        if x.strip()

    ]


    # =====================================================
    # RUN DIFF ENGINE
    # =====================================================

    try:

        diff = LCSDiff()


        result = diff.compare(

            old_lines,

            new_lines

        )


    except Exception as e:

        app.logger.exception(
            "Diff engine failed"
        )


        return jsonify({

            "success": False,

            "message":
                f"Comparison failed: {e}"

        }), 500


    # =====================================================
    # SUMMARY COUNTERS
    # =====================================================

    added = 0

    deleted = 0

    modified = 0

    equal = 0


    # =====================================================
    # PREVIEW
    # =====================================================

    preview = []

    
    # =====================================================
    # AI SETTINGS
    # =====================================================

    generate_ai = request.form.get("generate_ai") == "true"

    # Checked means unchanged rows should appear in the UI.
    show_unchanged = (
        request.form.get("show_unchanged") == "true"
    )

    ai_explanations = []

    ai_ready = False
    ai_error = None

    # Do not contact Ollama at all when AI is disabled.
    if generate_ai:
        ollama_ok, ollama_info = (
            ai_explainer.check_connection()
        )

        if not ollama_ok:
            ai_error = f"AI unavailable: {ollama_info}"
        else:
            model_ok, model_info = (
                ai_explainer.check_model()
            )

            if not model_ok:
                ai_error = (
                    f"AI unavailable: Ollama model "
                    f"'{ai_explainer.model}' is not installed. "
                    f"Run: ollama pull {ai_explainer.model}"
                )
            else:
                ai_ready = True

    # =====================================================
    # PROCESS DIFF ROWS
    # =====================================================

    preview = []

    added = 0
    deleted = 0
    modified = 0
    equal = 0

    for row in result:

        status = str(row.status).strip()

        # -------------------------------------------------
        # SUMMARY COUNTERS
        # -------------------------------------------------

        if status.lower() == "added":
            added += 1

        elif status.lower() == "deleted":
            deleted += 1

        elif status.lower() == "modified":
            modified += 1

        else:
            equal += 1

        # -------------------------------------------------
        # AI EXPLANATION
        # -------------------------------------------------

        explanation = ""

        is_unchanged = status.lower() in (
            "equal",
            "unchanged",
            "identical"
        )

        # Never generate AI explanations for unchanged rows.
        # Never call Ollama if the checkbox is disabled.
        if generate_ai and not is_unchanged:

            if not ai_ready:
                explanation = ai_error or "AI unavailable."

            else:
                try:
                    explanation = ai_explainer.explain(
                        row.old_line,
                        row.new_line,
                        row.status
                    )

                except Exception as e:
                    app.logger.exception(
                        "AI explanation failed"
                    )

                    explanation = (
                        f"AI explanation failed: {e}"
                    )

        # Keep one explanation per diff row for Excel alignment.
        ai_explanations.append(explanation)

        # -------------------------------------------------
        # BROWSER PREVIEW
        # -------------------------------------------------

        # Hide unchanged rows only from the UI preview.
        # Summary counters and Excel data remain complete.
        if is_unchanged and not show_unchanged:
            continue

        preview.append({
            "old": row.old_line,
            "new": row.new_line,
            "status": row.status,
            "similarity": row.similarity,
            "ai": explanation
        })

    # =====================================================
    # CREATE OUTPUT FILENAME
    # =====================================================

    filename = (

        "Comparison_"

        + datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        + ".xlsx"

    )


    output_path = os.path.join(

        OUTPUT_FOLDER,

        filename

    )


    # =====================================================
    # WRITE EXCEL
    # =====================================================

    try:

        writer = ExcelWriter(
            output_path
        )


        writer.write(

            result,

            ai_explanations

        )


    except Exception as e:

        app.logger.exception(
            "Excel generation failed"
        )


        return jsonify({

            "success": False,

            "message":
                f"Could not create Excel report: {e}"

        }), 500


    # =====================================================
    # STORE LATEST REPORT
    # =====================================================

    LATEST_REPORT = output_path


    # =====================================================
    # EXECUTION TIME
    # =====================================================

    elapsed = round(

        time.time() - start,

        2

    )


    # =====================================================
    # RESPONSE
    # =====================================================

    return jsonify({

        "success": True,


        "summary": {

            "day1":
                len(old_lines),

            "day2":
                len(new_lines),

            "added":
                added,

            "deleted":
                deleted,

            "modified":
                modified,

            "equal":
                equal

        },


        # Browser only needs first 100 rows

        "rows":
            preview[:100],


        "system": {

            "engine":
                "LCS + RapidFuzz + Ollama",

            "model":
                ai_explainer.model,

            "execution":
                elapsed,

            "generated":
                datetime.now().strftime(
                    "%d-%b-%Y %H:%M:%S"
                )

        },


        "download":
            filename

    })


# =========================================================
# DOWNLOAD LATEST REPORT
# =========================================================

@app.route("/download")
def download():

    global LATEST_REPORT


    if (
        LATEST_REPORT is None
        or not os.path.isfile(
            LATEST_REPORT
        )
    ):

        return (
            "No report generated."
        ), 404


    return send_file(

        LATEST_REPORT,

        as_attachment=True

    )


# =========================================================
# HEALTH CHECK
# =========================================================

@app.route("/health")
def health():

    ollama_ok, ollama_info = (
        ai_explainer.check_connection()
    )


    model_ok = False

    model_info = None


    if ollama_ok:

        model_ok, model_info = (
            ai_explainer.check_model()
        )


    return jsonify({

        "flask": "running",

        "ollama": {

            "connected":
                ollama_ok,

            "model":
                ai_explainer.model,

            "model_available":
                model_ok,

            "details":
                ollama_info

        }

    })


# =========================================================
# FAVICON
# =========================================================

@app.route("/favicon.ico")
def favicon():

    return "", 204


# =========================================================
# ERROR HANDLERS
# =========================================================

@app.errorhandler(404)
def page_not_found(error):

    return jsonify({

        "success": False,

        "message":
            "Page not found."

    }), 404


@app.errorhandler(500)
def internal_server_error(error):

    app.logger.exception(
        "Internal server error"
    )


    return jsonify({

        "success": False,

        "message":
            "Internal server error."

    }), 500


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=True

    )