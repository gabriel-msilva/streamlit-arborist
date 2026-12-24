from functools import partial
from unittest import mock

import pytest

from streamlit_arborist import _bind_callback, tree_checkbox, tree_select

DATA = [{"id": "1"}, {"id": "2"}]

WIDGETS = [
    pytest.param(
        partial(tree_select, "Tree", selection_mode="multi-leaf"), id="tree_select"
    ),
    pytest.param(partial(tree_checkbox, "Tree"), id="tree_checkbox"),
]


def sent(mount: mock.MagicMock) -> dict:
    return mount.call_args.kwargs["data"]


def run_callback(mount: mock.MagicMock):
    mount.call_args.kwargs["on_selection_change"]()


def test_that_callback_gets_args_and_kwargs_as_they_are_when_called(session_state):
    # Like Streamlit, which keeps `args` and `kwargs` until the value changes.
    calls = []
    args, kwargs = ["first"], {}
    callback = _bind_callback(
        lambda *a, **k: calls.append((a, k)), args, kwargs, key="tree"
    )

    args.append("later")
    kwargs["second"] = 2
    callback()

    assert calls == [(("first", "later"), {"second": 2})]


@pytest.mark.parametrize("widget", WIDGETS)
def test_that_widget_sends_no_revision_on_normal_runs(mount, session_state, widget):
    widget(DATA, key="tree", on_change=lambda: None)

    assert sent(mount)["revision"] is None

    session_state["tree"] = {"selection": ["1"]}
    run_callback(mount)
    widget(DATA, key="tree", on_change=lambda: None)

    assert sent(mount)["revision"] is None


@pytest.mark.parametrize("widget", WIDGETS)
def test_that_widget_sends_revision_after_callback_changes_selection(
    mount, session_state, widget
):
    def reject():
        session_state["tree"] = {"selection": []}

    widget(DATA, key="tree", on_change=reject)

    # The user's change, which the callback rejects
    session_state["tree"] = {"selection": ["1"]}
    run_callback(mount)
    widget(DATA, key="tree", on_change=reject)
    revision = sent(mount)["revision"]

    assert revision is not None

    # Only on that run
    widget(DATA, key="tree", on_change=reject)

    assert sent(mount)["revision"] is None

    # A new one each time
    session_state["tree"] = {"selection": ["1"]}
    run_callback(mount)
    widget(DATA, key="tree", on_change=reject)

    assert sent(mount)["revision"] not in (None, revision)
