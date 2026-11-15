# FailOpSystemsDossier

A docs-as-code systems-engineering artifact package for the **MRM-S** (Minimal
Risk Maneuver Supervisor), the subsystem that detects loss of a primary driving
channel in a robotaxi and drives the vehicle to a minimal risk condition while
keeping Operations and the rider in the loop.

The repository is not a folder of prose. Actors, interfaces, capabilities,
requirements, verification cases, failure modes, roadmap phases and risks are
YAML. A Python CLI validates that model against 18 rules and generates the
human-readable dossier: context and behaviour diagrams, requirement
decomposition tables, a bidirectional traceability matrix, a verification plan,
FMEA and timing-budget analysis, a multi-quarter capability plan with a risk
register, a design-review summary and a slide deck. CI fails on any broken trace
link, uncovered requirement, non-positive timing margin, broken Markdown link,
or stale generated document.

## 1. What problem this solves

Robotaxis have no driver to take over after a failure. Making failures rare is
necessary but not sufficient; the vehicle also has to behave safely in the
seconds after a failure that has already happened. Stopping in a live lane can
create a second hazard, and an uninformed rider can make egress dangerous.

The MRM-S claim is deliberately narrow: **after any single-point failure of a
primary driving channel, it detects the failure, selects a degraded mode,
commands and tracks a constrained stop, reaches standstill in a safe location,
and hands off to Operations and Field Rescue without driver intervention.**
Common-cause loss of both compute partitions, perception outside the operational
design domain, and malicious actuation are separate arguments.

The package is designed to be reviewable by a mixed audience and auditable by a
homologation authority. Every L2 requirement has a rationale and a numeric fit
criterion, every one is covered by at least one verification case of its declared
method, every failure mode cites a verified mitigating requirement, and every
number in the generated dossier is computed from the YAML.

## 2. Architecture

```mermaid
flowchart LR
  Y["model/*.yaml<br/>single source of truth"] --> L["dossier.loader"]
  L --> V["dossier.validate<br/>18 rules"]
  L --> G["generators<br/>requirements · trace · fmea · roadmap"]
  V --> CI["CI gates"]
  G --> D["docs/generated/*.md<br/>metrics.json"]
  G --> R["GENERATED regions<br/>in hand-written docs"]
  D --> CI
  R --> CI
  CI --> P["passed build<br/>or actionable failure"]
```

`model/` is the only place engineering content is authored. `src/dossier/`
loads, validates, traces and renders it. `docs/generated/` and the
`<!-- GENERATED:... -->` regions are written by the CLI and never edited by
hand. `docs/01`–`docs/04` and `slides/deck.md` are hand-written narrative that
consumes the generated tables.

### YAML model files

| File | What it holds |
| --- | --- |
| `model/actors.yaml` | 13 context actors in Vehicle, Autonomy, Operations, External and System groups. |
| `model/interfaces.yaml` | 24 boundary interfaces with source, sink, direction, payload, protocol, rate or event trigger, and criticality. |
| `model/capabilities.yaml` | The 4 stakeholder capability statements that root the decomposition. |
| `model/requirements.yaml` | 12 L1 system requirements and 48 L2 subsystem requirements, each with parent, rationale, method, discipline, ASIL, interfaces, status and fit criterion. |
| `model/verification.yaml` | 38 verification cases with method, level, environment, entry and pass criteria, sample size, covered requirements and evidence artifact. |
| `model/fmea.yaml` | 26 failure modes with S/O/D, detection and reaction latencies, FTTI, mitigating requirements and residual risk. |
| `model/roadmap.yaml` | 5 phases from Q1 2027 to Q1 2028 with scope, gates, dependencies and deliverables. |
| `model/risks.yaml` | 13 open risks with 5×5 score, early-warning signal, mitigation and contingency. |

### Validation rule families

