"""Bidirectional traceability, coverage metrics, and rules V010-V013."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .model import Model, Requirement, VerificationCase
from .regions import replace_region
from .requirements import md
from .validate import ERROR, Finding, _f

METHODS = ["analysis", "simulation", "hil", "bench", "vehicle"]


def covering_cases(model: Model, req_id: str) -> list[VerificationCase]:
    return [vc for vc in model.verification_cases if req_id in vc.covers]


def forward_trace(model: Model) -> dict[str, list[str]]:
    """Requirement -> verification case ids (direct coverage)."""

    model.reindex()
    return {
        req.id: [vc.id for vc in covering_cases(model, req.id)]
        for req in model.requirements
    }


def backward_trace(model: Model) -> dict[str, list[str]]:
    """Verification case -> existing requirement ids it covers."""

    model.reindex()
    return {
        vc.id: [req_id for req_id in vc.covers if req_id in model.requirements_by_id]
        for vc in model.verification_cases
    }


def _capability_reaches_case(model: Model, cap_id: str) -> bool:
    for sys_req in model.children_of(cap_id):
        for l2 in model.children_of(sys_req.id):
            if covering_cases(model, l2.id):
                return True
    return False


def trace_findings(model: Model) -> list[Finding]:
    """Rules V010-V013."""

    model.reindex()
    findings: list[Finding] = []
    l2 = model.l2_requirements()

    for req in l2:
        cases = covering_cases(model, req.id)
        if not cases:
            findings.append(
                _f(ERROR, "V010", req.id, "L2 requirement has no verification case")
            )
            continue
        methods = {vc.method for vc in cases}
        if req.verification_method not in methods:
            findings.append(
                _f(
                    ERROR,
                    "V012",
                    req.id,
                    f"declared method '{req.verification_method}' is not represented; "
                    f"covering methods are {sorted(methods)}",
                )
            )

    for vc in model.verification_cases:
        existing = [req_id for req_id in vc.covers if req_id in model.requirements_by_id]
        if not existing:
            findings.append(
                _f(
                    ERROR,
                    "V011",
                    vc.id,
                    "verification case covers no existing requirement (orphan case)",
                )
            )
        for req_id in vc.covers:
            if req_id not in model.requirements_by_id:
                findings.append(
                    _f(ERROR, "V011", vc.id, f"covers unknown requirement '{req_id}'")
                )

    for cap in model.capabilities:
        if not _capability_reaches_case(model, cap.id):
            findings.append(
                _f(
                    ERROR,
                    "V013",
                    cap.id,
                    "capability has no path from its requirements to a verification case",
                )
            )

    return findings


def trace_metrics(model: Model) -> dict:
    """Every coverage number used by the dossier and metrics.json."""

    model.reindex()
    l1 = model.l1_requirements()
    l2 = model.l2_requirements()
    links: list[tuple[str, str]] = []
    covered: list[Requirement] = []
    redundant: list[str] = []
    gap_ids: list[str] = []
    case_counts: dict[str, int] = {}

    for req in l2:
        cases = covering_cases(model, req.id)
        case_counts[req.id] = len(cases)
        links.extend((req.id, vc.id) for vc in cases)
        if cases:
            covered.append(req)
            if len({vc.method for vc in cases}) > 1:
                redundant.append(req.id)
        else:
            gap_ids.append(req.id)

    total_l2 = len(l2)
    covered_count = len(covered)
    coverage_pct = round(100.0 * covered_count / total_l2, 2) if total_l2 else 0.0

    def breakdown(attribute: str) -> dict[str, dict[str, float | int]]:
        result: dict[str, dict[str, float | int]] = {}
        values = sorted({getattr(req, attribute) for req in l2})
        for value in values:
            group = [req for req in l2 if getattr(req, attribute) == value]
            group_covered = [req for req in group if case_counts[req.id] > 0]
            result[str(value)] = {
                "total": len(group),
                "covered": len(group_covered),
                "pct": round(100.0 * len(group_covered) / len(group), 2),
            }
        return result

    orphan_cases = [
        vc.id
        for vc in model.verification_cases
        if not any(req_id in model.requirements_by_id for req_id in vc.covers)
    ]
    unknown_refs = sorted(
        {
            req_id
            for vc in model.verification_cases
            for req_id in vc.covers
            if req_id not in model.requirements_by_id
        }
    )

    l1_rolled_up = sum(
        1
        for sys_req in l1
        if any(case_counts.get(child.id, 0) > 0 for child in model.children_of(sys_req.id))
    )

    return {
        "total_requirements": len(model.requirements),
        "l1_requirements": len(l1),
        "l2_requirements": total_l2,
        "l2_covered": covered_count,
        "l1_covered_by_rollup": l1_rolled_up,
        "coverage_pct": coverage_pct,
        "coverage_by_discipline": breakdown("owner_discipline"),
        "coverage_by_method": breakdown("verification_method"),
        "verification_cases": len(model.verification_cases),
        "total_links": len(links),
        "average_cases_per_requirement": round(len(links) / total_l2, 2) if total_l2 else 0.0,
        "redundantly_verified": len(redundant),
        "redundantly_verified_ids": sorted(redundant),
        "orphan_cases": len(orphan_cases),
        "orphan_case_ids": sorted(orphan_cases),
        "unknown_requirement_refs": unknown_refs,
        "gaps": sorted(gap_ids),
        "cases_by_method": dict(sorted(Counter(vc.method for vc in model.verification_cases).items())),
        "cases_by_level": dict(sorted(Counter(vc.level for vc in model.verification_cases).items())),
    }


def _forward_table(model: Model) -> str:
    lines = [
        "| Requirement | Level | Discipline | Declared method | Cases | Covering cases | Methods applied | Status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for req in model.requirements:
        if req.level != "L2":
            continue
        cases = covering_cases(model, req.id)
        methods = sorted({vc.method for vc in cases})
        status = "COVERED" if cases else "**GAP**"
        lines.append(
            f"| {md(req.id)} | {md(req.level)} | {md(req.owner_discipline)} | "
            f"{md(req.verification_method)} | {len(cases)} | "
            f"{md(', '.join(vc.id for vc in cases)) if cases else '—'} | "
            f"{md(', '.join(methods)) if methods else '—'} | {status} |"
        )
    return "\n".join(lines)


def _rollup_table(model: Model) -> str:
    lines = [
        "| L1 requirement | L2 children | Children covered | Direct cases on children | Roll-up status |",
        "| --- | --- | --- | --- | --- |",
    ]
    for sys_req in model.l1_requirements():
        children = model.children_of(sys_req.id)
        case_total = sum(len(covering_cases(model, child.id)) for child in children)
        covered = sum(1 for child in children if covering_cases(model, child.id))
        status = "PASS" if children and covered == len(children) else "**GAP**"
        lines.append(
            f"| {md(sys_req.id)} | {len(children)} | {covered} | {case_total} | {status} |"
        )
    return "\n".join(lines)


def _backward_table(model: Model) -> str:
    lines = [
        "| Case | Method | Level | Owner | Requirement count | Covers |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for vc in model.verification_cases:
        existing = [req_id for req_id in vc.covers if req_id in model.requirements_by_id]
        lines.append(
            f"| {md(vc.id)} | {md(vc.method)} | {md(vc.level)} | "
            f"{md(vc.owner_discipline)} | {len(existing)} | "
            f"{md(', '.join(existing)) if existing else '**none**'} |"
        )
    return "\n".join(lines)


def _breakdown_table(breakdown: dict[str, dict[str, float | int]], label: str) -> str:
    lines = [
        f"| {label} | L2 requirements | Covered | Coverage |",
        "| --- | --- | --- | --- |",
    ]
    for key, value in breakdown.items():
        lines.append(
            f"| {md(key)} | {value['total']} | {value['covered']} | {value['pct']:.2f}% |"
        )
    return "\n".join(lines)


def trace_summary_table(metrics: dict) -> str:
    return "\n".join(
        [
            "| Metric | Value |",
            "| --- | --- |",
            f"| L2 requirements | {metrics['l2_requirements']} |",
            f"| L2 requirements covered | {metrics['l2_covered']} |",
            f"| Coverage | {metrics['coverage_pct']:.2f}% |",
            f"| Verification cases | {metrics['verification_cases']} |",
            f"| Requirement-to-case links | {metrics['total_links']} |",
            f"| Average cases per L2 requirement | {metrics['average_cases_per_requirement']:.2f} |",
            f"| Redundantly verified requirements | {metrics['redundantly_verified']} |",
            f"| Orphan cases | {metrics['orphan_cases']} |",
            f"| Gaps | {len(metrics['gaps'])} |",
        ]
    )


def generate_traceability(model: Model, out_dir: str | Path, docs_dir: str | Path) -> dict:
    """Write traceability.md and metrics.json, and refresh the trace-summary region."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    metrics = trace_metrics(model)
    findings = trace_findings(model)

    lines: list[str] = [
        "# Bidirectional Traceability Matrix",
        "",
        "> Generated from `model/` by `dossier trace`. Do not edit by hand.",
        "",
        "## Coverage summary",
        "",
        trace_summary_table(metrics),
        "",
        "## Forward trace — requirement to verification case",
        "",
        _forward_table(model),
        "",
        "## System-level roll-up",
        "",
        _rollup_table(model),
        "",
        "## Backward trace — verification case to requirement",
        "",
        _backward_table(model),
        "",
        "## Coverage by owner discipline",
        "",
        _breakdown_table(metrics["coverage_by_discipline"], "Discipline"),
        "",
        "## Coverage by declared verification method",
        "",
        _breakdown_table(metrics["coverage_by_method"], "Method"),
        "",
        "## Redundantly verified requirements",
        "",
    ]

    if metrics["redundantly_verified_ids"]:
        lines.extend(
            [
                "| Requirement | Methods | Cases |",
                "| --- | --- | --- |",
            ]
        )
        for req_id in metrics["redundantly_verified_ids"]:
            cases = covering_cases(model, req_id)
            methods = sorted({vc.method for vc in cases})
            lines.append(
                f"| {md(req_id)} | {md(', '.join(methods))} | "
                f"{md(', '.join(vc.id for vc in cases))} |"
            )
    else:
        lines.append("_None._")

    lines.extend(["", "## Gaps", ""])
    if metrics["gaps"]:
        lines.extend(["| Requirement | Reason |", "| --- | --- |"])
        for req_id in metrics["gaps"]:
            lines.append(f"| {md(req_id)} | no verification case |")
    else:
        lines.append("_None. Every L2 requirement has at least one verification case._")

    lines.extend(["", "## Rule findings (V010-V013)", ""])
    if findings:
        lines.extend(
            [
                "| Severity | Rule | Object | Message |",
                "| --- | --- | --- | --- |",
            ]
        )
        for finding in findings:
            lines.append(
                f"| {finding.severity} | {finding.rule_id} | {md(finding.object_id)} | "
                f"{md(finding.message)} |"
            )
    else:
        lines.append("_No V010-V013 findings._")

    (out / "traceability.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    payload = {
        "schema_version": 1,
        "model": model.counts(),
        "traceability": metrics,
    }
    (out / "metrics.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )

    verification_plan = Path(docs_dir) / "02-verification-plan.md"
    if verification_plan.exists():
        replace_region(verification_plan, "trace-summary", trace_summary_table(metrics))

    return metrics
