"""Create the database tables and fill input_data with the heart-disease rows.

Run:  python init_db.py            (creates tables, loads data if input_data is empty)
      python init_db.py --reset    (deletes both tables first, then starts again)
"""
import argparse

import pandas as pd

from db import DATA_PATH, DB_PATH, FEATURES, create_schema, get_connection


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="drop the tables and start from scratch")
    args = parser.parse_args()

    conn = get_connection()
    if args.reset:
        conn.executescript("DROP TABLE IF EXISTS predictions; DROP TABLE IF EXISTS input_data;")
    create_schema(conn)

    already = conn.execute("SELECT COUNT(*) FROM input_data").fetchone()[0]
    if already:
        print(f"input_data already has {already} rows - nothing loaded (use --reset to start over).")
        return

    # heart.csv contains many duplicated rows (302 unique) - keep each patient once.
    df = pd.read_csv(DATA_PATH).drop_duplicates()
    rows = df[FEATURES].astype(object).values.tolist()          # features only: the label is not an input
    placeholders = ", ".join("?" for _ in FEATURES)
    with conn:
        conn.executemany(f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES ({placeholders})", rows)

    print(f"Database ready: {DB_PATH}")
    print(f"Loaded {len(rows)} rows into input_data. predictions is empty.")


if __name__ == "__main__":
    main()
