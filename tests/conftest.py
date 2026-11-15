"""Shared fixtures for the dossier test suite."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest

from dossier.loader import load_model
from dossier.model import (
    Actor,
    Capability,
    FailureMode,
    Interface,
    Model,
    Phase,
    Requirement,
    Risk,
    VerificationCase,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def real_model() -> Model:
    return load_model(REPO_ROOT / "model")


def base_model() -> Model:
    """A tiny model that passes every rule; tests mutate copies of it."""

    return Model(
        actors=[
            Actor("ACT-01", "Brake", "Vehicle", "Brake actuator"),
            Actor("ACT-02", "Compute", "Vehicle", "Compute platform"),
            Actor("ACT-13", "MRM-S", "System", "System under design"),
        ],
        interfaces=[
            Interface(
                "IF-001",
                "Heartbeat",
                "ACT-02",
                "ACT-13",
                "inbound",
                "heartbeat counter",
                "SOME/IP",
                "critical",
                period_ms=20,
            ),
            Interface(
                "IF-002",
                "Brake Command",
                "ACT-13",
                "ACT-01",
                "outbound",
                "deceleration request",
                "CAN-FD",
                "critical",
                period_ms=20,
            ),
        ],
        capabilities=[
            Capability(
                "CAP-001",
                "Homologation Authority",
                "Reach a minimal risk condition after a single-point failure.",
                "Verified end to end.",
            )
        ],
        requirements=[
            Requirement(
                id="SYS-001",
                title="Detect and stop",
                text="The system shall detect a channel loss and stop.",
                parent="CAP-001",
                level="L1",
                rationale="Top-level behavior.",
                verification_method="hil",
                owner_discipline="Safety",
                asil="D",
                interfaces=["IF-001", "IF-002"],
                status="baselined",
                fit_criterion="Stop within 250 ms.",
            ),
            Requirement(
                id="MRMS-001",
                title="Detect heartbeat loss",
                text="The supervisor shall detect a 40 ms heartbeat gap.",
                parent="SYS-001",
                level="L2",
                rationale="Detection starts the chain.",
                verification_method="hil",
                owner_discipline="Safety",
                asil="D",
                interfaces=["IF-001"],
                status="baselined",
                fit_criterion="Detect within 60 ms over 500 injections.",
            ),
            Requirement(
                id="MRMS-002",
                title="Command the brake",
                text="The supervisor shall command the brake within 250 ms.",
                parent="SYS-001",
                level="L2",
                rationale="Execution completes the chain.",
                verification_method="hil",
                owner_discipline="Vehicle",
                asil="D",
                interfaces=["IF-002"],
                status="baselined",
                fit_criterion="Command within 250 ms over 1,000 faults.",
            ),
        ],
        verification_cases=[
            VerificationCase(
                id="VC-001",
                title="HIL loss campaign",
                method="hil",
                level="system",
                environment="HIL rack",
                entry_criteria=["Plant model correlated"],
                procedure="Inject faults and measure latency.",
                pass_criteria="Detection <= 60 ms and command <= 250 ms.",
                sample_size="N=1,000 faults",
                owner_discipline="Safety",
                covers=["MRMS-001", "MRMS-002"],
                evidence_artifact="evidence/hil/VC-001.pdf",
            )
        ],
        failure_modes=[
            FailureMode(
                id="FM-001",
                item="IF-001",
                failure_mode="Heartbeat stops",
                cause="Compute crash",
                local_effect="No liveness",
                system_effect="Loss of primary channel",
                severity=9,
                occurrence=3,
                detection_rank=2,
                detection_mechanism="Watchdog; CRC monitor",
                detection_category="timing",
                detection_latency_ms=50,
                reaction="Switch and command MRM",
                reaction_latency_ms=100,
                ftti_ms=300,
                mitigating_requirements=["MRMS-001", "MRMS-002"],
                residual_risk="Detected inside budget.",
            )
        ],
        phases=[
            Phase(
                id="PH-1",
                name="Baseline",
                quarter="Q1 2027",
                objective="Baseline the model.",
                entry_criteria=["Charter approved"],
                exit_criteria=["Baseline approved"],
                requirements_in_scope=["MRMS-001", "MRMS-002"],
                verification_in_scope=["VC-001"],
                dependencies=[],
                disciplines=["Safety"],
                deliverables=["Baseline"],
            )
        ],
        risks=[
            Risk(
                id="RSK-01",
                category="technical",
                description="A synthetic risk.",
                likelihood=2,
                impact=3,
                score=6,
                owner_discipline="Safety",
                phases=["PH-1"],
                early_warning="Warning signal.",
                mitigation="Mitigation.",
                contingency="Contingency.",
            )
        ],
    )


@pytest.fixture
def model_factory():
    """Return a callable producing a fresh, clean synthetic model."""

    def _make() -> Model:
        return deepcopy(base_model())

    return _make
