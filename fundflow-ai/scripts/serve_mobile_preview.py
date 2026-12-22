"""Serve the Expo web export and the public market data routes for LAN testing."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

DIST = Path(__file__).resolve().parents[1] / "mobile" / "dist"
MARKET_ROUTES = {"/api/v1/market/overview", "/api/v1/market/history"}


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in {"/mobile-api/connect/", "/mobile-api/predict/"}:
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= 4096:
            self.send_error(413)
            return
        request = Request("http://127.0.0.1:8001" + path,
                          data=self.rfile.read(length), method="POST",
                          headers={"Authorization": self.headers.get("Authorization", ""),
                                   "Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=125) as response:
                data, status = response.read(), response.status
        except HTTPError as exc:
            data, status = exc.read(), exc.code
        except (URLError, TimeoutError):
            self.send_error(502, "Prediction Lab unavailable")
            return
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        request = urlsplit(self.path)
        if request.path not in MARKET_ROUTES:
            return super().do_GET()

        path = request.path + (f"?{request.query}" if request.query else "")
        try:
            with urlopen(f"http://127.0.0.1:8000{path}", timeout=8) as response:
                data = response.read()
        except (URLError, TimeoutError):
            self.send_error(502, "Market API unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8084, type=int)
    args = parser.parse_args()
    if not (DIST / "index.html").is_file():
        parser.error("Export the Expo web app to mobile/dist first")
    handler = partial(PreviewHandler, directory=str(DIST))
    with ThreadingHTTPServer((args.host, args.port), handler) as server:
        print(f"FundFlow mobile preview: http://{args.host}:{args.port}", flush=True)
        server.serve_forever()
