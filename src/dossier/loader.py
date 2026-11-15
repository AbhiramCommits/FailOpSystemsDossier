"""Load the YAML model into dataclasses."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from pathlib import Path
from typing import Any, TypeVar

import yaml

from .model import (
    Actor,
    Capability,
    FailureMode,
    Interface,
    Model,
    Phase,
    Requirement,
    Risk,
    VerificationCase,
)

T = TypeVar("T")

#: model file -> top-level YAML key
MODEL_FILES: dict[str, str] = {
    "actors.yaml": "actors",
    "interfaces.yaml": "interfaces",
    "capabilities.yaml": "capabilities",
    "requirements.yaml": "requirements",
    "verification.yaml": "verification_cases",
    "fmea.yaml": "failure_modes",
    "roadmap.yaml": "phases",
    "risks.yaml": "risks",
}

KIND_TO_CLASS = {
    "actors": Actor,
    "interfaces": Interface,
    "capabilities": Capability,
    "requirements": Requirement,
    "verification_cases": VerificationCase,
    "failure_modes": FailureMode,
    "phases": Phase,
    "risks": Risk,
}


class ModelError(RuntimeError):
    """Raised when the model directory or a YAML file is malformed."""


def _build(cls: type[T], payload: dict[str, Any], where: str) -> T:
    """Construct a dataclass, ignoring unknown keys and filling defaults."""

    if not isinstance(payload, dict):
        raise ModelError(f"{where}: expected a mapping, got {type(payload).__name__}")
    known = {f.name for f in fields(cls)}  # type: ignore[arg-type]
    unknown = set(payload) - known
    if unknown:
        raise ModelError(f"{where}: unknown field(s) {sorted(unknown)}")
    try:
        return cls(**payload)  # type: ignore[call-arg]
    except TypeError as exc:  # pragma: no cover - defensive
        raise ModelError(f"{where}: {exc}") from exc


def _read_items(path: Path, key: str) -> list[dict[str, Any]]:
    if not path.exists():
        raise ModelError(f"missing model file: {path}")
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ModelError(f"{path}: invalid YAML: {exc}") from exc
    if raw is None:
        return []
    if not isinstance(raw, dict):
        raise ModelError(f"{path}: top level must be a mapping with key '{key}'")
    items = raw.get(key)
    if items is None:
        return []
    if not isinstance(items, list):
        raise ModelError(f"{path}: '{key}' must be a list")
    return items


def load_model(model_dir: str | Path) -> Model:
    """Read every YAML file in ``model_dir`` and return a :class:`Model`."""

    base = Path(model_dir)
    if not base.is_dir():
        raise ModelError(f"model directory not found: {base}")

    collections: dict[str, list[Any]] = {}
    for filename, key in MODEL_FILES.items():
        cls = KIND_TO_CLASS[key]
        items = _read_items(base / filename, key)
        built = [
            _build(cls, item, f"{filename}[{index}]")
            for index, item in enumerate(items)
        ]
        collections[key] = built

    model = Model(
        actors=collections["actors"],
        interfaces=collections["interfaces"],
        capabilities=collections["capabilities"],
        requirements=collections["requirements"],
        verification_cases=collections["verification_cases"],
        failure_modes=collections["failure_modes"],
        phases=collections["phases"],
        risks=collections["risks"],
    )
    # Derive a missing risk score from likelihood x impact so the YAML stays
    # honest even if score is omitted.
    for risk in model.risks:
        if not risk.score:
            risk.score = risk.computed_score
    return model
