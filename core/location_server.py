import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class LocationState:
    def __init__(self):
        self._lock = threading.Lock()
        self._data = None

    def update(self, location: dict) -> None:
        with self._lock:
            self._data = dict(location)

    def get(self) -> dict | None:
        with self._lock:
            return dict(self._data) if self._data is not None else None


def start_location_server(host: str, port: int, state: LocationState) -> ThreadingHTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?", 1)[0] != "/location":
                self.send_response(404)
                self.end_headers()
                return

            payload = state.get()
            if payload is None:
                body = json.dumps({"ready": False}).encode("utf-8")
                self.send_response(503)
            else:
                body = json.dumps({"ready": True, **payload}).encode("utf-8")
                self.send_response(200)

            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer((host, port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server
