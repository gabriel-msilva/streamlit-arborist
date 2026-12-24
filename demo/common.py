from typing import Any

import streamlit as st


@st.cache_data
def get_data() -> list[dict]:
    return [
        {"id": "1", "name": "Unread"},
        {"id": "2", "name": "Threads"},
        {
            "id": "3",
            "name": "Chat Rooms",
            "children": [
                {"id": "c1", "name": "General"},
                {"id": "c2", "name": "Random"},
                {"id": "c3", "name": "Open Source Projects"},
            ],
        },
        {
            "id": "4",
            "name": "Direct Messages",
            "children": [
                {"id": "d1", "name": "Alice"},
                {"id": "d2", "name": "Bob"},
                {"id": "d3", "name": "Charlie"},
            ],
        },
    ]


def node_ids(data: list[dict], include_internal_nodes: bool = False) -> list[str]:
    ids = []

    for node in data:
        if "children" in node:
            if include_internal_nodes:
                ids.append(node["id"])

            ids.extend(node_ids(node["children"], include_internal_nodes))
        else:
            ids.append(node["id"])

    return ids


ICONS = {
    "None": None,
    "Emoji": {"open": "📂", "closed": "📁", "leaf": "📄"},
    "Material": {
        "open": ":material/folder_open:",
        "closed": ":material/folder:",
        "leaf": ":material/description:",
    },
}


# The options of every tree.
def tree_options() -> dict[str, Any]:
    st.subheader("Tree Options")

    icons = st.selectbox("Icons", options=list(ICONS), index=1)

    open_by_default = st.checkbox(
        "Open by default",
        value=True,
        help="Whether to open nodes by default when rendered.",
    )

    search_term = st.text_input(
        "Search term", help="Only show nodes whose name contains this term."
    )

    return {
        "icons": ICONS[icons],
        "open_by_default": open_by_default,
        "search_term": search_term,
        "height": 300,
    }


# The code of a call, to show the arguments that a tree gets.
def call_code(function: str, *args, **kwargs) -> str:
    arguments = [
        *map(repr, args),
        "data",
        *(f"{name}={value!r}" for name, value in kwargs.items()),
    ]
    lines = "".join(f"    {argument},\n" for argument in arguments)

    return f"from streamlit_arborist import {function}\n\n{function}(\n{lines})"
