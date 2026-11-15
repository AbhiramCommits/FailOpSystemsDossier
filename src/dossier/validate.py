"""Schema and integrity rules for the MRM-S model.

Rules V001-V008 are self-contained here.  Traceability (V010-V013), safety
(V020-V022) and roadmap (V030-V032) rules live with their generators and are
aggregated by :func:`validate_all`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .model import Model

ERROR = "ERROR"
WARNING = "WARNING"

#: Every validation rule enforced by the dossier, in rule-id order.
RULE_CATALOG: dict[str, str] = {
    "V001": "Unique IDs across every model file",
    "V002": "ID format matches its object kind",
    "V003": "Every parent reference resolves",
    "V004": "No orphan requirement (everything except CAP-* has a parent)",
    "V005": "Every L2 requirement has rationale and a numeric fit criterion",
    "V006": "Every interface referenced by a requirement exists",
    "V007": "Every interface source and sink actor exists",
    "V008": "No cycles in the requirement parent graph",
    "V010": "Every L2 requirement is covered by at least one verification case",
    "V011": "Every verification case covers at least one existing requirement",
    "V012": "A requirement's method is represented by a covering case of that method",
    "V013": "Every capability has a path down to at least one verification case",
    "V020": "FMEA timing margin is strictly positive",
    "V021": "Every failure mode cites verified mitigating requirements",
    "V022": "Severity >= 9 failure modes have more than one detection mechanism",
    "V030": "Every L2 requirement is scoped to exactly one roadmap phase",
    "V031": "Every case is in a phase and phases do not verify later-scoped requirements",
    "V032": "Phase dependencies are acyclic and entry/exit gates are stated identically",
}

ID_PATTERNS: dict[str, re.Pattern[str]] = {
    "capability": re.compile(r"^CAP-\d{3}$"),
    "system_requirement": re.compile(r"^SYS-\d{3}$"),
    "subsystem_requirement": re.compile(r"^MRMS-\d{3}$"),
    "interface": re.compile(r"^IF-\d{3}$"),
    "actor": re.compile(r"^ACT-\d{2}$"),
    "verification_case": re.compile(r"^VC-\d{3}$"),
    "failure_mode": re.compile(r"^FM-\d{3}$"),
    "phase": re.compile(r"^PH-\d$"),
    "risk": re.compile(r"^RSK-\d{2}$"),
}


@dataclass(frozen=True)
class Finding:
    severity: str
    rule_id: str
    object_id: str
    message: str

    def as_dict(self) -> dict[str, str]:
        return {
            "severity": self.severity,
            "rule_id": self.rule_id,
            "object_id": self.object_id,
            "message": self.message,
        }


def _f(severity: str, rule_id: str, object_id: str, message: str) -> Finding:
    return Finding(severity=severity, rule_id=rule_id, object_id=object_id, message=message)


def _id_of(obj: object) -> str:
    return str(getattr(obj, "id", "?"))


def validate(model: Model) -> list[Finding]:
    """Run the base schema rules V001-V008."""

    model.reindex()
    findings: list[Finding] = []

    # -- V001 unique IDs across every file -----------------------------------
    seen: dict[str, str] = {}
    kind_order = [
        ("actor", model.actors),
        ("interface", model.interfaces),
        ("capability", model.capabilities),
        ("requirement", model.requirements),
        ("verification_case", model.verification_cases),
        ("failure_mode", model.failure_modes),
        ("phase", model.phases),
        ("risk", model.risks),
    ]
    for kind, collection in kind_order:
        for obj in collection:
            oid = _id_of(obj)
            if oid in seen:
                findings.append(
                    _f(
                        ERROR,
                        "V001",
                        oid,
                        f"duplicate id '{oid}' ({seen[oid]} and {kind})",
                    )
                )
            else:
                seen[oid] = kind

    # -- V002 id format matches kind ----------------------------------------
    def check_pattern(kind: str, collection: list[object]) -> None:
        pattern = ID_PATTERNS[kind]
        for obj in collection:
            oid = _id_of(obj)
            if not pattern.match(oid):
                findings.append(
                    _f(ERROR, "V002", oid, f"id does not match {kind} format {pattern.pattern}")
                )

    check_pattern("actor", model.actors)
    check_pattern("interface", model.interfaces)
    check_pattern("capability", model.capabilities)
    check_pattern("verification_case", model.verification_cases)
    check_pattern("failure_mode", model.failure_modes)
    check_pattern("phase", model.phases)
    check_pattern("risk", model.risks)

    for req in model.requirements:
        oid = _id_of(req)
        if req.level == "L1":
            pattern = ID_PATTERNS["system_requirement"]
        elif req.level == "L2":
            pattern = ID_PATTERNS["subsystem_requirement"]
        else:
            findings.append(
                _f(ERROR, "V002", oid, f"invalid requirement level '{req.level}'")
            )
            continue
        if not pattern.match(oid):
            findings.append(
                _f(
                    ERROR,
                    "V002",
                    oid,
                    f"id does not match {req.level} format {pattern.pattern}",
                )
            )

    # -- V003 parent references resolve -------------------------------------
    for req in model.requirements:
        if not req.parent:
            continue
        if req.parent not in model.capabilities_by_id and req.parent not in model.requirements_by_id:
            findings.append(
                _f(ERROR, "V003", req.id, f"parent '{req.parent}' does not exist")
            )

    # -- V004 no orphan requirement -----------------------------------------
    for req in model.requirements:
        if not req.parent:
            findings.append(
                _f(ERROR, "V004", req.id, "requirement has no parent (orphan)")
            )

    # -- V005 L2 rationale + numeric fit criterion --------------------------
    for req in model.requirements:
        if req.level != "L2":
            continue
        if not req.rationale.strip():
            findings.append(_f(ERROR, "V005", req.id, "L2 requirement has an empty rationale"))
        if not req.fit_criterion.strip():
            findings.append(
                _f(ERROR, "V005", req.id, "L2 requirement has an empty fit_criterion")
            )
        elif not any(char.isdigit() for char in req.fit_criterion):
            findings.append(
                _f(
                    ERROR,
                    "V005",
                    req.id,
                    "L2 fit_criterion has no number or unit: "
                    f"'{req.fit_criterion}'",
                )
            )

    # -- V006 referenced interfaces exist -----------------------------------
    for req in model.requirements:
        for if_id in req.interfaces:
            if if_id not in model.interfaces_by_id:
                findings.append(
                    _f(ERROR, "V006", req.id, f"references unknown interface '{if_id}'")
                )

    # -- V007 interface endpoints exist -------------------------------------
    for iface in model.interfaces:
        if iface.source not in model.actors_by_id:
            findings.append(
                _f(ERROR, "V007", iface.id, f"source actor '{iface.source}' does not exist")
            )
        if iface.sink not in model.actors_by_id:
            findings.append(
                _f(ERROR, "V007", iface.id, f"sink actor '{iface.sink}' does not exist")
            )

    # -- V008 parent graph is acyclic ---------------------------------------
    parent_of = {req.id: req.parent for req in model.requirements}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, path: list[str]) -> None:
        if node in visited:
            return
        if node in visiting:
            cycle = " -> ".join(path + [node])
            findings.append(_f(ERROR, "V008", node, f"parent cycle: {cycle}"))
            return
        visiting.add(node)
        parent = parent_of.get(node, "")
        if parent in parent_of:
            visit(parent, path + [node])
        visiting.discard(node)
        visited.add(node)

    for req_id in parent_of:
        visit(req_id, [])

    return _dedupe(findings)


def validate_all(model: Model) -> list[Finding]:
    """Run every rule family in the dossier (18 rules)."""

    findings = list(validate(model))
    # Imported lazily so the base module stays importable on its own.
    from .roadmap import roadmap_findings
    from .safety import safety_findings
    from .trace import trace_findings

    findings.extend(trace_findings(model))
    findings.extend(safety_findings(model))
    findings.extend(roadmap_findings(model))
    return _dedupe(findings)


def _dedupe(findings: list[Finding]) -> list[Finding]:
    unique = {(f.severity, f.rule_id, f.object_id, f.message): f for f in findings}
    return [unique[key] for key in sorted(unique)]


def error_count(findings: list[Finding]) -> int:
    return sum(1 for f in findings if f.severity == ERROR)


def warning_count(findings: list[Finding]) -> int:
    return sum(1 for f in findings if f.severity == WARNING)
