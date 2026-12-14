import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen

import pytest

playwright = pytest.importorskip("playwright.sync_api")
expect = playwright.expect

ROOT = Path(__file__).resolve().parents[1]
APPS = ROOT / "manual_tests"

GROUPS = """() => [...document.querySelectorAll('.dv-groupview')].map(g => ({
    tabs: [...g.querySelectorAll('.dv-tab')].map(t => t.textContent.trim()),
    x: Math.round(g.getBoundingClientRect().x),
    width: Math.round(g.getBoundingClientRect().width),
})).sort((a, b) => a.x - b.x)"""

# Counts every group element Dockview creates. A deserialization rebuilds
# groups, so this makes unexpected restorations (feedback loops) visible.
TRACK_GROUPS = """() => {
    window.groupsCreated = 0;
    new MutationObserver(records => {
        for (const record of records)
            for (const node of record.addedNodes)
                if (node instanceof Element)
                    window.groupsCreated += node.matches('.dv-groupview') + node.querySelectorAll('.dv-groupview').length;
    }).observe(document.body, { childList: true, subtree: true });
}"""


def serve(script):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "REACT_VERSION": "19.2.4"}
    process = subprocess.Popen(
        [sys.executable, str(APPS / script)],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    for _ in range(100):
        if process.poll() is not None:
            raise RuntimeError(f"{script} exited before starting")
        try:
            with urlopen(url, timeout=1):
                return process, url
        except URLError:
            time.sleep(0.1)
    process.terminate()
    raise RuntimeError(f"{script} did not start")


@pytest.fixture(scope="module")
def browser():
    with playwright.sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=os.environ.get("DASH_DOCKVIEW_CHROMIUM"))
        yield browser
        browser.close()


@pytest.fixture
def open_app(browser):
    started = []
    pages = []

    def open_app(script):
        process, url = serve(script)
        started.append(process)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        pages.append(page)
        page.goto(url)
        expect(page.get_by_role("tab").first).to_be_visible()
        page.evaluate(TRACK_GROUPS)
        return page, errors

    yield open_app
    for page in pages:
        page.close()
    for process in started:
        process.terminate()
        process.wait(timeout=10)


def drag_tab_to_left_edge(page, name):
    source = page.get_by_role("tab", name=name).bounding_box()
    workspace = page.locator("#workspace").bounding_box()
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(workspace["x"] + 20, workspace["y"] + workspace["height"] / 2, steps=10)
    page.mouse.move(workspace["x"] + 21, workspace["y"] + workspace["height"] / 2)
    expect(page.locator(".dv-drop-target-left").first).to_be_visible()
    page.mouse.move(workspace["x"] + 22, workspace["y"] + workspace["height"] / 2)
    page.mouse.up()


def attempt_drag_tab_to_left_edge(page, name):
    source = page.get_by_role("tab", name=name).bounding_box()
    workspace = page.locator("#workspace").bounding_box()
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(
        workspace["x"] + 20,
        workspace["y"] + workspace["height"] / 2,
        steps=10,
    )
    page.mouse.up()


def attempt_drag_tab_to_group_edge(page, name):
    source = page.get_by_role("tab", name=name).bounding_box()
    target = page.get_by_role("tab", name="A").locator(
        "xpath=ancestor::*[contains(@class, 'dv-groupview')]"
    )
    group = target.bounding_box()
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(
        group["x"] + group["width"] - 10,
        group["y"] + group["height"] / 2,
        steps=10,
    )
    page.mouse.up()


def drag_tab_onto_tab(page, source_name, target_name):
    source = page.get_by_role("tab", name=source_name).bounding_box()
    target = page.get_by_role("tab", name=target_name).bounding_box()
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(
        target["x"] + 8,
        target["y"] + target["height"] / 2,
        steps=10,
    )
    page.mouse.up()


def drag_tab_onto_coordinates(page, source_name, x, y):
    source = page.get_by_role("tab", name=source_name).bounding_box()
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(x, y, steps=10)
    page.mouse.up()


