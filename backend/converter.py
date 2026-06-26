from __future__ import annotations

import re

from .models import Document, EntryKind, WorldbookEntry
from .utils import compact_text, dedupe_preserve_order


def generate_entries(document: Document, starting_uid: int = 0) -> list[WorldbookEntry]:
    entries: list[WorldbookEntry] = []
    uid = starting_uid

    entries.append(
        WorldbookEntry(
            uid=uid,
            key=dedupe_preserve_order([document.title]),
            keysecondary=[],
            comment=f"Overview for {document.title}",
            content=document.summary or compact_text(document.title, limit=120),
            kind=EntryKind.OVERVIEW,
            order=200,
            displayIndex=uid,
            source_document_id=document.id,
        )
    )
    uid += 1

    for index, section in enumerate(document.sections, start=1):
        section_keys = dedupe_preserve_order([document.title, section.title])
        entries.append(
            WorldbookEntry(
                uid=uid,
                key=section_keys,
                keysecondary=[],
                comment=_section_comment(section, index),
                content=section.body.strip(),
                kind=EntryKind.SEGMENT,
                order=150,
                displayIndex=uid,
                source_document_id=document.id,
            )
        )
        uid += 1

        for fact in _extract_facts(section.body):
            entries.append(
                WorldbookEntry(
                    uid=uid,
                    key=dedupe_preserve_order([document.title, _fact_subject(fact)]),
                    keysecondary=[],
                    comment=f"Fact extracted from {section.title}",
                    content=fact,
                    kind=EntryKind.FACT,
                    order=120,
                    displayIndex=uid,
                    source_document_id=document.id,
                )
            )
            uid += 1

    entries.append(
        WorldbookEntry(
            uid=uid,
            key=dedupe_preserve_order([document.title, "discussion", "hook"]),
            keysecondary=[],
            comment=f"Conversation hook for {document.title}",
            content=_discussion_hook(document),
            kind=EntryKind.DISCUSSION_HOOK,
            order=80,
            displayIndex=uid,
            source_document_id=document.id,
        )
    )
    return entries


def _section_comment(section, index: int) -> str:
    if section.timestamp:
        return f"{section.title} @ {section.timestamp}"
    return f"Section {index}: {section.title}"


def _extract_facts(text: str) -> list[str]:
    facts: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        normalized = re.sub(r"^\s*[-*+]\s+", "", line)
        if ":" in normalized or "：" in normalized:
            facts.append(normalized)
            continue
        if len(normalized) <= 120 and (" 是 " in normalized or normalized.endswith("。")):
            facts.append(normalized)
    return dedupe_preserve_order(facts)[:3]


def _fact_subject(fact: str) -> str:
    for separator in (":", "：", "是"):
        if separator in fact:
            subject = fact.split(separator, 1)[0].strip()
            if subject:
                return subject
    return "fact"


def _discussion_hook(document: Document) -> str:
    if document.sections:
        anchor = document.sections[0].title
        return f"What details about {document.title} become most useful when discussing {anchor}?"
    return f"What stands out most about {document.title}?"

