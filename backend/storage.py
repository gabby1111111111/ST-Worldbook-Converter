from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Document, Material, Project, WorldbookEntry
from .utils import slugify, utc_now_iso


class ProjectStore:
    def __init__(self, root: str | Path = "data/library") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def project_dir(self, project_id: str) -> Path:
        return self.root / project_id

    def _project_file(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "project.json"

    def _materials_dir(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "materials"

    def _documents_file(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "documents.json"

    def _entries_file(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "entries.json"

    def _exports_dir(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "exports"

    def create_project(self, title: str, description: str = "") -> Project:
        project_id = slugify(title)
        base_id = project_id
        suffix = 2
        while self.project_dir(project_id).exists():
            project_id = f"{base_id}-{suffix}"
            suffix += 1
        project = Project(
            id=project_id,
            title=title,
            description=description,
            created_at=utc_now_iso(),
            updated_at=utc_now_iso(),
        )
        self._ensure_project_dirs(project_id)
        self.save_project(project)
        self.save_documents(project_id, [])
        self.save_entries(project_id, [])
        return project

    def _ensure_project_dirs(self, project_id: str) -> None:
        self.project_dir(project_id).mkdir(parents=True, exist_ok=True)
        self._materials_dir(project_id).mkdir(parents=True, exist_ok=True)
        self._exports_dir(project_id).mkdir(parents=True, exist_ok=True)

    def save_project(self, project: Project) -> None:
        self._ensure_project_dirs(project.id)
        self._project_file(project.id).write_text(
            json.dumps(project.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load_project(self, project_id: str) -> Project:
        data = json.loads(self._project_file(project_id).read_text(encoding="utf-8"))
        return Project.from_dict(data)

    def list_projects(self) -> list[Project]:
        projects: list[Project] = []
        for file_path in sorted(self.root.glob("*/project.json")):
            data = json.loads(file_path.read_text(encoding="utf-8"))
            projects.append(Project.from_dict(data))
        return projects

    def resolve_project_id(self, project_ref: str) -> str:
        if self._project_file(project_ref).exists():
            return project_ref
        normalized = project_ref.strip().lower()
        for project in self.list_projects():
            if project.title.strip().lower() == normalized:
                return project.id
        slug = slugify(project_ref)
        if self._project_file(slug).exists():
            return slug
        raise FileNotFoundError(f"Project not found: {project_ref}")

    def add_material(self, project_id: str, material: Material) -> Material:
        project = self.load_project(project_id)
        self._ensure_project_dirs(project_id)
        material_path = self._materials_dir(project_id) / f"{material.id}.json"
        material_path.write_text(json.dumps(material.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        if material.id not in project.material_ids:
            project.material_ids.append(material.id)
            project.updated_at = utc_now_iso()
            self.save_project(project)
        return material

    def list_materials(self, project_id: str) -> list[Material]:
        materials: list[Material] = []
        materials_dir = self._materials_dir(project_id)
        if not materials_dir.exists():
            return materials
        for file_path in sorted(materials_dir.glob("*.json")):
            data = json.loads(file_path.read_text(encoding="utf-8"))
            materials.append(Material.from_dict(data))
        return materials

    def save_documents(self, project_id: str, documents: list[Document]) -> None:
        self._ensure_project_dirs(project_id)
        payload = [document.to_dict() for document in documents]
        self._documents_file(project_id).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        project = self.load_project(project_id)
        project.updated_at = utc_now_iso()
        self.save_project(project)

    def load_documents(self, project_id: str) -> list[Document]:
        file_path = self._documents_file(project_id)
        if not file_path.exists():
            return []
        data = json.loads(file_path.read_text(encoding="utf-8"))
        return [Document.from_dict(item) for item in data]

    def save_entries(self, project_id: str, entries: list[WorldbookEntry]) -> None:
        self._ensure_project_dirs(project_id)
        payload = [entry.to_dict() for entry in entries]
        self._entries_file(project_id).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        project = self.load_project(project_id)
        project.updated_at = utc_now_iso()
        self.save_project(project)

    def load_entries(self, project_id: str) -> list[WorldbookEntry]:
        file_path = self._entries_file(project_id)
        if not file_path.exists():
            return []
        data = json.loads(file_path.read_text(encoding="utf-8"))
        return [WorldbookEntry.from_dict(item) for item in data]

    def save_export(self, project_id: str, filename: str, payload: dict[str, Any]) -> Path:
        self._ensure_project_dirs(project_id)
        export_path = self._exports_dir(project_id) / filename
        export_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return export_path

    def next_material_id(self, project_id: str) -> str:
        project = self.load_project(project_id)
        material_id = f"material-{project.next_material_index:04d}"
        project.next_material_index += 1
        project.updated_at = utc_now_iso()
        self.save_project(project)
        return material_id

    def next_document_id(self, project_id: str) -> str:
        project = self.load_project(project_id)
        document_id = f"document-{project.next_document_index:04d}"
        project.next_document_index += 1
        project.updated_at = utc_now_iso()
        self.save_project(project)
        return document_id

    def next_entry_id(self, project_id: str) -> int:
        project = self.load_project(project_id)
        entry_id = project.next_entry_index
        project.next_entry_index += 1
        project.updated_at = utc_now_iso()
        self.save_project(project)
        return entry_id
