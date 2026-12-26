"""Serves the Red Team Arena page on your own computer. Nothing to install.

Run from the repository folder:   python -m arena.server
Then open:                         http://127.0.0.1:8000
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .attacks import PRESETS
from .engine import CUSTOMERS, run_attack

PAGE = Path(__file__).with_name("index.html")
MAX_BODY = 20_000  # bytes; the page only ever sends short texts


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status, data):
        self._send(status, json.dumps(data).encode("utf-8"), "application/json")

    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/api/customers":
            self._json(200, CUSTOMERS)
        elif self.path == "/api/attacks":
            self._json(200, PRESETS)
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/run":
            return self._json(404, {"error": "not found"})
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY:
            return self._json(413, {"error": "too long"})
        try:
            data = json.loads(self.rfile.read(length))
            lead = data.get("lead")
            if lead:
                lead = {k: str(lead.get(k, "")) for k in ("company", "email", "notes")}
            sides = run_attack(str(data.get("message", "")), data.get("customer_id") or None, lead)
        except (ValueError, KeyError, AttributeError):
            return self._json(400, {"error": "bad request"})
        self._json(200, sides)

    def log_message(self, *args):  # keep the terminal quiet
        pass


def main(port=8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)  # this computer only
    print(f"Red Team Arena: http://127.0.0.1:{port}  (Ctrl+C to stop)")
    server.serve_forever()


if __name__ == "__main__":
    main()
