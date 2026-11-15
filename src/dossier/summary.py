"""Consolidated metrics shared by ``trace`` and ``build``.

Imports are function-local so that this module can be imported from the trace
generator without a circular import at module load time.
"""

from __future__ import annotations

from .model import Model


def consolidated_metrics(model: Model) -> dict:
    from .validate import RULE_CATALOG, error_count, validate_all, warning_count
    from .roadmap import roadmap_metrics
    from .safety import safety_metrics
    from .trace import trace_metrics

    findings = validate_all(model)
    return {
        "schema_version": 1,
        "model": model.counts(),
        "requirements": {
            "capabilities": len(model.capabilities),
            "l1": len(model.l1_requirements()),
            "l2": len(model.l2_requirements()),
            "total": len(model.requirements),
        },
        "validation": {
            "rules": len(RULE_CATALOG),
            "errors": error_count(findings),
            "warnings": warning_count(findings),
            "findings": [finding.as_dict() for finding in findings],
        },
        "traceability": trace_metrics(model),
        "safety": safety_metrics(model),
        "roadmap": roadmap_metrics(model),
    }
