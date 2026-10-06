from __future__ import annotations

import json
from math import ceil


class ContextBudget:
    def __init__(self, max_chars=24000, max_records=40, max_token_equivalent=None):
        self.max_chars = max(1000, int(max_chars))
        self.max_records = max(1, int(max_records))
        default_tokens = max(1, self.max_chars // 4)
        self.max_token_equivalent = max(1, int(max_token_equivalent or default_tokens))
        self.last = {"characters": 0, "token_equivalent": 0, "records": 0, "omitted_records": 0}

    @staticmethod
    def size(record):
        encoded = json.dumps(record.model_context(), ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        characters = len(encoded)
        return characters, ceil(characters / 4)

    def select(self, records):
        chosen = []
        used_chars = 0
        used_tokens = 0
        omitted = 0
        for record in records:
            chars, tokens = self.size(record)
            if len(chosen) >= self.max_records:
                omitted += 1
                continue
            if used_chars + chars > self.max_chars or used_tokens + tokens > self.max_token_equivalent:
                omitted += 1
                continue
            chosen.append(record)
            used_chars += chars
            used_tokens += tokens
        self.last = {
            "characters": used_chars,
            "token_equivalent": used_tokens,
            "records": len(chosen),
            "omitted_records": omitted,
        }
        return tuple(chosen)

    def public(self):
        return {
            **self.last,
            "max_characters": self.max_chars,
            "max_token_equivalent": self.max_token_equivalent,
            "max_records": self.max_records,
        }
