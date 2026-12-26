from streamlit_arborist import tree_checkbox
from streamlit_arborist._cascade import cascade_checked, find_indeterminate

DATA = [
    {"id": "leaf"},
    {
        "id": "parent",
        "children": [
            {"id": "child"},
            {
                "id": "inner",
                "children": [{"id": "grandchild 1"}, {"id": "grandchild 2"}],
            },
        ],
    },
    {"id": "empty", "children": []},
]


def cascade(checked: list[str]) -> set[str]:
    return cascade_checked(
        DATA, checked, id_accessor="id", children_accessor="children"
    )


def test_that_checks_leaf():
    assert cascade(["leaf"]) == {"leaf"}


def test_that_checks_descendants():
    assert cascade(["parent"]) == {
        "parent",
        "child",
        "inner",
        "grandchild 1",
        "grandchild 2",
    }


def test_that_checks_parent_when_all_children_are_checked():
    assert cascade(["grandchild 1", "grandchild 2"]) == {
        "inner",
        "grandchild 1",
        "grandchild 2",
    }


def test_that_checks_ancestors_when_all_descendants_are_checked():
    assert cascade(["child", "grandchild 1", "grandchild 2"]) == cascade(["parent"])


def test_that_doesnt_check_parent_when_some_children_are_unchecked():
    assert cascade(["grandchild 1"]) == {"grandchild 1"}


def test_that_checks_empty_internal_node_only_when_given():
    assert cascade([]) == set()
    assert cascade(["empty"]) == {"empty"}


def test_that_ignores_unknown_ids():
    assert cascade(["unknown"]) == set()


def indeterminate(checked: list[str]) -> set[str]:
    return find_indeterminate(
        DATA, cascade(checked), id_accessor="id", children_accessor="children"
    )


def test_that_partly_checked_ancestors_are_indeterminate():
    assert indeterminate(["grandchild 1"]) == {"inner", "parent"}


def test_that_checked_nodes_arent_indeterminate():
    assert indeterminate(["inner"]) == {"parent"}
    assert indeterminate(["parent"]) == set()


def test_that_nothing_is_indeterminate_without_checked_nodes():
    assert indeterminate([]) == set()
    assert indeterminate(["leaf"]) == set()


# A parent with internal nodes that have no leaves below them
WITH_EMPTY = [
    {
        "id": "parent",
        "children": [
            {"id": "leaf"},
            {"id": "empty", "children": []},
            {"id": "folder", "children": [{"id": "inner", "children": []}]},
        ],
    },
]


def cascade_leaves(checked: list[str]) -> set[str]:
    return cascade_checked(
        WITH_EMPTY,
        checked,
        id_accessor="id",
        children_accessor="children",
        leaves_only=True,
    )


def test_that_leaves_only_checks_parent_when_its_leaves_are_checked():
    # Checking the others would select no leaf.
    assert cascade_leaves(["leaf"]) == {"parent", "leaf"}


def test_that_leaves_only_never_checks_internal_nodes_without_leaves():
    assert cascade_leaves(["parent"]) == {"parent", "leaf"}
    assert cascade_leaves(["empty", "folder", "inner"]) == set()


def test_that_tree_checkbox_ignores_internal_nodes_without_leaves_in_multi_leaf(mount):
    tree_checkbox("Tree", WITH_EMPTY, selection_mode="multi-leaf", default=["leaf"])

    sent = mount.call_args.kwargs["data"]
    assert sent["checked"] == ["parent", "leaf"]
    assert sent["indeterminate"] == []


def test_that_tree_checkbox_checks_empty_internal_nodes_in_multi_node(mount):
    tree_checkbox("Tree", WITH_EMPTY, default=["leaf"])

    sent = mount.call_args.kwargs["data"]
    assert sent["checked"] == ["leaf"]
    assert sent["indeterminate"] == ["parent"]
