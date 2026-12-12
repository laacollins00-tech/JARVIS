"""Synthetic, local-only tests for the redacted Git exposure scanner."""
import io
import unittest

from tools.audit_repository_exposure import scan_stream, CHUNK


def object_frame(data, oid="a" * 40):
    return f"{oid} blob {len(data)}\n".encode("ascii") + data + b"\n"


class RepositoryExposureTests(unittest.TestCase):
    def test_clean_object(self):
        self.assertEqual(scan_stream(io.BytesIO(object_frame(b"ordinary text"))),
                         ({"blob": 1}, {}))

    def test_boundary_spanning_indicator(self):
        value = b"ghp_" + b"A" * 36
        data = b" " * (CHUNK - 10) + value
        counts, findings = scan_stream(io.BytesIO(object_frame(data)))
        self.assertEqual(counts, {"blob": 1})
        self.assertEqual(findings, {"a" * 40: ["github_token"]})
        self.assertNotIn(value.decode(), str(findings))

    def test_incomplete_object_refuses_success(self):
        with self.assertRaises(ValueError):
            scan_stream(io.BytesIO(object_frame(b"content")[:-3]))


if __name__ == "__main__":
    unittest.main()
