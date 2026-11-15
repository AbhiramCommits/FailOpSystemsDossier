# FMEA and Fail-Operational Timing Budget

> Generated from `model/fmea.yaml` by `dossier fmea`. Do not edit by hand.

## Summary

| Metric | Value |
| --- | --- |
| Failure modes analysed | 26 |
| Top RPN | 180 |
| Worst-case timing margin | 70 ms |
| Worst-case chain | FM-006 — Brake actuator stuck off |
| Worst-case budget | 80 ms detection + 150 ms reaction vs 300 ms FTTI |
| Mean timing margin | 22340.96 ms |
| Severity >= 9 modes | 14 |
| Timing errors (V020) | 0 |
| Broken mitigation chains (V021) | 0 |
| Single-detection warnings (V022) | 2 |

RPN = severity x occurrence x detection rank. Margin = FTTI - (detection latency + reaction latency); every margin must be strictly positive.

## Full FMEA table

| ID | Item | Failure mode | S | O | D | RPN | Detection (ms) | Reaction (ms) | FTTI (ms) | Margin (ms) | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FM-001 | IF-001 primary compute heartbeat | Active compute channel stops emitting heartbeat | 9 | 4 | 3 | 108 | 45 | 100 | 250 | 105 | OK |
| FM-002 | IF-001 and IF-002 compute liveness pair | Both compute channels fail from a common cause | 10 | 2 | 4 | 80 | 50 | 120 | 250 | 80 | OK |
| FM-003 | IF-007 perception object list | Corrupted object list accepted as valid | 8 | 4 | 2 | 64 | 20 | 40 | 200 | 140 | OK |
| FM-004 | ACT-05 perception sensor set | Sensor blindness from obstruction, glare, or weather | 9 | 3 | 4 | 108 | 120 | 180 | 400 | 100 | OK |
| FM-005 | ACT-01 brake circuit A | One brake circuit loses pressure | 9 | 4 | 3 | 108 | 60 | 120 | 300 | 120 | OK |
| FM-006 | ACT-01 brake actuator | Brake actuator stuck off | 10 | 2 | 5 | 100 | 80 | 150 | 300 | 70 | OK |
| FM-007 | ACT-02 steering actuator | Steering actuator locks at the current angle | 9 | 3 | 4 | 108 | 70 | 130 | 300 | 100 | OK |
| FM-008 | IF-005 steering command | Steering command corrupted in transit | 8 | 3 | 3 | 72 | 20 | 60 | 200 | 120 | OK |
| FM-009 | IF-020 primary power rail | Primary 48 V rail lost | 10 | 2 | 3 | 60 | 10 | 40 | 250 | 200 | OK |
| FM-010 | ACT-03 backup battery | Backup battery depleted before standstill | 9 | 3 | 4 | 108 | 500 | 1500 | 5000 | 3000 | OK |
| FM-011 | IF-012 teleoperation link | TeleGuidance link lost during degraded mode | 8 | 5 | 2 | 80 | 1000 | 500 | 2000 | 500 | OK |
| FM-012 | IF-013 TeleGuidance command | Spoofed or replayed operator command accepted | 9 | 2 | 3 | 54 | 100 | 200 | 500 | 200 | OK |
| FM-013 | IF-008 localization pose | Localization divergence not detected | 9 | 4 | 5 | 180 | 80 | 140 | 300 | 80 | OK |
| FM-014 | ACT-05 localization stack | Total localization loss | 8 | 3 | 4 | 96 | 100 | 200 | 500 | 200 | OK |
| FM-015 | Fault Arbiter software | Arbiter raises an exception or hangs | 10 | 3 | 4 | 120 | 20 | 80 | 250 | 150 | OK |
| FM-016 | Degraded Mode Selector output | Stale degraded-mode output is consumed | 9 | 2 | 3 | 54 | 30 | 90 | 250 | 130 | OK |
| FM-017 | Fault Arbiter input quorum | Spurious MRM triggered without a validated fault | 7 | 5 | 2 | 70 | 40 | 100 | 300 | 160 | OK |
| FM-018 | Degraded mode state machine | Vehicle stuck in degraded mode | 8 | 4 | 5 | 160 | 200 | 400 | 1000 | 400 | OK |
| FM-019 | IF-012 and IF-014 notification path | Operations notification never delivered | 8 | 4 | 2 | 64 | 500 | 400 | 2000 | 1100 | OK |
| FM-020 | ACT-04 in-cabin HMI | Rider display freezes | 8 | 3 | 3 | 72 | 200 | 300 | 1000 | 500 | OK |
| FM-021 | IF-016 rider voice channel | Rider voice channel unavailable | 7 | 4 | 3 | 84 | 500 | 1000 | 3000 | 1500 | OK |
| FM-022 | Door unlock interlock | Door unlocks while the vehicle is moving | 10 | 1 | 2 | 20 | 10 | 40 | 200 | 150 | OK |
| FM-023 | Evidence logger storage | Evidence log corrupted | 6 | 3 | 4 | 72 | 1000 | 2000 | 60000 | 57000 | OK |
| FM-024 | Evidence logger capacity | Evidence storage exhausted before retention expires | 5 | 4 | 2 | 40 | 60000 | 30000 | 600000 | 510000 | OK |
| FM-025 | IF-015 rescue handoff | Rescue handoff packet lost | 7 | 4 | 2 | 56 | 1000 | 1000 | 5000 | 3000 | OK |
| FM-026 | Park brake | Park brake fails to engage after standstill | 9 | 2 | 3 | 54 | 40 | 200 | 2000 | 1760 | OK |

