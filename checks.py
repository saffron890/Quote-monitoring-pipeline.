import pandas as pd


# returns a true/false table, true means that row fails that rule
def find_problems(df):
    problems = pd.DataFrame(index=df.index)

    problems["missing_value"] = df.isna().any(axis=1)
    problems["duplicate_id"] = df["quote_id"].duplicated()  # flags the 2nd copy onwards
    problems["bad_age"] = ~df["driver_age"].between(18, 100)
    problems["bad_price"] = df["quoted_price"] <= 0
    problems["bad_bought"] = ~df["bought"].isin([0, 1])  # should only be 0 or 1

    return problems
