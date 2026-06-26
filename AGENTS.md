# Repository Guidelines

## Project Structure & Module Organization
- This repository is currently plan-first. Use `plan.txt` as the product direction until implementation files exist.
- Phase 1 is a pure backend converter: no SillyTavern UI, no plugin, no automatic worldbook writes.
- Planned backend layout:
  - `backend/main.py`: FastAPI entry point.
  - `backend/cli.py`: command-line entry point.
  - `backend/models.py`: project, material, document, and worldbook entry models.
  - `backend/adapters/bilinote.py`: BiliNote Markdown parser.
  - `backend/adapters/xhs.py`: manually pasted Xiaohongshu/text parser; future external APIs stay optional.
  - `backend/converter.py`: material-to-worldbook conversion.
  - `backend/exporter.py`: SillyTavern worldbook JSON export.
  - `backend/storage.py`: local file-backed library read/write.
  - `data/library/{project_id}/`: local project materials, parsed documents, draft entries, and exports.
  - `samples/`: test fixtures for Markdown and pasted text inputs.

## Build, Test, and Development Commands
- Target stack: Python + FastAPI, with a CLI usable without opening a web UI.
- Verified during development:
  - `python -m pytest -q`
  - `python -m backend.cli --root data/library list-projects`
- Planned CLI surface:
  - `python -m backend.cli import-bilinote path/to/note.md --project "Title"`
  - `python -m backend.cli import-text path/to/text.txt --project "Title"`
  - `python -m backend.cli generate --project "Title"`
  - `python -m backend.cli export --project "Title" --out out/worldbook.json`
- Planned API surface:
  - `GET /health`
  - `POST /projects`
  - `GET /projects`
  - `POST /projects/{id}/materials`
  - `POST /projects/{id}/generate`
  - `GET /projects/{id}/entries`
  - `PATCH /projects/{id}/entries/{entry_id}`
  - `GET /projects/{id}/export/worldbook.json`
- When implementation begins, add the actual install, run, format, and test commands here after verifying them locally.

## Coding Style & Naming Conventions
- Keep external platform integrations optional adapters. Do not make XHS-Downloader, BiliNote API, Agent Reach, or Companion-Link hard dependencies for v1.
- Links may be saved as metadata in v1; do not require live crawling.
- Avoid storing cookies, credentials, platform login state, private chat logs, or `.env` contents in the repository.
- Keep `.memory/`, virtual environments, caches, local `data/library/`, and ad hoc `out/` exports out of git.
- Worldbook export should prioritize SillyTavern compatibility over perfect generated prose.

## Testing Guidelines
- Use `pytest` for parser, converter, exporter, and storage coverage once backend code exists.
- Every completed development turn must tell the user exactly how to test the change and what counts as passing.
- For backend work, include at least one runnable command and a concrete expected result, such as test count, output file path, API status code, or JSON field that must exist.
- Phase 1 acceptance:
  - Import one BiliNote Markdown sample.
  - Import one manually pasted Xiaohongshu/text sample.
  - Generate `entries.json`.
  - Export a SillyTavern-importable `worldbook.json`.
  - Manually import the exported JSON into SillyTavern and confirm the format works.
- Phase 2 acceptance, when the plugin exists:
  - SillyTavern menu entry appears.
  - Backend online state lists projects/material packages.
  - Backend offline state shows a clear error.
  - Upload/paste, preview, edit, and download flows work.

## SillyTavern Integration Rules
- Phase 2 plugin is only a visual frontend for the backend converter.
- Do not store raw source materials in `extensionSettings`.
- ST plugin storage should only keep backend URL, recent project/material package ID, and UI preferences.
- Do not directly modify SillyTavern worldbook files from v1/v2 flows; export JSON for manual import/download unless a later verified requirement changes this.

## Agent-Specific Instructions
- Address the user as "杠杠大人" in progress updates and final summaries.
- Every progress update and final summary must use the `Step N.x` format.
- Each final summary must include:
  - What changed.
  - How the user can test it.
  - The acceptance criteria for passing.
- Keep this `AGENTS.md` concise and stable. Record only reusable project rules that affect future development.
- Before updating this file, classify new knowledge:
  - Current project only: add a short rule here.
  - Applies to all SillyTavern plugins: write it to `.memory/skill-candidates` for later skill promotion.
  - Local machine only: write it to `Local Notes` only if it materially affects this project, otherwise use `.memory/skill-candidates`.
  - One-time issue: write it to `.memory/human/devlog`, not here.
- Do not copy raw conversations, temporary guesses, unverified plans, secrets, cookies, API keys, `.env` values, private chats, or real account details into this file.
- Whenever build, startup, tests, plugin loading, storage, navigation, or SillyTavern API usage changes, check whether this file needs a matching update.
- If this file grows too long, move detailed debugging notes to `docs/` or `.memory/` and keep only the stable rule or index here.
- At the end of each task, check whether there is a new stable rule to add, an outdated rule to remove, or a note that belongs in `.memory/skill-candidates` instead.

## Local Notes
Private/local context. Do not generalize to public docs.

- No local SillyTavern install path or machine-specific workflow has been confirmed for this repository yet.
