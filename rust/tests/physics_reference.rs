// SPDX-License-Identifier: AGPL-3.0-or-later
// Commercial license available
// © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
// © Code 2020–2026 Miroslav Šotek. All rights reserved.
// ORCID: 0009-0009-3560-0851
// Contact: www.anulum.li | protoscience@anulum.li
// SCPN Dense Plasma Focus Core — native kernels against the reference values

//! Every kernel meets the values that the published equations give with
//! sixty decimal digits, and every threshold decides as it is documented.

use scpn_dense_plasma_focus_native::physics::{
    axial_characteristics, bank_normalisation, beam_target_yield, fast_ion_beam, fill_state,
    pinch_geometry_estimate, pinch_radiation, radial_characteristics, scaling_law_yield,
    slug_relations, PinchRadiation,
};
use scpn_dense_plasma_focus_native::INV_E;
use scpn_reactor_kernels_native::numerics::transcendental::{exponential, EXP_MIN};

/// Written by `tools/make_physics_reference.py`.
const TABLE: &str = include_str!("physics_reference.txt");

/// Largest distance in steps of binary64: the rounding of a power and a logarithm
/// with room to spare.
const LARGEST_DISTANCE: u64 = 32;

/// Count the binary64 values from one number to the other; both zeros are one.
fn steps_between(one: f64, other: f64) -> u64 {
    let place = |value: f64| {
        let bits = i64::from_ne_bytes(value.to_ne_bytes());
        if bits >= 0 {
            bits
        } else {
            i64::MIN - bits
        }
    };
    place(one).abs_diff(place(other))
}

/// One output of a kernel in the words of the table.
#[derive(Debug, Clone, Copy)]
enum Output {
    Number(f64),
    Count(u64),
}

impl Output {
    /// Compare with one word of the table.
    fn meets(self, expected: &str) -> bool {
        match self {
            Self::Number(value) => {
                let reference: f64 = expected.parse().expect("a number of the table");
                steps_between(value, reference) <= LARGEST_DISTANCE
            }
            Self::Count(value) => expected == value.to_string(),
        }
    }
}

/// Evaluate the kernel that a line of the table names.
fn evaluate(function: &str, x: &[f64]) -> Vec<Output> {
    use Output::{Count, Number};
    match function {
        "steps_between" => vec![Count(steps_between(x[0], x[1]))],
        "bank_normalisation" => {
            let s = bank_normalisation(x[0], x[1], x[2], x[3], x[4], x[5], x[6]).expect("a bank");
            vec![
                Number(s.bank_energy_j),
                Number(s.characteristic_time_s),
                Number(s.surge_impedance_ohm),
                Number(s.characteristic_current_a),
                Number(s.quarter_period_s),
                Number(s.damping_ratio),
                Number(s.log_radius_ratio),
                Number(s.axial_inductance_h),
                Number(s.inductance_ratio),
            ]
        }
        "fill_state" => {
            let s = fill_state(x[0], x[1], x[2]);
            vec![
                Number(s.pressure_pa),
                Number(s.molecular_mass_kg),
                Number(s.molecule_density_per_m3),
                Number(s.mass_density_kg_m3),
            ]
        }
        "axial_characteristics" => {
            let bank = bank_normalisation(1.0, 1.0, 1.0, 1.0, x[2], x[3], x[4]).expect("a bank");
            let logarithm = bank.log_radius_ratio;
            let s = axial_characteristics(
                x[0], x[1], x[2], x[3], x[4], logarithm, x[5], x[6], x[7], x[8],
            )
            .expect("an axial phase");
            vec![
                Number(s.axial_transit_time_s),
                Number(s.alpha),
                Number(s.characteristic_axial_speed_m_s),
                Number(x[8]),
                Number(s.terminal_sheath_speed_m_s),
            ]
        }
        "radial_characteristics" => {
            let s = radial_characteristics(
                x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10],
            );
            vec![
                Number(s.radial_transit_time_s),
                Number(s.characteristic_radial_speed_m_s),
                Number(s.alpha1),
                Number(s.aspect_ratio),
                Number(s.beta1),
                Number(s.geometric_speed_ratio),
            ]
        }
        "slug_relations" => {
            let s = slug_relations(x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8]);
            vec![
                Number(s.shock_speed_m_s),
                Number(s.elongation_speed_m_s),
                Number(s.shock_temperature_k),
                Number(s.reflected_shock_speed_m_s),
            ]
        }
        "pinch_geometry" => {
            let s = pinch_geometry_estimate(x[0]);
            vec![
                Number(s.minimum_radius_m),
                Number(s.maximum_length_m),
                Number(s.shock_transit_time_s),
                Number(s.pinch_lifetime_s),
            ]
        }
        "pinch_radiation" => {
            let s = pinch_radiation(x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9])
                .expect("a pinch");
            vec![
                Number(s.ion_density_per_m3),
                Number(s.bennett_temperature_k),
                Number(s.temperature_ev),
                Number(s.spitzer_resistance_ohm),
                Number(s.joule_power_w),
                Number(s.bremsstrahlung_power_w),
                Number(s.line_power_w),
                Number(s.photonic_excitation_number),
                Number(s.absorption_factor),
                Number(s.surface_line_power_w),
                Number(s.effective_line_power_w),
                Number(s.net_power_w),
            ]
        }
        "fast_ion_beam" => {
            let s = fast_ion_beam(x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7]).expect("a beam");
            vec![
                Number(s.beam_speed_m_s),
                Number(s.flux_per_m2_s),
                Number(s.energy_flux_w_m2),
                Number(s.power_flow_w),
                Number(s.current_density_a_m2),
                Number(s.ion_current_a),
                Number(s.ions_per_s),
                Number(s.fluence_per_m2),
                Number(s.energy_fluence_j_m2),
                Number(s.ions_in_beam),
                Number(s.beam_energy_j),
                Number(s.damage_factor_w_m2_sqrt_s),
            ]
        }
        "beam_target_yield" => vec![Number(
            beam_target_yield(x[0], x[1], x[2], x[3], x[4], x[5], x[6]).expect("a yield"),
        )],
        "scaling_law_yield" => vec![Number(scaling_law_yield(x[0]).expect("a yield"))],
        other => panic!("the table names an unknown kernel: {other}"),
    }
}

