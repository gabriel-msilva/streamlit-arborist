import json

import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select, tree_view

# The tree to render, from `open_app(tree=...)`.
tree = json.loads(st.query_params.get("kwargs", "{}"))["tree"]

search_term = st.text_input("Search")
icons = {"open": "📂", "closed": "📁", "leaf": "📄"} if st.toggle("Icons") else None

data = [
    {
        "id": "chats",
        "name": "Chats",
        "children": [{"id": "general", "name": "General"}],
    },
    {"id": "people", "name": "People", "children": [{"id": "alice", "name": "Alice"}]},
]

if tree == "tree_view":
    value = tree_view(data, icons=icons, search_term=search_term)
elif tree == "tree_select":
    value = tree_select("Tree", data, icons=icons, search_term=search_term)
else:
    value = tree_checkbox("Tree", data, icons=icons, search_term=search_term)

st.caption(f"Value: {value!r}")
