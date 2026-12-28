from pathlib import Path

import pytest
import streamlit
from playwright.sync_api import Locator, Page, expect

DEMO_APP = Path(__file__).parents[2] / "demo" / "streamlit_app.py"

# Test ID of the element hosting each component's shadow root.
COMPONENT_TEST_ID = "stBidiComponentIsolated"

# The apps that pass the `kwargs` of `open_app()` to each component.
GENERIC_APPS = [
    pytest.param(marks=pytest.mark.app(app), id=app)
    for app in ("tree_view.py", "tree_select.py", "tree_checkbox.py")
]

# The generic apps of the widgets, which have a label.
WIDGET_APPS = GENERIC_APPS[1:]

# For tests that compare the trees with Streamlit's widgets.
# The trees look like the widgets of Streamlit 1.52, which newer versions restyle.
native_look = pytest.mark.skipif(
    tuple(int(part) for part in streamlit.__version__.split(".")[:2]) > (1, 52),
    reason="The trees look like the widgets of Streamlit 1.52",
)


def component(page: Page) -> Locator:
    return page.get_by_test_id(COMPONENT_TEST_ID)


def row(page: Page, label: str) -> Locator:
    return component(page).get_by_role("treeitem", name=label)


def chevron(page: Page, label: str) -> Locator:
    # Screen readers skip it, so find it by the Material icon that it shows as text.
    return row(page, label).get_by_text("chevron_forward", exact=True).locator("..")


def checkbox(page: Page, node_id: str) -> Locator:
    return component(page).locator(f'input[data-node-id="{node_id}"]')


def expect_value(page: Page, expected: object, label: str = "Value"):
    expect(page.get_by_text(f"{label}: {expected!r}", exact=True)).to_be_visible()


def style(locator: Locator, properties: list[str]) -> dict[str, str]:
    return locator.evaluate(
        "(e, props) => Object.fromEntries("
        "props.map(p => [p, getComputedStyle(e).getPropertyValue(p)]))",
        properties,
    )


def native_checkmark(box: Locator) -> dict | None:
    # BaseWeb draws the mark as a background image that fills the box inside its border.
    return box.evaluate(
        """e => {
            const image = decodeURIComponent(getComputedStyle(e).backgroundImage)
            const match = image.match(/<path d="([^"]+)" fill="([^"]+)"/)
            if (!match) return null
            const probe = document.createElement("span")
            probe.style.color = match[2]
            document.body.append(probe)
            const fill = getComputedStyle(probe).color
            probe.remove()
            const box = e.getBoundingClientRect()
            const border = parseFloat(getComputedStyle(e).borderTopWidth)
            return {d: match[1], fill, width: box.width - 2 * border}
        }"""
    )


def checkmark(page: Page, node_id: str) -> dict | None:
    return checkbox(page, node_id).evaluate(
        """e => {
            const path = e.parentElement.querySelector("svg path")
            if (!path) return null
            const width = path.ownerSVGElement.getBoundingClientRect().width
            return {d: path.getAttribute("d"), fill: getComputedStyle(path).fill, width}
        }"""
    )
