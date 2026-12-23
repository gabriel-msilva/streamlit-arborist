from collections.abc import Callable, Iterator
from functools import partial
from unittest import mock

import pytest

from streamlit_arborist import tree_checkbox, tree_select, tree_view

DATA = [{"id": "1", "children": [{"id": "1.1"}, {"id": "1.2"}]}]

TREES = [
    pytest.param(tree_view, id="tree_view"),
    pytest.param(partial(tree_select, "Tree"), id="tree_select"),
    pytest.param(partial(tree_checkbox, "Tree"), id="tree_checkbox"),
]

WIDGETS = TREES[1:]

# Arguments that change how the tree looks, but not which tree it is.
DISPLAY_ARGS = [
    {"icons": {"leaf": "📄"}},
    {"row_height": 30},
    {"width": 300},
    {"height": "stretch"},
    {"indent": 10},
    {"overscan_count": 5},
    {"padding_top": 1},
    {"padding_bottom": 1},
    {"padding": 1},
    {"open_by_default": False},
    {"initial_open_state": {"1": False}},
    {"search_term": "1.1"},
]

# Arguments of the widgets that don't change which widget it is, like for native widgets.
WIDGET_DISPLAY_ARGS = [
    {"label_visibility": "collapsed"},
    {"disabled": True},
    {"on_change": print},
    {"args": ("a",)},
    {"kwargs": {"a": 1}},
]

# Arguments that change which widget it is, so its state starts over.
WIDGET_IDENTITY_ARGS = [
    {"help": "Pick one"},
    {"disable_select": True},
]


@pytest.fixture
def mount() -> Iterator[mock.MagicMock]:
    with mock.patch("streamlit_arborist._get_component") as get_component:
        get_component.return_value.return_value = {}
        yield get_component.return_value


def key(mount: mock.MagicMock, tree: Callable, *args, **kwargs) -> str:
    tree(*args, **kwargs)
    return mount.call_args.kwargs["key"]


@pytest.mark.parametrize("tree", TREES)
def test_that_keyless_tree_gets_same_key_for_same_tree(mount, tree):
    first = key(mount, tree, DATA)

    assert isinstance(first, str)
    assert key(mount, tree, DATA) == first


@pytest.mark.parametrize("tree", TREES)
def test_that_key_is_kept(mount, tree):
    assert key(mount, tree, DATA, key="mine") == "mine"


@pytest.mark.parametrize("tree", TREES)
@pytest.mark.parametrize("kwargs", DISPLAY_ARGS)
def test_that_display_arguments_keep_key(mount, tree, kwargs):
    assert key(mount, tree, DATA, **kwargs) == key(mount, tree, DATA)


@pytest.mark.parametrize("tree", WIDGETS)
@pytest.mark.parametrize("kwargs", WIDGET_DISPLAY_ARGS)
def test_that_widget_display_arguments_keep_key(mount, tree, kwargs):
    assert key(mount, tree, DATA, **kwargs) == key(mount, tree, DATA)


@pytest.mark.parametrize("tree", TREES)
def test_that_data_changes_key(mount, tree):
    changed = [{"id": "1", "children": [{"id": "1.1"}]}]

    assert key(mount, tree, changed) != key(mount, tree, DATA)


@pytest.mark.parametrize("tree", TREES)
def test_that_accessors_change_key(mount, tree):
    data = [{"id": "1", "key": "a", "children": [{"id": "1.1", "key": "b"}]}]

    assert key(mount, tree, data, id_accessor="key") != key(mount, tree, data)


@pytest.mark.parametrize("tree", WIDGETS)
@pytest.mark.parametrize("kwargs", WIDGET_IDENTITY_ARGS)
def test_that_widget_identity_arguments_change_key(mount, tree, kwargs):
    assert key(mount, tree, DATA, **kwargs) != key(mount, tree, DATA)


@pytest.mark.parametrize("tree", WIDGETS)
def test_that_label_changes_key(mount, tree):
    assert key(mount, tree.func, "Other", DATA) != key(mount, tree, DATA)


def test_that_tree_select_default_changes_key(mount):
    assert key(mount, tree_select, "Tree", DATA, default="1.1") != key(
        mount, tree_select, "Tree", DATA
    )


def test_that_tree_checkbox_default_changes_key(mount):
    assert key(mount, tree_checkbox, "Tree", DATA, default=["1.1"]) != key(
        mount, tree_checkbox, "Tree", DATA
    )


def test_that_selection_mode_changes_key(mount):
    assert key(mount, tree_select, "Tree", DATA, selection_mode="multi-leaf") != key(
        mount, tree_select, "Tree", DATA
    )


def test_that_cascade_changes_key(mount):
    assert key(mount, tree_checkbox, "Tree", DATA, cascade=False) != key(
        mount, tree_checkbox, "Tree", DATA
    )


def test_that_trees_of_each_kind_get_different_keys(mount):
    keys = {
        key(mount, tree_view, DATA),
        key(mount, tree_select, "Tree", DATA, selection_mode="multi-node"),
        key(mount, tree_checkbox, "Tree", DATA),
    }

    assert len(keys) == 3


@pytest.mark.parametrize(
    "tree",
    [
        pytest.param(
            partial(tree_select, "Tree", selection_mode="multi-leaf"), id="tree_select"
        ),
        pytest.param(partial(tree_checkbox, "Tree"), id="tree_checkbox"),
    ],
)
def test_that_default_order_keeps_key(mount, tree):
    assert key(mount, tree, DATA, default=["1.2", "1.1"]) == key(
        mount, tree, DATA, default=["1.1", "1.2"]
    )
