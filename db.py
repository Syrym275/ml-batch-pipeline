"""Database helpers shared by all scripts (SQLite = a single file, no server needed)."""
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("DB_PATH", BASE_DIR / "data" / "batch.db"))
MODEL_PATH = Path(os.environ.get("MODEL_PATH", BASE_DIR / "model.joblib"))
DATA_PATH = BASE_DIR / "heart.csv"

# The 13 input features of the heart-disease dataset (same names as in heart.csv)
FEATURES = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS input_data (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    age       INTEGER NOT NULL,
    sex       INTEGER NOT NULL,
    cp        INTEGER NOT NULL,
    trestbps  INTEGER NOT NULL,
    chol      INTEGER NOT NULL,
    fbs       INTEGER NOT NULL,
    restecg   INTEGER NOT NULL,
    thalach   INTEGER NOT NULL,
    exang     INTEGER NOT NULL,
    oldpeak   REAL    NOT NULL,
    slope     INTEGER NOT NULL,
    ca        INTEGER NOT NULL,
    thal      INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id                    INTEGER PRIMARY KEY,   -- same id as the row in input_data
    prediction            INTEGER NOT NULL,      -- predicted class (0 or 1)
    prediction_timestamp  TEXT    NOT NULL,      -- when the prediction was made (UTC)
    FOREIGN KEY (id) REFERENCES input_data (id)
);
"""


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
