<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Dense Plasma Focus Core — VALIDATION
-->

# Validation

Every gate currently active in this repository, with its exact scope,
followed by the evidence record of each implemented capability.

## Local gates

| Gate | Command | Scope |
| --- | --- | --- |
| Lint | `ruff check .` | all Python under `src/`, `tools/`, and `tests/` |
| Format | `ruff format --check .` | same scope |
| Docstrings | `pydoclint src tools fuzz tests benchmarks conftest.py` | every documented parameter agrees with its signature |
| Security rules | `bandit -q -c pyproject.toml -r src tools benchmarks` | every rule except the two that report each use of `subprocess` with a fixed argument vector |
| Import contracts | `lint-imports --no-cache --no-logo` | layers of the package, of its physics, of its observability and of its geometry; no direct import of a CAD back-end or of a neighbouring repository |
| Declared dependencies | `deptry src` | every import is declared and every declared dependency is used |
| Typing | `mypy --strict src tools fuzz tests benchmarks conftest.py` | zero errors, strict mode |
| Second type checker | `basedpyright` | zero errors on the same files |
| Tests + coverage | `pytest -q --cov=src --cov=tools --cov-branch --cov-fail-under=100` | 100 % statement and branch coverage of `src/` and `tools/`, in random order, with warnings as errors; the examples of the docstrings and of `docs/tutorials/` run with them |
| Runtime types | `pytest -q --typeguard-packages=scpn_dense_plasma_focus_core --typeguard-collection-check-strategy=ALL_ITEMS` | every annotation of the package holds in the tests |
| Domain manifest | `python3 tools/validate_reactor_domain.py reactor-domain.json` | schema, the project, configurations and registry release of this repository, capability inventory shape and ceiling rule, safety boundary |
| Studio descriptor | `python3 tools/derive_studio_descriptor.py --check` | committed descriptor byte-identical to a fresh derivation |
| Capability inventory | `python3 tools/generate_capability_inventory.py --check` | committed inventory byte-identical to a fresh generation |
| Public API | `python3 tools/check_api_changes.py` | no removed name, moved, removed or newly required parameter or changed default against `origin/main` (in CI the commit before the change) unless a `changed` or `removed` fragment names it |
| Licensing | `reuse lint` | REUSE 3.x compliance of the full tree |
| Workflow lint | `actionlint` | all files under `.github/workflows/` |
| Workflow modularity | `python3 tools/audit_workflows.py` | distributed workflow inventory: single ownership per job, coordinator/gate contract, action pinning, size ceilings |
| Dependency-audit binding | `python3 tools/check_dependency_audits.py` | tracked lock inventory, exact audit and install commands, unconditional required execution |
| Installed wheel (CI only) | `python -I tools/installed_package_check.py --mode base\|cad --checkout <checkout>` in clean environments holding the built wheel with the kernel library (base) or with the CAD extra (cad) | package imported from site-packages, `py.typed` shipped, metadata version and kernel requirement, configuration and geometry round trip, deterministic level-0 record (anchor row) and device model; base must raise `CadUnavailableError` for a CAD request, cad must build a STEP model |
| Documentation | `python3 tools/preflight.py --only docs` | UTF-8 readability and local-link integrity of every Markdown file, including angle-bracket destinations with spaces |
| Documentation site | `mkdocs build --strict --clean` | every page of `docs/` builds without a warning |
| Site links | `lychee --offline --include-fragments` | every internal link and anchor of the built site |
| Change fragments | `towncrier build --draft --version check` | every fragment in `changelog.d/` renders |
| Orchestrated | `python3 tools/preflight.py` | fail-closed run of all gates above |

`make accessibility` checks every built page against WCAG 2.2 AA with axe. It
needs Node.js and Chrome and is not part of the preflight; `docs.yml` runs it.

### Dead-code review

`make dead-code` and the static-analysis workflow print the report of vulture
over `src/`, `tools/` and `benchmarks/`. It is read by a person: a finding is
wired, or kept with its reason, and nothing is removed automatically. The
review of 2026-12-27 decided on these findings:

| Finding | Decision |
| --- | --- |
| `DeviceConfiguration.consistency_report`, `DiagnosticPlan.consistency_report` | kept: public methods for the caller (ADR 0002), covered by the tests |
| `DeviceModelCAD.faceted_meshes` | kept: public field with the meshes that the facet evidence is computed from |
| `FrameKind.MACHINE_CARTESIAN`, `SignalRole.AUXILIARY` | kept: values a declared plan may carry, read from a record by value |
| `physics.numerics.EXP_MAX` | kept: exported with `EXP_MIN` as the window of the exponential (ADR 0006) |

