import pytest
from helpers import GENERIC_APPS, component
from playwright.sync_api import Locator, Page, expect

ROW_HEIGHT = 24


def nodes(count: int) -> list[dict]:
    return [{"id": f"node {i}"} for i in range(count)]


def height(locator: Locator) -> float:
    box = locator.bounding_box()
    assert box is not None
    return box["height"]


def width(locator: Locator) -> float:
    box = locator.bounding_box()
    assert box is not None
    return box["width"]


def bottom(locator: Locator) -> float:
    box = locator.bounding_box()
    assert box is not None
    return box["y"] + box["height"]


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_auto_height_fits_few_rows(page: Page, open_app):
    open_app(data=nodes(3))

    assert height(page.get_by_role("tree")) == 3 * ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_auto_height_shows_at_most_ten_rows(page: Page, open_app):
    # Like `st.dataframe`.
    open_app(data=nodes(20))

    assert height(page.get_by_role("tree")) == 10 * ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_content_height_fits_all_rows_and_padding(page: Page, open_app):
    open_app(data=nodes(20), height="content", padding=10)

    assert height(page.get_by_role("tree")) == 20 * ROW_HEIGHT + 2 * 10


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_padding_overrides_padding_top_and_bottom(page: Page, open_app):
    # Like react-arborist, which places the rows
    open_app(
        data=nodes(3), height="content", padding=10, padding_top=0, padding_bottom=0
    )

    assert height(page.get_by_role("tree")) == 3 * ROW_HEIGHT + 2 * 10


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_content_height_follows_opening_and_closing_nodes(page: Page, open_app):
    data = [{"id": "parent", "children": nodes(5)}]
    open_app(data=data, height="content")
    tree = page.get_by_role("tree")

    assert height(tree) == 6 * ROW_HEIGHT

    tree.get_by_role("treeitem", name="parent").get_by_role("button").click()

    expect(tree.get_by_role("treeitem")).to_have_count(1)
    assert height(tree) == ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_content_height_follows_search(page: Page, open_app):
    open_app(data=nodes(5), height="content", search_term="node 1")

    assert height(page.get_by_role("tree")) == ROW_HEIGHT


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_pixel_height_sets_widget_height(page: Page, open_app):
    # Like `st.text_area`, the height includes the label, and the tree fills the rest.
    open_app(data=nodes(20), height=300)
    tree = page.get_by_role("tree")

    assert height(component(page)) == 300
    assert bottom(tree) == bottom(component(page))


@pytest.mark.app("height_stretch.py")
def test_that_stretch_height_fills_container_like_native_elements(page: Page, open_app):
    open_app()
    native = page.locator(".st-key-native")
    ours = page.locator(".st-key-ours")
    dataframe = native.get_by_test_id("stDataFrame")

    assert bottom(ours) - bottom(page.get_by_role("tree")) == pytest.approx(
        bottom(native) - bottom(dataframe), abs=1
    )


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_stretch_width_fills_container(page: Page, open_app):
    open_app(data=nodes(3))
    main = (
        page.get_by_test_id("stMainBlockContainer")
        .get_by_test_id("stVerticalBlock")
        .first
    )

    assert width(component(page)) == width(main)
    assert width(page.get_by_role("tree")) == width(main)


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_pixel_width_sets_widget_width(page: Page, open_app):
    open_app(data=nodes(3), width=300)

    assert width(component(page)) == 300
    assert width(page.get_by_role("tree")) == 300


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_pixel_width_is_capped_to_container(page: Page, open_app):
    # Like native elements.
    open_app(data=nodes(3), width=5000)
    main = (
        page.get_by_test_id("stMainBlockContainer")
        .get_by_test_id("stVerticalBlock")
        .first
    )

    assert width(page.get_by_role("tree")) == width(main)