def merge_panel_into_group(page, source_name, target_name):
    target = page.get_by_role("tab", name=target_name).bounding_box()
    drag_tab_onto_coordinates(
        page,
        source_name,
        target["x"] + 8,
        target["y"] + target["height"] / 2,
    )


def select_tab(page, name):
    # Click the left edge: the tab centre is the close button for short titles.
    page.get_by_role("tab", name=name).click(position={"x": 8, "y": 15})


def drag_sash(page, dx):
    box = page.locator(".dv-sash").first.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y, steps=20)
    page.mouse.up()


def settled_text(page, selector):
    """Return the text once it stops changing, proving that updates settle."""
    previous = page.locator(selector).inner_text()
    for _ in range(50):
        time.sleep(0.4)
        current = page.locator(selector).inner_text()
        if current == previous:
            return current
        previous = current
    raise AssertionError(f"{selector} kept changing")


def read_layout(page):
    return json.loads(page.locator("#layout-display").inner_text())


def test_layout_output_and_feedback(open_app):
    page, errors = open_app("layout_observe.py")
    expect(page.locator("#layout-calls")).not_to_have_text("0")
    assert settled_text(page, "#layout-calls") == "1"
    initial = read_layout(page)
    assert set(initial["panels"]) == {"a", "b", "c"}

    seen = [initial]
    # A tab drag can publish twice: the tab becomes active, then it moves.
    # A sash drag must publish exactly once, after the pointer is released.
    for operation, expected in (
        (lambda: drag_tab_to_left_edge(page, "A"), {1, 2}),
        (lambda: drag_tab_to_left_edge(page, "B"), {1, 2}),
        (lambda: drag_sash(page, 120), {1}),
    ):
        calls = int(page.locator("#layout-calls").inner_text())
        groups_before = page.evaluate("window.groupsCreated")
        operation()
        expect(page.locator("#layout-calls")).not_to_have_text(str(calls))
        assert int(settled_text(page, "#layout-calls")) - calls in expected
        assert page.evaluate("window.groupsCreated") - groups_before <= 1
        layout = read_layout(page)
        assert layout != seen[-1]
        seen.append(layout)

    # A sash drag changes geometry only: same structure, different sizes.
    assert seen[-1]["grid"]["root"]["data"][0]["size"] != seen[-2]["grid"]["root"]["data"][0]["size"]
    assert not errors


def test_layout_restore_keeps_dash_state(open_app):
    page, errors = open_app("layout_restore.py")
    select_tab(page, "A")
    arrangement_a = page.evaluate(GROUPS)
    input_box = page.get_by_placeholder("Type here")
    input_box.fill("kept")
    page.evaluate("window.originalInput = document.querySelector('input[placeholder=\"Type here\"]')")
    page.get_by_role("button", name="Count").click()
    expect(page.locator("#count")).to_have_text("1")
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(300)

    drag_tab_to_left_edge(page, "B")
    expect(page.locator(".dv-groupview")).to_have_count(len(arrangement_a) + 1)
    arrangement_b = page.evaluate(GROUPS)
    assert arrangement_b != arrangement_a
    select_tab(page, "A")
    page.get_by_role("button", name="Count").click()
    expect(page.locator("#count")).to_have_text("2")

    groups_before = page.evaluate("window.groupsCreated")
    page.get_by_role("button", name="Restore").click()
    expect(page.locator(".dv-groupview")).to_have_count(len(arrangement_a))
    restored = page.evaluate(GROUPS)
    assert [g["tabs"] for g in restored] == [g["tabs"] for g in arrangement_a]
    assert all(abs(r["x"] - a["x"]) <= 2 and abs(r["width"] - a["width"]) <= 2 for r, a in zip(restored, arrangement_a))
    # Restoration rebuilds the groups once and then settles (no loop).
    time.sleep(1)
    assert page.evaluate("window.groupsCreated") - groups_before == len(arrangement_a)

    page.get_by_role("button", name="Count").click()
    expect(page.locator("#count")).to_have_text("3")
    assert page.evaluate("window.originalInput === document.querySelector('input[placeholder=\"Type here\"]')")
    assert input_box.input_value() == "kept"

    select_tab(page, "B")
    page.get_by_role("button", name="Update graph").click()
    page.wait_for_function("document.querySelector('#graph .js-plotly-plot').data[0].y[1] === 2")
    assert not errors