### Registry release of the domain manifest

`reactor-domain.json` names one release of the reactor registry of SCPN Phase
Orchestrator (SPO) by version and digest. Which release and which
configurations belong to this repository is fixed by review, as constants in
`tools/validate_reactor_domain.py`. The manifest, the release record and, with
`--map`, the portfolio map have to agree with these constants; none of them
can select another release. The check needs no network, no map and no installed
registry package, and it finds the record beside the tool, whatever folder it
is started from.

The record is `tools/data/spo-registry-release.json`:

| Property | Value |
| --- | --- |
| Release | `1.0.0`, SHA-256 `786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090` over the bytes of the file |
| Content | the canonical registry record: 32 configurations, and four aliases, which are not configuration identifiers |
| Origin | <https://github.com/anulum/scpn-phase-orchestrator>, `src/scpn_phase_orchestrator/reactor_semantics/registry.py` at commit `e43be147c6c6210f10d27e38ffb9f7bb92a44178` |
| Licence | AGPL-3.0-or-later, same owner as this repository; ownership record beside the file |

The file is one line without a final newline, as the registry encodes the
record that it digests; hooks and editors leave its end alone.

| Finding | Meaning |
| --- | --- |
| `registry record:` | the record is absent, unreadable or has other bytes |
| `spo_registry: unrecognised pair` | version and digest together are no published release |
| `spo_registry: wrong receiver` | a published release that this repository does not use |
| `spo_registry.source_path:` | not the path of the registry in its repository |
| `project:`, `configurations:` | another project, or not exactly the assigned configurations in order; a name that the release does not contain is reported as well |
| `map:` | the portfolio map is absent, malformed or disagrees with the constants |

A new release is taken over in one reviewed change, after the owners of the
registry and of the portfolio map have agreed to it:

1. With the registry package importable, write the record from its public
   lookup:

   ```python
   import hashlib
   import json
   from pathlib import Path

   from scpn_phase_orchestrator.reactor_semantics import (
       resolve_reactor_registry_release,
   )

   version = "1.0.0"
   digest = "786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090"
   release = resolve_reactor_registry_release(version, digest)
   record = json.dumps(
       release.to_record(),
       ensure_ascii=False,
       allow_nan=False,
       sort_keys=True,
       separators=(",", ":"),
   ).encode("utf-8")
   assert hashlib.sha256(record).hexdigest() == digest
   Path("tools/data/spo-registry-release.json").write_bytes(record)
   ```

2. Change the constants of the validator, the values in
   `tests/test_registry_release.py` and the pair in `reactor-domain.json`.
3. Renew what carries the digest of the manifest: the Studio descriptor and
   the capability inventory with `--write`, and the recorded plan envelopes.
4. Change every other place that names the release. `git grep` with the old
   digest finds them in the code, its tests and examples and the documents,
   this table included.

## Workflow gates

The workflows run on GitHub with every push to `main` and with every pull
request; the audits and the dependency canary also run on a schedule.

The hosted surface is modular: `ci.yml` is a coordinator that carries
only trigger policy, three reusable-workflow calls, and one stable
fail-closed `gate` job aggregating every category (failure,
cancellation, and unexpected skips all fail the gate). Every job is
declared and owned exactly once in the versioned inventory
`.github/workflow-inventory.json`, which the workflow-modularity guard
verifies locally and in hosted CI.

| Workflow | Purpose |
| --- | --- |
| `ci.yml` | coordinator and stable required gate |
| `reusable-static-policy.yml` | lint, format, typing, domain policy, workflow guard |
| `reusable-tests.yml` | tests with complete statement and branch coverage |
| `reusable-package.yml` | wheel build and installed-wheel checks in clean base and CAD environments |
| `rust.yml` | native crate: advisories, licences, unused dependencies, every feature set and the tests on the oldest supported Rust, public interface, complete line and function coverage, Miri, cargo-careful, address sanitizer, the Kani proofs and mutation tests |
| `compatibility.yml` | tests on Linux ARM64 with native parity, on CPython 3.14 without the interpreter lock and on the coming CPython |
| `canary.yml` | weekly tests with the dependencies resolved to their lowest and newest versions |
| `mutation.yml` | every changed operation, limit and message of the level-0 physics makes a test fail |
| `fuzz.yml` | changed documents fed to the four public parsers for a minute, and for half an hour every week |
| `pre-commit.yml` | exact pre-commit parity |
| `codeql.yml` | Python code scanning |
| `reusable-security-audit.yml` | blocking dependency, secret, licence and workflow audits |
| `security-audit.yml` | weekly and manual invocation of the shared security category |
| `docs.yml` | documentation site, links, accessibility and change fragments, no deployment |
| `sbom.yml` | reproducible dependency inventory, no release |
| `scorecard.yml` | read-only supply-chain analysis |
| `dependency-review.yml` | dependency changes of pull requests |

