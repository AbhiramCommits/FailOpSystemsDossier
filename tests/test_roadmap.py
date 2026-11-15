"""Roadmap scoping, burndown reconciliation, and rules V030-V032."""

from __future__ import annotations

from dossier.model import Model, Phase, VerificationCase
from dossier.roadmap import roadmap_findings, roadmap_metrics


def _rule(model: Model, rule_id: str) -> list:
    return [finding for finding in roadmap_findings(model) if finding.rule_id == rule_id]


def _phase(phase_id: str, deps: list[str] | None = None, **kwargs) -> Phase:
    defaults = dict(
        name=f"Phase {phase_id}",
        quarter="Q2 2027",
        objective="Objective.",
        entry_criteria=[],
        exit_criteria=[],
        requirements_in_scope=[],
        verification_in_scope=[],
        dependencies=deps or [],
        disciplines=["Safety"],
        deliverables=["Artifact"],
    )
    return Phase(id=phase_id, **{**defaults, **kwargs})


def test_base_model_is_clean(model_factory) -> None:
    assert roadmap_findings(model_factory()) == []


def test_v030_unscoped_requirement(model_factory) -> None:
    model = model_factory()
    model.phases[0].requirements_in_scope = ["MRMS-001"]
    findings = _rule(model, "V030")
    assert [f.object_id for f in findings] == ["MRMS-002"]


def test_v030_duplicate_scope(model_factory) -> None:
    model = model_factory()
    model.phases[0].requirements_in_scope.append("MRMS-001")
    findings = _rule(model, "V030")
    assert findings
    assert "scoped" in findings[0].message


def test_v030_unknown_requirement(model_factory) -> None:
    model = model_factory()
    model.phases[0].requirements_in_scope.append("MRMS-999")
    assert _rule(model, "V030")


def test_v031_case_not_in_any_phase(model_factory) -> None:
    model = model_factory()
    model.phases[0].verification_in_scope = []
    findings = _rule(model, "V031")
    assert [f.object_id for f in findings] == ["VC-001"]


def test_v031_verifies_later_scoped_requirement(model_factory) -> None:
    model = model_factory()
    model.phases[0].requirements_in_scope = ["MRMS-001"]
    model.verification_cases.append(
        VerificationCase(
            id="VC-002",
            title="Later case",
            method="bench",
            level="unit",
            environment="bench",
            covers=["MRMS-002"],
        )
    )
    model.phases.append(
        _phase(
            "PH-2",
            deps=["PH-1"],
            requirements_in_scope=["MRMS-002"],
            verification_in_scope=["VC-002"],
        )
    )
    findings = _rule(model, "V031")
    assert any("scoped to later phase PH-2" in f.message for f in findings)


def test_v032_dependency_cycle(model_factory) -> None:
    model = model_factory()
    model.phases[0].dependencies = ["PH-2"]
    model.phases.append(
        _phase(
            "PH-2",
            deps=["PH-1"],
            verification_in_scope=["VC-001"],
        )
    )
    findings = _rule(model, "V032")
    assert any("cycle" in f.message for f in findings)


def test_v032_gate_mismatch(model_factory) -> None:
    model = model_factory()
    model.phases[0].requirements_in_scope = ["MRMS-001"]
    model.phases[0].exit_criteria = ["Alpha gate passed"]
    model.verification_cases.append(
        VerificationCase(
            id="VC-002",
            title="Later case",
            method="bench",
            level="unit",
            environment="bench",
            covers=["MRMS-002"],
        )
    )
    model.phases.append(
        _phase(
            "PH-2",
            deps=["PH-1"],
            entry_criteria=["Alpha gate passed!"],
            requirements_in_scope=["MRMS-002"],
            verification_in_scope=["VC-002"],
        )
    )
    findings = _rule(model, "V032")
    assert any("not identical" in f.message for f in findings)


def test_real_model_scope_and_gates(real_model: Model) -> None:
    metrics = roadmap_metrics(real_model)
    assert metrics["phases"] == 5
    assert metrics["l2_scoped_once"] == 48
    assert metrics["l2_total"] == 48
    assert metrics["errors"] == 0
    assert len(metrics["gate_matches"]) == 4
    assert metrics["gate_mismatches"] == []
    assert roadmap_findings(real_model) == []


def test_real_model_burndown_reconciles(real_model: Model) -> None:
    metrics = roadmap_metrics(real_model)
    rows = metrics["burndown"]
    assert rows[0]["scoped_cumulative"] == 12
    assert rows[-1]["scoped_cumulative"] == 48
    assert rows[-1]["verified_cumulative"] == 48
    assert rows[-1]["verified_pct"] == 100.0
    assert rows[-1]["remaining"] == 0
    assert [row["scoped_cumulative"] for row in rows] == [12, 24, 36, 44, 48]
    assert [row["verified_cumulative"] for row in rows] == [9, 17, 34, 44, 48]
    assert metrics["open_risks"] == 13
    assert metrics["top_risk_score"] == 20
