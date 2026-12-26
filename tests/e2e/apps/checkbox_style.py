import streamlit as st

from streamlit_arborist import tree_checkbox

st.checkbox("Native unchecked")
st.checkbox("Native checked", value=True)

data = [{"id": "checked", "name": "On"}, {"id": "unchecked", "name": "Off"}]
tree_checkbox("Tree", data, default=["checked"])
