import os
import traceback
from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    send_file
)

from werkzeug.utils import secure_filename

# ===============================
# Engine Imports
# ===============================

from engine_test.reader import FileReader
from engine_test.normalizer import Normalizer
from engine_test.diff_engine import DiffEngine
from engine_test.summary import SummaryGenerator
from engine_test.formatter import Formatter
from engine_test.excel_writer import ExcelWriter

# Optional AI
# from engine.ai_explainer import AIExplainer

# ===============================
# Flask App
# ===============================

app = Flask(__name__)

# ===============================
# Config
# ===============================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

OUTPUT_FOLDER = os.path.join(
    BASE_DIR,
    "outputs"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

os.makedirs(
    OUTPUT_FOLDER,
    exist_ok=True
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["OUTPUT_FOLDER"] = OUTPUT_FOLDER

ALLOWED_EXTENSIONS = {
    "xlsx",
    "xls",
    "csv",
    "txt"
}