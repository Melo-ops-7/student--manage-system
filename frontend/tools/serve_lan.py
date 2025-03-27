"""单端口把前端 + 后端一起端出去，方便在别人电脑上打开。

作用：
  - 静态托管 web/dist（构建产物），路由刷新回落到 index.html（SPA）
  - 把 /api/* 反向代理到本机 FastAPI（默认 127.0.0.1:8000），去掉 /api 前缀
  - 浏览器只看到同源请求，所以后端那份只允许 localhost 的 CORS 配置也不需要改

用法：
  cd web
  npm run build
  python tools/serve_lan.py                 # http://<你的局域网IP>:8080
  python tools/serve_lan.py --port 9000      # 换端口
  python tools/serve_lan.py --api http://192.168.1.9:8000   # 后端在别的机器

注意：别的电脑要能访问，需要 Windows 防火墙放行这个端口（首次运行会弹窗，选「允许」）。
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import socket
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API_TARGET = "http://127.0.0.1:8000"
DIST = ROOT / "dist"

HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
    "accept-encoding",
}


def lan_ips() -> list[str]:
    ips: list[str] = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.append(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass
    return ips


class Handler(BaseHTTPRequestHandler):
    server_version = "StudentMgmt/2.0"
    protocol_version = "HTTP/1.1"

    # ---------- 反代 ----------
    def proxy(self) -> None:
        path = self.path[len("/api"):] or "/"
        if not path.startswith("/"):
            path = "/" + path
        url = API_TARGET.rstrip("/") + path

        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None

        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP_HEADERS}
        req = urllib.request.Request(url, data=body, headers=headers, method=self.command)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = resp.read()
                status = resp.status
                out_headers = [(k, v) for k, v in resp.getheaders() if k.lower() not in HOP_HEADERS]
        except urllib.error.HTTPError as e:
            payload = e.read()
            status = e.code
            out_headers = [(k, v) for k, v in e.headers.items() if k.lower() not in HOP_HEADERS]
        except Exception as e:  # 后端没起来 / 端口不通
            payload = json.dumps(
                {"detail": f"后端不可用（{API_TARGET}）：{e.__class__.__name__}"}, ensure_ascii=False
            ).encode()
            status = 502
            out_headers = [("Content-Type", "application/json; charset=utf-8")]

        self.send_response(status)
        for k, v in out_headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    # ---------- 静态 ----------
    def serve_static(self) -> None:
        rel = self.path.split("?", 1)[0].split("#", 1)[0].lstrip("/")
        target = (DIST / rel).resolve()
        if not str(target).startswith(str(DIST.resolve())) or not target.is_file():
            target = DIST / "index.html"  # SPA 路由回落
        if not target.is_file():
            msg = "还没有构建产物，请先在 web 目录执行 npm run build".encode()
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)
            return

        data = target.read_bytes()
        ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        # 带 hash 的静态资源长缓存，index.html 不缓存，避免改了看不到
        if rel and rel != "index.html" and rel.startswith("assets/"):
            self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        else:
            self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    # ---------- 路由 ----------
    def dispatch(self) -> None:
        if self.path == "/api" or self.path.startswith("/api/"):
            self.proxy()
        else:
            self.serve_static()

    do_GET = dispatch
    do_HEAD = dispatch
    do_POST = dispatch
    do_PUT = dispatch
    do_PATCH = dispatch
    do_DELETE = dispatch
    do_OPTIONS = dispatch

    def log_message(self, fmt: str, *args) -> None:
        # 只记 API 调用，静态资源不刷屏
        if self.path.startswith("/api"):
            sys.stderr.write("[api] " + (fmt % args) + "\n")


def main() -> None:
    global API_TARGET, DIST
    ap = argparse.ArgumentParser(description="单端口托管前端并反代 /api")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--api", default=API_TARGET, help="后端地址，默认 http://127.0.0.1:8000")
    ap.add_argument("--dist", default=str(DIST))
    args = ap.parse_args()

    API_TARGET = args.api
    DIST = Path(args.dist).resolve()

    if not (DIST / "index.html").is_file():
        print(f"[!] {DIST} 里没有 index.html，先执行: npm run build", file=sys.stderr)
        sys.exit(1)

    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"前端目录: {DIST}")
    print(f"后端地址: {API_TARGET}（/api 前缀会被去掉）")
    print("本机访问: http://127.0.0.1:%d" % args.port)
    for ip in lan_ips():
        print(f"局域网  : http://{ip}:{args.port}   ← 发给别人用这个")
    print("Ctrl+C 结束")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
