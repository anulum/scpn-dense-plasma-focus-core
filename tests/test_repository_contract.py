# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# SCPN Dense Plasma Focus Core — repository-level truth tests

"""Repository-level contract tests: the scaffold stays truthful."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from manifest_io import load_json_object

REPO = Path(__file__).resolve().parents[1]

REQUIRED_PATHS = (
    ".devcontainer/devcontainer.json",
    ".editorconfig",
    ".gitattributes",
    ".github/CODEOWNERS",
    ".github/FUNDING.yml",
    ".github/dependabot.yml",
    ".github/pull_request_template.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".gitignore",
    ".pre-commit-config.yaml",
    ".vale.ini",
    ".zenodo.json",
    "ARCHITECTURE.md",
    "CHANGELOG.md",
    "CITATION.cff",
    "CODE_OF_CONDUCT.md",
    "CONTRIBUTING.md",
    "CONTRIBUTORS.md",
    "GOVERNANCE.md",
    "LICENSE",
    "Makefile",
    "NOTICE.md",
    "README.md",
    "REUSE.toml",
    "ROADMAP.md",
    "SECURITY-INSIGHTS.yml",
    "SECURITY.md",
    "SUPPORT.md",
    "VALIDATION.md",
    "changelog.d/README.md",
    "codemeta.json",
    "capability-inventory.json",
    "docs/ARCHITECTURE.md",
    "docs/CONTROL_ADAPTER_SPECIFICATION.md",
    "docs/THREAT_MODEL.md",
    "docs/adr/0001-repository-boundary.md",
    "docs/index.md",
    "docs/llms.txt",
    "mkdocs.yml",
    "pyproject.toml",
    "conftest.py",
    "docs/adr/0002-device-configuration-model.md",
    "docs/adr/0003-diagnostic-clock-semantics.md",
    "reactor-domain.json",
    "requirements-dev.txt",
    "src/scpn_dense_plasma_focus_core/__init__.py",
    "src/scpn_dense_plasma_focus_core/configuration.py",
    "src/scpn_dense_plasma_focus_core/errors.py",
    "src/scpn_dense_plasma_focus_core/observability/__init__.py",
    "src/scpn_dense_plasma_focus_core/plan_envelope.py",
    "tests/data/plan_envelope_fixture.json",
    "src/scpn_dense_plasma_focus_core/parameters.py",
    "docs/adr/0005-level0-device-physics.md",
    "docs/benchmarks.md",
    "benchmarks/level0_physics.py",
    "benchmarks/results/level0_physics.local.json",
    "rust/Cargo.toml",
    "rust/Cargo.lock",
    "rust/pyproject.toml",
    "rust/src/lib.rs",
    "rust/src/physics.rs",
    "src/scpn_dense_plasma_focus_core/physics/__init__.py",
    "src/scpn_dense_plasma_focus_core/physics/numerics.py",
    "docs/adr/0006-shared-numerics-kernels.md",
    "src/scpn_dense_plasma_focus_core/physics/constants.py",
    "src/scpn_dense_plasma_focus_core/physics/bank.py",
    "src/scpn_dense_plasma_focus_core/physics/axial.py",
    "src/scpn_dense_plasma_focus_core/physics/radial.py",
    "src/scpn_dense_plasma_focus_core/physics/pinch.py",
    "src/scpn_dense_plasma_focus_core/physics/beam.py",
    "src/scpn_dense_plasma_focus_core/physics/neutron.py",
    "src/scpn_dense_plasma_focus_core/physics/level0.py",
    "studio/portfolio-descriptor.json",
    "studio/portfolio-descriptor.schema.json",
    "tools/data/spo-registry-release.json",
    "tools/preflight.py",
)

REQUIRED_IGNORE_LINES = (
    "/BACKUP/",
    "/ARCHIVE/",
    "/.coordination/",
    "/04_ARCANE_SAPIENCE/",
)

FORBIDDEN_BADGE_MARKERS = (
    "api.reuse.software/badge/",
    "api.securityscorecards.dev/",
    "bestpractices.dev/projects/",
    "pypi.org/project/",
)

WORKFLOW_BADGES = {
    "CI": "ci.yml",
    "CodeQL": "codeql.yml",
    "Pre-commit": "pre-commit.yml",
    "Security audit": "security-audit.yml",
    "Docs": "docs.yml",
}
STATIC_BADGES = {
    "OpenSSF Scorecard": (
        "https://api.scorecard.dev/projects/github.com/anulum/scpn-dense-plasma-focus-core/badge",
        "https://scorecard.dev/viewer/?uri=github.com/anulum/scpn-dense-plasma-focus-core",
    ),
    "DOI": (
        "https://zenodo.org/badge/DOI/10.5281/zenodo.24909713.svg",
        "https://doi.org/10.5281/zenodo.24909713",
    ),
    "License: AGPL-3.0-or-later": (
        "https://img.shields.io/badge/License-AGPL--3.0--or--later-blue.svg",
        "LICENSE",
    ),
    "Commercial license available": (
        "https://img.shields.io/badge/Commercial_license-available-success.svg",
        "mailto:protoscience@anulum.li?subject=SCPN%20Dense%20Plasma%20Focus%20Core%20Commercial%20License",
    ),
    "Sponsor": (
        (
            "https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa"
            "?logo=githubsponsors&logoColor=white"
        ),
        "https://github.com/sponsors/anulum",
    ),
    "Buy Me a Coffee": (
        (
            "https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00"
            "?logo=buymeacoffee&logoColor=black"
        ),
        "https://buymeacoffee.com/anulum",
    ),
}
WORKFLOW_ROOT = (
    "https://github.com/anulum/scpn-dense-plasma-focus-core/actions/workflows/"
)
BADGE = re.compile(r"\[!\[([^\]]+)\]\(([^)\s]+)\)\]\(([^)\s]+)\)")


@pytest.mark.parametrize("relative", REQUIRED_PATHS)
def test_required_path_exists_and_is_not_empty(relative: str) -> None:
    """Every required surface exists with content."""
    path = REPO / relative
    assert path.is_file(), relative
    assert path.stat().st_size > 0, relative


def test_gitignore_carries_defensive_lines() -> None:
    """The ignore rules keep agent-state and backup trees out."""
    lines = {
        line.strip()
        for line in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()
    }
    for required in REQUIRED_IGNORE_LINES:
        assert required in lines, required


def test_readme_carries_no_unearned_badge() -> None:
    """No badge appears before its live evidence exists."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for marker in FORBIDDEN_BADGE_MARKERS:
        assert marker not in readme, marker


