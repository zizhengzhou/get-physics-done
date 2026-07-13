"""Install manifest provenance and integrity checks."""

from __future__ import annotations

import json
from pathlib import Path

from gpd.adapters.install_utils import write_manifest
from gpd.adapters.runtime_catalog import iter_runtime_descriptors
from gpd.core.health import CheckStatus, _doctor_check_install_provenance

_RUNTIME = iter_runtime_descriptors()[0]


def _packaged_source(tmp_path: Path) -> Path:
    source = tmp_path / "package" / "gpd"
    source.mkdir(parents=True)
    (source / "build_info.json").write_text(
        json.dumps(
            {
                "source_commit": "c" * 40,
                "source_dirty": False,
                "build_timestamp_utc": "2026-07-14T00:00:00Z",
            }
        ),
        encoding="utf-8",
    )
    return source


def _write_v2_install(tmp_path: Path) -> tuple[Path, Path]:
    target = tmp_path / _RUNTIME.config_dir_name
    content = target / "get-physics-done"
    content.mkdir(parents=True)
    (content / "probe.md").write_text("probe\n", encoding="utf-8")
    source = _packaged_source(tmp_path)
    write_manifest(
        target,
        "9.9.9",
        runtime=_RUNTIME.runtime_name,
        install_scope="local",
        explicit_target=True,
        gpd_root=source,
    )
    return target, source


def test_install_provenance_reports_valid_source_projection_and_hashes(tmp_path: Path) -> None:
    target, source = _write_v2_install(tmp_path)

    check, report = _doctor_check_install_provenance(
        target,
        runtime=_RUNTIME.runtime_name,
        current_gpd_root=source,
    )

    assert check.status == CheckStatus.OK
    assert report.state == "ok"
    assert report.source_commit == "c" * 40
    assert report.projection_schema_version == 1
    assert report.tracked_file_count == 1
    assert report.mismatched_files == []


def test_install_provenance_fails_when_manifest_tracked_file_is_modified(tmp_path: Path) -> None:
    target, source = _write_v2_install(tmp_path)
    (target / "get-physics-done" / "probe.md").write_text("changed\n", encoding="utf-8")

    check, report = _doctor_check_install_provenance(
        target,
        runtime=_RUNTIME.runtime_name,
        current_gpd_root=source,
    )

    assert check.status == CheckStatus.FAIL
    assert report.state == "tampered"
    assert report.mismatched_files == ["get-physics-done/probe.md"]


def test_install_provenance_accepts_v1_manifest_as_legacy(tmp_path: Path) -> None:
    target = tmp_path / _RUNTIME.config_dir_name
    target.mkdir()
    (target / "gpd-file-manifest.json").write_text(
        json.dumps({"version": "1.2.2", "runtime": _RUNTIME.runtime_name, "files": {}}),
        encoding="utf-8",
    )

    check, report = _doctor_check_install_provenance(
        target,
        runtime=_RUNTIME.runtime_name,
        current_gpd_root=None,
    )

    assert check.status == CheckStatus.WARN
    assert report.state == "legacy_provenance"
    assert report.package_version == "1.2.2"
