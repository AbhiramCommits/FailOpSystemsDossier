"""Helpers for the ``<!-- GENERATED:name -->`` regions in hand-written docs."""

from __future__ import annotations

import re
from pathlib import Path

_REGION = re.compile(
    r"(?P<open><!-- GENERATED:(?P<name>[A-Za-z0-9_-]+) -->)"
    r"(?P<body>.*?)"
    r"(?P<close><!-- /GENERATED:(?P=name) -->)",
    re.DOTALL,
)


class RegionError(RuntimeError):
    """Raised when a generated region marker is missing or malformed."""


def region_names(text: str) -> list[str]:
    return [match.group("name") for match in _REGION.finditer(text)]


def read_region(path: str | Path, name: str) -> str:
    text = Path(path).read_text(encoding="utf-8")
    for match in _REGION.finditer(text):
        if match.group("name") == name:
            return match.group("body").strip()
    raise RegionError(f"{path}: no GENERATED:{name} region")


def replace_region(path: str | Path, name: str, body: str) -> None:
    """Replace one generated region, preserving both marker comments."""

    doc = Path(path)
    if not doc.exists():
        raise RegionError(f"{doc}: file not found while refreshing GENERATED:{name}")
    text = doc.read_text(encoding="utf-8")
    matches = [m for m in _REGION.finditer(text) if m.group("name") == name]
    if not matches:
        raise RegionError(f"{doc}: no GENERATED:{name} region")

    def _sub(match: re.Match[str]) -> str:
        if match.group("name") != name:
            return match.group(0)
        return (
            f"{match.group('open')}\n"
            f"{body.strip()}\n"
            f"{match.group('close')}"
        )

    updated = _REGION.sub(_sub, text)
    if updated != text:
        doc.write_text(updated, encoding="utf-8")


def refresh_regions(path: str | Path, bodies: dict[str, str]) -> None:
    for name, body in bodies.items():
        replace_region(path, name, body)
