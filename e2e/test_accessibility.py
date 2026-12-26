import pytest
from helpers import GENERIC_APPS, component
from playwright.sync_api import Page, expect

DATA = [{"id": "f", "name": "Folder", "children": [{"id": "l", "name": "Leaf"}]}]

MATERIAL_ICONS = {
    "open": ":material/folder_open:",
    "closed": ":material/folder:",
    "leaf": ":material/description:",
}
EMOJI_ICONS = {"open": "📂", "closed": "📁", "leaf": "📄"}


@pytest.mark.parametrize((), GENERIC_APPS)
@pytest.mark.parametrize(
    "icons",
    [
        pytest.param(MATERIAL_ICONS, id="material"),
        pytest.param(EMOJI_ICONS, id="emoji"),
    ],
)
def test_that_rows_are_named_by_their_label(page: Page, open_app, icons: dict):
    # Screen readers would read Material icons by name. The rows say whether they're open, so
    # the chevron is only for the mouse.
    open_app(data=DATA, icons=icons)
    tree = component(page)

    expect(tree.get_by_role("treeitem", name="Folder", exact=True)).to_be_visible()
    expect(tree.get_by_role("treeitem", name="Leaf", exact=True)).to_be_visible()
