import pandas as pd


# builds a small quotes table from a list of dicts
# every row starts as a normal quote and the dict overrides bits of it
def make_quotes(rows):
    base = {
        "quote_id": "Q0",
        "quote_date": "2026-12-01",
        "driver_age": 40,
        "vehicle_make": "Ford",
        "postcode_area": "LE",
        "quoted_price": 500.0,
        "bought": 0,
    }
    data = []
    for i, overrides in enumerate(rows):
        row = {**base, "quote_id": f"Q{i}"}  # each row gets its own id
        row.update(overrides)
        data.append(row)
    return pd.DataFrame(data)

