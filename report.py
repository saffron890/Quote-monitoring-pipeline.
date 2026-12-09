import sqlite3
from datetime import datetime
import pandas as pd

con = sqlite3.connect("quotes.db")

# latest run from the log
last_run = pd.read_sql(
    "SELECT * FROM pipeline_runs ORDER BY run_time DESC LIMIT 1", con
).iloc[0]

# reject reasons
rejects = pd.read_sql("""
    SELECT reject_reason, COUNT(*) AS rows_rejected
    FROM quotes_rejected
    GROUP BY reject_reason
    ORDER BY rows_rejected DESC
""", con)

# per day, clean quotes only
daily = pd.read_sql("""
    SELECT quote_date,
           COUNT(*) AS quotes,
           ROUND(AVG(quoted_price), 2) AS avg_price,
           ROUND(AVG(bought), 3) AS conversion_rate
    FROM quotes_clean
    GROUP BY quote_date
    ORDER BY quote_date
""", con)
con.close()

# build the report line by line
lines = []
lines.append(f"# Pipeline report - {datetime.now():%Y-%m-%d %H:%M}")
lines.append("")
lines.append("## Latest run")
lines.append(f"- Status: {last_run['status']}")
lines.append(f"- Files processed: {last_run['files_processed']}")
lines.append(f"- Rows read: {last_run['rows_read']}")
lines.append(f"- Rows clean: {last_run['rows_clean']}")
lines.append(f"- Rows rejected: {last_run['rows_rejected']} ({last_run['reject_rate']:.2%})")
lines.append("")
lines.append("## Why rows were rejected")
lines.append("```")
lines.append(rejects.to_string(index=False))
lines.append("```")
lines.append("")
lines.append("## Daily summary (clean quotes only)")
lines.append("```")
lines.append(daily.to_string(index=False))
lines.append("```")

with open("daily_report.md", "w") as f:
    f.write("\n".join(lines) + "\n")

print("Done: daily_report.md saved")
