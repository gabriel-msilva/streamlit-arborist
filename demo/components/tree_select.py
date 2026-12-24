from typing import Any

import streamlit as st
from common import call_code, get_data, node_ids, tree_options

from streamlit_arborist import tree_select

st.header("tree_select")

st.markdown(
    """
    Lets the user select one or several nodes, and returns their IDs.

    - Click a leaf node to select it.
    - Click an internal node, or its chevron, to open or close it.
    - Move with the arrow keys, and press Space to select a leaf node or open and close
      an internal node.
    """
)

col1, col2 = st.columns([1, 2], gap="large")

with col1.container(border=True, height="stretch"):
    options = tree_options()

    selection_mode = st.selectbox(
        "Selection mode",
        options=["single-leaf", "single-node", "multi-leaf", "multi-node"],
        help="""
        In the `-node` modes,
        click the chevron to open/close,
        click the row to select,
        or double-click the row to select and open/close.

        In the `multi-` modes,
        click to select a node,
        Ctrl-click (Cmd-click on macOS) to add/remove one,
        or Shift-click to select a range.
        """,
    )

    node_options = node_ids(get_data(), selection_mode.endswith("-node"))

    if selection_mode.startswith("multi-"):
        default = st.multiselect(
            "Default",
            options=node_options,
            help="The nodes to select when the tree first renders.",
        )
    else:
        default = st.selectbox(
            "Default",
            options=node_options,
            index=None,
            help="The node to select and scroll to when the tree first renders.",
        )

    disabled = st.checkbox(
        "Disabled", help="The value can't change, but nodes still open and close."
    )

kwargs: dict[str, Any] = {
    **options,
    "selection_mode": selection_mode,
    "default": default,
    "disabled": disabled,
}

with col2:
    st.code(call_code("tree_select", "Channel", **kwargs))

    widget_column, value_column = st.columns(2)

    with widget_column:
        value = tree_select("Channel", get_data(), **kwargs)

    with value_column:
        st.markdown("Returned value:")
        st.code(repr(value))
