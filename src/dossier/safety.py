"""FMEA scoring, RPN ranking, timing budgets, and rules V020-V022."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from .model import FailureMode, Model
from .requirements import md
from .trace import covering_cases
from .validate import ERROR, WARNING, Finding, _f


def timing_margin(fm: FailureMode) -> int:
    return fm.ftti_ms - (fm.detection_latency_ms + fm.reaction_latency_ms)


def safety_findings(model: Model) -> list[Finding]:
    """Rules V020-V022."""

    model.reindex()
    findings: list[Finding] = []

    for fm in model.failure_modes:
        margin = timing_margin(fm)
        if margin <= 0:
            findings.append(
                _f(
                    ERROR,
                    "V020",
                    fm.id,
                    f"timing margin {margin} ms is not positive "
                    f"(detection {fm.detection_latency_ms} + reaction "
                    f"{fm.reaction_latency_ms} >= FTTI {fm.ftti_ms})",
                )
            )

        if not fm.mitigating_requirements:
            findings.append(
                _f(ERROR, "V021", fm.id, "failure mode cites no mitigating requirement")
            )
        for req_id in fm.mitigating_requirements:
            req = model.requirements_by_id.get(req_id)
            if req is None:
                findings.append(
                    _f(ERROR, "V021", fm.id, f"mitigating requirement '{req_id}' does not exist")
                )
            elif not covering_cases(model, req_id):
                findings.append(
                    _f(
                        ERROR,
                        "V021",
                        fm.id,
                        f"mitigating requirement '{req_id}' has no verification case "
                        "(broken FM -> MRMS -> VC chain)",
                    )
                )

        if fm.severity >= 9 and fm.detection_mechanism_count() < 2:
            findings.append(
                _f(
                    WARNING,
                    "V022",
                    fm.id,
                    f"severity {fm.severity} mode has a single detection mechanism: "
                    f"'{fm.detection_mechanism}'",
                )
            )

    return findings


def safety_metrics(model: Model) -> dict:
    model.reindex()
    fms = model.failure_modes
    findings = safety_findings(model)
    margins = [(timing_margin(fm), fm.id) for fm in fms]
    worst_margin_value, worst_id = min(margins) if margins else (0, "")
    worst = model.failure_modes_by_id.get(worst_id)
    ranked = sorted(fms, key=lambda fm: (-fm.rpn, fm.id))
    top = [
        {
            "id": fm.id,
            "failure_mode": fm.failure_mode,
            "severity": fm.severity,
            "occurrence": fm.occurrence,
            "detection_rank": fm.detection_rank,
            "rpn": fm.rpn,
            "margin_ms": timing_margin(fm),
        }
        for fm in ranked[:10]
    ]
    severity_ge_9 = sorted(fm.id for fm in fms if fm.severity >= 9)
    single_mechanism = sorted(
        fm.id for fm in fms if fm.detection_mechanism_count() < 2
    )
    category_counts = Counter(fm.detection_category for fm in fms)
    mechanism_counts = Counter(
        "single" if fm.detection_mechanism_count() < 2 else "multiple" for fm in fms
    )
    return {
        "failure_modes": len(fms),
        "top_rpn": ranked[0].rpn if ranked else 0,
        "top_10": top,
        "worst_margin": {
            "failure_mode_id": worst_id,
            "failure_mode": worst.failure_mode if worst else "",
            "item": worst.item if worst else "",
            "margin_ms": worst_margin_value,
            "detection_latency_ms": worst.detection_latency_ms if worst else 0,
            "reaction_latency_ms": worst.reaction_latency_ms if worst else 0,
            "ftti_ms": worst.ftti_ms if worst else 0,
        },
        "mean_margin_ms": round(
            sum(timing_margin(fm) for fm in fms) / len(fms), 2
        )
        if fms
        else 0.0,
        "severity_ge_9": len(severity_ge_9),
        "severity_ge_9_ids": severity_ge_9,
        "single_detection_ids": single_mechanism,
        "detection_categories": dict(sorted(category_counts.items())),
        "detection_mechanism_counts": dict(sorted(mechanism_counts.items())),
        "margin_errors": sum(1 for f in findings if f.rule_id == "V020"),
        "chain_errors": sum(1 for f in findings if f.rule_id == "V021"),
        "detection_warnings": sum(1 for f in findings if f.rule_id == "V022"),
    }


def _status(margin: int) -> str:
    return "OK" if margin > 0 else "**VIOLATION**"


def _full_table(model: Model) -> str:
    lines = [
        "| ID | Item | Failure mode | S | O | D | RPN | Detection (ms) | Reaction (ms) | FTTI (ms) | Margin (ms) | Status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for fm in model.failure_modes:
        margin = timing_margin(fm)
        lines.append(
            f"| {md(fm.id)} | {md(fm.item)} | {md(fm.failure_mode)} | {fm.severity} | "
            f"{fm.occurrence} | {fm.detection_rank} | {fm.rpn} | "
            f"{fm.detection_latency_ms} | {fm.reaction_latency_ms} | {fm.ftti_ms} | "
            f"{margin} | {_status(margin)} |"
        )
    return "\n".join(lines)


def _detail_table(model: Model) -> str:
    lines = [
        "| ID | Cause | Local effect | System effect | Detection mechanism | Reaction | Residual risk |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for fm in model.failure_modes:
        lines.append(
            f"| {md(fm.id)} | {md(fm.cause)} | {md(fm.local_effect)} | "
            f"{md(fm.system_effect)} | {md(fm.detection_mechanism)} | "
            f"{md(fm.reaction)} | {md(fm.residual_risk)} |"
        )
    return "\n".join(lines)


def _ranking_table(metrics: dict) -> str:
    lines = [
        "| Rank | ID | Failure mode | S | O | D | RPN | Margin (ms) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for rank, row in enumerate(metrics["top_10"], start=1):
        lines.append(
            f"| {rank} | {md(row['id'])} | {md(row['failure_mode'])} | "
            f"{row['severity']} | {row['occurrence']} | {row['detection_rank']} | "
            f"{row['rpn']} | {row['margin_ms']} |"
        )
    return "\n".join(lines)


def _timing_table(model: Model) -> str:
    lines = [
        "| Rank | ID | Detection (ms) | Reaction (ms) | Used (ms) | FTTI (ms) | Margin (ms) | Status |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    rows = sorted(model.failure_modes, key=lambda fm: (timing_margin(fm), fm.id))
    for rank, fm in enumerate(rows, start=1):
        used = fm.detection_latency_ms + fm.reaction_latency_ms
        lines.append(
            f"| {rank} | {md(fm.id)} | {fm.detection_latency_ms} | "
            f"{fm.reaction_latency_ms} | {used} | {fm.ftti_ms} | "
            f"{timing_margin(fm)} | {_status(timing_margin(fm))} |"
        )
    return "\n".join(lines)


def _chain_table(model: Model) -> tuple[str, int]:
    lines = [
        "| FM | Mitigating requirement | Requirement title | Verification cases | Methods | Chain status |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    broken = 0
    for fm in model.failure_modes:
        for req_id in fm.mitigating_requirements:
            req = model.requirements_by_id.get(req_id)
            if req is None:
                broken += 1
                lines.append(
                    f"| {md(fm.id)} | {md(req_id)} | — | — | — | **BROKEN: missing requirement** |"
                )
                continue
            cases = covering_cases(model, req_id)
            if not cases:
                broken += 1
                lines.append(
                    f"| {md(fm.id)} | {md(req_id)} | {md(req.title)} | — | — | "
                    "**BROKEN: no verification case** |"
                )
                continue
            methods = sorted({vc.method for vc in cases})
            lines.append(
                f"| {md(fm.id)} | {md(req_id)} | {md(req.title)} | "
                f"{md(', '.join(vc.id for vc in cases))} | {md(', '.join(methods))} | OK |"
            )
    return "\n".join(lines), broken


def _distribution_tables(metrics: dict) -> str:
    lines = [
        "### By detection category",
        "",
        "| Category | Failure modes |",
        "| --- | --- |",
    ]
    for category, count in metrics["detection_categories"].items():
        lines.append(f"| {md(category)} | {count} |")
    lines.extend(
        [
            "",
            "### By number of independent mechanisms",
            "",
            "| Mechanism count | Failure modes |",
            "| --- | --- |",
        ]
    )
    for label in ("single", "multiple"):
        lines.append(f"| {label} | {metrics['detection_mechanism_counts'].get(label, 0)} |")
    return "\n".join(lines)


def generate_fmea(model: Model, out_dir: str | Path) -> dict:
    """Write fmea.md and return the safety metrics."""

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    metrics = safety_metrics(model)
    findings = safety_findings(model)
    chain_table, broken = _chain_table(model)

    worst = metrics["worst_margin"]
    lines: list[str] = [
        "# FMEA and Fail-Operational Timing Budget",
        "",
        "> Generated from `model/fmea.yaml` by `dossier fmea`. Do not edit by hand.",
        "",
        "## Summary",
        "",
        "| Metric | Value |",
        "| --- | --- |",
        f"| Failure modes analysed | {metrics['failure_modes']} |",
        f"| Top RPN | {metrics['top_rpn']} |",
        f"| Worst-case timing margin | {worst['margin_ms']} ms |",
        f"| Worst-case chain | {md(worst['failure_mode_id'])} — {md(worst['failure_mode'])} |",
        f"| Worst-case budget | {worst['detection_latency_ms']} ms detection + "
        f"{worst['reaction_latency_ms']} ms reaction vs {worst['ftti_ms']} ms FTTI |",
        f"| Mean timing margin | {metrics['mean_margin_ms']:.2f} ms |",
        f"| Severity >= 9 modes | {metrics['severity_ge_9']} |",
        f"| Timing errors (V020) | {metrics['margin_errors']} |",
        f"| Broken mitigation chains (V021) | {metrics['chain_errors']} |",
        f"| Single-detection warnings (V022) | {metrics['detection_warnings']} |",
        "",
        "RPN = severity x occurrence x detection rank. Margin = FTTI - "
        "(detection latency + reaction latency); every margin must be strictly "
        "positive.",
        "",
        "## Full FMEA table",
        "",
        _full_table(model),
        "",
        "## Failure-mode detail",
        "",
        _detail_table(model),
        "",
        "## RPN ranking (top 10)",
        "",
        _ranking_table(metrics),
        "",
        "## Timing budget (sorted by margin)",
        "",
        _timing_table(model),
        "",
        "## Detection mechanism distribution",
        "",
        _distribution_tables(metrics),
        "",
        "## FM -> MRMS -> VC chain",
        "",
        f"Broken links: {broken}. Every mitigating requirement must resolve and "
        "must itself be covered by at least one verification case.",
        "",
        chain_table,
        "",
        "## Rule findings (V020-V022)",
        "",
    ]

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
        lines.append("_No V020-V022 findings._")

    (out / "fmea.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return metrics
