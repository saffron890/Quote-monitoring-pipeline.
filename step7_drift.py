import sqlite3
from drift import daily_metrics, check_drift

con = sqlite3.connect("quotes.db")
daily = daily_metrics(con)
results = check_drift(daily)

# rebuilt from the data every time so replace is fine
results.to_sql("drift_checks", con, if_exists="replace", index=False)
con.close()

checked = results[results["baseline"].notna()]
flagged = results[results["flagged"]]

print(f"Days: {len(daily)} | checks run: {len(checked)} | flagged: {len(flagged)}")
if len(flagged):
    print(flagged.round(3).to_string(index=False))
else:
    print("No drift flagged")
