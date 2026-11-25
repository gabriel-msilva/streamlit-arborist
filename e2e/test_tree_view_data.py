import pytest
from helpers import NODE_STATES, component
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_view_data.py")


def test_changed_data_rerenders_tree(page: Page, open_app):
    open_app()
    tree = component(page)

    page.get_by_text("Replace data").click()

    expect(tree.get_by_text("Updated data")).to_be_visible()
    expect(tree.get_by_text("New child")).to_be_visible()


def test_changed_data_keeps_open_state(page: Page, open_app):
    open_app()
    tree = component(page)
    parent = tree.get_by_role("treeitem", level=1).first
    inner_div = parent.locator("div")

    parent.click()

    expect(inner_div).to_have_class(NODE_STATES["isClosed"])

    page.get_by_text("Replace data").click()

    expect(tree.get_by_text("Updated data")).to_be_visible()
    expect(inner_div).to_have_class(NODE_STATES["isClosed"])
    expect(tree.get_by_text("New child")).to_have_count(0)
