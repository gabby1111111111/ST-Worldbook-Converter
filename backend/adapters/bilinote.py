from __future__ import annotations

import re
from typing import Iterable

from ..models import Document, DocumentSection, EntryKind, Material, MaterialKind
from ..utils import compact_text

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_TIMESTAMP_RE = re.compile(r"(?P<timestamp>(?:\d{1,2}:)?\d{1,2}:\d{2}(?:\.\d+)?)")


def parse_bilinote_markdown(material: Material) -> Document:
    lines = material.raw_text.splitlines()
    sections: list[DocumentSection] = []
    current_title = material.title or "BiliNote"
    current_level = 1
    buffer: list[str] = []
    current_timestamp: str | None = None

    def flush() -> None:
        nonlocal buffer, current_timestamp
        body = "\n".join(line.rstrip() for line in buffer).strip()
        if not body:
            buffer = []
            current_timestamp = None
            return
        sections.append(
            DocumentSection(
                title=current_title,
                body=body,
                kind=EntryKind.SEGMENT,
                timestamp=current_timestamp,
                level=current_level,
                metadata={"source": "bilinote"},
            )
        )
        buffer = []
        current_timestamp = None

    for raw_line in lines:
        line = raw_line.rstrip()
        heading = _HEADING_RE.match(line)
        if heading:
            flush()
            current_level = len(heading.group(1))
            current_title = heading.group(2).strip()
            continue

        timestamp = _extract_timestamp(line)
        if timestamp and not buffer:
            current_timestamp = timestamp
        elif timestamp and buffer:
            flush()
            current_timestamp = timestamp

        buffer.append(line)

    flush()

    if not sections:
        sections = [
            DocumentSection(
                title=current_title,
                body=material.raw_text.strip(),
                kind=EntryKind.SEGMENT,
                metadata={"source": "bilinote"},
            )
        ]

    summary = compact_text(_strip_markdown(material.raw_text), limit=260)
    metadata = {
        "source": "bilinote",
        "section_count": len(sections),
    }
    return Document(
        id="",
        material_id=material.id,
        title=material.title or _infer_title(lines),
        kind=MaterialKind.BILINOTE,
        summary=summary,
        sections=sections,
        metadata=metadata,
    )


def _extract_timestamp(line: str) -> str | None:
    match = _TIMESTAMP_RE.search(line)
    if not match:
        return None
    return match.group("timestamp")


def _infer_title(lines: Iterable[str]) -> str:
    for line in lines:
        if not line.strip():
            continue
        heading = _HEADING_RE.match(line)
        if heading:
            return heading.group(2).strip()
        return compact_text(_strip_markdown(line), limit=80)
    return "BiliNote"


def _strip_markdown(text: str) -> str:
    cleaned: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            cleaned.append("")
            continue
        line = re.sub(r"^#{1,6}\s+", "", line)
        line = re.sub(r"^\s*[-*+]\s+", "", line)
        line = re.sub(r"`([^`]*)`", r"\1", line)
        cleaned.append(line)
    return "\n".join(cleaned)