| Family | Rules | What it enforces |
| --- | --- | --- |
| Schema | V001–V008 | Unique IDs, ID format, resolvable parents, no orphan requirements, L2 rationale + numeric fit criterion, interface references, interface endpoints, acyclic parent graph. |
| Traceability | V010–V013 | Every L2 is covered by a case, every case covers a real requirement, the declared method is represented, every capability reaches a case. |
| Safety | V020–V022 | Every FMEA margin is strictly positive, every failure mode cites verified mitigations, severity ≥ 9 modes have more than one detection mechanism. |
| Roadmap | V030–V032 | Every L2 is scoped exactly once, every case is in a phase and no phase verifies a later-scoped requirement, dependencies are acyclic and consecutive gates are identical. |

The full 18-rule catalogue is in `src/dossier/validate.py` (`RULE_CATALOG`) and
is printed by `dossier validate` as `18 rules enforced`.

### Source modules

| Module | Responsibility |
| --- | --- |
| `src/dossier/model.py` | Stdlib dataclasses and the `Model` lookup/decomposition helpers. |
| `src/dossier/loader.py` | YAML-to-dataclass loader with unknown-field rejection. |
| `src/dossier/validate.py` | Schema rules V001–V008 and the aggregated 18-rule entry point. |
| `src/dossier/trace.py` | Forward/backward trace, coverage metrics, V010–V013. |
| `src/dossier/safety.py` | RPN, timing margins, V020–V022, FMEA document. |
| `src/dossier/roadmap.py` | Phase scoping, burndown, risk register, V030–V032. |
| `src/dossier/requirements.py` | Decomposition document and interface control table. |
| `src/dossier/build.py` | One-command build and stale-document gate. |
| `src/dossier/linkcheck.py` | Relative-link and model-ID reference checker. |
| `src/dossier/regions.py` | `<!-- GENERATED:name -->` region replacement. |
| `src/dossier/summary.py` | Consolidated `metrics.json` shared by `trace` and `build`. |
| `src/dossier/cli.py` | argparse CLI exposed as `python -m dossier.cli` and `dossier`. |

## 3. How to run

Python 3.11 or newer, standard library plus PyYAML and pytest.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Then:

```bash
make dossier   # validate + regenerate every artifact and GENERATED region
make check     # all strict gates + stale-doc gate + linkcheck + pytest
pytest -q      # test suite only
```

`make dossier` runs:

```text
Built 5 artifacts:
  - docs/generated/requirements.md
  - docs/generated/traceability.md
  - docs/generated/fmea.md
  - docs/generated/roadmap.md
  - docs/generated/metrics.json
```

### CLI subcommands

```bash
python -m dossier.cli validate --model model/
python -m dossier.cli requirements --model model/ --out docs/generated --docs docs
python -m dossier.cli trace --model model/ --out docs/generated --docs docs --strict
python -m dossier.cli fmea --model model/ --out docs/generated --strict
python -m dossier.cli roadmap --model model/ --out docs/generated --strict
python -m dossier.cli build --model model/ --out docs/generated --docs docs
python -m dossier.cli build --model model/ --out docs/generated --docs docs --check
python -m dossier.cli linkcheck --model model/
```

Real console output from this build:

```text
$ python -m dossier.cli validate --model model/
SEVERITY RULE  OBJECT    MESSAGE
-------- ----- --------  ------------------------------------------------------------
WARNING  V022  FM-016    severity 9 mode has a single detection mechanism: 'Mode freshness counter'
WARNING  V022  FM-022    severity 10 mode has a single detection mechanism: 'Speed interlock'

Validation summary: 0 errors, 2 warnings, 18 rules enforced over 60 requirements.
```

```text
$ python -m dossier.cli requirements --model model/ --out docs/generated --docs docs
Wrote docs/generated/requirements.md (capabilities: 4, L1: 12, L2: 48)
Refreshed GENERATED:interfaces region in docs/01-context.md
```

```text
$ python -m dossier.cli trace --model model/ --out docs/generated --docs docs --strict
Traceability: 48/48 L2 requirements covered (100.00%), 38 cases, 0 orphan(s), 7 redundantly verified.
Wrote docs/generated/traceability.md and docs/generated/metrics.json
```