def earned_badge_findings(readme: str) -> list[str]:
    """Report every README badge that is not bound to earned evidence.

    Parameters
    ----------
    readme
        README source.

    Returns
    -------
    list[str]
        Findings for unknown badges, badges bound to the wrong object,
        workflow badges without a workflow file, and a missing earned
        badge; empty when the block is exactly the qualified set.
    """
    findings: list[str] = []
    seen: set[str] = set()
    for label, image, target in BADGE.findall(readme):
        seen.add(label)
        if label in WORKFLOW_BADGES:
            workflow = WORKFLOW_BADGES[label]
            expected = (
                f"{WORKFLOW_ROOT}{workflow}/badge.svg?branch=main",
                f"{WORKFLOW_ROOT}{workflow}",
            )
            if not (REPO / ".github" / "workflows" / workflow).is_file():
                findings.append(f"{label}: workflow {workflow} does not exist")
        elif label in STATIC_BADGES:
            expected = STATIC_BADGES[label]
        else:
            findings.append(f"{label}: badge is not in the qualified set")
            continue
        if (image, target) != expected:
            findings.append(f"{label}: bound to {image} -> {target}")
    missing = (set(WORKFLOW_BADGES) | set(STATIC_BADGES)) - seen
    findings.extend(f"{label}: earned badge missing" for label in sorted(missing))
    return findings


