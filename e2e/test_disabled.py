import pytest
from helpers import checkbox, component, expect_value, row
from playwright.sync_api import Locator, Page, expect

DATA = [
    {"id": "1", "name": "Unread"},
    {"id": "2", "name": "Threads"},
    {"id": "3", "name": "Chat Rooms", "children": [{"id": "c1", "name": "General"}]},
]

TEXT_STYLE = ["color", "cursor"]
CHECKBOX_STYLE = ["background-color", "border-color", "border-width", "cursor"]


def style(locator: Locator, properties: list[str]) -> dict[str, str]:
    return locator.evaluate(
        "(e, props) => Object.fromEntries("
        "props.map(p => [p, getComputedStyle(e).getPropertyValue(p)]))",
        properties,
    )


@pytest.mark.app("tree_select.py")
def test_that_disabled_tree_select_keeps_its_selection(page: Page, open_app):
    open_app(data=DATA, default="1", disabled=True)

    row(page, "Threads").click()

    expect(row(page, "Unread")).to_have_attribute("aria-selected", "true")
    expect(row(page, "Threads")).to_have_attribute("aria-selected", "false")
    expect_value(page, "1")


@pytest.mark.app("tree_select.py")
def test_that_disabled_multi_tree_select_doesnt_add_nodes(page: Page, open_app):
    open_app(data=DATA, selection_mode="multi-node", default=["1"], disabled=True)

    row(page, "Threads").click(modifiers=["ControlOrMeta"])

    expect(row(page, "Threads")).to_have_attribute("aria-selected", "false")
    expect_value(page, ["1"])


@pytest.mark.app("tree_select.py")
def test_that_clicking_below_disabled_tree_select_keeps_its_selection(
    page: Page, open_app
):
    # react-arborist deselects all nodes on a click below the rows.
    open_app(data=DATA, default="1", disabled=True)
    tree = page.get_by_role("tree")
    height = tree.evaluate("e => e.clientHeight")

    tree.click(position={"x": 10, "y": height - 10})

    expect(row(page, "Unread")).to_have_attribute("aria-selected", "true")
    expect_value(page, "1")


@pytest.mark.app("tree_select.py")
def test_that_select_all_keeps_disabled_tree_select_selection(page: Page, open_app):
    # react-arborist selects only the selectable nodes, so none in a disabled tree.
    open_app(data=DATA, selection_mode="multi-node", default=["1"], disabled=True)

    page.get_by_role("tree").press("ControlOrMeta+a")

    expect(row(page, "Unread")).to_have_attribute("aria-selected", "true")
    expect_value(page, ["1"])


@pytest.mark.app("tree_checkbox.py")
def test_that_disabled_tree_checkbox_keeps_its_checks(page: Page, open_app):
    open_app(data=DATA, default=["1"], disabled=True)

    checkbox(page, "2").click(force=True)
    row(page, "Threads").click()
    page.get_by_role("tree").press(" ")

    expect(checkbox(page, "1")).to_be_checked()
    expect(checkbox(page, "2")).not_to_be_checked()
    expect_value(page, ["1"])


@pytest.mark.parametrize(
    (),
    [
        pytest.param(marks=pytest.mark.app(app), id=app)
        for app in ("tree_select.py", "tree_checkbox.py")
    ],
)
def test_that_disabled_tree_still_opens_and_closes(page: Page, open_app):
    open_app(data=DATA, disabled=True, help="Some help")
    chat_rooms = row(page, "Chat Rooms")

    # Opening and closing nodes doesn't change the value, like scrolling a disabled
    # `st.data_editor`.
    chat_rooms.get_by_role("button").click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")

    # Arrow keys act on the focused node: once closed, Chat Rooms is the last one.
    page.get_by_role("tree").press("End")
    page.get_by_role("tree").press("ArrowRight")

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")

    # So does the help tooltip, like disabled native widgets.
    component(page).get_by_role("button", name="Help for Tree").hover()

    expect(component(page).get_by_role("tooltip")).to_be_visible()


@pytest.mark.app("disabled_style.py")
def test_that_disabled_trees_look_like_disabled_native_widgets(page: Page, open_app):
    open_app()
    native_option = page.get_by_text("Option", exact=True)
    native_label = page.get_by_test_id("stRadio").get_by_test_id("stWidgetLabel")

    for label in ("Select", "Checkbox"):
        ours_label = component(page).locator("label", has_text=label)

        assert style(ours_label, ["color"]) == style(native_label, ["color"])

    for name in ("checked", "unchecked"):
        node = row(page, name).nth(0)
        text = node.get_by_text(name, exact=True)

        assert style(text, TEXT_STYLE) == style(native_option, TEXT_STYLE)

        # No hover highlight, like disabled native options.
        text.hover()

        expect(node.locator("div").first).to_have_css(
            "background-color", "rgba(0, 0, 0, 0)"
        )

    for name in ("checked", "unchecked"):
        native_box = (
            page.get_by_test_id("stCheckbox")
            .filter(has=page.get_by_text(f"Native {name}", exact=True))
            .locator("label span")
            .first
        )

        assert style(checkbox(page, name), CHECKBOX_STYLE) == style(
            native_box, CHECKBOX_STYLE
        )
