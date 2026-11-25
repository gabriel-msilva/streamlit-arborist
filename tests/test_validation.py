import pytest

from streamlit_arborist import tree_checkbox, tree_view
from streamlit_arborist._validation import validate_data


def validate(data: list[dict]):
    validate_data(data, id_accessor="id", children_accessor="children")


def test_that_accepts_valid_tree():
    validate([{"id": "1"}, {"id": "2", "children": [{"id": "2.1", "children": []}]}])


def test_that_accepts_tuple_children():
    validate([{"id": "1", "children": ({"id": "1.1"},)}])


def test_that_raises_on_missing_id():
    with pytest.raises(ValueError, match="has no 'id' key"):
        validate([{"name": "No ID"}])


def test_that_raises_on_empty_id():
    with pytest.raises(ValueError, match="has an empty 'id'"):
        validate([{"id": ""}])


@pytest.mark.parametrize(
    "data",
    [
        [{"id": "1"}, {"id": "1"}],
        [{"id": "1", "children": [{"id": "1"}]}],
    ],
)
def test_that_raises_on_duplicate_id(data: list[dict]):
    with pytest.raises(ValueError, match="Duplicate node ID '1'"):
        validate(data)


@pytest.mark.parametrize(
    "node_id, type_name",
    [(None, "NoneType"), (0, "int"), (1, "int"), (1.5, "float"), (True, "bool")],
)
def test_that_raises_on_non_string_id(node_id, type_name: str):
    with pytest.raises(TypeError, match=f"must be a string, not {type_name}"):
        validate([{"id": node_id}])


def test_that_raises_on_invalid_children():
    with pytest.raises(TypeError, match="must be a list or tuple"):
        validate([{"id": "1", "children": "2"}])


def test_that_uses_accessors():
    data = [{"key": "A", "contents": [{"key": "A"}]}]

    with pytest.raises(ValueError, match="Duplicate node ID 'A'"):
        validate_data(data, id_accessor="key", children_accessor="contents")


@pytest.mark.parametrize("component", [tree_view, tree_checkbox])
def test_that_components_validate_data(component):
    with pytest.raises(ValueError, match="Duplicate node ID"):
        component([{"id": "1"}, {"id": "1"}])
