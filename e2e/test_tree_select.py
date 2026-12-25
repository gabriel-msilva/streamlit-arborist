import re

import pytest
from helpers import component, expect_value, row
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_select.py")

DATA = [
    {"id": "1", "name": "Unread"},
    {"id": "2", "name": "Threads"},
    {
        "id": "3",
        "name": "Chat Rooms",
        "children": [
            {"id": "c1", "name": "General"},
            {"id": "c2", "name": "Random"},
            {"id": "c3", "name": "Open Source Projects"},
        ],
    },
    {
        "id": "4",
        "name": "Direct Messages",
        "children": [
            {"id": "d1", "name": "Alice"},
            {"id": "d2", "name": "Bob"},
            {"id": "d3", "name": "Charlie"},
        ],
    },
]

ICONS = {"open": "📂", "closed": "📁", "leaf": "📄"}

COLORS = {
    "background": "rgba(0, 0, 0, 0)",
    "hover": "rgba(151, 166, 195, 0.15)",
    "selected": "rgba(151, 166, 195, 0.25)",
}

DARK_COLORS = {
    "hover": "rgba(172, 177, 195, 0.15)",
    "selected": "rgba(172, 177, 195, 0.25)",
}


def test_that_returns_none_by_default(page: Page, open_app):
    open_app(data=DATA)

    expect_value(page, None)


@pytest.mark.parametrize(
    "label, expected",
    [("Unread", "1"), ("Random", "c2")],
)
def test_that_returns_selected_id(page: Page, open_app, label: str, expected: str):
    open_app(data=DATA)

    row(page, label).click()

    expect_value(page, expected)


def test_that_internal_node_click_toggles_open(page: Page, open_app):
    open_app(data=DATA)
    chat_rooms = row(page, "Chat Rooms")

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")

    chat_rooms.click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect_value(page, None)


def test_that_selected_node_is_highlighted(page: Page, open_app):
    open_app(data=DATA)
    general = row(page, "General")

    expect(general).to_have_attribute("aria-selected", "false")
    expect(general.locator("div")).to_have_css("background-color", COLORS["background"])

    general.click()

    expect(general).to_have_attribute("aria-selected", "true")
    expect(general.locator("div")).to_have_css("background-color", COLORS["selected"])
    expect(general.locator("div")).to_have_css("font-weight", "700")


def test_that_chevron_toggles_internal_node(page: Page, open_app):
    open_app(data=DATA)
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.get_by_role("button").click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect_value(page, None)


def test_that_internal_node_chevron_toggles_and_row_selects(page: Page, open_app):
    # No icons: the chevron works with the default empty icons
    open_app(data=DATA, selection_mode="single-node")
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.get_by_role("button").click()

    # The chevron opens and closes without selecting
    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect(chat_rooms).to_have_attribute("aria-selected", "false")
    expect_value(page, None)

    chat_rooms.click()

    # Clicking the row selects without opening or closing
    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect(chat_rooms).to_have_attribute("aria-selected", "true")
    expect_value(page, "3")


def test_that_internal_node_icon_click_selects_like_the_row(page: Page, open_app):
    open_app(data=DATA, icons=ICONS, selection_mode="single-node")
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.get_by_text(ICONS["open"]).click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")
    expect(chat_rooms).to_have_attribute("aria-selected", "true")
    expect_value(page, "3")


def test_that_internal_node_double_click_selects_and_toggles(page: Page, open_app):
    open_app(data=DATA, selection_mode="single-node")
    direct_messages = row(page, "Direct Messages")

    direct_messages.dblclick()

    expect(direct_messages).to_have_attribute("aria-expanded", "false")
    expect(direct_messages).to_have_attribute("aria-selected", "true")
    expect_value(page, "4")


