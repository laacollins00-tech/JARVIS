import argparse
import json
from pathlib import Path
import sys

from .configuration import Configuration
from .errors import FoundationError


def output(value, stream=None):
    print(json.dumps(value, indent=2, ensure_ascii=True), file=stream or sys.stdout)


def main(argv=None):
    parser = argparse.ArgumentParser(description="JARVIS synthetic foundation shell")
    parser.add_argument("--config", default=str(Path(__file__).resolve().parents[1] / "config.json"))
    parser.add_argument("--command", nargs="+", help="Run one command and exit")
    args = parser.parse_args(argv)
    runtime = None
    try:
        try:
            import sqlite3
            from .runtime import Runtime
        except ImportError as exc:
            raise FoundationError("dependency", "Required SQLite runtime is unavailable.") from exc
        config = Configuration.load(args.config)
        try:
            runtime = Runtime(config)
            if args.command:
                output({"shutdown": "clean"} if args.command == ["quit"] else runtime.execute(args.command))
                return 0
            output(runtime.status())
            while True:
                try:
                    line = input("jarvis> ")
                    if not line.strip():
                        continue
                    words = line.split()
                    if words == ["quit"]:
                        break
                    output(runtime.execute(words))
                except FoundationError as exc:
                    output(exc.result())
            output({"shutdown": "clean"})
            return 0
        except sqlite3.Error as exc:
            raise FoundationError("storage", "Database operation failed; do not retry uncertain writes automatically.", "unknown") from exc
    except (EOFError, KeyboardInterrupt):
        output({"shutdown": "interrupted", "automatic_resume": False})
        return 130
    except FoundationError as exc:
        output(exc.result(), sys.stderr)
        return 2
    except OSError:
        output({"error": "filesystem", "message": "Local storage is unavailable.", "automatic_retry": False}, sys.stderr)
        return 2
    finally:
        if runtime is not None:
            runtime.close()


if __name__ == "__main__":
    sys.exit(main())
