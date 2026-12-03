import streamlit as st

from streamlit_arborist import tree_select

disable_selected = st.checkbox("Disable selected node")

data: list[dict] = [
    {"id": "selected", "name": "Selected"},
    {"id": "other", "name": "Other"},
]
if disable_selected:
    data[0]["locked"] = True

value = tree_select(
    "Tree",
    data,
    selection_mode="multi-node",
    disable_select="locked",
    key="tree_select",
)

st.caption(f"Value: {value!r}")
