import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from src.db import connect, initialize
from src.viewings import DomainError, ViewingService


class ViewingTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "test.sqlite3"
        self.now = datetime(2030, 1, 1, 9, tzinfo=timezone.utc)
        initialize(self.path, self.now)
        self.service = ViewingService(self.path, lambda: self.now)

    def request(self, slot=1, tenant=1):
        return self.service.request_viewing(tenant, slot)

    def count_requests(self):
        with closing(connect(self.path)) as db:
            return db.execute("SELECT COUNT(*) FROM viewing_requests").fetchone()[0]

    def events(self):
        with closing(connect(self.path)) as db:
            return db.execute("SELECT COUNT(*) FROM calendar_events").fetchone()[0]

    def assert_refused(self, status, function, *args):
        with self.assertRaises(DomainError) as error:
            function(*args)
        self.assertEqual(error.exception.status, status)

    def test_success_and_persistence(self):
        request = self.request()
        self.assertEqual(request["status"], "Requested")
        self.assertEqual(request["tenant_id"], 1)
        self.assertEqual(request["viewing_slot_id"], 1)
        restarted = ViewingService(self.path)
        self.assertEqual(restarted.get_request(request["id"]), request)

    def test_no_slots(self):
        self.assertEqual(self.service.available_slots(2), [])

    def test_occupied_slot_refused(self):
        self.request()
        self.assert_refused(409, self.request, 1, 2)
        self.assertEqual(self.count_requests(), 1)
        self.assertEqual([r["id"] for r in self.service.available_slots(1)], [3])

    def test_past_slot_refused(self):
        self.assert_refused(422, self.request, 2)
        self.assertEqual(self.count_requests(), 0)

    def test_unpublished_apartment_refused(self):
        self.assert_refused(404, self.request, 4)
        self.assert_refused(404, self.service.available_slots, 3)
        self.assertEqual(self.count_requests(), 0)

    def test_unknown_tenant_refused(self):
        self.assert_refused(404, self.request, 1, 99)

    def test_tc1_confirm_then_complete_after_end(self):
        rid = self.request()["id"]
        self.assertEqual(self.service.transition(rid, "confirm")["status"], "Confirmed")
        self.assertEqual(self.events(), 1)
        self.assert_refused(422, self.service.transition, rid, "complete")
        self.now += timedelta(days=1, minutes=31)
        self.assertEqual(self.service.transition(rid, "complete")["status"], "Completed")

    def test_tc2_cancel_then_confirm_refused(self):
        rid = self.request()["id"]
        self.assertEqual(self.service.transition(rid, "cancel")["status"], "Cancelled")
        self.assert_refused(409, self.service.transition, rid, "confirm")
        self.assertEqual(self.service.get_request(rid)["status"], "Cancelled")
        self.assertEqual(self.request(1, 2)["status"], "Requested")

    def test_tc3_cancel_after_start_refused(self):
        rid = self.request()["id"]
        self.service.transition(rid, "confirm")
        self.now += timedelta(days=1, minutes=1)
        self.assert_refused(422, self.service.transition, rid, "cancel")
        self.assertEqual(self.service.get_request(rid)["status"], "Confirmed")
        self.assertEqual(self.events(), 1)

    def test_tc4_reject_releases_slot(self):
        rid = self.request()["id"]
        self.assertEqual(self.service.transition(rid, "rejectViewing")["status"], "Rejected")
        self.assertEqual(self.request(1, 2)["status"], "Requested")

    def test_confirm_after_start_refused(self):
        rid = self.request()["id"]
        self.now += timedelta(days=1)
        self.assert_refused(422, self.service.transition, rid, "confirm")
        self.assertEqual(self.events(), 0)

    def test_cancel_confirmed_removes_calendar_event(self):
        rid = self.request()["id"]
        self.service.transition(rid, "confirm")
        self.assertEqual(self.events(), 1)
        self.assertEqual(self.service.transition(rid, "cancel")["status"], "Cancelled")
        self.assertEqual(self.events(), 0)

    def test_two_concurrent_requests_only_one_succeeds(self):
        def submit(tenant):
            try:
                self.request(1, tenant)
                return 201
            except DomainError as error:
                return error.status

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(submit, [1, 2])), [201, 409])
        self.assertEqual(self.count_requests(), 1)


if __name__ == "__main__":
    unittest.main()
