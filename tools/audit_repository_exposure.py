"""Read-only local Git object scan. Never prints matched text or contacts a remote."""
import argparse
from collections import Counter
import json
import os
import re
import subprocess
import sys


RULES = {
    "github_token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,255}|github_pat_[A-Za-z0-9_]{40,255})\b",
    "openai_style_key": rb"\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,255}\b",
    "aws_access_key_id": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "private_key_header": rb"-----BEGIN (?:[A-Z0-9 ]{0,32} )?PRIVATE KEY-----",
    "credential_url": rb"\b(?:https?|postgres(?:ql)?|mysql|mongodb(?:\+srv)?):\/\/[^\s/:@]{1,100}:[^\s/@]{1,200}@",
    "windows_user_path": rb"[A-Za-z]:[\\/]+Users[\\/]+[^\\/\"'\s]{1,80}",
}
PATTERNS = {name: re.compile(pattern, re.IGNORECASE if name == "windows_user_path" else 0)
            for name, pattern in RULES.items()}
CHUNK = 65536
OVERLAP = 1024


def scan_stream(stream):
    """Read git batch framing, checking each local object without retaining contents."""
    findings = {}
    kinds = Counter()
    while True:
        header = stream.readline(512)
        if not header:
            break
        match = re.fullmatch(rb"([0-9a-f]{40}|[0-9a-f]{64}) (blob|tree|commit|tag) ([0-9]+)\n", header)
        if not match:
            raise ValueError("Invalid or missing Git object header")
        oid, kind, size = match.groups()
        remaining = int(size)
        hits = set()
        tail = b""
        while remaining:
            data = stream.read(min(remaining, CHUNK))
            if not data:
                raise ValueError("Truncated Git object")
            remaining -= len(data)
            window = tail + data
            for name, pattern in PATTERNS.items():
                if name not in hits and pattern.search(window):
                    hits.add(name)
            tail = window[-OVERLAP:]
        if stream.read(1) != b"\n":
            raise ValueError("Invalid Git object separator")
        kinds[kind.decode("ascii")] += 1
        if hits:
            findings[oid.decode("ascii")] = sorted(hits)
    return dict(kinds), findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show-object-ids", action="store_true",
                        help="Include matching object IDs for private local remediation")
    args = parser.parse_args(argv)
    env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_OPTIONAL_LOCKS": "0"}
    try:
        shallow = subprocess.run(["git", "rev-parse", "--is-shallow-repository"],
                                 env=env, capture_output=True, check=True, text=True).stdout.strip()
        if shallow not in {"true", "false"}:
            raise ValueError("Git repository state unavailable")
        proc = subprocess.Popen(["git", "--no-replace-objects", "cat-file", "--batch-all-objects",
                                 "--unordered", "--batch"], env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL)
        try:
            with proc.stdout:
                kinds, findings = scan_stream(proc.stdout)
            if proc.wait() != 0:
                raise ValueError("Git object enumeration did not complete")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    except (OSError, ValueError, subprocess.SubprocessError):
        print(json.dumps({"status": "incomplete", "reason": "local_git_scan_failed"}))
        return 2
    counts = Counter(name for names in findings.values() for name in names)
    result = {"status": "completed_local_object_scan", "shallow_checkout": shallow == "true",
              "objects_scanned": kinds, "objects_with_indicators": len(findings),
              "indicator_counts_by_object": dict(sorted(counts.items())),
              "limitations": ["heuristic indicators, not proof of active credentials",
                              "local Git objects only; no GitHub issue or artifact scan",
                              "does not certify absence of secrets or full remote history"]}
    if args.show_object_ids:
        result["matching_objects"] = findings
    print(json.dumps(result, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
