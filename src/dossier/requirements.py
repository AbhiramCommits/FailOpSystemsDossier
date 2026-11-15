"""Generate the requirement decomposition document and interface control table."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from .model import Model, Requirement, VerificationCase
from .regions import replace_region

METHODS = ["analysis", "simulation", "hil", "bench", "vehicle"]
DISCIPLINES = ["Vehicle", "Autonomy", "Operations", "Safety", "Homologation"]


def md(text: object) -> str:
    """Make a value safe inside a Markdown table cell."""

    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def rate(iface) -> str:
    if iface.event_driven:
        return "event"
    if iface.period_ms is None:
        return "event"
    return f"{iface.period_ms} ms"


def interface_table(model: Model) -> str:
    lines = [
        "| ID | Name | Source | Sink | Direction | Protocol | Rate | Criticality | Payload |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for iface in model.interfaces:
        lines.append(
            "| {id} | {name} | {source} | {sink} | {direction} | {protocol} | {rate} | "
            "{criticality} | {payload} |".format(
                id=md(iface.id),
                name=md(iface.name),
                source=md(iface.source),
                sink=md(iface.sink),
                direction=md(iface.direction),
                protocol=md(iface.protocol),
                rate=md(rate(iface)),
                criticality=md(iface.criticality),
                payload=md(iface.payload),
            )
        )
    return "\n".join(lines)


def _table(rows: list[Requirement]) -> str:
    lines = [
        "| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for req in rows:
        lines.append(
            "| {id} | {title} | {text} | {fit} | {rationale} | {method} | {disc} | {asil} | "
            "{status} | {ifaces} |".format(
                id=md(req.id),
                title=md(req.title),
                text=md(req.text),
                fit=md(req.fit_criterion),
                rationale=md(req.rationale),
                method=md(req.verification_method),
                disc=md(req.owner_discipline),
                asil=md(req.asil),
                status=md(req.status),
                ifaces=md(", ".join(req.interfaces)) if req.interfaces else "—",
            )
        )
    return "\n".join(lines)


def _count_table(counter: Counter[str], total: int, label: str) -> str:
    lines = [f"| {label} | Count | Share of L2 |", "| --- | --- | --- |"]
    for key in sorted(counter):
        count = counter[key]
        share = (100.0 * count / total) if total else 0.0
        lines.append(f"| {md(key)} | {count} | {share:.1f}% |")
    lines.append(f"| **Total** | **{total}** | **100.0%** |")
    return "\n".join(lines)


def generate_requirements(model: Model, out_dir: str | Path, docs_dir: str | Path) -> Path:
    """Write ``requirements.md`` and refresh the interface control table."""

    model.reindex()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    l1 = model.l1_requirements()
    l2 = model.l2_requirements()
    discipline_counts = Counter(r.owner_discipline for r in l2)
    method_counts = Counter(r.verification_method for r in l2)
    asil_counts = Counter(r.asil for r in l2)
    status_counts = Counter(r.status for r in l2)

    lines: list[str] = [
        "# Requirement Decomposition",
        "",
        "> Generated from `model/` by `dossier requirements`. Do not edit by hand;",
        "> change the YAML and run `make dossier`.",
        "",
        "## Summary",
        "",
        "| Level | Count |",
        "| --- | --- |",
        f"| Stakeholder capabilities (CAP) | {len(model.capabilities)} |",
        f"| L1 system requirements (SYS) | {len(l1)} |",
        f"| L2 subsystem requirements (MRMS) | {len(l2)} |",
        f"| **Total requirements** | **{len(model.requirements)}** |",
        "",
        "### L2 requirements by owner discipline",
        "",
        _count_table(discipline_counts, len(l2), "Discipline"),
        "",
        "### L2 requirements by verification method",
        "",
        _count_table(method_counts, len(l2), "Method"),
        "",
        "### L2 requirements by ASIL",
        "",
        _count_table(asil_counts, len(l2), "ASIL"),
        "",
        "### L2 requirements by status",
        "",
        _count_table(status_counts, len(l2), "Status"),
        "",
        "## Decomposition tree",
        "",
    ]

    for cap in model.capabilities:
        lines.extend(
            [
                f"## {cap.id} — {md(cap.text)}",
                "",
                f"**Stakeholder:** {md(cap.stakeholder)}",
                "",
                f"**Acceptance narrative:** {md(cap.acceptance)}",
                "",
            ]
        )
        sys_reqs = model.children_of(cap.id)
        lines.extend(
            [
                f"### L1 system requirements under {cap.id}",
                "",
                _table(sys_reqs),
                "",
            ]
        )
        for sys_req in sys_reqs:
            children = model.children_of(sys_req.id)
            lines.extend(
                [
                    f"#### {sys_req.id} decomposition ({len(children)} L2 requirements)",
                    "",
                    _table(children),
                    "",
                ]
            )

    path = out / "requirements.md"
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    context = Path(docs_dir) / "01-context.md"
    if context.exists():
        replace_region(context, "interfaces", interface_table(model))
    return path


def verification_counts(model: Model) -> dict[str, int]:
    """Small helper used by tests and the build summary."""

    return {
        "methods": len({vc.method for vc in model.verification_cases}),
        "disciplines": len({vc.owner_discipline for vc in model.verification_cases}),
    }
