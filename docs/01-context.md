# 01 — Context, Boundaries, and Behavior

This document fixes the boundary of the MRM-S (Minimal Risk Maneuver Supervisor)
and the behavior it must exhibit when a primary driving channel is lost. The
diagrams are SysML-flavoured Mermaid views: a context diagram, an internal block
diagram, a nominal fail-operational sequence, and the degraded-mode state
machine. Interface identifiers resolve to `model/interfaces.yaml`, and actor
identifiers resolve to `model/actors.yaml`.

## 1. System context

The MRM-S sits between the autonomy stack, the vehicle actuation and power
platform, Operations, and the two external stakeholders that define acceptance:
the rider and the homologation authority. The supervisor does not drive the
vehicle in nominal operation. It observes, arbitrates, and — only after a
validated fault — takes constrained control for long enough to reach a minimal
risk condition and hand off.

```mermaid
flowchart LR
  subgraph VEH["Vehicle platform"]
    ACT01["ACT-01<br/>Brake Actuation"]
    ACT02["ACT-02<br/>Steering Actuation"]
    ACT03["ACT-03<br/>Redundant Power / Compute"]
    ACT04["ACT-04<br/>In-Cabin HMI"]
  end

  subgraph AUT["Autonomy stack"]
    ACT05["ACT-05<br/>Perception / Localization"]
    ACT06["ACT-06<br/>Planner"]
    ACT07["ACT-07<br/>Health Monitor / Arbiter"]
  end

  subgraph OPS["Operations"]
    ACT08["ACT-08<br/>TeleGuidance Operator"]
    ACT09["ACT-09<br/>Fleet Ops Dispatch"]
    ACT10["ACT-10<br/>Field Rescue"]
  end

  subgraph EXT["External"]
    ACT11["ACT-11<br/>Rider"]
    ACT12["ACT-12<br/>Homologation Authority"]
  end

  MRMS["ACT-13<br/>MRM-S<br/>Minimal Risk Maneuver Supervisor"]

  ACT03 -->|"IF-001 heartbeat"| MRMS
  MRMS -->|"IF-002 watchdog"| ACT03
  MRMS -->|"IF-003 brake cmd"| ACT01
  ACT01 -->|"IF-004 brake feedback"| MRMS
  MRMS -->|"IF-005 steering cmd"| ACT02
  ACT02 -->|"IF-006 steering feedback"| MRMS
  ACT05 -->|"IF-007 objects"| MRMS
  ACT05 -->|"IF-008 pose"| MRMS
  ACT06 -->|"IF-009 trajectory"| MRMS
  ACT07 -->|"IF-010 health"| MRMS
  MRMS -->|"IF-011 fault escalation"| ACT07
  MRMS -->|"IF-012 state + video"| ACT08
  ACT08 -->|"IF-013 constrained command"| MRMS
  MRMS -->|"IF-014 incident"| ACT09
  MRMS -->|"IF-015 rescue handoff"| ACT10
  MRMS -->|"IF-016 rider message"| ACT04
  ACT04 -->|"IF-017 rider ack"| MRMS
  MRMS -->|"IF-018 rider app"| ACT11
  MRMS -->|"IF-019 evidence export"| ACT12
  ACT03 -->|"IF-020 power rail"| MRMS
  ACT04 -->|"IF-021 cabin camera"| MRMS
  ACT05 -->|"IF-022 speed / IMU"| MRMS
  ACT03 -->|"IF-023 time sync"| MRMS
  ACT10 -->|"IF-024 rescue ack"| MRMS
```

**Boundary assumptions.** The MRM-S assumes that at least one compute partition
and one power rail survive any single point failure; that the brake and steering
actuators accept commands from either partition; and that the cellular path is
lossy but not permanently absent. Those assumptions are analysed in
[03-safety-analysis.md](03-safety-analysis.md) and are not silently assumed by
the requirements.

## 2. Internal block view

The supervisor is deliberately small. Six blocks carry the fail-operational
behavior, and every block writes to the Evidence Logger so that the decision can
be reconstructed after the event.