The documentation gate checks both relative and absolute local destinations.
Angle delimiters are removed before URI recognition and file resolution;
missing files still fail the gate. Dedicated tests exercise the real command
interface with existing and missing destinations, spaces and fragments.
This is an inline-link check, not a complete CommonMark parser.

## Device configuration model

Evidence record of the `device_configuration_model` capability
(`computational_prototype`; design record: `docs/adr/0002-device-configuration-model.md`).

What is exercised, all under the 100 % statement-and-branch coverage gate:

- Validated frozen parameter objects (`ElectrodeSet`, `BankAndFill`,
  `DeviceConfiguration`) rejecting non-finite values, non-positive
  extents, and an anode at or beyond the cathode radius (the hard
  coaxial-gun invariant of the Mather/Filippov family) — every rejection
  branch is tested.
- The Lee-Serban drive parameter `S = I_peak / (a sqrt(p))` (named
  after Lee & Serban, IEEE Trans. Plasma Sci. 24 (1996) 1101, not on
  file; printed as the speed or drive factor in the filed Lee, ICTP
  2168-10 (2012), PDF p. 5, with 82 to 100 for three deuterium machines)
  as a derived quantity, with an advisory finding outside the declared
  deuterium window `[66, 108]` kA cm^-1 Torr^-1/2 (not applied to other
  fill gases), reported and never clamped.
- Canonical serialisation (sorted keys, NaN/infinity rejected on both
  emit and parse), SHA-256 digest identity, and a strict round-trip
  parser that refuses unknown fields.
- A data-only pin equality check binding the model to the SPO reactor
  registry version and digest declared in `reactor-domain.json`.

Bounded claims — what is NOT claimed:

- No parameter set describes, approximates, or validates any real
  machine; every exercised parameter set is a synthetic test fixture.
- The estimates are advisory regime checks, not pinch-dynamics or yield
  results; no benchmark, dataset, solver, controller, or experimental
  correlation exists in this repository.

## Level-0 device physics

Evidence record of the `level0_device_physics` capability
(`computational_prototype`; design record: `docs/adr/0005-level0-device-physics.md`).
Sources: S. Lee, "Plasma Focus Radiative Model: Review of the Lee Model
Code", J. Fusion Energ. 33 (2014) 319–335; S. H. Saw and S. Lee,
"Investigation of Intense Fusion Pulses", in IAEA-TECDOC-1829 (2017)
pp. 84–86 (Table 1 on p. 87: twelve machines fitted with the code); S. Lee, "The
Plasma Focus: Scaling Properties to Scaling Laws", ICTP 2168-10 (2012).

What is exercised, all under the 100 % statement-and-branch coverage gate
(`src/scpn_dense_plasma_focus_core/physics/`):

- **Bank normalisation and fill state** (`bank.py`; Lee eqs. 4–6, 9, 43):
  `E0`, `t0`, `Z0`, `I0`, the quarter period, `delta`, `ln c`, `La`,
  `beta`, and the ideal-gas fill. Anchors: the `E0` and `trise` columns of
  Table 1 for PF1000, NX3, INTI and PF400J within 2.5 % and 2 % (the
  table's own rounding; the sub-kilojoule row prints one significant
  digit).
- **Axial characteristics** (`axial.py`; eqs. 5–7, eq. 1 at rest): the
  transit time, `alpha`, the characteristic speed and the terminal snowplow
  speed at a declared current. Anchor: the terminal speed at the peak
  current against the `peak va` column of the four rows within 15 %; it
  overestimates every row by 7–14 % and the tests assert that sign, so the
  deviation is evidence, not noise. Both direct public implementations
  reject equal/reversed electrodes and require the exact bank-derived
  logarithm. Finite-input overflow/underflow, every invalid scalar and
  composed-record propagation are exercised through the actual Python,
  Rust and PyO3 entry points; representable adjacent radii remain accepted.
  See the [input/native contract](docs/LEVEL0_PHYSICS_CONTRACT.md).
