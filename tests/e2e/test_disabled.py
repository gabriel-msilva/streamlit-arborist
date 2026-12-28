import pytest
from helpers import (
    checkbox,
    checkmark,
    chevron,
    component,
    expect_value,
    native_checkmark,
    native_look,
    row,
    style,
)
from playwright.sync_api import Page, expect

DATA = [
    {"id": "1", "name": "Unread"},
    {"id": "2", "name": "Threads"},
    {"id": "3", "name": "Chat Rooms", "children": [{"id": "c1", "name": "General"}]},
]

TEXT_STYLE = ["color", "cursor"]
CHECKBOX_STYLE = ["background-color", "border-color", "border-width", "cursor"]

# The nodes of the disabled trees and of the locked nodes in `disabled_style.py`
DISABLED_NAMES = ["checked", "unchecked", "locked checked", "locked unchecked"]


# Waits for a rerun to disable or enable a node, before clicking it.
def expect_row_disabled(page: Page, label: str, disabled: bool = True):
    node = row(page, label).locator(":scope > div")
    if disabled:
        expect(node).to_have_css("cursor", "not-allowed")
    else:
        expect(node).not_to_have_css("cursor", "not-allowed")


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
    open_app(data=DATA, default="1", disabled=True, height=300)
    tree = page.get_by_role("tree")
    tree_box = tree.bounding_box()
    last_row = row(page, "General").bounding_box()
    assert tree_box is not None and last_row is not None

    below_rows = last_row["y"] + last_row["height"] + 10 - tree_box["y"]
    assert below_rows < tree_box["height"]
    tree.click(position={"x": 10, "y": below_rows})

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
    chevron(page, "Chat Rooms").click()

    expect(chat_rooms).to_have_attribute("aria-expanded", "false")

    # Arrow keys act on the focused node: once closed, Chat Rooms is the last one.
    page.get_by_role("tree").press("End")
    page.get_by_role("tree").press("ArrowRight")

    expect(chat_rooms).to_have_attribute("aria-expanded", "true")

    # So does the help tooltip, like disabled native widgets.
    component(page).get_by_role("button", name="Help for Tree").hover()

    expect(component(page).get_by_role("tooltip")).to_be_visible()


@native_look
@pytest.mark.parametrize(
    (),
    [
        pytest.param(marks=pytest.mark.app("disabled_style.py", theme=theme), id=theme)
        for theme in ("light", "dark")
    ],
)
def test_that_disabled_trees_and_nodes_look_like_disabled_native_widgets(
    page: Page, open_app
):
    open_app()
    native_option = page.get_by_text("Option", exact=True)
    native_label = page.get_by_test_id("stRadio").get_by_test_id("stWidgetLabel")

    for label in ("Select", "Checkbox"):
        ours_label = component(page).locator("label", has_text=label)

        assert style(ours_label, ["color"]) == style(native_label, ["color"])

    for name in DISABLED_NAMES:
        text = row(page, name).nth(0).get_by_text(name, exact=True)

        assert style(text, TEXT_STYLE) == style(native_option, TEXT_STYLE)

    for name in DISABLED_NAMES:
        native_name = name.removeprefix("locked ")
        native_box = (
            page.get_by_test_id("stCheckbox")
            .filter(has=page.get_by_text(f"Native {native_name}", exact=True))
            .locator("label span")
            .first
        )

        assert style(checkbox(page, name), CHECKBOX_STYLE) == style(
            native_box, CHECKBOX_STYLE
        )
        assert checkmark(page, name) == native_checkmark(native_box)


@pytest.mark.app("disabled_style.py")
def test_that_disabled_nodes_have_no_hover_highlight(page: Page, open_app):
    # Like disabled native options.
    open_app()

    for name in DISABLED_NAMES:
        node = row(page, name).nth(0)

        node.get_by_text(name, exact=True).hover()

        expect(node.locator("div").first).to_have_css(
            "background-color", "rgba(0, 0, 0, 0)"
        )


