import pytest
from helpers import expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_select_selection.py")


def test_that_first_run_returns_default(page: Page, open_app):
    open_app()

    expect_value(page, "child", label="First value")


def test_that_selection_survives_changed_data(page: Page, open_app):
    open_app()

    page.get_by_text("Rename child").click()

    expect(row(page, "Renamed child")).to_have_attribute("aria-selected", "true")
    expect_value(page, "child")


def test_that_changing_default_keeps_selection(page: Page, open_app):
    # Like native widgets, `default` only sets the starting selection.
    open_app()

    page.get_by_text("Change default").click()

    expect(page.get_by_text("Change default")).to_be_checked()
    expect(row(page, "Child")).to_have_attribute("aria-selected", "true")
    expect_value(page, "child")


def test_that_state_holds_the_selection(page: Page, open_app):
    open_app()

    expect_value(page, {"selection": ["child"]}, label="State")
