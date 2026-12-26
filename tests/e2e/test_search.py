import pytest
from helpers import GENERIC_APPS, component, row
from playwright.sync_api import Page, expect

DATA = [
    {
        "id": "n1",
        "name": "Fruits",
        "children": [
            {"id": "n2", "name": "Apple", "color": "red"},
            {"id": "n3", "name": "Banana", "color": "yellow"},
        ],
    },
    {
        "id": "n4",
        "name": "Vegetables",
        "children": [{"id": "n5", "name": "Carrot", "color": "orange"}],
    },
    # Shows its ID as its label.
    {"id": "Nuts"},
]


@pytest.mark.parametrize((), GENERIC_APPS)
@pytest.mark.parametrize(
    ("search_term", "labels"),
    [
        # Not every node by its ID.
        ("n", ["Fruits", "Banana", "Nuts"]),
        # Not Apple by its color.
        ("R", ["Fruits", "Vegetables", "Carrot"]),
    ],
)
def test_that_search_term_matches_labels(page: Page, open_app, search_term, labels):
    open_app(data=DATA, search_term=search_term)

    expect(component(page).get_by_role("treeitem")).to_have_count(len(labels))
    for label in labels:
        expect(row(page, label)).to_be_visible()
