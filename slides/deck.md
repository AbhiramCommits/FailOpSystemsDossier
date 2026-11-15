---
marp: true
theme: default
paginate: true
title: MRM-S Fail-Operational Supervisor
description: Requirements, verification, safety and roadmap for a robotaxi minimal-risk supervisor
---

# MRM-S
## The fail-operational supervisor behind a driverless stop

**A validated systems-engineering dossier, not a slide deck**

4 capabilities · 12 L1 · 48 L2 · 38 verification cases · 26 FMEA rows

---

# The problem

A robotaxi has no driver to take over.

- Making failures rare is necessary, **not sufficient**.
- The hard question is the seconds **after** a failure.
- Stopping in a live lane can create a second hazard.
- Operations and the rider must stay in the loop.

**The MRM-S owns detection, decision, constrained stop, and handoff.**

---

# The claim

> For any single-point failure of a primary driving channel, the MRM-S
> detects the failure, selects a degraded mode, commands and tracks a
> constrained stop, reaches standstill in a safe location, and hands off to
> Operations and Field Rescue without driver intervention.

Scope: single-point channel failure. Not common-cause loss, not perception
outside the ODD, not malicious actuation.

---

# Context: 13 actors, 24 interfaces

```mermaid
flowchart LR
  V["Vehicle<br/>brake · steering · power/compute · HMI"]
  A["Autonomy<br/>perception · planner · health monitor"]
  O["Operations<br/>TeleGuidance · Fleet Ops · Rescue"]
  E["External<br/>rider · homologation authority"]
  M["MRM-S"]
  V <-->|"IF-001..006, IF-020..023"| M
  A <-->|"IF-007..011, IF-022"| M
  O <-->|"IF-012..015, IF-024"| M
  E <-->|"IF-016..019"| M
```

Every interface has a source, sink, protocol, rate and criticality.
The control table is generated from YAML.

---

# Inside the supervisor

```mermaid
flowchart LR
  FA["Fault Arbiter"] --> DMS["Degraded Mode Selector"]
  DMS --> TC["Trajectory Constrainer"]
  DMS --> ON["Ops Notifier"]
  DMS --> RC["Rider Communicator"]
  TC --> ACT["Brake / Steering"]
  ON --> OPS["Operations"]
  RC --> RDR["Rider"]
  FA --> EL["Evidence Logger"]
  DMS --> EL
  TC --> EL
  ON --> EL
  RC --> EL
```

Six blocks. One decision authority. One evidence trail.

---

# Requirement decomposition

| Level | Count |
| --- | ---: |
| Stakeholder capabilities (CAP) | 4 |
| L1 system requirements (SYS) | 12 |
| L2 subsystem requirements (MRMS) | 48 |

- Every L2 has a rationale and a **numeric fit criterion**.
- Interfaces are referenced by ID, not by prose.
- 18 validation rules fail CI on a broken parent, missing interface, or uncovered L2.

Coverage: **48 of 48 L2 requirements**.

---

# Traceability is a gate, not a report

| Metric | Value |
| --- | ---: |
| Verification cases | 38 |
| Requirement-to-case links | 55 |
| L2 coverage | **100.00%** |
| Orphans | 0 |
| Redundantly verified | 7 |
| Average cases per L2 | 1.15 |

Method mix: 11 HIL · 13 bench · 12 simulation · 5 vehicle · 7 analysis
(declared requirement methods).

`trace --strict` fails below 100% or on any orphan.

---

# FMEA: the highest RPN rows

| ID | Failure mode | S | O | D | RPN |
| --- | --- | ---: | ---: | ---: | ---: |
| FM-013 | Localization divergence missed | 9 | 4 | 5 | **180** |
| FM-018 | Stuck in degraded mode | 8 | 4 | 5 | **160** |
| FM-015 | Arbiter software fault | 10 | 3 | 4 | **120** |
| FM-001 | Compute heartbeat loss | 9 | 4 | 3 | 108 |
| FM-005 | Brake circuit degraded | 9 | 4 | 3 | 108 |

26 failure modes · 14 with severity 9 or above · 2 single-detection warnings.

---

# Timing: the chain to watch

**FM-006, brake actuator stuck off**

- Detection: 80 ms
- Reaction: 150 ms
- FTTI: 300 ms
- **Margin: 70 ms**

26 of 26 margins are strictly positive.
Mean margin: 22,340.96 ms (dominated by slow evidence-retention rows).

`fmea --strict` fails on a zero or negative margin.

---

# Fault tree: how the top event happens

```mermaid
flowchart TD
  T["Fails to reach MRC"] --> O{{"OR"}}
  O --> D["Detection fails<br/>FM-001 · FM-003 · FM-004 · FM-013"]
  O --> C["Decision fails<br/>FM-015 · FM-016 · FM-018"]
  O --> A["Control fails<br/>FM-005 · FM-006 · FM-007 · FM-008 · FM-014"]
  O --> E["Energy fails<br/>FM-009 AND FM-010"]
  O --> S["MRC not sustained<br/>FM-022 · FM-026"]
```

Every basic event is an FMEA row with a budget and a mitigating requirement.

---

# Five quarters to homologation

```mermaid
gantt
  title MRM-S capability plan
  dateFormat YYYY-MM-DD
  axisFormat %Y-%m
  section PH-1
  Requirements baseline :ph1, 2027-01-01, 2027-03-31
  section PH-2
  Simulation credibility :ph2, 2027-04-01, 2027-06-30
  section PH-3
  HIL bring-up :ph3, 2027-07-01, 2027-09-30
  section PH-4
  Closed-course validation :ph4, 2027-10-01, 2027-12-31
  section PH-5
  Evidence package :ph5, 2028-01-01, 2028-03-31
```

Verified burndown: 18.75% → 35.42% → 70.83% → 91.67% → **100%**.

---

# Top five risks

| Risk | Category | Score | Early warning |
| --- | --- | ---: | --- |
| RSK-06 | Supplier | **20** | Second compute ECU lead time > 26 weeks |
| RSK-01 | Schedule | **16** | HIL commissioning misses the four-week lookahead |
| RSK-04 | Technical | **16** | Canyon scenes show poor divergence detection |
| RSK-02 | Schedule | **15** | Two build-readiness reviews with open harness items |
| RSK-03 | Technical | **15** | Cold-chamber brake reaction above 130 ms |

13 open risks. Every one has a trigger, a mitigation and a contingency.

---

# CI gates on every push

1. `validate` — 18 rules, 0 errors
2. `trace --strict` — 100% L2 coverage, 0 orphans
3. `fmea --strict` — every timing margin > 0
4. `roadmap --strict` — every L2 scoped once, gates identical
5. `build --check` — stale generated docs fail the build
6. `pytest --cov` — 55 tests, 91% coverage
7. `linkcheck` — every relative link and model ID resolves

---

# The ask

**Approve:**
1. The 4 / 12 / 48 requirements baseline and interface control table.
2. The 38-case verification plan and the 100% trace gate.
3. The FMEA and timing argument, including the 70 ms margin.
4. The five-quarter roadmap Q1 2027 → Q1 2028.

**Accept:** two V022 single-detection warnings with named actions.

**Recommended:** Option A — approve the baseline and PH-1/PH-2 funding,
with the second-source supplier and HIL booking as PH-2 exit conditions.

Full argument: `docs/04-design-review.md`.
