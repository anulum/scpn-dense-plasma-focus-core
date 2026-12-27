# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — device geometry model tests

"""Every invariant, derived quantity and codec branch of DeviceGeometry."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import math
from collections.abc import Callable
from typing import Any

import pytest

from geometry_fixtures import reference_geometry
from scpn_dense_plasma_focus_core.errors import DeviceGeometryError
from scpn_dense_plasma_focus_core.geometry import (
    GEOMETRY_FIELDS,
    RECORD_FIELDS,
    DeviceGeometry,
    geometry_from_bytes,
    geometry_from_record,
)


def test_derived_outer_radius() -> None:
    """The chamber outer radius is the bore plus the wall."""
    assert reference_geometry().chamber_outer_radius_m == 0.15 + 0.01


@pytest.mark.parametrize("field", GEOMETRY_FIELDS)
@pytest.mark.parametrize("value", [0.0, -1.0, math.nan, math.inf])
def test_every_field_must_be_finite_and_positive(field: str, value: float) -> None:
    """Non-finite and non-positive values fail closed on every field."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(DeviceGeometryError, match=field):
        dataclasses.replace(reference_geometry(), **changes)


def test_cathode_must_fit_the_chamber_length() -> None:
    """A cathode longer than the chamber bore is refused; flush is allowed."""
    with pytest.raises(DeviceGeometryError, match="cathode_length_m"):
        dataclasses.replace(reference_geometry(), cathode_length_m=0.6)
    flush = dataclasses.replace(reference_geometry(), cathode_length_m=0.5)
    assert flush.cathode_length_m == flush.chamber_length_m


def test_rod_count_must_be_an_integer_of_at_least_three() -> None:
    """Fewer than three rods cannot enclose the anode; booleans are not counts."""
    for count in (2, 1, 0, -4):
        with pytest.raises(DeviceGeometryError, match="cathode_rod_count"):
            dataclasses.replace(reference_geometry(), cathode_rod_count=count)
    for value in (None, "12", True, 12.0):
        record = {**reference_geometry().to_record(), "cathode_rod_count": value}
        with pytest.raises(
            DeviceGeometryError, match="cathode_rod_count: must be an integer"
        ):
            geometry_from_record(record)


def test_record_round_trip_and_digest() -> None:
    """The canonical bytes are sorted JSON and the digest identifies them."""
    geometry = reference_geometry()
    record = geometry.to_record()
    assert tuple(record) == RECORD_FIELDS
    assert set(GEOMETRY_FIELDS) < set(RECORD_FIELDS)
    data = geometry.canonical_bytes()
    assert data.endswith(b"\n")
    assert json.loads(data) == record
    assert list(json.loads(data)) == sorted(record)
    assert geometry.digest_sha256() == hashlib.sha256(data).hexdigest()
    assert geometry_from_record(record) == geometry
    assert geometry_from_bytes(data) == geometry


def test_record_must_be_an_object() -> None:
    """Non-object records are refused."""
    with pytest.raises(DeviceGeometryError, match="record: must be an object"):
        geometry_from_record([1, 2, 3])


def test_unknown_fields_are_refused() -> None:
    """The parser refuses fields outside the declared set."""
    record = reference_geometry().to_record()
    record["port_count"] = 4
    with pytest.raises(
        DeviceGeometryError, match=r"record: unknown fields \['port_count'\]"
    ):
        geometry_from_record(record)


@pytest.mark.parametrize("value", [None, "0.1", True])
def test_non_numeric_fields_are_refused(value: object) -> None:
    """Missing, string and boolean values are not numbers."""
    record = {**reference_geometry().to_record(), "end_wall_thickness_m": value}
    with pytest.raises(DeviceGeometryError, match="end_wall_thickness_m: must be"):
        geometry_from_record(record)


def test_invalid_json_and_non_finite_literals_are_refused() -> None:
    """Malformed documents and NaN literals fail closed."""
    with pytest.raises(DeviceGeometryError, match="record: invalid JSON"):
        geometry_from_bytes(b"{")
    with pytest.raises(DeviceGeometryError, match="record: invalid JSON"):
        geometry_from_bytes(b"\xff\xfe")
    record = reference_geometry().to_record()
    text = json.dumps(record).replace("0.02", "NaN")
    with pytest.raises(DeviceGeometryError, match="record: non-finite JSON literal"):
        geometry_from_bytes(text.encode("utf-8"))


def test_geometry_is_frozen() -> None:
    """No field of the geometry can be assigned."""
    geometry = reference_geometry()
    assert isinstance(geometry, DeviceGeometry)
    for field in dataclasses.fields(geometry):
        with pytest.raises(dataclasses.FrozenInstanceError):
            setattr(geometry, field.name, 1.0)


def test_geometry_from_bytes_rejects_duplicate_members() -> None:
    """A repeated member is refused, not resolved by last-wins."""
    data = reference_geometry().canonical_bytes()
    first = b'"back_wall_thickness_m":0.02,'
    assert data.count(first) == 1
    with pytest.raises(DeviceGeometryError, match="record: duplicate member"):
        geometry_from_bytes(data.replace(first, first + first))


@pytest.mark.parametrize(
    "transform",
    [
        lambda record: json.dumps(record, indent=2, sort_keys=True) + "\n",
        lambda record: json.dumps(record, separators=(",", ":")) + "\n",
        lambda record: json.dumps(record, sort_keys=True, separators=(",", ":")),
    ],
    ids=["indented", "unsorted", "no-trailing-newline"],
)
def test_geometry_from_bytes_rejects_non_canonical_documents(
    transform: Callable[[dict[str, Any]], str],
) -> None:
    """A valid geometry in any non-canonical byte form is refused."""
    record = reference_geometry().to_record()
    data = transform(record).encode("utf-8")
    assert geometry_from_record(json.loads(data)) == reference_geometry()
    with pytest.raises(DeviceGeometryError, match="record: non-canonical document"):
        geometry_from_bytes(data)


def test_geometry_from_bytes_rejects_another_spelling_of_a_value() -> None:
    """Bytes must carry the canonical spelling of every number."""
    data = reference_geometry().canonical_bytes()
    canonical = b'"cathode_length_m":0.32'
    assert data.count(canonical) == 1
    with pytest.raises(DeviceGeometryError, match="record: non-canonical document"):
        geometry_from_bytes(data.replace(canonical, b'"cathode_length_m":0.320'))
