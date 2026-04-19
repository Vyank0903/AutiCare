from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Absolute paths
MODEL_PATH = BASE_DIR / "models" / "autism_model.pkl"
DB_PATH = BASE_DIR / "database" / "autism_screening.db"
