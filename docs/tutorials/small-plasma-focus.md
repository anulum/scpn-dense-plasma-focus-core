<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN Dense Plasma Focus Core — tutorial: a small plasma focus
-->

# Tutorial: a small plasma focus from declaration to record

This page follows one synthetic design through the package: a validated
configuration, the circuit that drives it, a declared pinch state, and the complete
level-0 record with its digest. The numbers describe no real machine. Every example
runs in the test suite, so the output shown is the output of the code.

## Declare the configuration

A configuration names its device class, the electrodes, the capacitor bank with the
gas fill, and the registry version that the class identifier comes from.

```pycon
>>> from scpn_dense_plasma_focus_core import (
...     BankAndFill,
...     DeviceConfiguration,
...     ElectrodeSet,
...     RegistryBinding,
... )
>>> registry = RegistryBinding(
...     version="1.0.0",
...     digest_sha256="786d9542ce76c56dd7748fa948b17efed6c073525e527ce90e6d5e29a2d00090",
... )
>>> configuration = DeviceConfiguration(
...     identifier="dense_plasma_focus",
...     electrodes=ElectrodeSet(
...         anode_radius_m=0.035, cathode_radius_m=0.07, anode_length_m=0.16
...     ),
...     bank=BankAndFill(
...         bank_energy_kj=20.0,
...         peak_current_ma=0.5,
...         fill_pressure_torr=4.0,
...         deuterium_fill=True,
...     ),
...     registry=registry,
... )
>>> print(f"{configuration.drive_parameter():.1f} kA/cm/sqrt(Torr)")
71.4 kA/cm/sqrt(Torr)
>>> configuration.digest_sha256()
'263323c588648dc0f507f6decea7caf08e5e6846c3907b2b3f2cfde413b240a1'

```

Electrodes that touch are refused, and the message names the field:

```pycon
>>> ElectrodeSet(anode_radius_m=0.035, cathode_radius_m=0.035, anode_length_m=0.16)
Traceback (most recent call last):
    ...
scpn_dense_plasma_focus_core.errors.DeviceConfigurationError: anode_radius_m: must be strictly smaller than cathode_radius_m (0.035 >= 0.035) — coaxial-gun geometry

```

A drive that is valid but weak for deuterium is accepted and reported:

```pycon
>>> from dataclasses import replace
>>> configuration.consistency_report()
()
>>> dense = replace(configuration.bank, fill_pressure_torr=16.0)
>>> for finding in replace(configuration, bank=dense).consistency_report():
...     print(f"{finding.field}: {finding.message}")
bank.peak_current_ma: drive parameter 35.7 kA/cm/sqrt(Torr) is outside the declared deuterium window [66, 108]

```

## Circuit, model factors and pinch state

The configuration does not hold the circuit of the bank and the factors of the Lee
model. They are declared beside it, and so is the pinch: this package integrates no
phase of the discharge.

```pycon
>>> from scpn_dense_plasma_focus_core import ModelInputs, PinchState
>>> inputs = ModelInputs(
...     bank_capacitance_f=1.0e-4,
...     bank_inductance_h=3.0e-8,
...     bank_resistance_ohm=0.005,
...     charge_voltage_v=2.0e4,
...     fill_molecular_mass_amu=4.0,
...     fill_temperature_k=300.0,
...     dissociation_number=2.0,
...     specific_heat_ratio=5.0 / 3.0,
...     axial_mass_factor=0.1,
...     axial_current_factor=0.7,
...     radial_mass_factor=0.2,
...     radial_current_factor=0.7,
...     plasma_effective_charge=1.0,
...     atomic_number=1.0,
... )
>>> pinch_state = PinchState(
...     pinch_current_a=3.0e5,
...     pinch_radius_m=0.005,
...     pinch_length_m=0.05,
...     pinch_duration_s=4.0e-8,
...     diode_voltage_v=9.0e4,
...     beam_energy_fraction=0.14,
...     beam_ion_mass_number=2.0,
...     beam_effective_charge=1.0,
...     dd_neutron_cross_section_m2=1.5e-30,
... )

```

## The complete level-0 record

`level0_physics` evaluates every closed form on these declarations. The circuit gives
the time of the current rise. The transit time is a scale of the axial phase, built
from the characteristic current of the circuit, and no simulated arrival of the
sheath; the ratio of the two characteristic times is the scaling parameter alpha:

```pycon
>>> from scpn_dense_plasma_focus_core import level0_physics
>>> record = level0_physics(configuration, inputs, pinch_state)
>>> print(f"{record.bank.bank_energy_j / 1e3:.1f} kJ stored")
20.0 kJ stored
>>> print(f"{record.bank.quarter_period_s * 1e6:.2f} us to the current peak")
2.72 us to the current peak
>>> print(f"{record.axial.axial_transit_time_s * 1e6:.2f} us characteristic transit")
0.75 us characteristic transit
>>> print(f"alpha {record.axial.alpha:.2f}")
alpha 2.31

```

Rules of thumb estimate the pinch from the anode radius. The declared pinch state
can be read beside them:

```pycon
>>> print(f"radius {record.geometry.minimum_radius_m * 1e3:.2f} mm")
radius 5.25 mm
>>> print(f"length {record.geometry.maximum_length_m * 1e3:.1f} mm")
length 52.5 mm
>>> print(f"lifetime {record.geometry.pinch_lifetime_s * 1e9:.0f} ns")
lifetime 35 ns

```

The neutron yield appears twice, as the beam-target formula on the declared pinch
and as a scaling law of the pinch current. Outside its range the scaling law gives
no number:

```pycon
>>> print(f"{record.neutron.beam_target_yield:.1e} by the beam-target formula")
3.2e+09 by the beam-target formula
>>> print(f"{record.neutron.scaling_law_yield:.1e} by the scaling law")
9.3e+08 by the scaling law
>>> faint = replace(pinch_state, pinch_current_a=5.0e4)
>>> level0_physics(configuration, inputs, faint).neutron.scaling_law_yield is None
True

```

The record is serialised canonically. Its digest identifies the configuration, the
declarations and every result together, and the statements on what the record does
not claim are part of it.

```pycon
>>> record.digest_sha256()
'40fedcd5cc4216b2e3a7f501719002a45964073834d1aea1775a44dcfabc3c49'
>>> record.to_record()["non_claims"][0]
'closed-form evaluation of the published relations of the Lee model on a synthetic configuration and a declared pinch state'

```

## Where to go next

- [Architecture](../ARCHITECTURE.md) places the package among its neighbours.
- [Axial level-0 physics contract](../LEVEL0_PHYSICS_CONTRACT.md) states the domain of
  the axial closed forms in Python and in the native crate.
- [Device 3D model contract](../DEVICE_3D_MODEL_CONTRACT.md) continues from the same
  configuration to a closed 3D model of the device.
- [ADR 0005](../adr/0005-level0-device-physics.md) names the source of each closed
  form.
