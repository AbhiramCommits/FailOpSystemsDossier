"""Command-line interface for the MRM-S dossier toolchain."""

from __future__ import annotations

import argparse
import sys

from .loader import ModelError, load_model
from .validate import RULE_CATALOG, error_count, validate_all, warning_count


def _common_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--model",
        default="model/",
        help="directory containing the YAML model (default: model/)",
    )
    parser.add_argument(
        "--out",
        default="docs/generated",
        help="generated-doc output directory (default: docs/generated)",
    )
    parser.add_argument(
        "--docs",
        default="docs",
        help="hand-written docs directory whose GENERATED regions are refreshed",
    )
    return parser


def _print_findings(findings: list) -> None:
    if not findings:
        print("No findings.")
        return
    width = max((len(f.object_id) for f in findings), default=8)
    width = max(width, 8)
    print(f"{'SEVERITY':<8} {'RULE':<5} {'OBJECT':<{width}}  MESSAGE")
    print(f"{'-'*8} {'-'*5} {'-'*width}  {'-'*60}")
    for finding in findings:
        print(
            f"{finding.severity:<8} {finding.rule_id:<5} "
            f"{finding.object_id:<{width}}  {finding.message}"
        )


def cmd_validate(args: argparse.Namespace) -> int:
    model = load_model(args.model)
    findings = validate_all(model)
    _print_findings(findings)
    errors = error_count(findings)
    warnings = warning_count(findings)
    print(
        f"\nValidation summary: {errors} errors, {warnings} warnings, "
        f"{len(RULE_CATALOG)} rules enforced over {len(model.requirements)} requirements."
    )
    return 1 if errors else 0


def cmd_requirements(args: argparse.Namespace) -> int:
    from .requirements import generate_requirements

    model = load_model(args.model)
    path = generate_requirements(model, args.out, args.docs)
    l2 = len(model.l2_requirements())
    print(
        f"Wrote {path} (capabilities: {len(model.capabilities)}, "
        f"L1: {len(model.l1_requirements())}, L2: {l2})"
    )
    print("Refreshed GENERATED:interfaces region in docs/01-context.md")
    return 0


def cmd_trace(args: argparse.Namespace) -> int:
    from .trace import generate_traceability

    model = load_model(args.model)
    metrics = generate_traceability(model, args.out, args.docs)
    print(
        f"Traceability: {metrics['l2_covered']}/{metrics['l2_requirements']} L2 "
        f"requirements covered ({metrics['coverage_pct']:.2f}%), "
        f"{metrics['verification_cases']} cases, "
        f"{metrics['orphan_cases']} orphan(s), "
        f"{metrics['redundantly_verified']} redundantly verified."
    )
    if metrics["gaps"]:
        print("Gaps: " + ", ".join(metrics["gaps"]))
    print(f"Wrote {args.out}/traceability.md and {args.out}/metrics.json")
    if args.strict and (metrics["coverage_pct"] < 100.0 or metrics["orphan_cases"] > 0):
        print("STRICT GATE FAILED: coverage must be 100% with zero orphans.")
        return 1
    return 0


def cmd_fmea(args: argparse.Namespace) -> int:
    from .safety import generate_fmea

    model = load_model(args.model)
    metrics = generate_fmea(model, args.out)
    worst = metrics["worst_margin"]
    print(
        f"FMEA: {metrics['failure_modes']} failure modes, "
        f"top RPN {metrics['top_rpn']}, worst-case margin "
        f"{worst['margin_ms']} ms ({worst['failure_mode_id']}), "
        f"mean margin {metrics['mean_margin_ms']:.1f} ms, "
        f"{metrics['severity_ge_9']} severity>=9 modes."
    )
    print(
        f"Timing errors: {metrics['margin_errors']}, "
        f"detection warnings: {metrics['detection_warnings']}"
    )
    print(f"Wrote {args.out}/fmea.md")
    if args.strict and (metrics["margin_errors"] or metrics["chain_errors"]):
        print("STRICT GATE FAILED: fix FMEA timing margins and mitigation chains.")
        return 1
    return 0


def cmd_roadmap(args: argparse.Namespace) -> int:
    from .roadmap import generate_roadmap

    model = load_model(args.model)
    metrics = generate_roadmap(model, args.out)
    print(
        f"Roadmap: {metrics['phases']} phases {metrics['quarters'][0]}.."
        f"{metrics['quarters'][-1]}, {metrics['l2_scoped_once']}/"
        f"{metrics['l2_total']} L2 requirements scoped exactly once, "
        f"{metrics['open_risks']} open risks, top score {metrics['top_risk_score']}."
    )
    if metrics["gate_mismatches"]:
        print("Gate mismatches:")
        for mismatch in metrics["gate_mismatches"]:
            print(f"  - {mismatch}")
    print(f"Wrote {args.out}/roadmap.md")
    if args.strict and metrics["errors"]:
        print(f"STRICT GATE FAILED: {metrics['errors']} roadmap error(s).")
        return 1
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    from .build import build, check

    model = load_model(args.model)
    if args.check:
        diffs = check(model, args.out, args.docs)
        if diffs:
            print("STALE DOCUMENTATION DETECTED:")
            for diff in diffs:
                print(f"  - {diff}")
            print("Run 'make dossier' and commit the regenerated files.")
            return 1
        print("Generated documentation is up to date.")
        return 0
    paths = build(model, args.out, args.docs)
    print(f"Built {len(paths)} artifacts:")
    for path in paths:
        print(f"  - {path}")
    return 0


def cmd_linkcheck(args: argparse.Namespace) -> int:
    from .linkcheck import linkcheck

    model = load_model(args.model)
    result = linkcheck(model, ".")
    print(
        f"Linkcheck: {result['files']} Markdown files, {result['links']} links, "
        f"{result['id_refs']} ID references, {len(result['failures'])} failure(s)."
    )
    for failure in result["failures"]:
        print(f"  - {failure}")
    return 1 if result["failures"] else 0


def build_parser() -> argparse.ArgumentParser:
    common = _common_parser()
    parser = argparse.ArgumentParser(
        prog="dossier",
        description="Validate the MRM-S model and generate the systems-engineering dossier.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("validate", parents=[common], help="validate the YAML model")
    p.set_defaults(func=cmd_validate)

    p = sub.add_parser(
        "requirements", parents=[common], help="generate the requirement decomposition"
    )
    p.set_defaults(func=cmd_requirements)

    p = sub.add_parser("trace", parents=[common], help="generate traceability and metrics")
    p.add_argument("--strict", action="store_true", help="fail below 100%% coverage or on orphans")
    p.set_defaults(func=cmd_trace)

    p = sub.add_parser("fmea", parents=[common], help="generate FMEA and timing analysis")
    p.add_argument("--strict", action="store_true", help="fail on margin or chain errors")
    p.set_defaults(func=cmd_fmea)

    p = sub.add_parser("roadmap", parents=[common], help="generate the capability roadmap")
    p.add_argument("--strict", action="store_true", help="fail on roadmap rule errors")
    p.set_defaults(func=cmd_roadmap)

    p = sub.add_parser("build", parents=[common], help="regenerate the whole dossier")
    p.add_argument(
        "--check",
        action="store_true",
        help="regenerate into a temp dir and fail if committed docs are stale",
    )
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("linkcheck", parents=[common], help="check Markdown links and ID references")
    p.set_defaults(func=cmd_linkcheck)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except ModelError as exc:
        print(f"model error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
