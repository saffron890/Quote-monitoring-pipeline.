import pandas as pd

# metric: (type of change, how big before we flag it)
THRESHOLDS = {
    "avg_price":       ("relative", 0.10),   # 10% either way
    "conversion_rate": ("absolute", 0.08),   # 8 percentage points
    "reject_rate":     ("absolute", 0.03),   # 3 percentage points
    "quotes":          ("relative", 0.25),   # 25% either way
}
WINDOW = 5        # days of history to compare against
MIN_HISTORY = 3   # no check until we have this many days


# one row per day with volume, avg price, conversion and reject rate
def daily_metrics(con):
    clean = pd.read_sql("""
        SELECT quote_date,
               COUNT(*) AS quotes,
               AVG(quoted_price) AS avg_price,
               AVG(bought) AS conversion_rate
        FROM quotes_clean
        GROUP BY quote_date
    """, con)
    rejected = pd.read_sql("""
        SELECT quote_date, COUNT(*) AS rejected
        FROM quotes_rejected
        GROUP BY quote_date
    """, con)

    daily = clean.merge(rejected, on="quote_date", how="left")
    daily["rejected"] = daily["rejected"].fillna(0)  # days with no rejects
    daily["reject_rate"] = daily["rejected"] / (daily["quotes"] + daily["rejected"])
    return daily.sort_values("quote_date").reset_index(drop=True)


# compares each day to the median of the days before it
def check_drift(daily, thresholds=THRESHOLDS):
    results = []
    for metric, (kind, limit) in thresholds.items():
        # shift(1) so a day isn't compared with itself
        baseline = daily[metric].shift(1).rolling(WINDOW, min_periods=MIN_HISTORY).median()

        if kind == "relative":
            change = (daily[metric] - baseline) / baseline
        else:
            change = daily[metric] - baseline

        results.append(pd.DataFrame({
            "quote_date": daily["quote_date"],
            "metric": metric,
            "value": daily[metric],
            "baseline": baseline,
            "change": change,
            "threshold": limit,
            "flagged": change.abs() > limit,
        }))
    return pd.concat(results, ignore_index=True)
