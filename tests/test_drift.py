import pandas as pd
import pytest
from drift import check_drift


# fake daily summary where every day is normal, pass a list to change one metric
def make_daily(n=8, **overrides):
    data = {
        "quote_date": [f"2026-12-{i + 1:02d}" for i in range(n)],
        "quotes": [400] * n,
        "avg_price": [500.0] * n,
        "conversion_rate": [0.28] * n,
        "reject_rate": [0.01] * n,
    }
    data.update(overrides)
    return pd.DataFrame(data)


def flagged_dates(results, metric):
    rows = results[(results["metric"] == metric) & results["flagged"]]
    return list(rows["quote_date"])


def test_perfectly_normal_data_flags_nothing():
    results = check_drift(make_daily())
    assert results["flagged"].sum() == 0


def test_price_spike_is_flagged_on_that_day_only():
    prices = [500.0] * 5 + [700.0] + [500.0] * 2  # day 6 is 40% up
    results = check_drift(make_daily(avg_price=prices))
    assert flagged_dates(results, "avg_price") == ["2026-12-06"]
    assert results["flagged"].sum() == 1  # nothing else flagged


def test_small_price_wobble_is_ignored():
    prices = [500.0] * 5 + [520.0] + [500.0] * 2  # only 4% up
    results = check_drift(make_daily(avg_price=prices))
    assert results["flagged"].sum() == 0


def test_first_days_have_no_baseline_and_are_not_flagged():
    results = check_drift(make_daily())
    first_three = results[results["metric"] == "avg_price"].head(3)
    assert first_three["baseline"].isna().all()
    assert not first_three["flagged"].any()


@pytest.mark.parametrize("spike_rate, should_flag", [
    (0.37, True),   # 9 points up, over the 8 point limit
    (0.35, False),  # 7 points up, under it
])
def test_conversion_rate_uses_percentage_points(spike_rate, should_flag):
    rates = [0.28] * 5 + [spike_rate] + [0.28] * 2
    results = check_drift(make_daily(conversion_rate=rates))
    expected = ["2026-12-06"] if should_flag else []
    assert flagged_dates(results, "conversion_rate") == expected
