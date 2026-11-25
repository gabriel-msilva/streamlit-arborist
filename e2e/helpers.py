import json
import re
from pathlib import Path

from playwright.sync_api import Locator, Page, expect

DEMO_APP = Path(__file__).parents[1] / "app" / "example.py"

# Test ID of the element hosting each component's shadow root.
COMPONENT_TEST_ID = "stBidiComponentIsolated"

NODE_STATES = {
    "isOpen": re.compile(r"\bisOpen\b"),
    "isClosed": re.compile(r"\bisClosed\b"),
}


def component(page: Page) -> Locator:
    return page.get_by_test_id(COMPONENT_TEST_ID)


def row(page: Page, label: str) -> Locator:
    return component(page).get_by_role("treeitem", name=label)


def checkbox(page: Page, node_id: str) -> Locator:
    return component(page).locator(f'input[data-node-id="{node_id}"]')


def expect_value(page: Page, expected: object, label: str = "Value"):
    expect(page.get_by_text(f"{label}: {expected!r}", exact=True)).to_be_visible()


def switch_to_dark_theme(page: Page):
    """Choose the dark theme in Streamlit's settings dialog."""
    page.get_by_test_id("stMainMenu").click()
    page.get_by_text("Settings").click()

    dialog = page.get_by_role("dialog")
    dialog.get_by_text("Use system setting").click()
    page.get_by_role("option", name="Dark").click()

    # Escape can close the theme dropdown instead of the dialog.
    dialog.get_by_role("button", name="Close").click()

    expect(dialog).to_be_hidden()


# Demo app helpers, until its tests use their own apps.


def tree_checkbox_component(page: Page) -> Locator:
    """The second streamlit-arborist component on the page (the tree_checkbox widget)."""
    return component(page).nth(1)


def tree_checkbox_input(page: Page, node_id: str) -> Locator:
    """Locate the underlying <input type=checkbox> for a tree_checkbox node by id."""
    return tree_checkbox_component(page).locator(f'input[data-node-id="{node_id}"]')


def checkbox_chevron(page: Page, node_id: str) -> Locator:
    """Locate the chevron span for an internal tree_checkbox node by id."""
    return tree_checkbox_component(page).locator(f'[data-chevron-id="{node_id}"]')


def toggle_checked(page: Page, node_id: str):
    """Toggle a node id in the sidebar's "Checked" st.multiselect."""
    multiselect = page.get_by_label("Checked", exact=True)
    multiselect.click()
    page.get_by_role("option", name=node_id, exact=True).click()
    page.keyboard.press("Escape")


def assert_tree_view_value_equals(expected: dict | None, page: Page):
    """Read the JSON code block following 'Returned value (tree_view):' in the demo."""
    json_block = page.locator("pre code").nth(1)
    expected_text = "None" if expected is None else json.dumps(expected, indent=2)
    expect(json_block).to_have_text(expected_text)


def assert_checkbox_value_equals(expected: list, page: Page):
    """Read the JSON code block following 'Returned value (tree_checkbox):' in the demo."""
    json_block = page.locator("pre code").nth(3)
    expect(json_block).to_have_text(json.dumps(expected, indent=2))