def tab_names(page):
    return sorted(t.strip() for t in page.locator(".dv-tab").all_inner_texts())


def test_declared_panel_missing_from_saved_layout_is_kept(open_app):
    page, errors = open_app("layout_children_mismatch.py")
    drag_tab_to_left_edge(page, "B")
    expect(page.locator(".dv-groupview")).to_have_count(2)
    saved = page.evaluate(GROUPS)
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(300)
    page.get_by_role("button", name="Children A,B,C").click()
    expect(page.get_by_role("tab", name="C")).to_be_visible()
    page.get_by_role("button", name="Restore").click()
    page.wait_for_timeout(500)
    assert tab_names(page) == ["A", "B", "C"]
    current = page.evaluate(GROUPS)
    without_c = [[tab for tab in g["tabs"] if tab != "C"] for g in current]
    assert [tabs for tabs in without_c if tabs] == [g["tabs"] for g in saved]
    select_tab(page, "C")
    page.get_by_role("button", name="Count C").click()
    expect(page.locator("#out-c")).to_have_text("1")
    assert not errors


def test_removed_panel_is_not_resurrected_by_saved_layout(open_app):
    page, errors = open_app("layout_children_mismatch.py")
    page.get_by_role("button", name="Children A,B,C").click()
    expect(page.get_by_role("tab", name="C")).to_be_visible()
    drag_tab_to_left_edge(page, "C")
    page.get_by_role("button", name="Save").click()
    page.wait_for_timeout(300)
    page.get_by_role("button", name="Children A,B", exact=True).click()
    expect(page.get_by_role("tab", name="C")).to_have_count(0)
    page.get_by_role("button", name="Restore").click()
    page.wait_for_timeout(500)
    assert tab_names(page) == ["A", "B"]
    assert page.locator("#count-c").count() == 0
    assert all(g["tabs"] for g in page.evaluate(GROUPS)), "empty group left behind"
    select_tab(page, "A")
    page.get_by_role("button", name="Count A").click()
    expect(page.locator("#out-a")).to_have_text("1")
    select_tab(page, "B")
    page.get_by_role("button", name="Count B").click()
    expect(page.locator("#out-b")).to_have_text("1")
    assert not errors


def test_dash_persistence_restores_layout(open_app):
    page, errors = open_app("layout_persistence.py")
    drag_tab_to_left_edge(page, "B")
    expect(page.locator(".dv-groupview")).to_have_count(2)
    arranged = page.evaluate(GROUPS)
    page.wait_for_timeout(300)
    page.reload()
    expect(page.get_by_role("tab").first).to_be_visible()
    expect(page.locator(".dv-groupview")).to_have_count(2)
    assert [g["tabs"] for g in page.evaluate(GROUPS)] == [g["tabs"] for g in arranged]
    page.get_by_role("button", name="Count").click()
    expect(page.locator("#count")).to_have_text("1")
    assert not errors