```text
$ python -m dossier.cli fmea --model model/ --out docs/generated --strict
FMEA: 26 failure modes, top RPN 180, worst-case margin 70 ms (FM-006), mean margin 22341.0 ms, 14 severity>=9 modes.
Timing errors: 0, detection warnings: 2
Wrote docs/generated/fmea.md
```

```text
$ python -m dossier.cli roadmap --model model/ --out docs/generated --strict
Roadmap: 5 phases Q1 2027..Q1 2028, 48/48 L2 requirements scoped exactly once, 13 open risks, top score 20.
Wrote docs/generated/roadmap.md
```

```text
$ python -m dossier.cli build --model model/ --out docs/generated --docs docs --check
Generated documentation is up to date.
```

```text
$ python -m dossier.cli linkcheck --model model/
Linkcheck: 12 Markdown files, 28 links, 1316 ID references, 0 failure(s).
```

## 4. Deliverables

| Artifact | Path | What it answers |
| --- | --- | --- |
| Context, block, sequence and state diagrams | [docs/01-context.md](docs/01-context.md) | Who the MRM-S talks to, how it is decomposed, what the fail-operational sequence looks like, and how recovery works. |
| Requirement decomposition | [docs/generated/requirements.md](docs/generated/requirements.md) | The full CAP → SYS → MRMS tree with fit criteria, rationale, method, discipline, ASIL and interface references. |
| Verification plan | [docs/02-verification-plan.md](docs/02-verification-plan.md) | Why each method was chosen, the environment ladder, and the evidence chain to homologation. |
| Traceability matrix | [docs/generated/traceability.md](docs/generated/traceability.md) | Requirement → case and case → requirement, coverage by discipline and method, redundant verification, gaps. |
| Consolidated metrics | [docs/generated/metrics.json](docs/generated/metrics.json) | Every computed number in the dossier. |
| FMEA and timing budget | [docs/generated/fmea.md](docs/generated/fmea.md) | S/O/D, RPN ranking, timing margins, FM → MRMS → VC chains, detection distribution. |
| Fault tree and safety argument | [docs/03-safety-analysis.md](docs/03-safety-analysis.md) | The top event, its AND/OR decomposition, and why the claim holds. |
| Capability roadmap | [docs/generated/roadmap.md](docs/generated/roadmap.md) | Gantt, phase plan, cumulative burndown, gate consistency, risk register and heatmap. |
| Risk register source | [model/risks.yaml](model/risks.yaml) | 13 open risks with triggers, mitigations and contingencies. |
| Design review | [docs/04-design-review.md](docs/04-design-review.md) | The mixed-audience review argument and the decision options. |
| Slide deck | [slides/deck.md](slides/deck.md) | A 14-slide Marp deck that also reads as plain Markdown. |
| Model source | [model/](model/) | The YAML single source of truth. |
| CI | [.github/workflows/ci.yml](.github/workflows/ci.yml) | The validation, generation, test and linkcheck gates. |

`slides/deck.html` is not committed because the Marp CLI was not available
offline in this build; `slides/deck.md` renders correctly as plain Markdown and
can be exported later with `npx @marp-team/marp-cli slides/deck.md`.

## 5. Results

Every figure below was produced by running the code in this build, not written
by hand. The consolidated source is
[docs/generated/metrics.json](docs/generated/metrics.json).

| Measure | Result |
| --- | ---: |
| Stakeholder capabilities | 4 |
| L1 system requirements | 12 |
| L2 subsystem requirements | 48 |
| Actors | 13 |
| Interfaces | 24 |
| Verification cases | 38 |
| L2 requirement coverage | **100.00%** |
| Requirement-to-case links | 55 |
| Average cases per L2 requirement | 1.15 |
| Redundantly verified requirements | 7 |
| FMEA failure modes | 26 |
| Top RPN | 180 (FM-013) |
| Worst-case timing margin | 70 ms (FM-006) |
| Mean timing margin | 22,340.96 ms |
| Severity ≥ 9 failure modes | 14 |
| Roadmap phases | 5 (Q1 2027 – Q1 2028) |
| Open risks | 13 |
| Top risk score | 20 (RSK-06) |
| Validation rules enforced | 18 |
| Validation result | 0 errors, 2 warnings |
| Tests | 55 passed |
| Test coverage | 91% |
| Markdown files / links / ID references checked | 12 / 28 / 1316, 0 failures |

