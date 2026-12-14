"""Mathematical correctness of the MATH-001 conic sections.

Every assertion here compares an analytic prediction with a computed value;
nothing is asserted from a hard-coded table of results.
"""
import math

import numpy as np
import pytest

from scripts.conic_math import (
    ConicSection,
    CuttingPlane,
    DoubleCone,
    clip_to_cone,
    max_offset_for_cone,
    section_for_card,
    verify_section,
)

CONE = DoubleCone(half_angle_deg=30.0, nappe_height_mm=60.0)
CARD_ANGLES = {90.0: "circle", 60.0: "ellipse", 30.0: "parabola", 10.0: "hyperbola"}


def test_surface_equation_matches_parameters():
    assert CONE.slope == pytest.approx(math.tan(math.radians(30)))
    assert CONE.base_radius_mm == pytest.approx(34.64101615137754)
    # a point on the surface: radius = z * tan(alpha)
    on_surface = (CONE.radius_at(45.0), 0.0, 45.0)
    assert CONE.residual(on_surface) == pytest.approx(0.0, abs=1e-12)
    assert CONE.residual((40, 0, 46)) > 0  # outside the surface
    assert CONE.residual((10, 0, 30)) < 0  # inside the solid cone (r(z=30) = 17.3)
    assert CONE.inside_height((0, 0, 60.0 - 1e-9))
    assert not CONE.inside_height((0, 0, 60.1))


@pytest.mark.parametrize("beta,kind", sorted(CARD_ANGLES.items()))
def test_classification_follows_geometry(beta, kind):
    conic = section_for_card(CONE, beta)
    assert conic.kind == kind


def test_classification_rejects_impossible_parameters():
    with pytest.raises(ValueError):
        DoubleCone(half_angle_deg=0.0)
    with pytest.raises(ValueError):
        CuttingPlane(beta_deg=0.0, offset_mm=10.0)
    with pytest.raises(ValueError):
        CuttingPlane(beta_deg=45.0, offset_mm=0.0)


@pytest.mark.parametrize("beta", [90.0, 75.0, 60.0, 45.0, 31.0, 29.0, 10.0])
def test_eccentricity_matches_closed_form(beta):
    conic = section_for_card(CONE, beta)
    expected = math.cos(math.radians(beta)) / math.cos(CONE.alpha)
    assert conic.eccentricity == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize("beta", sorted(CARD_ANGLES))
def test_section_points_lie_on_cone_and_plane(beta):
    conic = section_for_card(CONE, beta)
    report = verify_section(conic, samples=720)
    assert report["max_cone_residual"] < 1e-7
    assert report["max_plane_residual"] < 1e-12
    assert report["max_quadratic_residual"] < 1e-7
    assert report["points"] > 100


def test_circle_radius_matches_analytic_formula():
    conic = section_for_card(CONE, 90.0)
    # for a horizontal plane at height d: r = d * tan(alpha)
    expected = conic.plane.offset_mm * CONE.slope
    assert conic.semi_major_mm == pytest.approx(expected, rel=1e-12)
    assert conic.semi_minor_mm == pytest.approx(expected, rel=1e-12)
    assert conic.focal_distance_mm == 0.0


def test_ellipse_focal_property():
    conic = section_for_card(CONE, 60.0)
    f1, f2 = conic.foci_uv()
    F1, F2 = conic.to_3d(*f1), conic.to_3d(*f2)
    points = np.vstack([conic.to_3d(u, v) for branch in clip_to_cone(conic) for u, v in branch.uv])
    sums = np.linalg.norm(points - F1, axis=1) + np.linalg.norm(points - F2, axis=1)
    assert np.abs(sums - 2 * conic.semi_major_mm).max() < 1e-6


def test_hyperbola_focal_property_both_branches():
    conic = section_for_card(CONE, 10.0)
    branches = clip_to_cone(conic, samples=1440)
    assert len(branches) == 2
    f1, f2 = conic.foci_uv()
    F1, F2 = conic.to_3d(*f1), conic.to_3d(*f2)
    for branch in branches:
        points = np.array([conic.to_3d(u, v) for u, v in branch.uv])
        diff = np.abs(
            np.linalg.norm(points - F1, axis=1) - np.linalg.norm(points - F2, axis=1)
        )
        assert np.abs(diff - 2 * conic.semi_major_mm).max() < 1e-6


def test_parabola_focus_directrix_property():
    conic = section_for_card(CONE, 30.0)
    focus = conic.to_3d(*conic.focus_uv())
    direction = conic.axis_direction_uv
    directrix_point = conic.directrix_point_uv()
    branch = clip_to_cone(conic)[0]
    points = np.array([conic.to_3d(u, v) for u, v in branch.uv])
    to_focus = np.linalg.norm(points - focus, axis=1)
    # distance to a line = projection of (point - line point) on the line normal,
    # and the line normal is the parabola axis inside the cutting plane
    to_directrix = np.abs((branch.uv - directrix_point) @ direction)
    assert np.abs(to_focus - to_directrix).max() < 1e-6


def test_hyperbola_needs_both_nappes():
    """At 20 degrees the far branch falls outside a 60 mm nappe - a real limit."""
    conic = ConicSection.build(CONE, CuttingPlane(20.0, 0.55 * max_offset_for_cone(CONE, 20.0)))
    assert conic.kind == "hyperbola"
    assert len(clip_to_cone(conic, samples=1440)) == 1
    near_axis = section_for_card(CONE, 10.0)
    assert len(clip_to_cone(near_axis, samples=1440)) == 2


def test_plane_through_apex_is_degenerate():
    with pytest.raises(ValueError):
        ConicSection.build(CONE, CuttingPlane(45.0, 0.0))


def test_closed_sections_stay_inside_the_nappe():
    for beta in (90.0, 60.0):
        conic = section_for_card(CONE, beta)
        branches = clip_to_cone(conic, samples=720)
        assert len(branches) == 1 and branches[0].closed
        z = np.abs([conic.to_3d(u, v)[2] for u, v in branches[0].uv])
        assert z.max() <= 0.92 * CONE.nappe_height_mm + 1e-9


def test_open_sections_end_on_the_nappe_faces():
    for beta in (30.0, 10.0):
        conic = section_for_card(CONE, beta)
        branches = clip_to_cone(conic, samples=720)
        for branch in branches:
            assert not branch.closed
            assert all(branch.ends_on_face), branch.ends_on_face


def test_max_offset_matches_brute_force():
    for beta in (90.0, 60.0, 30.0, 10.0):
        analytic = max_offset_for_cone(CONE, beta)
        n = CuttingPlane(beta, 1.0).normal
        theta = np.linspace(0, 2 * math.pi, 7201)
        best = 0.0
        for sign in (-1.0, 1.0):
            z = sign * CONE.nappe_height_mm
            r = CONE.radius_at(z)
            points = np.column_stack([r * np.cos(theta), r * np.sin(theta), np.full_like(theta, z)])
            best = max(best, float((points @ n).max()))
        assert analytic == pytest.approx(best, rel=1e-4)
