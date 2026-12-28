import pytest
from helpers import GENERIC_APPS, component
from playwright.sync_api import Page

DATA = [{"id": "f", "name": "Folder", "children": [{"id": "l", "name": "Leaf"}]}]


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_rows_dont_move_when_icon_font_loads(page: Page, open_app):
    open_app(data=DATA, icons={"closed": ":material/folder:"})
    page.wait_for_function("document.fonts.check('1em \"Material Symbols Rounded\"')")
    label = component(page).get_by_text("Folder", exact=True)
    loaded = label.bounding_box()

    # Until the font loads, browsers lay out each icon as its name in another font.
    component(page).evaluate(
        """host => {
            const style = document.createElement("style")
            style.textContent = ".material-symbols-rounded { font-family: serif !important }"
            host.shadowRoot.append(style)
        }"""
    )

    assert label.bounding_box() == loaded
