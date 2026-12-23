import json

import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select, tree_view

st.set_page_config(page_title="streamlit-arborist")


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


def extract_ids(data, include_internal_nodes=False) -> list:
    ids = []

    for item in data:
        if "children" in item:
            if include_internal_nodes:
                ids.append(item["id"])

            ids.extend(extract_ids(item["children"], include_internal_nodes))
        else:
            ids.append(item["id"])

    return ids


data = get_data()

with st.sidebar:
    st.header("Configuration")
    st.markdown(
        "See all options in the [documentation](https://streamlit-arborist.readthedocs.io/)."
    )

    with st.expander("Icons", expanded=True):
        col1, col2, col3 = st.columns(3)
        icons = {
            "open": col1.text_input("Open", value="📂"),
            "closed": col2.text_input("Closed", value="📁"),
            "leaf": col3.text_input("Leaf", value="📄"),
        }

    open_by_default = st.checkbox(
        "Open by default",
        value=True,
        help="Whether to open nodes by default when rendered.",
    )

    select_internal_nodes = st.checkbox(
        "Select internal nodes",
        value=False,
        help='Use `selection_mode="single-node"`: click the chevron to open or close,'
        " click the row to select, or double-click the row to select and open or close.",
    )

    select_multiple_nodes = st.checkbox(
        "Select multiple nodes",
        value=False,
        help="Use the `multi-` modes: click to select a node, Ctrl-click (Cmd-click on"
        " macOS) to add or remove one, or Shift-click to select a range.",
    )

    if select_multiple_nodes:
        selection_mode = "multi-node" if select_internal_nodes else "multi-leaf"
    else:
        selection_mode = "single-node" if select_internal_nodes else "single-leaf"

    default = st.selectbox(
        "Default",
        options=extract_ids(data, include_internal_nodes=select_internal_nodes),
        index=None,
        help="The node id to select and scroll to when the tree first renders.",
    )
    tree_default = [default] if select_multiple_nodes and default else default

    leaves_only = st.checkbox(
        "Return only leaves",
        value=False,
        help='Use `selection_mode="multi-leaf"` in the checkbox tree.',
    )
    checkbox_mode = "multi-leaf" if leaves_only else "multi-node"

    cascade = st.checkbox(
        "Cascade",
        value=True,
        help="Checking a parent also checks its children in the checkbox tree.",
    )

    checked = st.multiselect(
        "Checked by default",
        # Without cascading, internal nodes have no checkbox in `multi-leaf`.
        options=extract_ids(data, include_internal_nodes=cascade or not leaves_only),
        default=[],
        help="Node ids to check when the tree first renders.",
    )

    search_term = st.text_input(
        "Search term", help="Only show nodes that match this term"
    )

    disabled = st.checkbox(
        "Disabled",
        value=False,
        help="The value can't change, but nodes still open and close.",
    )

st.title("streamlit-arborist")

with st.expander("Sample data"):
    st.json(data)

st.header("Tree View")

st.markdown(
    """
    Displays a tree without selection.
    Click on an internal node (folder), or its chevron, to open or close it.
    """
)

st.code(
    f"""
    from streamlit_arborist import tree_view

    tree_view(
        data,
        icons={icons!r},
        open_by_default={open_by_default!r},
        search_term={search_term!r},
    )
    """
)

tree_view(
    data,
    icons=icons,
    open_by_default=open_by_default,
    search_term=search_term,
)

st.divider()

st.header("Tree Select")

st.markdown(
    """
    - Click on a leaf node (file) to select it.
    - Click on an internal node (folder), or its chevron, to open or close it.
    - Use arrow keys to navigate through the tree, then press space to select a node.
    - With `selection_mode="single-node"`, internal nodes can be selected.

    Explore some of the configurations in the sidebar.
    """
)

st.code(
    f"""
    from streamlit_arborist import tree_select

    tree_select(
        "Channel",
        data,
        icons={icons!r},
        open_by_default={open_by_default!r},
        default={tree_default!r},
        selection_mode={selection_mode!r},
        search_term={search_term!r},
        height=300,
    )
    """
)

col1, col2 = st.columns(2)

with col1:
    value = tree_select(
        "Interact with the tree:",
        data,
        icons=icons,
        open_by_default=open_by_default,
        default=tree_default,
        selection_mode=selection_mode,
        search_term=search_term,
        disabled=disabled,
        height=300,
        help="Click a node to select it.",
    )

with col2:
    st.markdown("Returned value:")
    st.code(repr(value))

st.divider()

st.header("Tree Checkbox")

st.markdown(
    """
    Each row renders a checkbox.
    By default, checking an internal node cascades down to its children, and a node whose
    children are only partially checked renders as *indeterminate*.

    Returns the list of checked node IDs.
    """
)

st.code(
    f"""
    from streamlit_arborist import tree_checkbox

    tree_checkbox(
        "Channels",
        data,
        icons={icons!r},
        open_by_default={open_by_default!r},
        selection_mode={checkbox_mode!r},
        cascade={cascade!r},
        default={checked!r},
        search_term={search_term!r},
        height=300,
    )
    """
)

col3, col4 = st.columns(2)

with col3:
    value = tree_checkbox(
        "Interact with the checkbox tree:",
        data,
        icons=icons,
        selection_mode=checkbox_mode,
        cascade=cascade,
        default=checked,
        open_by_default=open_by_default,
        search_term=search_term,
        disabled=disabled,
        height=300,
        help="Click a node to check it, or its chevron to open or close it.",
    )

with col4:
    st.markdown("Returned value:")
    st.code(json.dumps(value, indent=2))