- **Radial characteristics, slug relations, rule-of-thumb geometry**
  (`radial.py`; eqs. 14, 15, 24–28, 32, 34; ICTP Tables 2–3): closed forms
  against their definitions to `1e-14`; the eq. (28) ratio at `c = 3.4`
  reproduces the printed "typically 2.5" (2.40, 5 %); the tabulated
  `rmin/a` of NX3 and PF400J and `zmax/a` of NX3 fall inside the ICTP
  Table 2 spread; sign and scaling identities of the slug relations;
  `gamma <= 1` and a negative effective charge are refused.
- **Pinch-phase closed forms** (`pinch.py`; eqs. 39–48): density, Bennett
  temperature, Spitzer resistance, Joule, bremsstrahlung, line and
  surface-emission terms against their definitions; both self-absorption
  branches (dense columns with `A` below `1/e` and exactly zero and the
  surface term; a neon pinch at 210 eV and a tenuous column with `A > 1/e` and
  the scaled volumetric term); the volumetric and the surface power of a neon column
  within 6 % of each other where `A` falls to `1/e`, the smooth transition
  for which the source chose the constant of eq. 48; `A` monotone in density;
  `T ∝ I^2`. No printed anchor: the
  tabulated `Tpinch` and `ni` are outputs of the integrated code and are
  not reproduced by eqs. (41) and (43) at the tabulated inputs (factors of
  about 3 and 5 in a hand check), which the record states.
- **Fast-ion-beam chain** (`beam.py`; TECDOC eqs. 5–6, items (a)–(j); item
  (k), the fast-plasma-stream energy, is not computed):
  flux, beam speed, energy flux, power flow, ion current, fluence, energy
  fluence, ions, beam energy and damage factor against the PF1000, NX3 and
  INTI columns within 3 % and the PF400J column within 12 % (its two-digit
  pinch radius enters as `rp^-2`); `J_b ∝ I^2 / sqrt(M Z_eff)`.
- **Neutron estimates** (`neutron.py`; Lee eq. 50, TECDOC eqs. 1–2): the
  beam-target closed form with the declared cross-section; the source's
  own identity between its eq. (1) and eq. (2) reproduced to 1 % (the two
  printed constants differ by 0.5 %); the empirical scaling law reproduces
  its stated calibration point (`7e9` at 0.5 MA) within 10 % and is refused
  outside 0.1–1 MA (the record reports it as not applicable instead).
- **Numerics substrate** (`numerics.py`; ADR 0006): the natural logarithm,
  the exponential and the real power are the pinned shared kernel library's
  (`scpn-reactor-kernels`, kernel `numerics_transcendental`; commit and
  inventory digest in `reactor-domain.json`, `kernel_library`); tests prove
  each wrapper returns the library value bit for bit and re-raises the
  library's domain refusal as `NumericsError`; the library's accuracy
  evidence (logarithm and exponential within `1e-15` relative of the
  platform `math` module, power within `1e-13`) is the library's own. The
  manifest block is validated field by field and a contract test proves
  the manifest, the `pyproject.toml` dependency, the installed library
  version, `rust/Cargo.toml`, `rust/Cargo.lock` and the CI install steps
  name one commit.
- A composed `Level0PhysicsRecord` (`scpn.dense-plasma-focus-level0-physics.v1`
  `1.0.0`) with canonical bytes, SHA-256 digest and fixed non-claims, built
  from the validated configuration, explicit `ModelInputs` and a declared
  `PinchState`; every input rejects non-positive and non-finite values;
  three consistency checks (circuit energy within 5 % of the declared bank
  energy, pinch current not above the peak current, pinch radius inside
  the anode) refuse inconsistent declarations. The configuration's drive
  parameter reproduces the `SF` column for PF1000 and NX3 within 1 %; the
  INTI row is excluded because its printed `SF` does not follow from its
  own printed inputs.
- **Native parity**: the Rust crate in `rust/` mirrors every kernel with
  identical operation order; `tests/test_physics_native_parity.py`
  compares float64 bit patterns of every field of every model on the four
  anchor rows and on both self-absorption branches, plus the refusal paths.
- **Reference values**: `tools/make_physics_reference.py` evaluates the
  equations a second time with sixty decimal digits and imports nothing of
  the package. `tests/test_physics_reference.py` and
  `rust/tests/physics_reference.rs` read the same table and allow
  thirty-two units in the last place. Within rounding of the transition at
  `A = 1/e` the code and the exact equations can take different line
  terms, which differ by about 6 % there for neon, so the table holds no
  row on the transition. Mutation tests change every operation of the
  Python formulas; `mutation.yml` fails when a change passes the tests.
  Changes that behave like the original are listed with their reason in
  [`tests/equivalent_mutants.txt`](tests/equivalent_mutants.txt).
