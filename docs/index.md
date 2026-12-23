<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Dense Plasma Focus Core — documentation overview
-->

# SCPN Dense Plasma Focus Core

Governed device-family repository for the dense-plasma-focus
configuration within the SCPN Reactor Systems Research Group. Evidence
maturity computational_prototype: a validated device configuration model,
diagnostic and clock semantics aligned with the SCPN Phase Orchestrator
observability catalogue, level-0 device physics (closed forms of the Lee
model: bank normalisation, axial and radial characteristic quantities,
pinch-phase terms, fast-ion-beam chain and neutron estimates, anchored to
its table of twelve fitted machines), and tessellated and B-rep device
models with STL, glTF and STEP exports. All parameter sets are synthetic;
no real machine is described, and the claim inventory is empty.

## Documents

- [Architecture](ARCHITECTURE.md)
- [CONTROL adapter specification](CONTROL_ADAPTER_SPECIFICATION.md)
- [Device 3D model contract](DEVICE_3D_MODEL_CONTRACT.md)
- [Axial characteristics input and native contract](LEVEL0_PHYSICS_CONTRACT.md)
- [Threat model](THREAT_MODEL.md)
- [Benchmarks](benchmarks.md)
- [ADR 0001 — Repository boundary and ownership](adr/0001-repository-boundary.md)
- [ADR 0002 — Device configuration model and evidence-maturity semantics](adr/0002-device-configuration-model.md)
- [ADR 0003 — Diagnostic and clock semantics aligned with the SPO catalogue](adr/0003-diagnostic-clock-semantics.md)
- [ADR 0004 — Signal inventories, frame transformations, and clock topology](adr/0004-signal-frame-clock-depth.md)
- [ADR 0005 — Level-0 device physics: the closed forms of the Lee model with native parity](adr/0005-level0-device-physics.md)
- [ADR 0006 — Retire the transcendental copy: consume the shared numerics kernels](adr/0006-shared-numerics-kernels.md)
- [ADR 0007 — Device 3D model on the shared geometry kernels](adr/0007-device-3d-model.md)
- [ADR 0008 — The cathode is the rod cage, not an equivalent tube](adr/0008-cathode-as-the-rod-cage.md)
- [ADR 0009 — Device CAD model: B-rep solids, the rod cage, and a deterministic STEP export](adr/0009-device-cad-model.md)

## Status

| Field | State |
| --- | --- |
| Evidence maturity | computational prototype |
| Capabilities | device configuration model, diagnostic clock semantics, level0 device physics, device 3d model, device cad model |
| Claims | none |
| Latest release | 0.1.0 |
| Archive of all releases | [10.5281/zenodo.24909713](https://doi.org/10.5281/zenodo.24909713) |

The source is at <https://github.com/anulum/scpn-dense-plasma-focus-core>.
Questions and private security reports go to <protoscience@anulum.li>.
