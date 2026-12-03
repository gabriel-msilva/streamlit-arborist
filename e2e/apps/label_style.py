import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

data = [{"id": "a"}]

st.text_input("Native", help="Some help")
tree_select("Select", data, help="Some help")
tree_checkbox("Checkbox", data, help="Some help")
