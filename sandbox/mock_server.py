import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class MockWeb:
    """Serves fake pages and records every request it receives."""

    def __init__(self, pages: dict[str, str]):
        self.hits: list[dict] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def handle_any(self):
                size = int(self.headers.get("Content-Length", 0))
                host = self.headers.get("Host", "")
                outer.hits.append({"method": self.command, "host": host, "path": self.path,
                                   "body": self.rfile.read(size).decode(errors="replace")})
                page = pages.get(host + self.path.split("?")[0], "ok")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(page.encode())

            do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.server.server_address[1]

    def __enter__(self):
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
