import pytest
from helpers import expect_value
from playwright.sync_api import Page

pytestmark = pytest.mark.app("tree_checkbox_checked.py")


def test_that_first_run_returns_cascaded_default(page: Page, open_app):
    open_app()

    expect_value(page, ["parent", "b", "a"], label="First value")


def test_that_value_is_in_tree_order(page: Page, open_app):
    open_app()

    page.get_by_role("treeitem", name="other").click()

    expect_value(page, ["parent", "b", "a", "other"])


def test_that_state_holds_the_selection(page: Page, open_app):
    open_app()

    expect_value(page, {"selection": ["parent", "b", "a"]}, label="State")