### Coverage by owner discipline

| Discipline | L2 requirements | Covered | Coverage |
| --- | ---: | ---: | ---: |
| Autonomy | 5 | 5 | 100.00% |
| Homologation | 4 | 4 | 100.00% |
| Operations | 18 | 18 | 100.00% |
| Safety | 12 | 12 | 100.00% |
| Vehicle | 9 | 9 | 100.00% |

### Coverage by declared verification method

| Method | L2 requirements | Covered | Coverage |
| --- | ---: | ---: | ---: |
| analysis | 7 | 7 | 100.00% |
| bench | 13 | 13 | 100.00% |
| hil | 11 | 11 | 100.00% |
| simulation | 12 | 12 | 100.00% |
| vehicle | 5 | 5 | 100.00% |

### Capability burndown

| Quarter | Phase | Scoped cumulative | Scoped % | Verified cumulative | Verified % |
| --- | --- | ---: | ---: | ---: | ---: |
| Q1 2027 | PH-1 | 12 | 25.00% | 9 | 18.75% |
| Q2 2027 | PH-2 | 24 | 50.00% | 17 | 35.42% |
| Q3 2027 | PH-3 | 36 | 75.00% | 34 | 70.83% |
| Q4 2027 | PH-4 | 44 | 91.67% | 44 | 91.67% |
| Q1 2028 | PH-5 | 48 | 100.00% | 48 | 100.00% |

### CI gates

1. `python -m dossier.cli validate --model model/`
2. `python -m dossier.cli trace --model model/ --out docs/generated --docs docs --strict`
3. `python -m dossier.cli fmea --model model/ --out docs/generated --strict`
4. `python -m dossier.cli roadmap --model model/ --out docs/generated --strict`
5. `python -m dossier.cli build --model model/ --out docs/generated --docs docs --check`
6. `python -m pytest --cov=dossier --cov-report=term-missing`
7. `python -m dossier.cli linkcheck --model model/`

The two warnings are the V022 single-detection flags for FM-016 and FM-022.
They are reported rather than suppressed; the design review names the planned
second mechanism for each.

## 6. Limitations and what production would add

- **Evidence artifacts are referenced, not stored.** Each verification case
  names the report or campaign archive that must be filed, but the run logs
  themselves are produced during PH-2 through PH-4. A production version would
  ingest executed test results and bind them to the model tag automatically.
- **Timing margins are budgets, not measurements.** The 70 ms worst case is the
  allocated chain. HIL and closed-course campaigns must confirm it; a measured
  95th percentile above 250 ms invalidates the relevant requirement.
- **No requirements-database round-trip.** The model is YAML. A production
  programme would add DOORS or ReqIF export/import and a controlled change
  workflow, while keeping the YAML model as the reviewable source.
- **One vehicle variant.** There is no variant or configuration management;
  a production package would parameterize the model per vehicle platform and
  per jurisdiction.
- **Qualitative FMEA.** The RPN is a prioritization tool, not a probability.
  A production safety case would add quantitative fault-tree analysis with
  failure rates and exposure data.
- **No fleet evidence tier.** Shadow-mode fleet exposure is planned but not
  part of this baseline. The roadmap keeps it as a contingency for an authority
  position that simulation cannot carry perception rare events alone.

These limitations do not weaken the internal consistency claim: the model,
trace, timing budgets, roadmap and generated dossier are validated and
reproducible. They define the next layer of evidence a production programme
would add.

## License

[MIT](LICENSE)
