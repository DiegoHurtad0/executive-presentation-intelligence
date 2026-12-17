"""Exercise the standalone HTML file in a disposable local headless Chromium profile."""

import argparse
import base64
from itertools import count
import json
from pathlib import Path
import subprocess
import tempfile
import time
from urllib.request import urlopen

import websocket


def inspect(browser, release, screenshots):
    result = {}
    with tempfile.TemporaryDirectory() as profile:
        proc = subprocess.Popen(
            [
                str(browser),
                "--headless",
                "--disable-background-networking",
                "--disable-sync",
                "--no-first-run",
                "--remote-debugging-port=0",
                "--remote-debugging-address=127.0.0.1",
                "--user-data-dir=" + profile,
                (release / "dashboard.html").resolve().as_uri(),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            port_file = Path(profile) / "DevToolsActivePort"
            deadline = time.monotonic() + 20
            while not port_file.exists() and time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise RuntimeError("Chromium exited before inspection")
                time.sleep(0.05)
            port = port_file.read_text().splitlines()[0]
            targets = json.loads(
                urlopen(f"http://127.0.0.1:{port}/json/list", timeout=5).read()
            )
            tab = next(
                t
                for t in targets
                if t["type"] == "page" and t["url"].startswith("file:")
            )
            ws = websocket.create_connection(
                tab["webSocketDebuggerUrl"], suppress_origin=True, timeout=12
            )
            ids = count(1)

            def call(method, **params):
                ident = next(ids)
                ws.send(json.dumps(dict(id=ident, method=method, params=params)))
                while True:
                    msg = json.loads(ws.recv())
                    if msg.get("id") == ident:
                        if "error" in msg:
                            raise RuntimeError(msg["error"])
                        return msg["result"]

            def js(expression):
                response = call(
                    "Runtime.evaluate",
                    expression=expression,
                    returnByValue=True,
                    awaitPromise=True,
                )
                if "exceptionDetails" in response:
                    raise ValueError(response["exceptionDetails"])
                return response["result"].get("value")

            for width, height in [(1280, 1000), (390, 844), (320, 800)]:
                call(
                    "Emulation.setDeviceMetricsOverride",
                    width=width,
                    height=height,
                    deviceScaleFactor=1,
                    mobile=False,
                )
                js(
                    "new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"
                )
                assert js(
                    "document.documentElement.scrollWidth<=innerWidth"
                ), "horizontal page overflow"
                assert js("document.querySelectorAll('tbody td').length") == 9
                assert js(
                    "document.querySelector('summary').getBoundingClientRect().width>0"
                )
                assert js(
                    "getComputedStyle(document.querySelector('.columns')).gridTemplateColumns.split(' ').length"
                ) == (1 if width < 700 else 2)
                assert (
                    js("document.querySelector('output').textContent") == "USD −1,800"
                )
                if screenshots and width != 320:
                    screenshots.mkdir(parents=True, exist_ok=True)
                    shot = call(
                        "Page.captureScreenshot",
                        format="png",
                        captureBeyondViewport=True,
                        clip=dict(
                            x=0,
                            y=0,
                            width=width,
                            height=js("document.documentElement.scrollHeight"),
                            scale=1,
                        ),
                    )
                    (screenshots / f"dashboard-{width}.png").write_bytes(
                        base64.b64decode(shot["data"])
                    )
                result[str(width)] = dict(
                    viewport_height=height,
                    page_width=js("document.documentElement.scrollWidth"),
                )
            outputs = []
            for i in range(3):
                for j in range(3):
                    outputs.append(
                        js(
                            f"""(()=>{{const a=document.querySelector('#lift'),b=document.querySelector('#loss'); a.selectedIndex={i};a.dispatchEvent(new Event('change')); b.selectedIndex={j};b.dispatchEvent(new Event('change'));return document.querySelector('output').textContent}})()"""
                        )
                    )
                    assert js(
                        f"document.querySelectorAll('td.selected').length===1 && "
                        f"document.querySelector('#matrix').tBodies[0].rows[{i}].cells[{j+1}].matches('.selected')"
                    )
            assert outputs == [
                "USD −6,600",
                "USD −9,100",
                "USD −13,600",
                "USD −1,800",
                "USD −4,300",
                "USD −8,800",
                "USD +7,800",
                "USD +5,300",
                "USD +800",
            ]
            assert js("document.querySelectorAll('td.selected').length") == 1
            call("Page.bringToFront")
            js("document.querySelector('summary').focus()")
            assert js("document.activeElement.tagName") == "SUMMARY"
            for kind in ("keyDown", "keyUp"):
                call(
                    "Input.dispatchKeyEvent",
                    type=kind,
                    key="Enter",
                    code="Enter",
                    windowsVirtualKeyCode=13,
                    text="\r" if kind == "keyDown" else "",
                )
            assert js("document.querySelector('details').open")
            assert js("document.querySelectorAll('dl dt').length") == 4
            call("Browser.close")
            ws.close()
            proc.wait(timeout=15)
            return dict(
                viewports=result,
                scenario_outputs=outputs,
                selected_cells_verified=len(outputs),
                keyboard_disclosure=True,
                source_records=4,
            )
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait(timeout=12)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("browser", type=Path)
    p.add_argument("release", type=Path)
    p.add_argument("--screenshots", type=Path)
    a = p.parse_args()
    print(
        json.dumps(
            inspect(a.browser, a.release, a.screenshots), ensure_ascii=False, indent=2
        )
    )
