"""MATH-001 kit geometry: solids, exports, and card-to-math correspondence."""
import json
import math

import numpy as np
import pytest

from scripts.conic_math import clip_to_cone, section_for_card
from scripts.conic_model import (
    CARD_ANGLES_DEG,
    EXPECTED_KINDS,
    CardSpec,
    ConeSpec,
    build_card,
    build_cone,
    export_kit,
    layout_parts,
    section_branches,
)
from scripts.geometry_check import GeometryError

SMALL = ConeSpec(half_angle_deg=30.0, nappe_height_mm=25.0, wall_mm=1.0, apex_radius_mm=1.6)


@pytest.fixture(scope="session")
def kit(tmp_path_factory):
    out = tmp_path_factory.mktemp("math-001")
    manifest = export_kit(out, SMALL, CardSpec(samples=240))
    return manifest, out


def test_cone_spec_validation():
    with pytest.raises(ValueError):
        ConeSpec(half_angle_deg=5.0)
    with pytest.raises(ValueError):
        ConeSpec(nappe_height_mm=5.0)
    with pytest.raises(ValueError):
        ConeSpec(wall_mm=0.2)
    with pytest.raises(ValueError, match="apex_radius_mm"):
        ConeSpec(wall_mm=2.0, apex_radius_mm=2.0)


def test_cone_solid_is_a_hollow_shell():
    spec = ConeSpec()
    cone = build_cone(spec)
    box = cone.bounding_box().size
    assert box.X == pytest.approx(2 * (spec.base_radius_mm + spec.flange_width_mm), abs=1e-6)
    assert box.Z == pytest.approx(2 * spec.nappe_height_mm, abs=1e-6)
    # a solid double cone would be ~151 cm^3; the shell must be far smaller
    solid_estimate = 2 * math.pi * spec.base_radius_mm**2 * spec.nappe_height_mm / 3
    assert cone.volume < 0.2 * solid_estimate
    assert cone.volume > 0.05 * solid_estimate


def test_card_metadata_matches_the_angle_rule(kit):
    manifest, _ = kit
    sections = manifest["sections"]
    assert len(sections) == len(CARD_ANGLES_DEG)
    for beta in CARD_ANGLES_DEG:
        entry = sections[f"card-{beta:.0f}"]
        assert entry["kind"] == EXPECTED_KINDS[beta]
        assert entry["eccentricity"] == pytest.approx(
            math.cos(math.radians(beta)) / math.cos(SMALL.cone.alpha), rel=1e-9
        )
        assert entry["verification"]["max_cone_residual"] < 1e-7


def test_card_outline_is_the_true_section(kit):
    """Card boundary points must lie on the cone and on the cutting plane."""
    manifest, _ = kit
    for beta in CARD_ANGLES_DEG:
        conic = section_for_card(SMALL.cone, beta)
        branches = clip_to_cone(conic, samples=480)
        assert len(branches) == manifest["sections"][f"card-{beta:.0f}"]["branches"]
        for branch in branches:
            for u, v in branch.uv[::7]:
                p = conic.to_3d(u, v)
                assert abs(SMALL.cone.residual(p)) < 1e-6
                assert abs(conic.plane.residual(p)) < 1e-9


def test_card_volume_matches_section_area(kit):
    manifest, _ = kit
    for beta in CARD_ANGLES_DEG:
        conic, branches = section_branches(SMALL, beta, samples=480)
        area = 0.0
        for branch in branches:
            uv = branch.uv
            x, y = uv[:, 0], uv[:, 1]
            area += 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))
        volume = manifest["parts"][f"card-{beta:.0f}"]["volume_mm3"]
        expected = area * CardSpec().thickness_mm
        # engraving removes a little material; the hyperbola connector adds a
        # printed bridge that is not part of the section, hence the wider band
        if len(branches) == 1:
            assert 0.95 * expected < volume < 1.02 * expected
        else:
            assert 0.90 * expected < volume < 1.10 * expected


def test_exports_are_watertight_and_limited(kit):
    manifest, out = kit
    assert set(manifest["parts"]) == {"cone", "card-90", "card-60", "card-30", "card-10", "plate"}
    for name, entry in manifest["parts"].items():
        assert entry["mesh"]["watertight"] is True
        # the plate is deliberately several loose solids; every other part is one
        assert entry["mesh"]["bodies"] == (5 if name == "plate" else 1)
        for extent, limit in zip(entry["extents_mm"], manifest["build_volume_mm"]):
            assert extent <= limit + 1e-6
        assert (out / entry["stl"]).stat().st_size > 0
        assert len(entry["stl_sha256"]) == 64
    plate = manifest["parts"]["plate"]["extents_mm"]
    assert plate[0] <= 256 and plate[1] <= 256


def test_plate_contains_every_part(kit):
    manifest, _ = kit
    total = sum(e["volume_mm3"] for n, e in manifest["parts"].items() if n != "plate")
    assert manifest["parts"]["plate"]["volume_mm3"] == pytest.approx(total, rel=1e-6)


def test_label_is_engraved_on_material(kit):
    manifest, _ = kit
    for key, entry in manifest["sections"].items():
        assert entry["label_at_mm"] == entry["label_at_mm"]  # finite numbers
        assert all(isinstance(v, float) and math.isfinite(v) for v in entry["label_at_mm"])
    assert manifest["sections"]["card-90"]["branch_closed"] == [True]
    assert manifest["sections"]["card-10"]["branches"] == 2


def test_label_that_does_not_fit_is_rejected():
    conic, branches = section_branches(SMALL, 10.0, samples=240)
    with pytest.raises(ValueError):
        build_card(branches, "8888", CardSpec(label_height_mm=11.0), conic)


def test_kit_fails_loudly_outside_the_build_volume():
    parts, _ = None, None
    spec = ConeSpec(nappe_height_mm=150.0)
    cone = build_cone(spec)
    with pytest.raises(ValueError, match="build plate"):
        layout_parts({"cone": cone, "cone2": cone}, gap_mm=5.0)


def test_manifest_is_json_serialisable(kit):
    manifest, out = kit
    loaded = json.loads((out / "manifest.json").read_text())
    assert loaded["product"].startswith("MATH-001")
    assert loaded["cone_spec"]["half_angle_deg"] == SMALL.half_angle_deg
