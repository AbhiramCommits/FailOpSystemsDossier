# Bidirectional Traceability Matrix

> Generated from `model/` by `dossier trace`. Do not edit by hand.

## Coverage summary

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

## Forward trace — requirement to verification case

| Requirement | Level | Discipline | Declared method | Cases | Covering cases | Methods applied | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MRMS-001 | L2 | Autonomy | hil | 2 | VC-005, VC-014 | hil, simulation | COVERED |
| MRMS-002 | L2 | Autonomy | bench | 1 | VC-001 | bench | COVERED |
| MRMS-003 | L2 | Autonomy | simulation | 1 | VC-002 | simulation | COVERED |
| MRMS-004 | L2 | Autonomy | hil | 1 | VC-014 | hil | COVERED |
| MRMS-005 | L2 | Safety | hil | 1 | VC-015 | hil | COVERED |
| MRMS-006 | L2 | Safety | hil | 1 | VC-015 | hil | COVERED |
| MRMS-007 | L2 | Safety | simulation | 1 | VC-002 | simulation | COVERED |
| MRMS-008 | L2 | Safety | bench | 1 | VC-003 | bench | COVERED |
| MRMS-009 | L2 | Vehicle | simulation | 1 | VC-004 | simulation | COVERED |
| MRMS-010 | L2 | Vehicle | vehicle | 2 | VC-005, VC-026 | simulation, vehicle | COVERED |
| MRMS-011 | L2 | Vehicle | vehicle | 2 | VC-005, VC-026 | simulation, vehicle | COVERED |
| MRMS-012 | L2 | Vehicle | simulation | 1 | VC-004 | simulation | COVERED |
| MRMS-013 | L2 | Safety | bench | 1 | VC-006 | bench | COVERED |
| MRMS-014 | L2 | Safety | hil | 2 | VC-013, VC-016 | analysis, hil | COVERED |
| MRMS-015 | L2 | Safety | analysis | 1 | VC-007 | analysis | COVERED |
| MRMS-016 | L2 | Safety | bench | 1 | VC-008 | bench | COVERED |
| MRMS-017 | L2 | Operations | simulation | 2 | VC-009, VC-019 | hil, simulation | COVERED |
| MRMS-018 | L2 | Operations | hil | 1 | VC-017 | hil | COVERED |
| MRMS-019 | L2 | Operations | simulation | 1 | VC-010 | simulation | COVERED |
| MRMS-020 | L2 | Operations | hil | 1 | VC-017 | hil | COVERED |
| MRMS-021 | L2 | Operations | hil | 1 | VC-018 | hil | COVERED |
| MRMS-022 | L2 | Operations | bench | 1 | VC-011 | bench | COVERED |
| MRMS-023 | L2 | Operations | bench | 1 | VC-012 | bench | COVERED |
| MRMS-024 | L2 | Operations | hil | 1 | VC-018 | hil | COVERED |
| MRMS-025 | L2 | Operations | simulation | 1 | VC-020 | simulation | COVERED |
| MRMS-026 | L2 | Operations | simulation | 1 | VC-020 | simulation | COVERED |
| MRMS-027 | L2 | Operations | simulation | 1 | VC-020 | simulation | COVERED |
| MRMS-028 | L2 | Operations | analysis | 1 | VC-021 | analysis | COVERED |
| MRMS-029 | L2 | Vehicle | bench | 1 | VC-022 | bench | COVERED |
| MRMS-030 | L2 | Operations | hil | 1 | VC-023 | hil | COVERED |
| MRMS-031 | L2 | Operations | simulation | 1 | VC-024 | simulation | COVERED |
| MRMS-032 | L2 | Operations | simulation | 1 | VC-024 | simulation | COVERED |
| MRMS-033 | L2 | Vehicle | vehicle | 2 | VC-027, VC-034 | bench, vehicle | COVERED |
| MRMS-034 | L2 | Vehicle | bench | 1 | VC-025 | bench | COVERED |
| MRMS-035 | L2 | Vehicle | bench | 1 | VC-025 | bench | COVERED |
| MRMS-036 | L2 | Vehicle | vehicle | 1 | VC-027 | vehicle | COVERED |
| MRMS-037 | L2 | Operations | simulation | 1 | VC-028 | simulation | COVERED |
| MRMS-038 | L2 | Autonomy | vehicle | 1 | VC-029 | vehicle | COVERED |
| MRMS-039 | L2 | Operations | hil | 1 | VC-030 | hil | COVERED |
| MRMS-040 | L2 | Operations | analysis | 1 | VC-031 | analysis | COVERED |
| MRMS-041 | L2 | Safety | bench | 1 | VC-032 | bench | COVERED |
| MRMS-042 | L2 | Safety | bench | 1 | VC-032 | bench | COVERED |
| MRMS-043 | L2 | Safety | analysis | 1 | VC-033 | analysis | COVERED |
| MRMS-044 | L2 | Safety | bench | 1 | VC-032 | bench | COVERED |
| MRMS-045 | L2 | Homologation | analysis | 2 | VC-035, VC-038 | analysis, bench | COVERED |
| MRMS-046 | L2 | Homologation | bench | 1 | VC-036 | bench | COVERED |
| MRMS-047 | L2 | Homologation | analysis | 1 | VC-037 | analysis | COVERED |
| MRMS-048 | L2 | Homologation | analysis | 1 | VC-037 | analysis | COVERED |

## System-level roll-up

