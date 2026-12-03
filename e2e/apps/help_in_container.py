import streamlit as st

from streamlit_arborist import tree_select

# A scrolling container clips what overflows it, like a tooltip above its first widget.
with st.container(height=150):
    tree_select("Tree", [{"id": "a"}], help="Some help")
