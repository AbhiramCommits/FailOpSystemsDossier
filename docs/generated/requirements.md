# Requirement Decomposition

> Generated from `model/` by `dossier requirements`. Do not edit by hand;
> change the YAML and run `make dossier`.

## Summary

| Level | Count |
| --- | --- |
| Stakeholder capabilities (CAP) | 4 |
| L1 system requirements (SYS) | 12 |
| L2 subsystem requirements (MRMS) | 48 |
| **Total requirements** | **60** |

### L2 requirements by owner discipline

| Discipline | Count | Share of L2 |
| --- | --- | --- |
| Autonomy | 5 | 10.4% |
| Homologation | 4 | 8.3% |
| Operations | 18 | 37.5% |
| Safety | 12 | 25.0% |
| Vehicle | 9 | 18.8% |
| **Total** | **48** | **100.0%** |

### L2 requirements by verification method

| Method | Count | Share of L2 |
| --- | --- | --- |
| analysis | 7 | 14.6% |
| bench | 13 | 27.1% |
| hil | 11 | 22.9% |
| simulation | 12 | 25.0% |
| vehicle | 5 | 10.4% |
| **Total** | **48** | **100.0%** |

### L2 requirements by ASIL

| ASIL | Count | Share of L2 |
| --- | --- | --- |
| A | 4 | 8.3% |
| B | 23 | 47.9% |
| C | 8 | 16.7% |
| D | 12 | 25.0% |
| QM | 1 | 2.1% |
| **Total** | **48** | **100.0%** |

### L2 requirements by status

| Status | Count | Share of L2 |
| --- | --- | --- |
| baselined | 22 | 45.8% |
| draft | 6 | 12.5% |
| reviewed | 20 | 41.7% |
| **Total** | **48** | **100.0%** |

## Decomposition tree

## CAP-001 — Continue to a minimal risk condition after any single-point failure of a primary driving channel, without driver intervention.

**Stakeholder:** Homologation Authority

**Acceptance narrative:** With any one primary driving channel failed, the vehicle reaches standstill in a safe location without human driving input. Accepted when every L2 requirement has a positive FMEA timing margin and the HIL fail-operational campaign passes with 100% of injected faults reaching standstill.

### L1 system requirements under CAP-001

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SYS-001 | Detect loss of a primary driving channel | The MRM-S shall detect loss of any primary driving channel or validated sensor path within the fault tolerant time interval allocated to that path. | Fault detection completes within the 250 ms FTTI for every FMEA mode with severity >= 7. | Detection is the entry condition for every fail-operational behavior; a missed detection converts a recoverable single fault into a hazardous event. | hil | Safety | D | baselined | IF-001, IF-007, IF-008, IF-010, IF-020 |
| SYS-002 | Decide and command the minimal risk maneuver | The MRM-S shall select a degraded mode and command a minimal risk maneuver without driver intervention after a validated fault. | Fault-to-MRM-command latency <= 250 ms at the 95th percentile over 1,000 injected faults. | The supervisor owns the decision authority that converts detection into a deterministic, bounded vehicle response. | hil | Safety | D | baselined | IF-003, IF-005, IF-010, IF-011 |
| SYS-003 | Control the vehicle to a minimal risk condition | The MRM-S shall constrain and track a stop trajectory that reaches a minimal risk condition inside the lateral, longitudinal and jerk budgets. | Lateral deviation <= 0.4 m, standstill within 150 m, and jerk <= 2.5 m/s^3. | A safe decision is insufficient if execution departs the planned path or exceeds occupant tolerance. | vehicle | Vehicle | D | baselined | IF-003, IF-004, IF-005, IF-006, IF-009, IF-022 |
| SYS-004 | Remain fail-operational under power or compute loss | The MRM-S shall continue to execute the minimal risk maneuver on redundant power and compute after the loss of a primary rail or compute partition. | At least 300 s of backup operation and compute failover <= 100 ms. | The redundant platform is the mechanism that makes a single-point failure survivable rather than merely detectable. | bench | Safety | D | baselined | IF-001, IF-002, IF-020 |

