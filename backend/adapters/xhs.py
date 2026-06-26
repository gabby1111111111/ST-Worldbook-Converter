from __future__ import annotations

import re

from ..models import Document, DocumentSection, EntryKind, Material, MaterialKind
from ..utils import compact_text, dedupe_preserve_order

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
_HASHTAG_RE = re.compile(r"#([A-Za-z0-9_\-\u4e00-\u9fff]+)")


def parse_plain_text_document(material: Material) -> Document:
    paragraphs = [block.strip() for block in re.split(r"\n\s*\n", material.raw_text.strip()) if block.strip()]
    if not paragraphs:
        paragraphs = [material.raw_text.strip()]

    sections: list[DocumentSection] = []
    for index, paragraph in enumerate(paragraphs, start=1):
        title = _paragraph_title(paragraph, index)
        sections.append(
            DocumentSection(
                title=title,
                body=paragraph,
                kind=EntryKind.SEGMENT,
                metadata={"source": "text"},
            )
        )

    metadata = {
        "source": "text",
        "paragraph_count": len(sections),
    }
    return Document(
        id="",
        material_id=material.id,
        title=material.title or _infer_title(material.raw_text),
        kind=MaterialKind.TEXT,
        summary=compact_text(material.raw_text, limit=260),
        sections=sections,
        metadata=metadata,
    )


def parse_xhs_text(material: Material) -> Document:
    text = material.raw_text.strip()
    title = material.title or _infer_title(text)
    paragraphs = [block.strip() for block in re.split(r"\n\s*\n", text) if block.strip()]
    if not paragraphs:
        paragraphs = [text]

    hashtags = dedupe_preserve_order(_HASHTAG_RE.findall(text))
    sections: list[DocumentSection] = []
    for index, paragraph in enumerate(paragraphs, start=1):
        section_title = _paragraph_title(paragraph, index)
        sections.append(
            DocumentSection(
                title=section_title,
                body=paragraph,
                kind=EntryKind.SEGMENT,
                metadata={"source": "xhs"},
            )
        )

    metadata = {
        "source": "xhs",
        "hashtags": hashtags,
        "paragraph_count": len(sections),
    }
    return Document(
        id="",
        material_id=material.id,
        title=title,
        kind=MaterialKind.XHS,
        summary=compact_text(text, limit=260),
        sections=sections,
        metadata=metadata,
    )


def _infer_title(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        heading = _HEADING_RE.match(stripped)
        if heading:
            return heading.group(2).strip()
        return compact_text(stripped, limit=80)
    return "Material"


def _paragraph_title(paragraph: str, index: int) -> str:
    first_line = paragraph.splitlines()[0].strip()
    first_line = re.sub(r"^[-*+]\s+", "", first_line)
    first_line = re.sub(r"^#{1,6}\s+", "", first_line)
    title = compact_text(first_line, limit=60)
    return title or f"Section {index}"

