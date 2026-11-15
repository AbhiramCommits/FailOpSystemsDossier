"""Roadmap scoping, burndown, risk register, and rules V030-V032."""

from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from .model import Model, Phase
from .requirements import md
from .validate import ERROR, Finding, _f

QUARTER_DATES = {
    "Q1 2027": ("2027-01-01", "2027-03-31"),
    "Q2 2027": ("2027-04-01", "2027-06-30"),
    "Q3 2027": ("2027-07-01", "2027-09-30"),
    "Q4 2027": ("2027-10-01", "2027-12-31"),
    "Q1 2028": ("2028-01-01", "2028-03-31"),
    "Q2 2028": ("2028-04-01", "2028-06-30"),
    "Q3 2028": ("2028-07-01", "2028-09-30"),
    "Q4 2028": ("2028-10-01", "2028-12-31"),
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower()).rstrip(".")


def _phase_indexes(model: Model) -> dict[str, int]:
    return {phase.id: index for index, phase in enumerate(model.phases)}


def scoped_phase(model: Model, req_id: str) -> list[str]:
    """Return one entry per scoping occurrence (duplicates are intentional)."""

    return [
        phase.id
        for phase in model.phases
        for scoped_id in phase.requirements_in_scope
        if scoped_id == req_id
    ]


def _gate_pairs(model: Model) -> tuple[list[str], list[str]]:
    matches: list[str] = []
    mismatches: list[str] = []
    for previous, following in zip(model.phases, model.phases[1:]):
        exit_norms = {_norm(item): item for item in previous.exit_criteria}
        for entry in following.entry_criteria:
            normalized = _norm(entry)
            if normalized in exit_norms:
                matches.append(f"{previous.id} -> {following.id}: {entry}")
                continue
            best_ratio = 0.0
            best_text = ""
            for candidate in exit_norms:
                ratio = SequenceMatcher(None, normalized, candidate).ratio()
                if ratio > best_ratio:
                    best_ratio, best_text = ratio, exit_norms[candidate]
            if best_ratio >= 0.8:
                mismatches.append(
                    f"{previous.id} exit '{best_text}' vs {following.id} entry "
                    f"'{entry}' are {best_ratio:.0%} similar but not identical"
                )
    return matches, mismatches


def roadmap_findings(model: Model) -> list[Finding]:
    """Rules V030-V032."""

    model.reindex()
    findings: list[Finding] = []
    phases = model.phases
    index_of = _phase_indexes(model)
    l2_ids = {req.id for req in model.l2_requirements()}

    # -- V030 every L2 requirement in exactly one phase ---------------------
    for req in model.l2_requirements():
        phases_for_req = scoped_phase(model, req.id)
        if not phases_for_req:
            findings.append(
                _f(ERROR, "V030", req.id, "L2 requirement is not scoped to any phase")
            )
        elif len(phases_for_req) > 1:
            findings.append(
                _f(
                    ERROR,
                    "V030",
                    req.id,
                    f"L2 requirement is scoped multiple times: {phases_for_req}",
                )
            )

    for phase in phases:
        for req_id in phase.requirements_in_scope:
            if req_id not in model.requirements_by_id:
                findings.append(
                    _f(ERROR, "V030", phase.id, f"scopes unknown requirement '{req_id}'")
                )
            elif req_id not in l2_ids:
                findings.append(
                    _f(ERROR, "V030", phase.id, f"scopes non-L2 requirement '{req_id}'")
                )

    # -- V031 every case in a phase; no phase verifies a later requirement --
    case_phases: dict[str, list[str]] = {}
    for phase in phases:
        for case_id in phase.verification_in_scope:
            case_phases.setdefault(case_id, []).append(phase.id)
            if case_id not in model.verification_cases_by_id:
                findings.append(
                    _f(
                        ERROR,
                        "V031",
                        phase.id,
                        f"scopes unknown verification case '{case_id}'",
                    )
                )

    for vc in model.verification_cases:
        if vc.id not in case_phases:
            findings.append(
                _f(ERROR, "V031", vc.id, "verification case is not assigned to any phase")
            )

    for phase in phases:
        current = index_of[phase.id]
        for case_id in phase.verification_in_scope:
            vc = model.verification_cases_by_id.get(case_id)
            if vc is None:
                continue
            for req_id in vc.covers:
                if req_id not in l2_ids:
                    continue
                req_phases = scoped_phase(model, req_id)
                for req_phase in dict.fromkeys(req_phases):
                    if index_of[req_phase] > current:
                        findings.append(
                            _f(
                                ERROR,
                                "V031",
                                phase.id,
                                f"verifies {req_id} which is scoped to later phase {req_phase}",
                            )
                        )

    # -- V032 dependency graph and gate consistency ------------------------
    for phase in phases:
        for dependency in phase.dependencies:
            if dependency not in index_of:
                findings.append(
                    _f(
                        ERROR,
                        "V032",
                        phase.id,
                        f"depends on unknown phase '{dependency}'",
                    )
                )
            elif index_of[dependency] >= index_of[phase.id]:
                findings.append(
                    _f(
                        ERROR,
                        "V032",
                        phase.id,
                        f"dependency '{dependency}' is not an earlier phase",
                    )
                )

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, path: list[str]) -> None:
        if node in visited:
            return
        if node in visiting:
            findings.append(
                _f(ERROR, "V032", node, "phase dependency cycle: " + " -> ".join(path + [node]))
            )
            return
        visiting.add(node)
        phase = model.phases_by_id.get(node)
        if phase:
            for dependency in phase.dependencies:
                if dependency in index_of:
                    visit(dependency, path + [node])
        visiting.discard(node)
        visited.add(node)

    for phase in phases:
        visit(phase.id, [])

    _, mismatches = _gate_pairs(model)
    for mismatch in mismatches:
        findings.append(_f(ERROR, "V032", "roadmap", mismatch))

    return findings