#### SYS-001 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-001 | Detect primary compute heartbeat loss | The MRM-S shall detect loss of the active primary compute channel when the IF-001 heartbeat gap reaches 40 ms and latch the fault within 60 ms. | Heartbeat gap >= 40 ms detected and latched within 60 ms over 500 injected losses. | A silent compute failure is the most probable single-point channel loss; the FTTI budget allocates 60 ms to detection. | hil | Autonomy | D | baselined | IF-001, IF-010 |
| MRMS-002 | Reject corrupt or stale perception frames | The MRM-S shall reject perception object lists that fail CRC-32 or are older than 150 ms before using them for stop-location selection. | 100% of 10,000 corrupted frames rejected and 100% of frames older than 150 ms discarded. | A corrupted free-space boundary can select an unsafe stop location even when every other channel is healthy. | bench | Autonomy | C | baselined | IF-007 |
| MRMS-003 | Detect redundant localization divergence | The MRM-S shall compare redundant pose streams and raise a fault when their lateral separation exceeds 0.3 m for two consecutive frames. | Lateral divergence >= 0.3 m detected within 120 ms in 1,000 simulated runs. | Localization divergence is a silent failure: both streams look plausible while the selected pose drifts. | simulation | Autonomy | D | baselined | IF-008 |
| MRMS-004 | Publish per-channel liveness aggregate | The MRM-S shall publish a per-channel liveness aggregate to the platform health monitor every 50 ms and report itself alive on IF-002. | Health aggregate published every 50 ms +/- 5 ms with 0 missed cycles in a 1 h HIL run. | The platform must be able to isolate a hung supervisor as well as the supervisor isolating a hung platform. | hil | Autonomy | C | baselined | IF-010, IF-002 |

#### SYS-002 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-005 | Select degraded mode after a validated fault | The MRM-S shall select exactly one degraded mode within 40 ms of a fault latch, using the validated health aggregate as the only input. | Degraded-mode selection <= 40 ms at the 95th percentile over 1,000 injected faults. | Mode selection is the decision point; ambiguity or delay here invalidates the downstream timing budget. | hil | Safety | D | baselined | IF-010, IF-011 |
| MRMS-006 | Command the minimal risk maneuver | The MRM-S shall issue the first MRM command on IF-003 and IF-005 within the end-to-end fault-to-command budget. | Fault-to-MRM-command latency <= 250 ms at the 95th percentile over 1,000 injected faults. | The claim is measured at the actuator command, not at an internal event. | hil | Safety | D | baselined | IF-003, IF-005 |
| MRMS-007 | Suppress spurious MRM triggers | The MRM-S shall require fault quorum and a debounce interval before committing to an MRM, so that a single noisy signal cannot trigger one. | False MRM rate <= 1 per 1,000,000 km over 5,000,000 simulated fleet km. | Spurious MRMs create their own hazard by stopping in live traffic and eroding rider and operator trust. | simulation | Safety | C | baselined | IF-010, IF-011 |
| MRMS-008 | Arbitrate simultaneous faults deterministically | The MRM-S shall resolve simultaneous validated faults with a fixed priority order and record the losing faults without changing the outcome. | Deterministic priority resolution in 10,000 randomized dual-fault permutations with worst-case 15 ms. | Dual-fault permutations must not produce nondeterministic behavior that cannot be reproduced in review. | bench | Safety | D | baselined | IF-010, IF-011 |

#### SYS-003 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-009 | Generate a constrained stop trajectory | The MRM-S shall clip the nominal planner trajectory into a feasible stop trajectory within 100 ms, respecting deceleration and curvature limits. | Trajectory generated within 100 ms with commanded deceleration <= 3.0 m/s^2. | Reusing the nominal path when it is safe avoids unnecessary swerving; clipping keeps the result inside the actuator envelope. | simulation | Vehicle | D | baselined | IF-009, IF-007 |
| MRMS-010 | Track the MRM path within the lateral budget | The MRM-S shall command steering through IF-005 so that the vehicle stays within 0.4 m laterally of the planned MRM path. | Lateral deviation during MRM <= 0.4 m from the planned path over 200 closed-course runs. | Lateral deviation is the direct measure of whether the constrained path is actually being followed. | vehicle | Vehicle | D | baselined | IF-005, IF-006, IF-022 |
| MRMS-011 | Stop within the longitudinal budget | The MRM-S shall bring the vehicle to standstill within 150 m of fault onset from 50 km/h while limiting jerk. | Standstill within 150 m from 50 km/h with jerk <= 2.5 m/s^3 over 200 runs. | Stopping distance determines whether a safe stop location exists at all and bounds the time the rider spends in a degraded state. | vehicle | Vehicle | D | baselined | IF-003, IF-004, IF-022 |
| MRMS-012 | Select a safe stop location | The MRM-S shall choose a stop point that remains at least 3.0 m clear of the nearest live lane in the current object list. | Clearance from the live lane >= 3.0 m in 95% of 2,000 synthetic scenes. | A stop in a live lane is not a minimal risk condition; location selection is a distinct safety decision from path tracking. | simulation | Vehicle | C | baselined | IF-007, IF-008, IF-009 |

