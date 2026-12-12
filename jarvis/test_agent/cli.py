"""Operator-run CLI. GitHub token must never be supplied on the command line."""
import argparse
import json
import os
from pathlib import Path

from .github_issues import GithubIssueClient
from .lock import single_agent
from .protocol import validate_configuration
from .registry import SPECS
from .service import Agent

ROOT = Path(__file__).resolve().parents[2]


def main(argv=None):
    parser = argparse.ArgumentParser(description="JARVIS allowlisted GitHub test runner")
    parser.add_argument("action", choices=("list", "once", "run"))
    args = parser.parse_args(argv)
    if args.action == "list":
        for spec in SPECS.values():
            print(f"{spec.identifier}: {spec.description} (max {spec.maximum_seconds}s)")
        return 0
    config_path = ROOT / ".runtime" / "test-agent" / "config.json"
    if not config_path.is_file():
        print("JARVIS agent not installed. Run Setup Test Agent.ps1.")
        return 1
    try:
        config = validate_configuration(json.loads(config_path.read_text(encoding="utf-8-sig")))
        token = os.environ.get("JARVIS_TEST_AGENT_TOKEN")
        if not token:
            print("GitHub Issues token is unavailable. Use Start Test Agent.cmd.")
            return 1
        client = GithubIssueClient(token, allow_public_reports=config.get("allow_public_reports", False))
        with single_agent(ROOT):
            agent = Agent(root=ROOT, config=config, client=client)
            if agent.stopped():
                print("Local STOP marker is active. Use Resume Test Agent.cmd on this PC.")
                return 1
            if args.action == "once":
                agent.cycle()
            else:
                agent.serve()
        return 0
    except (OSError, ValueError, RuntimeError) as error:
        print("JARVIS Test Agent unavailable:", type(error).__name__)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
