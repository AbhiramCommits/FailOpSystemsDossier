"""The one-command dossier build and the stale-document gate."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

from .model import Model
from .requirements import generate_requirements
from .roadmap import generate_roadmap
from .safety import generate_fmea
from .trace import generate_traceability
from .validate import RULE_CATALOG, error_count, validate_all, warning_count


def consolidated_metrics(model: Model) -> dict:
    findings = validate_all(model)
    return {
        "schema_version": 1,
        "model": model.counts(),
        "requirements": {
            "capabilities": len(model.capabilities),
            "l1": len(model.l1_requirements()),
            "l2": len(model.l2_requirements()),
            "total": len(model.requirements),
        },
        "validation": {
            "rules": len(RULE_CATALOG),
            "errors": error_count(findings),
            "warnings": warning_count(findings),
            "findings": [finding.as_dict() for finding in findings],
        },
        "traceability": _trace_metrics(model),
        "safety": _safety_metrics(model),
        "roadmap": _roadmap_metrics(model),
    }


def _trace_metrics(model: Model) -> dict:
    from .trace import trace_metrics

    return trace_metrics(model)


def _safety_metrics(model: Model) -> dict:
    from .safety import safety_metrics

    return safety_metrics(model)


def _roadmap_metrics(model: Model) -> dict:
    from .roadmap import roadmap_metrics

    return roadmap_metrics(model)


def _write_all(model: Model, out_dir: str | Path, docs_dir: str | Path) -> list[Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    paths.append(generate_requirements(model, out, docs_dir))
    paths.append(Path(out / "traceability.md"))
    generate_traceability(model, out, docs_dir)
    paths.append(Path(out / "fmea.md"))
    generate_fmea(model, out)
    paths.append(Path(out / "roadmap.md"))
    generate_roadmap(model, out)
    metrics_path = out / "metrics.json"
    metrics_path.write_text(
        json.dumps(consolidated_metrics(model), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    paths.append(metrics_path)
    return paths


def build(model: Model, out_dir: str | Path, docs_dir: str | Path) -> list[Path]:
    """Regenerate every generated artifact and refresh every GENERATED region."""

    return _write_all(model, out_dir, docs_dir)


def _files_under(root: Path) -> set[str]:
    return {
        str(path.relative_to(root))
        for path in root.rglob("*")
        if path.is_file()
    }


def check(model: Model, out_dir: str | Path, docs_dir: str | Path) -> list[str]:
    """Regenerate into a temp tree and return every difference from committed docs."""

    out = Path(out_dir)
    docs = Path(docs_dir)
    diffs: list[str] = []
    with tempfile.TemporaryDirectory(prefix="dossier-check-") as tmp:
        tmp_root = Path(tmp)
        tmp_out = tmp_root / "generated"
        tmp_docs = tmp_root / "docs"
        tmp_out.mkdir(parents=True)
        if docs.exists():
            shutil.copytree(
                docs,
                tmp_docs,
                ignore=shutil.ignore_patterns("generated"),
            )
        else:  # pragma: no cover - defensive
            tmp_docs.mkdir(parents=True)
        _write_all(model, tmp_out, tmp_docs)

        expected = _files_under(tmp_out)
        actual = {
            rel
            for rel in _files_under(out)
            if Path(rel).name != ".gitkeep"
        } if out.exists() else set()

        for rel in sorted(expected - actual):
            diffs.append(f"missing generated file: {rel}")
        for rel in sorted(actual - expected):
            diffs.append(f"unexpected file in generated directory: {rel}")
        for rel in sorted(expected & actual):
            if (out / rel).read_bytes() != (tmp_out / rel).read_bytes():
                diffs.append(f"stale generated file: {rel}")

        for rel in sorted(_files_under(tmp_docs)):
            real = docs / rel
            if not real.exists():
                diffs.append(f"missing document: {rel}")
            elif real.read_bytes() != (tmp_docs / rel).read_bytes():
                diffs.append(f"stale generated region: {rel}")

    return diffs
