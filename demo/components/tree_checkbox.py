from typing import Any

import streamlit as st
from common import call_code, get_data, node_ids, tree_options

from streamlit_arborist import tree_checkbox

st.header("tree_checkbox")

st.markdown(
    """
    Shows a checkbox on each row, and returns the IDs of the checked nodes.
    By default, checking an internal node checks its children, and a node with only some of
    its children checked looks *indeterminate*.

    - Click the chevron of an internal node to open or close it.
    - Click a row, or its checkbox, to check or uncheck it.
    - Press Space on a focused row to check or uncheck it.
    """
)

col1, col2 = st.columns([1, 2], gap="large")

with col1.container(border=True, height="stretch"):
    options = tree_options()

    selection_mode = st.selectbox(
        "Selection mode",
        options=["multi-node", "multi-leaf"],
        help="Which checked nodes the tree returns: every node, or only leaves.",
    )

    cascade = st.checkbox(
        "Cascade", value=True, help="Checking a parent also checks its children."
    )

    default = st.multiselect(
        "Default",
        # Without cascading, internal nodes have no checkbox in `multi-leaf`.
        options=node_ids(get_data(), cascade or selection_mode == "multi-node"),
        help="The nodes to check when the tree first renders.",
    )

    disabled = st.checkbox(
        "Disabled", help="The value can't change, but nodes still open and close."
    )

kwargs: dict[str, Any] = {
    **options,
    "selection_mode": selection_mode,
    "cascade": cascade,
    "default": default,
    "disabled": disabled,
}

with col2:
    st.code(call_code("tree_checkbox", "Channels", **kwargs))

    widget_column, value_column = st.columns(2)

    with widget_column:
        value = tree_checkbox("Channels", get_data(), **kwargs)

    with value_column:
        st.markdown("Returned value:")
        st.code(repr(value))
