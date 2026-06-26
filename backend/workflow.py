from __future__ import annotations

from pathlib import Path
from typing import Any

from .adapters.bilinote import parse_bilinote_markdown
from .adapters.xhs import parse_plain_text_document, parse_xhs_text
from .converter import generate_entries
from .exporter import build_worldbook_payload
from .models import Document, Material, MaterialKind, Project, WorldbookEntry
from .storage import ProjectStore
from .utils import utc_now_iso


def create_project(store: ProjectStore, title: str, description: str = "") -> Project:
    return store.create_project(title=title, description=description)


def import_material(
    store: ProjectStore,
    project_id: str,
    kind: MaterialKind,
    title: str,
    raw_text: str,
    source_path: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Document:
    metadata = dict(metadata or {})
    material = Material(
        id=store.next_material_id(project_id),
        kind=kind,
        title=title,
        raw_text=raw_text,
        source_path=source_path,
        metadata=metadata,
        created_at=utc_now_iso(),
    )
    store.add_material(project_id, material)
    document = _parse_material(material)
    document.id = store.next_document_id(project_id)
    store.save_documents(project_id, [*store.load_documents(project_id), document])
    return document


def generate_project_entries(store: ProjectStore, project_id: str) -> list[WorldbookEntry]:
    documents = store.load_documents(project_id)
    entries: list[WorldbookEntry] = []
    for document in documents:
        entries.extend(generate_entries(document, starting_uid=len(entries)))
    store.save_entries(project_id, entries)
    return entries


def export_worldbook(store: ProjectStore, project_id: str, filename: str = "worldbook.json") -> dict[str, Any]:
    project = store.load_project(project_id)
    entries = store.load_entries(project_id)
    payload = build_worldbook_payload(project, entries)
    store.save_export(project_id, filename, payload)
    return payload


def list_project_summary(store: ProjectStore) -> list[dict[str, Any]]:
    return [
        {
            "id": project.id,
            "title": project.title,
            "description": project.description,
            "material_ids": project.material_ids,
            "created_at": project.created_at,
            "updated_at": project.updated_at,
        }
        for project in store.list_projects()
    ]


def _parse_material(material: Material) -> Document:
    if material.kind == MaterialKind.BILINOTE:
        return parse_bilinote_markdown(material)
    if material.kind == MaterialKind.XHS:
        return parse_xhs_text(material)
    return parse_plain_text_document(material)

