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
    ours = component(page).get_by_text(label, exact=True)

    expect(ours).to_be_visible()
    assert style(ours) == style(native)