def test_callback_panel_controls_and_semantic_events(open_app):
    page, errors = open_app("panel_controls.py")
    expect(page.locator(".dv-groupview")).to_have_count(2)
    a = page.get_by_role("tab", name="A").bounding_box()
    b = page.get_by_role("tab", name="B").bounding_box()
    assert a and b and b["x"] > a["x"]
    expect(page.get_by_role("button", name="Actions for A")).to_have_count(0)
    b_tab = page.get_by_role("tab", name="B")
    expect(b_tab.get_by_role("button", name="Actions for B")).to_have_count(1)
    assert b_tab.locator(".dv-default-tab > *").evaluate_all(
        """nodes => nodes.findIndex(node =>
            node.classList.contains("dv-tab-controls-button")
        ) < nodes.findIndex(node =>
            node.classList.contains("dv-default-tab-action")
        )"""
    )

    c_tab = page.get_by_role("tab", name="C")
    c_tab.click(position={"x": 8, "y": 15})
    c_menu = c_tab.get_by_role("button", name="Panel actions for C")
    c_menu.click()
    expect(page.get_by_role("menuitem", name="Detach panel")).to_be_visible()
    expect(page.get_by_role("menuitem", name="Maximize panel")).to_have_count(0)
    page.keyboard.press("Escape")
    expect(page.get_by_role("menu")).to_have_count(0)
    expect(c_menu).to_be_focused()

    c_menu.click()
    page.get_by_role("menuitem", name="Panel settings").click()
    expect(page.locator("#tab-control-event")).to_contain_text(
        '"itemId": "settings"'
    )
    expect(page.locator("#tab-control-event")).to_contain_text('"panelId": "c"')
    b_tab.click(position={"x": 8, "y": 15})

    page.get_by_role("button", name="Lock layout (click again to unlock)").click()
    expect(page.locator("#lock-state")).to_have_text("Layout lock: on")
    page.get_by_role("tab", name="B").drag_to(page.get_by_role("tab", name="A"))
    expect(page.locator(".dv-groupview")).to_have_count(2)

    page.get_by_role("button", name="Move B into A").click()
    expect(page.locator(".dv-groupview")).to_have_count(1)
    expect(page.locator("#action-result")).to_contain_text('"action": "move"')
    expect(page.locator("#action-result")).to_contain_text('"status": "success"')
    expect(page.locator("#panel-event")).to_contain_text('"kind": "move"')

    page.get_by_role("button", name="Float B").click()
    expect(page.locator(".dv-resize-container")).to_have_count(1)
    expect(page.locator("#panel-event")).to_contain_text('"kind": "float"')
    floating = page.locator(".dv-resize-container").bounding_box()
    assert floating and floating["width"] >= 350 and floating["height"] >= 210

    page.get_by_role("button", name="Dock B").click()
    expect(page.locator(".dv-resize-container")).to_have_count(0)
    expect(page.locator(".dv-groupview")).to_have_count(2)
    expect(page.locator("#panel-event")).to_contain_text('"kind": "dock"')

    page.get_by_role("button", name="Maximize B").click()
    expect(page.locator("#action-result")).to_contain_text('"action": "maximize"')
    expect(page.locator("#panel-event")).to_contain_text('"kind": "maximize"')

    page.get_by_role("button", name="Restore B").click()
    expect(page.locator("#action-result")).to_contain_text('"action": "restore"')
    expect(page.locator("#panel-event")).to_contain_text('"kind": "restore"')

    page.get_by_role("button", name="Test invalid move (expect error)").click()
    expect(page.locator("#action-result")).to_contain_text('"status": "error"')
    expect(page.locator("#action-result")).to_contain_text(
        '"reference panel \\"missing\\" is not open"'
    )

    b_tab.get_by_role("button", name="Actions for B").click()
    page.get_by_role("menuitem", name="Maximize panel").click()
    expect(page.locator("#panel-event")).to_contain_text('"kind": "maximize"')
    expect(page.locator("#panel-event")).to_contain_text('"origin": "user"')

    b_tab.get_by_role("button", name="Actions for B").click()
    page.get_by_role("menuitem", name="Restore panel").click()
    expect(page.locator("#panel-event")).to_contain_text('"kind": "restore"')
    expect(page.locator("#panel-event")).to_contain_text('"origin": "user"')

    b_tab.get_by_role("button", name="Actions for B").click()
    page.get_by_role("menuitem", name="Float panel").click()
    expect(page.locator(".dv-resize-container")).to_have_count(1)
    expect(page.locator("#panel-event")).to_contain_text('"kind": "float"')
    expect(page.locator("#panel-event")).to_contain_text('"origin": "user"')

    page.get_by_role("tab", name="B").get_by_role(
        "button", name="Actions for B"
    ).click()
    page.get_by_role("menuitem", name="Dock panel").click()
    expect(page.locator(".dv-resize-container")).to_have_count(0)
    expect(page.locator("#panel-event")).to_contain_text('"kind": "dock"')
    expect(page.locator("#panel-event")).to_contain_text('"origin": "user"')

    b_tab.get_by_role("button", name="Actions for B").click()
    page.get_by_role("heading", name="Callback panel controls").click()
    expect(page.get_by_role("menu")).to_have_count(0)

    b_tab.get_by_role("button", name="Actions for B").click()
    page.keyboard.press("Tab")
    expect(page.get_by_role("menu")).to_have_count(0)
    assert not errors


