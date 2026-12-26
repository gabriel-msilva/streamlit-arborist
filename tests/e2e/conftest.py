import json
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlencode

import pytest
from e2e_utils import StreamlitRunner
from playwright.sync_api import Page, expect

APPS_DIRECTORY = Path(__file__).parent / "apps"

# Streamlit 1.52's default themes, pinned so colors don't change with newer defaults.
THEMES = {
    "light": {
        "theme.base": "light",
        "theme.backgroundColor": "#ffffff",
        "theme.secondaryBackgroundColor": "#f0f2f6",
    },
    "dark": {
        "theme.base": "dark",
        "theme.backgroundColor": "#0e1117",
        "theme.secondaryBackgroundColor": "#262730",
    },
}


@pytest.fixture(scope="session")
def streamlit_runners() -> Iterator[dict[tuple[Path, str], StreamlitRunner]]:
    runners: dict[tuple[Path, str], StreamlitRunner] = {}

    yield runners

    for runner in runners.values():
        runner.stop()


@pytest.fixture
def open_app(
    request: pytest.FixtureRequest,
    page: Page,
    streamlit_runners: dict[tuple[Path, str], StreamlitRunner],
) -> Callable[..., None]:
    marker = request.node.get_closest_marker("app")
    if marker is None:
        raise pytest.UsageError(f"Mark {request.node.nodeid} with `pytest.mark.app`.")

    path = APPS_DIRECTORY / marker.args[0]
    theme = marker.kwargs.get("theme", "light")

    # Start each app's server once per session and theme.
    if (path, theme) not in streamlit_runners:
        runner = StreamlitRunner(path, config=THEMES[theme])
        runner.start()
        streamlit_runners[path, theme] = runner

    server_url = streamlit_runners[path, theme].server_url

    # Generic apps pass the `kwargs` query parameter to their component.
    def open_app(**kwargs) -> None:
        query = "?" + urlencode({"kwargs": json.dumps(kwargs)}) if kwargs else ""
        page.goto(server_url + query)

        # The first run of an app in a fresh environment, like in CI, can take over 5 seconds.
        expect(page.get_by_role("tree").first).to_be_visible(timeout=30_000)

    return open_app