def test_readme_badges_are_exactly_the_earned_set() -> None:
    """Every badge is bound to this repository's earned evidence."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert earned_badge_findings(readme) == []


@pytest.mark.parametrize(
    ("before", "after", "expected"),
    [
        ("workflows/ci.yml/badge.svg", "workflows/ci2.yml/badge.svg", "CI: bound"),
        (
            "scpn-dense-plasma-focus-core/actions",
            "scpn-fusion-core/actions",
            "CI: bound",
        ),
        ("[![Docs]", "[![Coverage]", "Coverage: badge is not"),
        ("[![Sponsor]", "[![Sponsors]", "Sponsor: earned badge missing"),
        ("zenodo.24909713.svg", "zenodo.24909714.svg", "DOI: bound"),
        (
            "api.scorecard.dev/projects",
            "api.scorecard.dev/project",
            "OpenSSF Scorecard: bound",
        ),
    ],
    ids=[
        "wrong-workflow",
        "foreign-repository",
        "unknown-badge",
        "dropped-badge",
        "version-doi-in-badge",
        "wrong-scorecard-path",
    ],
)
def test_unbound_badge_is_detected(before: str, after: str, expected: str) -> None:
    """A badge bound to anything but the earned evidence is a finding."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert before in readme
    findings = earned_badge_findings(readme.replace(before, after, 1))
    assert any(finding.startswith(expected) for finding in findings), findings


def test_changelog_starts_unreleased() -> None:
    """The changelog carries an Unreleased section and no invented release."""
    changelog = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    assert "[Unreleased]" in changelog


def test_manifest_declares_exact_configuration_assignment() -> None:
    """The manifest owns exactly its mapped registry configurations."""
    manifest = load_json_object(REPO / "reactor-domain.json")
    assert manifest["project"] == "SCPN-DENSE-PLASMA-FOCUS-CORE"
    assert manifest["configurations"] == [
        "dense_plasma_focus",
    ]
    assert manifest["evidence_maturity"] == "computational_prototype"
    assert manifest["capabilities"] == [
        {
            "identifier": "device_configuration_model",
            "evidence_maturity": "computational_prototype",
            "evidence_pointer": "VALIDATION.md#device-configuration-model",
        },
        {
            "identifier": "diagnostic_clock_semantics",
            "evidence_maturity": "computational_prototype",
            "evidence_pointer": "VALIDATION.md#diagnostic-and-clock-semantics",
        },
        {
            "identifier": "level0_device_physics",
            "evidence_maturity": "computational_prototype",
            "evidence_pointer": "VALIDATION.md#level-0-device-physics",
        },
        {
            "identifier": "device_3d_model",
            "evidence_maturity": "computational_prototype",
            "evidence_pointer": "VALIDATION.md#device-3d-model",
        },
        {
            "identifier": "device_cad_model",
            "evidence_maturity": "computational_prototype",
            "evidence_pointer": "VALIDATION.md#device-cad-model",
        },
    ]
    assert "analytic_device_physics_models" in manifest["owned_domains"]
    assert "device_geometry_and_3d_model" in manifest["owned_domains"]
    assert manifest["claims"] == []


def test_descriptor_and_inventory_embed_current_manifest_digest() -> None:
    """Derived artefacts point at the exact committed manifest bytes."""
    from manifest_io import sha256_of_file

    digest = sha256_of_file(REPO / "reactor-domain.json")
    descriptor = load_json_object(REPO / "studio" / "portfolio-descriptor.json")
    inventory = load_json_object(REPO / "capability-inventory.json")
    assert descriptor["source"]["manifest_sha256"] == digest
    assert inventory["source"]["manifest_sha256"] == digest
    assert descriptor["lifecycle"]["state"] == "not_federated"
    assert inventory["implemented_capability_count"] == 5


