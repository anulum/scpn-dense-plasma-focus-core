# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — reference values from the equations

"""Write the reference values that the Python floor and the native crate must meet.

Every value comes from the published equation, evaluated here a second time with
sixty decimal digits. Nothing of the package is imported, so an error in a
formula of the package does not reach the table. An input is the exact double
that the kernels receive, so the only difference left between a kernel and the
table is the rounding of the kernel itself.

Usage: ``make_physics_reference.py [--check]``. Without the option the table is
written; with it the command fails when the tracked table differs.
"""

from __future__ import annotations

import argparse
import math
import sys
from collections.abc import Callable
from decimal import Context, Decimal, localcontext
from pathlib import Path
from typing import Final

TABLE: Final = Path("rust/tests/physics_reference.txt")
DIGITS: Final = Context(prec=60)
HEADER: Final = """\
# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — reference values of the level-0 physics
#
# Written by tools/make_physics_reference.py from the published equations with
# sixty decimal digits. One line holds: function, inputs, =, outputs.
# The lines of steps_between hold two numbers and how many binary64 values lie
# from one to the other; both readers check their measure of distance on them.
"""

PI: Final = Decimal("3.14159265358979323846264338327950288419716939937510582097494459")
with localcontext(DIGITS):  # the caller may work with fewer digits
    VACUUM_PERMEABILITY_H_PER_M: Final = 4 * PI / 10**7
"""The value that the ampere fixed before 2019 and that the source uses."""
PROTON_MASS_KG: Final = Decimal("1.67262192369e-27")
BOLTZMANN_J_PER_K: Final = Decimal("1.380649e-23")
ELEMENTARY_CHARGE_C: Final = Decimal("1.602176634e-19")
MOLAR_GAS_J_PER_KMOL_K: Final = Decimal("8314.462618")

type Value = Decimal


def _sheath_speed(
    current: Decimal, inner: Decimal, outer: Decimal, load: Decimal
) -> Decimal:
    """Return the speed at which the magnetic drive balances the swept-up mass.

    The force is ``mu0 I^2 ln(b/a) / (4 pi)``, the mass swept per length is the
    mass density times ``pi (b^2 - a^2)``, and the speed is the root of their ratio.
    """
    force = VACUUM_PERMEABILITY_H_PER_M * current**2 * (outer / inner).ln() / (4 * PI)
    return (force / (load * PI * (outer**2 - inner**2))).sqrt()


