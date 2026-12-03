import pytest
from helpers import expect_value, row
from playwright.sync_api import Page

pytestmark = pytest.mark.app("on_change.py")


@pytest.mark.parametrize("widget", ["select", "checkbox"])
def test_that_on_change_gets_args_and_kwargs(page: Page, open_app, widget):
    open_app(widget=widget)

    row(page, "a").click()

    expect_value(page, [(("first",), {"second": 2})], label="Calls")
