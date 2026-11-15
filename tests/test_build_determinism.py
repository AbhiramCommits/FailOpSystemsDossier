"""Determinism of the generators and the stale-document gate."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from dossier.build import build, check

REPO = Path(__file__).resolve().parents[1]


def _copy_docs(target: Path) -> None:
    shutil.copytree(
        REPO / "docs",
        target,
        ignore=shutil.ignore_patterns("generated"),
    )


def _relative_files(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file()
    }


def test_build_is_byte_identical(real_model, tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    for tree in (first, second):
        (tree / "generated").mkdir(parents=True)
        _copy_docs(tree / "docs")
        build(real_model, tree / "generated", tree / "docs")

    left = _relative_files(first)
    right = _relative_files(second)
    assert set(left) == set(right)
    for rel in left:
        assert left[rel] == right[rel], rel


def test_build_check_passes_on_committed_tree(real_model) -> None:
    assert check(real_model, REPO / "docs" / "generated", REPO / "docs") == []


def test_build_check_detects_stale_file(real_model, tmp_path: Path) -> None:
    generated = tmp_path / "generated"
    generated.mkdir()
    docs = tmp_path / "docs"
    _copy_docs(docs)
    build(real_model, generated, docs)
    with (generated / "roadmap.md").open("a", encoding="utf-8") as handle:
        handle.write("\nhand edit\n")
    diffs = check(real_model, generated, docs)
    assert any("stale generated file: roadmap.md" in diff for diff in diffs)


def test_consolidated_metrics_has_every_section(real_model, tmp_path: Path) -> None:
    generated = tmp_path / "generated"
    generated.mkdir()
    docs = tmp_path / "docs"
    _copy_docs(docs)
    build(real_model, generated, docs)
    payload = json.loads((generated / "metrics.json").read_text(encoding="utf-8"))
    assert set(payload) >= {
        "schema_version",
        "model",
        "requirements",
        "validation",
        "traceability",
        "safety",
        "roadmap",
    }
    assert payload["requirements"]["l2"] == 48
    assert payload["validation"]["rules"] == 18
    assert payload["traceability"]["coverage_pct"] == 100.0
