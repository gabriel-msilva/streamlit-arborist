import streamlit as st

from streamlit_arborist import tree_checkbox

st.set_page_config(layout="wide", initial_sidebar_state="expanded")

reruns = st.sidebar.slider("Rerun", 0, 10)
replace_data = st.sidebar.checkbox("Replace data")

data = [{"id": "data", "children": [{"id": "child"}]}]
if replace_data:
    data[0]["name"] = "Updated data"
    data[0]["children"].append({"id": "new"})

value = tree_checkbox("Tree", data, key="tree_checkbox")

st.caption(f"Value: {value!r}")
st.caption(f"Reruns: {reruns}")
