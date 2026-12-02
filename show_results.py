"""Show what is in the database: row counts and the latest predictions joined with their inputs.

Run:  python show_results.py
"""
import pandas as pd

from db import create_schema, get_connection

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 30)


def main() -> None:
    conn = get_connection()
    create_schema(conn)
    n_in = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    n_pred = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    print(f"input_data: {n_in} rows | predictions: {n_pred} rows | waiting: {n_in - n_pred}")

    if n_pred:
        print("\nPrediction counts:")
        print(pd.read_sql_query(
            "SELECT prediction, COUNT(*) AS rows FROM predictions GROUP BY prediction ORDER BY prediction", conn
        ).to_string(index=False))
        print("\nLatest 10 predictions (with their input features):")
        print(pd.read_sql_query(
            "SELECT p.id, p.prediction, p.prediction_timestamp, i.age, i.sex, i.cp, i.trestbps, i.chol, i.thalach "
            "FROM predictions p JOIN input_data i ON i.id = p.id ORDER BY p.id DESC LIMIT 10", conn
        ).to_string(index=False))


if __name__ == "__main__":
    main()
