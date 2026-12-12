"""Supervise fixed diagnostic workers without giving them the GitHub token."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from time import monotonic


class WorkerCancelled(Exception):
    """The deadline or stop interrupted a diagnostic."""


class WorkerUncertain(RuntimeError):
    """The worker's termination could not be confirmed."""


ENV_NAMES = {"SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "PATH", "TEMP", "TMP",
             "USERPROFILE", "LOCALAPPDATA", "HOMEDRIVE", "HOMEPATH"}


def worker_environment(environ=None):
    source = os.environ if environ is None else environ
    return {key: value for key, value in source.items() if key.upper() in ENV_NAMES}


def terminate_worker(process):
    if process.poll() is not None:
        return
    try:
        process.kill()
    except OSError:
        pass
    try:
        process.wait(timeout=3)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise WorkerUncertain("Diagnostic worker termination unconfirmed") from exc


def wait_for_worker(process, stopped, deadline):
    try:
        while True:
            remaining = deadline - monotonic()
            if remaining <= 0 or stopped():
                raise WorkerCancelled()
            try:
                code = process.wait(timeout=min(0.2, remaining))
            except subprocess.TimeoutExpired:
                continue
            if monotonic() >= deadline or stopped() or code == 124:
                raise WorkerCancelled()
            return code
    finally:
        terminate_worker(process)


def run_worker(root, spec, context):
    """Only a locally registered diagnostic ID is passed to the child."""
    from .registry import SPECS
    from .report_contract import validate_measurements

    if SPECS.get(spec.identifier) is not spec:
        raise ValueError("Unknown diagnostic worker")
    context.guard()
    deadline = monotonic() + spec.maximum_seconds
    with tempfile.TemporaryFile(mode="w+b") as output:
        process = subprocess.Popen(
            [sys.executable, "-E", "-s", "-m", "jarvis.test_agent.worker", spec.identifier],
            cwd=str(Path(root).resolve()), env=worker_environment(),
            stdin=subprocess.PIPE, stdout=output, stderr=subprocess.DEVNULL,
            close_fds=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            code = wait_for_worker(process, context.stopped, deadline)
            if code != 0:
                raise ValueError("Diagnostic worker failed")
            output.seek(0)
            data = output.read(9001)
            if len(data) > 9000:
                raise ValueError("Diagnostic worker output exceeded limit")
            value = json.loads(data.decode("utf-8"))
            validate_measurements(spec.identifier, value)
            context.guard()
            return value
        finally:
            if process.stdin is not None:
                process.stdin.close()