```mermaid
flowchart LR
  HM["ACT-07<br/>Health Monitor"]
  CMP["ACT-03<br/>Compute + Power"]
  PER["ACT-05<br/>Perception"]
  PLN["ACT-06<br/>Planner"]

  subgraph SUP["MRM-S boundary"]
    FA["Fault Arbiter"]
    DMS["Degraded Mode<br/>Selector"]
    TC["Trajectory<br/>Constrainer"]
    ON["Ops Notifier"]
    RC["Rider Communicator"]
    EL["Evidence Logger"]
  end

  CMP -->|"IF-001 / IF-020"| FA
  HM -->|"IF-010"| FA
  FA -->|"validated fault"| DMS
  PER -->|"IF-007 / IF-008"| TC
  PLN -->|"IF-009"| TC
  DMS -->|"mode + budget"| TC
  DMS -->|"incident"| ON
  DMS -->|"rider state"| RC
  TC -->|"IF-003 / IF-005"| ACT["ACT-01 / ACT-02<br/>Actuation"]
  ON -->|"IF-012"| TG["ACT-08<br/>TeleGuidance"]
  ON -->|"IF-014 / IF-015"| OPS["ACT-09 / ACT-10<br/>Fleet Ops + Rescue"]
  RC -->|"IF-016 / IF-018"| RDR["ACT-04 / ACT-11<br/>HMI + Rider"]
  FA --> EL
  DMS --> EL
  TC --> EL
  ON --> EL
  RC --> EL
```

**Block responsibilities.**

| Block | Responsibility | Primary requirements |
| --- | --- | --- |
| Fault Arbiter | Validate faults, apply quorum and debounce, choose a deterministic priority, latch the decision. | MRMS-001, MRMS-005, MRMS-007, MRMS-008 |
| Degraded Mode Selector | Map the validated fault to exactly one degraded mode and allocate the remaining time and energy budget. | MRMS-005, MRMS-013, MRMS-025 |
| Trajectory Constrainer | Clip the nominal path into a feasible stop, track it, and hold standstill. | MRMS-009, MRMS-010, MRMS-011, MRMS-012, MRMS-033 |
| Ops Notifier | Deliver the incident, live state and rescue handoff with bounded latency and failover. | MRMS-017, MRMS-018, MRMS-019, MRMS-020, MRMS-037 |
| Rider Communicator | Inform the rider, open the two-way channel, sequence egress, and keep the app current. | MRMS-029, MRMS-030, MRMS-031, MRMS-032 |
| Evidence Logger | Record faults, decisions, commands and communications in a hash chain. | MRMS-041, MRMS-042, MRMS-043, MRMS-044 |

## 3. Nominal fail-operational sequence

The sequence below is the reference scenario used in the HIL campaign: the
primary compute channel stops emitting IF-001 at t+0. Detection, decision,
command, notification, rider communication and rescue handoff all stay inside
their allocated budgets.

```mermaid
sequenceDiagram
  autonumber
  participant HM as Health Monitor
  participant FA as Fault Arbiter
  participant DMS as Mode Selector
  participant TC as Trajectory Constrainer
  participant ACT as Brake / Steering
  participant ON as Ops Notifier
  participant RC as Rider Comm
  participant OPS as TeleGuidance
  participant RDR as Rider
  participant RES as Field Rescue
  participant EL as Evidence Logger

  HM-->>FA: IF-010 validated compute-loss fault
  Note over HM,FA: t+0 ms — fault latch (budget 60 ms)
  FA->>DMS: select one degraded mode
  Note over FA,DMS: t+40 ms — mode selected (budget 40 ms)
  DMS->>TC: constrain to safe stop
  Note over DMS,TC: t+90 ms — trajectory committed (budget 100 ms)
  TC->>ACT: IF-003 / IF-005 first MRM command
  Note over TC,ACT: t+240 ms — command at actuator (budget 250 ms p95)
  ACT-->>TC: IF-004 / IF-006 applied
  TC->>EL: mode, trajectory, first command
  DMS->>ON: incident opened
  ON->>OPS: IF-012 within 2 s
  ON->>RC: rider message trigger
  RC->>RDR: IF-016 safety message within 1 s
  RDR-->>RC: IF-017 acknowledgment
  ACT-->>TC: standstill + park brake applied
  Note over ACT,TC: minimal risk condition reached
  TC->>ON: MRC reached
  ON->>RES: IF-015 handoff within 1 s
  RES-->>ON: IF-024 rescue acknowledgment
  Note over ON,RES: safe handoff — responsibility transferred
  EL->>EL: hash-chain every event
```

