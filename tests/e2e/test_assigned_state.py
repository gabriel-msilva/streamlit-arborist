import pytest
from helpers import checkbox, expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("assigned_state.py")


def test_that_tree_select_shows_assigned_item(page: Page, open_app):
    open_app(tree="tree_select")

    page.get_by_role("button", name="Pick General").click()

    expect_value(page, ["general"])
    expect(row(page, "General")).to_have_attribute("aria-selected", "true")


def test_that_tree_select_shows_assigned_dict(page: Page, open_app):
    open_app(tree="tree_select")

    page.get_by_role("button", name="Pick Alice").click()

    expect_value(page, ["alice"])
    expect(row(page, "Alice")).to_have_attribute("aria-selected", "true")


def test_that_tree_select_shows_cleared_selection(page: Page, open_app):
    open_app(tree="tree_select")
    random = row(page, "Random")

    random.click()

    expect_value(page, ["random"])

    page.get_by_role("button", name="Clear").click()

    expect_value(page, [])
    expect(random).to_have_attribute("aria-selected", "false")


def test_that_tree_select_shows_selection_rejected_by_callback(page: Page, open_app):
    open_app(tree="tree_select")
    page.get_by_text("Reject changes").click()

    # Twice, since the second assignment has the same value as the first.
    for label in ("Alice", "Random"):
        row(page, label).click()

        expect(row(page, label)).to_have_attribute("aria-selected", "false")
        expect_value(page, [])


def test_that_tree_checkbox_shows_assigned_item(page: Page, open_app):
    open_app(tree="tree_checkbox")

    page.get_by_role("button", name="Pick General").click()

    expect_value(page, ["general"])
    expect(checkbox(page, "general")).to_be_checked()
    expect(checkbox(page, "chats")).to_have_js_property("indeterminate", True)


def test_that_tree_checkbox_shows_assigned_dict(page: Page, open_app):
    open_app(tree="tree_checkbox")

    page.get_by_role("button", name="Pick Alice").click()

    expect_value(page, ["people", "alice"])
    expect(checkbox(page, "alice")).to_be_checked()
    expect(checkbox(page, "people")).to_be_checked()


def test_that_tree_checkbox_shows_selection_rejected_by_callback(page: Page, open_app):
    open_app(tree="tree_checkbox")
    page.get_by_text("Reject changes").click()

    for node_id in ("alice", "random"):
        checkbox(page, node_id).click()

        expect(checkbox(page, node_id)).not_to_be_checked()
        expect_value(page, [])


def test_that_tree_checkbox_keeps_checked_nodes_when_data_changes(page: Page, open_app):
    open_app(tree="tree_checkbox")

    checkbox(page, "general").click()

    expect_value(page, ["general"])

    page.get_by_text("More people").click()

    expect(checkbox(page, "bob")).to_be_visible()
    expect(checkbox(page, "general")).to_be_checked()
    expect(checkbox(page, "chats")).to_have_js_property("indeterminate", True)
    expect_value(page, ["general"])


def test_that_tree_checkbox_updates_indeterminate_nodes_when_data_changes(
    page: Page, open_app
):
    open_app(tree="tree_checkbox")

    checkbox(page, "general").click()

    expect(checkbox(page, "chats")).to_have_js_property("indeterminate", True)

    # The checked nodes stay the same, but their parent changes.
    page.get_by_text("Move General").click()

    expect(checkbox(page, "people")).to_have_js_property("indeterminate", True)
    expect(checkbox(page, "chats")).to_have_js_property("indeterminate", False)
    expect_value(page, ["general"])


@pytest.mark.parametrize("tree", ["tree_select", "tree_checkbox"])
def test_that_assigned_selection_doesnt_rerun_app(page: Page, open_app, tree: str):
    # The tree doesn't send back the selection that the app assigned (#13).
    open_app(tree=tree)

    page.get_by_role("button", name="Pick General").click()

    expect_value(page, ["general"])

    page.get_by_role("button", name="Clear").click()

    # The clicks are the second and third runs, after the first one that loaded the app.
    expect_value(page, [])
    expect(page.get_by_text("Runs: 3", exact=True)).to_be_visible()