- **Benchmark**: `benchmarks/level0_physics.py` per the ecosystem
  benchmark standard; results in `docs/benchmarks.md` and the committed
  local artefact `benchmarks/results/level0_physics.local.json`.

Bounded claims — what is NOT claimed:

- Every number is a closed-form evaluation of published relations on a
  synthetic configuration and a declared pinch state; no phase of the Lee
  model is integrated, no shot is simulated, no current waveform is fitted.
- The anchors reproduce numbers printed in the sources, which are
  themselves outputs of the source's fitted code; they are not correlations
  with experimental data.
- No yield, gain, reactivity, confinement or breakeven statement is made;
  the beam-target and scaling-law values are consistency instruments at
  the declared inputs, and the thermonuclear term is not implemented.
- No value describes, approximates or validates any real machine; the
  benchmark measures per-point evaluation cost of two implementations of
  the same closed forms.

## Diagnostic and clock semantics

Evidence record of the `diagnostic_clock_semantics` capability
(`computational_prototype`; design record: `docs/adr/0003-diagnostic-clock-semantics.md`).

What is exercised, all under the 100 % statement-and-branch coverage gate:

- Validated frozen declaration objects (`ClockModel`,
  `DiagnosticChannelPlan`, `DeferredCandidate`, `DiagnosticPlan`)
  rejecting catalogue misalignment: inapplicable candidates,
  inadmissible carriers, evidence-vocabulary mismatches, incompatible
  clock kinds, Nyquist violations, unresolvable event-timing bounds,
  and incomplete candidate coverage — every rejection branch is tested.
- A data-only pin (`ObservabilityBinding`) to the SPO
  observability-profile catalogue release `1.0.0`
  (`d70c0de696534e5a77066ef8420cf7ca17bc4d7321984b0ac83523dbc1dce609`),
  bound in turn to reactor registry `1.0.0`; a plan pinned to any other
  release is rejected.
- A reference plan mirroring canonical practice with synthetic
  declarations: discharge event train, neck-mode probe array, synthetic oscillator, each bound to its clock domain.
- Advisory band and timing checks against declared synthetic design
  bounds: an m=0 necking band of 1–1000 MHz, a 10 ns event-timing bound
  and a ~100 µs discharge-duration bound. They were earlier credited to Lee
  and Serban (1996), which is not on file; the filed Lee sources print
  related scales (pinch durations of 8–14 ns per cm of anode radius) but not
  these bounds, so the attribution was removed (2026-10-31). Findings are
  reported, never clamped.
- Canonical serialisation (sorted keys, NaN/infinity rejected on both
  emit and parse), SHA-256 digest identity, and a strict round-trip
  parser that refuses unknown fields.

Bounded claims — what is NOT claimed:

- No channel describes a real diagnostic, measurement, or facility;
  every plan is a synthetic declaration of HOW evidence slots would be
  bound, marked `synthetic=True` by hard invariant.
- No SPO semantic-profile ingress is declared; the profile registry
  `ingress_state` for this device family remains `not_declared`, and
  no adapter, producer, or handoff exists in this repository.

### Portable plan envelope

The `diagnostic_clock_semantics` capability additionally exercises a
producer-owned portable envelope
(`src/scpn_dense_plasma_focus_core/plan_envelope.py`,
`scpn.reactor-diagnostic-plan-envelope.v1` version `1.0.0`): one
canonically serialised object carrying the exact project identity and
owned configurations, the capability and its maturity, the
synthetic/review-only/non-actuating statements, both SPO registry pins,
the SHA-256 digest of the inner canonical plan, the producer revision,
and fixed no-observation/no-control non-claims. The committed immutable
fixture (`tests/data/plan_envelope_fixture.json`, byte hash pinned in
the tests) is verified together with positive, tamper, wrong-project,
wrong-configuration, registry-drift, duplicate-member, and non-finite
rejection paths, all under the 100 % coverage gate. The envelope claims
nothing beyond the enveloped synthetic declaration.

### Typed frames, clock relations, and acquisition geometry

The deepened model adds typed reference frames (per-repository allowed
`FrameKind` subset; every noncyclic `coordinate_frame` binding must
reference a declared frame), clock synchronisation relations
(synthetic offset/uncertainty BOUNDS between declared non-simulation
clocks with an explicit method statement — no correlation evidence is
claimed and no clock is mapped to physical wall time), and per-channel
acquisition windows and element counts with device-cited advisory
scales. Both decoders are hardened per the SPO intake architecture:
recursive exact-key refusal in every nested entry, duplicate-member
refusal, and byte-canonical refusal (a document that is not exactly
canonical bytes is rejected). The envelope is `1.1.0`, adding
`manifest_sha256` — the SHA-256 of the committed canonical
`reactor-domain.json` — verified in tests against the committed file.
All declarations remain synthetic; nothing here observes or controls
anything.

