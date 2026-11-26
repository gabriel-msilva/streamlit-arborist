import json
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlencode

import pytest
from e2e_utils import StreamlitRunner
from playwright.sync_api import Page, expect

APPS_DIRECTORY = Path(__file__).parent / "apps"


@pytest.fixture(scope="session")
def streamlit_runners() -> Iterator[dict[Path, StreamlitRunner]]:
    runners: dict[Path, StreamlitRunner] = {}

    yield runners

    for runner in runners.values():
        runner.stop()


@pytest.fixture
def open_app(
    request: pytest.FixtureRequest,
    page: Page,
    streamlit_runners: dict[Path, StreamlitRunner],
) -> Callable[..., None]:
    marker = request.node.get_closest_marker("app")
    if marker is None:
        raise pytest.UsageError(f"Mark {request.node.nodeid} with `pytest.mark.app`.")

    # Start each app's server once per session.
    path = APPS_DIRECTORY / marker.args[0]
    if path not in streamlit_runners:
        runner = StreamlitRunner(path)
        runner.start()
        streamlit_runners[path] = runner

    server_url = streamlit_runners[path].server_url

    # Generic apps pass the `kwargs` query parameter to their component.
    def open_app(**kwargs) -> None:
        query = "?" + urlencode({"kwargs": json.dumps(kwargs)}) if kwargs else ""
        page.goto(server_url + query)

        # The first run of an app in a fresh environment, like in CI, can take over 5 seconds.
        expect(page.get_by_role("tree").first).to_be_visible(timeout=30_000)

    return open_app
