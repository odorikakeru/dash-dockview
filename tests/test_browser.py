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


@pytest.fixture(scope="module")
def demo_url():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "REACT_VERSION": "19.2.4"}
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "examples" / "app.py")],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Demo server exited before starting")
            try:
                with urlopen(url, timeout=1):
                    break
            except URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Demo server did not start")
        yield url
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_debug_mode_accepts_injected_set_props():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {**os.environ, "PORT": str(port), "REACT_VERSION": "19.2.4"}
    process = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import os; from examples.app import app; "
            "app.run(debug=True, use_reloader=False, port=int(os.environ['PORT']))",
        ],
        cwd=ROOT,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Debug server exited before starting")
            try:
                with urlopen(url, timeout=1):
                    break
            except URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Debug server did not start")

        with playwright.sync_playwright() as p:
            executable = os.environ.get("DASH_DOCKVIEW_CHROMIUM")
            browser = p.chromium.launch(headless=True, executable_path=executable)
            try:
                page = browser.new_page()
                errors = []
                page.on("console", lambda message: errors.append(message.text)
                        if message.type == "error" else None)
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(url)
                playwright.expect(page.get_by_role("tab", name="Controls")).to_be_visible()
                assert page.evaluate(
                    "window.dash_dockview.Dockview.propTypes.setProps === window.PropTypes.any"
                )
                page.get_by_role("tab", name="Controls").click()
                page.get_by_role("button", name="Update", exact=True).click()
                playwright.expect(page.locator("#output")).to_have_text("Updated 1 times")
                assert not [error for error in errors if "setProps" in error]
                assert page.get_by_text("Invalid argument `setProps`").count() == 0
            finally:
                browser.close()
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_drag_callbacks_identity_and_unmount(demo_url):
    with playwright.sync_playwright() as p:
        executable = os.environ.get("DASH_DOCKVIEW_CHROMIUM")
        browser = p.chromium.launch(headless=True, executable_path=executable)
        try:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(demo_url)
            controls = page.get_by_role("tab", name="Controls")
            graph = page.get_by_role("tab", name="Graph")
            controls.click()
            assert page.locator("#output").evaluate("""el => {
                const host = el.parentElement;
                return getComputedStyle(host).overflow === "auto"
                    && host.clientHeight > 0
                    && host.clientHeight === host.parentElement.clientHeight;
            }""")
            page.get_by_placeholder("Type here").fill("preserved")
            page.get_by_role("button", name="Update", exact=True).click()
            playwright.expect(page.locator("#output")).to_have_text("Updated 1 times")
            page.evaluate("window.originalInput = document.querySelector('input[placeholder=\"Type here\"]')")

            graph.click()
            page.get_by_role("button", name="Change graph").click()
            page.wait_for_function("document.querySelector('#graph .js-plotly-plot').data[0].y[1] === 2")
            source = controls.bounding_box()
            workspace = page.locator("#workspace").bounding_box()
            assert source and workspace
            page.mouse.move(source["x"] + source["width"] / 2, source["y"] + source["height"] / 2)
            page.mouse.down()
            page.mouse.move(workspace["x"] + 20, workspace["y"] + workspace["height"] / 2, steps=10)
            page.mouse.move(workspace["x"] + 21, workspace["y"] + workspace["height"] / 2)
            playwright.expect(page.locator(".dv-drop-target-left").first).to_be_visible()
            page.wait_for_timeout(200)
            page.mouse.move(workspace["x"] + 22, workspace["y"] + workspace["height"] / 2)
            page.mouse.up()
            playwright.expect(page.locator(".dv-groupview")).to_have_count(2)
            page.get_by_role("button", name="Update", exact=True).click()
            playwright.expect(page.locator("#output")).to_have_text("Updated 2 times")
            page.get_by_role("button", name="Change graph").click()
            page.wait_for_function("document.querySelector('#graph .js-plotly-plot').data[0].y[1] === 3")
            page.get_by_role("tab", name="Controls").drag_to(page.get_by_role("tab", name="Graph"))
            playwright.expect(page.locator(".dv-groupview")).to_have_count(1)
            assert page.evaluate("window.originalInput === document.querySelector('input[placeholder=\"Type here\"]')")
            assert page.get_by_placeholder("Type here").input_value() == "preserved"
            assert page.evaluate("""() => {
                const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
                return ids.length === new Set(ids).size;
            }""")

            page.get_by_role("button", name="Add / remove extra panel").click()
            playwright.expect(page.get_by_role("tab", name="Extra")).to_be_visible()
            page.get_by_role("button", name="Add / remove extra panel").click()
            playwright.expect(page.get_by_role("tab", name="Extra")).to_have_count(0)
            page.get_by_role("tab", name="Controls").click()
            assert page.evaluate("window.originalInput === document.querySelector('input[placeholder=\"Type here\"]')")

            page.get_by_role("button", name="Unmount / remount workspace").click()
            playwright.expect(page.locator("#workspace")).to_have_count(0)
            page.get_by_role("button", name="Unmount / remount workspace").click()
            playwright.expect(page.get_by_role("tab", name="Controls")).to_be_visible()
            page.get_by_role("tab", name="Controls").click()
            page.get_by_role("button", name="Update", exact=True).click()
            playwright.expect(page.locator("#output")).to_have_text("Updated 1 times")
        finally:
            browser.close()
