"""Geometry validation for exported CAD parts.

Scope: reject geometry that is mathematically invalid, empty, or outside a
declared build volume. These checks say nothing about printability
(overhangs, islands, wall thickness); that requires a human slicer review,
which this module cannot and does not replace.

All lengths are millimetres, as exported by build123d (`export_step` uses
`Unit.MM`, STL carries no units and is treated as mm by convention).
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence

import trimesh

# Documented build volume of the A1-class machine the project targets; overridable.
DEFAULT_BUILD_VOLUME_MM: tuple[float, float, float] = (256.0, 256.0, 256.0)
MIN_VOLUME_MM3 = 1.0
SIZE_TOL_MM = 1e-6


class GeometryError(ValueError):
    """A hard geometry check failed."""


@dataclass(frozen=True)
class SolidReport:
    name: str
    is_valid: bool
    volume_mm3: float
    extents_mm: tuple[float, float, float]
    fits_build_volume: bool


@dataclass(frozen=True)
class MeshReport:
    name: str
    watertight: bool
    winding_consistent: bool
    volume_mm3: float
    extents_mm: tuple[float, float, float]
    bodies: int
    euler_number: int
    faces: int
    vertices: int


def check_extents(
    extents: Sequence[float],
    build_volume: Sequence[float] = DEFAULT_BUILD_VOLUME_MM,
    name: str = "part",
) -> bool:
    """Return True when all extents fit the build volume, else raise."""
    if len(extents) != 3 or len(build_volume) != 3:
        raise GeometryError("extents and build volume need 3 components")
    for axis, (size, limit) in enumerate(zip(extents, build_volume)):
        if not math.isfinite(size) or size <= 0:
            raise GeometryError(f"{name}: non-positive extent on axis {axis}: {size}")
        if size > limit + SIZE_TOL_MM:
            raise GeometryError(
                f"{name}: extent {size:.3f} mm on axis {axis} exceeds build volume {limit:.3f} mm"
            )
    return True


def check_solid(
    solid,
    name: str = "solid",
    build_volume: Sequence[float] = DEFAULT_BUILD_VOLUME_MM,
) -> SolidReport:
    """Validate a build123d solid: valid B-rep, positive volume, fits build volume."""
    if not solid.is_valid:
        raise GeometryError(f"{name}: B-rep reported invalid by OpenCascade")
    volume = float(solid.volume)
    if not math.isfinite(volume) or volume < MIN_VOLUME_MM3:
        raise GeometryError(f"{name}: volume {volume:.6f} mm^3 is not usable")
    box = solid.bounding_box()
    extents = tuple(round(float(v), 6) for v in (box.size.X, box.size.Y, box.size.Z))
    check_extents(extents, build_volume, name)
    return SolidReport(name, True, round(volume, 3), extents, True)


def load_mesh(path: Path) -> trimesh.Trimesh:
    """Load an STL for inspection without repairing it.

    `process=True` (trimesh's default) also fills holes and can flip normals,
    which would hide exactly the defects this module exists to catch. So the
    mesh is loaded unprocessed and only vertex merging is applied: STL stores
    every triangle independently, and without merging each facet edge looks
    like a boundary. Hole filling, normal repair and boolean repair are never
    applied here.
    """
    mesh = trimesh.load(str(path), force="mesh", process=False)
    if not isinstance(mesh, trimesh.Trimesh):
        raise GeometryError(f"{path}: expected a single triangle mesh")
    mesh.merge_vertices(merge_tex=True, merge_norm=True)
    return mesh


def count_bodies(mesh: trimesh.Trimesh) -> int:
    """Count connected triangle-groups without repairing the mesh.

    `Trimesh.split` calls repair on watertight=false meshes, which would mask
    defects; face-adjacency components are a read-only proxy for bodies.
    """
    if len(mesh.face_adjacency) == 0:
        return 1 if len(mesh.faces) > 0 else 0
    return len(trimesh.graph.connected_components(mesh.face_adjacency, min_len=1))


def check_mesh(
    path: Path,
    name: str | None = None,
    build_volume: Sequence[float] = DEFAULT_BUILD_VOLUME_MM,
) -> MeshReport:
    """Validate a triangulated export: watertight, consistent winding, positive volume."""
    name = name or Path(path).name
    mesh = load_mesh(Path(path))
    if not mesh.is_watertight:
        raise GeometryError(f"{name}: mesh is not watertight")
    if not mesh.is_winding_consistent:
        raise GeometryError(f"{name}: mesh winding is inconsistent")
    volume = float(mesh.volume)
    if not math.isfinite(volume) or volume <= 0:
        raise GeometryError(f"{name}: mesh volume {volume:.3f} is not positive")
    report = MeshReport(
        name=name,
        watertight=True,
        winding_consistent=True,
        volume_mm3=round(volume, 3),
        extents_mm=tuple(round(float(v), 6) for v in mesh.extents),
        bodies=count_bodies(mesh),
        euler_number=int(mesh.euler_number),
        faces=int(len(mesh.faces)),
        vertices=int(len(mesh.vertices)),
    )
    check_extents(report.extents_mm, build_volume, name)
    return report


def check_pair(solid, stl_path: Path, name: str) -> dict:
    """Check a solid and its STL export, and that the STL stayed within size tolerance."""
    solid_report = check_solid(solid, name)
    mesh_report = check_mesh(stl_path, name)
    for axis, (a, b) in enumerate(zip(solid_report.extents_mm, mesh_report.extents_mm)):
        if abs(a - b) > 1e-3:
            raise GeometryError(
                f"{name}: STL extent {b:.4f} mm differs from solid {a:.4f} mm on axis {axis}"
            )
    return {"solid": asdict(solid_report), "mesh": asdict(mesh_report)}


def _summarise(paths: Iterable[Path], build_volume: Sequence[float]) -> dict:
    results = {}
    for path in paths:
        results[str(path)] = asdict(check_mesh(path, build_volume=build_volume))
    return results


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("stl", nargs="+", type=Path, help="STL files to inspect")
    parser.add_argument(
        "--build-volume",
        nargs=3,
        type=float,
        default=list(DEFAULT_BUILD_VOLUME_MM),
        metavar=("X", "Y", "Z"),
    )
    args = parser.parse_args(argv)
    try:
        report = _summarise(args.stl, args.build_volume)
    except GeometryError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 1
    print(json.dumps({"ok": True, "build_volume_mm": args.build_volume, "parts": report}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