## Failure-mode detail

| ID | Cause | Local effect | System effect | Detection mechanism | Reaction | Residual risk |
| --- | --- | --- | --- | --- | --- | --- |
| FM-001 | Compute partition crash, scheduler starvation, or Ethernet PHY failure | Fault Arbiter sees no liveness from the active channel | Loss of the primary driving channel if not detected | Heartbeat counter; CRC mismatch monitor | Switch to backup partition and command MRM | Detected well inside the 250 ms budget; single-channel loss only. |
| FM-002 | Shared power domain, shared clock, or common software defect | No healthy partition remains to run the supervisor | Vehicle has no fail-operational supervisor | Dual-heartbeat cross-check; external watchdog | Platform safe state and independent brake path | Common cause is reduced by power and clock independence, not eliminated. |
| FM-003 | Bus bit flip, software serialization defect, or stale buffer reuse | Wrong free-space boundary used for stop selection | Stop location may be in a live lane | CRC-32 frame check; freshness monitor | Reject frame and fall back to last valid free space | Two independent checks make silent acceptance unlikely. |
| FM-004 | Mud, direct sun, heavy rain, or failed sensor cluster | Object list becomes empty or low-confidence | Cannot confirm a safe stop location | Coverage monitor; image variance monitor | Conservative in-lane controlled stop | Conservative stop is safe but may block a lane; accepted. |
| FM-005 | Seal failure, fluid loss, or valve stuck | Reduced deceleration authority on one circuit | Stopping distance grows beyond the nominal budget | Brake pressure cross-check; actuator feedback | Compensate on circuit B and reduce speed target | Single-circuit loss leaves degraded but sufficient authority. |
| FM-006 | Motor drive failure, seized caliper, or command path open circuit | No brake force from the affected actuator | MRM cannot reach standstill within the budget | Pressure error monitor; command-versus-feedback check | Full authority on the remaining actuator and park brake | Worst timing chain at 70 ms margin; supplier monitoring is a top risk. |
| FM-007 | Winding short, gear jam, or controller fault | Lateral control lost in the commanded direction | MRM deviates from the planned path | Torque and angle residual monitor; dual-winding compare | Brake to stop within the current lane | In-lane stop may be less desirable but remains bounded. |
| FM-008 | Bus bit flip or connector intermittency | Actuator receives an angle outside the intended path | Lateral deviation beyond 0.4 m | CRC and rolling counter; plausibility check | Reject frame and hold last valid angle briefly | Frame rejection is fast; repeated corruption escalates to isolation. |
| FM-009 | Fuse open, DC-DC failure, or harness damage | Primary compute and actuation lose main power | Supervisor must continue on backup rail | Rail voltage monitor; PMIC fault line | Transfer to backup rail and shed non-safety loads | Backup energy is sized for 300 s; mission profile stays inside it. |
| FM-010 | Ageing, cold temperature, or unaccounted load | No energy to complete the MRM | Vehicle coasts to a stop without controlled deceleration | State-of-charge estimator; load-dump monitor | Immediate controlled stop and non-safety load shed | End-of-life capacity margin is verified on the power bench. |
| FM-011 | Cellular dead zone, carrier outage, or tunnel | No remote supervision or guidance | Degraded mode continues unsupervised until escalation | Link heartbeat; round-trip-time monitor | Continue autonomous MRM and escalate by secondary path | Autonomous MRM does not require the link for physical safety. |
| FM-012 | Stolen credential or nonce reuse | Vehicle receives guidance outside the approved session | Potential expansion of the safety envelope | Command authentication; envelope check | Reject command and raise a security incident | HMAC plus nonce plus envelope keeps authority bounded. |
| FM-013 | Map error, GNSS multipath, or one pose stream drifting | Stop point chosen against a false curb position | Stop location unsafe or path tracking biased | Redundant pose comparison; IMU consistency check | Reject divergent stream and stop conservatively | Top RPN item; urban-canyon false negatives are a named open risk. |
| FM-014 | GNSS outage plus map mismatch plus IMU fault | No trusted pose available | Cannot select a curb-relative stop point | Pose timeout monitor; map-matching residual | Controlled stop in the current lane | Stop remains safe for the rider even if operationally disruptive. |
| FM-015 | Software defect, stack overflow, or corrupted state | No mode decision is produced | MRM never starts | Watchdog; runtime assertion monitor | Backup partition restarts the arbiter and commands MRM | Two mechanisms and partition diversity reduce the systematic risk. |
| FM-016 | Shared buffer not refreshed after failover | Downstream blocks act on an old mode | Wrong maneuver for the actual fault | Mode freshness counter | Reject stale mode and re-run selection | Single detection mechanism is flagged by V022; add an end-to-end CRC. |
| FM-017 | Noisy sensor, single-frame glitch, or marginal threshold | Vehicle stops when it did not need to | Unnecessary stop in live traffic | Fault validation quorum; debounce timer | Withdraw MRM if not yet committed; otherwise complete it | Nuisance rate is measured in the 5,000,000 km simulation campaign. |
| FM-018 | Recovery condition never satisfied or mode transition lost | No progress toward MRC or recovery | Vehicle remains degraded indefinitely | Recovery watchdog; mode-progress monitor | Force MRM completion and escalate to Operations | Progress monitor is a liveness check, not a safety function. |
| FM-019 | Broker outage, credential expiry, or cellular loss | No incident opened at Operations | Rider and rescue response delayed | Delivery receipt timeout; redundant broker | Retry and fail over to the secondary broker | Local autonomous MRM is unaffected by notification loss. |
| FM-020 | HMI application crash or display power loss | Rider sees no safety message | Rider is uninformed during the event | HMI heartbeat; frame counter | Audio fallback and rider app notification | Two independent rider channels are required by design. |
| FM-021 | SIP registration failure or audio route fault | Rider cannot speak to Operations | Rider cannot report injury or obstruction | SIP registration monitor; jitter buffer alarm | Fall back to text chat and app call | Text fallback keeps a two-way channel available. |
| FM-022 | Interlock bypass or wheel-speed signal fault | Occupant can open a door at speed | Catastrophic rider injury risk | Speed interlock | Re-lock and inhibit unlock until standstill | Single detection mechanism is flagged by V022; add redundant wheel-speed plausibility. |
| FM-023 | Storage media fault or torn write | Records unreadable or unverifiable | Incident cannot be reconstructed | Hash-chain verification; write CRC | Restore from the mirrored partition and flag the gap | Evidence loss is an audit risk, not a physical safety risk. |
| FM-024 | Under-sized store or unexpected event volume | New records dropped | Homologation evidence incomplete | Capacity watermark; retention policy audit | Page Fleet Ops and extend the store | Capacity is sized for the 90-day worst case and monitored. |
| FM-025 | gRPC failure and SMS fallback delay | Field Rescue does not receive the packet | Rescue response delayed after standstill | ACK timeout; store-and-forward retry | Retry, re-escalate, and call the rescue desk | Physical safety is already achieved at standstill. |
| FM-026 | Actuator fault, control path failure, or engagement sensor fault | Vehicle can creep after the MRM completes | Minimal risk condition is not sustained | Engagement confirmation; wheel-speed creep check | Hold service brake and re-command park brake | Service brake hold is a secondary barrier with thermal limits. |

