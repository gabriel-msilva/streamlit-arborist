import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

data = [{"id": "checked"}, {"id": "unchecked"}]

st.radio("Native radio", ["Option"], disabled=True)
st.checkbox("Native unchecked", value=False, disabled=True)
st.checkbox("Native checked", value=True, disabled=True)

tree_select("Select", data, disabled=True)
tree_checkbox("Checkbox", data, default=["checked"], disabled=True)

nodes = [
    {"id": "locked checked", "locked": True},
    {"id": "locked unchecked", "locked": True},
]
tree_select("Locked rows", nodes, disable_select="locked")
tree_checkbox(
    "Locked boxes", nodes, default=["locked checked"], disable_select="locked"
)