| L1 requirement | L2 children | Children covered | Direct cases on children | Roll-up status |
| --- | --- | --- | --- | --- |
| SYS-001 | 4 | 4 | 5 | PASS |
| SYS-002 | 4 | 4 | 4 | PASS |
| SYS-003 | 4 | 4 | 6 | PASS |
| SYS-004 | 4 | 4 | 5 | PASS |
| SYS-005 | 4 | 4 | 5 | PASS |
| SYS-006 | 4 | 4 | 4 | PASS |
| SYS-007 | 4 | 4 | 4 | PASS |
| SYS-008 | 4 | 4 | 4 | PASS |
| SYS-009 | 4 | 4 | 5 | PASS |
| SYS-010 | 4 | 4 | 4 | PASS |
| SYS-011 | 4 | 4 | 4 | PASS |
| SYS-012 | 4 | 4 | 5 | PASS |

## Backward trace — verification case to requirement

| Case | Method | Level | Owner | Requirement count | Covers |
| --- | --- | --- | --- | --- | --- |
| VC-001 | bench | unit | Autonomy | 1 | MRMS-002 |
| VC-002 | simulation | fleet | Safety | 2 | MRMS-003, MRMS-007 |
| VC-003 | bench | subsystem | Safety | 1 | MRMS-008 |
| VC-004 | simulation | subsystem | Vehicle | 2 | MRMS-009, MRMS-012 |
| VC-005 | simulation | system | Safety | 3 | MRMS-001, MRMS-010, MRMS-011 |
| VC-006 | bench | subsystem | Safety | 1 | MRMS-013 |
| VC-007 | analysis | system | Safety | 1 | MRMS-015 |
| VC-008 | bench | subsystem | Safety | 1 | MRMS-016 |
| VC-009 | simulation | system | Operations | 1 | MRMS-017 |
| VC-010 | simulation | subsystem | Operations | 1 | MRMS-019 |
| VC-011 | bench | subsystem | Operations | 1 | MRMS-022 |
| VC-012 | bench | subsystem | Operations | 1 | MRMS-023 |
| VC-013 | analysis | system | Safety | 1 | MRMS-014 |
| VC-014 | hil | subsystem | Autonomy | 2 | MRMS-001, MRMS-004 |
| VC-015 | hil | system | Safety | 2 | MRMS-005, MRMS-006 |
| VC-016 | hil | subsystem | Safety | 1 | MRMS-014 |
| VC-017 | hil | system | Operations | 2 | MRMS-018, MRMS-020 |
| VC-018 | hil | system | Operations | 2 | MRMS-021, MRMS-024 |
| VC-019 | hil | system | Operations | 1 | MRMS-017 |
| VC-020 | simulation | system | Operations | 3 | MRMS-025, MRMS-026, MRMS-027 |
| VC-021 | analysis | system | Operations | 1 | MRMS-028 |
| VC-022 | bench | subsystem | Vehicle | 1 | MRMS-029 |
| VC-023 | hil | system | Operations | 1 | MRMS-030 |
| VC-024 | simulation | system | Operations | 2 | MRMS-031, MRMS-032 |
| VC-025 | bench | subsystem | Vehicle | 2 | MRMS-034, MRMS-035 |
| VC-026 | vehicle | vehicle | Vehicle | 2 | MRMS-010, MRMS-011 |
| VC-027 | vehicle | vehicle | Vehicle | 2 | MRMS-033, MRMS-036 |
| VC-028 | simulation | system | Operations | 1 | MRMS-037 |
| VC-029 | vehicle | vehicle | Autonomy | 1 | MRMS-038 |
| VC-030 | hil | system | Operations | 1 | MRMS-039 |
| VC-031 | analysis | system | Operations | 1 | MRMS-040 |
| VC-032 | bench | subsystem | Safety | 3 | MRMS-041, MRMS-042, MRMS-044 |
| VC-033 | analysis | system | Safety | 1 | MRMS-043 |
| VC-034 | bench | subsystem | Vehicle | 1 | MRMS-033 |
| VC-035 | analysis | system | Homologation | 1 | MRMS-045 |
| VC-036 | bench | system | Homologation | 1 | MRMS-046 |
| VC-037 | analysis | system | Homologation | 2 | MRMS-047, MRMS-048 |
| VC-038 | bench | system | Homologation | 1 | MRMS-045 |

## Coverage by owner discipline

| Discipline | L2 requirements | Covered | Coverage |
| --- | --- | --- | --- |
| Autonomy | 5 | 5 | 100.00% |
| Homologation | 4 | 4 | 100.00% |
| Operations | 18 | 18 | 100.00% |
| Safety | 12 | 12 | 100.00% |
| Vehicle | 9 | 9 | 100.00% |

## Coverage by declared verification method

| Method | L2 requirements | Covered | Coverage |
| --- | --- | --- | --- |
| analysis | 7 | 7 | 100.00% |
| bench | 13 | 13 | 100.00% |
| hil | 11 | 11 | 100.00% |
| simulation | 12 | 12 | 100.00% |
| vehicle | 5 | 5 | 100.00% |

## Redundantly verified requirements

| Requirement | Methods | Cases |
| --- | --- | --- |
| MRMS-001 | hil, simulation | VC-005, VC-014 |
| MRMS-010 | simulation, vehicle | VC-005, VC-026 |
| MRMS-011 | simulation, vehicle | VC-005, VC-026 |
| MRMS-014 | analysis, hil | VC-013, VC-016 |
| MRMS-017 | hil, simulation | VC-009, VC-019 |
| MRMS-033 | bench, vehicle | VC-027, VC-034 |
| MRMS-045 | analysis, bench | VC-035, VC-038 |

## Gaps

_None. Every L2 requirement has at least one verification case._

## Rule findings (V010-V013)

_No V010-V013 findings._
