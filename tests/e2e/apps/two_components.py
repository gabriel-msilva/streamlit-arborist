import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

data = [{"id": "a"}, {"id": "b"}]

select_value = tree_select("Tree", data, key="tree_select")
checkbox_value = tree_checkbox("Tree", data, key="tree_checkbox")

st.caption(f"Tree select value: {select_value!r}")
st.caption(f"Tree checkbox value: {checkbox_value!r}")
