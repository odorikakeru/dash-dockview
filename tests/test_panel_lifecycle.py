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

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def lifecycle_demo():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "REACT_VERSION": "19.2.4"}
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "manual_tests" / "panel_lifecycle.py")],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Panel lifecycle server exited before starting")
            try:
                with urlopen(url, timeout=1):
                    break
            except URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Panel lifecycle server did not start")

        with playwright.sync_playwright() as p:
            executable = os.environ.get("DASH_DOCKVIEW_CHROMIUM")
            browser = p.chromium.launch(
                headless=True,
                executable_path=executable,
            )
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            errors = []
            page.on(
                "console",
                lambda message: errors.append(message.text)
                if message.type == "error"
                else None,
            )
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            yield page, errors
            browser.close()
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_panel_actions_close_event_and_stable_host(lifecycle_demo):
    page, errors = lifecycle_demo
    controls = page.get_by_role("tab", name="Controls")
    playwright.expect(controls).to_be_visible()

    assert page.locator("#controls-host.controls-host").count() == 1
    assert page.locator("#controls-host").get_attribute(
        "data-dash-dockview-panel-id"
    ) == "controls"
    page.evaluate(
        "window.originalPanelHost = document.querySelector('#controls-host')"
    )

    page.get_by_role("button", name="Close with Dash").click()
    playwright.expect(controls).to_have_count(0)
    playwright.expect(page.locator("#closed-panel")).to_have_text("controls")
    playwright.expect(page.locator("#closed-sequence")).to_have_text("1")
    playwright.expect(page.locator("#panel-event-kind")).to_have_text("close")
    playwright.expect(page.locator("#panel-event-origin")).to_have_text("api")

    page.get_by_role("button", name="Open with Dash").click()
    playwright.expect(controls).to_be_visible()
    assert page.evaluate(
        "window.originalPanelHost === document.querySelector('#controls-host')"
    )

    page.get_by_role("button", name="Activate with Dash").click()
    playwright.expect(page.locator("#active-panel")).to_have_text("controls")

    page.get_by_role("button", name="Close with Dash").click()
    playwright.expect(page.locator("#closed-sequence")).to_have_text("2")
    assert not errors


def test_user_close_publishes_panel_event(lifecycle_demo):
    page, errors = lifecycle_demo
    controls = page.get_by_role("tab", name="Controls")
    playwright.expect(controls).to_be_visible()
    controls.hover()
    controls.locator(".dv-default-tab-action").click()
    playwright.expect(controls).to_have_count(0)
    playwright.expect(page.locator("#closed-panel")).to_have_text("controls")
    playwright.expect(page.locator("#panel-event-kind")).to_have_text("close")
    playwright.expect(page.locator("#panel-event-origin")).to_have_text("user")
    assert not errors
