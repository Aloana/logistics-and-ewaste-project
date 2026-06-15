import os

# --- PATH CONFIGURATIONS ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
DATA_GOLD_DIR = os.path.join(BASE_DIR, "data", "gold")
DATA_ARCHIVE_DIR = os.path.join(BASE_DIR, "data", "archive")
