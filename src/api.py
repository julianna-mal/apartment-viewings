"""Local JSON/HTTP API. Start with python3 -m src.api."""
import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from .db import initialize
from .viewings import DomainError, ViewingService


def make_server(path, host="127.0.0.1", port=8000, clock=None):
    service = ViewingService(path, clock)
    initialize(path, service.clock())

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, payload):
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            try:
                route = urlsplit(self.path).path
                match = re.fullmatch(r"/apartments/(\d+)/slots", route)
                if match:
                    self.reply(200, service.available_slots(int(match[1])))
                    return
                match = re.fullmatch(r"/viewing-requests/(\d+)", route)
                if match:
                    self.reply(200, service.get_request(int(match[1])))
                    return
                self.reply(404, {"error": "Route not found"})
            except DomainError as exc:
                self.reply(exc.status, {"error": str(exc)})

        def do_POST(self):
            try:
                route = urlsplit(self.path).path
                if route == "/viewing-requests":
                    try:
                        length = int(self.headers.get("Content-Length", "0"))
                        if not 0 < length <= 16384:
                            raise ValueError("Invalid body size")
                        data = json.loads(self.rfile.read(length))
                        if not isinstance(data, dict):
                            raise ValueError("Expected JSON object")
                        tenant = data["tenant_id"]
                        slot = data["viewing_slot_id"]
                        if type(tenant) is not int or type(slot) is not int or min(tenant, slot) <= 0:
                            raise ValueError("Invalid IDs")
                    except (ValueError, KeyError, UnicodeError):
                        self.reply(400, {"error": "Provide positive integer tenant_id and viewing_slot_id"})
                        return
                    self.reply(201, service.request_viewing(tenant, slot))
                    return
                match = re.fullmatch(r"/viewing-requests/(\d+)/(confirm|rejectViewing|cancel|complete)", route)
                if match:
                    self.reply(200, service.transition(int(match[1]), match[2]))
                    return
                self.reply(404, {"error": "Route not found"})
            except DomainError as exc:
                self.reply(exc.status, {"error": str(exc)})

    return ThreadingHTTPServer((host, port), Handler)


def main():
    parser = argparse.ArgumentParser(description="Apartment Viewings API")
    parser.add_argument("--db", default="apartment_viewings.sqlite3")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with make_server(args.db, port=args.port) as server:
        print(f"Apartment Viewings API: http://127.0.0.1:{args.port}", flush=True)
        print(f"SQLite database: {args.db}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")


if __name__ == "__main__":
    main()
