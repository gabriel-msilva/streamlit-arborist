import json

import streamlit as st

from streamlit_arborist import tree_view

kwargs = json.loads(st.query_params.get("kwargs", "{}"))

value = tree_view(**kwargs)

st.caption(f"Value: {value!r}")
