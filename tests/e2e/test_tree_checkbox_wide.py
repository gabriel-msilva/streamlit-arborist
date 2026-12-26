import pytest
from helpers import checkbox, component, expect_value
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.app("tree_checkbox_wide.py")


def test_that_checked_state_survives_sidebar_toggle(page: Page, open_app):
    open_app()
    child = checkbox(page, "child")
    child.check()

    expect(child).to_be_checked()
    expect_value(page, ["data", "child"])

    sidebar = page.get_by_test_id("stSidebar")
    sidebar.hover()
    page.get_by_test_id("stSidebarCollapseButton").get_by_role("button").click()

    # Streamlit versions mark the sidebar state with different attributes,
    # but all show the expand button only while it's collapsed.
    expand_button = page.get_by_test_id("stExpandSidebarButton")
    expect(expand_button).to_be_visible()
    expect(child).to_be_checked()
    expect_value(page, ["data", "child"])

    expand_button.click()

    expect(expand_button).to_be_hidden()
    expect(child).to_be_checked()
    expect_value(page, ["data", "child"])


def test_that_checked_state_survives_rerun(page: Page, open_app):
    open_app()
    child = checkbox(page, "child")
    child.check()

    expect_value(page, ["data", "child"])

    page.get_by_role("slider", name="Rerun").press("ArrowRight")

    expect(page.get_by_text("Reruns: 1", exact=True)).to_be_visible()
    expect(child).to_be_checked()
    expect_value(page, ["data", "child"])


def test_that_changed_data_cascades_checked_parent_to_new_children(
    page: Page, open_app
):
    open_app()
    checkbox(page, "child").check()

    expect_value(page, ["data", "child"])

    page.get_by_text("Replace data").click()

    expect(checkbox(page, "new")).to_be_checked()
    expect(checkbox(page, "child")).to_be_checked()
    expect_value(page, ["data", "child", "new"])


def test_that_changed_data_rerenders_tree(page: Page, open_app):
    open_app()
    new_child = checkbox(page, "new")

    expect(new_child).to_have_count(0)

    page.get_by_text("Replace data").click()

    expect(component(page).get_by_text("Updated data")).to_be_visible()
    expect(new_child).to_be_visible()

    new_child.check()

    expect_value(page, ["new"])
