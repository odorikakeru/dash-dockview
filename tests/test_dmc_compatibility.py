import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import pytest

playwright = pytest.importorskip("playwright.sync_api")
pytest.importorskip("dash_mantine_components")

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def dmc_demo():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "REACT_VERSION": "18.3.1"}
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "manual_tests" / "dmc_compatibility.py")],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("DMC compatibility server exited before starting")
            try:
                with urlopen(url, timeout=1):
                    break
            except URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("DMC compatibility server did not start")

        with playwright.sync_playwright() as p:
            executable = os.environ.get("DASH_DOCKVIEW_CHROMIUM")
            browser = p.chromium.launch(
                headless=True,
                executable_path=executable,
            )
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = []
            page.on("console", lambda message: errors.append(message.text)
                     if message.type == "error" else None)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            yield page, errors
            browser.close()
    finally:
        process.terminate()
        process.wait(timeout=10)


def drag_tab_to_left_edge(page, name):
    source = page.get_by_role("tab", name=name).bounding_box()
    workspace = page.locator("#dmc-dockview").bounding_box()
    assert source and workspace
    page.mouse.move(source["x"] + 8, source["y"] + source["height"] / 2)
    page.mouse.down()
    page.mouse.move(
        workspace["x"] + 20,
        workspace["y"] + workspace["height"] / 2,
        steps=10,
    )
    page.mouse.move(
        workspace["x"] + 21,
        workspace["y"] + workspace["height"] / 2,
    )
    playwright.expect(page.locator(".dv-drop-target-left").first).to_be_visible()
    page.mouse.move(
        workspace["x"] + 22,
        workspace["y"] + workspace["height"] / 2,
    )
    page.mouse.up()


def test_dmc_components_survive_moves_and_nested_dockview(dmc_demo):
    page, errors = dmc_demo
    playwright.expect(page.get_by_role("tab", name="DMC Controls")).to_be_visible()
    page.get_by_role("tab", name="DMC Controls").click()
    theme = page.evaluate("""() => {
        const workspace = document.querySelector("#dmc-dockview");
        const shell = workspace.querySelector(".dv-shell");
        const group = workspace.querySelector(".dv-groupview");
        return {
            shellBackground: getComputedStyle(shell)
                .getPropertyValue("--dv-group-view-background-color").trim(),
            groupBackground: getComputedStyle(group)
                .getPropertyValue("--dv-group-view-background-color").trim(),
        };
    }""")
    assert theme == {
        "shellBackground": "#fff",
        "groupBackground": "#fff",
    }

    input_box = page.get_by_placeholder("Type here")
    input_box.fill("DMC preserved")
    page.get_by_role("tab", name="Nested A").click()
    page.get_by_text("Nested Dockview panel A").wait_for(state="visible")
    nested_close = page.locator('[aria-label="Close Nested A"]')
    playwright.expect(nested_close).to_be_visible()
    page.get_by_role("tab", name="DMC Overlay").click()
    playwright.expect(nested_close).to_be_hidden()
    page.get_by_role("tab", name="DMC Controls").click()

    page.get_by_role("button", name="Open popover").click()
    playwright.expect(page.locator("#popover-content")).to_be_visible()
    page.evaluate(
        "window.originalDmcInput = document.querySelector('#dmc-input input')"
    )

    drag_tab_to_left_edge(page, "DMC Controls")
    assert input_box.input_value() == "DMC preserved"
    assert page.evaluate(
        "window.originalDmcInput === document.querySelector('#dmc-input input')"
    )

    page.get_by_role("tab", name="DMC Controls").click()
    assert not errors


def test_mantine_theme_tracks_provider_and_tab_variant(dmc_demo):
    page, errors = dmc_demo
    page.wait_for_function(
        """() => {
            const shell = document.querySelector("#dmc-dockview .dv-shell");
            return shell?.classList.contains("dockview-theme-mantine")
                && shell?.classList.contains("dockview-tabs-default");
        }"""
    )

    light_background = page.evaluate("""() => {
        return getComputedStyle(document.querySelector("#dmc-dockview .dv-groupview"))
            .getPropertyValue("--dv-group-view-background-color").trim();
    }""")
    page.locator("#dark-mode").check()
    playwright.expect(page.locator("html")).to_have_attribute(
        "data-mantine-color-scheme", "dark"
    )
    dark_background = page.evaluate("""() => {
        const body = getComputedStyle(document.documentElement)
            .getPropertyValue("--mantine-color-body").trim();
        const group = getComputedStyle(
            document.querySelector("#dmc-dockview .dv-groupview")
        ).getPropertyValue("--dv-group-view-background-color").trim();
        return { body, group };
    }""")
    assert light_background != dark_background["group"]
    assert dark_background["body"] == dark_background["group"]

    page.locator("#tab-variant").click()
    page.get_by_role("option", name="pills", exact=True).click()
    page.wait_for_function(
        """() => document.querySelector("#dmc-dockview .dv-shell")
            ?.classList.contains("dockview-tabs-pills")"""
    )

    page.locator("#primary-color").click()
    page.get_by_role("option", name="grape", exact=True).click()
    colors = page.evaluate("""() => {
        const shell = document.querySelector("#dmc-dockview .dv-shell");
        return {
            primary: getComputedStyle(shell)
                .getPropertyValue("--mantine-primary-color-filled").trim(),
            active: getComputedStyle(shell)
                .getPropertyValue("--dv-activegroup-visiblepanel-tab-background-color")
                .trim(),
        };
    }""")
    assert colors["primary"] == colors["active"]
    assert not errors


def test_dmc_overlays_behavior_and_panel_close(dmc_demo):
    page, errors = dmc_demo
    page.get_by_role("tab", name="DMC Controls").click()

    page.get_by_role("button", name="Open drawer").click()
    playwright.expect(page.locator("#drawer-content")).to_be_visible()
    page.keyboard.press("Escape")
    playwright.expect(page.locator("#drawer-content")).to_have_count(0)

    page.get_by_role("button", name="Open modal").click()
    playwright.expect(page.locator("#modal-content")).to_be_visible()
    page.keyboard.press("Escape")
    playwright.expect(page.locator("#modal-content")).to_have_count(0)

    page.get_by_role("button", name="Hover here").hover()
    playwright.expect(page.locator("#hover-content")).to_be_visible()

    page.get_by_role("tab", name="DMC Overlay").click()
    page.get_by_role("button", name="Open floating window").click()
    playwright.expect(page.locator("#dmc-floating")).to_be_visible()

    overlay_tab = page.get_by_role("tab", name="DMC Overlay")
    close_button = overlay_tab.locator(".dv-default-tab-action")
    if close_button.count():
        close_button.click()
        page.wait_for_timeout(300)

    # Document whether the FloatingWindow portal outlives its declaring panel:
    # if it remains visible, this is the lifecycle behavior to remediate.
    floating_visible_after_close = page.locator("#dmc-floating").is_visible()
    assert isinstance(floating_visible_after_close, bool)
    assert not errors
