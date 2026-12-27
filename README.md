<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Dense Plasma Focus Core — README
-->

<div align="center">
  <img src="docs/assets/repo_header.png"
       alt="Two diagnostic views locate a compact focus at the end of an axial plasma trace.">
</div>

# SCPN Dense Plasma Focus Core

[![CI](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/ci.yml)
[![CodeQL](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/codeql.yml)
[![Pre-commit](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/pre-commit.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/pre-commit.yml)
[![Security audit](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/security-audit.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/security-audit.yml)
[![Docs](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/docs.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/docs.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/anulum/scpn-dense-plasma-focus-core/badge)](https://scorecard.dev/viewer/?uri=github.com/anulum/scpn-dense-plasma-focus-core)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24909713.svg)](https://doi.org/10.5281/zenodo.24909713)
[![License: AGPL-3.0-or-later](https://img.shields.io/badge/License-AGPL--3.0--or--later-blue.svg)](LICENSE)
[![Commercial license available](https://img.shields.io/badge/Commercial_license-available-success.svg)](mailto:protoscience@anulum.li?subject=SCPN%20Dense%20Plasma%20Focus%20Core%20Commercial%20License)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)

Governed device-family repository for dense-plasma-focus (DPF) fusion
systems within the SCPN Reactor Systems Research Group. This repository is
the designated owner of device-level truth for the `dense_plasma_focus`
configuration of the SCPN Phase Orchestrator reactor registry (coaxial
plasma-focus pinch).

**Evidence maturity: `computational_prototype`** (per-capability; ADR 0002).
Five capabilities are implemented: the device configuration model —
validated parameter objects with documented consistency estimates,
canonical serialisation, and a data-only SPO registry pin
(evidence: `VALIDATION.md#device-configuration-model`); the
diagnostic and clock semantics model — synthetic channel and clock
declarations aligned fail-closed with the pinned SPO observability
catalogue (ADR 0003, evidence:
`VALIDATION.md#diagnostic-and-clock-semantics`); and the level-0 device
physics — the closed forms of the Lee model (bank normalisation and
scaling parameters, axial and radial characteristic quantities, slug
relations, pinch-phase power terms, the fast-ion-beam chain, beam-target
and scaling-law neutron estimates) evaluated on the validated
configuration and a declared pinch state, anchored to the printed table
of twelve fitted machines, evaluated through the pinned shared numerics
kernels of `scpn-reactor-kernels`, with optional native kernels proven
bit-exact against the Python floor (ADR 0005 and ADR 0006,
[axial input/native contract](docs/LEVEL0_PHYSICS_CONTRACT.md), evidence:
`VALIDATION.md#level-0-device-physics`); and the device 3D model — a
validated mechanical envelope of the Mather-type layout and its analytic
bodies — the anode, the insulator sleeve, every rod of the squirrel-cage
cathode, the chamber and the declared pinch column — tessellated into closed
triangle meshes with binary STL and glTF 2.0 exports, built on the geometry
and placement kernels of the same pinned library (ADR 0007 and ADR 0008,
evidence: `VALIDATION.md#device-3d-model`, consumer contract:
`docs/DEVICE_3D_MODEL_CONTRACT.md`); and the device CAD model — the same
bodies, rod cage included, as B-rep solids on the pinned third-party
OpenCASCADE kernel through the shared library's CAD group, each checked
against its analytic closed form and against its tessellated twin, with a
normalised deterministic STEP export (ADR 0009, evidence:
`VALIDATION.md#device-cad-model`). No parameter set, channel or body
describes any real machine or diagnostic; the claim inventory is empty
and verified by the domain validator.

## Scope

This repository owns, for the dense-plasma-focus device family:

- the analytic device physics models: closed-form and 0-D models from the
  plasma-focus literature evaluated on the validated configuration (no
  solver code, no phase integration, no FUSION seam);
- the device boundary: plant and experiment truth, shot lifecycle, and
  configuration policy for coaxial-electrode devices whose discharge
  lifts a current sheath over an insulator, accelerates it down the
  coaxial gap, and rolls it into a dense micrometre-to-millimetre-scale
  pinch column at the anode tip, where instability-driven ion beams and
  hot spots produce the neutron yield;
- sheath-dynamics and focus-phase semantics (rundown, roll-over, radial
  collapse, pinch and disruption phases, beam-target contribution
  declarations) as device truth;
- diagnostic semantics, reference frames, and clock identity declarations;
- actuator-response model boundaries and the declared safety envelope;
- the device-owned CONTROL adapter specification;
- the binding to the SCPN Phase Orchestrator reactor registry
  (version `1.0.0`, digest
  `786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090`);
- the machine-readable domain manifest `reactor-domain.json` and the derived
  Studio portfolio descriptor (integration state `not_federated`).

## Explicit exclusions

- **Generic axial-current Z-pinch devices**: `SCPN-Z-PINCH-CORE`. The DPF
  ends in a pinch, but its identity is the coaxial rundown and focus
  formation, not a preformed static column.
- **Beam-target fusion systems** (externally accelerated beams on
  targets): `SCPN-BEAM-TARGET-CORE`; the DPF's internal beam-target
  contribution is device truth here, not a beam-facility claim.
- **Theta pinch**: `SCPN-THETA-PINCH-CORE`.
- **Solver mathematics and validation evidence**: `SCPN-FUSION-CORE` until
  an exact surface passes the reactor family migration gate; no solver code
  exists in, or was copied into, this repository.
- **Typed signal semantics and comparability**: `SCPN-PHASE-ORCHESTRATOR`
  (review-only output; never actuation).
- **Control admission and action formation**: `SCPN-CONTROL` is the sole
  software authority that forms an admitted `ControlAction`.
- **Machine protection**: independent systems retain the final veto.
- **Portfolio presentation, identity, entitlement, and execution gating**:
  `SCPN-STUDIO`.

## Non-claims

This repository is not machine-ready, not safety-certified, and not
reactor-ready. It contains no implemented solver, no controller, no
experimental correlation, no dataset, and no published artefact; the
level-0 closed forms of the Lee model and their timing benchmark are
computational prototypes, not validated performance or yield claims, and
no parameter set describes or validates any real machine. Electrode-geometry, fill-gas, and repetition-rate
choices are configuration facets, not separate claims. No capability has reached any
evidence-maturity state beyond `computational_prototype`.

## Installation

The package needs Python 3.13 or later. It is installed from this
repository; it is not on PyPI yet.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install "scpn-dense-plasma-focus-core @ git+https://github.com/anulum/scpn-dense-plasma-focus-core.git@v0.1.0"
```

The optional CAD back-end (B-rep geometry and STEP export) is the `cad`
extra; it also needs the host's OpenGL utility library (`libglu1-mesa` on
Debian and Ubuntu):

```bash
python -m pip install "scpn-dense-plasma-focus-core[cad] @ git+https://github.com/anulum/scpn-dense-plasma-focus-core.git@v0.1.0"
```

For an environment whose every download is checked against a hash, install
from a checkout of the release tag. The build back-end comes from its own
hash-locked set first, and both packages are then built without build
isolation, so pip fetches nothing unhashed:

```bash
git clone --branch v0.1.0 https://github.com/anulum/scpn-dense-plasma-focus-core.git
cd scpn-dense-plasma-focus-core
python -m pip install --require-hashes -r requirements-build.txt
python -m pip install --no-build-isolation --require-hashes -r requirements-kernels.txt
python -m pip install --no-build-isolation --no-deps .
```

## Quick start

Validate a synthetic dense-plasma-focus configuration and evaluate the
circuit normalisation of a capacitor bank charged to store the same
20 kJ. The parameter set describes no real machine; the registry pin is the
one this repository binds to.

```python
from scpn_dense_plasma_focus_core import configuration_from_record
from scpn_dense_plasma_focus_core.physics import bank_normalisation

record = {
    "identifier": "dense_plasma_focus",
    "bank": {
        "bank_energy_kj": 20.0,
        "deuterium_fill": True,
        "fill_pressure_torr": 4.0,
        "peak_current_ma": 0.5,
    },
    "electrodes": {
        "anode_length_m": 0.3,
        "anode_radius_m": 0.05,
        "cathode_radius_m": 0.1,
    },
    "registry": {
        "version": "1.0.0",
        "digest_sha256": "786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090",
    },
}
configuration = configuration_from_record(record)
bank = bank_normalisation(
    capacitance_f=1.0e-4,
    inductance_h=3.0e-8,
    resistance_ohm=0.005,
    charge_voltage_v=20000.0,
    anode_radius_m=0.05,
    cathode_radius_m=0.1,
    anode_length_m=0.3,
)
print(configuration.digest_sha256())
print(f"{bank.bank_energy_j / 1e3:.1f} kJ, {bank.quarter_period_s * 1e6:.2f} us")
```

It prints the configuration digest, the stored bank energy and the
quarter period of the bank circuit:

```text
4686ce1aae454f9eb332501cfdca7e192d12129690ba7d1831db804275d372dc
20.0 kJ, 2.72 us
```

`tests/test_readme_quick_start.py` runs this example and compares its output
with the text above. The tutorial
[`docs/tutorials/small-plasma-focus.md`](docs/tutorials/small-plasma-focus.md) continues
from here to the complete level-0 record.

## Architecture

The five-surface boundary and the position of this repository in the SCPN
ecosystem are defined in [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) and
fixed by
[`docs/adr/0001-repository-boundary.md`](docs/adr/0001-repository-boundary.md).
The threat model is in [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md); the
CONTROL adapter contract is in
[`docs/CONTROL_ADAPTER_SPECIFICATION.md`](docs/CONTROL_ADAPTER_SPECIFICATION.md).

## Validation

Every gate currently active in this repository is listed in
[`VALIDATION.md`](VALIDATION.md). The local sequence is:

```bash
make lint        # ruff, pydoclint, bandit, import contracts, declared dependencies
make typecheck   # mypy --strict and basedpyright
make test        # pytest with 100 % statement and branch coverage, then with runtime type checks
make validate    # domain manifest, descriptor, inventory, workflow and public API checks
make links       # strict documentation site and its internal links
make changelog   # change fragments render
make rust        # native crate: fmt, clippy (warnings denied), tests
make preflight   # the full fail-closed gate sequence
```

## Security

See [`SECURITY.md`](SECURITY.md) for the supported states and the private
reporting route (<protoscience@anulum.li>).

## Licensing

AGPL-3.0-or-later for the public repository, with a commercial licence
available (see [`NOTICE.md`](NOTICE.md)). Licence texts are under
[`LICENSES/`](LICENSES/); machine-readable licensing metadata follows
REUSE 3.x (`REUSE.toml`).

## Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). Every release
is archived on Zenodo under the concept DOI
[10.5281/zenodo.24909713](https://doi.org/10.5281/zenodo.24909713), which always
resolves to the latest version. The source archive of version 0.1.0 has the
version DOI [10.5281/zenodo.24909714](https://doi.org/10.5281/zenodo.24909714).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/anulum_logo.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-10-19. Requests for permission: contact the
rightsholder through the contact listed in this repository.