## RPN ranking (top 10)

| Rank | ID | Failure mode | S | O | D | RPN | Margin (ms) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FM-013 | Localization divergence not detected | 9 | 4 | 5 | 180 | 80 |
| 2 | FM-018 | Vehicle stuck in degraded mode | 8 | 4 | 5 | 160 | 400 |
| 3 | FM-015 | Arbiter raises an exception or hangs | 10 | 3 | 4 | 120 | 150 |
| 4 | FM-001 | Active compute channel stops emitting heartbeat | 9 | 4 | 3 | 108 | 105 |
| 5 | FM-004 | Sensor blindness from obstruction, glare, or weather | 9 | 3 | 4 | 108 | 100 |
| 6 | FM-005 | One brake circuit loses pressure | 9 | 4 | 3 | 108 | 120 |
| 7 | FM-007 | Steering actuator locks at the current angle | 9 | 3 | 4 | 108 | 100 |
| 8 | FM-010 | Backup battery depleted before standstill | 9 | 3 | 4 | 108 | 3000 |
| 9 | FM-006 | Brake actuator stuck off | 10 | 2 | 5 | 100 | 70 |
| 10 | FM-014 | Total localization loss | 8 | 3 | 4 | 96 | 200 |

## Timing budget (sorted by margin)

| Rank | ID | Detection (ms) | Reaction (ms) | Used (ms) | FTTI (ms) | Margin (ms) | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FM-006 | 80 | 150 | 230 | 300 | 70 | OK |
| 2 | FM-002 | 50 | 120 | 170 | 250 | 80 | OK |
| 3 | FM-013 | 80 | 140 | 220 | 300 | 80 | OK |
| 4 | FM-004 | 120 | 180 | 300 | 400 | 100 | OK |
| 5 | FM-007 | 70 | 130 | 200 | 300 | 100 | OK |
| 6 | FM-001 | 45 | 100 | 145 | 250 | 105 | OK |
| 7 | FM-005 | 60 | 120 | 180 | 300 | 120 | OK |
| 8 | FM-008 | 20 | 60 | 80 | 200 | 120 | OK |
| 9 | FM-016 | 30 | 90 | 120 | 250 | 130 | OK |
| 10 | FM-003 | 20 | 40 | 60 | 200 | 140 | OK |
| 11 | FM-015 | 20 | 80 | 100 | 250 | 150 | OK |
| 12 | FM-022 | 10 | 40 | 50 | 200 | 150 | OK |
| 13 | FM-017 | 40 | 100 | 140 | 300 | 160 | OK |
| 14 | FM-009 | 10 | 40 | 50 | 250 | 200 | OK |
| 15 | FM-012 | 100 | 200 | 300 | 500 | 200 | OK |
| 16 | FM-014 | 100 | 200 | 300 | 500 | 200 | OK |
| 17 | FM-018 | 200 | 400 | 600 | 1000 | 400 | OK |
| 18 | FM-011 | 1000 | 500 | 1500 | 2000 | 500 | OK |
| 19 | FM-020 | 200 | 300 | 500 | 1000 | 500 | OK |
| 20 | FM-019 | 500 | 400 | 900 | 2000 | 1100 | OK |
| 21 | FM-021 | 500 | 1000 | 1500 | 3000 | 1500 | OK |
| 22 | FM-026 | 40 | 200 | 240 | 2000 | 1760 | OK |
| 23 | FM-010 | 500 | 1500 | 2000 | 5000 | 3000 | OK |
| 24 | FM-025 | 1000 | 1000 | 2000 | 5000 | 3000 | OK |
| 25 | FM-023 | 1000 | 2000 | 3000 | 60000 | 57000 | OK |
| 26 | FM-024 | 60000 | 30000 | 90000 | 600000 | 510000 | OK |

