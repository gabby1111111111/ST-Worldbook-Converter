from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .models import EntryKind, MaterialKind
from .storage import ProjectStore
from .workflow import create_project, export_worldbook, generate_project_entries, import_material, list_project_summary


class ProjectCreateRequest(BaseModel):
    title: str
    description: str = ""


class MaterialCreateRequest(BaseModel):
    kind: MaterialKind
    title: str
    raw_text: str = Field(alias="text")
    source_path: str | None = None
    metadata: dict = Field(default_factory=dict)

    model_config = {"populate_by_name": True}


class EntryPatchRequest(BaseModel):
    key: list[str] | None = None
    keysecondary: list[str] | None = None
    comment: str | None = None
    content: str | None = None
    constant: bool | None = None
    order: int | None = None
    position: int | None = None
    kind: EntryKind | None = None


def create_app(store: ProjectStore | None = None) -> FastAPI:
    app = FastAPI(title="Worldbook Converter")
    app.state.store = store or ProjectStore()

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/projects")
    def post_project(payload: ProjectCreateRequest) -> dict:
        project = create_project(app.state.store, payload.title, payload.description)
        return project.to_dict()

    @app.get("/projects")
    def get_projects() -> list[dict]:
        return list_project_summary(app.state.store)

    @app.post("/projects/{project_id}/materials")
    def post_material(project_id: str, payload: MaterialCreateRequest) -> dict:
        _ensure_project(app.state.store, project_id)
        document = import_material(
            app.state.store,
            project_id=project_id,
            kind=payload.kind,
            title=payload.title,
            raw_text=payload.raw_text,
            source_path=payload.source_path,
            metadata=payload.metadata,
        )
        return document.to_dict()

    @app.post("/projects/{project_id}/generate")
    def post_generate(project_id: str) -> dict:
        _ensure_project(app.state.store, project_id)
        entries = generate_project_entries(app.state.store, project_id)
        return {"project_id": project_id, "entries": [entry.to_dict() for entry in entries]}

    @app.get("/projects/{project_id}/entries")
    def get_entries(project_id: str) -> list[dict]:
        _ensure_project(app.state.store, project_id)
        return [entry.to_dict() for entry in app.state.store.load_entries(project_id)]

    @app.patch("/projects/{project_id}/entries/{entry_id}")
    def patch_entry(project_id: str, entry_id: int, payload: EntryPatchRequest) -> dict:
        _ensure_project(app.state.store, project_id)
        entries = app.state.store.load_entries(project_id)
        for index, entry in enumerate(entries):
            if entry.uid != entry_id:
                continue
            if payload.key is not None:
                entry.key = payload.key
            if payload.keysecondary is not None:
                entry.keysecondary = payload.keysecondary
            if payload.comment is not None:
                entry.comment = payload.comment
            if payload.content is not None:
                entry.content = payload.content
            if payload.constant is not None:
                entry.constant = payload.constant
            if payload.order is not None:
                entry.order = payload.order
            if payload.position is not None:
                entry.position = payload.position
            if payload.kind is not None:
                entry.kind = payload.kind
            entries[index] = entry
            app.state.store.save_entries(project_id, entries)
            return entry.to_dict()
        raise HTTPException(status_code=404, detail="Entry not found")

    @app.get("/projects/{project_id}/export/worldbook.json")
    def get_export(project_id: str) -> dict:
        _ensure_project(app.state.store, project_id)
        return export_worldbook(app.state.store, project_id)

    return app


def _ensure_project(store: ProjectStore, project_id: str) -> None:
    try:
        store.load_project(project_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc


app = create_app()

