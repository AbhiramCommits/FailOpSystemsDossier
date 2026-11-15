# 03 — Safety Analysis and the Fail-Operational Argument

## 1. The claim

**Claim:** for any single-point failure of a primary driving channel, the MRM-S
detects the failure, selects a degraded mode, commands a constrained minimal risk
maneuver, reaches standstill in a safe location, and hands off to Operations and
Field Rescue without driver intervention.

The claim is deliberately narrower than "the vehicle is safe". It says that one
failure does not remove the ability to stop safely. Common-cause failures that
take out both compute channels, perception beyond its operational design domain,
and malicious actuation are analysed separately and are not covered by this
claim.

## 2. Fault tree

The tree below decomposes the top event into the safety functions that must all
succeed. OR gates mean any child is sufficient to fail the function; the single
AND gate models a fault plus a latent condition (primary rail loss combined with
an already-depleted backup). The basic events are FMEA rows in
`model/fmea.yaml`, and the quantitative margin for each row is generated in
[generated/fmea.md](generated/fmea.md).

```mermaid
flowchart TD
  TOP["TOP EVENT<br/>Vehicle fails to reach a minimal risk condition<br/>after a single-point failure"]

  OR1{{"OR<br/>any required safety function fails"}}
  TOP --> OR1

  DET{{"OR<br/>1. Detection fails"}}
  DEC{{"OR<br/>2. Decision fails"}}
  CTL{{"OR<br/>3. Control or actuation fails"}}
  EN{{"AND<br/>4. Energy exhausted<br/>(fault + latent depletion)"}}
  SUS{{"OR<br/>5. Minimal risk condition not sustained"}}

  OR1 --> DET
  OR1 --> DEC
  OR1 --> CTL
  OR1 --> EN
  OR1 --> SUS

  DET --> FM001["FM-001<br/>compute heartbeat loss undetected"]
  DET --> FM003["FM-003<br/>corrupt object list accepted"]
  DET --> FM004["FM-004<br/>sensor blindness"]
  DET --> FM013["FM-013<br/>localization divergence missed"]

  DEC --> FM015["FM-015<br/>arbiter software fault"]
  DEC --> FM016["FM-016<br/>stale degraded-mode output"]
  DEC --> FM018["FM-018<br/>stuck in degraded mode"]

  CTL --> FM005["FM-005<br/>brake circuit degraded"]
  CTL --> FM006["FM-006<br/>brake actuator stuck off"]
  CTL --> FM007["FM-007<br/>steering actuator locked"]
  CTL --> FM008["FM-008<br/>steering command corrupted"]
  CTL --> FM014["FM-014<br/>total localization loss"]

  EN --> FM009["FM-009<br/>primary power rail lost"]
  EN --> FM010["FM-010<br/>backup battery depleted"]

  SUS --> FM022["FM-022<br/>door unlocks while moving"]
  SUS --> FM026["FM-026<br/>park brake fails to engage"]

  style TOP fill:#fee,stroke:#a00,stroke-width:2px
  style OR1 fill:#fff3cd
  style EN fill:#fff3cd
```

**Not in this tree, and why.** FM-002 (both compute channels lost) is a
common-cause event and is outside the single-point claim; it is mitigated by
power and clock independence but not claimed as fail-operational. FM-011,
FM-019, FM-020, FM-021 and FM-025 affect supervision and rider support, not the
physical ability to stop; they belong to the CAP-002 and CAP-003 analyses.
FM-012, FM-017, FM-023 and FM-024 are security, nuisance, and evidence-integrity
risks with their own arguments.

## 3. The timing argument

The fail-operational claim is only credible if detection plus reaction fits
inside the fault tolerant time interval (FTTI). Every FMEA row carries a
detection latency, a reaction latency, and an FTTI; `dossier fmea` computes
`margin = FTTI - (detection + reaction)` and **fails the build** (rule V020) if
any margin is zero or negative.

The tightest chain in the current baseline is **FM-006, brake actuator stuck
off**: 80 ms detection plus 150 ms reaction against a 300 ms FTTI, a margin of
**70 ms**. That is the chain the programme watches. The next-tightest chains are
FM-002 and FM-013 at 80 ms and FM-001, FM-004 and FM-007 at 100 ms margin. The
mean margin is dominated by slow evidence-retention rows and is therefore
reported for completeness rather than used as a safety indicator.

The margin is a budget, not a measurement. The measured evidence comes from the
HIL campaign (VC-014, VC-015, VC-016) and the closed-course campaign (VC-026,
VC-027). If the measured 95th-percentile latency exceeds the budget, the
requirement fails and the FMEA row is reopened.

## 4. Detection diversity

Rule V022 flags every severity-9-or-higher failure mode whose
`detection_mechanism` field names only one independent mechanism. The current
baseline has **two** such warnings:

| Failure mode | Severity | Single mechanism | Planned second mechanism |
| --- | --- | --- | --- |
| FM-016 | 9 | Mode freshness counter | End-to-end CRC over the selected mode and budget |
| FM-022 | 10 | Speed interlock | Redundant wheel-speed plausibility from IF-022 |

Both are tracked as open actions in the design review. Neither is a silent
single point in the current architecture — FM-016 has an independent mode
selection re-run, and FM-022 has a mechanical door lock that cannot be released
without a standstill signal — but the FMEA should not rely on an implicit second
barrier, so the explicit mechanism is being added.

## 5. Why the claim holds

The argument has four legs, and each one has a named evidence artifact:

1. **Detection is bounded.** Every channel has a liveness or integrity monitor
   with a stated latency (IF-001/IF-020 heartbeat and rail monitors,
   IF-007 CRC and freshness, IF-008 redundant pose comparison). HIL case VC-014
   measures detection at 500 injections; bench cases VC-001 and VC-008 measure
   corruption and isolation.
2. **The decision is deterministic.** The Fault Arbiter consumes only the
   validated health aggregate, requires quorum and debounce, and resolves
   simultaneous faults with a fixed priority table. VC-003 enumerates 10,000
   dual-fault permutations and requires zero nondeterministic outcomes.
3. **Execution is bounded.** The Trajectory Constrainer clips the nominal path
   to the actuator envelope; VC-004 checks feasibility and clearance in 3,000
   scenes, and VC-026 measures 0.4 m lateral deviation and 150 m stopping
   distance on the proving ground.
4. **The end state is sustained.** The park brake, door interlock and curbside
   clearance are verified on the brake bench and the proving ground (VC-027,
   VC-034), and the handoff is verified by VC-028 and VC-029. The minimal risk
   condition is not an instant; it is a held state with a named owner.

The FMEA chain gate (V021) enforces the connective tissue: every failure mode
cites at least one mitigating requirement, and every one of those requirements
must itself have a verification case. A row cannot claim mitigation by a
requirement that nobody tests.

## 6. Residual risk and open items

The largest residual risks are not timing failures; they are perception and
supplier risks. FM-013 (localization divergence) has the highest RPN at 180
because its detection rank is 5: the failure is silent and the consequence is a
wrong stop location. FM-018 (stuck in degraded mode) is second at 160. The
supplier risk around the redundant compute ECU is the top programme risk in
[generated/roadmap.md](generated/roadmap.md), because a second-source delay
would remove the redundancy that the whole argument depends on.

The argument would be invalidated by any of the following: a change to the brake
actuator that invalidates the 150 ms reaction budget; a localization supplier
change that removes the independent pose stream; a common-cause finding across
the compute partitions; or a measured HIL latency above 250 ms at the 95th
percentile. Each of those is a trigger in the risk register, not a surprise.
