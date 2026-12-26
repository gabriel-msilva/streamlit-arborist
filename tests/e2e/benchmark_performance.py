"""
Time clicks and reruns of large trees.

Not collected with the tests, since timings vary by machine. Run it with:

    uv run pytest tests/e2e/benchmark_performance.py -s
"""

import re
import statistics

import pytest
from helpers import checkbox, component
from playwright.sync_api import CDPSession, Locator, Page, expect
from test_performance import record_frames

pytestmark = pytest.mark.app("large_tree.py")

REPEATS = 8

# Breadth and depth: 1,364 nodes like issue #5, and 11,110 nodes.
SIZES = [(4, 5), (10, 4)]

# The JavaScript time of a click: React renders in a microtask after the event, so stop at
# the next task, before the browser paints.
TIME_CLICK = """async e => {
    const start = performance.now()
    e.click()
    await new Promise(resolve => setTimeout(resolve))
    return performance.now() - start
}"""


# The JavaScript time that Chromium has spent in the page, in milliseconds.
def script_ms(cdp: CDPSession) -> float:
    metrics = cdp.send("Performance.getMetrics")["metrics"]
    return next(m["value"] for m in metrics if m["name"] == "ScriptDuration") * 1000


# The JavaScript time of a rerun, until the frame after its last element shows.
def rerun_script_ms(page: Page, cdp: CDPSession, control: Locator, run: int) -> float:
    start = script_ms(cdp)
    control.click()
    expect(page.get_by_text(f"Runs: {run}", exact=True)).to_be_visible()
    page.evaluate(
        "new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve)))"
    )
    return script_ms(cdp) - start


def exact_row(page: Page, label: str) -> Locator:
    # Checkbox rows have their label as a text node, not in an element of its own.
    pattern = re.compile(rf"{re.escape(label)}$")
    return component(page).get_by_role("treeitem").filter(has_text=pattern)


def node_count(breadth: int, depth: int) -> int:
    return sum(breadth**level for level in range(1, depth + 1))


def median_click_ms(*locators: Locator) -> float:
    return statistics.median(
        locators[i % len(locators)].evaluate(TIME_CLICK) for i in range(REPEATS)
    )


def first_leaf(depth: int, last: int = 0) -> str:
    return ".".join(["0"] * (depth - 1) + [str(last)])


@pytest.mark.parametrize("tree", ["tree_view", "tree_select", "tree_checkbox"])
@pytest.mark.parametrize("breadth, depth", SIZES)
def test_benchmark(page: Page, open_app, tree: str, breadth: int, depth: int):
    frames = record_frames(page)
    open_app(tree=tree, key="tree", breadth=breadth, depth=depth, height=400)
    expect(page.get_by_text("Runs: 1", exact=True)).to_be_visible()
    first_bytes = sum(len(frame) for frame in frames)

    # Before the clicks, which rerun the widgets' apps.
    rerun_ms, rerun_bytes = [], []
    for run in range(2, 2 + REPEATS):
        frames.clear()
        start = page.evaluate("performance.now()")
        page.get_by_role("button", name="Rerun").click()
        expect(page.get_by_text(f"Runs: {run}", exact=True)).to_be_visible()
        rerun_ms.append(page.evaluate("performance.now()") - start)
        rerun_bytes.append(sum(len(frame) for frame in frames))

    # The JavaScript time of reruns, by what they change: nothing, or only how the tree
    # looks. Each control is switched an even number of times, so it ends off.
    cdp = page.context.new_cdp_session(page)
    cdp.send("Performance.enable")
    controls = {"plain": page.get_by_role("button", name="Rerun")}
    controls["icons"] = page.get_by_text("Icons", exact=True)
    if tree != "tree_view":
        controls["disabled"] = page.get_by_text("Disabled", exact=True)

    run = 2 + REPEATS
    script = {}
    for name, control in controls.items():
        times = []
        for _ in range(REPEATS):
            times.append(rerun_script_ms(page, cdp, control, run))
            run += 1
        script[name] = statistics.median(times)

    # Two visible leaves, so each click changes the selection.
    leaves = [first_leaf(depth), first_leaf(depth, 1)]
    if tree == "tree_select":
        click_ms = median_click_ms(
            *(page.get_by_text(f"Node {leaf}", exact=True) for leaf in leaves)
        )
    elif tree == "tree_checkbox":
        click_ms = median_click_ms(checkbox(page, leaves[0]))
    else:
        click_ms = float("nan")

    toggle_ms = median_click_ms(
        exact_row(page, "Node 0").get_by_text("chevron_forward", exact=True)
    )

    print(
        f"\n{tree:14} {node_count(breadth, depth):>6} nodes | "
        f"click {click_ms:6.1f} ms | toggle {toggle_ms:6.1f} ms | "
        f"rerun {statistics.median(rerun_ms):6.1f} ms | "
        f"first load {first_bytes / 1e3:6.1f} KB | "
        f"per rerun {statistics.median(rerun_bytes) / 1e3:6.1f} KB\n"
        f"{'':21} rerun script: "
        + " | ".join(f"{name} {ms:5.1f} ms" for name, ms in script.items())
    )
