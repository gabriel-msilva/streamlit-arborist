import pytest
from helpers import GENERIC_APPS, component
from playwright.sync_api import Page, Route

DATA = [{"id": "f", "name": "Folder", "children": [{"id": "l", "name": "Leaf"}]}]


@pytest.mark.parametrize((), GENERIC_APPS)
def test_that_rows_dont_move_when_icon_font_loads(page: Page, open_app):
    # Streamlit loads its icon font when the first icon shows, so after the tree.
    held: list[Route] = []
    page.route("**/MaterialSymbols-Rounded*", lambda route: held.append(route))
    with page.expect_request("**/MaterialSymbols-Rounded*"):
        open_app(data=DATA, icons={"closed": ":material/folder:"})
    label = component(page).get_by_text("Folder", exact=True)
    before = label.bounding_box()

    for route in held:
        route.continue_()
    page.wait_for_function("document.fonts.check('1em \"Material Symbols Rounded\"')")

    assert label.bounding_box() == before
