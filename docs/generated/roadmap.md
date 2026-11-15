# Capability Roadmap and Risk Register

> Generated from `model/roadmap.yaml` and `model/risks.yaml` by `dossier roadmap`. Do not edit by hand.

## Phase gantt

```mermaid
gantt
  title MRM-S capability plan
  dateFormat YYYY-MM-DD
  axisFormat %Y-%m
  section PH-1 Concept and Requirements Baseline
  Concept and Requirements Baseline :ph1, 2027-01-01, 2027-03-31
  section PH-2 Simulation Credibility
  Simulation Credibility :ph2, 2027-04-01, 2027-06-30
  section PH-3 HIL Fail-Operational Bring-up
  HIL Fail-Operational Bring-up :ph3, 2027-07-01, 2027-09-30
  section PH-4 Closed-Course Vehicle Validation
  Closed-Course Vehicle Validation :ph4, 2027-10-01, 2027-12-31
  section PH-5 Homologation Evidence Package
  Homologation Evidence Package :ph5, 2028-01-01, 2028-03-31
```

## Phase plan

| Phase | Quarter | Objective | Entry criteria | Exit criteria | Requirements in scope | Verification in scope | Dependencies | Disciplines | Deliverables |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PH-1 Concept and Requirements Baseline | Q1 2027 | Freeze the stakeholder capabilities, system requirements and interface baseline, and stand up the docs-as-code validation gates. | Programme charter approved<br>Model repository and CI gates operational | Requirements baseline CAP-001..CAP-004 approved<br>All L2 requirements have rationales and numeric fit criteria<br>Interface control table baselined | MRMS-001<br>MRMS-002<br>MRMS-003<br>MRMS-004<br>MRMS-005<br>MRMS-006<br>MRMS-007<br>MRMS-008<br>MRMS-009<br>MRMS-010<br>MRMS-011<br>MRMS-012 | VC-001<br>VC-002<br>VC-003<br>VC-004<br>VC-005 | — | Safety<br>Autonomy<br>Vehicle<br>Operations | docs/01-context.md<br>model/requirements.yaml baseline tag<br>Interface control table |
| PH-2 Simulation Credibility | Q2 2027 | Prove that the simulation and analysis evidence used for rare events and architecture claims is credible enough to carry safety weight. | Requirements baseline CAP-001..CAP-004 approved<br>Simulation toolchain correlated to bench data<br>Safety plan approved | Simulation credibility package accepted by Safety<br>Rare-event campaigns VC-002 and VC-004 complete<br>FMEDA VC-007 accepted | MRMS-013<br>MRMS-014<br>MRMS-015<br>MRMS-016<br>MRMS-017<br>MRMS-018<br>MRMS-019<br>MRMS-020<br>MRMS-021<br>MRMS-022<br>MRMS-023<br>MRMS-024 | VC-006<br>VC-007<br>VC-008<br>VC-009<br>VC-010<br>VC-011<br>VC-012<br>VC-013 | PH-1 | Safety<br>Operations<br>Autonomy | Simulation credibility report<br>FMEDA report<br>Operations notification campaign |
| PH-3 HIL Fail-Operational Bring-up | Q3 2027 | Measure the fail-operational timing budgets on production binaries and prove that the supervisor reaches the minimal risk condition under injected faults. | Simulation credibility package accepted by Safety<br>HIL facility commissioned<br>Production compute and power hardware available | HIL fail-operational campaign VC-014..VC-025 signed off<br>Worst-case measured latency <= 250 ms<br>Backup endurance verified on bench | MRMS-025<br>MRMS-026<br>MRMS-027<br>MRMS-028<br>MRMS-029<br>MRMS-030<br>MRMS-031<br>MRMS-032<br>MRMS-033<br>MRMS-034<br>MRMS-035<br>MRMS-036 | VC-014<br>VC-015<br>VC-016<br>VC-017<br>VC-018<br>VC-019<br>VC-020<br>VC-021<br>VC-022<br>VC-023<br>VC-024<br>VC-025 | PH-2 | Safety<br>Operations<br>Vehicle<br>Autonomy | HIL campaign report<br>Measured latency dataset<br>Escalation and rider-comms evidence |
| PH-4 Closed-Course Vehicle Validation | Q4 2027 | Validate physical stopping, tracking, egress and handoff behaviour on the instrumented prototype and close the remaining vehicle-level requirements. | HIL fail-operational campaign VC-014..VC-025 signed off<br>Vehicle prototype build PP-2 released<br>Closed-course permit issued | Closed-course vehicle validation report accepted<br>Lateral deviation and clearance budgets verified<br>Rescue handoff campaign complete | MRMS-037<br>MRMS-038<br>MRMS-039<br>MRMS-040<br>MRMS-041<br>MRMS-042<br>MRMS-043<br>MRMS-044 | VC-026<br>VC-027<br>VC-028<br>VC-029<br>VC-030<br>VC-031<br>VC-032<br>VC-033<br>VC-034 | PH-3 | Vehicle<br>Autonomy<br>Operations<br>Safety | Closed-course validation report<br>Handoff position dataset<br>Evidence recording campaign |
| PH-5 Homologation Evidence Package | Q1 2028 | Assemble, sign and submit the evidence package, and demonstrate that every L2 requirement can be audited from the model to a filed artifact. | Closed-course vehicle validation report accepted<br>Evidence bundle toolchain qualified<br>Authority pre-submission meeting held | Homologation evidence package submitted to ACT-12<br>All 48 L2 requirements traced to filed evidence<br>Authority audit queries answered within 4 h | MRMS-045<br>MRMS-046<br>MRMS-047<br>MRMS-048 | VC-035<br>VC-036<br>VC-037<br>VC-038 | PH-4 | Homologation<br>Safety | Signed evidence bundle<br>Requirement-to-evidence trace export<br>Audit query log |

