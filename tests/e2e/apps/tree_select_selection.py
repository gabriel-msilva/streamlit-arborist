import streamlit as st

from streamlit_arborist import tree_select

rename_child = st.checkbox("Rename child")
change_default = st.checkbox("Change default")

data = [{"id": "parent", "children": [{"id": "child", "name": "Child"}]}]
if rename_child:
    data[0]["children"][0]["name"] = "Renamed child"

default = None if change_default else "child"
value = tree_select("Tree", data, default=default, key="tree_select")

# The value from the first run, before the frontend sends any state.
st.session_state.setdefault("first_value", value)

st.caption(f"First value: {st.session_state.first_value!r}")
st.caption(f"Value: {value!r}")
st.caption(f"State: {st.session_state.tree_select!r}")