**Timing annotations are budgets, not measurements.** The measured evidence for
each budget lives in [02-verification-plan.md](02-verification-plan.md), and the
next-worst timing chain is computed in
[generated/fmea.md](generated/fmea.md).

## 4. Degraded-mode state machine

The state machine is intentionally explicit about recovery. A transient fault
may return the vehicle to NOMINAL before the MRM is committed; once the
trajectory is committed the only forward path is through the minimal risk
condition to a safe handoff.

```mermaid
stateDiagram-v2
  [*] --> NOMINAL
  NOMINAL --> DEGRADED_MONITORED: validated fault latch [quorum + debounce satisfied]
  DEGRADED_MONITORED --> NOMINAL: RECOVERY [fault cleared and health quorum restored before commitment]
  DEGRADED_MONITORED --> MRM_EXECUTING: mode selected [trajectory feasible and stop location safe]
  DEGRADED_MONITORED --> MRM_EXECUTING: mode selected [no safe stop — controlled deceleration in lane]
  MRM_EXECUTING --> DEGRADED_MONITORED: RECOVERY [transient cleared before first command acknowledged]
  MRM_EXECUTING --> MINIMAL_RISK_CONDITION: standstill confirmed [speed < 0.1 m/s and park brake applied]
  MINIMAL_RISK_CONDITION --> SAFE_HANDOFF: rescue acknowledged [IF-024 received and rider state recorded]
  SAFE_HANDOFF --> [*]
```

**Guards.**

| Guard | Evidence source | Requirement |
| --- | --- | --- |
| `quorum + debounce satisfied` | IF-010 health aggregate, fault quorum state | MRMS-007, MRMS-008 |
| `fault cleared and health quorum restored` | IF-010, IF-001, IF-020 | MRMS-005 |
| `trajectory feasible and stop location safe` | IF-007, IF-008, IF-009 | MRMS-009, MRMS-012 |
| `first command acknowledged` | IF-004, IF-006 | MRMS-010, MRMS-011 |
| `speed < 0.1 m/s and park brake applied` | IF-004, IF-022 | MRMS-033 |
| `IF-024 received` | IF-024 | MRMS-037, MRMS-040 |

## 5. Interface control table

The table below is generated from `model/interfaces.yaml`. It is the controlled
interface list for the context boundary; any change to an interface ID, endpoint
or rate must be made in YAML and regenerated.

