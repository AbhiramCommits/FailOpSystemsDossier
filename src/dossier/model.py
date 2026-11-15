"""Stdlib dataclasses for the MRM-S systems-engineering model.

YAML is the single source of truth.  Every object in ``model/`` maps to one
of the dataclasses below; the :class:`Model` container provides the lookup
and decomposition helpers used by the validator and generators.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Actor:
    """A context actor: anything the MRM-S exchanges an interface with."""

    id: str
    name: str
    group: str
    description: str = ""


@dataclass
class Interface:
    """A unidirectional (or bidirectional) interface crossing the MRM-S boundary."""

    id: str
    name: str
    source: str
    sink: str
    direction: str
    payload: str
    protocol: str
    criticality: str
    period_ms: Optional[int] = None
    event_driven: bool = False
    description: str = ""


@dataclass
class Capability:
    """A stakeholder capability statement (the top of the decomposition tree)."""

    id: str
    stakeholder: str
    text: str
    acceptance: str


@dataclass
class Requirement:
    """A system (L1) or subsystem (L2) requirement."""

    id: str
    title: str
    text: str
    parent: str
    level: str
    rationale: str
    verification_method: str
    owner_discipline: str
    asil: str
    interfaces: list[str] = field(default_factory=list)
    status: str = "draft"
    fit_criterion: str = ""


@dataclass
class VerificationCase:
    """A verification case that produces evidence for one or more requirements."""

    id: str
    title: str
    method: str
    level: str
    environment: str
    entry_criteria: list[str] = field(default_factory=list)
    procedure: str = ""
    pass_criteria: str = ""
    sample_size: str = ""
    owner_discipline: str = "Safety"
    covers: list[str] = field(default_factory=list)
    evidence_artifact: str = ""


@dataclass
class FailureMode:
    """One FMEA row, including the fault-tolerant time interval budget."""

    id: str
    item: str
    failure_mode: str
    cause: str
    local_effect: str
    system_effect: str
    severity: int
    occurrence: int
    detection_rank: int
    detection_mechanism: str
    detection_latency_ms: int
    reaction: str
    reaction_latency_ms: int
    ftti_ms: int
    mitigating_requirements: list[str] = field(default_factory=list)
    residual_risk: str = ""
    detection_category: str = "unspecified"

    @property
    def rpn(self) -> int:
        return self.severity * self.occurrence * self.detection_rank

    @property
    def margin_ms(self) -> int:
        return self.ftti_ms - (self.detection_latency_ms + self.reaction_latency_ms)

    def detection_mechanism_count(self) -> int:
        """Count independent mechanisms listed in the free-text field.

        Mechanisms are separated by ``;``, ``+`` or the word ``and``.  A
        single mechanism scores 1, which is what rule V022 cares about.
        """

        raw = self.detection_mechanism.lower()
        for token in (" and ", "+"):
            raw = raw.replace(token, ";")
        return len([part for part in raw.split(";") if part.strip()])


@dataclass
class Phase:
    """A roadmap phase, mapped to a calendar quarter."""

    id: str
    name: str
    quarter: str
    objective: str
    entry_criteria: list[str] = field(default_factory=list)
    exit_criteria: list[str] = field(default_factory=list)
    requirements_in_scope: list[str] = field(default_factory=list)
    verification_in_scope: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    disciplines: list[str] = field(default_factory=list)
    deliverables: list[str] = field(default_factory=list)


@dataclass
class Risk:
    """An open programme risk with a 5x5 score and an early-warning signal."""

    id: str
    category: str
    description: str
    likelihood: int
    impact: int
    score: int
    owner_discipline: str
    phases: list[str] = field(default_factory=list)
    early_warning: str = ""
    mitigation: str = ""
    contingency: str = ""

    @property
    def computed_score(self) -> int:
        return self.likelihood * self.impact


@dataclass
class Model:
    """The complete loaded model plus convenience indexes."""

    actors: list[Actor] = field(default_factory=list)
    interfaces: list[Interface] = field(default_factory=list)
    capabilities: list[Capability] = field(default_factory=list)
    requirements: list[Requirement] = field(default_factory=list)
    verification_cases: list[VerificationCase] = field(default_factory=list)
    failure_modes: list[FailureMode] = field(default_factory=list)
    phases: list[Phase] = field(default_factory=list)
    risks: list[Risk] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.reindex()

    def reindex(self) -> "Model":
        """Rebuild every id index from the current lists (mutation-safe)."""

        self.actors_by_id = {a.id: a for a in self.actors}
        self.interfaces_by_id = {i.id: i for i in self.interfaces}
        self.capabilities_by_id = {c.id: c for c in self.capabilities}
        self.requirements_by_id = {r.id: r for r in self.requirements}
        self.verification_cases_by_id = {v.id: v for v in self.verification_cases}
        self.failure_modes_by_id = {f.id: f for f in self.failure_modes}
        self.phases_by_id = {p.id: p for p in self.phases}
        self.risks_by_id = {r.id: r for r in self.risks}
        return self

    # -- decomposition helpers -------------------------------------------------

    def children_of(self, object_id: str) -> list[Requirement]:
        """Direct requirement children of a capability or requirement id."""

        return [r for r in self.requirements if r.parent == object_id]

    def roots(self) -> list[Capability]:
        """The roots of the decomposition tree are the stakeholder capabilities."""

        return list(self.capabilities)

    def l1_requirements(self) -> list[Requirement]:
        return [r for r in self.requirements if r.level == "L1"]

    def l2_requirements(self) -> list[Requirement]:
        return [r for r in self.requirements if r.level == "L2"]

    def all_ids(self) -> set[str]:
        ids: set[str] = set()
        for collection in (
            self.actors,
            self.interfaces,
            self.capabilities,
            self.requirements,
            self.verification_cases,
            self.failure_modes,
            self.phases,
            self.risks,
        ):
            ids.update(obj.id for obj in collection)
        return ids

    def counts(self) -> dict[str, int]:
        return {
            "actors": len(self.actors),
            "interfaces": len(self.interfaces),
            "capabilities": len(self.capabilities),
            "l1_requirements": len(self.l1_requirements()),
            "l2_requirements": len(self.l2_requirements()),
            "requirements": len(self.requirements),
            "verification_cases": len(self.verification_cases),
            "failure_modes": len(self.failure_modes),
            "phases": len(self.phases),
            "risks": len(self.risks),
        }