## Requirement and verification burndown

| Phase | Quarter | Scoped cumulative | Scoped % | Verified cumulative | Verified % | Remaining |
| --- | --- | --- | --- | --- | --- | --- |
| PH-1 | Q1 2027 | 12 | 25.00% | 9 | 18.75% | 39 |
| PH-2 | Q2 2027 | 24 | 50.00% | 17 | 35.42% | 31 |
| PH-3 | Q3 2027 | 36 | 75.00% | 34 | 70.83% | 14 |
| PH-4 | Q4 2027 | 44 | 91.67% | 44 | 91.67% | 4 |
| PH-5 | Q1 2028 | 48 | 100.00% | 48 | 100.00% | 0 |

## Entry/exit gate consistency

| Phase boundary | Identical gate criterion |
| --- | --- |
| PH-1 -> PH-2 | Requirements baseline CAP-001..CAP-004 approved |
| PH-2 -> PH-3 | Simulation credibility package accepted by Safety |
| PH-3 -> PH-4 | HIL fail-operational campaign VC-014..VC-025 signed off |
| PH-4 -> PH-5 | Closed-course vehicle validation report accepted |

## Risk register (sorted by score)

| Rank | Risk | Category | Description | L | I | Score | Owner | Phases |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | RSK-06 | supplier | The redundant compute ECU has no qualified second source, so a supply interruption removes the fail-operational platform. | 4 | 5 | 20 | Safety | PH-2<br>PH-3 |
| 2 | RSK-01 | schedule | HIL facility availability slips past Q2 2027 and delays fail-operational bring-up. | 4 | 4 | 16 | Safety | PH-3 |
| 3 | RSK-04 | technical | Localization divergence false negatives in urban canyons let a biased pose select an unsafe stop location. | 4 | 4 | 16 | Autonomy | PH-2<br>PH-4 |
| 4 | RSK-02 | schedule | Prototype build PP-2 slips and pushes closed-course validation into Q1 2028. | 3 | 5 | 15 | Vehicle | PH-4 |
| 5 | RSK-03 | technical | Brake-by-wire reaction latency exceeds the 150 ms allocation at low temperature, closing the FM-006 margin. | 3 | 5 | 15 | Safety | PH-3 |
| 6 | RSK-07 | regulatory | The authority rejects simulation-only evidence for perception rare events and requires a fleet campaign. | 3 | 5 | 15 | Homologation | PH-5 |
| 7 | RSK-05 | technical | Backup battery end-of-life capacity falls below the 300 s endurance requirement. | 3 | 4 | 12 | Safety | PH-2<br>PH-3 |
| 8 | RSK-10 | technical | A transient fault leaves the supervisor stuck in degraded mode and it never reaches a minimal risk condition. | 3 | 4 | 12 | Safety | PH-3 |
| 9 | RSK-13 | supplier | An in-cabin HMI firmware vulnerability forces an out-of-cycle update during validation. | 2 | 5 | 10 | Vehicle | PH-4 |
| 10 | RSK-08 | regulatory | Teleoperation latency and supervision requirements differ across target jurisdictions. | 3 | 3 | 9 | Homologation | PH-5 |
| 11 | RSK-09 | operations | TeleGuidance staffing cannot sustain the 2 s notification and 5 s voice-session targets at fleet scale. | 3 | 3 | 9 | Operations | PH-3 |
| 12 | RSK-11 | schedule | Requirements churn after the baseline invalidates verification cases and campaign bookings. | 3 | 3 | 9 | Safety | PH-1 |
| 13 | RSK-12 | technical | Evidence storage wear or a torn write corrupts the hash chain before the 90-day retention window closes. | 2 | 4 | 8 | Safety | PH-4 |

