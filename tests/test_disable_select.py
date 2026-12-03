from streamlit_arborist._disable_select import find_unselectable

DATA = [
    {"id": "leaf", "locked": True},
    {"id": "parent", "locked": 1, "children": [{"id": "child"}]},
    {"id": "other", "locked": False},
    {"id": "unset"},
]


def find(disable_select, include_descendants: bool = False) -> set[str]:
    return find_unselectable(
        DATA,
        disable_select,
        id_accessor="id",
        children_accessor="children",
        include_descendants=include_descendants,
    )


def test_that_true_disables_all_nodes():
    assert find(True) == {"leaf", "parent", "child", "other", "unset"}


def test_that_false_disables_no_nodes():
    assert find(False) == set()


def test_that_key_disables_nodes_with_a_truthy_value():
    assert find("locked") == {"leaf", "parent"}


def test_that_function_disables_nodes_it_returns_true_for():
    assert find(lambda node: node["id"] in ("child", "other")) == {"child", "other"}


def test_that_descendants_of_disabled_nodes_can_be_disabled_too():
    assert find("locked", include_descendants=True) == {"leaf", "parent", "child"}
