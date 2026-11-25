import re

import pytest
from helpers import (
    DEMO_APP,
    NODE_STATES,
    assert_tree_view_value_equals,
    switch_to_dark_theme,
    tree_view_component,
)
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app(DEMO_APP)


# Until these tests use their own app.
@pytest.fixture(autouse=True)
def _open_demo_app(page: Page, open_app):
    open_app()
    expect(page.get_by_role("tree")).to_have_count(2)


COLORS = {
    "background": "rgba(0, 0, 0, 0)",
    "hover": "rgba(151, 166, 195, 0.15)",
    "selected": "rgba(151, 166, 195, 0.25)",
}

DARK_COLORS = {
    "hover": "rgba(172, 177, 195, 0.15)",
    "selected": "rgba(172, 177, 195, 0.25)",
}


def test_should_return_default_value(page: Page):
    assert_tree_view_value_equals(None, page)


@pytest.mark.parametrize(
    "level, index, expected",
    [(1, 0, {"id": "1", "name": "Unread"}), (2, 1, {"id": "c2", "name": "Random"})],
)
def test_should_return_selected_value(
    page: Page, level: int, index: int, expected: dict
):
    tree = tree_view_component(page)

    node = tree.get_by_role("treeitem", level=level).nth(index)
    node.click()

    assert_tree_view_value_equals(expected, page)


def test_should_toggle_internal_node_on_click(page: Page):
    tree = tree_view_component(page)

    internal_node = tree.get_by_role("treeitem", level=1).nth(2)
    inner_div = internal_node.locator("div")

    expect(inner_div).to_have_class(NODE_STATES["isOpen"])

    internal_node.click()

    expect(inner_div).to_have_class(NODE_STATES["isClosed"])
    assert_tree_view_value_equals(None, page)


def test_should_select_node_on_click(page: Page):
    tree = tree_view_component(page)

    general = tree.get_by_role("treeitem", level=2).nth(0)
    inner_div = general.locator("div")

    expect(general).to_have_attribute("aria-selected", "false")
    expect(inner_div).to_have_css("background-color", COLORS["background"])

    general.click()

    expect(general).to_have_attribute("aria-selected", "true")
    expect(inner_div).to_have_css("background-color", COLORS["selected"])


def test_should_select_internal_node_on_label_and_toggle_on_icon(page: Page):
    tree = tree_view_component(page)

    checkbox = page.locator("label:has-text('Select internal nodes')")
    checkbox.click()

    expect(checkbox).to_be_checked()

    chat_rooms = tree.get_by_role("treeitem", level=1).nth(2)
    icon = chat_rooms.locator("span").nth(0)
    label = chat_rooms.locator("span", has_text="Chat Rooms")

    expect(chat_rooms).to_have_attribute("aria-selected", "false")
    expect(chat_rooms.locator("div")).to_have_class(NODE_STATES["isOpen"])

    icon.click()

    # Clicking the icon toggles open/closed but does not select the node
    expect(chat_rooms).to_have_attribute("aria-selected", "false")
    expect(chat_rooms.locator("div")).to_have_class(NODE_STATES["isClosed"])
    assert_tree_view_value_equals(None, page)

    label.click()

    # Clicking the label selects the node but does not toggle open/closed
    expect(chat_rooms).to_have_attribute("aria-selected", "true")
    expect(chat_rooms.locator("div")).to_have_class(NODE_STATES["isClosed"])
    assert_tree_view_value_equals(
        {
            "id": "3",
            "name": "Chat Rooms",
            "children": [
                {"id": "c1", "name": "General"},
                {"id": "c2", "name": "Random"},
                {"id": "c3", "name": "Open Source Projects"},
            ],
        },
        page,
    )


def test_should_select_and_toggle_internal_node_on_double_click(page: Page):
    tree = tree_view_component(page)

    checkbox = page.locator("label:has-text('Select internal nodes')")
    checkbox.click()

    expect(checkbox).to_be_checked()

    direct_messages = tree.get_by_role("treeitem", level=1).nth(3)

    expect(direct_messages).to_have_attribute("aria-selected", "false")
    expect(direct_messages.locator("div")).to_have_class(NODE_STATES["isOpen"])

    label = direct_messages.locator("span", has_text="Direct Messages")

    label.dblclick()

    # Double-clicking the label selects and toggles the node
    expect(direct_messages).to_have_attribute("aria-selected", "true")
    expect(direct_messages.locator("div")).to_have_class(NODE_STATES["isClosed"])
    assert_tree_view_value_equals(
        {
            "id": "4",
            "name": "Direct Messages",
            "children": [
                {"id": "d1", "name": "Alice"},
                {"id": "d2", "name": "Bob"},
                {"id": "d3", "name": "Charlie"},
            ],
        },
        page,
    )