#### SYS-004 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-013 | Operate on the backup power rail | The MRM-S shall continue operating for at least 5 minutes on the 48 V backup rail after the primary rail is lost. | Continuous operation for >= 300 s on the 48 V backup rail at 25 C. | The usable backup energy defines the maximum time available to reach a minimal risk condition. | bench | Safety | D | baselined | IF-020, IF-001 |
| MRMS-014 | Fail over between compute channels | The MRM-S shall fail over from the primary to the backup compute partition within 100 ms without dropping an MRM command. | Compute failover <= 100 ms with 0 lost MRM commands across 300 trials. | Detection without a working failover still leaves the vehicle without a supervisor. | hil | Safety | D | baselined | IF-001, IF-002 |
| MRMS-015 | Eliminate single points in the safety mechanism set | The MRM-S shall demonstrate through FMEDA that its safety mechanisms contain no single point of failure for the fail-operational claim. | FMEDA reports 0 single points across 12 safety mechanisms and >= 99% diagnostic coverage. | Redundancy claims are only credible when the mechanisms that switch to the redundant channel are themselves analyzed. | analysis | Safety | D | baselined | IF-002, IF-020 |
| MRMS-016 | Isolate a failed compute partition | The MRM-S shall isolate a failed compute partition within 50 ms so that faults cannot propagate to the healthy channel. | Partition isolation <= 50 ms with no fault propagation in 500 injection trials. | A failed partition that remains on the bus can corrupt the redundant channel and defeat the redundancy. | bench | Safety | C | baselined | IF-001, IF-002 |

## CAP-002 — Degraded operation is observable and remotely supervisable by Operations within a bounded latency.

**Stakeholder:** Fleet Operations

**Acceptance narrative:** Operations knows about degraded-mode entry within 2 s, can see the planned stop and vehicle state at 10 Hz or better, and can issue constrained guidance while retaining the ability to escalate to rescue.

### L1 system requirements under CAP-002

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SYS-005 | Notify Operations of degraded-mode entry | The MRM-S shall notify TeleGuidance and Fleet Operations of degraded-mode entry with enough context to supervise the event. | TeleGuidance notified within 2 s at the 99th percentile with all required context fields. | Remote supervision is the operational mitigation for an autonomous vehicle that cannot complete its mission. | simulation | Operations | B | baselined | IF-012, IF-014 |
| SYS-006 | Provide a supervisable state and command channel | The MRM-S shall expose a live operational state and accept only bounded, authenticated TeleGuidance constraints. | Operator view <= 500 ms glass-to-glass and command acceptance <= 500 ms at the 99th percentile. | Supervision without a usable state view or a safe command path is not supervision; both directions of the link must be bounded. | hil | Operations | B | baselined | IF-012, IF-013, IF-021 |
| SYS-007 | Escalate unresolved degraded states | The MRM-S shall escalate an unresolved degraded state to Fleet Ops and Field Rescue when the vehicle cannot recover on its own. | Escalation at 60 s and rescue dispatch within 3 s with position error <= 5 m. | Escalation is the transition from remote supervision to physical intervention and must not depend on an operator noticing a timer. | simulation | Operations | B | baselined | IF-014, IF-015, IF-024 |

#### SYS-005 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-017 | Notify TeleGuidance of degraded-mode entry | The MRM-S shall notify TeleGuidance on IF-012 within 2 s of entering degraded mode. | TeleGuidance notified within 2 s of degraded-mode entry at the 99th percentile. | The 2 s bound is the interval in which a remote operator can still influence the stop decision. | simulation | Operations | B | baselined | IF-012 |
| MRMS-018 | Stream degraded state to Operations | The MRM-S shall stream degraded-mode state to Operations at 10 Hz with bounded message loss. | State updates >= 10 Hz with <= 1% dropped messages over an 8 h run. | A notification without a live state feed leaves the operator supervising a snapshot. | hil | Operations | B | baselined | IF-012 |
| MRMS-019 | Include actionable context in the notification | The MRM-S shall include fault code, pose, planned stop, rider count and severity in every Operations notification. | 100% of 500 notifications contain fault code, pose, stop plan, rider count and severity. | An operator who must ask follow-up questions has already consumed the latency budget. | simulation | Operations | B | baselined | IF-012, IF-008 |
| MRMS-020 | Fail over the Operations notification path | The MRM-S shall retry and fail over the Operations notification path so that a single transport failure does not lose the incident. | Three retries within 900 ms and >= 99.9% delivery over 10,000 sends. | Cellular links fail precisely when the vehicle is in an incident. | hil | Operations | B | baselined | IF-012, IF-014 |

