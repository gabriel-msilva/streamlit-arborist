import pytest
from helpers import DEMO_APP
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app(DEMO_APP)


@pytest.mark.parametrize("tree", ["tree_view", "tree_select", "tree_checkbox"])
def test_that_demo_app_shows_each_component_on_its_page(page: Page, open_app, tree):
    open_app()

    page.get_by_role("link", name=tree).click()

    expect(page.get_by_role("heading", name=tree)).to_be_visible()
    expect(page.get_by_role("tree")).to_have_count(1)
    expect(page.get_by_test_id("stException")).to_have_count(0)
