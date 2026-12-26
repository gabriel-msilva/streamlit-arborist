import pandas as pd
import streamlit as st

from streamlit_arborist import tree_select

st.table(pd.DataFrame())
tree_select("Tree", [])
