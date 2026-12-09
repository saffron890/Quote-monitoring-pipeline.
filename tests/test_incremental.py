import sqlite3
import step6_incremental as pipeline
from helpers import make_quotes


def test_running_twice_does_not_duplicate_rows(tmp_path, monkeypatch):
    # temp folder and database so the real ones aren't touched
    incoming = tmp_path / "incoming"
    incoming.mkdir()
    db_file = str(tmp_path / "test.db")

    # one file: two good quotes and one with a negative price
    quotes = make_quotes([{}, {}, {"quoted_price": -1.0}])
    quotes.to_csv(incoming / "quotes_2026-12-01.csv", index=False)

    monkeypatch.setattr(pipeline, "INCOMING", incoming)
    monkeypatch.setattr(pipeline, "DB_PATH", db_file)

    pipeline.main()
    pipeline.main()  # second run should skip the file

    con = sqlite3.connect(db_file)
    clean = con.execute("SELECT COUNT(*) FROM quotes_clean").fetchone()[0]
    rejected = con.execute("SELECT COUNT(*) FROM quotes_rejected").fetchone()[0]
    runs = con.execute("SELECT COUNT(*) FROM pipeline_runs").fetchone()[0]
    con.close()

    assert clean == 2
    assert rejected == 1
    assert runs == 2  # both runs logged, data only loaded once