### Signal inventories, frame transformations, and clock topology

The depth slice (envelope `1.2.0`; a `1.1.0` document is refused by the
`1.2.0` codec and vice versa — no defaults, no cross-version coercion;
`1.1.0` remains historical custody at the consumer) adds three typed
declaration surfaces, every branch under the 100 % statement-and-branch
gate:

- A per-channel **signal inventory** (`SignalDeclaration`: identifier,
  quantity, unit, role, description). Hard rules: non-empty, unique and
  sorted; exactly one `carrier`; a `timing_marker` in `"s"` exactly for
  event-relative channels and forbidden otherwise; numerical-only
  channels declare a single `phase`/`rad` carrier. Quantity and unit are
  declared tokens — no SI or UCUM validation is performed or claimed —
  and no declaration creates or overrides a candidate, carrier,
  observation, or phase: the candidate profile stays authoritative. An
  advisory flags a multi-element cyclic array without an amplitude
  signal.
- **Frame transformations** (`FrameTransformation`): the frame kinds this
  repository may declare admit no transformation pair, so the
  transformation tuple must be empty and a second frame — which could
  never be connected — is refused. The model, its admissibility table
  and its declaration-only semantics (`evidence_claimed` always `False`)
  are shared with the portfolio.
- A **clock topology** (`ClockDomain`, `ClockTopology`): every physical
  clock in exactly one domain, the simulation clock in none; a domain
  holding a facility clock is rooted there, otherwise at its shot-event
  epoch; every non-root member declares a relation to its root; every
  non-reference root declares a relation to the reference root (star);
  relations must not form a cycle. The reference plan declares one
  domain (`clk_facility` root, `clk_shot` member); multi-domain rules
  are exercised by test-constructed plans. Scopes are declarations;
  `mapping_state` stays `unmapped`.

## Device 3D model

Evidence record of the `device_3d_model` capability
(`computational_prototype`; design records `docs/adr/0007-device-3d-model.md`,
which amends `docs/adr/0006-shared-numerics-kernels.md`, and
`docs/adr/0008-cathode-as-the-rod-cage.md`, which supersedes its cathode
decision; consumer contract: `docs/DEVICE_3D_MODEL_CONTRACT.md`).

The unit circle, the tessellation primitives, the closed-mesh contract and
the STL/GLB serialisers are consumed from the shared kernel library
`scpn-reactor-kernels` at the commit this repository already pinned for the
numerics kernel; their evidence (polynomial accuracy against `libm`, exact
polygon-prism identities, quadratic convergence, closure and orientation,
export layouts, native parity) is the library's, at its
`VALIDATION.md#geometry-kernels`. What this repository exercises, all under
the coverage gate (`src/scpn_dense_plasma_focus_core/geometry/`):

- **Device geometry** (`DeviceGeometry`): nine SI parameters of the
  mechanical envelope (insulator-sleeve length and wall, cathode rod radius
  and cathode length, chamber bore, wall and length, back-wall and end-wall
  thickness) plus the integer rod count, with fail-closed positivity, the
  rule that at least three rods are declared, the axial rule that the
  cathode fits the chamber length, canonical bytes, a SHA-256 digest and a
  strict parser refusing unknown fields, non-finite literals and a
  non-integer rod count; every rejection branch is tested. The anode radius, the cathode radius and the anode length stay in
  the configuration's `ElectrodeSet`. The layout is the qualitative
  Mather-type arrangement of the documents already on file for the level-0
  models (IAEA-TECDOC-1829; S. Lee, J. Fusion Energ. 33 (2014) 319). The
  reference fixtures are synthetic; one anchor fixture carries the
  dimensions IAEA-TECDOC-1829 p. 231 prints for the NX3 assembly A20Z160
  (anode radius 20 mm and length 160 mm, twelve rods of 12 mm diameter on a
  circle of radius 51 mm, insulator-sleeve length 30 mm) and a test proves
  the model reproduces every one of them. Reproducing a printed dimension is
  an anchor, never a claim about that machine.
- **Kernel library pin**: the manifest block `kernel_library` lists the four
  geometry kernels, the placement kernel and the numerics kernel at one
  commit and inventory digest; the contract test proves the manifest, the
  `pyproject.toml` dependency, the Rust crate revision, the lock file, the
  installed library version and the CI install steps name one commit.
