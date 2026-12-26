import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

data = [{"id": "a"}]

for visibility in ("visible", "hidden", "collapsed"):
    native, select, checkbox = st.columns(3)

    native.text_input(f"Native {visibility}", label_visibility=visibility)

    with select:
        tree_select(f"Select {visibility}", data, label_visibility=visibility)

    with checkbox:
        tree_checkbox(f"Checkbox {visibility}", data, label_visibility=visibility)
