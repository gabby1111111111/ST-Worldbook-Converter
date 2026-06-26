from __future__ import annotations

import re
from datetime import datetime, timezone


_SLUG_RE = re.compile(r"[^a-z0-9]+")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(value: str) -> str:
    text = value.strip().lower()
    text = _SLUG_RE.sub("-", text)
    return text.strip("-") or "project"


def dedupe_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        value = item.strip()
        if not value or value in seen:
            continue
        seen.add(value)
        result.append(value)
    return result


def compact_text(text: str, limit: int = 220) -> str:
    flattened = " ".join(part.strip() for part in text.splitlines() if part.strip())
    if len(flattened) <= limit:
        return flattened
    return flattened[: limit - 1].rstrip() + "…"