## Detection mechanism distribution

### By detection category

| Category | Failure modes |
| --- | --- |
| data-integrity | 4 |
| plausibility | 7 |
| redundancy | 1 |
| timing | 14 |

### By number of independent mechanisms

| Mechanism count | Failure modes |
| --- | --- |
| single | 2 |
| multiple | 24 |

## FM -> MRMS -> VC chain

Broken links: 0. Every mitigating requirement must resolve and must itself be covered by at least one verification case.

| FM | Mitigating requirement | Requirement title | Verification cases | Methods | Chain status |
| --- | --- | --- | --- | --- | --- |
| FM-001 | MRMS-001 | Detect primary compute heartbeat loss | VC-005, VC-014 | hil, simulation | OK |
| FM-001 | MRMS-006 | Command the minimal risk maneuver | VC-015 | hil | OK |
| FM-001 | MRMS-014 | Fail over between compute channels | VC-013, VC-016 | analysis, hil | OK |
| FM-002 | MRMS-014 | Fail over between compute channels | VC-013, VC-016 | analysis, hil | OK |
| FM-002 | MRMS-015 | Eliminate single points in the safety mechanism set | VC-007 | analysis | OK |
| FM-002 | MRMS-016 | Isolate a failed compute partition | VC-008 | bench | OK |
| FM-003 | MRMS-002 | Reject corrupt or stale perception frames | VC-001 | bench | OK |
| FM-003 | MRMS-006 | Command the minimal risk maneuver | VC-015 | hil | OK |
| FM-004 | MRMS-003 | Detect redundant localization divergence | VC-002 | simulation | OK |
| FM-004 | MRMS-009 | Generate a constrained stop trajectory | VC-004 | simulation | OK |
| FM-005 | MRMS-006 | Command the minimal risk maneuver | VC-015 | hil | OK |
| FM-005 | MRMS-011 | Stop within the longitudinal budget | VC-005, VC-026 | simulation, vehicle | OK |
| FM-005 | MRMS-033 | Hold standstill with the park brake | VC-027, VC-034 | bench, vehicle | OK |
| FM-006 | MRMS-005 | Select degraded mode after a validated fault | VC-015 | hil | OK |
| FM-006 | MRMS-011 | Stop within the longitudinal budget | VC-005, VC-026 | simulation, vehicle | OK |
| FM-007 | MRMS-010 | Track the MRM path within the lateral budget | VC-005, VC-026 | simulation, vehicle | OK |
| FM-007 | MRMS-012 | Select a safe stop location | VC-004 | simulation | OK |
| FM-008 | MRMS-010 | Track the MRM path within the lateral budget | VC-005, VC-026 | simulation, vehicle | OK |
| FM-008 | MRMS-016 | Isolate a failed compute partition | VC-008 | bench | OK |
| FM-009 | MRMS-013 | Operate on the backup power rail | VC-006 | bench | OK |
| FM-009 | MRMS-014 | Fail over between compute channels | VC-013, VC-016 | analysis, hil | OK |
| FM-009 | MRMS-035 | Maintain hazard indication and cabin power | VC-025 | bench | OK |
| FM-010 | MRMS-013 | Operate on the backup power rail | VC-006 | bench | OK |
| FM-010 | MRMS-033 | Hold standstill with the park brake | VC-027, VC-034 | bench, vehicle | OK |
| FM-011 | MRMS-017 | Notify TeleGuidance of degraded-mode entry | VC-009, VC-019 | hil, simulation | OK |
| FM-011 | MRMS-020 | Fail over the Operations notification path | VC-017 | hil | OK |
| FM-011 | MRMS-037 | Transmit the rescue handoff packet | VC-028 | simulation | OK |
| FM-012 | MRMS-022 | Reject out-of-envelope operator commands | VC-011 | bench | OK |
| FM-012 | MRMS-021 | Accept constrained TeleGuidance updates | VC-018 | hil | OK |
| FM-013 | MRMS-003 | Detect redundant localization divergence | VC-002 | simulation | OK |
| FM-013 | MRMS-012 | Select a safe stop location | VC-004 | simulation | OK |
| FM-013 | MRMS-038 | Report handoff position accurately | VC-029 | vehicle | OK |
| FM-014 | MRMS-003 | Detect redundant localization divergence | VC-002 | simulation | OK |
| FM-014 | MRMS-009 | Generate a constrained stop trajectory | VC-004 | simulation | OK |
| FM-015 | MRMS-005 | Select degraded mode after a validated fault | VC-015 | hil | OK |
| FM-015 | MRMS-008 | Arbitrate simultaneous faults deterministically | VC-003 | bench | OK |
| FM-015 | MRMS-015 | Eliminate single points in the safety mechanism set | VC-007 | analysis | OK |
| FM-016 | MRMS-005 | Select degraded mode after a validated fault | VC-015 | hil | OK |
| FM-016 | MRMS-006 | Command the minimal risk maneuver | VC-015 | hil | OK |
| FM-017 | MRMS-007 | Suppress spurious MRM triggers | VC-002 | simulation | OK |
| FM-017 | MRMS-005 | Select degraded mode after a validated fault | VC-015 | hil | OK |
| FM-018 | MRMS-005 | Select degraded mode after a validated fault | VC-015 | hil | OK |
| FM-018 | MRMS-008 | Arbitrate simultaneous faults deterministically | VC-003 | bench | OK |
| FM-018 | MRMS-040 | Record rescue acknowledgment and close the case | VC-031 | analysis | OK |
| FM-019 | MRMS-017 | Notify TeleGuidance of degraded-mode entry | VC-009, VC-019 | hil, simulation | OK |
| FM-019 | MRMS-020 | Fail over the Operations notification path | VC-017 | hil | OK |
| FM-020 | MRMS-029 | Display the rider safety message | VC-022 | bench | OK |
| FM-020 | MRMS-030 | Provide two-way rider communication | VC-023 | hil | OK |
| FM-020 | MRMS-032 | Keep the rider app informed | VC-024 | simulation | OK |
| FM-021 | MRMS-030 | Provide two-way rider communication | VC-023 | hil | OK |
| FM-021 | MRMS-037 | Transmit the rescue handoff packet | VC-028 | simulation | OK |
| FM-022 | MRMS-034 | Interlock door unlock with standstill | VC-025 | bench | OK |
| FM-022 | MRMS-033 | Hold standstill with the park brake | VC-027, VC-034 | bench, vehicle | OK |
| FM-023 | MRMS-041 | Record every fault and mode transition | VC-032 | bench | OK |
| FM-023 | MRMS-042 | Protect evidence with a hash chain | VC-032 | bench | OK |
| FM-024 | MRMS-043 | Retain and export evidence | VC-033 | analysis | OK |
| FM-024 | MRMS-044 | Record rider and operator communications | VC-032 | bench | OK |
| FM-025 | MRMS-037 | Transmit the rescue handoff packet | VC-028 | simulation | OK |
| FM-025 | MRMS-039 | Keep the remote session alive until rescue | VC-030 | hil | OK |
| FM-025 | MRMS-040 | Record rescue acknowledgment and close the case | VC-031 | analysis | OK |
| FM-026 | MRMS-033 | Hold standstill with the park brake | VC-027, VC-034 | bench, vehicle | OK |
| FM-026 | MRMS-034 | Interlock door unlock with standstill | VC-025 | bench | OK |

## Rule findings (V020-V022)

| Severity | Rule | Object | Message |
| --- | --- | --- | --- |
| WARNING | V022 | FM-016 | severity 9 mode has a single detection mechanism: 'Mode freshness counter' |
| WARNING | V022 | FM-022 | severity 10 mode has a single detection mechanism: 'Speed interlock' |
