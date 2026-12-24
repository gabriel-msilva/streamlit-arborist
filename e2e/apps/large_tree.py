import json

import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select, tree_view

MARKER = "Marker leaf"

st.session_state.setdefault("runs", 0)
st.session_state.runs += 1

# The tree to render, and its other arguments, from `open_app(tree=..., **kwargs)`.
kwargs = json.loads(st.query_params.get("kwargs", "{}"))
tree = kwargs.pop("tree")


@st.cache_data
def build(breadth: int, depth: int, prefix: str = "") -> list[dict]:
    nodes = []
    for i in range(breadth):
        node_id = f"{prefix}{i}"
        node = {"id": node_id, "name": f"Node {node_id}"}
        if depth > 1:
            node["children"] = build(breadth, depth - 1, f"{node_id}.")
        nodes.append(node)

    return nodes


# 1,364 nodes, 5 levels deep by default, like the trees in issue #5.
data = build(kwargs.pop("breadth", 4), kwargs.pop("depth", 5))

# The last leaf, copied so the cached data keeps its name.
data = [*data[:-1], dict(data[-1])]
node = data[-1]
while "children" in node:
    node["children"] = [*node["children"][:-1], dict(node["children"][-1])]
    node = node["children"][-1]
node["name"] = MARKER

st.button("Rerun")

# Arguments that only change how the tree looks.
icons = {"open": "📂", "closed": "📁", "leaf": "📄"} if st.toggle("Icons") else None
disabled = st.toggle("Disabled")

if tree == "tree_view":
    tree_view(data, icons=icons, **kwargs)
elif tree == "tree_select":
    tree_select("Tree", data, icons=icons, disabled=disabled, **kwargs)
else:
    tree_checkbox("Tree", data, icons=icons, disabled=disabled, **kwargs)

st.caption(f"Runs: {st.session_state.runs}")
