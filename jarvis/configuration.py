import hashlib
from dataclasses import dataclass
from pathlib import Path

from .contracts import canonical, fields, strict_json
from .errors import FoundationError


@dataclass(frozen=True)
class Configuration:
    root: Path
    database: Path
    fingerprint: str
    effective_json: str

    @classmethod
    def load(cls, path):
        path = Path(path).resolve()
        try:
            if path.stat().st_size > 16384:
                raise FoundationError("configuration", "Configuration exceeds the supported size.")
            value = strict_json(path.read_text(encoding="utf-8-sig"))
            fields(value, "schema_version environment database")
            if (type(value["schema_version"]) is not int or value["schema_version"] != 1
                    or value["environment"] != "synthetic"
                    or value["database"] != ".runtime/foundation.sqlite3"):
                raise FoundationError("configuration", "Only schema 1 and the synthetic local database are supported.")
        except (OSError, UnicodeError) as exc:
            raise FoundationError("configuration", "Configuration is missing or unreadable.") from exc
        except FoundationError as exc:
            raise FoundationError("configuration", str(exc)) from exc
        database = (path.parent / value["database"]).resolve()
        if database.parent != path.parent / ".runtime":
            raise FoundationError("configuration", "Database must stay in this configuration's local runtime directory.")
        encoded = canonical(value)
        return cls(path.parent, database, hashlib.sha256(encoded.encode()).hexdigest(), encoded)

    def public(self):
        return {"fingerprint": self.fingerprint, "effective": strict_json(self.effective_json)}
