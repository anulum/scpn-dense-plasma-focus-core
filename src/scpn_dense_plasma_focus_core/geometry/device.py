# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — device geometry model

"""Validated device geometry of a Mather-type plasma-focus assembly.

The geometry complements the
:class:`~scpn_dense_plasma_focus_core.configuration.DeviceConfiguration`
(which carries the coaxial electrode pair and the bank and fill) with the
device-owned mechanical envelope: the insulator sleeve over the anode
base, the squirrel-cage cathode (rod radius, rod count and cathode
length; the rods stand on the coaxial circle of the configuration's
cathode radius), the vacuum chamber with its wall and length, and the two
closing walls. The layout is the Mather-type arrangement of the
plasma-focus literature on file — a central anode bar, a squirrel-cage
cathode of equally spaced rods on a coaxial circle attached to the
back-wall plate, an insulator sleeve over the anode base whose length is
a printed device parameter, and the plasma chamber around them
(IAEA-TECDOC-1829, IAEA Vienna 2017). The rods are modelled as the rods
they are; the coaxial-line idealisation of the model this repository
implements (S. Lee, J. Fusion Energ. 33 (2014) 319) governs the physics,
not the geometry.

The anode radius, the cathode radius and the anode length are not
repeated here: they are the validated configuration's ``ElectrodeSet``,
checked against this geometry when the model is built. Validation is
fail-closed, serialisation is canonical, and the SHA-256 digest
identifies the exact geometry.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from typing import Any, Final

from scpn_reactor_kernels.errors import GeometryError
from scpn_reactor_kernels.geometry import require_circle_points

from scpn_dense_plasma_focus_core.errors import DeviceGeometryError
from scpn_dense_plasma_focus_core.parameters import require_positive

GEOMETRY_FIELDS: Final = (
    "insulator_sleeve_length_m",
    "insulator_sleeve_wall_thickness_m",
    "cathode_rod_radius_m",
    "cathode_length_m",
    "chamber_inner_radius_m",
    "chamber_wall_thickness_m",
    "chamber_length_m",
    "back_wall_thickness_m",
    "end_wall_thickness_m",
)
GEOMETRY_COUNT_FIELDS: Final = ("cathode_rod_count",)
RECORD_FIELDS: Final = GEOMETRY_FIELDS + GEOMETRY_COUNT_FIELDS


def _positive(name: str, value: float) -> float:
    """Apply the shared positivity rule with the geometry error type.

    Parameters
    ----------
    name
        Field name reported in the rejection message.
    value
        Value under validation.

    Returns
    -------
    float
        The validated value.

    Raises
    ------
    DeviceGeometryError
        If the value is non-finite or not strictly positive.
    """
    try:
        return require_positive(name, value)
    except ValueError as exc:
        raise DeviceGeometryError(str(exc)) from exc


@dataclass(frozen=True, slots=True)
class DeviceGeometry:
    """Validated plasma-focus geometry (SI units in the field names).

    Parameters
    ----------
    insulator_sleeve_length_m
        Axial length of the insulator sleeve over the anode base;
        strictly positive.
    insulator_sleeve_wall_thickness_m
        Radial wall thickness of the insulator sleeve; strictly positive.
    cathode_rod_radius_m
        Radius of one cathode rod of the squirrel cage; strictly positive.
    cathode_rod_count
        Number of cathode rods equally spaced on the coaxial circle of the
        configuration's cathode radius; at least three.
    cathode_length_m
        Axial length of the cathode; strictly positive and at most the
        chamber length.
    chamber_inner_radius_m
        Bore radius of the vacuum chamber; strictly positive.
    chamber_wall_thickness_m
        Radial wall thickness of the chamber; strictly positive.
    chamber_length_m
        Axial length of the chamber bore; strictly positive.
    back_wall_thickness_m
        Axial thickness of the back wall closing the breech; strictly
        positive.
    end_wall_thickness_m
        Axial thickness of the downstream end wall; strictly positive.

    Raises
    ------
    DeviceGeometryError
        If any value is non-finite or not strictly positive, if fewer than
        three rods are declared, or if the cathode is longer than the
        chamber.
    """

    insulator_sleeve_length_m: float
    insulator_sleeve_wall_thickness_m: float
    cathode_rod_radius_m: float
    cathode_length_m: float
    chamber_inner_radius_m: float
    chamber_wall_thickness_m: float
    chamber_length_m: float
    back_wall_thickness_m: float
    end_wall_thickness_m: float
    cathode_rod_count: int

    def __post_init__(self) -> None:
        """Validate every value and the axial containment invariant.

        Raises
        ------
        DeviceGeometryError
            If any invariant fails.
        """
        for name in GEOMETRY_FIELDS:
            _positive(name, getattr(self, name))
        rods = self.cathode_rod_count
        if isinstance(rods, bool) or not isinstance(rods, int):
            raise DeviceGeometryError(
                f"cathode_rod_count: must be an integer, got {rods!r}"
            )
        try:
            require_circle_points(rods)
        except GeometryError as exc:
            raise DeviceGeometryError(f"cathode_rod_count: {exc}") from exc
        if self.cathode_length_m > self.chamber_length_m:
            raise DeviceGeometryError(
                "cathode_length_m: must not exceed chamber_length_m, got "
                f"{self.cathode_length_m!r} > {self.chamber_length_m!r}"
            )

    @property
    def chamber_outer_radius_m(self) -> float:
        """Outer radius of the chamber (bore plus wall)."""
        return self.chamber_inner_radius_m + self.chamber_wall_thickness_m

    def to_record(self) -> dict[str, float | int]:
        """Project the geometry to a JSON-serialisable record.

        Returns
        -------
        dict[str, float | int]
            Every declared parameter under its name.
        """
        return {name: getattr(self, name) for name in RECORD_FIELDS}

    def canonical_bytes(self) -> bytes:
        """Serialise the geometry canonically.

        Returns
        -------
        bytes
            UTF-8 JSON with sorted keys, minimal separators, and a
            trailing newline; NaN and infinity are never emitted.
        """
        text = json.dumps(
            self.to_record(), sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        return (text + "\n").encode()

    def digest_sha256(self) -> str:
        """Identify the exact geometry.

        Returns
        -------
        str
            SHA-256 digest of :meth:`canonical_bytes` as lowercase hex.
        """
        return hashlib.sha256(self.canonical_bytes()).hexdigest()


def _number(record: dict[str, Any], field: str) -> float:
    """Return one required real-number field of a record.

    Parameters
    ----------
    record
        Decoded JSON object.
    field
        Field name to read.

    Returns
    -------
    float
        The field value as a float.

    Raises
    ------
    DeviceGeometryError
        If the field is missing, not a real number (booleans rejected) or beyond
        the range of double precision.
    """
    value = record.get(field)
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise DeviceGeometryError(f"{field}: must be a number, got {value!r}")
    try:
        return float(value)
    except OverflowError as exc:
        raise DeviceGeometryError(
            f"{field}: must be within the range of double precision"
        ) from exc


def _count(record: dict[str, Any], field: str) -> int:
    """Return one required integer field of a record.

    Parameters
    ----------
    record
        Decoded JSON object.
    field
        Field name to read.

    Returns
    -------
    int
        The field value as an int.

    Raises
    ------
    DeviceGeometryError
        If the field is missing or not an integer (booleans rejected).
    """
    value = record.get(field)
    if isinstance(value, bool) or not isinstance(value, int):
        raise DeviceGeometryError(f"{field}: must be an integer, got {value!r}")
    return value


def geometry_from_record(record: Any) -> DeviceGeometry:
    """Build a validated geometry from a decoded record.

    Parameters
    ----------
    record
        Decoded JSON object in the shape produced by
        :meth:`DeviceGeometry.to_record`.

    Returns
    -------
    DeviceGeometry
        The fully validated geometry.

    Raises
    ------
    DeviceGeometryError
        If the record shape or any value violates the model; unknown
        fields are refused.
    """
    if not isinstance(record, dict):
        raise DeviceGeometryError("record: must be an object")
    unknown = sorted(set(record) - set(RECORD_FIELDS))
    if unknown:
        raise DeviceGeometryError(f"record: unknown fields {unknown!r}")
    values: dict[str, Any] = {name: _number(record, name) for name in GEOMETRY_FIELDS}
    for name in GEOMETRY_COUNT_FIELDS:
        values[name] = _count(record, name)
    return DeviceGeometry(**values)


def _reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Assemble a JSON object while refusing duplicate members.

    Parameters
    ----------
    pairs
        Key-value pairs in document order.

    Returns
    -------
    dict[str, Any]
        The assembled object.

    Raises
    ------
    DeviceGeometryError
        If any key occurs more than once.
    """
    record: dict[str, Any] = {}
    for key, value in pairs:
        if key in record:
            raise DeviceGeometryError(f"record: duplicate member {key!r} is rejected")
        record[key] = value
    return record


