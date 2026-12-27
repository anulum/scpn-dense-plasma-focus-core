# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — report diagnostic tests

"""The review report and the ranges it flags.

The report advises; it does not refuse. Each flag names the quantity, the
range it fell outside, and the channel it came from.

All plans in this module are synthetic fixtures; none describes any real
diagnostic, measurement, or facility.
"""

from __future__ import annotations

import dataclasses
from typing import Any

import pytest

from observability_fixtures import (
    CLOCK_RELATIONS,
    CLOCK_TOPOLOGY,
    EVENT_BINDINGS,
    REFERENCE_FRAMES,
    REFERENCE_TRANSFORMATIONS,
    SIGNALS_CH_DISCHARGE_CURRENT_TRAIN,
    SIGNALS_CH_NECK_MODE_ARRAY,
    channel_derived,
    channel_event_train,
    channel_oscillator,
    clock_facility,
    clock_shot,
    clock_simulation,
    derived_channel,
    plan_with,
    synthetic_plan,
)
from scpn_dense_plasma_focus_core.observability import (
    CATALOGUE_BINDING,
    ClockKind,
    ClockModel,
    DiagnosticChannelPlan,
    DiagnosticPlan,
    SemanticCarrier,
    SignalRole,
)


def test_report_flags_cyclic_array_without_amplitude_signal() -> None:
    """A multi-element cyclic array without an amplitude signal draws the advisory."""
    channel = derived_channel(
        signals=tuple(
            signal
            for signal in SIGNALS_CH_NECK_MODE_ARRAY
            if signal.role is not SignalRole.AMPLITUDE
        )
    )
    plan = plan_with(
        channels=tuple(
            channel if entry.identifier == channel.identifier else entry
            for entry in synthetic_plan().channels
        )
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert findings[0].field == "channels[ch_neck_mode_array].signals"
    assert "amplitude" in findings[0].message


def test_report_flags_mhd_band_outside_typical_range() -> None:
    """A band outside the device-typical scale draws the advisory."""
    channel = derived_channel(sample_rate_hz=1.0e10, max_signal_frequency_hz=5.0e09)
    plan = DiagnosticPlan(
        identifier="dpf_reference_plan",
        binding=CATALOGUE_BINDING,
        clocks=(clock_facility(), clock_shot(), clock_simulation()),
        frames=REFERENCE_FRAMES,
        clock_relations=CLOCK_RELATIONS,
        frame_transformations=REFERENCE_TRANSFORMATIONS,
        clock_topology=CLOCK_TOPOLOGY,
        channels=(
            channel_event_train(),
            channel,
            channel_oscillator(),
        ),
        deferrals=(),
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert findings[0].field == "channels[ch_neck_mode_array].max_signal_frequency_hz"
    assert "declared" in findings[0].message
    assert "Lee" not in findings[0].message


def test_report_flags_coarse_transient_timing() -> None:
    """A timing bound above the device ceiling draws the advisory."""
    channel = DiagnosticChannelPlan(
        identifier="ch_discharge_current_train",
        candidate_id="self_magnetic.drive_waveform",
        carrier=SemanticCarrier.EVENT_CYCLE,
        clock_identifier="clk_shot",
        sample_rate_hz=1.0e09,
        max_signal_frequency_hz=0.0,
        timing_uncertainty_s=1.0e-03,
        acquisition_start_s=0.0,
        acquisition_duration_s=1e-05,
        element_count=1,
        evidence_bindings=dict(EVENT_BINDINGS),
        signals=SIGNALS_CH_DISCHARGE_CURRENT_TRAIN,
        synthetic=True,
    )
    plan = DiagnosticPlan(
        identifier="dpf_reference_plan",
        binding=CATALOGUE_BINDING,
        clocks=(clock_facility(), clock_shot(), clock_simulation()),
        frames=REFERENCE_FRAMES,
        clock_relations=CLOCK_RELATIONS,
        frame_transformations=REFERENCE_TRANSFORMATIONS,
        clock_topology=CLOCK_TOPOLOGY,
        channels=(
            channel,
            channel_derived(),
            channel_oscillator(),
        ),
        deferrals=(),
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert (
        findings[0].field == "channels[ch_discharge_current_train].timing_uncertainty_s"
    )
    assert "declared" in findings[0].message
    assert "Lee" not in findings[0].message


def test_report_flags_clock_coarser_than_sampling() -> None:
    """A clock that cannot separate samples draws the advisory."""
    clock = ClockModel(
        identifier="clk_facility",
        kind=ClockKind.FACILITY_MONOTONIC,
        epoch="facility master oscillator zero",
        resolution_s=1.0e-2,
        uncertainty_s=1.0e-6,
    )
    plan = DiagnosticPlan(
        identifier="dpf_reference_plan",
        binding=CATALOGUE_BINDING,
        clocks=(clock, clock_shot(), clock_simulation()),
        frames=REFERENCE_FRAMES,
        clock_relations=CLOCK_RELATIONS,
        frame_transformations=REFERENCE_TRANSFORMATIONS,
        clock_topology=CLOCK_TOPOLOGY,
        channels=(
            channel_event_train(),
            channel_derived(),
            channel_oscillator(),
        ),
        deferrals=(),
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert findings[0].field == "channels[ch_neck_mode_array].sample_rate_hz"
    assert "cannot distinguish" in findings[0].message


def test_report_flags_window_beyond_device_ceiling() -> None:
    """An acquisition window beyond the device scale draws the advisory."""
    channel = derived_channel(acquisition_duration_s=0.001)
    plan = synthetic_plan()
    plan = DiagnosticPlan(
        identifier=plan.identifier,
        binding=plan.binding,
        clocks=plan.clocks,
        frames=plan.frames,
        clock_relations=plan.clock_relations,
        frame_transformations=REFERENCE_TRANSFORMATIONS,
        clock_topology=CLOCK_TOPOLOGY,
        channels=tuple(
            channel if entry.identifier == channel.identifier else entry
            for entry in plan.channels
        ),
        deferrals=plan.deferrals,
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert findings[0].field == "channels[ch_neck_mode_array].acquisition_duration_s"
    assert "acquisition window" in findings[0].message


def test_report_flags_array_size_outside_common_range() -> None:
    """A two-element array below the common range draws the advisory."""
    channel = derived_channel(element_count=2)
    plan = synthetic_plan()
    plan = DiagnosticPlan(
        identifier=plan.identifier,
        binding=plan.binding,
        clocks=plan.clocks,
        frames=plan.frames,
        clock_relations=plan.clock_relations,
        frame_transformations=REFERENCE_TRANSFORMATIONS,
        clock_topology=CLOCK_TOPOLOGY,
        channels=tuple(
            channel if entry.identifier == channel.identifier else entry
            for entry in plan.channels
        ),
        deferrals=plan.deferrals,
    )
    findings = plan.consistency_report()
    assert len(findings) == 1
    assert findings[0].field == "channels[ch_neck_mode_array].element_count"
    assert "array size" in findings[0].message


def report_with(channel: DiagnosticChannelPlan) -> list[str]:
    """Return the fields the report names when one channel takes another's place."""
    channels = tuple(
        channel if entry.identifier == channel.identifier else entry
        for entry in synthetic_plan().channels
    )
    findings = plan_with(channels=channels).consistency_report()
    return [finding.field.rpartition(".")[2] for finding in findings]


@pytest.mark.parametrize(
    ("changes", "named"),
    [
        ({"max_signal_frequency_hz": 9.99e5}, ["max_signal_frequency_hz"]),
        ({"max_signal_frequency_hz": 1.0e6}, []),
        ({"max_signal_frequency_hz": 1.0e9}, []),
        ({"max_signal_frequency_hz": 1.001e9}, ["max_signal_frequency_hz"]),
        ({"acquisition_duration_s": 1.0e-4}, []),
        ({"acquisition_duration_s": 1.001e-4}, ["acquisition_duration_s"]),
        ({"element_count": 1}, []),
        ({"element_count": 3}, ["element_count"]),
        ({"element_count": 4}, []),
        ({"element_count": 256}, []),
        ({"element_count": 257}, ["element_count"]),
    ],
)
def test_the_limits_of_a_range_belong_to_it(
    changes: dict[str, Any], named: list[str]
) -> None:
    """A value at a limit draws no finding, the next one beyond it does."""
    assert report_with(derived_channel(sample_rate_hz=4.0e9, **changes)) == named


@pytest.mark.parametrize(
    ("count", "named"), [(1, []), (2, ["element_count", "signals"])]
)
def test_only_an_array_needs_an_amplitude_signal(count: int, named: list[str]) -> None:
    """One element without an amplitude is no array, two are one."""
    signals = tuple(
        signal
        for signal in SIGNALS_CH_NECK_MODE_ARRAY
        if signal.role is not SignalRole.AMPLITUDE
    )
    assert report_with(derived_channel(element_count=count, signals=signals)) == named


@pytest.mark.parametrize(
    ("sampling", "named"), [(1.0e9, []), (1.001e9, ["sample_rate_hz"])]
)
def test_a_clock_resolves_samples_down_to_its_own_resolution(
    sampling: float, named: list[str]
) -> None:
    """The shot clock has a resolution of one nanosecond."""
    channel = dataclasses.replace(channel_event_train(), sample_rate_hz=sampling)
    assert report_with(channel) == named


@pytest.mark.parametrize(
    ("timing", "named"), [(1.0e-8, []), (1.001e-8, ["timing_uncertainty_s"])]
)
def test_an_event_may_be_as_uncertain_as_the_design_bound(
    timing: float, named: list[str]
) -> None:
    """The declared bound is fine enough, anything coarser is not."""
    channel = dataclasses.replace(channel_event_train(), timing_uncertainty_s=timing)
    assert report_with(channel) == named
