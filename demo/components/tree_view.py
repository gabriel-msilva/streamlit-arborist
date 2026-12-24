import streamlit as st
from common import call_code, get_data, tree_options

from streamlit_arborist import tree_view

st.header("tree_view")

st.markdown(
    """
    Displays a tree that the user can open and close, but not select from.
    Click an internal node, or its chevron, to open or close it.
    """
)

col1, col2 = st.columns([1, 2], gap="large")

with col1.container(border=True, height="stretch"):
    options = tree_options()

with col2:
    st.code(call_code("tree_view", **options))
    tree_view(get_data(), **options)
