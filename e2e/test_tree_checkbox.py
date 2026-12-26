import re

import pytest
from helpers import (
    checkbox,
    checkmark,
    component,
    expect_value,
    native_checkmark,
    row,
    style,
)
from playwright.sync_api import Locator, Page, expect

pytestmark = pytest.mark.app("tree_checkbox.py")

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

CHAT_ROOMS = ["3", "c1", "c2", "c3"]

COLORS = {
    "hover": "rgba(151, 166, 195, 0.15)",
    "selected": "rgba(151, 166, 195, 0.25)",
}

DARK_COLORS = {
    "selected": "rgba(172, 177, 195, 0.25)",
}


def test_that_returns_empty_list_by_default(page: Page, open_app):
    open_app(data=DATA)

    expect_value(page, [])


def test_that_default_leaf_is_checked(page: Page, open_app):
    open_app(data=DATA, default=["c1"])

    expect(checkbox(page, "c1")).to_be_checked()
    expect_value(page, ["c1"])


def test_that_default_parent_cascades_down(page: Page, open_app):
    open_app(data=DATA, default=["3"])

    for node_id in CHAT_ROOMS:
        expect(checkbox(page, node_id)).to_be_checked()

    expect_value(page, CHAT_ROOMS)


def test_that_partly_checked_parent_is_indeterminate(page: Page, open_app):
    open_app(data=DATA, default=["c1"])

    expect(checkbox(page, "3")).not_to_be_checked()
    expect(checkbox(page, "3")).to_have_js_property("indeterminate", True)
    expect_value(page, ["c1"])


def test_that_checking_parent_cascades_down(page: Page, open_app):
    open_app(data=DATA)

    checkbox(page, "3").click()

    for node_id in CHAT_ROOMS:
        expect(checkbox(page, node_id)).to_be_checked()

    expect_value(page, CHAT_ROOMS)


def test_that_unchecking_child_makes_parent_indeterminate(page: Page, open_app):
    open_app(data=DATA, default=["3"])

    checkbox(page, "c1").click()

    expect(checkbox(page, "3")).not_to_be_checked()
    expect(checkbox(page, "3")).to_have_js_property("indeterminate", True)
    expect(checkbox(page, "c1")).not_to_be_checked()
    expect_value(page, ["c2", "c3"])


def test_that_unchecking_all_children_unchecks_parent(page: Page, open_app):
    open_app(data=DATA, default=["3"])

    for node_id in ("c1", "c2", "c3"):
        checkbox(page, node_id).click()

    expect(checkbox(page, "3")).not_to_be_checked()
    expect(checkbox(page, "3")).to_have_js_property("indeterminate", False)
    expect_value(page, [])


def test_that_checkboxes_are_named_after_their_row(page: Page, open_app):
    # The label that the row shows, or the ID without a name
    open_app(data=[{"id": "1", "name": "Unread"}, {"id": "2"}])
    tree = component(page)

    expect(tree.get_by_role("checkbox", name="Unread", exact=True)).to_be_visible()
    expect(tree.get_by_role("checkbox", name="2", exact=True)).to_be_visible()


def test_that_rows_are_named_once(page: Page, open_app):
    # Through the checkbox, without the row's text
    open_app(data=DATA)

    expect(
        component(page).get_by_role("treeitem", name="Unread", exact=True)
    ).to_be_visible()