# Nodes that the user can't select or check, with `disable_select="locked"`
NODES = [
    {"id": "free", "name": "Free"},
    {"id": "locked", "name": "Locked file", "locked": True},
    {
        "id": "parent",
        "name": "Parent",
        "children": [
            {
                "id": "locked folder",
                "name": "Locked folder",
                "locked": True,
                "children": [{"id": "inside", "name": "Inside"}],
            },
            {"id": "other", "name": "Other"},
        ],
    },
]


@pytest.mark.app("tree_select.py")
def test_that_disabled_node_cant_be_selected(page: Page, open_app):
    open_app(data=NODES, disable_select="locked")

    row(page, "Locked file").click()

    expect(row(page, "Locked file")).to_have_attribute("aria-selected", "false")
    expect_value(page, None)


@pytest.mark.app("tree_select.py")
def test_that_space_doesnt_select_disabled_node(page: Page, open_app):
    open_app(data=NODES, selection_mode="multi-node", disable_select="locked")

    row(page, "Free").click()
    page.keyboard.press("ArrowDown")
    page.keyboard.press(" ")
    row(page, "Other").click(modifiers=["ControlOrMeta"])

    # The click's rerun shows that Space didn't add the disabled node.
    expect(row(page, "Locked file")).to_have_attribute("aria-selected", "false")
    expect_value(page, ["free", "other"])


@pytest.mark.app("tree_select.py")
def test_that_select_all_skips_disabled_nodes(page: Page, open_app):
    open_app(data=NODES, selection_mode="multi-node", disable_select="locked")

    row(page, "Free").click()
    page.get_by_role("tree").press("ControlOrMeta+a")

    # Unlike in `tree_checkbox`, the children of a disabled node can be selected.
    expect_value(page, ["free", "parent", "inside", "other"])


@pytest.mark.app("tree_select_disabled_node.py")
def test_that_ctrl_click_keeps_selected_node_that_became_disabled(page: Page, open_app):
    # `default` can't include a disabled node, but the user's selection can.
    open_app()
    row(page, "Selected").click()
    expect_value(page, ["selected"])

    page.get_by_text("Disable selected node").click()
    expect_row_disabled(page, "Selected")
    row(page, "Selected").click(modifiers=["ControlOrMeta"])

    expect(row(page, "Selected")).to_have_attribute("aria-selected", "true")
    expect_value(page, ["selected"])

    # Like a checked but disabled radio button, selecting another node replaces it.
    row(page, "Other").click()

    expect_value(page, ["other"])


@pytest.mark.app("tree_select_disabled_node.py")
def test_that_tree_select_disabled_on_rerun_ignores_clicks_until_enabled(
    page: Page, open_app
):
    open_app()

    page.get_by_text("Disable tree").click()
    expect_row_disabled(page, "Other")
    row(page, "Other").click()
    page.get_by_text("Disable tree").click()
    expect_row_disabled(page, "Other", disabled=False)
    row(page, "Selected").click(modifiers=["ControlOrMeta"])

    # "Other" wasn't selected while the tree was disabled.
    expect_value(page, ["selected"])

    row(page, "Other").click(modifiers=["ControlOrMeta"])

    expect_value(page, ["selected", "other"])


@pytest.mark.app("tree_select_disabled_node.py")
def test_that_node_disabled_on_rerun_ignores_clicks_until_enabled(page: Page, open_app):
    open_app()

    page.get_by_text("Lock other").click()
    expect_row_disabled(page, "Other")
    row(page, "Other").click()
    page.get_by_text("Lock other").click()
    expect_row_disabled(page, "Other", disabled=False)
    row(page, "Selected").click(modifiers=["ControlOrMeta"])

    # "Other" wasn't selected while it was disabled.
    expect_value(page, ["selected"])

    row(page, "Other").click(modifiers=["ControlOrMeta"])

    expect_value(page, ["selected", "other"])


