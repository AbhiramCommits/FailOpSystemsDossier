"""Markdown link and model-ID reference checker.

CI fails when a hand-written or generated Markdown file links to a missing
relative file, or names a requirement / case / failure-mode ID that does not
exist in the YAML model.
"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from .model import Model

LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
ID_RE = re.compile(r"\b(?:CAP|SYS|MRMS|IF|ACT|VC|FM|PH|RSK)-\d{1,3}\b")

SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", ".pytest_cache", "htmlcov"}


def _markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def _clean_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and target.endswith(">"):
        target = target[1:-1]
    # Drop an optional Markdown title: (path "title").
    target = target.split()[0] if target else ""
    return target


def linkcheck(model: Model, root: str | Path) -> dict:
    base = Path(root).resolve()
    files = _markdown_files(base)
    known_ids = model.all_ids()
    failures: list[str] = []
    link_count = 0
    id_ref_count = 0

    for path in files:
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(base)
        for match in LINK_RE.finditer(text):
            raw = _clean_target(match.group(2))
            if not raw:
                continue
            if raw.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            target = unquote(raw.split("#", 1)[0])
            if not target:
                continue
            link_count += 1
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(base)
            except ValueError:
                failures.append(f"{rel}: link escapes the repository: {raw}")
                continue
            if not resolved.exists():
                failures.append(f"{rel}: broken relative link: {raw}")

        seen_in_file: set[str] = set()
        for match in ID_RE.finditer(text):
            id_ref_count += 1
            object_id = match.group(0)
            if object_id in seen_in_file:
                continue
            seen_in_file.add(object_id)
            if object_id not in known_ids:
                failures.append(f"{rel}: reference to unknown model id {object_id}")

    return {
        "files": len(files),
        "links": link_count,
        "id_refs": id_ref_count,
        "failures": sorted(set(failures)),
    }
