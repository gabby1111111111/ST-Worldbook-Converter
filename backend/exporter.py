from __future__ import annotations

from .models import Project, WorldbookEntry


def build_worldbook_payload(project: Project, entries: list[WorldbookEntry]) -> dict:
    ordered_entries = sorted(entries, key=lambda entry: (entry.order, entry.uid))
    return {
        "name": project.title,
        "description": project.description,
        "entries": {str(entry.uid): entry.to_worldinfo_record() for entry in ordered_entries},
    }