@pytest.mark.app("tree_checkbox.py")
def test_that_disabled_node_cant_be_checked(page: Page, open_app):
    open_app(data=NODES, disable_select="locked")

    expect(checkbox(page, "locked")).to_be_disabled()

    row(page, "Locked file").click()
    page.get_by_role("tree").press(" ")

    expect(checkbox(page, "locked")).not_to_be_checked()
    expect_value(page, [])


@pytest.mark.app("tree_checkbox.py")
def test_that_checking_parent_skips_disabled_subtree(page: Page, open_app):
    # Like react-checkbox-tree, the children of a disabled node are disabled too.
    open_app(data=NODES, disable_select="locked")

    expect(checkbox(page, "inside")).to_be_disabled()

    checkbox(page, "parent").click()

    expect(checkbox(page, "other")).to_be_checked()
    expect(checkbox(page, "locked folder")).not_to_be_checked()
    expect(checkbox(page, "inside")).not_to_be_checked()
    expect(checkbox(page, "parent")).to_have_js_property("indeterminate", True)
    expect_value(page, ["other"])


@pytest.mark.app("tree_checkbox.py")
@pytest.mark.parametrize(
    "data, node_id",
    [
        pytest.param(NODES, "parent", id="parent"),
        pytest.param(
            [{"id": "top", "name": "Top", "children": [NODES[2]]}],
            "top",
            id="grandparent",
        ),
    ],
)
def test_that_clicking_parent_again_unchecks_enabled_descendants(
    page: Page, open_app, data: list[dict], node_id: str
):
    # The disabled subtree keeps the parent indeterminate.
    open_app(data=data, disable_select="locked")

    checkbox(page, node_id).click()

    expect_value(page, ["other"])

    checkbox(page, node_id).click()

    expect(checkbox(page, "other")).not_to_be_checked()
    expect(checkbox(page, node_id)).to_have_js_property("indeterminate", False)
    expect_value(page, [])


@pytest.mark.app("tree_checkbox.py")
def test_that_parent_of_disabled_children_stays_indeterminate_when_clicked(
    page: Page, open_app
):
    open_app(
        data=[
            {
                "id": "parent",
                "name": "Parent",
                "children": [
                    {"id": "a", "name": "A", "locked": True},
                    {"id": "b", "name": "B", "locked": True},
                ],
            }
        ],
        default=["a"],
        disable_select="locked",
    )

    checkbox(page, "parent").click()

    expect(checkbox(page, "parent")).to_have_js_property("indeterminate", True)
    expect(checkbox(page, "parent")).not_to_be_checked()
    expect_value(page, ["a"])


@pytest.mark.app("tree_checkbox.py")
def test_that_unchecking_parent_keeps_disabled_subtree_checked(page: Page, open_app):
    open_app(data=NODES, default=["parent"], disable_select="locked")

    checkbox(page, "parent").click()

    expect(checkbox(page, "other")).not_to_be_checked()
    expect(checkbox(page, "locked folder")).to_be_checked()
    expect(checkbox(page, "inside")).to_be_checked()
    expect_value(page, ["locked folder", "inside"])


@pytest.mark.app("tree_checkbox.py")
def test_that_default_checks_disabled_node(page: Page, open_app):
    # Like a checked but disabled checkbox, the user can't remove it.
    open_app(data=NODES, default=["locked"], disable_select="locked")

    expect(checkbox(page, "locked")).to_be_checked()
    expect_value(page, ["locked"])


@pytest.mark.app("tree_checkbox.py")
def test_that_children_of_disabled_node_can_be_checked_without_cascade(
    page: Page, open_app
):
    open_app(data=NODES, cascade=False, disable_select="locked")

    checkbox(page, "inside").click()

    expect(checkbox(page, "inside")).to_be_checked()
    expect_value(page, ["inside"])
