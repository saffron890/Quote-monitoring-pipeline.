import pytest
from checks import find_problems
from helpers import make_quotes


def test_healthy_quote_has_no_problems():
    problems = find_problems(make_quotes([{}]))
    assert not problems.values.any()


def test_missing_postcode_is_flagged():
    problems = find_problems(make_quotes([{"postcode_area": None}]))
    assert problems["missing_value"].iloc[0]


def test_second_copy_of_a_duplicate_id_is_flagged():
    df = make_quotes([{}, {"quote_id": "Q0"}])  # row 2 reuses row 1's id
    problems = find_problems(df)
    assert list(problems["duplicate_id"]) == [False, True]  # keep the first, reject the copy


@pytest.mark.parametrize("age, should_fail", [
    (17, True),
    (18, False),
    (100, False),
    (101, True),
])
def test_age_limits(age, should_fail):
    problems = find_problems(make_quotes([{"driver_age": age}]))
    assert problems["bad_age"].iloc[0] == should_fail


@pytest.mark.parametrize("price, should_fail", [
    (-5.0, True),
    (0.0, True),
    (0.01, False),
    (500.0, False),
])
def test_price_must_be_above_zero(price, should_fail):
    problems = find_problems(make_quotes([{"quoted_price": price}]))
    assert problems["bad_price"].iloc[0] == should_fail


@pytest.mark.parametrize("bought, should_fail", [
    (0, False),
    (1, False),
    (2, True),
    (-1, True),
])
def test_bought_must_be_zero_or_one(bought, should_fail):
    problems = find_problems(make_quotes([{"bought": bought}]))
    assert problems["bad_bought"].iloc[0] == should_fail
