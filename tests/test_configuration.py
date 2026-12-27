# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — device configuration container tests

"""Every branch of the device configuration container and its parsers.

All parameter sets in this module are synthetic fixtures; none describes
any real machine.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable
from typing import Any

import pytest

from scpn_dense_plasma_focus_core.configuration import (
    DeviceConfiguration,
    RegistryBinding,
    configuration_from_bytes,
    configuration_from_record,
)
from scpn_dense_plasma_focus_core.errors import DeviceConfigurationError
from scpn_dense_plasma_focus_core.parameters import BankAndFill, ElectrodeSet

REGISTRY = RegistryBinding(version="1.0.0", digest_sha256="0" * 64)


def synthetic_configuration(
    identifier: str = "dense_plasma_focus",
    peak_current_ma: float = 0.3,
    *,
    deuterium_fill: bool = True,
) -> DeviceConfiguration:
    """Build a valid synthetic configuration with optional overrides."""
    return DeviceConfiguration(
        identifier=identifier,
        electrodes=ElectrodeSet(
            anode_radius_m=0.015,
            cathode_radius_m=0.03,
            anode_length_m=0.15,
        ),
        bank=BankAndFill(
            bank_energy_kj=3.0,
            peak_current_ma=peak_current_ma,
            fill_pressure_torr=4.0,
            deuterium_fill=deuterium_fill,
        ),
        registry=REGISTRY,
    )


def test_registry_binding_rejects_bad_pins() -> None:
    """Malformed registry pins are rejected."""
    with pytest.raises(DeviceConfigurationError, match=r"registry\.version"):
        RegistryBinding(version="", digest_sha256="0" * 64)
    with pytest.raises(DeviceConfigurationError, match=r"registry\.digest_sha256"):
        RegistryBinding(version="1.0.0", digest_sha256="ZZ")


def test_owned_identifier_constructs_and_derives_drive() -> None:
    """The owned identifier constructs and derives the drive parameter."""
    configuration = synthetic_configuration()
    assert configuration.identifier == "dense_plasma_focus"
    assert configuration.drive_parameter() == pytest.approx(
        300.0 / (1.5 * math.sqrt(4.0))
    )


def test_unowned_identifier_is_rejected() -> None:
    """Identifiers outside this repository's ownership are rejected."""
    with pytest.raises(
        DeviceConfigurationError, match=r"identifier: .* is not owned by"
    ):
        synthetic_configuration("z_pinch")


def test_consistency_report_clean_and_findings() -> None:
    """The report is empty in-window and precise outside it."""
    assert synthetic_configuration().consistency_report() == ()
    weak = synthetic_configuration(peak_current_ma=0.1)
    findings = weak.consistency_report()
    assert [finding.field for finding in findings] == ["bank.peak_current_ma"]
    assert findings[0].message == (
        "drive parameter 33.3 kA/cm/sqrt(Torr) is outside the declared deuterium "
        "window [66, 108]"
    )
    non_deuterium = synthetic_configuration(peak_current_ma=0.1, deuterium_fill=False)
    assert non_deuterium.consistency_report() == ()


@pytest.mark.parametrize(
    ("current", "drive", "named"),
    [
        (0.198, 66.0, []),
        (0.1979, 65.97, ["bank.peak_current_ma"]),
        (0.324, 108.0, []),
        (0.3241, 108.03, ["bank.peak_current_ma"]),
    ],
)
def test_the_limits_of_the_deuterium_window_belong_to_it(
    current: float, drive: float, named: list[str]
) -> None:
    """The drive is a third of the kiloamperes here, and both limits are inside."""
    configuration = synthetic_configuration(peak_current_ma=current)
    assert round(configuration.drive_parameter(), 2) == drive
    findings = configuration.consistency_report()
    assert [finding.field for finding in findings] == named


def test_canonical_round_trip_and_digest() -> None:
    """Canonical bytes round-trip losslessly and digest deterministically."""
    configuration = synthetic_configuration()
    data = configuration.canonical_bytes()
    assert data.endswith(b"\n")
    restored = configuration_from_bytes(data)
    assert restored == configuration
    expected = hashlib.sha256(data).hexdigest()
    assert configuration.digest_sha256() == expected


def test_from_record_round_trip() -> None:
    """The owned configuration round-trips through records."""
    configuration = synthetic_configuration()
    assert configuration_from_record(configuration.to_record()) == configuration


@pytest.mark.parametrize(
    ("mutate", "fragment"),
    [
        (lambda _: "not-a-dict", "record: must be an object"),
        (lambda r: {**r, "extra": 1}, r"record: unknown fields \['extra'\]$"),
        (lambda r: {**r, "electrodes": None}, "electrodes: must be an object"),
        (lambda r: {**r, "bank": []}, "bank: must be an object"),
        (lambda r: {**r, "registry": 7}, "registry: must be an object"),
        (lambda r: {**r, "identifier": 3}, "identifier: must be a string"),
    ],
)
def test_from_record_shape_violations(mutate: Any, fragment: str) -> None:
    """Each record-shape violation is rejected with a precise message."""
    record = synthetic_configuration().to_record()
    with pytest.raises(DeviceConfigurationError, match=fragment):
        configuration_from_record(mutate(record))


