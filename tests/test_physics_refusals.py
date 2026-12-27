# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — tests of the refusals of the physics
"""Refusals that compare two arguments name both values, word for word.

A caller reads these messages and nothing else, so the tests compare the whole
text and not a part of it.
"""

from __future__ import annotations

import pytest

from physics_fixtures import configuration, inputs, pinch_state
from scpn_dense_plasma_focus_core.errors import DeviceConfigurationError
from scpn_dense_plasma_focus_core.physics import (
    axial_characteristics,
    bank_normalisation,
    beam_target_yield,
    fast_ion_beam,
    level0_physics,
)

ORDER = "cathode_radius_m: must be strictly greater than anode_radius_m, got 0.1 <= 0.1"
PINCH = "pinch_radius_m: must be smaller than cathode_radius_m, got 0.2 >= 0.2"


def test_an_anode_as_wide_as_the_cathode_is_refused_with_both_radii() -> None:
    """The bank and the axial phase check the same relation in the same words."""
    with pytest.raises(DeviceConfigurationError) as bank:
        bank_normalisation(1.0e-3, 3.0e-8, 6.0e-3, 2.7e4, 0.1, 0.1, 0.6)
    assert str(bank.value) == ORDER
    with pytest.raises(DeviceConfigurationError) as axial:
        axial_characteristics(
            1.0e-5, 1.0e6, 0.1, 0.1, 0.6, 0.3, 1.0e-3, 0.1, 0.7, 1.0e6
        )
    assert str(axial.value) == ORDER


def test_a_logarithm_of_another_geometry_is_refused() -> None:
    """The message says which function gives the right one."""
    with pytest.raises(DeviceConfigurationError) as refusal:
        axial_characteristics(
            1.0e-5, 1.0e6, 0.1, 0.2, 0.6, 0.3, 1.0e-3, 0.1, 0.7, 1.0e6
        )
    assert str(refusal.value) == (
        "log_radius_ratio: must equal deterministic ln(cathode_radius_m / "
        "anode_radius_m) from bank_normalisation"
    )


def test_a_pinch_as_wide_as_the_cathode_is_refused_with_both_radii() -> None:
    """The beam and its neutron yield check the same relation in the same words."""
    with pytest.raises(DeviceConfigurationError) as beam:
        fast_ion_beam(8.0e5, 0.2, 0.2, 1.0e5, 2.0e-7, 0.14, 2.0, 1.0)
    assert str(beam.value) == PINCH
    with pytest.raises(DeviceConfigurationError) as neutrons:
        beam_target_yield(1.0e24, 8.0e5, 0.2, 0.2, 0.2, 1.5e-30, 1.0e5)
    assert str(neutrons.value) == PINCH


def test_a_pinch_that_contradicts_the_configuration_is_refused_with_both_values() -> (
    None
):
    """The declared pinch stays below the declared current and inside the anode."""
    with pytest.raises(DeviceConfigurationError) as current:
        level0_physics(configuration(), inputs(), pinch_state(pinch_current_a=2.0e6))
    assert str(current.value) == (
        "pinch_current_a: must not exceed the configuration's peak current, "
        "got 2000000.0 > 1846000.0"
    )
    with pytest.raises(DeviceConfigurationError) as radius:
        level0_physics(configuration(), inputs(), pinch_state(pinch_radius_m=0.116))
    assert str(radius.value) == (
        "pinch_radius_m: must be smaller than anode_radius_m, got 0.116 >= 0.116"
    )


def test_a_bank_that_contradicts_the_configuration_is_refused_in_joules() -> None:
    """The message gives both energies in joules and the tolerance."""
    with pytest.raises(DeviceConfigurationError) as refusal:
        level0_physics(configuration(), inputs(charge_voltage_v=3.0e4), pinch_state())
    assert str(refusal.value) == (
        "bank_energy_kj: the configuration declares 486000.0 J but C0 V0^2 / 2 = "
        "599400.0 J (tolerance 5%)"
    )