#### SYS-006 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-021 | Accept constrained TeleGuidance updates | The MRM-S shall validate and acknowledge a TeleGuidance constraint update on IF-013 within 500 ms. | Accepted and acknowledged within 500 ms at the 99th percentile over 1,000 commands. | Operators need feedback that their guidance was accepted, within the same order of magnitude as the stop decision. | hil | Operations | B | baselined | IF-013 |
| MRMS-022 | Reject out-of-envelope operator commands | The MRM-S shall reject TeleGuidance commands that exceed the safe envelope or fail authentication, and shall never forward them to actuators. | 100% of 2,000 out-of-envelope commands rejected with 0 accepted. | Human authority must not be able to expand the safety envelope during an emergency. | bench | Operations | C | baselined | IF-013 |
| MRMS-023 | Audit operator interventions | The MRM-S shall log every accepted, rejected or superseded operator action with at least 100 ms resolution. | Intervention log resolution <= 100 ms with 0 gaps in a 24 h replay. | Intervention auditability is required to reconstruct the human contribution to the event. | bench | Operations | A | reviewed | IF-013 |
| MRMS-024 | Provide a low-latency operator view | The MRM-S shall deliver state and cabin video to TeleGuidance with glass-to-glass latency of at most 500 ms. | Glass-to-glass latency <= 500 ms at the 95th percentile over a 2 h run. | Operator guidance is only safe when the view is current enough to reason about the next few hundred milliseconds. | hil | Operations | B | reviewed | IF-012, IF-021 |

#### SYS-007 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-025 | Escalate an unresolved degraded state | The MRM-S shall escalate to Fleet Ops if the vehicle remains in degraded mode for 60 s without recovery or a committed stop. | Escalation raised at 60 s +/- 5 s in 100 trials. | Escalation is time-based and must not rely on an operator noticing a stuck state. | simulation | Operations | B | reviewed | IF-014, IF-015 |
| MRMS-026 | Dispatch Field Rescue | The MRM-S shall send a Field Rescue dispatch request within 3 s of the escalation trigger, including a position accurate to 5 m. | Dispatch request <= 3 s after trigger with position error <= 5 m. | Physical intervention is the last line of the fail-operational claim. | simulation | Operations | B | reviewed | IF-015 |
| MRMS-027 | Re-escalate when rescue does not acknowledge | The MRM-S shall re-escalate when Field Rescue has not acknowledged the handoff within 120 s. | Re-escalation <= 120 s with 100% detection across 50 trials. | A dispatch that is never acknowledged is not a handoff. | simulation | Operations | B | reviewed | IF-015, IF-024 |
| MRMS-028 | Export a Fleet Ops case timeline | The MRM-S shall export a complete incident case timeline to Fleet Ops on request. | A 500-event case exports in <= 30 s. | Operations needs the same timeline the engineers use, without a separate reconstruction. | analysis | Operations | QM | reviewed | IF-014 |

## CAP-003 — Rider safety, egress, and communication are preserved from fault onset through rescue.

**Stakeholder:** Rider

**Acceptance narrative:** The rider is informed within 1 s, has a working two-way channel to Operations, receives egress instructions before the doors unlock, and leaves the vehicle with at least 0.8 m of curbside clearance.

### L1 system requirements under CAP-003

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SYS-008 | Inform and connect the rider | The MRM-S shall inform the rider of the degraded state and maintain a two-way communication path from fault onset through rescue. | Rider message within 1 s and voice or text session within 5 s at 99% availability. | An uninformed occupant is a safety risk during egress and a trust risk for the operating entity. | hil | Operations | B | baselined | IF-016, IF-017, IF-018 |
| SYS-009 | Stop safely and enable egress | The MRM-S shall hold the vehicle at standstill, unlock doors only when stationary and safe, and preserve the egress corridor. | Park brake within 2 s, 0 unlocks above 0.5 km/h, and curbside clearance >= 0.8 m. | The minimal risk condition is only minimal if the occupant can leave the vehicle without entering a live traffic lane. | vehicle | Vehicle | D | baselined | IF-003, IF-004, IF-007, IF-016, IF-022 |
| SYS-010 | Hand off responsibility to Field Rescue | The MRM-S shall hand off responsibility to Field Rescue with a complete, accurate state packet and keep the channel alive until acknowledgment. | Handoff within 1 s, 12 required fields, and position error <= 2 m at the 95th percentile. | The fail-operational claim ends at a safe handoff, not at standstill; the receiving crew needs authoritative state. | vehicle | Operations | B | baselined | IF-008, IF-015, IF-024 |