def test_from_record_field_type_violations() -> None:
    """Nested field-type violations name the offending field."""
    record = synthetic_configuration().to_record()
    record["electrodes"]["anode_radius_m"] = "big"
    with pytest.raises(DeviceConfigurationError, match="anode_radius_m: must be"):
        configuration_from_record(record)
    record = synthetic_configuration().to_record()
    record["bank"]["peak_current_ma"] = True
    with pytest.raises(DeviceConfigurationError, match="peak_current_ma: must be"):
        configuration_from_record(record)
    record = synthetic_configuration().to_record()
    record["bank"]["deuterium_fill"] = "yes"
    with pytest.raises(DeviceConfigurationError, match="deuterium_fill: must be"):
        configuration_from_record(record)
    record = synthetic_configuration().to_record()
    record["registry"]["version"] = None
    with pytest.raises(DeviceConfigurationError, match="version: must be a string"):
        configuration_from_record(record)


def test_from_bytes_rejects_invalid_documents() -> None:
    """Invalid UTF-8, invalid JSON, and non-finite literals are rejected."""
    with pytest.raises(DeviceConfigurationError, match="record: invalid JSON document"):
        configuration_from_bytes(b"\xff\xfe")
    with pytest.raises(DeviceConfigurationError, match="record: invalid JSON document"):
        configuration_from_bytes(b"{not json")
    record = synthetic_configuration().to_record()
    text = json.dumps(record).replace("0.015", "NaN", 1)
    with pytest.raises(
        DeviceConfigurationError, match="record: non-finite JSON literal"
    ):
        configuration_from_bytes(text.encode("utf-8"))


def test_integer_accepted_where_number_expected() -> None:
    """Integral JSON numbers are accepted for real-valued fields."""
    record = synthetic_configuration().to_record()
    record["bank"]["fill_pressure_torr"] = 4
    restored = configuration_from_record(record)
    assert restored.bank.fill_pressure_torr == 4.0


def test_configuration_from_bytes_rejects_duplicate_members() -> None:
    """A repeated member is refused, not resolved by last-wins."""
    data = synthetic_configuration().canonical_bytes()
    first = b'"identifier":"dense_plasma_focus",'
    assert data.count(first) == 1
    with pytest.raises(
        DeviceConfigurationError, match="record: duplicate member 'identifier'"
    ):
        configuration_from_bytes(data.replace(first, first + first))


def test_configuration_from_bytes_rejects_nested_or_second_duplicates() -> None:
    """The duplicate refusal holds for every member position."""
    data = synthetic_configuration().canonical_bytes()
    nested = b'"registry":{'
    assert data.count(nested) == 1
    with pytest.raises(
        DeviceConfigurationError, match="record: duplicate member 'version'"
    ):
        configuration_from_bytes(data.replace(nested, nested + b'"version":"9.9.9",'))


@pytest.mark.parametrize(
    "transform",
    [
        lambda record: json.dumps(record, indent=2, sort_keys=True) + "\n",
        lambda record: json.dumps(record, separators=(",", ":")) + "\n",
        lambda record: json.dumps(record, sort_keys=True, separators=(",", ":")),
    ],
    ids=["indented", "unsorted", "no-trailing-newline"],
)
def test_configuration_from_bytes_rejects_non_canonical_documents(
    transform: Callable[[dict[str, Any]], str],
) -> None:
    """A valid document in any non-canonical byte form is refused."""
    record = synthetic_configuration().to_record()
    data = transform(record).encode("utf-8")
    assert configuration_from_record(json.loads(data)) == synthetic_configuration()
    with pytest.raises(
        DeviceConfigurationError, match="record: non-canonical document"
    ):
        configuration_from_bytes(data)


def test_configuration_from_bytes_rejects_integer_spelling_of_a_real_field() -> None:
    """Bytes must carry the canonical real spelling."""
    data = synthetic_configuration().canonical_bytes()
    canonical = b'"bank_energy_kj":3.0'
    assert data.count(canonical) == 1
    with pytest.raises(
        DeviceConfigurationError, match="record: non-canonical document"
    ):
        configuration_from_bytes(data.replace(canonical, b'"bank_energy_kj":3'))


def test_a_nested_object_names_its_unknown_member() -> None:
    """The refusal says which object carries the member and what it is called."""
    record = synthetic_configuration().to_record()
    record["registry"]["zz"] = 1
    with pytest.raises(DeviceConfigurationError) as refusal:
        configuration_from_record(record)
    assert str(refusal.value) == "registry: unknown fields ['zz']"
