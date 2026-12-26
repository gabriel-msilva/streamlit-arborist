import pandas as pd
import streamlit as st

from streamlit_arborist import tree_select

native, ours = st.columns(2)

with native, st.container(height=400, key="native"):
    st.dataframe(pd.DataFrame({"a": [1, 2, 3]}), height="stretch")

with ours, st.container(height=400, key="ours"):
    tree_select("Tree", [{"id": f"node {i}"} for i in range(3)], height="stretch")
