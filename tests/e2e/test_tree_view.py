import pytest
from helpers import component, expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_view.py")

DATA = [
    {
        "id": "docs",
        "name": "Documents",
        "children": [
            {"id": "cv", "name": "CV"},
            {"id": "notes"},
        ],
    },
]


def test_that_shows_names_or_ids(page: Page, open_app):
    open_app(data=DATA)

    for label in ("Documents", "CV", "notes"):
        expect(row(page, label)).to_be_visible()


def test_that_returns_none(page: Page, open_app):
    open_app(data=DATA)

    expect_value(page, None)


def test_that_has_no_label(page: Page, open_app):
    open_app(data=DATA)

    expect(component(page).get_by_test_id("stWidgetLabel")).to_have_count(0)
    expect(page.get_by_role("tree")).not_to_have_attribute("aria-label", "")


def test_that_internal_row_click_opens_and_closes_without_rerun(page: Page, open_app):
    open_app(data=DATA)
    documents = row(page, "Documents")

    documents.click()

    expect(documents).to_have_attribute("aria-expanded", "false")
    expect(row(page, "CV")).to_have_count(0)

    documents.click()

    expect(documents).to_have_attribute("aria-expanded", "true")
    expect(page.get_by_text("Runs: 1", exact=True)).to_be_visible()


def test_that_click_does_not_select(page: Page, open_app):
    open_app(data=DATA)
    cv = row(page, "CV")

    cv.click()
    page.keyboard.press("Space")

    expect(cv).to_have_attribute("aria-selected", "false")
    expect(page.get_by_text("Runs: 1", exact=True)).to_be_visible()


@pytest.mark.app("tree_view_keys.py")
def test_that_keys_tell_identical_trees_apart(page: Page, open_app):
    open_app()

    expect(page.get_by_role("tree")).to_have_count(2)
