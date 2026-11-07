"""Durable at-most-once execution ledger; never automatically replay a test."""
import json
import os
from pathlib import Path


class Ledger:
    def __init__(self, root):
        self.path = Path(root) / ".runtime" / "test-agent" / "ledger.json"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.exists():
            self.records = json.loads(self.path.read_text(encoding="utf-8"))
        else:
            self.records = {}
        if type(self.records) is not dict:
            raise ValueError("Invalid local agent ledger")
        if len(self.records) > 5000:
            raise ValueError("Local test ledger is full; operator maintenance required")

    def get(self, number):
        return self.records.get(str(number))

    def set(self, number, record):
        if (type(number) is not int or number < 1
                or type(record) is not dict or record.get("state")
                not in {"started", "report_pending", "reported"}):
            raise ValueError("Invalid test ledger update")
        self.records[str(number)] = record
        self.flush()

    def flush(self):
        target = self.path
        staged = target.with_suffix(".new")
        content = json.dumps(self.records, sort_keys=True, indent=2, allow_nan=False)
        if len(content) > 3000000:
            raise ValueError("Local test ledger exceeds safe size")
        with staged.open("w", encoding="utf-8") as stream:
            stream.write(content + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staged, target)
