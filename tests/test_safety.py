"""RPN, timing margins, and rules V020-V022."""

from __future__ import annotations

from dossier.safety import safety_findings, safety_metrics, timing_margin
from dossier.model import Model


def test_rpn_and_margin_properties(model_factory) -> None:
    fm = model_factory().failure_modes[0]
    assert fm.rpn == 9 * 3 * 2
    assert fm.margin_ms == 300 - (50 + 100)
    assert timing_margin(fm) == 150


def test_v020_zero_margin_rejected(model_factory) -> None:
    model = model_factory()
    model.failure_modes[0].ftti_ms = 150
    findings = [f for f in safety_findings(model) if f.rule_id == "V020"]
    assert findings
    assert findings[0].severity == "ERROR"


def test_v020_negative_margin_rejected(model_factory) -> None:
    model = model_factory()
    model.failure_modes[0].ftti_ms = 100
    assert any(f.rule_id == "V020" for f in safety_findings(model))


def test_v021_missing_mitigating_requirement(model_factory) -> None:
    model = model_factory()
    model.failure_modes[0].mitigating_requirements = ["MRMS-999"]
    findings = [f for f in safety_findings(model) if f.rule_id == "V021"]
    assert findings
    assert "does not exist" in findings[0].message


def test_v021_requirement_without_case(model_factory) -> None:
    model = model_factory()
    model.requirements.append(
        type(model.requirements[1])(
            id="MRMS-003",
            title="Unverified",
            text="The system shall do an unverified thing.",
            parent="SYS-001",
            level="L2",
            rationale="Test fixture.",
            verification_method="bench",
            owner_discipline="Safety",
            asil="C",
            interfaces=[],
            status="draft",
            fit_criterion="Within 10 ms.",
        )
    )
    model.failure_modes[0].mitigating_requirements = ["MRMS-003"]
    findings = [f for f in safety_findings(model) if f.rule_id == "V021"]
    assert findings
    assert "no verification case" in findings[0].message


def test_v022_single_detection_warning(model_factory) -> None:
    model = model_factory()
    model.failure_modes[0].severity = 10
    model.failure_modes[0].detection_mechanism = "Watchdog"
    findings = [f for f in safety_findings(model) if f.rule_id == "V022"]
    assert findings
    assert findings[0].severity == "WARNING"


def test_real_model_margins(real_model: Model) -> None:
    metrics = safety_metrics(real_model)
    assert metrics["failure_modes"] == 26
    assert metrics["worst_margin"]["failure_mode_id"] == "FM-006"
    assert metrics["worst_margin"]["margin_ms"] == 70
    assert metrics["top_rpn"] == 180
    assert metrics["severity_ge_9"] == 14
    assert metrics["detection_warnings"] == 2
    assert metrics["margin_errors"] == 0
    assert metrics["chain_errors"] == 0
    assert all(
        fm.margin_ms > 0 for fm in real_model.failure_modes
    )