def bank_normalisation(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the natural scales of a capacitor bank and of the tube.

    Parameters
    ----------
    *inputs
        In this order:

        1. capacitance in farads;
        2. static inductance in henries;
        3. resistance in ohms;
        4. voltage in volts;
        5. radius of the anode in metres;
        6. radius of the cathode in metres;
        7. length of the anode in metres.

    Returns
    -------
    tuple[Value, ...]
        The members of the normalisation in the order of their class.
    """
    capacitance, inductance, resistance, voltage, inner, outer, length = inputs
    time = (inductance * capacitance).sqrt()
    # Impedance and current follow from the time: Z = L / t, I = V C / t.
    tube = 2 * (outer / inner).ln() * length / 10**7
    return (
        capacitance * voltage**2 / 2,
        time,
        inductance / time,
        voltage * capacitance / time,
        PI * time / 2,
        resistance * capacitance / time,
        (outer / inner).ln(),
        tube,
        inductance / tube,
    )


def fill_state(torr: Decimal, mass: Decimal, temperature: Decimal) -> tuple[Value, ...]:
    """Return the state of the gas before the discharge.

    Parameters
    ----------
    torr
        Pressure in torr.
    mass
        Mass of a molecule in proton masses.
    temperature
        Temperature in kelvins.

    Returns
    -------
    tuple[Value, ...]
        Pressure in pascals, mass of a molecule in kilograms, molecules and
        kilograms per cubic metre.
    """
    pressure = torr / 760 * 101325
    number = pressure / BOLTZMANN_J_PER_K / temperature
    molecule = mass * PROTON_MASS_KG
    return pressure, molecule, number, number * molecule


def axial_characteristics(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the characteristic values of the axial phase.

    Parameters
    ----------
    *inputs
        In this order:

        1. characteristic time in seconds;
        2. characteristic current in amperes;
        3. radius of the anode in metres;
        4. radius of the cathode in metres;
        5. length of the anode in metres;
        6. density of the gas in kilograms per cubic metre;
        7. the part of the mass that the sheath takes along;
        8. the part of the current that drives it;
        9. current of the drive in amperes.

    Returns
    -------
    tuple[Value, ...]
        The members of the characteristics in the order of their class.
    """
    time, scale, inner, outer, length, density, mass, part, drive = inputs
    # The time of the transit is defined without the factor of the swept energy:
    # the characteristic speed is the balance speed at the characteristic current.
    speed = _sheath_speed(part * scale, inner, outer, mass * density)
    return (
        length / speed,
        time * speed / length,
        speed,
        drive,
        _sheath_speed(part * drive, inner, outer, mass * density),
    )


def radial_characteristics(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the characteristic values of the radial phase.

    Parameters
    ----------
    *inputs
        In this order:

        1. transit time of the axial phase in seconds;
        2. characteristic current in amperes;
        3. radius of the anode in metres;
        4. radius of the cathode in metres;
        5. length of the anode in metres;
        6. logarithm of the ratio of the radii;
        7. ratio of the inductances;
        8. density of the gas in kilograms per cubic metre;
        9. the part of the current that drives the sheath;
        10. the part of the mass that it takes along;
        11. ratio of the specific heats.

    Returns
    -------
    tuple[Value, ...]
        The members of the characteristics in the order of their class.
    """
    axial, scale, inner, outer, length, logarithm = inputs[:6]
    inductances, density, part, mass, heats = inputs[6:]
    # The shock runs at the speed of the slug model at the anode radius.
    speed = _shock_speed(scale, inner, mass * density, part, heats)
    shape = (outer**2 - inner**2) / inner**2
    return (
        inner / speed,
        speed,
        axial * speed / inner,
        length / inner,
        inductances * inner / length / logarithm,
        (shape * (heats + 1) / logarithm).sqrt() / 2,
    )


def _shock_speed(
    current: Decimal, radius: Decimal, load: Decimal, part: Decimal, heats: Decimal
) -> Decimal:
    """Return the speed of a strong shock whose pressure is the magnetic one.

    Behind it the pressure is ``2 rho v^2 / (gamma + 1)``.
    """
    field = VACUUM_PERMEABILITY_H_PER_M * part * current / (2 * PI * radius)
    pressure = field**2 / (2 * VACUUM_PERMEABILITY_H_PER_M)
    return (pressure * (heats + 1) / (2 * load)).sqrt()


def slug_relations(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the speeds and the temperature of the slug model.

    Parameters
    ----------
    *inputs
        In this order:

        1. current in amperes;
        2. radius of the piston in metres;
        3. density of the gas in kilograms per cubic metre;
        4. the part of the current that drives the sheath;
        5. the part of the mass that it takes along;
        6. ratio of the specific heats;
        7. mass of a molecule in atomic units;
        8. atoms of a molecule;
        9. effective charge of the plasma.

    Returns
    -------
    tuple[Value, ...]
        Speed of the shock, of the elongation, temperature behind the shock and
        speed of the reflected shock.
    """
    current, radius, density, part, mass, heats, molecule, atoms, charge = inputs
    speed = _shock_speed(current, radius, mass * density, part, heats)
    energy = 2 * (heats - 1) * speed**2 / (heats + 1) ** 2
    particles = atoms * (1 + charge)
    return (
        -speed,
        2 * speed / (heats + 1),
        energy * molecule / particles / MOLAR_GAS_J_PER_KMOL_K,
        3 * speed / 10,
    )


def pinch_geometry(radius: Decimal) -> tuple[Value, ...]:
    """Return the pinch that the published rules of thumb give for an anode.

    Parameters
    ----------
    radius
        Radius of the anode in metres.

    Returns
    -------
    tuple[Value, ...]
        Smallest radius and largest length in metres, time of the shock and
        lifetime of the pinch in seconds.
    """
    return 3 * radius / 20, 3 * radius / 2, radius / 200_000, radius / 1_000_000


def pinch_radiation(*inputs: Decimal) -> tuple[Value, ...]:
    """Return temperature, heating and radiation of the pinch.

    Parameters
    ----------
    *inputs
        In this order:

        1. current of the pinch in amperes;
        2. radius of the pinch in metres;
        3. length of the pinch in metres;
        4. radius of the anode in metres;
        5. molecules of the gas per cubic metre;
        6. the part of the current that drives the sheath;
        7. the part of the mass that it takes along;
        8. atoms of a molecule;
        9. effective charge of the plasma;
        10. atomic number.

    Returns
    -------
    tuple[Value, ...]
        The members of the radiation in the order of their class.
    """
    current, radius, length, anode, number = inputs[:5]
    part, mass, atoms, charge, atomic = inputs[5:]
    ions = number * mass * (anode / radius) ** 2
    volume = PI * radius**2 * length
    # Bennett: the thermal energy per length holds mu0 I^2 / (8 pi).
    particles = ions * PI * radius**2 * atoms * (1 + charge)
    line_energy = VACUUM_PERMEABILITY_H_PER_M * (part * current) ** 2 / (8 * PI)
    kelvin = line_energy / particles / BOLTZMANN_J_PER_K
    volts = kelvin * BOLTZMANN_J_PER_K / ELEMENTARY_CHARGE_C
    half = Decimal("0.5")
    resistance = 1290 * charge * length / (PI * radius**2 * kelvin * kelvin**half)
    joule = resistance * (part * current) ** 2
    free = -Decimal("1.6e-40") * ions**2 * volume * kelvin**half * charge**3
    line = -Decimal("4.6e-31") * ions**2 * charge * atomic**4 * volume / kelvin
    excited = Decimal("1.66e-15") * radius * atomic**half * ions
    excited /= charge * volts * volts**half
    # The source counts the ions of this factor in a cubic centimetre.
    electrons = ions / 10**6 * charge
    depth = 1 + electrons / 10**14 / (volts**3 * volts**half)
    left = depth ** -(1 + excited)
    surface = -Decimal("4.62e-16") * charge**half * atomic**3 * atomic**half
    surface *= radius * length * kelvin**4
    seen = left * line if left > Decimal(-1).exp() else surface
    return (
        ions,
        kelvin,
        volts,
        resistance,
        joule,
        free,
        line,
        excited,
        left,
        surface,
        seen,
        joule + free + seen,
    )


def fast_ion_beam(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the beam of fast ions that the pinch sends out.

    Parameters
    ----------
    *inputs
        In this order:

        1. current of the pinch in amperes;
        2. radius of the pinch in metres;
        3. radius of the cathode in metres;
        4. voltage of the diode in volts;
        5. lifetime of the pinch in seconds;
        6. the part of the energy that the beam takes;
        7. mass number of the ions;
        8. their effective charge.

    Returns
    -------
    tuple[Value, ...]
        The members of the beam in the order of their class.
    """
    current, radius, cathode, voltage, time, part, mass, charge = inputs
    ion = charge * ELEMENTARY_CHARGE_C
    flux = 275 * Decimal(10) ** 13 * part * current**2 * (cathode / radius).ln()
    flux /= radius**2 * (mass * charge * voltage).sqrt()
    area = PI * radius**2
    count = flux * area * time
    return (
        (2 * ion * voltage / mass / PROTON_MASS_KG).sqrt(),
        flux,
        flux * ion * voltage,
        flux * ion * voltage * area,
        flux * ion,
        flux * ion * area,
        flux * area,
        flux * time,
        flux * time * ion * voltage,
        count,
        count * ion * voltage,
        flux * ion * voltage * time.sqrt(),
    )


def beam_target_yield(*inputs: Decimal) -> tuple[Value, ...]:
    """Return the neutrons that the beam makes in the pinch.

    Parameters
    ----------
    *inputs
        In this order:

        1. ions per cubic metre;
        2. current of the pinch in amperes;
        3. length of the pinch in metres;
        4. radius of the cathode in metres;
        5. radius of the pinch in metres;
        6. cross section in square metres;
        7. voltage of the diode in volts.

    Returns
    -------
    tuple[Value, ...]
        The one number of neutrons.
    """
    ions, current, length, cathode, radius, section, voltage = inputs
    path = (current * length) ** 2 * (cathode / radius).ln()
    return (854_000_000 * ions * section * path / voltage.sqrt(),)


def scaling_law_yield(current: Decimal) -> tuple[Value, ...]:
    """Return the neutrons that the published scaling gives.

    Parameters
    ----------
    current
        Current of the pinch in amperes.

    Returns
    -------
    tuple[Value, ...]
        The one number ``9e10 I^3.8`` with the current in megaamperes.
    """
    return (9 * 10**10 * (current / 1_000_000) ** Decimal("3.8"),)


CASES: Final[tuple[tuple[Callable[..., tuple[Value, ...]], tuple[float, ...]], ...]] = (
    (bank_normalisation, (1.31e-3, 3.3e-8, 6.1e-3, 27.3e3, 0.117, 0.163, 0.61)),
    (bank_normalisation, (3.0e-5, 1.1e-7, 0.0123, 1.43e4, 0.0095, 0.032, 0.16)),
    (fill_state, (3.7, 4.0, 297.0)),
    (
        axial_characteristics,
        (6.6e-6, 5.3e6, 0.117, 0.163, 0.61, 7.3e-4, 0.143, 0.71, 1.83e6),
    ),
    (
        radial_characteristics,
        (3.1e-6, 5.3e6, 0.117, 0.163, 0.61, 0.37, 0.83, 7.3e-4, 0.71, 0.35, 1.67),
    ),
    (slug_relations, (8.7e5, 0.023, 7.3e-4, 0.71, 0.35, 1.67, 4.0, 2.0, 1.0)),
    (slug_relations, (1.3e5, 0.0017, 2.9e-4, 0.67, 0.13, 1.3, 20.2, 1.0, 0.0)),
    (pinch_geometry, (0.117,)),
    (
        pinch_radiation,
        (8.7e5, 0.0223, 0.187, 0.117, 1.1e23, 0.71, 0.35, 2.0, 1.0, 1.0),
    ),
    (
        pinch_radiation,
        (410.0, 4.3e-5, 0.0021, 0.0013, 1.6e20, 0.71, 0.17, 1.0, 8.0, 10.0),
    ),
    (
        pinch_radiation,
        (510.0, 4.3e-5, 0.0021, 0.0013, 2.6e20, 0.71, 0.17, 1.0, 8.0, 10.0),
    ),
    (fast_ion_beam, (8.7e5, 0.0223, 0.163, 4.3e4, 2.3e-7, 0.143, 2.0, 1.0)),
    (fast_ion_beam, (1.2e5, 0.0013, 0.032, 7.1e4, 1.3e-8, 0.07, 20.0, 8.0)),
    (beam_target_yield, (3.1e23, 8.7e5, 0.187, 0.163, 0.0223, 1.7e-30, 4.3e4)),
    (scaling_law_yield, (1.7e5,)),
    (scaling_law_yield, (7.3e5,)),
)


DISTANCES: Final = (
    (1.0, math.inf, 0),
    (3.5, math.inf, 16),
    (3.5, math.inf, 17),
    (3.5, -math.inf, 16),
    (-3.5, math.inf, 17),
    (2.0, -math.inf, 16),
    (float.fromhex("0x1.7ffffffffffffp+0"), math.inf, 24),
    (1e-323, -math.inf, 5),
)
"""Start, direction and number of steps, also over a power of two and over zero."""


def table() -> str:
    """Return the text of the reference table.

    Returns
    -------
    str
        Header, one line for each case and one for each distance.
    """
    lines = [HEADER]
    with localcontext(DIGITS):
        for function, inputs in CASES:
            outputs = function(*(Decimal(one) for one in inputs))
            row = [function.__name__, *(repr(one) for one in inputs), "="]
            lines.append(
                " ".join([*row, *(repr(float(one)) for one in outputs)]) + "\n"
            )
    for start, direction, steps in DISTANCES:
        end = math.nextafter(start, direction, steps=steps)
        lines.append(f"steps_between {start!r} {end!r} = {steps}\n")
    return "".join(lines)


def main(arguments: list[str] | None = None) -> int:
    """Write the table, or compare it with the tracked one.

    Parameters
    ----------
    arguments
        Command line without the program name; the process arguments by default.

    Returns
    -------
    int
        Zero on success, one when the tracked table differs.
    """
    parser = argparse.ArgumentParser(description="reference values of the physics")
    parser.add_argument("--check", action="store_true", help="only compare")
    parser.add_argument("--root", type=Path, default=Path(), help="repository root")
    options = parser.parse_args(arguments)
    path = options.root / TABLE
    text = table()
    if not options.check:
        path.write_text(text, encoding="utf-8")
        sys.stdout.write(f"wrote {TABLE}\n")
        return 0
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        sys.stdout.write(f"{TABLE} is current\n")
        return 0
    sys.stderr.write(f"{TABLE} differs from the equations, write it again\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