def test_that_hovered_node_is_highlighted(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread").locator("div")

    unread.hover()

    expect(unread).to_have_css("background-color", COLORS["hover"])

    page.mouse.move(0, 0)

    expect(unread).to_have_css("background-color", COLORS["background"])


@pytest.mark.app("tree_select.py", theme="dark")
def test_that_highlights_follow_dark_theme(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread")

    unread.locator("div").hover()

    expect(unread.locator("div")).to_have_css("background-color", DARK_COLORS["hover"])

    unread.click()
    page.mouse.move(0, 0)

    expect(unread.locator("div")).to_have_css(
        "background-color", DARK_COLORS["selected"]
    )


def test_that_nodes_are_closed_unless_open_by_default(page: Page, open_app):
    open_app(data=DATA, open_by_default=False)

    expect(row(page, "Chat Rooms")).to_have_attribute("aria-expanded", "false")
    expect(row(page, "Direct Messages")).to_have_attribute("aria-expanded", "false")


@pytest.mark.parametrize(
    "search_term, expected",
    [
        ("general", ["Chat Rooms", "General"]),
        ("read", ["Unread", "Threads"]),
    ],
)
def test_that_search_shows_matches_and_their_parents(
    page: Page, open_app, search_term: str, expected: list[str]
):
    open_app(data=DATA, search_term=search_term)
    rows = component(page).get_by_role("treeitem")

    # Contain, because internal rows also have the chevron's icon name
    expect(rows).to_have_count(len(expected))
    expect(rows).to_contain_text(expected)


def test_that_icons_follow_node_state(page: Page, open_app):
    open_app(data=DATA, icons=ICONS, initial_open_state={"4": False})

    expect(row(page, "Unread").get_by_text(ICONS["leaf"])).to_be_visible()
    expect(row(page, "Chat Rooms").get_by_text(ICONS["open"])).to_be_visible()
    expect(row(page, "Direct Messages").get_by_text(ICONS["closed"])).to_be_visible()


def test_that_material_symbols_are_icons(page: Page, open_app):
    open_app(data=DATA, icons={"leaf": ":material/docs:"})
    icon = row(page, "Unread").get_by_text("docs", exact=True)

    expect(icon).to_have_class(re.compile(r"material-symbols-rounded"))


def test_that_nodes_have_no_icon_by_default(page: Page, open_app):
    open_app(data=DATA)

    expect(row(page, "Unread")).to_have_text("Unread")


def test_that_default_selects_node(page: Page, open_app):
    open_app(data=DATA, default="1")
    unread = row(page, "Unread")

    expect(unread).to_have_attribute("aria-selected", "true")
    expect(unread.locator("div")).to_have_css("background-color", COLORS["selected"])
    expect_value(page, "1")


def test_that_labels_default_to_id_accessor(page: Page, open_app):
    open_app(
        data=[{"key": "parent", "contents": [{"key": "child"}]}],
        id_accessor="key",
        children_accessor="contents",
    )

    expect(row(page, "parent")).to_contain_text("parent")
    expect(row(page, "child")).to_contain_text("child")


@pytest.mark.parametrize("default", [None, "1"])
def test_that_loading_doesnt_rerun_app(page: Page, open_app, default: str | None):
    open_app(data=DATA, default=default)

    row(page, "Threads").click()

    # The click is the second run, after the first one that loaded the app.
    expect_value(page, "2")
    expect(page.get_by_text("Runs: 2", exact=True)).to_be_visible()


def test_that_default_selects_internal_node_if_allowed(page: Page, open_app):
    open_app(data=DATA, default="3", selection_mode="single-node")

    expect(row(page, "Chat Rooms")).to_have_attribute("aria-selected", "true")
    expect_value(page, "3")


def test_that_multi_mode_click_replaces_selection(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node")

    row(page, "Unread").click()
    row(page, "Threads").click()

    expect_value(page, ["2"])


def test_that_multi_mode_ctrl_click_adds_and_removes(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node")

    row(page, "Random").click()
    row(page, "Unread").click(modifiers=["ControlOrMeta"])
    row(page, "Chat Rooms").click(modifiers=["ControlOrMeta"])

    # In tree order, not click order
    expect_value(page, ["1", "3", "c2"])

    row(page, "Unread").click(modifiers=["ControlOrMeta"])

    expect_value(page, ["3", "c2"])


def test_that_multi_leaf_shift_click_selects_leaves_in_range(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-leaf")

    row(page, "Unread").click()
    row(page, "General").click(modifiers=["Shift"])

    # Chat Rooms is in the range, but internal nodes can't be selected
    expect(row(page, "Chat Rooms")).to_have_attribute("aria-selected", "false")
    expect_value(page, ["1", "2", "c1"])


def test_that_multi_leaf_internal_node_click_toggles_open(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-leaf")
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect_value(page, [])


def test_that_space_selects_focused_internal_node_if_allowed(page: Page, open_app):
    open_app(data=DATA, selection_mode="single-node")

    row(page, "General").click()
    page.keyboard.press("ArrowUp")
    page.keyboard.press(" ")

    # Like a click on its row, without opening or closing it
    expect(row(page, "Chat Rooms")).to_have_attribute("aria-selected", "true")
    expect(row(page, "Chat Rooms")).to_have_attribute("aria-expanded", "true")
    expect_value(page, "3")


@pytest.mark.parametrize("selection_mode", ["single-leaf", "multi-leaf"])
def test_that_space_on_internal_node_toggles_open_in_leaf_modes(
    page: Page, open_app, selection_mode: str
):
    open_app(data=DATA, selection_mode=selection_mode)

    row(page, "General").click()
    page.keyboard.press("ArrowUp")
    page.keyboard.press(" ")

    expect(row(page, "Chat Rooms")).to_have_attribute("aria-expanded", "false")
    expect_value(page, "c1" if selection_mode == "single-leaf" else ["c1"])


def test_that_multi_mode_space_toggles_focused_node(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node")

    row(page, "Unread").click()
    page.keyboard.press("ArrowDown")
    page.keyboard.press(" ")

    # Like Ctrl-click, it keeps the other selected nodes.
    expect_value(page, ["1", "2"])

    page.keyboard.press(" ")

    expect_value(page, ["1"])


def test_that_multi_mode_default_selects_nodes(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node", default=["c2", "1"])

    expect(row(page, "Unread")).to_have_attribute("aria-selected", "true")
    expect(row(page, "Random")).to_have_attribute("aria-selected", "true")
    expect_value(page, ["1", "c2"])


def test_that_multi_mode_loading_doesnt_rerun_app(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node", default=["1"])

    row(page, "Threads").click(modifiers=["ControlOrMeta"])

    # The click is the second run, after the first one that loaded the app.
    expect_value(page, ["1", "2"])
    expect(page.get_by_text("Runs: 2", exact=True)).to_be_visible()


# Hide "General" (c1) in Chat Rooms, while Unread and Threads stay visible.
HIDE_GENERAL = [
    pytest.param({"open_by_default": False}, id="closed"),
    pytest.param({"initial_open_state": {"3": False}}, id="initial_open_state"),
    pytest.param({"search_term": "ead"}, id="search_term"),
]


@pytest.mark.parametrize("hide", HIDE_GENERAL)
def test_that_selection_keeps_hidden_nodes(page: Page, open_app, hide: dict):
    open_app(data=DATA, selection_mode="multi-leaf", default=["1", "c1"], **hide)

    row(page, "Threads").click(modifiers=["ControlOrMeta"])

    # The click is the second run, after the first one that loaded the app.
    expect_value(page, ["1", "2", "c1"])
    expect(page.get_by_text("Runs: 2", exact=True)).to_be_visible()


def test_that_disabled_tree_shows_hidden_default(page: Page, open_app):
    open_app(data=DATA, default="c1", open_by_default=False, disabled=True)

    # Like the selection of an enabled tree, its parent opens to show it.
    expect(row(page, "General")).to_have_attribute("aria-selected", "true")
    expect_value(page, "c1")
