import pytest
from helpers import component
from playwright.sync_api import Locator, Page, expect

ICON_STYLE = ["stroke", "stroke-width", "width", "height", "cursor"]
TOOLTIP_STYLE = [
    "color",
    "font-size",
    "font-weight",
    "line-height",
    "padding",
    "max-width",
]
TOOLTIP_BOX_STYLE = ["background-color", "border-radius"]

GENERIC_APPS = [
    pytest.param(marks=pytest.mark.app(app), id=app)
    for app in ("tree_select.py", "tree_checkbox.py")
]


def style(locator: Locator, properties: list[str]) -> dict[str, str]:
    return locator.evaluate(
        "(e, props) => Object.fromEntries("
        "props.map(p => [p, getComputedStyle(e).getPropertyValue(p)]))",
        properties,
    )


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_help_shows_tooltip_on_hover(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}], help="Pick a file")
    button = component(page).get_by_role("button", name="Help for Files")
    tooltip = component(page).get_by_role("tooltip")

    expect(tooltip).to_be_hidden()

    button.hover()

    expect(tooltip).to_have_text("Pick a file")
    expect(tooltip).to_be_visible()

    page.mouse.move(0, 0)

    expect(tooltip).to_be_hidden()


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_help_shows_tooltip_on_focus(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}], help="Pick a file")

    component(page).get_by_role("button", name="Help for Files").focus()

    expect(component(page).get_by_role("tooltip")).to_be_visible()


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_there_is_no_help_by_default(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}])

    expect(component(page).get_by_role("button", name="Help for Files")).to_have_count(
        0
    )


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_help_is_hidden_with_the_label(page: Page, open_app):
    # Like Streamlit, the help icon only shows with a visible label.
    open_app(
        label="Files", data=[{"id": "a"}], help="Pick a file", label_visibility="hidden"
    )

    expect(component(page).get_by_role("button", name="Help for Files")).to_be_hidden()


@pytest.mark.parametrize(
    (),
    [
        pytest.param(marks=pytest.mark.app("label_style.py", theme=theme), id=theme)
        for theme in ("light", "dark")
    ],
)
@pytest.mark.parametrize("label", ["Select", "Checkbox"])
def test_that_help_looks_like_native_help(page: Page, open_app, label: str):
    open_app()
    native = page.get_by_test_id("stTextInput")
    native_label = native.get_by_test_id("stWidgetLabel")
    native_icon = native.get_by_test_id("stTooltipIcon").locator("svg")
    ours_label = component(page).locator("label", has_text=label)
    ours_icon = (
        component(page).get_by_role("button", name=f"Help for {label}").locator("svg")
    )

    assert style(ours_icon, ICON_STYLE) == style(native_icon, ICON_STYLE)

    # The icon is at the right end of the label row.
    for label_locator, icon in ((native_label, native_icon), (ours_label, ours_icon)):
        label_box, icon_box = label_locator.bounding_box(), icon.bounding_box()
        assert label_box is not None and icon_box is not None
        assert (
            abs(
                (label_box["x"] + label_box["width"])
                - (icon_box["x"] + icon_box["width"])
            )
            <= 1
        )

    native_icon.hover()
    native_tooltip = page.get_by_test_id("stTooltipContent")
    expect(native_tooltip).to_be_visible()
    native_styles = style(native_tooltip, TOOLTIP_STYLE) | style(
        native_tooltip.locator(".."), TOOLTIP_BOX_STYLE
    )
    native_offset = _offset(native_tooltip, native_icon)

    ours_icon.hover()
    ours_tooltip = component(page).get_by_role("tooltip")
    expect(ours_tooltip).to_be_visible()

    assert style(ours_tooltip, TOOLTIP_STYLE + TOOLTIP_BOX_STYLE) == native_styles

    # Above the icon, with their right edges aligned.
    ours_offset = _offset(ours_tooltip, ours_icon)
    assert abs(ours_offset[0] - native_offset[0]) <= 1
    assert abs(ours_offset[1] - native_offset[1]) <= 2


def _offset(tooltip: Locator, icon: Locator) -> tuple[float, float]:
    """The tooltip's right edge and bottom, relative to the icon's right edge and top."""
    tooltip_box, icon_box = tooltip.bounding_box(), icon.bounding_box()
    assert tooltip_box is not None and icon_box is not None

    return (
        (tooltip_box["x"] + tooltip_box["width"]) - (icon_box["x"] + icon_box["width"]),
        icon_box["y"] - (tooltip_box["y"] + tooltip_box["height"]),
    )


@pytest.mark.app("help_in_container.py")
def test_that_tooltip_isnt_clipped_by_a_scrolling_container(page: Page, open_app):
    open_app()

    component(page).get_by_role("button", name="Help for Tree").hover()
    tooltip = component(page).get_by_role("tooltip")

    expect(tooltip).to_be_visible()

    # The topmost element at the tooltip's top edge is the tooltip itself.
    assert tooltip.evaluate(
        """e => {
            const box = e.getBoundingClientRect()
            const x = box.left + box.width / 2, y = box.top + 2
            let hit = document.elementFromPoint(x, y)
            while (hit && hit.shadowRoot) {
                const inner = hit.shadowRoot.elementFromPoint(x, y)
                if (!inner || inner === hit) break
                hit = inner
            }
            return e === hit || e.contains(hit)
        }"""
    )


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_escape_closes_tooltip(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}], help="Pick a file")
    tooltip = component(page).get_by_role("tooltip")

    component(page).get_by_role("button", name="Help for Files").hover()

    expect(tooltip).to_be_visible()

    page.keyboard.press("Escape")

    expect(tooltip).to_be_hidden()


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_tooltip_closes_after_a_delay(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}], help="Pick a file")
    button = component(page).get_by_role("button", name="Help for Files")
    tooltip = component(page).get_by_role("tooltip")

    # Like Streamlit, it opens 200 ms after the pointer enters and closes 300 ms after it
    # leaves. A fake clock makes these timers deterministic.
    # The fake clock keeps running until it's paused, so only `run_for` moves it.
    page.clock.install()
    page.clock.pause_at(page.evaluate("Date.now()") + 1000)
    button.hover()
    page.clock.run_for(200)

    expect(tooltip).to_be_visible()

    # Moving onto the tooltip keeps it open.
    tooltip.hover()
    page.clock.run_for(1000)

    expect(tooltip).to_be_visible()

    page.mouse.move(0, 0)
    page.clock.run_for(299)

    expect(tooltip).to_be_visible()

    page.clock.run_for(1)

    expect(tooltip).to_be_hidden()


@pytest.mark.browser_context_args(has_touch=True)
@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_tap_opens_tooltip(page: Page, open_app):
    open_app(label="Files", data=[{"id": "a"}], help="Pick a file")

    component(page).get_by_role("button", name="Help for Files").tap()

    expect(component(page).get_by_role("tooltip")).to_be_visible()
