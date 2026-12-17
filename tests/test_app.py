"""Open every dashboard page and check that none of them crashes."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
PAGES = ["Dashboard", "Students", "Performance", "Analytics", "Reports", "About"]


@pytest.mark.parametrize("page", PAGES)
def test_page_opens(page):
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.radio(key="page").set_value(page).run()
    assert not app.exception


def test_empty_filter_shows_a_message():
    app = AppTest.from_file(APP, default_timeout=60).run()
    app.multiselect(key="subjects").set_value([]).run()
    assert not app.exception
    assert "No records" in app.warning[0].value
