"""One deliberately broken fixture per schema rule V001-V008."""

from __future__ import annotations

from dossier.model import Model
from dossier.validate import ERROR, RULE_CATALOG, error_count, validate, validate_all, warning_count


def _rule(findings, rule_id: str) -> list:
    return [finding for finding in findings if finding.rule_id == rule_id]


def _error_rule(findings, rule_id: str) -> list:
    return [
        finding
        for finding in findings
        if finding.rule_id == rule_id and finding.severity == ERROR
    ]


def test_v001_duplicate_id(model_factory) -> None:
    model = model_factory()
    model.requirements.append(model.requirements[0])
    findings = validate(model)
    assert _error_rule(findings, "V001")


def test_v002_bad_id_format(model_factory) -> None:
    model = model_factory()
    model.requirements[0].id = "BAD-1"
    findings = validate(model)
    assert _error_rule(findings, "V002")


def test_v002_level_prefix_mismatch(model_factory) -> None:
    model = model_factory()
    model.requirements[1].level = "L1"
    findings = validate(model)
    assert _error_rule(findings, "V002")


def test_v003_parent_unresolved(model_factory) -> None:
    model = model_factory()
    model.requirements[1].parent = "SYS-999"
    findings = validate(model)
    assert _error_rule(findings, "V003")


def test_v004_orphan(model_factory) -> None:
    model = model_factory()
    model.requirements[1].parent = ""
    findings = validate(model)
    assert _error_rule(findings, "V004")


def test_v005_empty_rationale(model_factory) -> None:
    model = model_factory()
    model.requirements[1].rationale = "   "
    findings = validate(model)
    assert _error_rule(findings, "V005")


def test_v005_non_numeric_fit(model_factory) -> None:
    model = model_factory()
    model.requirements[1].fit_criterion = "fast enough"
    findings = validate(model)
    assert _error_rule(findings, "V005")


def test_v006_unknown_interface(model_factory) -> None:
    model = model_factory()
    model.requirements[1].interfaces = ["IF-999"]
    findings = validate(model)
    assert _error_rule(findings, "V006")


def test_v007_unknown_actor(model_factory) -> None:
    model = model_factory()
    model.interfaces[0].source = "ACT-99"
    findings = validate(model)
    assert _error_rule(findings, "V007")


def test_v008_parent_cycle(model_factory) -> None:
    model = model_factory()
    model.requirements_by_id["MRMS-001"].parent = "MRMS-002"
    model.requirements_by_id["MRMS-002"].parent = "MRMS-001"
    findings = validate(model)
    assert _error_rule(findings, "V008")


def test_real_model_is_clean(real_model: Model) -> None:
    base = validate(real_model)
    assert error_count(base) == 0
    assert not _rule(base, "V008")


def test_real_model_all_rules(real_model: Model) -> None:
    findings = validate_all(real_model)
    assert error_count(findings) == 0
    assert warning_count(findings) == 2
    assert len(RULE_CATALOG) == 18
