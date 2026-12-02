"""Simulate new data arriving in the database (so you can watch the scheduled job pick it up).

Run:  python simulate_new_data.py          (adds 10 new rows)
      python simulate_new_data.py --n 25   (adds 25 new rows)
The rows are random patients taken from heart.csv; they get new ids and no prediction yet.
"""
import argparse

import pandas as pd

from db import DATA_PATH, FEATURES, create_schema, get_connection


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10, help="number of new rows to insert")
    args = parser.parse_args()

    df = pd.read_csv(DATA_PATH).drop_duplicates()
    new_rows = df[FEATURES].sample(args.n, replace=True).astype(object).values.tolist()

    conn = get_connection()
    create_schema(conn)
    with conn:
        conn.executemany(
            f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES ({', '.join('?' for _ in FEATURES)})", new_rows
        )
    waiting = conn.execute(
        "SELECT COUNT(*) FROM input_data i LEFT JOIN predictions p ON p.id = i.id WHERE p.id IS NULL"
    ).fetchone()[0]
    print(f"Inserted {len(new_rows)} new rows. {waiting} row(s) are waiting for a prediction.")


if __name__ == "__main__":
    main()
