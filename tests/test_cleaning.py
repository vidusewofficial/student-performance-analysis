"""Checks for the cleaning and analysis code. Run: python -m pytest"""
from src.analysis import add_support_level, summarise
from src.cleaning import clean, find_problems
from src.data_loader import load_raw


def test_no_records_are_lost():
    raw = load_raw()
    assert len(clean(raw)) == len(raw) == 1044


def test_clean_data_has_no_problems():
    assert find_problems(clean(load_raw())) == []


def test_impossible_grade_is_found():
    df = load_raw()
    df.loc[0, "G3"] = 25
    assert find_problems(df) == ["1 values outside 0-20 in G3"]


def test_raw_table_is_not_changed():
    raw = load_raw()
    before = raw.copy()
    clean(raw)
    assert raw.equals(before)


def test_support_level_ignores_the_final_grade():
    df = clean(load_raw())
    changed = df.assign(G3=0)
    original_levels = add_support_level(df)["support_level"]
    assert original_levels.equals(add_support_level(changed)["support_level"])


def test_pass_counts_add_up():
    numbers = summarise(clean(load_raw()))
    assert numbers["passed"] + numbers["not_passed"] == numbers["records"]