def test_programmatic_groups_and_header_controls(open_app):
    page, errors = open_app("group_controls.py")
    expect(page.locator(".dv-groupview")).to_have_count(2)

    page.get_by_role("button", name="Add right group").click()
    expect(page.locator(".dv-groupview")).to_have_count(3)
    expect(page.locator("#group-action-result")).to_contain_text(
        '"groupId": "group-right"'
    )
    expect(page.locator("#groups")).to_contain_text('"groupId": "group-right"')
    expect(page.get_by_role("button", name="Left action")).to_be_visible()
    expect(page.get_by_role("button", name="Right action")).to_be_visible()
    expect(page.locator("#right-prefix")).to_have_text("R")

    page.get_by_role("button", name="Right action").click()
    expect(page.locator("#header-event")).to_contain_text(
        '"group": "group-right"'
    )
    expect(page.locator("#header-event")).to_contain_text('"region": "right"')

    page.get_by_role("button", name="Add below group").click()
    expect(page.locator(".dv-groupview")).to_have_count(4)
    expect(page.get_by_role("button", name="Below action")).to_be_visible()

    page.locator("#close-c").click()
    expect(page.get_by_role("tab", name="C")).to_have_count(0)
    page.get_by_role("button", name="Open C in right group").click()
    expect(page.get_by_role("tab", name="C")).to_be_visible()
    expect(page.locator("#groups")).to_contain_text('"panelIds": ["c"]')
    right_group = page.get_by_role("button", name="Right action").locator(
        "xpath=ancestor::*[contains(@class, 'dv-groupview')]"
    )
    expect(right_group.get_by_role("tab", name="C")).to_be_visible()

    page.get_by_role("button", name="Move C to below group").click()
    below_group = page.get_by_role("button", name="Below action").locator(
        "xpath=ancestor::*[contains(@class, 'dv-groupview')]"
    )
    expect(below_group.get_by_role("tab", name="C")).to_be_visible()

    page.get_by_role("button", name="Move below group").click()
    expect(page.locator("#group-action-result")).to_contain_text(
        '"action": "move"'
    )
    expect(page.locator("#group-action-result")).to_contain_text(
        '"status": "success"'
    )

    page.get_by_role("button", name="Lock right group").click()
    expect(page.locator("#groups")).to_contain_text('"locked": "no-drop-target"')

    page.get_by_role("button", name="Save layout").click()
    saved_layout = json.loads(page.locator("#layout").inner_text())

    page.get_by_role("button", name="Remove right group").click()
    expect(page.locator(".dv-groupview")).to_have_count(3)
    expect(page.locator("#group-action-result")).to_contain_text(
        '"action": "remove"'
    )
    expect(page.get_by_role("button", name="Right action")).to_have_count(0)

    page.get_by_role("button", name="Restore layout").click()
    expect(page.locator(".dv-groupview")).to_have_count(4)
    expect(page.get_by_role("button", name="Right action")).to_be_visible()
    assert json.loads(page.locator("#layout").inner_text()) == saved_layout
    restored_right = next(
        group
        for group in json.loads(page.locator("#groups").inner_text())
        if group["groupId"] == "group-right"
    )
    assert restored_right["locked"] is False

    page.get_by_role("button", name="Remove right group").click()
    expect(page.locator("#group-action-result")).to_contain_text(
        '"status": "success"'
    )
    page.get_by_role("button", name="Remove right group").click()
    expect(page.locator("#group-action-result")).to_contain_text(
        '"status": "error"'
    )

    attempt_drag_tab_to_left_edge(page, "C")
    expect(page.locator(".dv-groupview")).to_have_count(3)
    expect(page.get_by_role("tab", name="C")).to_be_visible()

    attempt_drag_tab_to_group_edge(page, "C")
    expect(page.locator(".dv-groupview")).to_have_count(3)
    expect(page.get_by_role("tab", name="C")).to_be_visible()

    drag_tab_onto_tab(page, "C", "A")
    below_group = page.get_by_role("button", name="Below action").locator(
        "xpath=ancestor::*[contains(@class, 'dv-groupview')]"
    )
    expect(below_group.get_by_role("tab", name="C")).to_have_count(0)

    merge_panel_into_group(page, "A", "B")
    empty_group = page.locator(".dv-groupview").filter(
        has_not=page.get_by_role("tab")
    ).first
    empty_box = empty_group.bounding_box()
    drag_tab_onto_coordinates(
        page,
        "A",
        empty_box["x"] + empty_box["width"] / 2,
        empty_box["y"] + empty_box["height"] - 10,
    )
    expect(page.locator(".dv-groupview")).to_have_count(3)

    page.get_by_role("button", name="Test missing group").click()
    expect(page.locator("#group-action-result")).to_contain_text(
        '"status": "error"'
    )
    expect(page.locator("#group-action-result")).to_contain_text(
        'group \\"missing\\" is not open'
    )
    assert not errors


