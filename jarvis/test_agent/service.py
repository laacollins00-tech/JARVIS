"""One-at-a-time, idempotent execution of authorized GitHub test issues."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from jarvis.configuration import Configuration
from jarvis.errors import FoundationError
from time import monotonic, sleep

from .ledger import Ledger
from .protocol import RejectedRequest, candidate, parse_issue
from .registry import SPECS
from .report_contract import validate_measurements
from .tests_builtin import Cancelled, TestContext
from .worker_runner import run_worker, WorkerCancelled, WorkerUncertain


def policy_allows_model(root):
    """Read the dashboard's authoritative Stop state without modifying it.

    Dashboard resolves its configured database relative to
    .runtime/dashboard/config.json. Never infer a different path and never
    initialize a replacement database when the actual controls are missing.
    """
    try:
        root = Path(root).resolve()
        config = root / ".runtime" / "dashboard" / "config.json"
        configuration = Configuration.load(config)
        path = configuration.database
        expected = (root / ".runtime" / "dashboard" /
                    ".runtime" / "foundation.sqlite3").resolve()
        if path != expected or not path.is_file():
            return False
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=3)) as db:
            control = db.execute(
                "SELECT stopped FROM policy_control WHERE id=1"
            ).fetchone()
            return control is not None and control[0] == 0
    except (FoundationError, sqlite3.Error, OSError, ValueError):
        return False


def iso_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


class Agent:
    def __init__(self, *, root, config, client, log=print, clock=monotonic, runner=run_worker):
        self.root = Path(root)
        self.config = config
        self.client = client
        self.log = log
        self.clock = clock
        self.runner = runner
        self._worker_uncertain = False
        self.ledger = Ledger(root)
        self.stopfile = self.root / ".runtime" / "test-agent" / "STOP"

    def stopped(self):
        return self._worker_uncertain or self.stopfile.exists()

    def _report(self, number):
        record = self.ledger.get(number)
        if record["state"] != "report_pending" or self.stopped():
            return
        if not self.client.has_result_comment(number, expected=record["report"]):
            self.client.post_report(number, record["report"])
        self.ledger.set(number, {"state": "reported",
                                 "nonce": record.get("nonce"),
                                 "report": record["report"]})

    def _finalize(self, number, nonce, report):
        self.ledger.set(number, {"state": "report_pending",
                                 "nonce": nonce, "report": report})
        self._report(number)

    def _run(self, request):
        spec = SPECS[request.test_id]
        started_at = iso_now()
        begun = self.clock()
        self.ledger.set(request.issue_number, {
            "state": "started", "nonce": request.nonce,
            "test_id": request.test_id, "started_at": started_at})
        result = {"status": "failed", "error": "test_error"}
        def disallowed():
            return (self.stopped() or (self.clock() - begun > spec.maximum_seconds)
                    or (spec.touches_model and not policy_allows_model(self.root)))
        try:
            if self.stopped() or self.clock() - begun > spec.maximum_seconds:
                raise Cancelled()
            if spec.touches_model and not policy_allows_model(self.root):
                result = {"status": "blocked", "error": "jarvis_persistent_stop_or_unavailable"}
            else:
                context = TestContext(self.root, disallowed, report=self.log)
                measurements = self.runner(self.root, spec, context)
                if disallowed():
                    raise Cancelled()
                validate_measurements(request.test_id, measurements)
                result = {"status": "completed", "measurements": measurements}
                # Reject malformed/unbounded plugin reports rather than posting secrets.
                serialized = json.dumps(result["measurements"], allow_nan=False)
                if len(serialized) > 9000:
                    raise ValueError("Plugin report exceeded output limit")
        except WorkerUncertain:
            # Do not accept another request until a local operator checks the worker.
            self._worker_uncertain = True
            try:
                self.stopfile.touch(exist_ok=True)
            except OSError:
                self.log("Unable to persist Stop marker; agent suspended for local review.")
            result = {"status": "uncertain", "error": "worker_termination_uncertain"}
        except (Cancelled, WorkerCancelled):
            result = {"status": "cancelled", "error": "local_agent_stopped_or_deadline"}
        except Exception:
            # No exception message or traceback crosses the GitHub boundary.
            result = {"status": "failed", "error": "test_error"}
        return {
            "schema": 1, "issue_number": request.issue_number,
            "test_id": request.test_id, "nonce": request.nonce,
            "agent_target": request.target,
            "started_at": started_at, "finished_at": iso_now(),
            "elapsed_s": round(self.clock() - begun, 2),
            "result": result, "automatic_retry": False,
            "untrusted_test_code_executed": False,
        }

    def cycle(self):
        """Flush pending results then run at most one new test."""
        if self.stopped():
            self.log("Local STOP marker active. No tests or GitHub requests executed.")
            return False
        self.client.verify_repository()
        for key, item in list(self.ledger.records.items()):
            if item["state"] == "started":
                # Reboot/crash may have interrupted execution: never rerun.
                report = {"schema": 1, "issue_number": int(key),
                          "test_id": item.get("test_id", "unknown"),
                          "nonce": item.get("nonce"),
                          "agent_target": self.config["target"],
                          "result": {"status": "uncertain",
                                     "error": "agent_interrupted_no_replay"},
                          "automatic_retry": False}
                self.ledger.set(int(key), {
                    "state": "report_pending", "nonce": item.get("nonce"),
                    "report": report})
            if self.ledger.get(int(key))["state"] == "report_pending":
                self._report(int(key))
            if self.stopped():
                return False
        candidates = self.client.open_issues()
        authors = {a.lower() for a in self.config["authors"]}
        for issue in sorted(candidates, key=lambda entry: entry.get("number", 0)):
            if self.stopped():
                return False
            if not candidate(issue, authors):
                continue
            number = issue["number"]
            if self.ledger.get(number):
                continue
            try:
                req = parse_issue(issue, authors=authors,
                                  target=self.config["target"],
                                  known_tests=SPECS)
            except RejectedRequest as exc:
                code = str(exc)
                if code == "wrong_target":
                    continue
                report = {"schema": 1, "issue_number": number,
                          "agent_target": self.config["target"],
                          "result": {"status": "rejected", "error": code},
                          "automatic_retry": False}
                self._finalize(number, None, report)
                return True
            if self.client.has_result_comment(number, request=req):
                self.ledger.set(number, {"state": "reported", "nonce": req.nonce,
                                         "report": {"previous_result": True}})
                continue
            if any(item.get("nonce") == req.nonce for item in self.ledger.records.values()):
                report = {"schema": 1, "issue_number": number,
                          "agent_target": self.config["target"],
                          "test_id": req.test_id, "nonce": req.nonce,
                          "result": {"status": "rejected", "error": "duplicate_nonce"},
                          "automatic_retry": False}
                self._finalize(number, req.nonce, report)
                return True
            report = self._run(req)
            self._finalize(number, req.nonce, report)
            return True
        return False

    def serve(self, pause=sleep):
        self.log("JARVIS Test Agent enabled. GitHub Issues queue only.")
        while not self.stopped():
            try:
                self.cycle()
            except (OSError, ValueError, RuntimeError) as exc:
                self.log("GitHub agent cycle unavailable: " + type(exc).__name__)
            for _ in range(self.config["poll_seconds"]):
                if self.stopped():
                    return
                pause(1)
