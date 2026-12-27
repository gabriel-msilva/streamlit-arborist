from functools import partial
from unittest import mock

import pytest
from streamlit.errors import (
    StreamlitAPIException,
    StreamlitInvalidHeightError,
    StreamlitInvalidWidthError,
)

from streamlit_arborist import tree_checkbox, tree_select, tree_view
from streamlit_arborist._validation import index_nodes

# Each function, with a label for the widgets.
TREES = [
    pytest.param(tree_view, id="tree_view"),
    pytest.param(partial(tree_select, "Tree"), id="tree_select"),
    pytest.param(partial(tree_checkbox, "Tree"), id="tree_checkbox"),
]


def index(data: list[dict]) -> dict[str, dict]:
    return index_nodes(data, id_accessor="id", children_accessor="children")


def test_that_indexes_nested_nodes_by_id():
    child = {"id": "child"}
    parent = {"id": "parent", "children": [child]}

    assert index([parent]) == {"parent": parent, "child": child}


def test_that_accepts_tuple_children():
    index([{"id": "1", "children": ({"id": "1.1"},)}])


def test_that_raises_on_missing_id():
    with pytest.raises(ValueError, match="has no 'id' key"):
        index([{"name": "No ID"}])


def test_that_raises_on_empty_id():
    with pytest.raises(ValueError, match="has an empty 'id'"):
        index([{"id": ""}])


@pytest.mark.parametrize(
    "data",
    [
        [{"id": "1"}, {"id": "1"}],
        [{"id": "1", "children": [{"id": "1"}]}],
    ],
)
def test_that_raises_on_duplicate_id(data):
    with pytest.raises(ValueError, match="Duplicate node ID '1'"):
        index(data)


@pytest.mark.parametrize("node_id", [None, 0, 1, 1.5, True])
def test_that_raises_on_non_string_id(node_id):
    with pytest.raises(TypeError, match="must be a string"):
        index([{"id": node_id}])


def test_that_raises_on_invalid_children():
    with pytest.raises(TypeError, match="must be a list or tuple"):
        index([{"id": "1", "children": "2"}])


def test_that_uses_accessors():
    with pytest.raises(ValueError, match="Duplicate node ID 'A'"):
        index_nodes(
            [{"key": "A", "contents": [{"key": "A"}]}],
            id_accessor="key",
            children_accessor="contents",
        )


@pytest.mark.parametrize("tree", TREES)
def test_that_trees_validate_data(tree):
    with pytest.raises(ValueError, match="Duplicate node ID"):
        tree([{"id": "1"}, {"id": "1"}])


@pytest.mark.parametrize("children", [[{"id": "child"}], []])
def test_that_tree_select_raises_on_internal_default(children: list[dict]):
    data = [{"id": "parent", "children": children}]

    with pytest.raises(ValueError, match="'parent' is an internal node.*single-node"):
        tree_select("Tree", data, default="parent")


def test_that_tree_select_raises_on_invalid_selection_mode():
    with pytest.raises(ValueError, match="Invalid `selection_mode`: 'invalid-mode'"):
        tree_select("Tree", [{"id": "1"}], selection_mode="invalid-mode")  # ty: ignore[no-matching-overload]


@pytest.mark.parametrize(
    "disable_select", [True, "locked", lambda node: node["id"] == "1"]
)
def test_that_tree_select_raises_on_unselectable_default(disable_select):
    # The user couldn't select it.
    data = [{"id": "1", "locked": True}]

    with pytest.raises(ValueError, match="'1'.*`disable_select`"):
        tree_select("Tree", data, default="1", disable_select=disable_select)


def test_that_tree_select_raises_on_internal_default_in_multi_leaf_mode():
    data = [{"id": "parent", "children": [{"id": "child"}]}]

    with pytest.raises(ValueError, match="'parent' is an internal node.*multi-node"):
        tree_select(
            "Tree", data, selection_mode="multi-leaf", default=["child", "parent"]
        )


