# 04 — Design Review: MRM-S Fail-Operational Supervisor

**Audience:** mixed technical and non-technical review board.
**Artifacts under review:** the validated model in `model/` and the generated
dossier in `docs/generated/`.
**Decision requested:** approve the requirements baseline and the five-quarter
capability plan, with two named conditions.

## 1. The problem we are solving

A robotaxi has no driver to take over when something breaks. The industry
conversation usually focuses on making failures rare. That is necessary but not
sufficient. The harder question is what the vehicle does in the seconds after a
failure that has already happened. If the answer is "it keeps driving on a
degraded channel and hopes", the vehicle is not fail-operational. If the answer
is "it stops wherever it happens to be", the vehicle may create a second hazard
in a live lane.

The MRM-S (Minimal Risk Maneuver Supervisor) exists to answer that question in
a bounded, testable way. It watches the primary driving channels, decides when a
failure is real, takes constrained control, drives the vehicle to a safe stop,
and keeps Operations and the rider informed until rescue arrives. The project is
delivered as a systems-engineering artifact package rather than a slide deck:
requirements, interfaces, verification cases, FMEA rows, roadmap phases and
risks are YAML, and a Python toolchain validates them and generates the
human-readable dossier. CI fails on a broken trace link, an uncovered
requirement, a non-positive timing margin, or stale generated documentation.

That choice matters for this review. We are not asking the board to trust a
narrative. We are asking it to accept a baseline whose internal consistency is
mechanically enforced and whose every number can be regenerated.

## 2. The claim in one sentence

**For any single-point failure of a primary driving channel, the MRM-S detects
the failure, selects a degraded mode, commands and tracks a constrained stop,
reaches standstill in a safe location, and hands off to Operations and Field
Rescue without driver intervention.**

The claim is deliberately narrow. It does not say the vehicle never fails. It
does not cover common-cause loss of both compute partitions, perception outside
its operational design domain, or malicious actuation. Those are separate
arguments, and the design review should not let this claim quietly expand.

The baseline contains 4 stakeholder capabilities, 12 L1 system requirements and
48 L2 subsystem requirements, with 24 interfaces and 13 context actors. Every L2
requirement has a rationale and a numeric fit criterion. The decomposition is
not decorative: the generated tree in
[generated/requirements.md](generated/requirements.md) is the same data the
validator and the traceability matrix consume.

## 3. Architecture walkthrough

