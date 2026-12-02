import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

data = [{"id": "a"}]

st.text_input("Native")
tree_select("Select", data)
tree_checkbox("Checkbox", data)