- **Device model** (`DeviceModel3D`, `scpn.dense-plasma-focus-3d-model.v1`
  `1.0.0`): `6 + N` bodies in the fixed order of `body_names(N)` with
  declared roles and materials; every cathode rod is a cylinder whose centre
  lies on the cathode circle to `1e-12`, whose axial extent is the cathode
  length and whose neighbours are further apart than twice its radius;
  refusal of a rod that reaches the insulator sleeve and of a rod set that
  would intersect; the sleeve starts at the anode surface, stays inside the
  cathode radius and ends before the anode does; the rod cage fits the
  chamber bore;
  the back wall and the end wall cap the chamber at both ends; the pinch
  column stands exactly where the anode ends and stays inside the chamber;
  every body volume converges on its analytic cylinder or tube; refusal of a
  sleeve that reaches the cathode, a cathode wider than the chamber bore, a
  sleeve longer than the anode, an anode longer than the chamber, a column
  not inside the anode radius, a column leaving the chamber, and non-finite
  or non-positive column dimensions; the fixed body inventory; determinism;
  canonical bytes with one pinned reference digest (segments = 8).
- **Exports**: the device-side provenance record (`glb_extras`: schema, both
  source digests, model digest, pinch radius and length, rod count, segment
  count, units, non-claims) is exactly what the library's GLB carries as document
  `extras`; the bytes are proven identical to the library serialisers called
  directly; the binary STL and glTF 2.0 binary layouts are read back with
  minimal specification-level readers; determinism; the file writers.
- **Native parity**: `tests/test_geometry_native_parity.py` builds every
  device body, rods included, on the library's Python floor and compares float64 bit
  patterns of every vertex coordinate, the face index streams, the signed
  volume and the surface area against the library's native module
  (`scpn_reactor_kernels_native`); the consumer inherits the library's parity
  rather than re-proving the kernels. The crate in `rust/` carries physics
  only and is unchanged by this capability.
- **Benchmark**: `benchmarks/device_model_3d.py` per the ecosystem benchmark
  standard, measuring the library's Python floor (through the validated
  device build) against the library's native kernels; results in
  `docs/benchmarks.md` and the committed local artefact
  `benchmarks/results/device_model_3d.local.json`.

Bounded claims — what is NOT claimed:

- The bodies are analytic surfaces of a declared design: no B-rep solid, no
  compression boundary, no engineering model. The plasma body is the declared
  pinch column of the level-0 models standing on the anode tip, not a
  computed compression boundary, and it is drawn at one instant, not swept
  through the phases the model integrates.
- The rods are straight cylinders: their mounting into the back-wall plate,
  any taper or chamfer, and the insulator end fittings are not modelled, and
  neither are gas ports, diagnostic windows, the collector plate or supports.
- No material property, load, field, thermal or neutronic quantity is
  carried; the material tokens are declarations only.
- The tessellation is exact only as an inscribed polygonal prism: every
  volume and area is below the analytic value by the declared deficit, and
  that deficit is measured, not assumed.
- No value describes, approximates or validates any real machine; the
  benchmark measures tessellation cost of two implementations of the same
  kernels, not physics.
- Maturity stays `computational_prototype`.

## Device CAD model

Evidence record of the `device_cad_model` capability
(`computational_prototype`; design record: `docs/adr/0009-device-cad-model.md`;
the STEP surface of the consumer contract `docs/DEVICE_3D_MODEL_CONTRACT.md`).

The B-rep, placement, STEP, faceting and body-evidence kernels are the
shared library's `cad` group (`scpn-reactor-kernels` pinned in the
manifest `kernel_library` block, in the crate, and reachable through this
package's own optional `cad` extra, which names the same commit); their evidence is the library's, at its
`VALIDATION.md#cad-kernels`. What this repository exercises
(`src/scpn_dense_plasma_focus_core/geometry/cad.py`,
`tests/test_geometry_cad.py`):

- **Same design, same bodies**: the eighteen B-rep bodies of the reference
  design (anode, insulator sleeve, twelve cathode rods, chamber wall, two
  closing walls, pinch column) are built at the names, roles, material
  tokens and extents of the tier-G1 model, proven by an inventory
  comparison against `build_device_model`.
- **The cathode is a cage at this tier too**: one solid per rod, named in
  ring order, each centred on the configuration's cathode circle at the
  centre the tier-G1 model uses (agreement to `1e-12`), each of the
  declared rod radius and spanning the declared cathode length. The
  centres are the library's, so the two tiers cannot drift apart.
