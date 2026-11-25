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
