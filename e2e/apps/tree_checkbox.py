import json

import streamlit as st

from streamlit_arborist import tree_checkbox

kwargs = json.loads(st.query_params.get("kwargs", "{}"))

value = tree_checkbox(**kwargs)

st.caption(f"Value: {value!r}")
