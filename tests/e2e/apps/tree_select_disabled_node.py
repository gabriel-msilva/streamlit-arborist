import streamlit as st

from streamlit_arborist import tree_select

disable_selected = st.checkbox("Disable selected node")
disable_tree = st.checkbox("Disable tree")
lock_other = st.checkbox("Lock other")

data: list[dict] = [
    {"id": "selected", "name": "Selected"},
    {"id": "other", "name": "Other"},
]
if disable_selected:
    data[0]["locked"] = True


# Locks "Other" without changing `data`.
def is_locked(node: dict) -> bool:
    return node.get("locked", False) or (lock_other and node["id"] == "other")


value = tree_select(
    "Tree",
    data,
    selection_mode="multi-node",
    disable_select=is_locked,
    disabled=disable_tree,
    key="tree_select",
)

st.caption(f"Value: {value!r}")