def roadmap_metrics(model: Model) -> dict:
    model.reindex()
    findings = roadmap_findings(model)
    matches, mismatches = _gate_pairs(model)
    l2_ids = {req.id for req in model.l2_requirements()}
    total_l2 = len(l2_ids)

    scoped: set[str] = set()
    verified: set[str] = set()
    burndown: list[dict] = []
    phase_requirements: dict[str, int] = {}
    phase_cases: dict[str, int] = {}

    for phase in model.phases:
        scoped.update(req_id for req_id in phase.requirements_in_scope if req_id in l2_ids)
        phase_requirements[phase.id] = sum(
            1 for req_id in phase.requirements_in_scope if req_id in l2_ids
        )
        phase_cases[phase.id] = len(phase.verification_in_scope)
        for case_id in phase.verification_in_scope:
            vc = model.verification_cases_by_id.get(case_id)
            if vc is None:
                continue
            verified.update(req_id for req_id in vc.covers if req_id in l2_ids)
        burndown.append(
            {
                "phase": phase.id,
                "quarter": phase.quarter,
                "scoped_cumulative": len(scoped),
                "scoped_pct": round(100.0 * len(scoped) / total_l2, 2) if total_l2 else 0.0,
                "verified_cumulative": len(verified),
                "verified_pct": round(100.0 * len(verified) / total_l2, 2) if total_l2 else 0.0,
                "remaining": total_l2 - len(verified),
            }
        )

    scoped_once = sum(1 for req_id in l2_ids if len(scoped_phase(model, req_id)) == 1)
    ranked = sorted(model.risks, key=lambda risk: (-risk.score, risk.id))
    category_counts = Counter(risk.category for risk in model.risks)

    return {
        "phases": len(model.phases),
        "quarters": [phase.quarter for phase in model.phases],
        "l2_total": total_l2,
        "l2_scoped_once": scoped_once,
        "phase_requirements": phase_requirements,
        "phase_cases": phase_cases,
        "burndown": burndown,
        "gate_matches": matches,
        "gate_mismatches": mismatches,
        "open_risks": len(model.risks),
        "top_risk_score": ranked[0].score if ranked else 0,
        "top_risk_id": ranked[0].id if ranked else "",
        "risks_by_category": dict(sorted(category_counts.items())),
        "errors": sum(1 for finding in findings if finding.severity == ERROR),
    }


def _list_cell(items: list[str]) -> str:
    return "<br>".join(md(item) for item in items) if items else "—"


def _gantt(model: Model) -> str:
    lines = [
        "```mermaid",
        "gantt",
        "  title MRM-S capability plan",
        "  dateFormat YYYY-MM-DD",
        "  axisFormat %Y-%m",
    ]
    for phase in model.phases:
        start, end = QUARTER_DATES.get(phase.quarter, ("2027-01-01", "2027-03-31"))
        lines.append(f"  section {phase.id} {phase.name}")
        lines.append(f"  {phase.name} :{phase.id.lower().replace('-', '')}, {start}, {end}")
    lines.append("```")
    return "\n".join(lines)