<!-- GENERATED:interfaces -->
| ID | Name | Source | Sink | Direction | Protocol | Rate | Criticality | Payload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IF-001 | Primary Compute Heartbeat | ACT-03 | ACT-13 | inbound | SOME/IP over redundant 1000BASE-T1 Ethernet | 20 ms | critical | 8-byte heartbeat with channel id, sequence counter, and CRC-32 |
| IF-002 | Watchdog Liveness | ACT-13 | ACT-03 | outbound | GPIO watchdog plus SPI status frame | 50 ms | high | 4-byte watchdog kick and health bitmask |
| IF-003 | Brake Command | ACT-13 | ACT-01 | outbound | CAN-FD 2 Mbit/s | 20 ms | critical | Deceleration request, jerk limit, park-brake request, rolling counter, CRC |
| IF-004 | Brake Feedback | ACT-01 | ACT-13 | inbound | CAN-FD 2 Mbit/s | 20 ms | critical | Line pressure, pad wear, actuator current, fault status, applied/confirmed flags |
| IF-005 | Steering Command | ACT-13 | ACT-02 | outbound | CAN-FD 2 Mbit/s | 20 ms | critical | Steering angle request, rate limit, torque limit, rolling counter, CRC |
| IF-006 | Steering Feedback | ACT-02 | ACT-13 | inbound | CAN-FD 2 Mbit/s | 20 ms | critical | Road-wheel angle, motor torque, winding status, fault status |
| IF-007 | Perception Object List | ACT-05 | ACT-13 | inbound | DDS over Ethernet, reliable QoS | 50 ms | critical | Up to 64 tracked objects with pose, velocity, classification, and free-space boundary |
| IF-008 | Localization Pose | ACT-05 | ACT-13 | inbound | DDS over Ethernet, best-effort QoS | 50 ms | critical | Map-frame pose, covariance, lane id, distance to curb, heading |
| IF-009 | Planner Trajectory | ACT-06 | ACT-13 | inbound | DDS over Ethernet, reliable QoS | 100 ms | critical | 8 s horizon, 20 waypoints, curvature, speed profile, validity stamp |
| IF-010 | Health Status Aggregate | ACT-07 | ACT-13 | inbound | SOME/IP over Ethernet | 50 ms | critical | Per-channel liveness, fault quorum, ASIL decomposition status |
| IF-011 | Fault Escalation Request | ACT-13 | ACT-07 | outbound | SOME/IP over Ethernet | event | critical | Local fault observation, watchdog miss, mode mismatch, requested diagnosis |
| IF-012 | TeleGuidance State and Video | ACT-13 | ACT-08 | outbound | WebRTC data channel plus SRTP video over cellular | event | high | Mode, fault code, planned stop, 10 Hz vehicle state, H.264 cabin and forward video |
| IF-013 | TeleGuidance Command | ACT-08 | ACT-13 | inbound | WebRTC data channel plus HMAC-SHA256 | event | critical | Constraint set (speed, lane offset, stop preference), authenticate tag, nonce |
| IF-014 | Fleet Ops Incident Report | ACT-13 | ACT-09 | outbound | gRPC over mTLS | event | medium | Incident id, severity, location, MRM state, ETA to MRC, case timeline link |
| IF-015 | Rescue Handoff Request | ACT-13 | ACT-10 | outbound | gRPC over mTLS plus SMS fallback | event | high | 12-field handoff packet (position, heading, egress side, rider count, hazards, contact) |
| IF-016 | Rider Safety Message | ACT-13 | ACT-04 | outbound | Android AIDL over in-vehicle service bus | event | high | Localized text, speech prompt id, egress instructions, acknowledge request |
| IF-017 | Rider Acknowledgment | ACT-04 | ACT-13 | inbound | Android AIDL over in-vehicle service bus | event | medium | Acknowledge/help button, selected language, accessibility mode |
| IF-018 | Rider App Status | ACT-13 | ACT-11 | outbound | HTTPS/JSON through the rider mobile app | event | medium | Trip state, MRM reason category, ETA to stop, rescue status, support link |
| IF-019 | Homologation Evidence Export | ACT-13 | ACT-12 | outbound | ReqIF 1.2 plus signed ZIP over SFTP | event | high | Signed evidence bundle manifest, trace export, campaign reports, hash-chain root |
| IF-020 | Power Rail Status | ACT-03 | ACT-13 | inbound | SPI plus discrete fault lines | 50 ms | critical | 48 V and 12 V rail voltages, PMIC fault flags, backup state-of-charge |
| IF-021 | Cabin Camera Feed | ACT-04 | ACT-13 | inbound | GStreamer RTP over local Ethernet | 100 ms | medium | 720p H.264 frames plus rider-presence metadata |
| IF-022 | Vehicle Speed and IMU | ACT-05 | ACT-13 | inbound | DDS over Ethernet | 20 ms | critical | Wheel speeds, yaw rate, longitudinal and lateral acceleration |
| IF-023 | Time Synchronization | ACT-03 | ACT-13 | inbound | IEEE 802.1AS gPTP | 125 ms | high | gPTP sync and follow-up frames, grandmaster identity, clock class |
| IF-024 | Rescue Acknowledgment | ACT-10 | ACT-13 | inbound | gRPC over mTLS | event | medium | Rescue unit id, arrival timestamp, rider status, case closure code |
<!-- /GENERATED:interfaces -->