def test_no_agent_state_trees_exist() -> None:
    """Forbidden agent-state paths are absent from the repository."""
    for forbidden in (
        ".coordination",
        "04_ARCANE_SAPIENCE",
        "BACKUP",
        "ARCHIVE",
    ):
        assert not (REPO / forbidden).exists(), forbidden


def test_descriptor_matches_ratified_schema() -> None:
    """The committed descriptor matches the ratified 1.1.0 schema shape."""
    schema = load_json_object(REPO / "studio" / "portfolio-descriptor.schema.json")
    descriptor = load_json_object(REPO / "studio" / "portfolio-descriptor.json")
    assert schema["$id"].endswith("/studio-portfolio-descriptor/1.1.0")
    assert schema["additionalProperties"] is False
    assert sorted(schema["required"]) == sorted(descriptor)
    assert sorted(schema["properties"]) == sorted(descriptor)
    assert descriptor["schema_version"] == "1.1.0"


def test_package_agrees_with_manifest_truth() -> None:
    """The device model package matches the manifest's pins and ownership."""
    from scpn_dense_plasma_focus_core import OWNED_CONFIGURATIONS, RegistryBinding

    manifest = load_json_object(REPO / "reactor-domain.json")
    assert list(OWNED_CONFIGURATIONS) == manifest["configurations"]
    pin = manifest["spo_registry"]
    binding = RegistryBinding(
        version=pin["version"], digest_sha256=pin["digest_sha256"]
    )
    assert binding.version == pin["version"]
    assert binding.digest_sha256 == pin["digest_sha256"]


def test_typed_package_marker_exists() -> None:
    """The PEP 561 marker is present (empty by design, so no size check)."""
    assert (REPO / "src" / "scpn_dense_plasma_focus_core" / "py.typed").is_file()


def test_kernel_library_pin_agrees_with_the_dependency_the_crate_and_the_package() -> (
    None
):
    """One commit, one version, one inventory digest: manifest, pyproject, Cargo, CI."""
    import tomllib

    import scpn_reactor_kernels

    manifest = load_json_object(REPO / "reactor-domain.json")
    pin = manifest["kernel_library"]
    assert pin["distribution"] == "scpn-reactor-kernels"
    assert pin["kernels"] == [
        "cad_brep_solids",
        "cad_evidence",
        "cad_faceting",
        "cad_placement",
        "cad_step_export",
        "geometry_exports",
        "geometry_mesh_contract",
        "geometry_placement",
        "geometry_primitives",
        "geometry_unit_circle",
        "numerics_transcendental",
    ]
    project = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["dependencies"] == [
        (
            "scpn-reactor-kernels @ git+https://github.com/anulum/"
            f"scpn-reactor-kernels.git@{pin['source_commit']}"
        )
    ]
    assert project["project"]["optional-dependencies"]["cad"] == [
        (
            "scpn-reactor-kernels[cad] @ git+https://github.com/anulum/"
            f"scpn-reactor-kernels.git@{pin['source_commit']}"
        )
    ]
    assert scpn_reactor_kernels.__version__ == pin["version"]
    cargo = tomllib.loads((REPO / "rust" / "Cargo.toml").read_text(encoding="utf-8"))
    crate = cargo["dependencies"]["scpn-reactor-kernels-rs"]
    assert crate["git"] == "https://github.com/anulum/scpn-reactor-kernels.git"
    assert crate["rev"] == pin["source_commit"]
    lock = (REPO / "rust" / "Cargo.lock").read_text(encoding="utf-8")
    assert f"#{pin['source_commit']}" in lock
    workflows = REPO / ".github" / "workflows"
    for name in ("reusable-static-policy.yml", "reusable-tests.yml", "pre-commit.yml"):
        assert "pip install --no-deps -e ." in (workflows / name).read_text(
            encoding="utf-8"
        ), name
    assert {
        "domain": "shared_physics_geometry_and_numerics_kernels",
        "owner": "SCPN-REACTOR-KERNELS",
    } in manifest["excluded_domains"]