def _phase_table(model: Model) -> str:
    lines = [
        "| Phase | Quarter | Objective | Entry criteria | Exit criteria | Requirements in scope | Verification in scope | Dependencies | Disciplines | Deliverables |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for phase in model.phases:
        lines.append(
            f"| {md(phase.id)} {md(phase.name)} | {md(phase.quarter)} | "
            f"{md(phase.objective)} | {_list_cell(phase.entry_criteria)} | "
            f"{_list_cell(phase.exit_criteria)} | {_list_cell(phase.requirements_in_scope)} | "
            f"{_list_cell(phase.verification_in_scope)} | {_list_cell(phase.dependencies)} | "
            f"{_list_cell(phase.disciplines)} | {_list_cell(phase.deliverables)} |"
        )
    return "\n".join(lines)


def _burndown_table(metrics: dict) -> str:
    lines = [
        "| Phase | Quarter | Scoped cumulative | Scoped % | Verified cumulative | Verified % | Remaining |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in metrics["burndown"]:
        lines.append(
            f"| {row['phase']} | {row['quarter']} | {row['scoped_cumulative']} | "
            f"{row['scoped_pct']:.2f}% | {row['verified_cumulative']} | "
            f"{row['verified_pct']:.2f}% | {row['remaining']} |"
        )
    return "\n".join(lines)


def _gate_table(metrics: dict) -> str:
    if not metrics["gate_matches"]:
        return "_No identical entry/exit gates between consecutive phases._"
    lines = [
        "| Phase boundary | Identical gate criterion |",
        "| --- | --- |",
    ]
    for match in metrics["gate_matches"]:
        boundary, criterion = match.split(": ", 1)
        lines.append(f"| {md(boundary)} | {md(criterion)} |")
    return "\n".join(lines)


def _risk_table(model: Model) -> str:
    lines = [
        "| Rank | Risk | Category | Description | L | I | Score | Owner | Phases |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    ranked = sorted(model.risks, key=lambda risk: (-risk.score, risk.id))
    for rank, risk in enumerate(ranked, start=1):
        lines.append(
            f"| {rank} | {md(risk.id)} | {md(risk.category)} | {md(risk.description)} | "
            f"{risk.likelihood} | {risk.impact} | {risk.score} | "
            f"{md(risk.owner_discipline)} | {_list_cell(risk.phases)} |"
        )
    return "\n".join(lines)


def _risk_response_table(model: Model) -> str:
    lines = [
        "| Risk | Early-warning signal | Mitigation | Contingency |",
        "| --- | --- | --- | --- |",
    ]
    for risk in sorted(model.risks, key=lambda item: (-item.score, item.id)):
        lines.append(
            f"| {md(risk.id)} | {md(risk.early_warning)} | {md(risk.mitigation)} | "
            f"{md(risk.contingency)} |"
        )
    return "\n".join(lines)


def _risk_heatmap(model: Model) -> str:
    lines = [
        "| Likelihood \\ Impact | 1 | 2 | 3 | 4 | 5 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for likelihood in range(5, 0, -1):
        cells: list[str] = []
        for impact in range(1, 6):
            ids = [
                risk.id
                for risk in model.risks
                if risk.likelihood == likelihood and risk.impact == impact
            ]
            cells.append(", ".join(ids) if ids else "·")
        lines.append(f"| **{likelihood}** | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def generate_roadmap(model: Model, out_dir: str | Path) -> dict:
    """Write roadmap.md and return roadmap metrics."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    metrics = roadmap_metrics(model)
    findings = roadmap_findings(model)

    lines: list[str] = [
        "# Capability Roadmap and Risk Register",
        "",
        "> Generated from `model/roadmap.yaml` and `model/risks.yaml` by "
        "`dossier roadmap`. Do not edit by hand.",
        "",
        "## Phase gantt",
        "",
        _gantt(model),
        "",
        "## Phase plan",
        "",
        _phase_table(model),
        "",
        "## Requirement and verification burndown",
        "",
        _burndown_table(metrics),
        "",
        "## Entry/exit gate consistency",
        "",
        _gate_table(metrics),
        "",
    ]

    if metrics["gate_mismatches"]:
        lines.extend(["**Gate mismatches:**", ""])
        for mismatch in metrics["gate_mismatches"]:
            lines.append(f"- {mismatch}")
        lines.append("")

    lines.extend(
        [
            "## Risk register (sorted by score)",
            "",
            _risk_table(model),
            "",
            "## Risk response plans",
            "",
            _risk_response_table(model),
            "",
            "## Risk heatmap",
            "",
            _risk_heatmap(model),
            "",
            "## Rule findings (V030-V032)",
            "",
        ]
    )

    if findings:
        lines.extend(
            ["| Severity | Rule | Object | Message |", "| --- | --- | --- | --- |"]
        )
        for finding in findings:
            lines.append(
                f"| {finding.severity} | {finding.rule_id} | {md(finding.object_id)} | "
                f"{md(finding.message)} |"
            )
    else:
        lines.append("_No V030-V032 findings._")

    (out / "roadmap.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return metrics
