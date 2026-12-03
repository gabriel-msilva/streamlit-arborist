import pytest
from helpers import component
from playwright.sync_api import Page, expect

STYLE_PROPERTIES = [
    "font-size",
    "font-weight",
    "line-height",
    "color",
    "margin-bottom",
    "min-height",
]


GENERIC_APPS = [
    pytest.param(marks=pytest.mark.app(app), id=app)
    for app in ("tree_select.py", "tree_checkbox.py")
]


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_label_names_tree(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}])

    expect(component(page).get_by_text("Files", exact=True)).to_be_visible()
    expect(page.get_by_role("tree", name="Files")).to_be_visible()


@pytest.mark.app("label_style.py")
@pytest.mark.parametrize("label", ["Select", "Checkbox"])
def test_that_label_looks_like_native_labels(page: Page, open_app, label: str):
    open_app()

    def style(locator):
        return locator.evaluate(
            "(e, props) => Object.fromEntries("
            "props.map(p => [p, getComputedStyle(e).getPropertyValue(p)]))",
            STYLE_PROPERTIES,
        )

    native = page.get_by_test_id("stWidgetLabel").filter(has_text="Native")
    ours = component(page).locator("label", has_text=label)

    expect(ours).to_be_visible()
    assert style(ours) == style(native)


@pytest.mark.app("label_visibility.py")
@pytest.mark.parametrize("widget", ["Select", "Checkbox"])
@pytest.mark.parametrize("visibility", ["visible", "hidden", "collapsed"])
def test_that_label_visibility_aligns_like_native_widgets(
    page: Page, open_app, widget: str, visibility: str
):
    open_app()
    native = page.get_by_test_id("stTextInput").filter(
        has=page.get_by_role("textbox", name=f"Native {visibility}")
    )
    native_input = native.get_by_test_id("stTextInputRootElement")
    tree = page.get_by_role("tree", name=f"{widget} {visibility}")
    label = component(page).get_by_text(f"{widget} {visibility}", exact=True)

    # The tree is named for screen readers whether or not the label shows.
    expect(tree).to_be_visible()

    if visibility == "visible":
        expect(label).to_be_visible()
    else:
        expect(label).to_be_hidden()

    # The tree starts where the native widget's input does, side by side in columns.
    native_box, tree_box = native_input.bounding_box(), tree.bounding_box()
    assert native_box is not None and tree_box is not None
    assert abs(tree_box["y"] - native_box["y"]) <= 1
