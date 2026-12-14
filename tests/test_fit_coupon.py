"""Coupon parameter validation, geometry checks and export."""
import math

import pytest

from scripts.fit_coupon import (
    CouponSpec,
    build_pin,
    build_plate,
    generate,
    verify_coupon,
)
from scripts.geometry_check import GeometryError, check_mesh, check_solid


def test_default_spec_is_consistent():
    spec = CouponSpec()
    assert spec.hole_diameters_mm == (8.2, 8.4, 8.6, 8.8)
    assert spec.plate_width_mm == pytest.approx(3 * 22 + 16)
    assert len(spec.hole_centres()) == 4


@pytest.mark.parametrize(
    "kwargs",
    [
        {"pin_diameter_mm": 1.0},
        {"clearances_mm": ()},
        {"clearances_mm": (0.4, 0.2)},
        {"clearances_mm": (0.2, 0.2)},
        {"clearances_mm": (0.0,)},
        {"clearances_mm": (0.2, 5.0)},
        {"plate_thickness_mm": 1.0},
        {"pitch_mm": 8.0},
        {"margin_mm": 0.0},
        {"gauge_size_mm": 5.0},
    ],
)
def test_bad_specs_are_rejected(kwargs):
    with pytest.raises(ValueError):
        CouponSpec(**kwargs)


def test_holes_have_the_nominal_diameters():
    spec = CouponSpec()
    plate = build_plate(spec)
    pin = build_pin(spec)
    checks = verify_coupon(spec, plate, pin)
    assert set(checks) == {"20", "40", "60", "80"}
    for report in checks.values():
        assert report["inner_probe_volume_mm3"] < 0.05
        assert report["annulus_ratio"] == pytest.approx(1.0, abs=0.02)


def test_plate_volume_matches_hand_calculation():
    spec = CouponSpec()
    plate = build_plate(spec)
    thickness = spec.plate_thickness_mm
    expected = (
        (spec.plate_width_mm * spec.plate_depth_mm - 4 * spec.corner_radius_mm**2 + math.pi * spec.corner_radius_mm**2)
        * thickness
        - sum(math.pi / 4 * d**2 * thickness for d in spec.hole_diameters_mm)
        + spec.gauge_size_mm**2 * spec.gauge_height_mm
    )
    # labels remove a small, unmodelled volume; 2 % covers them
    assert plate.volume == pytest.approx(expected, rel=0.02)


def test_pin_dimensions_and_volume():
    spec = CouponSpec()
    pin = build_pin(spec)
    box = pin.bounding_box().size
    assert (box.X, box.Y, box.Z) == pytest.approx(
        (spec.pin_head_diameter_mm, spec.pin_head_diameter_mm, spec.pin_head_height_mm + spec.pin_length_mm),
        abs=1e-6,
    )
    expected = (
        math.pi / 4 * spec.pin_head_diameter_mm**2 * spec.pin_head_height_mm
        + math.pi / 4 * spec.pin_diameter_mm**2 * spec.pin_length_mm
    )
    assert pin.volume == pytest.approx(expected, rel=1e-6)


def test_export_writes_checked_artefacts(tmp_path):
    manifest = generate(tmp_path, CouponSpec(clearances_mm=(0.2, 0.4)))
    assert set(manifest["parts"]) == {"coupon_plate", "coupon_pin"}
    for entry in manifest["parts"].values():
        stl = tmp_path / entry["stl"]
        step = tmp_path / entry["step"]
        assert stl.stat().st_size > 0 and step.stat().st_size > 0
        assert len(entry["stl_sha256"]) == 64
        report = check_mesh(stl, build_volume=(256, 256, 256))
        assert report.watertight and report.bodies == 1
    assert (tmp_path / "manifest.json").exists()


def test_oversize_coupon_is_blocked_not_exported(tmp_path):
    spec = CouponSpec(clearances_mm=(0.2, 0.4, 0.6, 0.8), pitch_mm=80.0)
    with pytest.raises(GeometryError, match="exceeds build volume"):
        generate(tmp_path, spec, build_volume=(120, 120, 120))
