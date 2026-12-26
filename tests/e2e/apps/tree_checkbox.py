import json

import streamlit as st

from streamlit_arborist import tree_checkbox

st.session_state.setdefault("runs", 0)
st.session_state.runs += 1

kwargs = json.loads(st.query_params.get("kwargs", "{}"))

value = tree_checkbox(kwargs.pop("label", "Tree"), **kwargs)

st.caption(f"Value: {value!r}")
st.caption(f"Runs: {st.session_state.runs}")
