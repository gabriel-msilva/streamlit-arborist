import streamlit as st

from streamlit_arborist import tree_checkbox, tree_view

data = [{"id": "a"}, {"id": "b"}]

view_value = tree_view(data, key="tree_view")
checkbox_value = tree_checkbox(data, key="tree_checkbox")

st.caption(f"Tree view value: {view_value!r}")
st.caption(f"Tree checkbox value: {checkbox_value!r}")