def test_should_hover_node(page: Page):
    tree = tree_view_component(page)

    unread = tree.get_by_role("treeitem", level=1)
    inner_div = unread.nth(0).locator("div")

    expect(inner_div).to_have_css("background-color", COLORS["background"])

    inner_div.hover()

    expect(inner_div).to_have_css("background-color", COLORS["hover"])

    page.mouse.move(0, 0)

    expect(inner_div).to_have_css("background-color", COLORS["background"])


def test_should_follow_theme_colors(page: Page):
    tree = tree_view_component(page)

    unread = tree.get_by_role("treeitem", level=1, name="Unread")
    inner_div = unread.locator("div")

    switch_to_dark_theme(page)

    inner_div.hover()

    expect(inner_div).to_have_css("background-color", DARK_COLORS["hover"])

    unread.click()
    page.mouse.move(0, 0)

    expect(inner_div).to_have_css("background-color", DARK_COLORS["selected"])


def test_should_nodes_be_closed(page: Page):
    tree = tree_view_component(page)
    tree_items = tree.get_by_role("treeitem", level=1)

    chat_rooms = tree_items.nth(2).locator("div")
    direct_messages = tree_items.nth(3).locator("div")

    expect(chat_rooms).to_have_class(NODE_STATES["isOpen"])
    expect(direct_messages).to_have_class(NODE_STATES["isOpen"])

    checkbox = page.locator("label:has-text('Open by default')")

    expect(checkbox).to_be_checked()
    checkbox.click()
    expect(checkbox).not_to_be_checked()

    expect(chat_rooms).to_have_class(NODE_STATES["isClosed"])
    expect(direct_messages).to_have_class(NODE_STATES["isClosed"])


def test_should_search_nodes(page: Page):
    tree = tree_view_component(page)
    search_term = page.get_by_label("Search term", exact=True)

    search_term.fill("general")
    search_term.press("Enter")

    expect(tree.get_by_role("treeitem", level=1)).to_have_text(["📂Chat Rooms"])
    expect(tree.get_by_role("treeitem", level=2)).to_have_text(["📄General"])

    search_term.fill("read")
    search_term.press("Enter")

    expect(tree.get_by_role("treeitem", level=1)).to_have_text(
        ["📄Unread", "📄Threads"]
    )


def test_should_change_emoji_icons(page: Page):
    tree = tree_view_component(page)
    level_1 = tree.get_by_role("treeitem", level=1)

    leaf_icon = level_1.nth(0).locator("span")
    open_icon = level_1.nth(2).locator("span")
    closed_icon = level_1.nth(3).locator("span")

    expect(leaf_icon).to_have_text("📄")
    expect(open_icon).to_have_text("📂")

    leaf_input = page.get_by_label("Leaf", exact=True)
    leaf_input.fill("🍀")
    leaf_input.press("Enter")
    expect(leaf_icon).to_have_text("🍀")

    open_input = page.get_by_role("textbox", name="Open", exact=True)
    open_input.fill("🔓")
    open_input.press("Enter")
    expect(open_icon).to_have_text("🔓")

    # Switch to `open_by_default=False` so 'Direct Messages' renders closed without a click
    # Streamlit re-mounts the tree on every rerun, and a click immediately after the
    # rerun races with React's onClick rebinding (especially on chromium).
    page.locator("label:has-text('Open by default')").click()
    expect(closed_icon).to_have_text("📁")

    closed_input = page.get_by_label("Closed", exact=True)
    closed_input.fill("🔒")
    closed_input.press("Enter")
    expect(closed_icon).to_have_text("🔒")


def test_should_use_material_symbols_icon(page: Page):
    tree = tree_view_component(page)
    level_1 = tree.get_by_role("treeitem", level=1)

    leaf_input = page.get_by_label("Leaf", exact=True)
    leaf_input.fill(":material/docs:")
    leaf_input.press("Enter")

    leaf_icon = level_1.nth(0).locator("span")
    expect(leaf_icon).to_have_class(re.compile(r"material-symbols-rounded"))
    expect(leaf_icon).to_have_text("docs")


def test_should_not_have_icon(page: Page):
    tree = tree_view_component(page)
    level_1 = tree.get_by_role("treeitem", level=1)

    leaf_input = page.get_by_label("Leaf", exact=True)
    leaf_input.fill("")
    leaf_input.press("Enter")

    leaf_icon = level_1.nth(0).locator("span")
    expect(leaf_icon).to_have_text("")


def test_should_select_node_by_id(page: Page):
    tree = tree_view_component(page)

    unread = tree.get_by_role("treeitem", level=1, name="Unread")
    inner_div = unread.locator("div")

    expect(unread).to_have_attribute("aria-selected", "false")
    expect(inner_div).to_have_css("background-color", COLORS["background"])

    selectbox = page.get_by_role("combobox", name="Selection")
    selectbox.click()

    page.get_by_role("option").get_by_text("1", exact=True).click()

    expect(unread).to_have_attribute("aria-selected", "true")
    expect(inner_div).to_have_css("background-color", COLORS["selected"])
