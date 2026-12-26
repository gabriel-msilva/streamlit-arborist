import json

import streamlit as st

from streamlit_arborist import tree_checkbox, tree_select

widgets = {"select": tree_select, "checkbox": tree_checkbox}
widget = widgets[json.loads(st.query_params["kwargs"])["widget"]]

st.session_state.setdefault("calls", [])


def record_call(*args, **kwargs):
    st.session_state.calls.append((args, kwargs))


data = [{"id": "a"}, {"id": "b"}]
widget(
    "Tree",
    data,
    on_change=record_call,
    args=("first",),
    kwargs={"second": 2},
)

st.caption(f"Calls: {st.session_state.calls!r}")
