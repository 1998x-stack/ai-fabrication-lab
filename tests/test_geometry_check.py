import math

import pytest
import trimesh
from build123d import Box, export_stl

from scripts.geometry_check import (
    GeometryError,
    check_extents,
    check_mesh,
    check_pair,
    check_solid,
    main,
)


def cube(size: float = 20.0):
    return Box(size, size, size)


def test_valid_solid_reports_true_volume():
    report = check_solid(cube(20), "cube")
    assert report.is_valid
    assert math.isclose(report.volume_mm3, 8000.0, rel_tol=1e-6)
    assert report.extents_mm == (20.0, 20.0, 20.0)
    assert report.fits_build_volume


def test_oversize_part_is_rejected():
    with pytest.raises(GeometryError, match="exceeds build volume"):
        check_solid(cube(20), "cube", build_volume=(10, 10, 10))


def test_empty_extent_is_rejected():
    with pytest.raises(GeometryError, match="non-positive extent"):
        check_extents((10, 0, 10), build_volume=(256, 256, 256))


def test_nan_extent_is_rejected():
    with pytest.raises(GeometryError, match="non-positive extent"):
        check_extents((10, float("nan"), 10), build_volume=(256, 256, 256))


def test_watertight_stl_passes(tmp_path):
    stl = tmp_path / "cube.stl"
    assert export_stl(cube(20), stl)
    report = check_mesh(stl, "cube")
    assert report.watertight and report.winding_consistent
    assert report.bodies == 1
    assert math.isclose(report.volume_mm3, 8000.0, rel_tol=1e-3)
    assert report.euler_number == 2  # genus 0 closed surface


def test_open_mesh_is_rejected(tmp_path):
    mesh = trimesh.creation.box()
    mesh.faces = mesh.faces[:-1]  # remove one cap triangle -> hole
    stl = tmp_path / "open.stl"
    mesh.export(stl)
    with pytest.raises(GeometryError, match="not watertight"):
        check_mesh(stl, "open")


def test_inverted_mesh_is_rejected(tmp_path):
    mesh = trimesh.creation.box()
    mesh.invert()
    stl = tmp_path / "inverted.stl"
    mesh.export(stl)
    with pytest.raises(GeometryError, match="volume"):
        check_mesh(stl, "inverted")


def test_pair_checks_solid_and_export(tmp_path):
    stl = tmp_path / "cube.stl"
    assert export_stl(cube(20), stl)
    report = check_pair(cube(20), stl, "cube")
    assert report["solid"]["volume_mm3"] == pytest.approx(8000.0, rel=1e-6)
    assert report["mesh"]["watertight"] is True


def test_cli_reports_json_and_exit_codes(tmp_path, capsys):
    good = tmp_path / "cube.stl"
    assert export_stl(cube(20), good)
    assert main([str(good)]) == 0
    out = capsys.readouterr().out
    assert '"ok": true' in out

    bad = tmp_path / "open.stl"
    mesh = trimesh.creation.box()
    mesh.faces = mesh.faces[:-1]
    mesh.export(bad)
    assert main([str(bad)]) == 1
    assert '"ok": false' in capsys.readouterr().out
