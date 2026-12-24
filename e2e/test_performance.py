import pytest
from playwright.sync_api import Page, WebSocket, expect

pytestmark = pytest.mark.app("large_tree.py")

# The name of a node in `large_tree.py`.
MARKER = b"Marker leaf"


def record_frames(page: Page) -> list[bytes]:
    frames: list[bytes] = []

    def on_websocket(websocket: WebSocket):
        websocket.on(
            "framereceived",
            lambda payload: frames.append(
                payload if isinstance(payload, bytes) else payload.encode()
            ),
        )

    page.on("websocket", on_websocket)
    return frames


# The widgets send a new `run` ID on every run, so their arguments always change.
RESENT = pytest.mark.xfail(
    strict=True, reason="The widgets send a new ID on every run."
)


@pytest.mark.parametrize(
    "tree",
    [
        "tree_view",
        pytest.param("tree_select", marks=RESENT),
        pytest.param("tree_checkbox", marks=RESENT),
    ],
)
@pytest.mark.parametrize("key", [None, "tree"])
def test_that_unrelated_rerun_does_not_send_tree_again(
    page: Page, open_app, tree: str, key: str | None
):
    # Streamlit caches large messages, so an unchanged tree isn't sent again.
    frames = record_frames(page)
    open_app(tree=tree, key=key)

    expect(page.get_by_text("Runs: 1", exact=True)).to_be_visible()
    assert any(MARKER in frame for frame in frames)

    frames.clear()
    page.get_by_role("button", name="Rerun").click()

    expect(page.get_by_text("Runs: 2", exact=True)).to_be_visible()
    assert not any(MARKER in frame for frame in frames)
