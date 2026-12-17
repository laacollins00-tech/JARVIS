"""Concurrent initialization must never expose partially written JSON."""
import json
from pathlib import Path
import tempfile
import threading
import unittest

from jarvis.dashboard import _publish_initial_json


class InitializationTests(unittest.TestCase):
    def test_concurrent_publishers_leave_complete_immutable_document(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "init.json"
            barrier = threading.Barrier(8)
            errors = []
            def create(index):
                try:
                    barrier.wait(timeout=5)
                    _publish_initial_json(path, {"index": index})
                    data = json.loads(path.read_text(encoding="utf-8"))
                    self.assertIn(data["index"], range(8))
                except Exception as exc:
                    errors.append(exc)
            threads = [threading.Thread(target=create, args=(index,)) for index in range(8)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=10)
            self.assertFalse(any(t.is_alive() for t in threads))
            self.assertFalse(errors)
            established = path.read_bytes()
            _publish_initial_json(path, {"index": 999})
            self.assertEqual(path.read_bytes(), established)
            self.assertEqual(list(path.parent.iterdir()), [path])

    def test_existing_malformed_control_not_silently_repaired(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "init.json"
            path.write_text("incomplete", encoding="utf-8")
            _publish_initial_json(path, {"replacement": True})
            self.assertEqual(path.read_text(encoding="utf-8"), "incomplete")