#### SYS-008 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-029 | Display the rider safety message | The MRM-S shall display a localized rider safety message within 1 s of degraded-mode entry. | Safety message displayed within 1 s at the 99th percentile over 500 events. | The first second sets the rider's response; silence reads as a malfunction. | bench | Vehicle | B | reviewed | IF-016, IF-017 |
| MRMS-030 | Provide two-way rider communication | The MRM-S shall establish a two-way voice or text session between the rider and Operations within 5 s of degraded-mode entry. | Voice or text session established within 5 s with >= 99% availability over 100 trials. | Communication is the rider's mechanism to report injury or obstruction that no sensor sees. | hil | Operations | B | reviewed | IF-016, IF-017, IF-018 |
| MRMS-031 | Sequence egress instructions before unlock | The MRM-S shall play or display egress instructions for at least 2 s before commanding any door unlock. | Egress instructions played for >= 2 s before unlock in 100% of 200 events. | An occupant who opens a door without instruction can step into traffic. | simulation | Operations | B | reviewed | IF-016, IF-018 |
| MRMS-032 | Keep the rider app informed | The MRM-S shall send the first rider app status within 2 s and refresh it at 1 Hz or better for the duration of the MRM. | First app update <= 2 s and subsequent updates >= 1 Hz for the MRM duration. | The rider's own device is the channel that survives a cabin HMI fault. | simulation | Operations | B | reviewed | IF-018 |

#### SYS-009 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-033 | Hold standstill with the park brake | The MRM-S shall engage the park brake within 2 s of standstill and hold the vehicle for at least 10 minutes on a 10% grade. | Park brake engaged <= 2 s after standstill and held for >= 600 s on a 10% grade. | The minimal risk condition must persist without consuming propulsion or brake thermal margin. | vehicle | Vehicle | D | reviewed | IF-003, IF-004 |
| MRMS-034 | Interlock door unlock with standstill | The MRM-S shall inhibit door unlock unless the vehicle is below 0.5 km/h and the stop location is confirmed safe. | 0 unlocks above 0.5 km/h in 5,000 interlock trials. | Unlocking while moving is a catastrophic but entirely preventable failure. | bench | Vehicle | C | reviewed | IF-004, IF-022, IF-016 |
| MRMS-035 | Maintain hazard indication and cabin power | The MRM-S shall keep hazard indication and cabin HMI powered for the full duration of the minimal risk condition. | Hazard state active continuously for >= 600 s with 0 dropouts in 20 bench runs. | Visibility to other road users and a live HMI are both part of the safe stop, not conveniences. | bench | Vehicle | B | reviewed | IF-020, IF-016 |
| MRMS-036 | Leave curbside egress clearance | The MRM-S shall stop with at least 0.8 m of clearance on the curbside to allow door opening and wheelchair egress. | Curbside clearance >= 0.8 m in 100% of 150 closed-course stops. | Accessible egress is a rider-safety requirement, not a comfort target. | vehicle | Vehicle | C | reviewed | IF-007, IF-008, IF-009 |

#### SYS-010 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-037 | Transmit the rescue handoff packet | The MRM-S shall transmit a 12-field rescue handoff packet within 1 s of reaching the minimal risk condition. | Handoff <= 1 s after MRC with 12 required fields present in 100% of 100 trials. | The rescue crew needs a complete, machine-readable packet before it can plan the approach. | simulation | Operations | B | reviewed | IF-015, IF-024 |
| MRMS-038 | Report handoff position accurately | The MRM-S shall report the final position in the handoff packet with at most 2 m error at the 95th percentile. | Position error <= 2 m at the 95th percentile over 100 MRM stops. | A rescue crew sent to the wrong side of a junction loses minutes that the rider may not have. | vehicle | Autonomy | B | reviewed | IF-008, IF-015, IF-022 |
| MRMS-039 | Keep the remote session alive until rescue | The MRM-S shall keep the TeleGuidance session alive until Field Rescue acknowledges the handoff. | Session alive >= 30 min with 0 unintended drops in 20 trials. | Losing the remote channel after standstill strands the rider even though the vehicle is technically safe. | hil | Operations | B | reviewed | IF-013, IF-015, IF-024 |
| MRMS-040 | Record rescue acknowledgment and close the case | The MRM-S shall record the rescue acknowledgment and close the incident case within 5 s of arrival confirmation. | Case closure recorded <= 5 s after acknowledgment in 100% of 100 cases. | An open case blocks the next dispatch and hides the true incident duration. | analysis | Operations | A | reviewed | IF-024, IF-014 |

