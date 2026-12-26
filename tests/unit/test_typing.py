from typing import TYPE_CHECKING, Literal

from streamlit_arborist import tree_checkbox, tree_select, tree_view

if TYPE_CHECKING:
    from typing_extensions import assert_type

DATA = [{"id": "1"}]


# `ty` checks these return types in pre-commit.
# They aren't run, since the components need a running app.
def check_return_types(
    mode: Literal["single-leaf", "single-node", "multi-leaf", "multi-node"],
) -> None:
    assert_type(tree_view(DATA), None)

    assert_type(tree_select("Tree", DATA), str | None)
    assert_type(tree_select("Tree", DATA, selection_mode="single-leaf"), str | None)
    assert_type(tree_select("Tree", DATA, selection_mode="single-node"), str | None)
    assert_type(tree_select("Tree", DATA, selection_mode="multi-leaf"), list[str])
    assert_type(tree_select("Tree", DATA, selection_mode="multi-node"), list[str])
    assert_type(tree_select("Tree", DATA, selection_mode=mode), str | list[str] | None)

    assert_type(tree_checkbox("Tree", DATA), list[str])
