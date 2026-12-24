import streamlit as st
from common import get_data

st.set_page_config(page_title="streamlit-arborist", layout="wide")

# A page per tree, with its own options.
pages = [
    st.Page(
        "components/tree_view.py", title="tree_view", icon=":material/account_tree:"
    ),
    st.Page(
        "components/tree_select.py", title="tree_select", icon=":material/touch_app:"
    ),
    st.Page(
        "components/tree_checkbox.py",
        title="tree_checkbox",
        icon=":material/check_box:",
    ),
]

page = st.navigation(pages, position="top")

st.title("streamlit-arborist")

st.markdown(
    "Interactive trees for Streamlit, based on "
    "[react-arborist](https://github.com/brimdata/react-arborist). "
    "See all options in the [documentation](https://streamlit-arborist.readthedocs.io/)."
)

with st.expander("Sample data"):
    st.json(get_data())

page.run()
