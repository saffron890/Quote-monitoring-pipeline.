from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)  # seed so the data is the same every run

postcodes = ["LE", "NG", "DE", "B", "CV", "M", "LS", "S", "NE", "L",
             "BS", "CF", "EH", "G", "SW", "E", "N", "BN", "TN", "RH"]
makes = ["Ford", "Vauxhall", "Volkswagen", "Toyota", "BMW",
         "Audi", "Nissan", "Kia", "Hyundai", "Mini"]

out_dir = Path("data/incoming")
out_dir.mkdir(parents=True, exist_ok=True)

days = pd.date_range("2026-11-30", periods=9)  # one file per day

for day_number, day in enumerate(days, start=1):
    n = 400  # quotes per day

    # a normal day to start with
    age = rng.integers(18, 80, size=n)
    price = 500 + rng.normal(0, 80, size=n) + np.where(age < 25, 350, 0)  # under 25s cost more
    bought_prob = np.clip(0.30 - (price - 500) / 4000, 0.05, 0.40)  # dearer = less likely to buy

    df = pd.DataFrame({
        "quote_id": [f"Q{day:%Y%m%d}-{i:04d}" for i in range(1, n + 1)],
        "quote_date": day.strftime("%Y-%m-%d"),
        "driver_age": age,
        "vehicle_make": rng.choice(makes, size=n),
        "postcode_area": rng.choice(postcodes, size=n),
        "quoted_price": price.round(2),
        "bought": (rng.random(n) < bought_prob).astype(int),
    })

    # break a few days on purpose so there's something to catch
    if day_number == 2:    # duplicate ids
        df = pd.concat([df, df.sample(5, random_state=1)])
    if day_number == 3:    # missing postcodes
        df.loc[df.sample(8, random_state=2).index, "postcode_area"] = None
    if day_number == 4:    # negative prices
        idx = df.sample(3, random_state=3).index
        df.loc[idx, "quoted_price"] = -df.loc[idx, "quoted_price"]
    if day_number == 5:    # impossible ages
        idx = df.sample(4, random_state=4).index
        df.loc[idx, "driver_age"] = [15, 16, 17, 150]
    if day_number == 6:    # prices all up 40%, rows look fine on their own
        df["quoted_price"] = (df["quoted_price"] * 1.4).round(2)

    df.to_csv(out_dir / f"quotes_{day:%Y-%m-%d}.csv", index=False)
    print(f"Day {day_number}: {len(df)} rows written")

print("Done")