## Risk response plans

| Risk | Early-warning signal | Mitigation | Contingency |
| --- | --- | --- | --- |
| RSK-06 | Supplier lead time exceeds 26 weeks or a single-source notice is issued. | Qualify a second ECU and keep a strategic buffer of 30 units. | Freeze the current design, re-sequence the HIL campaign around the buffer, and escalate to the programme board. |
| RSK-01 | Lab commissioning milestone misses its four-week lookahead. | Reserve a second HIL rack and pre-book the Q3 campaign window. | Run the timing campaign on the integration bench at reduced fidelity and repeat the latency subset on HIL later. |
| RSK-04 | Simulation campaign shows detection rank worse than 4 in canyon scenes. | Add an IMU consistency check and enrich the canyon scene library. | Fall back to conservative in-lane stopping whenever pose covariance exceeds the threshold. |
| RSK-02 | Two consecutive build-readiness reviews show open harness items. | Freeze the vehicle interface list and hold a buffer vehicle for validation. | Descope rider-app and case-export vehicle cases to HIL plus analysis and keep the safety-critical stops on the proving ground. |
| RSK-03 | Bench cold-chamber runs show reaction above 130 ms. | Add a cold-temperature reaction test to the bench campaign and pre-negotiate a larger FTTI with the architecture team. | Reallocate detection budget, switch the MRM profile to a lower entry speed, and reopen MRMS-006 and MRMS-011. |
| RSK-07 | Pre-submission minutes question the simulation credibility package. | Agree the evidence hierarchy with the authority in PH-2 and keep a shadow-mode fleet plan ready. | Add a shadow-mode fleet campaign and extend the programme by one quarter. |
| RSK-05 | Ageing tests project below 330 s at 80% state of health. | Size the pack with a 20% margin and add a state-of-health gate to the dispatch check. | Reduce non-safety loads during MRM and lower the guaranteed endurance to the measured value with a requirement change. |
| RSK-10 | HIL soak runs show mode progress exceeding the recovery watchdog. | Add a mode-progress monitor and force-MRM path, and test it in the HIL campaign. | Escalate to Operations and command a controlled stop from the remote desk. |
| RSK-13 | Supplier publishes a security advisory affecting the shipped firmware. | Require a signed firmware bill of materials and a 30-day patch commitment in the supplier agreement. | Freeze the HMI version for the campaign and patch after the closed-course window. |
| RSK-08 | A target market publishes a draft rule with a different notification bound. | Maintain a jurisdiction matrix and parameterize the notification bound. | Submit the stricter bound as the baseline and document the delta per market. |
| RSK-09 | Simulated shift coverage shows queue depth above the runbook limit. | Model staffing against the degraded-event rate and cross-train Fleet Ops dispatchers. | Auto-acknowledge the notification and route to a queue with a bounded callback promise. |
| RSK-11 | More than five change requests in a single baseline review. | Enforce the change board and require a trace impact statement for every change. | Re-baseline at the next quarter boundary and re-run only the affected cases. |
| RSK-12 | Media wear indicator crosses 80% of rated endurance. | Mirror the evidence store and verify the hash chain nightly. | Restore from the mirror and record the gap as an audit exception. |

## Risk heatmap

| Likelihood \ Impact | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| **5** | · | · | · | · | · |
| **4** | · | · | · | RSK-01, RSK-04 | RSK-06 |
| **3** | · | · | RSK-08, RSK-09, RSK-11 | RSK-05, RSK-10 | RSK-02, RSK-03, RSK-07 |
| **2** | · | · | · | RSK-12 | RSK-13 |
| **1** | · | · | · | · | · |

## Rule findings (V030-V032)

_No V030-V032 findings._
