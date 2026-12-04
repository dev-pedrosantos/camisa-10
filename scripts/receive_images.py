"""Tiny local receiver so the browser can POST Instagram image bytes."""
from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OUT = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\images"
BRAND = r"C:\Users\Sntxz\Desktop\Camisa 10\assets\brand"
os.makedirs(OUT, exist_ok=True)
os.makedirs(BRAND, exist_ok=True)


class Handler(BaseHTTPRequestHandler):
    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Filename")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        name = self.headers.get("X-Filename", "image.jpg")
        name = os.path.basename(name)
        folder = BRAND if name.startswith("logo") else OUT
        path = os.path.join(folder, name)
        with open(path, "wb") as f:
            f.write(raw)
        print(f"saved {path} ({len(raw)} bytes)")
        body = b'{"ok":true}'
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        print(fmt % args)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), Handler)
    print("listening on http://127.0.0.1:8765")
    server.serve_forever()