def test_that_rows_without_checkbox_are_named_by_their_text(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-leaf", cascade=False)

    expect(component(page).get_by_role("treeitem", name="Chat Rooms")).to_be_visible()


def test_that_leaf_row_click_toggles_check(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread")

    unread.click()

    expect(checkbox(page, "1")).to_be_checked()
    expect_value(page, ["1"])

    unread.click()

    expect(checkbox(page, "1")).not_to_be_checked()
    expect_value(page, [])


def test_that_internal_row_click_checks_without_toggling_open(page: Page, open_app):
    open_app(data=DATA)
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.click()

    for node_id in CHAT_ROOMS:
        expect(checkbox(page, node_id)).to_be_checked()

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")
    expect_value(page, CHAT_ROOMS)


def test_that_space_toggles_focused_row(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread")

    # Clicking a row checks and focuses it.
    unread.click()

    expect(checkbox(page, "1")).to_be_checked()

    page.get_by_role("tree").press(" ")

    expect(checkbox(page, "1")).not_to_be_checked()
    expect_value(page, [])


def test_that_space_on_internal_row_only_toggles_check(page: Page, open_app):
    open_app(data=DATA)
    chat_rooms = row(page, "Chat Rooms")

    # Clicking a row checks and focuses it.
    chat_rooms.click()

    expect(checkbox(page, "3")).to_be_checked()

    page.get_by_role("tree").press(" ")

    expect(checkbox(page, "3")).not_to_be_checked()
    expect(chat_rooms).to_have_attribute("aria-expanded", "true")
    expect_value(page, [])


def test_that_space_toggles_row_whose_checkbox_was_clicked(page: Page, open_app):
    open_app(data=DATA)

    row(page, "Unread").click()
    checkbox(page, "2").click()

    expect_value(page, ["1", "2"])

    page.keyboard.press(" ")

    expect_value(page, ["1"])

    # Also when its row is already focused
    checkbox(page, "2").click()

    expect_value(page, ["1", "2"])

    page.keyboard.press(" ")

    expect_value(page, ["1"])


def test_that_space_toggles_row_whose_chevron_was_clicked(page: Page, open_app):
    open_app(data=DATA)

    row(page, "Unread").click()
    row(page, "Chat Rooms").get_by_role("button").click()

    expect(row(page, "Chat Rooms")).to_have_attribute("aria-expanded", "false")

    page.keyboard.press(" ")

    expect_value(page, ["1", *CHAT_ROOMS])


def test_that_space_on_help_icon_doesnt_toggle_focused_row(page: Page, open_app):
    open_app(data=DATA, help="Some help")

    row(page, "Unread").click()

    expect_value(page, ["1"])

    component(page).get_by_role("button", name="Help for Tree").focus()
    page.keyboard.press(" ")
    row(page, "Threads").click()

    # The click's rerun shows that Space didn't uncheck Unread.
    expect_value(page, ["1", "2"])


def test_that_internal_row_double_click_checks_and_toggles_open(page: Page, open_app):
    open_app(data=DATA)
    direct_messages = row(page, "Direct Messages")

    direct_messages.dblclick()

    expect(checkbox(page, "4")).to_be_checked()
    expect(direct_messages).to_have_attribute("aria-expanded", "false")

    # The children are collapsed, so check them through the value.
    expect_value(page, ["4", "d1", "d2", "d3"])


def test_that_leaf_row_double_click_checks_once(page: Page, open_app):
    open_app(data=DATA)

    row(page, "Threads").dblclick()

    expect(checkbox(page, "2")).to_be_checked()
    expect_value(page, ["2"])


def test_that_checkbox_double_click_works_like_row_double_click(page: Page, open_app):
    open_app(data=DATA)

    checkbox(page, "4").dblclick()

    expect(checkbox(page, "4")).to_be_checked()
    expect(row(page, "Direct Messages")).to_have_attribute("aria-expanded", "false")
    expect_value(page, ["4", "d1", "d2", "d3"])


def test_that_chevron_click_only_toggles_open(page: Page, open_app):
    open_app(data=DATA)
    chat_rooms = row(page, "Chat Rooms")
    chevron = chat_rooms.get_by_role("button")

    chevron.click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect(checkbox(page, "3")).not_to_be_checked()
    expect_value(page, [])

    chevron.click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")


def test_that_hovered_chevron_is_highlighted(page: Page, open_app):
    open_app(data=DATA)
    chevron = row(page, "Chat Rooms").get_by_role("button")

    chevron.hover()

    expect(chevron).to_have_css("background-color", COLORS["selected"])


def test_that_hovered_row_is_highlighted(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread").locator("div")

    unread.hover()

    expect(unread).to_have_css("background-color", COLORS["hover"])


def test_that_clicked_row_is_highlighted(page: Page, open_app):
    open_app(data=DATA)
    unread = row(page, "Unread")

    unread.click()
    page.mouse.move(0, 0)

    expect(unread).to_have_attribute("aria-selected", "true")
    expect(unread.locator("div")).to_have_css("background-color", COLORS["selected"])


def test_that_chevron_turns_when_open(page: Page, open_app):
    open_app(data=DATA, initial_open_state={"4": False})
    open_chevron = row(page, "Chat Rooms").get_by_role("button").locator("span")
    closed_chevron = row(page, "Direct Messages").get_by_role("button").locator("span")

    expect(open_chevron).to_have_css("transform", re.compile(r"^matrix"))
    expect(closed_chevron).to_have_css("transform", "none")


@pytest.mark.app("tree_checkbox.py", theme="dark")
def test_that_chevron_highlight_follows_dark_theme(page: Page, open_app):
    open_app(data=DATA)
    chevron = row(page, "Chat Rooms").get_by_role("button")

    chevron.hover()

    expect(chevron).to_have_css("background-color", DARK_COLORS["selected"])


@pytest.mark.app("two_components.py")
def test_that_components_are_independent(page: Page, open_app):
    open_app()

    page.get_by_role("tree").nth(1).get_by_role("treeitem", name="a").click()

    expect_value(page, ["a"], label="Tree checkbox value")
    expect_value(page, None, label="Tree select value")


def test_that_labels_default_to_id_accessor(page: Page, open_app):
    open_app(
        data=[{"key": "parent", "contents": [{"key": "child"}]}],
        id_accessor="key",
        children_accessor="contents",
    )

    # The text, not the accessible name, which includes the checkbox's label
    expect(row(page, "parent")).to_contain_text("parent")
    expect(row(page, "child")).to_contain_text("child")


@pytest.mark.parametrize(
    "default, expected",
    [([], ["1"]), (["3"], ["1", *CHAT_ROOMS])],
)
def test_that_loading_doesnt_rerun_app(
    page: Page, open_app, default: list[str], expected: list[str]
):
    open_app(data=DATA, default=default)

    row(page, "Unread").click()

    # The click is the second run, after the first one that loaded the app.
    expect_value(page, expected)
    expect(page.get_by_text("Runs: 2", exact=True)).to_be_visible()


def test_that_without_cascade_parent_checks_only_itself(page: Page, open_app):
    open_app(data=DATA, cascade=False)

    checkbox(page, "3").click()

    expect(checkbox(page, "3")).to_be_checked()
    expect(checkbox(page, "c1")).not_to_be_checked()
    expect_value(page, ["3"])


def test_that_without_cascade_children_dont_check_parent(page: Page, open_app):
    open_app(data=DATA, cascade=False)

    for node_id in ("c1", "c2", "c3"):
        checkbox(page, node_id).click()

    expect(checkbox(page, "3")).not_to_be_checked()
    expect(checkbox(page, "3")).to_have_js_property("indeterminate", False)
    expect_value(page, ["c1", "c2", "c3"])


def test_that_multi_leaf_returns_only_leaves(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-leaf")

    checkbox(page, "3").click()

    # The parent is checked, but only its leaves are returned
    expect(checkbox(page, "3")).to_be_checked()
    expect_value(page, ["c1", "c2", "c3"])


def test_that_multi_leaf_default_parent_returns_its_leaves(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-leaf", default=["3", "1"])

    expect(checkbox(page, "3")).to_be_checked()
    expect_value(page, ["1", "c1", "c2", "c3"])


def test_that_multi_leaf_without_cascade_has_no_internal_checkboxes(
    page: Page, open_app
):
    open_app(data=DATA, selection_mode="multi-leaf", cascade=False)
    chat_rooms = row(page, "Chat Rooms")

    expect(checkbox(page, "3")).to_have_count(0)
    expect(checkbox(page, "c1")).to_be_visible()

    # Without a checkbox, clicking the row opens or closes it
    chat_rooms.click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")
    expect_value(page, [])

    # So does Space
    page.get_by_role("tree").press(" ")

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")
    expect_value(page, [])


def test_that_row_without_checkbox_opens_or_closes_on_each_click(page: Page, open_app):
    # Like the rows of `tree_view`, so a double-click closes and opens it again
    open_app(data=DATA, selection_mode="multi-leaf", cascade=False)
    chat_rooms = row(page, "Chat Rooms")

    chat_rooms.dblclick()

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")


# A parent with internal nodes that have no leaves below them
WITH_EMPTY = [
    {
        "id": "p",
        "name": "Projects",
        "children": [
            {"id": "l", "name": "Notes"},
            {"id": "e", "name": "Empty", "children": []},
            {
                "id": "f",
                "name": "Archive",
                "children": [{"id": "i", "name": "Old", "children": []}],
            },
        ],
    },
]


@pytest.mark.parametrize(
    "selection_mode, count", [("multi-leaf", 0), ("multi-node", 1)]
)
def test_that_internal_nodes_without_leaves_have_checkbox_only_in_multi_node(
    page: Page, open_app, selection_mode: str, count: int
):
    # In `multi-leaf`, checking them would select nothing.
    open_app(data=WITH_EMPTY, selection_mode=selection_mode)

    expect(checkbox(page, "p")).to_be_visible()
    for node_id in ("e", "f", "i"):
        expect(checkbox(page, node_id)).to_have_count(count)


def test_that_multi_leaf_parent_of_empty_folders_checks_and_unchecks(
    page: Page, open_app
):
    open_app(data=WITH_EMPTY, selection_mode="multi-leaf")
    projects = row(page, "Projects")

    projects.click()

    expect_value(page, ["l"])
    expect(checkbox(page, "p")).to_be_checked()

    projects.click()

    expect_value(page, [])
    expect(checkbox(page, "p")).not_to_be_checked()


CHECKBOX_STYLE = [
    "background-color",
    "border-color",
    "border-radius",
    "border-width",
    "cursor",
    "height",
    "transition-duration",
    "transition-timing-function",
    "width",
]


@pytest.mark.parametrize(
    (),
    [
        pytest.param(marks=pytest.mark.app("checkbox_style.py", theme=theme), id=theme)
        for theme in ("light", "dark")
    ],
)
@pytest.mark.parametrize(("name", "label"), [("checked", "On"), ("unchecked", "Off")])
@pytest.mark.parametrize("hover", [False, True], ids=["rest", "hover"])
def test_that_checkboxes_look_like_native_checkboxes(
    page: Page, open_app, name: str, label: str, hover: bool
):
    open_app()
    native = page.get_by_test_id("stCheckbox").filter(
        has=page.get_by_text(f"Native {name}", exact=True)
    )
    native_box = native.locator("label span").first

    if hover:
        native.hover()
    native_style = settled_style(native_box)

    if hover:
        row(page, label).hover()

    assert settled_style(checkbox(page, name)) == native_style
    assert checkmark(page, name) == native_checkmark(native_box)


def settled_style(locator: Locator) -> dict[str, str]:
    # After a hover, wait for the color transitions to finish.
    locator.evaluate("e => Promise.all(e.getAnimations().map(a => a.finished))")

    return style(locator, CHECKBOX_STYLE)
