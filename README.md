# Quote data quality pipeline

A pipeline that checks a daily file of car insurance quotes. It loads the rows that pass, keeps the ones that fail along with the reason, and flags days where the numbers look off.

I built it to practise data engineering with Python and SQL. All the data is made up. A script generates it, and I added some deliberate faults so the checks had something to find.

## What it does

1. Picks up any new daily CSV in `data/incoming` and skips files it has already loaded.
2. Checks each row for a missing value, a duplicate quote ID, a driver age outside 18 to 100, a price of zero or less, or a `bought` value that isn't 0 or 1.
3. Puts good rows in `quotes_clean` and bad rows in `quotes_rejected`, with the reason.
4. Logs each run in a `pipeline_runs` table.
5. Compares each day's average price, conversion rate, reject rate and number of quotes with the median of the previous 5 days, and flags big changes.
6. Writes a short report to `daily_report.md`.

## Files

- `make_fake_quotes.py` creates the daily quote files
- `checks.py` has the row rules
- `step6_incremental.py` loads new files into SQLite
- `drift.py` and `step7_drift.py` do the drift checks
- `step5_report.py` writes the report
- `run_pipeline.py` runs the load, the drift check and the report in order
- `tests/` has 22 pytest tests

The step numbers are just the order I built things in.

## What the test data shows

There are 9 daily files with 3,605 rows. 20 rows fail the checks (0.55%): 5 duplicate IDs, 8 missing postcodes, 3 negative prices and 4 impossible ages. All 20 end up in `quotes_rejected` with the right reason.

On 5 December I put every price up by 40%. Each row still looks fine on its own, so the row checks let them through. The drift check catches it: the average price that day was 738 against a normal of about 535.

## Assumptions and limits

- The age range and the drift thresholds (10% for price, 8 percentage points for conversion, 3 for reject rate, 25% for volume) are my own choices. In a real team the business would agree them.
- The baseline is only the last 5 days. A proper one would use weeks of history and allow for weekends.
- It catches sudden jumps but not a slow creep upwards.
- Files are tracked by name, so a corrected file sent with the same name would be skipped.
- Duplicate IDs are only caught inside a single file, not across files.
- The data is made up, so this shows the checks catch the faults I planted. It doesn't show they would work on real data.
- It isn't scheduled. I run it by hand.

## Running it

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python make_fake_quotes.py
    python run_pipeline.py
    python -m pytest

## Still to do

- Schedule it
- Put the drift flags in the report
- Add an AI-written summary of each run

