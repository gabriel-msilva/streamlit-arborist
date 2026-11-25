import pytest
from helpers import DEMO_APP
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app(DEMO_APP)


def test_that_demo_app_renders_both_components(page: Page, open_app):
    open_app()

    expect(page.get_by_role("tree")).to_have_count(2)
    expect(page.get_by_test_id("stException")).to_have_count(0)
