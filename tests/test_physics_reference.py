# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — Python floor against the reference values

"""The Python floor meets the values of the published equations.

The table is the one that the native crate reads. It comes from
``tools/make_physics_reference.py``, which evaluates the equations a second
time with sixty decimal digits and imports nothing of the package.
"""

from __future__ import annotations

import math
import runpy
import struct
from collections.abc import Callable
from dataclasses import astuple
from decimal import localcontext
from pathlib import Path

import pytest
from make_physics_reference import CASES, DISTANCES, PI, TABLE, main, table

from scpn_dense_plasma_focus_core.errors import DeviceConfigurationError
from scpn_dense_plasma_focus_core.physics import (
    PinchRadiation,
    axial_characteristics,
    bank_normalisation,
    beam_target_yield,
    fast_ion_beam,
    fill_state,
    natural_log,
    pinch_geometry_estimate,
    pinch_radiation,
    radial_characteristics,
    require_specific_heat_ratio,
    scaling_law_applies,
    scaling_law_yield,
    slug_relations,
)
from scpn_dense_plasma_focus_core.physics.constants import INV_E

ROOT = Path(__file__).resolve().parents[1]
LARGEST_DISTANCE = 32
"""Steps of binary64, the rounding of a power and a logarithm with room to spare."""
Output = float


def _axial_characteristics(
    time: float, current: float, anode: float, cathode: float, *rest: float
) -> tuple[Output, ...]:
    length, density, mass, part, drive = rest
    logarithm = natural_log(cathode / anode)
    tube = (anode, cathode, length, logarithm)
    phase = axial_characteristics(time, current, *tube, density, mass, part, drive)
    return astuple(phase)


FLOOR: dict[str, Callable[..., tuple[Output, ...]]] = {
    "bank_normalisation": lambda *inputs: astuple(bank_normalisation(*inputs)),
    "fill_state": lambda *inputs: astuple(fill_state(*inputs)),
    "axial_characteristics": _axial_characteristics,
    "radial_characteristics": lambda *inputs: astuple(radial_characteristics(*inputs)),
    "slug_relations": lambda *inputs: astuple(slug_relations(*inputs))[2:],
    "pinch_geometry": lambda *inputs: astuple(pinch_geometry_estimate(*inputs))[1:],
    "pinch_radiation": lambda *inputs: astuple(pinch_radiation(*inputs)),
    "fast_ion_beam": lambda *inputs: astuple(fast_ion_beam(*inputs)),
    "beam_target_yield": lambda *inputs: (beam_target_yield(*inputs),),
    "scaling_law_yield": lambda *inputs: (scaling_law_yield(*inputs),),
}
LINES = [
    line
    for line in (ROOT / TABLE).read_text(encoding="utf-8").splitlines()
    if not line.startswith("#")
]
STEPS = [line for line in LINES if line.startswith("steps_between ")]


def steps_between(one: float, other: float) -> int:
    """Count the binary64 values from one number to the other; both zeros are one."""

    def place(value: float) -> int:
        bits: int = struct.unpack("<q", struct.pack("<d", value))[0]
        return bits if bits >= 0 else -(bits + 2**63)

    return abs(place(one) - place(other))


@pytest.mark.parametrize("line", STEPS)
def test_the_distance_is_the_number_of_steps(line: str) -> None:
    """The native reader counts the same steps from the same lines."""
    left, steps = line.split(" = ")
    _, one, other = left.split(" ")
    assert steps_between(float(one), float(other)) == int(steps)
    assert steps_between(float(other), float(one)) == int(steps)


@pytest.mark.parametrize("line", [line for line in LINES if line not in STEPS])
def test_the_floor_meets_the_published_equation(line: str) -> None:
    """Every output lies within thirty-two steps of binary64 from the table."""
    left, right = line.split(" = ")
    function, *inputs = left.split(" ")
    outputs = FLOOR[function](*(float(one) for one in inputs))
    expected = right.split(" ")
    assert len(outputs) == len(expected)
    for output, word in zip(outputs, expected, strict=True):
        assert steps_between(output, float(word)) <= LARGEST_DISTANCE


def test_every_limit_belongs_to_the_range_that_names_it() -> None:
    """Both ends of the scaling belong to it, equal radii leave no gap."""
    for current in (1.0e5, 1.0e6):
        assert scaling_law_applies(current)
    assert not scaling_law_applies(math.nextafter(1.0e5, 0.0))
    assert not scaling_law_applies(math.nextafter(1.0e6, math.inf))
    above = math.nextafter(1.0, 2.0)
    assert require_specific_heat_ratio(above) == above
    with pytest.raises(DeviceConfigurationError, match="specific_heat_ratio"):
        require_specific_heat_ratio(1.0)
    with pytest.raises(DeviceConfigurationError, match="pinch_radius_m"):
        fast_ion_beam(1.0e5, 0.1, 0.1, 1.0e5, 1.0e-7, 0.14, 2.0, 1.0)
    with pytest.raises(DeviceConfigurationError, match="pinch_radius_m"):
        beam_target_yield(1.0e23, 1.0e5, 0.1, 0.1, 0.1, 1.0e-30, 1.0e5)


def test_the_rounded_factor_decides_which_line_term_applies() -> None:
    """At two neighbouring densities each term goes with the factor beside it."""

    def neon(density: float) -> PinchRadiation:
        current = 1.2e6 * math.sqrt(density / 1.6e22)
        return pinch_radiation(
            current, 0.0061, 0.187, 0.1155, density, 0.7, 0.17, 1.0, 8.2, 10.0
        )

    thin, opaque = 1.0e15, 1.0e25
    while (middle := 0.5 * (thin + opaque)) not in (thin, opaque):
        if neon(middle).absorption_factor > INV_E:
            thin = middle
        else:
            opaque = middle
    assert math.nextafter(thin, math.inf) == opaque
    inside, outside = neon(thin), neon(opaque)
    assert inside.absorption_factor > INV_E >= outside.absorption_factor
    assert inside.effective_line_power_w == (
        inside.absorption_factor * inside.line_power_w
    )
    assert outside.effective_line_power_w == outside.surface_line_power_w


def test_a_caller_with_few_digits_gets_the_same_table() -> None:
    """The tool counts with its own sixty digits, from its first line on."""
    with localcontext(prec=9):
        again = runpy.run_path(str(ROOT / "tools/make_physics_reference.py"))
        assert again["table"]() == table()


def test_the_table_is_the_one_of_the_equations(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The tracked table is current; a changed or missing one is refused."""
    assert float(PI) == math.pi
    assert len(LINES) == len(CASES) + len(DISTANCES)
    assert len(STEPS) == len(DISTANCES)
    assert main(["--check", "--root", str(ROOT)]) == 0
    (tmp_path / TABLE).parent.mkdir(parents=True)
    assert main(["--check", "--root", str(tmp_path)]) == 1
    assert "write it again" in capsys.readouterr().err
    assert main(["--root", str(tmp_path)]) == 0
    assert (tmp_path / TABLE).read_text(encoding="utf-8") == table()
    (tmp_path / TABLE).write_text(table().replace("= 1", "= 2"), encoding="utf-8")
    assert main(["--check", "--root", str(tmp_path)]) == 1
