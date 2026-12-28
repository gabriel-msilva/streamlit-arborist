import pytest
from helpers import GENERIC_APPS, component, native_look, style
from playwright.sync_api import Page, expect
from test_size import ROW_HEIGHT, height, nodes

STYLE_PROPERTIES = ["color", "font-family", "font-size", "font-style", "font-weight"]


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_empty_tree_shows_empty_message_in_a_row(page: Page, open_app):
    open_app(data=[])

    expect(component(page).get_by_text("empty", exact=True)).to_be_visible()
    assert height(page.get_by_role("tree")) == ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_search_without_matches_shows_empty_message(page: Page, open_app):
    open_app(data=nodes(3), height="content", search_term="no match")

    expect(component(page).get_by_text("empty", exact=True)).to_be_visible()
    assert height(page.get_by_role("tree")) == ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_tree_with_rows_has_no_empty_message(page: Page, open_app):
    open_app(data=nodes(1))

    expect(component(page).get_by_role("treeitem")).to_have_count(1)
    expect(component(page).get_by_text("empty", exact=True)).to_have_count(0)


@native_look
@pytest.mark.parametrize(
    (),
    [
        pytest.param(marks=pytest.mark.app("empty_style.py"), id="light"),
        pytest.param(marks=pytest.mark.app("empty_style.py", theme="dark"), id="dark"),
    ],
)
def test_that_empty_message_looks_like_empty_table(page: Page, open_app):
    open_app()

    native = page.get_by_test_id("stTableStyledEmptyTableCell")
    ours = component(page).get_by_text("empty", exact=True)

    expect(ours).to_be_visible()
    assert style(ours, STYLE_PROPERTIES) == style(native, STYLE_PROPERTIES)