## CAP-004 — Produce evidence sufficient for homologation of the fail-operational claim.

**Stakeholder:** Homologation Authority

**Acceptance narrative:** Every L2 requirement maps to at least one verification case, every case names a filed evidence artifact, and the authority can audit the package through a signed, reproducible export.

### L1 system requirements under CAP-004

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SYS-011 | Record tamper-evident evidence | The MRM-S shall record every fault, mode transition, operator action and MRM trajectory in a tamper-evident evidence log. | 100% of events recorded with <= 1 ms timestamp error and a verifiable hash chain. | An unrecorded fail-operational event cannot be reconstructed, defended, or used to improve the fleet. | bench | Safety | B | baselined | IF-001, IF-010, IF-013, IF-016 |
| SYS-012 | Produce the homologation evidence package | The MRM-S programme shall produce a complete, reproducible, signed evidence package that traces every L2 requirement to filed verification evidence. | 100% of 48 L2 requirements traced in <= 10 min and every bundle signature verifies. | The fail-operational claim is only usable if an authority can audit it without reconstructing the programme from emails. | analysis | Homologation | B | baselined | IF-019 |

#### SYS-011 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-041 | Record every fault and mode transition | The MRM-S shall record every fault latch, mode transition and MRM command with a monotonic timestamp inside the evidence log. | 100% of 10,000 events recorded with timestamp error <= 1 ms. | Event completeness is the foundation of both incident reconstruction and homologation evidence. | bench | Safety | B | reviewed | IF-001, IF-010 |
| MRMS-042 | Protect evidence with a hash chain | The MRM-S shall chain each evidence record to its predecessor with a cryptographic hash so that deletion or alteration is detectable. | Hash chain verifies for 100% of 1,000 records and detects 100% of 100 tamper injections. | Tamper evidence is what separates a log from an auditable record. | bench | Safety | B | reviewed | IF-019 |
| MRMS-043 | Retain and export evidence | The MRM-S shall retain evidence for at least 90 days and provide a full export within 60 s. | Retention >= 90 days with full export in <= 60 s. | An evidence package that expires before the authority reviews it is not evidence. | analysis | Safety | B | draft | IF-019 |
| MRMS-044 | Record rider and operator communications | The MRM-S shall record rider audio or text and operator interventions for every incident. | Audio and text retained for 100% of 500 sessions with indexing <= 2 s. | The human side of the event is often the only explanation for a decision the logs show as surprising. | bench | Safety | B | draft | IF-013, IF-016 |

#### SYS-012 decomposition (4 L2 requirements)

| ID | Title | Requirement | Fit criterion | Rationale | Method | Discipline | ASIL | Status | Interfaces |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-045 | Export requirement-to-evidence trace | The MRM-S programme shall export the complete requirement-to-verification trace for any release. | Export covers 100% of 48 L2 requirements in <= 10 min. | The authority audits the trace, so it must be a generated artifact rather than a spreadsheet maintained by hand. | analysis | Homologation | B | draft | IF-019 |
| MRMS-046 | Package evidence with a signed manifest | The MRM-S programme shall package each evidence bundle with a signed manifest listing every artifact and its hash. | Manifest signature verifies in 100% of 20 bundles and each bundle is <= 5 GB. | A signature binds the evidence to the build that produced it and exposes silent substitution. | bench | Homologation | A | draft | IF-019 |
| MRMS-047 | Generate reproducible campaign reports | The MRM-S programme shall generate a campaign report for every verification case that reproduces the pass criteria and environment. | Report generation <= 5 min per campaign with 0 missing pass criteria across 38 cases. | Reproducibility is the difference between an experiment and an anecdote. | analysis | Homologation | A | draft | IF-019 |
| MRMS-048 | Answer authority audit queries | The MRM-S programme shall answer authority audit queries from the evidence package without manual reconstruction. | Audit query response <= 4 h for 100% of 20 sample queries. | Audit latency is a schedule risk for the whole programme, not a back-office concern. | analysis | Homologation | B | draft | IF-019, IF-014 |