#[test]
fn every_kernel_meets_the_published_equations() {
    let mut lines = 0;
    for line in TABLE.lines().filter(|line| !line.starts_with('#')) {
        let (left, right) = line.split_once(" = ").expect("a line of the table");
        let mut words = left.split(' ');
        let function = words.next().expect("a function");
        let inputs: Vec<f64> = words.map(|word| word.parse().expect("an input")).collect();
        let outputs = evaluate(function, &inputs);
        let expected: Vec<&str> = right.split(' ').collect();
        assert_eq!(outputs.len(), expected.len(), "{line}");
        for (place, (output, word)) in outputs.iter().zip(&expected).enumerate() {
            assert!(output.meets(word), "{line}: output {place} is {output:?}");
        }
        lines += 1;
    }
    assert_eq!(lines, 24);
}

/// The next number above a positive one; `f64::next_up` came with Rust 1.86.
fn above(value: f64) -> f64 {
    f64::from_bits(value.to_bits() + 1)
}

/// The next number below a positive one; `f64::next_down` came with Rust 1.86.
fn below(value: f64) -> f64 {
    f64::from_bits(value.to_bits() - 1)
}

#[test]
fn both_ends_of_the_scaling_belong_to_it() {
    for current in [1.0e5, 1.0e6] {
        assert!(scaling_law_yield(current).is_ok());
    }
    for current in [below(1.0e5), above(1.0e6)] {
        let refusal = scaling_law_yield(current).unwrap_err();
        assert_eq!(
            refusal.to_string(),
            format!(
                "pinch_current_a: the scaling law is stated for [100000.0, 1000000.0] A, \
                 got {current:?}"
            )
        );
    }
}

#[test]
fn equal_radii_leave_no_gap() {
    let bank = bank_normalisation(1.0, 1.0, 1.0, 1.0, 0.1, 0.1, 1.0).unwrap_err();
    assert!(bank.message.contains("must be strictly greater"));
    let beam = fast_ion_beam(1.0e5, 0.1, 0.1, 1.0e5, 1.0e-7, 0.14, 2.0, 1.0).unwrap_err();
    assert!(beam.message.contains("must be smaller than cathode"));
    let neutrons = beam_target_yield(1.0e23, 1.0e5, 0.1, 0.1, 0.1, 1.0e-30, 1.0e5).unwrap_err();
    assert_eq!(neutrons.message, beam.message);
}

#[test]
fn a_logarithm_without_a_value_is_refused_by_the_kernel_library() {
    let refusal = bank_normalisation(1.0, 1.0, 1.0, 1.0, 1.0e-300, 1.0e300, 1.0).unwrap_err();
    assert!(!refusal.to_string().is_empty());
}

/// Evaluate a neon column whose atomic number is free.
fn neon_column(molecule_density_per_m3: f64, atomic_number: f64) -> PinchRadiation {
    pinch_radiation(
        1.2e6,
        0.0061,
        0.187,
        0.1155,
        molecule_density_per_m3,
        0.7,
        0.17,
        1.0,
        8.2,
        atomic_number,
    )
    .expect("a column inside the model")
}

/// Return the first column, by atomic number, that absorbs down to `factor`.
///
/// The factor falls with the atomic number, which only its exponent holds, so
/// the two neighbouring numbers around the limit are found by halving.
fn absorbing(factor: f64, molecule_density_per_m3: f64) -> PinchRadiation {
    let (mut below, mut above) = (1.0e-3_f64, 1.0e12_f64);
    loop {
        let middle = below + (above - below) / 2.0;
        if middle <= below || middle >= above {
            return neon_column(molecule_density_per_m3, above);
        }
        if neon_column(molecule_density_per_m3, middle).absorption_factor > factor {
            below = middle;
        } else {
            above = middle;
        }
    }
}

#[test]
fn a_column_at_exactly_one_over_e_uses_the_surface_term() {
    let column = absorbing(INV_E, 1.6e22);
    assert_eq!(column.absorption_factor.to_bits(), INV_E.to_bits());
    assert_eq!(
        column.effective_line_power_w.to_bits(),
        column.surface_line_power_w.to_bits()
    );
}

#[test]
fn the_smallest_exponent_of_the_exponential_still_gives_a_factor() {
    let smallest = exponential(EXP_MIN).expect("the end of the window belongs to it");
    assert!(smallest > 0.0);
    let column = absorbing(smallest, 3.0e22);
    assert_eq!(column.absorption_factor.to_bits(), smallest.to_bits());
    assert_eq!(absorbing(0.0, 3.0e22).absorption_factor.to_bits(), 0);
}
