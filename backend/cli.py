from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .models import MaterialKind
from .storage import ProjectStore
from .workflow import create_project, export_worldbook, generate_project_entries, import_material, list_project_summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="worldbook-converter")
    parser.add_argument("--root", default="data/library", help="Library root directory")
    subparsers = parser.add_subparsers(dest="command", required=True)

    create = subparsers.add_parser("create-project")
    create.add_argument("--project", required=True)
    create.add_argument("--description", default="")

    import_text = subparsers.add_parser("import-text")
    import_text.add_argument("path")
    import_text.add_argument("--project", required=True)
    import_text.add_argument("--title", default="")

    import_bilinote = subparsers.add_parser("import-bilinote")
    import_bilinote.add_argument("path")
    import_bilinote.add_argument("--project", required=True)
    import_bilinote.add_argument("--title", default="")

    import_xhs = subparsers.add_parser("import-xhs")
    import_xhs.add_argument("path")
    import_xhs.add_argument("--project", required=True)
    import_xhs.add_argument("--title", default="")

    generate = subparsers.add_parser("generate")
    generate.add_argument("--project", required=True)

    export = subparsers.add_parser("export")
    export.add_argument("--project", required=True)
    export.add_argument("--out", default="out/worldbook.json")

    list_projects = subparsers.add_parser("list-projects")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = ProjectStore(args.root)

    if args.command == "create-project":
        project = create_project(store, args.project, args.description)
        print(json.dumps(project.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command in {"import-text", "import-bilinote", "import-xhs"}:
        path = Path(args.path)
        raw_text = path.read_text(encoding="utf-8")
        title = args.title or path.stem
        project_id = store.resolve_project_id(args.project)
        kind = {
            "import-text": MaterialKind.TEXT,
            "import-bilinote": MaterialKind.BILINOTE,
            "import-xhs": MaterialKind.XHS,
        }[args.command]
        document = import_material(store, project_id, kind, title, raw_text, source_path=str(path))
        print(json.dumps(document.to_dict(), ensure_ascii=False, indent=2))
        return 0

    if args.command == "generate":
        entries = generate_project_entries(store, store.resolve_project_id(args.project))
        print(json.dumps([entry.to_dict() for entry in entries], ensure_ascii=False, indent=2))
        return 0

    if args.command == "export":
        payload = export_worldbook(store, store.resolve_project_id(args.project))
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"out": str(out_path)}, ensure_ascii=False))
        return 0

    if args.command == "list-projects":
        print(json.dumps(list_project_summary(store), ensure_ascii=False, indent=2))
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
