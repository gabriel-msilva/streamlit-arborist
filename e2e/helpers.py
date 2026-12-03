from pathlib import Path

from playwright.sync_api import Locator, Page, expect

DEMO_APP = Path(__file__).parents[1] / "app" / "example.py"

# Test ID of the element hosting each component's shadow root.
COMPONENT_TEST_ID = "stBidiComponentIsolated"


def component(page: Page) -> Locator:
    return page.get_by_test_id(COMPONENT_TEST_ID)


def row(page: Page, label: str) -> Locator:
    return component(page).get_by_role("treeitem", name=label)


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