def test_that_tree_select_takes_one_id_as_default_in_multi_mode(mount):
    # Like `st.multiselect` and `st.pills`
    data = [{"id": "1"}, {"id": "2"}]

    assert tree_select("Tree", data, selection_mode="multi-node", default="1") == ["1"]


def test_that_tree_select_raises_on_list_default_in_single_mode():
    with pytest.raises(TypeError, match="one ID"):
        tree_select("Tree", [{"id": "1"}], selection_mode="single-node", default=["1"])  # ty: ignore[invalid-argument-type]


def test_that_tree_checkbox_raises_on_invalid_selection_mode():
    with pytest.raises(ValueError, match="Invalid `selection_mode`: 'single-leaf'"):
        tree_checkbox("Tree", [{"id": "1"}], selection_mode="single-leaf")  # ty: ignore[invalid-argument-type]


def test_that_tree_checkbox_takes_one_id_as_default(mount):
    assert tree_checkbox("Tree", [{"id": "1"}, {"id": "2"}], default="1") == ["1"]


def test_that_tree_checkbox_raises_on_internal_default_without_cascade_in_multi_leaf():
    data = [{"id": "parent", "children": [{"id": "child"}]}]

    with pytest.raises(ValueError, match="'parent' is an internal node"):
        tree_checkbox(
            "Tree", data, selection_mode="multi-leaf", cascade=False, default=["parent"]
        )


@pytest.mark.parametrize(
    "widget, default",
    [
        pytest.param(partial(tree_select, "Tree"), "unknown", id="tree_select"),
        pytest.param(
            partial(tree_select, "Tree", selection_mode="multi-leaf"),
            ["1", "unknown"],
            id="tree_select-multi",
        ),
        pytest.param(
            partial(tree_checkbox, "Tree"), ["1", "unknown"], id="tree_checkbox"
        ),
        pytest.param(
            partial(tree_checkbox, "Tree", cascade=False),
            ["1", "unknown"],
            id="tree_checkbox-no-cascade",
        ),
    ],
)
def test_that_widgets_raise_on_unknown_default(mount, widget, default):
    # Like `st.multiselect` and `st.pills`
    with pytest.raises(ValueError, match="Selection 'unknown' is not in `data`"):
        widget([{"id": "1"}], default=default)


@pytest.mark.parametrize("component", [tree_select, tree_checkbox])
def test_that_components_raise_on_invalid_label_visibility(component):
    # Streamlit raises it, and its wording changes between versions.
    with pytest.raises(StreamlitAPIException, match="label_visibility"):
        component("Tree", [{"id": "1"}], label_visibility="none")  # ty: ignore[invalid-argument-type]


@pytest.mark.parametrize("component", [tree_select, tree_checkbox])
def test_that_components_warn_on_empty_label(component):
    # Outside a Streamlit app, the component fails after validating its arguments.
    with (
        mock.patch("streamlit.elements.lib.policies._LOGGER") as logger,
        pytest.raises(StreamlitAPIException),
    ):
        component("", [{"id": "1"}])

    logger.warning.assert_called_once()
    assert "`label` got an empty value" in logger.warning.call_args.args[0]


@pytest.mark.parametrize("tree", TREES)
@pytest.mark.parametrize("width", ["auto", "content", 0])
def test_that_trees_raise_on_invalid_width(tree, width):
    with pytest.raises(StreamlitInvalidWidthError):
        tree([{"id": "1"}], width=width)


@pytest.mark.parametrize("tree", TREES)
@pytest.mark.parametrize("height", ["fill", 0])
def test_that_trees_raise_on_invalid_height(tree, height):
    with pytest.raises(StreamlitInvalidHeightError):
        tree([{"id": "1"}], height=height)


@pytest.mark.parametrize("tree", TREES)
@pytest.mark.parametrize("icon", ["spinner", "not an icon"])
def test_that_trees_raise_on_invalid_icon(mount, tree, icon: str):
    # Streamlit's icons also take "spinner", which the trees would show as text.
    with pytest.raises(StreamlitAPIException, match=f'"{icon}"'):
        tree([{"id": "1"}], icons={"leaf": icon})
