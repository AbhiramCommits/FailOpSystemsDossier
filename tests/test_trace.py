"""Coverage mathematics and rules V010-V013."""

from __future__ import annotations

from dossier.model import Model, VerificationCase
from dossier.trace import (
    backward_trace,
    forward_trace,
    trace_findings,
    trace_metrics,
)


def test_forward_and_backward_trace(model_factory) -> None:
    model = model_factory()
    forward = forward_trace(model)
    backward = backward_trace(model)
    assert forward["MRMS-001"] == ["VC-001"]
    assert backward["VC-001"] == ["MRMS-001", "MRMS-002"]


def test_coverage_math_at_fifty_percent(model_factory) -> None:
    model = model_factory()
    model.verification_cases[0].covers = ["MRMS-001"]
    metrics = trace_metrics(model)
    assert metrics["l2_requirements"] == 2
    assert metrics["l2_covered"] == 1
    assert metrics["coverage_pct"] == 50.0
    assert metrics["gaps"] == ["MRMS-002"]


def test_v010_uncovered_requirement(model_factory) -> None:
    model = model_factory()
    model.verification_cases[0].covers = ["MRMS-001"]
    findings = [f for f in trace_findings(model) if f.rule_id == "V010"]
    assert [f.object_id for f in findings] == ["MRMS-002"]


def test_v011_orphan_case(model_factory) -> None:
    model = model_factory()
    model.verification_cases.append(
        VerificationCase(
            id="VC-002",
            title="Orphan",
            method="bench",
            level="unit",
            environment="bench",
            covers=["MRMS-999"],
        )
    )
    findings = [f for f in trace_findings(model) if f.rule_id == "V011"]
    assert findings
    assert trace_metrics(model)["orphan_cases"] == 1


def test_v012_method_mismatch(model_factory) -> None:
    model = model_factory()
    model.requirements_by_id["MRMS-002"].verification_method = "vehicle"
    findings = [f for f in trace_findings(model) if f.rule_id == "V012"]
    assert [f.object_id for f in findings] == ["MRMS-002"]


def test_redundant_verification_detected(model_factory) -> None:
    model = model_factory()
    model.verification_cases.append(
        VerificationCase(
            id="VC-002",
            title="Simulation precursor",
            method="simulation",
            level="system",
            environment="SIL",
            covers=["MRMS-001"],
        )
    )
    metrics = trace_metrics(model)
    assert metrics["redundantly_verified"] == 1
    assert metrics["redundantly_verified_ids"] == ["MRMS-001"]


def test_v013_capability_path_missing(model_factory) -> None:
    model = model_factory()
    model.verification_cases[0].covers = []
    findings = [f for f in trace_findings(model) if f.rule_id == "V013"]
    assert [f.object_id for f in findings] == ["CAP-001"]


def test_real_model_full_coverage(real_model: Model) -> None:
    metrics = trace_metrics(real_model)
    assert metrics["l2_covered"] == 48
    assert metrics["coverage_pct"] == 100.0
    assert metrics["orphan_cases"] == 0
    assert metrics["gaps"] == []
    assert metrics["redundantly_verified"] == 7
    assert metrics["total_links"] == 55


def test_real_model_has_no_trace_findings(real_model: Model) -> None:
    assert trace_findings(real_model) == []
