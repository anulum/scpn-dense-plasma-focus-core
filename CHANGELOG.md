<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Dense Plasma Focus Core — CHANGELOG
-->

# Changelog

Each release adds its notes below this paragraph. The older entries were written
by hand.

<!-- towncrier release notes start -->

## [Unreleased]

### Added

- `SECURITY-INSIGHTS.yml`, an OpenSSF Security Insights 2.2.0 document of the
  reporting route, the owner, the licence, the linked policies, the security
  tools the workflows run and the release distribution points, and
  `MAINTAINERS.md` with the bus factor (one).
  `tests/test_security_insights.py` binds every fact the document states to
  the repository, and the surface table enrols the new file.
- Supply-chain and CI hardening: every workflow job starts with the pinned
  egress-hardening step; the security audit scans every requirements lock
  with osv-scanner and runs the repository's own Semgrep rules
  (`.semgrep.yml`) in a digest-pinned container without network; pull
  requests get a dependency review. `tests/test_ci_hardening.py` keeps the
  arrangement in place.
- Lint hooks for YAML (yamllint), Markdown (markdownlint-cli2) and TOML
  (taplo), and a conventional-commit form check at commit-msg beside the
  trailer check.
- The workflow audit expects the hardening step first in the required gate; the dependency-audit test finds the fail-closed step by name; five YAML lines over 160 characters are split without changing what runs.
- The Zenodo archive of release 0.1.0 in the README and the citation file:
  a DOI badge for the concept DOI `10.5281/zenodo.24909713`, a citation paragraph naming
  the concept and version DOIs, and both DOIs in `CITATION.cff` (`doi` holds
  the concept DOI, as in the group's other cores).
- The OpenSSF Scorecard badge, now that the Scorecard workflow publishes its
  result.

### Changed

- The brand marks are those of the owner's 2026-12-08 brand kit: their
  metadata is the shared house set (title, author, description, copyright
  and licence, and the kit's name) instead of the editing tool's entries;
  the image data is unchanged, and every digest pin follows the new bytes.
- The XMP sidecar of the README artwork (`docs/assets/repo_header.xmp`)
  drops one subject entry and the source digests of the private master
  illustration and emblem; it keeps the title, the description, the
  remaining subjects, the image digest, the type and the format.
- The generated header figures (`docs/assets/repo_header_*.png`) carry the
  house metadata set (title, author, description, copyright and licence, and
  a comment naming the collection and the repository) instead of the
  plotting library's name; the pixel data and every other chunk are
  unchanged. `docs/assets/generate_header.py` writes the same set and drops
  that name.
- The metadata of `docs/assets/repo_header.png` is the house set (title,
  author, description, copyright and licence, and a comment naming the
  collection and the repository) instead of the tool and provenance text it
  carried; the pixel data and every other chunk are unchanged.
- `VALIDATION.md` again shows the installed-wheel check's `--mode base|cad`
  argument exactly: the Markdown lint pass had widened it to `base | cad` while
  escaping the pipe for the table.
- Markdown and TOML files follow the new linters: table separator rows carry
  spaces; e-mail addresses are autolinked; the NOTICE title is a heading; pipes
  inside code in table cells are escaped, so those rows render as one cell;
  repeated `Added` and `Changed` lists within a release section are one list (no
  entry changed); TOML comments are aligned (`pyproject.toml`; the data are
  unchanged).

## [0.1.0] - 2026-12-06

### Security

- `configuration_from_bytes` and `geometry_from_bytes` refuse duplicate JSON
  members and any document that is not byte-for-byte the canonical
  serialisation, as the diagnostic-plan and plan-envelope parsers already
  did; a duplicate member was resolved last-wins.
- All four public parsers report JSON nested deeper than the decoder can
  follow as their own error type; a `RecursionError` previously escaped
  them. Property and fuzz tests cover arbitrary bytes, single-byte
  mutations, field substitutions and overflowing number literals.

### Fixed

- `build_device_cad` raises `CadUnavailableError` when the optional CAD
  back-end is missing, as documented; it previously re-raised it as
  `DeviceGeometryError`.

### Added

- Installation and quick-start sections in the README; a test runs the
  example, compares its output with the README text, checks that every
  install command names the tag of the declared version and that the
  hash-locked install builds without build isolation after the build lock.
- `tools/check_commit_trailers.py --audit-range REV_RANGE` checks the
  messages of existing commits read-only with the commit-msg rules; exit `2`
  when the range cannot be read.
- README badge block for the evidence this repository has earned: the CI,
  CodeQL, pre-commit, security-audit and docs workflows on `main`, the
  AGPL-3.0-or-later licence, the commercial licence route and GitHub
  Sponsors, bound by a contract test; unearned services stay forbidden.
- An installed-wheel job in the required CI gate: the wheel is built
  without build isolation from hash-locked `setuptools` and `wheel`
  (`requirements-build.txt`), installed into clean base and CAD environments
  and exercised from outside the checkout by `tools/installed_package_check.py`.
  The aggregate gate now requires four category results, and the build lock
  joins the blocking dependency audit and its policy check.

- Device CAD model (`src/scpn_dense_plasma_focus_core/geometry/cad.py`),
  the fifth implemented capability at `computational_prototype` (ADR
  0009): the same bodies as exact B-rep solids, with the cathode built as
  one solid per rod on the centres the tessellated model uses, so the two
  tiers sit on one circle by construction. The `DeviceModelCAD` record
  (`scpn.dense-plasma-focus-cad-model.v1`) carries both source digests,
  the declared pinch column, the rod count, the declared deflections and
  reference segment count, the back-end versions, the assembly manifest,
  the STEP digest and the per-body evidence; `write_step` writes exactly
  the digested bytes, and the STEP provenance carries the rod count and
  the ring separation so a reader of the file can see the cage. The
  per-body evidence is the shared library's, not this repository's. The
  build runs the tier-G1 build first, so one set of invariants governs
  both tiers — a rod set that would intersect itself is refused before any
  solid exists. The anchor fixture is exercised at this tier too: the
  anode radius and length, the cathode circle radius, the rod radius and
  count and the sleeve length printed for the NX3 assembly A20Z160 are all
  proven to appear in the built solids. The kernel-library pin moves to
  the commit carrying the CAD group, its placement and body-evidence
  kernels and its bounding-box correction, in the manifest, the
  dependency, the crate and the lock; the library's CAD back-end stays
  optional — this package declares its own `cad` extra naming the same
  commit, rather than making a roughly one-gigabyte B-rep kernel a hard
  requirement of a package whose other four capabilities do not need it;
  the CI gains
  a `cad` job that installs the system library the mesher's wheel links
  against before the extra; manifest, descriptor, inventory and envelope
  fixture regenerated; a standard-conformant benchmark with a committed
  local artefact is added.

- Device 3D model (`src/scpn_dense_plasma_focus_core/geometry/`), the fourth
  implemented capability at `computational_prototype` (ADR 0007, which amends
  ADR 0006, and ADR 0008): a validated `DeviceGeometry` of the Mather-type
  mechanical envelope (insulator-sleeve length and wall, cathode rod radius,
  rod count and cathode length, chamber bore, wall and length, back-wall and
  end-wall thickness — the anode radius, cathode radius and anode length stay
  in the configuration), and a `DeviceModel3D` record
  (`scpn.dense-plasma-focus-3d-model.v1`) composing `6 + N` closed,
  outward-oriented triangle bodies: anode, insulator sleeve, the `N` cathode
  rods of the squirrel cage placed on the coaxial circle of the cathode
  radius, chamber wall, back wall, downstream end wall and the declared pinch
  column standing on the anode tip. The layout follows the documents already
  on file for the level-0 models; every dimension is declared, and the
  cathode is built as the rod cage it is — a rod that would reach the
  insulator sleeve and a rod set whose members would intersect are both
  refused. Binary STL and glTF 2.0 binary exports carry the device
  provenance, the rod count included, in the document `extras`. The manifest
  block `kernel_library` gains the geometry kernels and the placement kernel
  and moves to the library commit that carries the latter, the capability and
  the owned domain `device_geometry_and_3d_model`; descriptor and inventory
  regenerated; the envelope fixture regenerated for the new
  `manifest_sha256` (plan bytes unchanged). Every body is proven bit-exact
  against the library's native module. A standard-conformant benchmark
  (`benchmarks/device_model_3d.py`) with a committed local artefact and a
  `docs/benchmarks.md` section; the native CI job additionally builds the
  library's native module so the geometry parity file never skips.

- Level-0 device physics (`src/scpn_dense_plasma_focus_core/physics/`), the
  third implemented capability at `computational_prototype` (ADR 0005):
  the closed forms of the Lee model (Lee 2014; Saw and Lee in
  IAEA-TECDOC-1829; Lee, ICTP 2012) — bank normalisation and scaling
  parameters, fill state, axial and radial characteristic quantities, slug
  relations, rule-of-thumb pinch geometry, pinch-phase density, Bennett
  temperature and power terms with both self-absorption branches, the
  fast-ion-beam chain, beam-target and scaling-law neutron estimates — with
  a canonical `Level0PhysicsRecord`, explicit `ModelInputs` and a declared
  `PinchState`, anchored to the printed table of twelve fitted machines with
  declared tolerances and three recorded source inconsistencies. A vendored
  byte-identical copy of the shared kernel library's deterministic
  logarithm, exponential and power (canonical: SCPN-REACTOR-KERNELS
  `799d44d3`) keeps the bit-exact rule; native kernels (`rust/`, crate
  `scpn-dense-plasma-focus-rs`, optional distribution
  `scpn-dense-plasma-focus-native`) reproduce every value bit for bit,
  proven by parity tests; a standard-conformant benchmark
  (`benchmarks/level0_physics.py`) with a committed local artefact and
  `docs/benchmarks.md`. The manifest declares the capability and the owned
  domain `analytic_device_physics_models`; descriptor and inventory
  regenerated; the envelope fixture regenerated for the new
  `manifest_sha256` (plan bytes unchanged). Gates extended: `mypy` scope
  includes `benchmarks/` and `make typecheck` now covers `src/`, a `rust`
  CI job runs the crate gates, parity and a benchmark smoke, `make rust`
  locally.

- Diagnostic-plan depth: per-channel signal inventories, frame
  transformations with a fixed kind-admissibility table and connectivity
  rule, and a clock topology partitioning the physical clocks into rooted
  domains with a star of relations to the reference root. Envelope
  `scpn.reactor-diagnostic-plan-envelope.v1` bumped to `1.2.0`; the
  fixture is regenerated from the public surface and re-pinned. All new
  members are declarations: no observation, phase, mapping, or control
  authority is created.
- Local gate parity with the wider ecosystem: the pre-commit chain now
  also runs REUSE licensing compliance and a typographical checker
  (`_typos.toml` carries the deliberate reactor vocabulary), and adds
  the upstream YAML, TOML, large-file and private-key guards. Licensing
  and spelling were previously verified only in hosted CI, so a broken
  REUSE annotation — including the aggregate annotation that covers the
  binary header images — could reach a push before being caught.
- Generated repository header artwork: `docs/assets/generate_header.py`
  renders three deterministic 1280x640 images from the repository's own
  domain surface (the coaxial device view used by the README, the
  three discharge phases, and the drive-parameter window).
- Modular hosted-workflow surface per the ecosystem workflow-modularity
  standard: `ci.yml` reduced to a coordinator with a stable fail-closed
  `gate` job, single-responsibility reusable workflows for static
  analysis/repository policy and for tests, a versioned machine-readable
  inventory (`.github/workflow-inventory.json`,
  `scpn.workflow-inventory.v1` `1.0.0`), and a fail-closed modularity
  guard (`tools/audit_workflows.py`) enforced locally (preflight gate,
  pre-commit hook) and in hosted CI. The duplicate documentation-links
  step was removed from the CI chain; `docs.yml` remains the single
  owner of documentation validation.

- Typed reference frames, clock synchronisation relations (synthetic
  bounds only; no correlation evidence claimed), and per-channel
  acquisition windows and element counts in the diagnostic model;
  hardened decoders (recursive exact-key, duplicate-member, and
  byte-canonical refusal in both codecs); envelope `1.1.0` adding
  `manifest_sha256` over the committed canonical `reactor-domain.json`
  (fixture regenerated; byte hash re-pinned in tests).

- Portable diagnostic-plan envelope
  (`src/scpn_dense_plasma_focus_core/plan_envelope.py`,
  `scpn.reactor-diagnostic-plan-envelope.v1` version `1.0.0`): a
  producer-owned, canonically serialised wrapper carrying project
  identity, exact owned configurations, capability and maturity,
  synthetic/review-only/non-actuating statements, both SPO registry
  pins, the inner plan's SHA-256, the producer revision, and fixed
  no-observation/no-control non-claims; strict parsers refuse unknown,
  duplicate, and non-finite members, and an immutable committed fixture
  exercises the exchange end to end.

- Diagnostic and clock semantics model
  (`src/scpn_dense_plasma_focus_core/observability.py`), the second implemented
  capability at `computational_prototype`: frozen clock, channel,
  deferral, and plan objects aligned fail-closed with the pinned SPO
  observability-profile catalogue (candidate applicability, carrier
  admissibility, exact class-fixed evidence vocabularies, clock-kind
  compatibility, Nyquist and event-timing bounds); cited advisory band
  and timing checks; canonical serialisation with SHA-256 digests and
  strict NaN-rejecting round-trip parsing (design record
  `docs/adr/0003-diagnostic-clock-semantics.md`).

- Device configuration model (`src/scpn_dense_plasma_focus_core/`), the first implemented
  capability at `computational_prototype`: validated frozen parameter
  objects with device-specific invariants and documented, cited
  consistency estimates; canonical serialisation with SHA-256 digests
  and strict NaN-rejecting round-trip parsing; a data-only pin to the
  SPO reactor registry; and the reactor-domain validator branch
  enforcing populated capability inventories with the ADR 0002
  evidence-maturity ceiling rule (design record
  `docs/adr/0002-device-configuration-model.md`).

- Architecture-only repository scaffold: governance, security, licensing,
  REUSE metadata, contribution and support policies, and citation metadata.
- Machine-readable domain manifest `reactor-domain.json` binding the project
  to SCPN Phase Orchestrator reactor registry `1.0.0`
  (configuration `dense_plasma_focus`).
- Device-owned CONTROL adapter specification and threat model.
- Derived Studio portfolio descriptor (`not_federated`) and generated
  capability inventory (zero implemented capabilities).
- Validation tooling: domain-manifest validator, descriptor derivation and
  inventory generation with drift checks, and a fail-closed preflight
  orchestrator, each with statement- and branch-complete tests.
- Continuous-integration, code-scanning, security-audit, documentation,
  SBOM, pre-commit, and Scorecard workflow definitions (read-only
  permissions; no publication or deployment workflows).

### Changed

- The README opens with the group's illustrated header image, described by
  `docs/assets/repo_header.xmp`, carries the Buy Me a Coffee badge beside
  GitHub Sponsors and closes with the PROTOSCIENCE, ANULUM and Fortis Studio
  logos. The owner's brand marks are in `docs/assets/brand/` under
  `LicenseRef-Owner-Supplied-Emblem`, each pinned by SHA-256 in
  `tests/test_brand_marks.py`. `docs/assets/generate_header.py` no longer
  writes `repo_header.png`.
- The development and audit tools move to ruff 0.17.6, mypy 2.4.1, pytest
  9.2.0, coverage 7.18.0, hypothesis 6.170.29, PyYAML 6.0.4, types-PyYAML
  6.0.12.20261206, reuse 6.3.0, cyclonedx-bom 9.0.2 and maturin 1.16.0,
  with every lock regenerated; the code-scanning, Scorecard and Go set-up actions and the
  reuse and typos hooks move to their newest releases, and the Scorecard
  workflow publishes its result.
- The fast-ion-beam chain names the items it computes, (a)–(j) of the
  TECDOC list; it said (a)–(k), but item (k), the fast-plasma-stream energy,
  is not computed. The pinch module records why its self-absorption factor
  reads the review's eq. 47 as `1 + 1e-14 N_i Z / T^3.5` although the
  equation is printed with the whole numerator over `T^3.5`, and the
  machine table is cited at its page, p. 87. No value changes.
- The physical constants state their editions correctly: the module text
  said exact 2019 SI values were used, but only the Boltzmann constant and
  the elementary charge are exact. `MU0` is the pre-2019 convention
  `4 pi x 10^-7` H/m, the proton mass is CODATA 2018, and the molar gas
  constant is `N_A k` rounded to ten significant figures (about `1.8 x 10^-11`
  relative low). No value changes; a test binds each edition and offset.
- `scpn_dense_plasma_focus_core.observability` is now a package with one
  module per responsibility — vocabulary, catalogue binding, frames, clocks,
  signals and channels, plan composition, record parsing — behind the
  unchanged public import path. The 34 public names, canonical plan bytes and
  refusal behaviour are unchanged.
- The documentation gate reads only files git would publish, so a
  git-ignored private tree is never link-checked. Hooks without their own
  stage list run before a commit and before a push only; commit-msg runs the
  trailer guard alone.
- Local and hosted gates check the same cohorts: `conftest.py` joins the
  typed cohort everywhere, VALIDATION names the full typed cohort (it
  omitted `benchmarks/`, which CI already checks), and `make validate` and
  the preflight plan run the workflow audit and the dependency-audit binding
  check CI runs. A parity test binds the make targets and the preflight plan
  to the hosted workflows, and an enrollment test maps every tracked file —
  including the native crate with its integration tests and the benchmarks —
  to exactly one gated surface.

- Install every CI dependency from hash-locked requirement sets with
  `--require-hashes`: the development toolchain, the CAD extra, the audit
  and inventory tools, and the first-party kernel library by source-archive
  digest at the commit pinned in `pyproject.toml`. `make lock` regenerates
  the sets; the package itself installs with `--no-deps`. Toolchain, action
  and interpreter pins move to their newest releases.
- Native surface documentation is now a compiler gate, not a habit: the crate
  denies `missing_docs`, `missing_debug_implementations` and `unsafe_code`, and
  denies rustdoc's broken and private intra-doc links and invalid Rust code
  blocks. `cargo doc --no-deps` joins the local `rust` target and the hosted
  `rust` job. Turning the gate on found fifty-five undocumented public struct
  fields in `rust/src/physics.rs` — every result field of the eight native
  record types. Each now carries the description its Python-floor counterpart
  already carried, so the two surfaces say the same thing about the same
  quantity. No behaviour changes and no value moves.

- The temporary byte-identical copy of the shared library's transcendental
  kernel (`physics/_transcendental.py`, `rust/src/transcendental.rs`) is
  retired for the pinned library (ADR 0006): `scpn-reactor-kernels` is the
  one runtime dependency pinned to a commit object in `pyproject.toml`, the
  manifest records the same commit, the library's kernel-inventory digest
  and the consumed kernel in the optional `kernel_library` block enforced by
  the validator, and declares the excluded domain
  `shared_physics_geometry_and_numerics_kernels`; `physics/numerics.py`
  re-exports the library kernels and re-raises their refusals as
  `NumericsError`; the native crate depends on the library's Rust crate at
  the same commit. No level-0 value changes; the library's own tests no
  longer run here. CI installs the package with its pinned dependency;
  descriptor and inventory regenerated; the envelope fixture regenerated for
  the new `manifest_sha256` (plan bytes unchanged); the benchmark artefact
  regenerated on the pinned crate.

- Studio portfolio descriptor schema ratified at version 1.1.0 after
  downstream review, before any consumer adoption (1.0.0 superseded
  unconsumed): canonical JSON Schema published in-repository with a strict
  unknown-field policy, explicit source repository, nullable lifecycle
  evidence pointer, nullable versioned control-intent reference, ratified
  capability item shape, and a machine-protection object (independent
  final-veto owner with availability `not_assessed`) replacing the former
  boolean flag.
