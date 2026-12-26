from collections.abc import Iterator
from unittest import mock

import pytest


@pytest.fixture
def mount() -> Iterator[mock.MagicMock]:
    with mock.patch("streamlit_arborist._get_component") as get_component:
        # Outside a running app, the component returns no state.
        get_component.return_value.return_value = {}
        yield get_component.return_value


@pytest.fixture
def session_state() -> Iterator[dict]:
    state: dict = {}
    with mock.patch("streamlit.session_state", state):
        yield state
