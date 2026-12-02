import streamlit as st

from streamlit_arborist import tree_checkbox

# Tree order differs from alphabetical order.
data = [{"id": "parent", "children": [{"id": "b"}, {"id": "a"}]}, {"id": "other"}]

value = tree_checkbox("Tree", data, default=["parent"], key="tree_checkbox")

# The value from the first run, before the frontend sends any state.
st.session_state.setdefault("first_value", value)

st.caption(f"First value: {st.session_state.first_value!r}")
st.caption(f"Value: {value!r}")
st.caption(f"State: {st.session_state.tree_checkbox!r}")
