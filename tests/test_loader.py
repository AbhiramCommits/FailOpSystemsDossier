"""Loader and model helper tests against the real YAML model."""

from dossier.model import Model


def test_real_model_counts(real_model: Model) -> None:
    assert real_model.counts() == {
        "actors": 13,
        "interfaces": 24,
        "capabilities": 4,
        "l1_requirements": 12,
        "l2_requirements": 48,
        "requirements": 60,
        "verification_cases": 38,
        "failure_modes": 26,
        "phases": 5,
        "risks": 13,
    }


def test_requirement_lookup(real_model: Model) -> None:
    req = real_model.requirements_by_id["MRMS-046"]
    assert req.owner_discipline == "Homologation"
    assert req.verification_method == "bench"
    assert "IF-019" in req.interfaces


def test_children_of_capability_and_system(real_model: Model) -> None:
    assert [req.id for req in real_model.children_of("CAP-001")] == [
        "SYS-001",
        "SYS-002",
        "SYS-003",
        "SYS-004",
    ]
    assert [req.id for req in real_model.children_of("SYS-001")] == [
        "MRMS-001",
        "MRMS-002",
        "MRMS-003",
        "MRMS-004",
    ]


def test_roots_are_capabilities(real_model: Model) -> None:
    roots = real_model.roots()
    assert len(roots) == 4
    assert [root.id for root in roots] == ["CAP-001", "CAP-002", "CAP-003", "CAP-004"]


def test_every_l2_has_numeric_fit_and_rationale(real_model: Model) -> None:
    for req in real_model.l2_requirements():
        assert req.rationale.strip(), req.id
        assert any(char.isdigit() for char in req.fit_criterion), req.id


def test_interface_endpoints_and_rates(real_model: Model) -> None:
    for iface in real_model.interfaces:
        assert iface.source in real_model.actors_by_id
        assert iface.sink in real_model.actors_by_id
        assert iface.event_driven or iface.period_ms is not None
