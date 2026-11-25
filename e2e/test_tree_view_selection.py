from pathlib import Path

import pytest
from conftest import COMPONENT_TEST_ID
from e2e_utils import StreamlitRunner
from playwright.sync_api import Page, expect

SELECTION_APP_FILE = Path(__file__).with_name("tree_view_selection_app.py")


@pytest.fixture(scope="module")
def tree_view_selection_app():
    with StreamlitRunner(SELECTION_APP_FILE) as runner:
        yield runner


@pytest.fixture(autouse=True)
def go_to_app(page: Page, tree_view_selection_app: StreamlitRunner):
    """Override the conftest fixture to open the selection app instead of the demo."""
    page.goto(tree_view_selection_app.server_url)
    expect(page.get_by_test_id(COMPONENT_TEST_ID).get_by_role("tree")).to_be_visible()


def test_that_first_run_returns_selection(page: Page):
    expect(
        page.get_by_text("First value: {'id': 'child', 'name': 'Child'}", exact=True)
    ).to_be_visible()


def test_that_value_follows_changed_data(page: Page):
    page.get_by_text("Rename child").click()

    expect(
        page.get_by_text("Value: {'id': 'child', 'name': 'Renamed child'}", exact=True)
    ).to_be_visible()
