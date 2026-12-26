import pytest
from helpers import component, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_select_data.py")


def test_that_changed_data_rerenders_tree(page: Page, open_app):
    open_app()
    tree = component(page)

    page.get_by_text("Replace data").click()

    expect(tree.get_by_text("Updated data")).to_be_visible()
    expect(tree.get_by_text("New child")).to_be_visible()


def test_that_changed_data_keeps_open_state(page: Page, open_app):
    open_app()
    data = row(page, "Data")

    data.click()

    expect(data).to_have_attribute("aria-expanded", "false")

    page.get_by_text("Replace data").click()
    updated_data = row(page, "Updated data")

    expect(updated_data).to_have_attribute("aria-expanded", "false")
    expect(component(page).get_by_text("New child")).to_have_count(0)