- **B-rep measures against the analytic closed forms**: every body's
  OpenCASCADE volume and surface area agree with the analytic cylinder or
  tube forms within the library's measure tolerance `1e-9` relative
  (measured `0` to `1.2e-15` for volume and `0` to `1.5e-16` for area),
  fail-closed by construction of the record. The closed forms are
  evaluated on the fixture values in the library's operation order, not
  written as decimal literals.
- **Faceting evidence**: every body faceted at the declared deflections
  (linear `1e-4 m`, angular `0.1 rad`) validates as a closed,
  outward-oriented mesh of the tier-G1 contract; the faceted volume
  deficit stays within the declared bound `2 d / r` (measured `3.5e-5` to
  `2.6e-4` against bounds `1.3e-3` to `3.3e-2`), and the faceted volume
  agrees with the tier-G1 reference mesh at the declared eight segments
  within the exact polygon-deficit bound `0.09968` (measured `9.942e-2` to
  `9.965e-2`).
- **Anchor**: the anode radius and length, the cathode circle radius, the
  rod radius and count, and the insulator-sleeve length that
  IAEA-TECDOC-1829 prints for the NX3 assembly A20Z160 all appear in the
  built solids, proven from the assembly manifest's bounding boxes. A
  dimension reproduced from a published arrangement is an anchor, not a
  claim about that machine, and the fields the source does not print are
  declared as declared in the fixture.
- **Refusals**: the tier-G1 invariants are enforced on the same path,
  before any solid is built — a rod set whose members would intersect, a
  pinch column outside the anode radius, an invalid segment count and an
  invalid deflection are all refused; a foreign body inventory, a foreign
  manifest schema, a wrong body count and a malformed STEP digest are
  refused by the record.
- **STEP export**: the written file is exactly the byte string whose
  SHA-256 the record carries as `step_sha256`; two builds of the same
  design are byte-identical in the pinned back-end environment; a
  re-import in a separate reader process reproduces every body volume
  within `1e-9`. The provenance extras carry the rod count and the ring
  separation, so a reader of the file can see the cage the assembly is.
- **Record**: `scpn.dense-plasma-focus-cad-model.v1` `1.0.0` with
  canonical bytes, SHA-256 digest and fixed non-claims; one pinned
  reference digest in the reference back-end environment (cadquery 2.8.0,
  OCP 7.9.3.1) as an immutability fixture.
- **Benchmark**: `benchmarks/device_model_cad.py` per the ecosystem
  benchmark standard (build, export, facet and full record build);
  results in `docs/benchmarks.md` and the committed local artefact
  `benchmarks/results/device_model_cad.local.json`.

Bounded claims — what is NOT claimed:

- The bodies are exact analytic solids of a declared design built by a
  pinned third-party kernel: not an engineering model, no compression
  boundary, no manufacturing drawing; the plasma body is the declared
  pinch column of the level-0 models, and the rods are straight cylinders
  whose mounting hardware is not modelled.
- Determinism of the STEP bytes is claimed within the pinned back-end
  environment only; identity across OpenCASCADE or gmsh versions is not
  claimed, and a back-end bump re-pins the record digest as a governed
  data change.
- No value describes, approximates or validates any real machine; the
  anchor fixture reproduces printed dimensions and claims nothing beyond
  that. The benchmark measures build, export and faceting cost, not
  physics.
- Maturity stays `computational_prototype`.

## Blocking dependency audits

Every push and pull request runs the reusable security audit through the CI
coordinator. Its required aggregate gate depends on the security category
and fails on every non-success result. The weekly/manual security workflow
calls the same implementation. Python requirements and the committed Rust
lock are audited without advisory filters or failure suppression. Python audit
uses `pip-audit --strict` so incomplete dependency collection fails the audit.
Rust audit tooling is pinned to cargo-audit 0.23.0 on Rust 1.98.0.

`python tools/check_dependency_audits.py` verifies the tracked lock inventory,
exact audit/install commands, unconditional execution and the complete
aggregate job, step, result binding and Bash script. Both policy guards share
the required-job contract and refuse overrides or extra steps. The script
accepts only the four successful category results and rejects missing,
failed, cancelled or skipped results. The same policy runs in static CI,
pre-commit, `make validate` and the preflight plan; the local hooks also check edits to the shared contract owner.
Dedicated tests exercise both real CLIs and the actual Bash block with the
maintained workflow tree and known invalid copies.
A missing advisory database or failed audit cannot produce a successful gate.
