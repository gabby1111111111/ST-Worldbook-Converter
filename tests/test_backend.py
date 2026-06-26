from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from backend.cli import main as cli_main
from backend.main import create_app
from backend.models import MaterialKind
from backend.storage import ProjectStore
from backend.workflow import create_project, export_worldbook, generate_project_entries, import_material


def test_create_import_generate_export_roundtrip(tmp_path: Path) -> None:
    store = ProjectStore(tmp_path / "library")
    project = create_project(store, "Demo Project", "Example description")
    assert project.id == "demo-project"

    sample_text = (Path("samples") / "plain_text_sample.txt").read_text(encoding="utf-8")
    document = import_material(store, project.id, MaterialKind.TEXT, "Sample Notebook", sample_text)
    assert document.title == "Sample Notebook"
    assert document.sections

    entries = generate_project_entries(store, project.id)
    assert entries
    assert any(entry.kind.value == "overview" for entry in entries)

    payload = export_worldbook(store, project.id)
    assert payload["name"] == "Demo Project"
    assert "entries" in payload
    assert payload["entries"]

    export_path = store.project_dir(project.id) / "exports" / "worldbook.json"
    assert export_path.exists()

    exported = json.loads(export_path.read_text(encoding="utf-8"))
    assert exported["entries"]


def test_bilinote_and_xhs_parsers(tmp_path: Path) -> None:
    store = ProjectStore(tmp_path / "library")
    project = create_project(store, "Parser Project")

    bilinote_text = (Path("samples") / "bilinote_sample.md").read_text(encoding="utf-8")
    bilinote_doc = import_material(store, project.id, MaterialKind.BILINOTE, "Demo Video", bilinote_text)
    assert bilinote_doc.kind.value == "bilinote"
    assert any(section.timestamp == "00:00" for section in bilinote_doc.sections)

    xhs_text = (Path("samples") / "xhs_sample.txt").read_text(encoding="utf-8")
    xhs_doc = import_material(store, project.id, MaterialKind.XHS, "小红书标题", xhs_text)
    assert xhs_doc.kind.value == "xhs"
    assert "hashtags" in xhs_doc.metadata
    assert xhs_doc.metadata["hashtags"] == ["旅行", "清单", "周末"]


def test_fastapi_endpoints(tmp_path: Path) -> None:
    app = create_app(ProjectStore(tmp_path / "library"))
    client = TestClient(app)

    response = client.post("/projects", json={"title": "API Project", "description": "desc"})
    assert response.status_code == 200
    project_id = response.json()["id"]

    material_response = client.post(
        f"/projects/{project_id}/materials",
        json={
            "kind": "text",
            "title": "API Material",
            "text": "Alpha\n\nBeta",
        },
    )
    assert material_response.status_code == 200

    generate_response = client.post(f"/projects/{project_id}/generate")
    assert generate_response.status_code == 200
    assert generate_response.json()["entries"]

    export_response = client.get(f"/projects/{project_id}/export/worldbook.json")
    assert export_response.status_code == 200
    assert "entries" in export_response.json()


def test_cli_create_project_and_export(tmp_path: Path) -> None:
    root = tmp_path / "library"
    sample = tmp_path / "sample.txt"
    sample.write_text("Hello\n\nWorld", encoding="utf-8")

    assert cli_main(["--root", str(root), "create-project", "--project", "CLI Project"]) == 0
    assert cli_main(["--root", str(root), "import-text", str(sample), "--project", "CLI Project"]) == 0
    assert cli_main(["--root", str(root), "generate", "--project", "CLI Project"]) == 0
    out_path = tmp_path / "out" / "worldbook.json"
    assert cli_main(["--root", str(root), "export", "--project", "CLI Project", "--out", str(out_path)]) == 0
    assert out_path.exists()