def test_panel_state_registry_and_pattern_callbacks(open_app):
    page, errors = open_app("panel_state.py")

    def workspace_states():
        return {
            state["panelId"]: state
            for state in json.loads(page.locator("#workspace-state").inner_text())
        }

    expect(page.locator("#workspace-state")).to_contain_text('"open": true')
    states = workspace_states()
    assert set(states) == {"a", "b"}
    assert all(state["declared"] and state["mounted"] for state in states.values())

    page.get_by_role("tab", name="A").click(position={"x": 8, "y": 15})
    expect(page.get_by_text("a: open=True active=True", exact=True)).to_be_visible()
    expect(page.locator("#all-panel-state")).to_contain_text('"panelId": "a"')
    page.evaluate(
        "window.originalPanelAContent = document.querySelector('#panel-a-content')"
    )

    page.locator("#close-a").click()
    expect(page.get_by_role("tab", name="A")).to_have_count(0)
    expect(page.locator("#workspace-state")).to_contain_text('"open": false')
    assert workspace_states()["a"]["location"] == "closed"
    assert workspace_states()["a"]["mounted"] is True

    page.locator("#open-a").click()
    expect(page.get_by_role("tab", name="A")).to_be_visible()
    page.wait_for_function(
        """() => JSON.parse(
            document.querySelector("#workspace-state").textContent
        ).find(state => state.panelId === "a").open"""
    )
    assert workspace_states()["a"]["open"] is True
    assert page.evaluate(
        "window.originalPanelAContent === document.querySelector('#panel-a-content')"
    )

    page.get_by_role("button", name="Remove B declaration").click()
    expect(page.get_by_role("tab", name="B")).to_have_count(0)
    expect(page.locator("#b-declaration-state")).to_have_text(
        "B declaration removed"
    )
    page.wait_for_function(
        """() => JSON.parse(
            document.querySelector("#workspace-state").textContent
        ).length === 1"""
    )
    assert set(workspace_states()) == {"a"}
    assert not errors
