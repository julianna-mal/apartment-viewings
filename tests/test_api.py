import json
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from src.api import make_server


class APITests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "test.sqlite3"
        self.start()

    def start(self):
        now = datetime(2030, 1, 1, 9, tzinfo=timezone.utc)
        self.server = make_server(self.path, port=0, clock=lambda: now)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def tearDown(self):
        self.stop()

    def call(self, route, data=None):
        if data is None:
            request = Request(self.url + route)
        else:
            request = Request(self.url + route, json.dumps(data).encode(), {
                "Content-Type": "application/json"
            }, method="POST")
        try:
            response = urlopen(request, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            return response.status, json.load(response)

    def test_http_success_conflict_and_restart(self):
        code, slots = self.call("/apartments/1/slots")
        self.assertEqual(code, 200)
        self.assertEqual([s["id"] for s in slots], [1, 3])
        code, empty = self.call("/apartments/2/slots")
        self.assertEqual((code, empty), (200, []))
        code, request = self.call("/viewing-requests", {"tenant_id": 1, "viewing_slot_id": 1})
        self.assertEqual(code, 201)
        self.assertEqual(request["status"], "Requested")
        self.assertEqual(
            self.call("/viewing-requests", {"tenant_id": 2, "viewing_slot_id": 1})[0], 409)
        self.assertEqual(
            self.call("/viewing-requests", {"tenant_id": 1, "viewing_slot_id": 2})[0], 422)
        self.assertEqual(self.call("/viewing-requests/2")[0], 404)
        self.stop()
        self.start()
        self.assertEqual(self.call("/viewing-requests/" + str(request["id"])), (200, request))

    def test_invalid_json_fields(self):
        self.assertEqual(self.call("/viewing-requests", {"tenant_id": True})[0], 400)


if __name__ == "__main__":
    unittest.main()