def geometry_from_bytes(data: bytes) -> DeviceGeometry:
    """Build a validated geometry from canonical JSON bytes.

    Parameters
    ----------
    data
        UTF-8 JSON document exactly as
        :meth:`DeviceGeometry.canonical_bytes` emits it. NaN and
        infinity literals, whole numbers beyond the range of double
        precision and duplicate members are rejected, and so is any
        document whose bytes differ from the canonical serialisation of
        the object it describes.

    Returns
    -------
    DeviceGeometry
        The fully validated geometry.

    Raises
    ------
    DeviceGeometryError
        If the document is not valid strict JSON, nests deeper than the
        decoder can follow, carries a duplicate member, violates the
        model, or is not canonical.
    """

    def _reject_constant(literal: str) -> float:
        raise DeviceGeometryError(
            f"record: non-finite JSON literal {literal!r} is rejected"
        )

    def _whole_number(literal: str) -> int:
        if math.isinf(float(literal)):
            raise DeviceGeometryError(
                "record: a whole number beyond double precision is rejected"
            )
        return int(literal)

    try:
        record = json.loads(
            data.decode("utf-8"),
            parse_constant=_reject_constant,
            parse_int=_whole_number,
            object_pairs_hook=_reject_duplicates,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DeviceGeometryError(f"record: invalid JSON document: {exc}") from exc
    except RecursionError as exc:
        raise DeviceGeometryError("record: JSON nesting is too deep") from exc
    parsed = geometry_from_record(record)
    if parsed.canonical_bytes() != data:
        raise DeviceGeometryError("record: non-canonical document is rejected")
    return parsed
