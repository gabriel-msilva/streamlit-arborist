import json

import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

st.session_state.setdefault("runs", 0)
st.session_state.runs += 1

# The tree to render, from `open_app(tree=...)`.
tree = json.loads(st.query_params.get("kwargs", "{}"))["tree"]

chats = [{"id": "general", "name": "General"}, {"id": "random", "name": "Random"}]
people = [{"id": "alice", "name": "Alice"}]
if st.toggle("More people"):
    people.append({"id": "bob", "name": "Bob"})
if st.toggle("Move General"):
    people.append(chats.pop(0))

data = [
    {"id": "chats", "name": "Chats", "children": chats},
    {"id": "people", "name": "People", "children": people},
]


def assign_item(selection: list[str]):
    st.session_state.tree["selection"] = selection


def assign_dict(selection: list[str]):
    st.session_state.tree = {"selection": selection}


st.button("Pick General", on_click=assign_item, args=(["general"],))
st.button("Pick Alice", on_click=assign_dict, args=(["alice"],))
st.button("Clear", on_click=assign_item, args=([],))

# Like an app that rejects the user's changes.
on_change = assign_item if st.toggle("Reject changes") else None

if tree == "tree_select":
    value = tree_select(
        "Tree",
        data,
        selection_mode="multi-leaf",
        key="tree",
        on_change=on_change,
        args=([],),
    )
else:
    value = tree_checkbox("Tree", data, key="tree", on_change=on_change, args=([],))

st.caption(f"Value: {value!r}")
st.caption(f"Runs: {st.session_state.runs}")
