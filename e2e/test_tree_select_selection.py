import pytest
from helpers import expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_select_selection.py")


def test_that_first_run_returns_selection(page: Page, open_app):
    open_app()

    expect_value(page, {"id": "child", "name": "Child"}, label="First value")


def test_that_value_follows_changed_data(page: Page, open_app):
    open_app()

    page.get_by_text("Rename child").click()

    expect_value(page, {"id": "child", "name": "Renamed child"})


def test_that_clearing_selection_returns_none(page: Page, open_app):
    open_app()

    page.get_by_text("Clear selection").click()

    expect(row(page, "Child")).to_have_attribute("aria-selected", "false")
    expect_value(page, None)
