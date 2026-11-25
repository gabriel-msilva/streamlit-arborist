from pathlib import Path

import pytest
from conftest import COMPONENT_TEST_ID
from e2e_utils import StreamlitRunner
from playwright.sync_api import Page, expect

CHECKED_APP_FILE = Path(__file__).with_name("tree_checkbox_checked_app.py")


@pytest.fixture(scope="module")
def tree_checkbox_checked_app():
    with StreamlitRunner(CHECKED_APP_FILE) as runner:
        yield runner


@pytest.fixture(autouse=True)
def go_to_app(page: Page, tree_checkbox_checked_app: StreamlitRunner):
    """Override the conftest fixture to open the checked app instead of the demo."""
    page.goto(tree_checkbox_checked_app.server_url)
    expect(page.get_by_test_id(COMPONENT_TEST_ID).get_by_role("tree")).to_be_visible()


def test_that_first_run_returns_cascaded_checked(page: Page):
    expect(
        page.get_by_text("First value: ['parent', 'b', 'a']", exact=True)
    ).to_be_visible()


def test_that_value_is_in_tree_order(page: Page):
    page.get_by_role("treeitem", name="other").click()

    expect(
        page.get_by_text("Value: ['parent', 'b', 'a', 'other']", exact=True)
    ).to_be_visible()
