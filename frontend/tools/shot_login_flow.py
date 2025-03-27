"""用 Edge headless + CDP 模拟登录，验证登录后落地页并截图。

用法: python tools/shot_login_flow.py [out.png] [base_url] [登录后再跳转的路径]
  例: python tools/shot_login_flow.py shot.png http://192.168.48.130:8080 /students
"""
import json
import subprocess
import sys
import tempfile
import time
import urllib.request

import websocket


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "login-flow.png"
    base = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:5173"
    after = sys.argv[3] if len(sys.argv) > 3 else None
    profile = tempfile.mkdtemp(prefix="edge-shot-")
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    proc = subprocess.Popen(
        [
            edge,
            "--headless=new",
            "--remote-debugging-port=9222",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={profile}",
            "--window-size=1440,900",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ws = None
    try:
        for _ in range(60):
            try:
                info = json.load(urllib.request.urlopen("http://127.0.0.1:9222/json/version"))
                break
            except Exception:
                time.sleep(0.4)
        else:
            raise RuntimeError("Edge 调试端口未就绪")
        ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=40)
        n = 0

        def send(method, params=None, session=None):
            nonlocal n
            n += 1
            msg = {"id": n, "method": method, "params": params or {}}
            if session:
                msg["sessionId"] = session
            ws.send(json.dumps(msg))
            while True:
                data = json.loads(ws.recv())
                if data.get("id") == n:
                    return data

        target = send("Target.createTarget", {"url": "about:blank"})["result"]["targetId"]
        session = send("Target.attachToTarget", {"targetId": target, "flatten": True})["result"]["sessionId"]

        send("Page.enable", session=session)
        send("Runtime.enable", session=session)
        send(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False},
            session=session,
        )
        send("Page.navigate", {"url": base + "/login"}, session=session)
        time.sleep(3.2)

        def js(expr):
            r = send("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True}, session=session)
            return r.get("result", {}).get("result", {}).get("value")

        js(
            """
            (() => {
              const set = (el, v) => {
                const s = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
                s.call(el, v);
                el.dispatchEvent(new Event('input', { bubbles: true }));
              };
              const inputs = document.querySelectorAll('.lg-input input');
              set(inputs[0], 'root');
              set(inputs[1], '123456');
              return inputs.length;
            })()
            """
        )
        time.sleep(0.4)
        js("document.querySelector('.lg-btn').click()")
        time.sleep(3.0)

        if after:
            send("Page.navigate", {"url": base + after}, session=session)
            time.sleep(3.2)

        print("URL:", js("location.pathname + location.search"))
        print("TITLE:", js("document.title"))
        print("H1:", js("(document.querySelector('h1')?.innerText || '').slice(0,60).replace(/\\n/g,' / ')"))

        send("Emulation.setDeviceMetricsOverride", {"width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False}, session=session)
        time.sleep(0.8)
        shot = send("Page.captureScreenshot", {"format": "png"}, session=session)
        with open(out, "wb") as f:
            f.write(__import__("base64").b64decode(shot["result"]["data"]))
        print("SAVED:", out)
    finally:
        try:
            if ws:
                ws.close()
        except Exception:
            pass
        proc.terminate()


if __name__ == "__main__":
    main()