The [context diagram](01-context.md#1-system-context) places the MRM-S at the
centre of four groups: the vehicle platform (brake, steering, redundant power and
compute, in-cabin HMI), the autonomy stack (perception and localization,
planner, health monitor), Operations (TeleGuidance, Fleet Ops, Field Rescue),
and the external stakeholders (rider, homologation authority). The 24 interfaces
are not a sketch. Each has a source, sink, direction, payload summary, protocol,
rate or event trigger, and criticality, and the interface control table is
generated from YAML.

The [internal block view](01-context.md#2-internal-block-view) keeps the
supervisor small on purpose. Six blocks carry the behaviour: Fault Arbiter,
Degraded Mode Selector, Trajectory Constrainer, Ops Notifier, Rider
Communicator, and Evidence Logger. The Fault Arbiter is the only block allowed
to decide that a fault is real. It consumes the validated health aggregate,
requires quorum and debounce, and resolves simultaneous faults with a fixed
priority order. The Mode Selector maps that decision to one degraded mode and
allocates the remaining time and energy budget. The Trajectory Constrainer clips
the planner's nominal path into a feasible stop and tracks it. The notifier and
communicator own the human loop. The Evidence Logger records the whole chain so
the event can be reconstructed.

The [nominal sequence](01-context.md#3-nominal-fail-operational-sequence) walks
one event from a lost heartbeat to a rescue acknowledgment, with timing
annotations at each boundary. The budgets are intentionally explicit: fault
latch within 60 ms, mode selection within 40 ms, trajectory commitment within
100 ms, and first actuator command within 250 ms at the 95th percentile. The
[state machine](01-context.md#4-degraded-mode-state-machine) adds the part that
is easy to forget: recovery. A transient fault can return the vehicle to
NOMINAL before the MRM is committed. Once it is committed, the only forward path
is through MINIMAL_RISK_CONDITION to SAFE_HANDOFF. There is no hidden "resume
mission" transition.

## 4. How we know it works

The verification strategy is in
[02-verification-plan.md](02-verification-plan.md) and the generated matrix is
in [generated/traceability.md](generated/traceability.md). There are 38
verification cases covering 48 of 48 L2 requirements, a 100.00% coverage result
with zero orphan cases. Seven requirements are covered by more than one method,
because a single method leaves a credibility gap that a reviewer will find. The
method mix is deliberate: HIL for timing and failover, vehicle for stopping and
egress geometry, simulation for rare-event rates and scene coverage, bench for
fault injection and endurance, and analysis for architecture and process claims.
Coverage is 100% in every discipline and every method, but that number is a
floor, not the argument.

The FMEA in [generated/fmea.md](generated/fmea.md) analyses 26 failure modes.
The top RPN is 180 for FM-013, localization divergence, because the failure is
silent and the consequence is a wrong stop location. The tightest timing chain
is FM-006, brake actuator stuck off: 80 ms detection plus 150 ms reaction
against a 300 ms fault tolerant time interval, a margin of 70 ms. Every margin
in the baseline is strictly positive, and CI rejects any row that is not. The
mean margin is 22,340.96 ms, dominated by evidence-retention rows; we report it
for completeness but do not use it as a safety indicator. Fourteen failure modes
have severity 9 or above, and two of those currently have a single named
detection mechanism. The validator flags both rather than hiding them.

Two honest caveats belong in front of the board. First, the margins are budgets,
not measurements. The HIL campaign and the closed-course campaign are what turn
them into evidence; that work is scoped to PH-3 and PH-4. Second, the evidence
artifacts named by each verification case are referenced, not stored in this
repository. The package defines the evidence chain and the manifest, but the
actual run logs and reports are produced during the campaigns.

The CI gates are the operating discipline. On every push, the pipeline validates
18 rules, requires 100% traceability, requires positive timing margins, checks
the roadmap scoping and gate consistency, rejects stale generated documents,
runs 55 tests at 91% coverage, and link-checks every Markdown file and model ID.
A broken link or a requirement cited in a document but missing from the model
fails the build.

## 5. The three riskiest open items

**RSK-06, score 20: no qualified second source for the redundant compute ECU.**
This is the highest-scoring risk because it attacks the redundancy the entire
argument depends on. It is retired by qualifying a second ECU, holding a buffer
of 30 units, and making the supplier lead time a tracked exit criterion at the
end of PH-2. If the second source slips, the board should expect a schedule
decision, not a technical workaround.

**RSK-01, score 16: HIL facility availability slips.** The timing claim cannot
be measured without the rack. It is retired by reserving a second rack,
pre-booking the Q3 campaign window, and treating the commissioning milestone as
a four-week lookahead item. The contingency is a reduced-fidelity integration
bench campaign with the latency subset repeated on HIL later.

**RSK-04, score 16: localization divergence false negatives in urban canyons.**
This is also the top FMEA row, FM-013 at RPN 180. It is retired by adding an IMU
consistency check, enriching the canyon scene library, and running the 1,000-run
divergence campaign in VC-002. If the detection rank does not improve, the
fallback is conservative in-lane stopping whenever pose covariance exceeds the
threshold, which is safe but operationally disruptive.

The tightest timing chain, FM-006 at 70 ms, is not in the top three programme
risks by score, but it is the one to watch in PH-3. A cold-temperature brake
measurement above 130 ms would consume the margin.

## 6. What we are asking the review board to approve

We ask for four explicit approvals and one acceptance:

1. **Approve the requirements baseline** of 4 capabilities, 12 L1 and 48 L2
   requirements, with the interface control table as the controlled boundary.
2. **Approve the verification plan** of 38 cases and the evidence chain from
   model tag to signed bundle, including the 100% trace gate.
3. **Approve the FMEA and timing argument**, including the 70 ms worst-case
   margin, on the understanding that the margins become measurements in PH-3
   and PH-4.
4. **Approve the five-quarter roadmap** from Q1 2027 to Q1 2028 and the
   associated risk appetite, with RSK-06 at score 20 as the top open item.
5. **Accept two V022 single-detection warnings** (FM-016 and FM-022) with named
   actions to add the second mechanism, rather than blocking the baseline on
   them.

The decision options are:

- **Option A (recommended):** approve the baseline and PH-1/PH-2 funding now,
  with the supplier gate and the HIL booking as conditions of the PH-2 exit.
- **Option B:** approve conditionally, releasing PH-1 only, and re-review when
  the second compute source is qualified and the HIL rack is commissioned.
- **Option C:** defer the baseline until both conditions are closed. This is the
  lowest schedule risk but delays the earliest evidence by at least one quarter
  and leaves the fail-operational claim without a controlled baseline.

Our recommendation is Option A. The baseline is internally consistent, the
trace and timing gates are already enforcing the hard constraints, and the two
conditions are visible enough to manage without freezing the programme. What we
should not do is approve the claim while treating the evidence chain as
documentation to be written later. The point of this package is that the
evidence chain is the deliverable.
