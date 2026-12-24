from collections.abc import Iterator
from unittest import mock

import pytest

from streamlit_arborist import tree_checkbox, tree_select

DATA = [{"id": "1", "children": [{"id": "1.1"}, {"id": "1.2"}]}, {"id": "2"}]


@pytest.fixture
def mount() -> Iterator[mock.MagicMock]:
    with mock.patch("streamlit_arborist._get_component") as get_component:
        # Outside a running app, the component returns no state.
        get_component.return_value.return_value = {}
        yield get_component.return_value


@pytest.fixture
def session_state() -> Iterator[dict]:
    state: dict = {}
    with mock.patch("streamlit.session_state", state):
        yield state


def sent(mount: mock.MagicMock) -> dict:
    return mount.call_args.kwargs["data"]


def test_that_tree_select_shows_assigned_selection(mount, session_state):
    session_state["tree"] = {"selection": ["1.2"]}

    assert tree_select("Tree", DATA, key="tree", default="2") == "1.2"
    assert sent(mount)["selection"] == ["1.2"]


def test_that_tree_select_starts_from_default_without_state(mount, session_state):
    assert tree_select("Tree", DATA, key="tree", default="2") == "2"
    assert sent(mount)["selection"] == ["2"]


def test_that_tree_select_puts_assigned_selection_in_tree_order(mount, session_state):
    session_state["tree"] = {"selection": ["2", "1.1"]}

    value = tree_select("Tree", DATA, key="tree", selection_mode="multi-leaf")

    assert value == ["1.1", "2"]


@pytest.mark.parametrize(
    "selection_mode, assigned, expected",
    [
        # IDs that aren't in `data`
        ("multi-leaf", ["1.1", "unknown"], ["1.1"]),
        # Internal nodes in the `-leaf` modes
        ("multi-leaf", ["1", "1.1"], ["1.1"]),
        # More than one node in the `single-` modes
        ("single-node", ["1", "2"], ["1"]),
    ],
)
def test_that_tree_select_drops_selection_that_mode_cannot_show(
    mount, session_state, selection_mode, assigned, expected
):
    session_state["tree"] = {"selection": assigned}

    tree_select("Tree", DATA, key="tree", selection_mode=selection_mode)

    assert sent(mount)["selection"] == expected


def test_that_tree_checkbox_cascades_assigned_selection(mount, session_state):
    session_state["tree"] = {"selection": ["1"]}

    assert tree_checkbox("Tree", DATA, key="tree") == ["1", "1.1", "1.2"]
    assert sent(mount)["checked"] == ["1", "1.1", "1.2"]


def test_that_tree_checkbox_sends_indeterminate_nodes_of_assigned_selection(
    mount, session_state
):
    session_state["tree"] = {"selection": ["1.1"]}

    assert tree_checkbox("Tree", DATA, key="tree", default=["2"]) == ["1.1"]
    assert sent(mount)["indeterminate"] == ["1"]


def test_that_tree_checkbox_drops_unknown_assigned_ids(mount, session_state):
    session_state["tree"] = {"selection": ["unknown", "2"]}

    assert tree_checkbox("Tree", DATA, key="tree") == ["2"]


def test_that_tree_checkbox_drops_internal_nodes_without_checkbox(mount, session_state):
    # Without cascading, internal nodes have no checkbox in `multi-leaf`.
    session_state["tree"] = {"selection": ["1", "1.1"]}

    value = tree_checkbox(
        "Tree", DATA, key="tree", selection_mode="multi-leaf", cascade=False
    )

    assert value == ["1.1"]
    assert sent(mount)["checked"] == ["1.1"]


@pytest.mark.parametrize("tree", [tree_select, tree_checkbox])
@pytest.mark.parametrize(
    "state", ["1.1", ["1.1"], {"selection": "1.1"}, {"selection": [1]}, {}]
)
def test_that_trees_raise_on_invalid_state(mount, session_state, tree, state):
    session_state["tree"] = state

    with pytest.raises(TypeError, match=r"st\.session_state\['tree'\]"):
        tree("Tree", DATA, key="tree")


def test_that_tree_checkbox_cascades_checked_parent_to_new_children(
    mount, session_state
):
    # The state from before `data` got the child "1.3".
    session_state["tree"] = {"selection": ["1", "1.1", "1.2"]}
    data = [{"id": "1", "children": [{"id": "1.1"}, {"id": "1.2"}, {"id": "1.3"}]}]

    assert tree_checkbox("Tree", data, key="tree") == ["1", "1.1", "1.2", "1.3"]


def test_that_tree_checkbox_leaves_new_children_unchecked_in_multi_leaf(
    mount, session_state
):
    session_state["tree"] = {"selection": ["1.1", "1.2"]}
    data = [{"id": "1", "children": [{"id": "1.1"}, {"id": "1.2"}, {"id": "1.3"}]}]

    value = tree_checkbox("Tree", data, key="tree", selection_mode="multi-leaf")

    assert value == ["1.1", "1.2"]
    assert sent(mount)["indeterminate"] == ["1"]
