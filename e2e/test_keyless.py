import pytest
from helpers import checkbox, expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("keyless.py")


def search(page: Page, term: str):
    search_box = page.get_by_label("Search")
    search_box.fill(term)
    search_box.press("Enter")


def test_that_tree_view_keeps_open_state_when_display_changes(page: Page, open_app):
    open_app(tree="tree_view")
    chats = row(page, "Chats")

    chats.click()

    expect(chats).to_have_attribute("aria-expanded", "false")

    page.get_by_text("Icons").click()

    expect(row(page, "Alice").get_by_text("📄")).to_be_visible()
    expect(chats).to_have_attribute("aria-expanded", "false")


def test_that_tree_select_keeps_selection_when_searching(page: Page, open_app):
    open_app(tree="tree_select")

    row(page, "Alice").click()

    expect_value(page, "alice")

    search(page, "Ali")

    expect(row(page, "General")).to_have_count(0)
    expect(row(page, "Alice")).to_have_attribute("aria-selected", "true")
    expect_value(page, "alice")


def test_that_tree_checkbox_keeps_selection_when_searching(page: Page, open_app):
    open_app(tree="tree_checkbox")

    checkbox(page, "alice").click()

    expect_value(page, ["people", "alice"])

    search(page, "Ali")

    expect(row(page, "General")).to_have_count(0)
    expect(checkbox(page, "alice")).to_be_checked()
    expect_value(page, ["people", "alice"])
