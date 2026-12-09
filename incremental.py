import sqlite3
from datetime import datetime
from pathlib import Path
import pandas as pd
from checks import find_problems

DB_PATH = "quotes.db"
INCOMING = Path("data/incoming")


# creates the tables on the first run, does nothing after that
def setup_database(con):
    con.executescript("""
        CREATE TABLE IF NOT EXISTS quotes_clean (
            quote_id TEXT, quote_date TEXT, driver_age INTEGER,
            vehicle_make TEXT, postcode_area TEXT, quoted_price REAL,
            bought INTEGER, source_file TEXT
        );
        CREATE TABLE IF NOT EXISTS quotes_rejected (
            quote_id TEXT, quote_date TEXT, driver_age INTEGER,
            vehicle_make TEXT, postcode_area TEXT, quoted_price REAL,
            bought INTEGER, source_file TEXT, reject_reason TEXT
        );
        CREATE TABLE IF NOT EXISTS processed_files (
            file_name TEXT PRIMARY KEY, processed_at TEXT,
            rows_read INTEGER, rows_clean INTEGER, rows_rejected INTEGER
        );
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            run_time TEXT, files_found INTEGER, files_processed INTEGER,
            files_skipped INTEGER, rows_read INTEGER, rows_clean INTEGER,
            rows_rejected INTEGER, reject_rate REAL, status TEXT
        );
    """)


# checks and loads one file, returns (rows read, rows clean, rows rejected)
def process_file(con, file):
    df = pd.read_csv(file)
    df["source_file"] = file.name

    problems = find_problems(df)
    bad = problems.any(axis=1)
    # sticks the failed rule names together, e.g. "bad_age, bad_price"
    reasons = problems.apply(lambda row: ", ".join(row.index[row.values]), axis=1)

    good_rows = df[~bad]
    bad_rows = df[bad].copy()
    bad_rows["reject_reason"] = reasons[bad]

    # delete this file's rows first in case an earlier run failed halfway
    con.execute("DELETE FROM quotes_clean WHERE source_file = ?", (file.name,))
    con.execute("DELETE FROM quotes_rejected WHERE source_file = ?", (file.name,))

    good_rows.to_sql("quotes_clean", con, if_exists="append", index=False)
    bad_rows.to_sql("quotes_rejected", con, if_exists="append", index=False)

    # only mark the file as done once everything above has worked
    con.execute(
        "INSERT INTO processed_files VALUES (?, ?, ?, ?, ?)",
        (file.name, datetime.now().isoformat(timespec="seconds"),
         len(df), len(good_rows), len(bad_rows)),
    )
    con.commit()
    return len(df), len(good_rows), len(bad_rows)


def main():
    con = sqlite3.connect(DB_PATH)
    setup_database(con)

    # files we've already loaded
    already_done = {row[0] for row in con.execute("SELECT file_name FROM processed_files")}
    files = sorted(INCOMING.glob("*.csv"))

    rows_read = 0
    rows_clean = 0
    rows_rejected = 0
    processed = 0
    skipped = 0

    for file in files:
        if file.name in already_done:
            skipped += 1
            print(f"Skipping {file.name} (already loaded)")
            continue

        n_read, n_clean, n_rejected = process_file(con, file)
        processed += 1
        rows_read += n_read
        rows_clean += n_clean
        rows_rejected += n_rejected
        print(f"Loaded {file.name}: {n_read} read, {n_clean} clean, {n_rejected} rejected")

    reject_rate = round(rows_rejected / rows_read, 4) if rows_read else 0.0
    # FAILED if any rows went missing
    status = "OK" if rows_clean + rows_rejected == rows_read else "FAILED"

    con.execute(
        "INSERT INTO pipeline_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (datetime.now().isoformat(timespec="seconds"), len(files), processed,
         skipped, rows_read, rows_clean, rows_rejected, reject_rate, status),
    )
    con.commit()
    con.close()
    print(f"Run finished: {processed} loaded, {skipped} skipped, status {status}")


if __name__ == "__main__":
    main()
