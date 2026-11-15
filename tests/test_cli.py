"""CLI smoke tests, including the strict gates and build --check."""

from __future__ import annotations

import shutil
from pathlib import Path

from dossier.cli import main

REPO = Path(__file__).resolve().parents[1]
MODEL = str(REPO / "model")


def _docs_copy(tmp_path: Path) -> Path:
    target = tmp_path / "docs"
    shutil.copytree(
        REPO / "docs",
        target,
        ignore=shutil.ignore_patterns("generated"),
    )
    return target


def test_cli_validate(capsys) -> None:
    assert main(["validate", "--model", MODEL]) == 0
    out = capsys.readouterr().out
    assert "0 errors" in out
    assert "18 rules" in out


def test_cli_requirements(tmp_path: Path, capsys) -> None:
    docs = _docs_copy(tmp_path)
    out_dir = tmp_path / "generated"
    assert (
        main(
            [
                "requirements",
                "--model",
                MODEL,
                "--out",
                str(out_dir),
                "--docs",
                str(docs),
            ]
        )
        == 0
    )
    text = (out_dir / "requirements.md").read_text(encoding="utf-8")
    assert "MRMS-048" in text
    assert "IF-024" in (docs / "01-context.md").read_text(encoding="utf-8")
    assert "L2: 48" in capsys.readouterr().out


def test_cli_trace_strict(tmp_path: Path) -> None:
    docs = _docs_copy(tmp_path)
    out_dir = tmp_path / "generated"
    code = main(
        [
            "trace",
            "--model",
            MODEL,
            "--out",
            str(out_dir),
            "--docs",
            str(docs),
            "--strict",
        ]
    )
    assert code == 0
    assert (out_dir / "metrics.json").exists()


def test_cli_fmea_strict(tmp_path: Path) -> None:
    assert (
        main(
            [
                "fmea",
                "--model",
                MODEL,
                "--out",
                str(tmp_path / "generated"),
                "--strict",
            ]
        )
        == 0
    )


def test_cli_roadmap_strict(tmp_path: Path) -> None:
    assert (
        main(
            [
                "roadmap",
                "--model",
                MODEL,
                "--out",
                str(tmp_path / "generated"),
                "--strict",
            ]
        )
        == 0
    )


def test_cli_build_check() -> None:
    assert (
        main(
            [
                "build",
                "--check",
                "--model",
                MODEL,
                "--out",
                str(REPO / "docs" / "generated"),
                "--docs",
                str(REPO / "docs"),
            ]
        )
        == 0
    )


def test_cli_linkcheck(capsys) -> None:
    assert main(["linkcheck", "--model", MODEL]) == 0
    out = capsys.readouterr().out
    assert "0 failure(s)" in out
