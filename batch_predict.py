"""Batch prediction job: read new rows from the database, predict, write the results back.

One run does:
  1. connect to the database
  2. read the rows of input_data that do not have a prediction yet
  3. load the trained model (model.joblib)
  4. generate predictions
  5. write them into the predictions table (with a timestamp)

Because only rows WITHOUT a prediction are selected, running the job again later only
processes new data - and running it twice in a row never creates duplicates.

Run once:  python batch_predict.py
Scheduled: python scheduler.py   (or cron, see README)
"""
import logging
from datetime import datetime, timezone

import joblib
import pandas as pd

from db import FEATURES, MODEL_PATH, create_schema, get_connection

log = logging.getLogger("batch_predict")

UNPREDICTED_ROWS = f"""
    SELECT i.id AS id, {', '.join('i.' + c for c in FEATURES)}
    FROM input_data AS i
    LEFT JOIN predictions AS p ON p.id = i.id
    WHERE p.id IS NULL
    ORDER BY i.id
"""


def run_batch() -> int:
    """Run one batch. Returns the number of predictions written."""
    # 1) connect to the database (create the tables if they do not exist yet)
    conn = get_connection()
    try:
        create_schema(conn)

        # 2) read the input rows that still need a prediction
        df = pd.read_sql_query(UNPREDICTED_ROWS, conn)
        if df.empty:
            log.info("No new rows to predict.")
            return 0

        # 3) load the trained model (a scikit-learn pipeline: scaler + logistic regression)
        model = joblib.load(MODEL_PATH)

        # 4) generate predictions (columns in the same order as in training)
        X = df[list(model.feature_names_in_)]
        predictions = model.predict(X)

        # 5) write the results into the predictions table
        timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        rows = [(int(i), int(p), timestamp) for i, p in zip(df["id"], predictions)]
        with conn:  # one transaction: either all predictions are saved or none
            conn.executemany(
                "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)", rows
            )
        log.info("Wrote %d predictions (%d positive).", len(rows), int(predictions.sum()))
        return len(rows)
    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run_batch()
