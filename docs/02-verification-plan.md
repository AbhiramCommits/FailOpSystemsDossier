# 02 — Verification Strategy and Evidence Plan

The verification plan answers one question: **what evidence would convince an
independent reviewer that the MRM-S reaches a minimal risk condition after a
single-point failure?** The plan is organised around the requirement classes in
`model/requirements.yaml`, not around the labs that happen to be available. The
same catalogue drives the traceability matrix and the CI gate, so a requirement
cannot be declared verified because a PDF exists somewhere on a share.

## 1. Choosing a method per requirement class

| Requirement class | Examples | Primary method | Why this method |
| --- | --- | --- | --- |
| Timing budgets and detection logic | MRMS-001, MRMS-005, MRMS-006, MRMS-014 | HIL | Only a real-time plant with production binaries and gPTP timestamps measures end-to-end latency without simulated scheduling artefacts. |
| Physical stopping, tracking and egress geometry | MRMS-010, MRMS-011, MRMS-033, MRMS-036, MRMS-038 | Vehicle | Tyre, brake and curb behaviour cannot be validated on a rig; the closed-course run is the only source of truth for lateral deviation and clearance. |
| Rare-event rates and scene coverage | MRMS-003, MRMS-007, MRMS-009, MRMS-012 | Simulation | A false-MRM rate of 1 per 1,000,000 km is not observable in a finite vehicle campaign; simulation supplies the exposure, with credibility argued separately. |
| Data integrity, injection and endurance | MRMS-002, MRMS-008, MRMS-016, MRMS-022, MRMS-032 | Bench | Fault injectors give exact, repeatable corruption and injection counts that would be unsafe or impossible on a vehicle. |
| Architecture and process claims | MRMS-015, MRMS-028, MRMS-040, MRMS-043, MRMS-045, MRMS-048 | Analysis | These are claims about design completeness, retention or auditability; an analysis with a named method and reviewer is the correct evidence, not a test. |
| Remote operations | MRMS-017, MRMS-018, MRMS-019, MRMS-020, MRMS-021, MRMS-024 | HIL + simulation | The cellular path is reproduced deterministically in the lab, while the operator workflow needs a system-level end-to-end view. |

Every L2 requirement declares exactly one method in YAML, and rule V012 requires
at least one covering case of that method. Seven requirements are deliberately
covered by a second method as well (for example MRMS-014 by both analysis and
HIL, MRMS-033 by both bench and vehicle), because a single method leaves a
credibility gap that a reviewer will find.

## 2. The environment ladder

```mermaid
flowchart LR
  MIL["MIL<br/>scenario simulation"] --> SIL["SIL<br/>full software stack"]
  SIL --> HIL["HIL<br/>production binaries,<br/>real-time plant"]
  HIL --> VC["Closed course<br/>instrumented vehicle"]
  VC --> FLEET["Fleet shadow mode<br/>no safety authority"]
  style MIL fill:#eef
  style SIL fill:#eef
  style HIL fill:#fee
  style VC fill:#efe
  style FLEET fill:#f5f5f5
```

**MIL/SIL.** Scene coverage, rare-event rates, path feasibility and escalation
timers. Models are correlated against bench or vehicle measurements before their
results are accepted; an uncorrelated model produces a campaign report, not
evidence.

**HIL.** Detection, decision and command latency, failover, power endurance and
network impairment. The HIL rack runs the released binary on production compute
with a real-time plant model and a synchronized clock. This is where the
fault-to-MRM-command claim is actually measured.

**Closed course.** Lateral deviation, stopping distance, jerk, park-brake hold,
door interlock and curbside clearance. Every run has a safety driver and a
remote kill switch; the vehicle build and software hash must be approved before
the run.

**Fleet shadow mode.** Not used to substantiate the safety claim in this
baseline. It is the next evidence tier for exposure and operational nuisance
rates, and is called out in the limitations section of the README.

## 3. The evidence chain

```mermaid
flowchart TD
  YAML["model/*.yaml<br/>requirements + cases"] --> TRACE["dossier trace<br/>bidirectional matrix"]
  TRACE --> RUN["Executed case<br/>raw logs + report"]
  RUN --> ART["evidence/<VC-id>/<br/>named artifact"]
  ART --> HASH["Hash-chain record<br/>and signed manifest"]
  HASH --> BUNDLE["Signed evidence bundle<br/>IF-019"]
  BUNDLE --> AUTH["Homologation authority<br/>ACT-12"]
```

Each verification case in `model/verification.yaml` names:

- its **method** and **level**, so the environment ladder is explicit;
- **entry criteria**, so a run cannot start from an uncontrolled state;
- **pass criteria** with numbers that mirror the requirement's fit criterion;
- a **sample size or duration**, so statistical claims have an exposure;
- an **evidence artifact**, so the filed object is named before the run happens.

The trace gate (V010-V013) prevents a requirement from silently losing its case,
and `dossier build --check` prevents the generated matrix from drifting away from
the committed YAML. The authority does not receive a folder of PDFs; it receives
a manifest whose every entry is reproducible from the model tag.

## 4. Coverage summary

The table below is generated from the model. It is the same summary printed by
`python -m dossier.cli trace --strict`, and it is the gate that fails CI below
100% L2 coverage or on any orphan case.

<!-- GENERATED:trace-summary -->
| Metric | Value |
| --- | --- |
| L2 requirements | 48 |
| L2 requirements covered | 48 |
| Coverage | 100.00% |
| Verification cases | 38 |
| Requirement-to-case links | 55 |
| Average cases per L2 requirement | 1.15 |
| Redundantly verified requirements | 7 |
| Orphan cases | 0 |
| Gaps | 0 |
<!-- /GENERATED:trace-summary -->

## 5. What would change this plan

Three developments would reopen the method mix. First, a simulation credibility
finding against the localization model would move MRMS-003 and MRMS-012 from
simulation to vehicle-plus-HIL until the model is re-correlated. Second, a brake
actuator supplier change would invalidate MRMS-010, MRMS-011 and MRMS-033 and
force a repeat of the vehicle campaign. Third, an authority position that
simulation cannot substantiate perception rare events would require a
shadow-mode fleet campaign, which is why that tier is kept on the roadmap rather
than discarded.
