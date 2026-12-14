"""MATH-001: parametric double-cone teaching kit.

Parts produced (all millimetres, exported separately as STEP and STL):

* ``cone``       hollow double cone, apex truncation, base flange
* ``card-<deg>`` one planar cross-section of the solid cone per plane angle,
                 thickness 3 mm, engraved angle label
* ``plate``      every part laid out inside the machine build volume

Design rules that come from the specification, not from taste:

* The card outline is the *true* intersection of the finite cone with the
  cutting plane, so the closing edge of an open conic is the cone's end face,
  not an invented chord.
* A hyperbola needs both branches; the two branch sections are joined by a
  printed connector that is not part of the section and is labelled as such
  in the documentation.
* The apex is truncated. A zero-radius apex cannot be printed or moulded and
  would collapse, so the truncation radius is an explicit parameter.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

import numpy as np
from build123d import (
    Axis,
    BuildLine,
    BuildPart,
    BuildSketch,
    Compound,
    Cylinder,
    Face,
    Plane,
    Polyline,
    Pos,
    Rectangle,
    Rot,
    export_step,
    export_stl,
    extrude,
    make_face,
    revolve,
)

from scripts.conic_math import (
    Branch,
    ConicSection,
    DoubleCone,
    clip_to_cone,
    section_for_card,
    verify_section,
)
from scripts.geometry_check import check_mesh, check_solid
from scripts.labels import label_sketch, text_width

CARD_ANGLES_DEG: tuple[float, ...] = (90.0, 60.0, 30.0, 10.0)
EXPECTED_KINDS = {90.0: "circle", 60.0: "ellipse", 30.0: "parabola", 10.0: "hyperbola"}
BUILD_VOLUME_MM = (256.0, 256.0, 256.0)


# --------------------------------------------------------------------------- #
# Parameters
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ConeSpec:
    """Geometry of the printed double cone."""

    half_angle_deg: float = 30.0
    nappe_height_mm: float = 60.0
    wall_mm: float = 1.2
    apex_radius_mm: float = 2.0
    flange_width_mm: float = 1.5
    flange_height_mm: float = 3.0

    def __post_init__(self) -> None:
        if not 15.0 <= self.half_angle_deg <= 60.0:
            raise ValueError("half_angle_deg outside the printable/teachable range [15, 60]")
        if not 20.0 <= self.nappe_height_mm <= 150.0:
            raise ValueError("nappe_height_mm outside the printable range [20, 150]")
        if not 0.8 <= self.wall_mm <= 3.0:
            raise ValueError("wall_mm must be within [0.8, 3.0]")
        if not 1.0 <= self.apex_radius_mm <= 6.0:
            raise ValueError("apex_radius_mm must be within [1.0, 6.0]")
        if self.wall_radial_mm >= self.apex_radius_mm - 0.4:
            raise ValueError(
                "apex_radius_mm must exceed the radial wall thickness by 0.4 mm; "
                f"wall_radial={self.wall_radial_mm:.3f} mm"
            )
        if not 0.5 <= self.flange_width_mm <= 6.0:
            raise ValueError("flange_width_mm must be within [0.5, 6.0]")
        if not 1.0 <= self.flange_height_mm <= 8.0:
            raise ValueError("flange_height_mm must be within [1.0, 8.0]")

    @property
    def cone(self) -> DoubleCone:
        return DoubleCone(self.half_angle_deg, self.nappe_height_mm)

    @property
    def wall_radial_mm(self) -> float:
        """Wall thickness measured horizontally (wall / cos(alpha))."""
        return self.wall_mm / math.cos(self.cone.alpha)

    @property
    def base_radius_mm(self) -> float:
        return self.cone.base_radius_mm

    @property
    def apex_z_mm(self) -> float:
        return self.apex_radius_mm / self.cone.slope


@dataclass(frozen=True)
class CardSpec:
    thickness_mm: float = 3.0
    label_height_mm: float = 5.0
    label_stroke_mm: float = 0.7
    label_depth_mm: float = 0.5
    connector_width_mm: float = 4.0
    connector_overlap_mm: float = 2.0
    samples: int = 480

    def __post_init__(self) -> None:
        if not 1.5 <= self.thickness_mm <= 6.0:
            raise ValueError("thickness_mm must be within [1.5, 6.0]")
        if not 2.0 <= self.label_height_mm <= 12.0:
            raise ValueError("label_height_mm must be within [2.0, 12.0]")
        if not 0.4 <= self.label_stroke_mm <= 1.5:
            raise ValueError("label_stroke_mm must be within [0.4, 1.5]")
        if self.label_stroke_mm >= self.label_height_mm / 4:
            raise ValueError("label_stroke_mm must stay below height / 4 for legibility")
        if not 0.2 <= self.label_depth_mm <= self.thickness_mm / 2:
            raise ValueError("label_depth_mm must be within [0.2, thickness/2]")
        if not 2.0 <= self.connector_width_mm <= 10.0:
            raise ValueError("connector_width_mm must be within [2.0, 10.0]")


# --------------------------------------------------------------------------- #
# Solid build
# --------------------------------------------------------------------------- #
def build_cone(spec: ConeSpec):
    """Hollow double cone with a truncated apex and a ring flange at the base."""
    cone = spec.cone
    radius = spec.base_radius_mm
    height = spec.nappe_height_mm
    apex_r = spec.apex_radius_mm
    apex_z = spec.apex_z_mm
    wall = spec.wall_radial_mm

    profile = [
        (radius, -height),
        (apex_r, -apex_z),
        (apex_r, apex_z),
        (radius, height),
        (radius - wall, height),
        (apex_r - wall, apex_z),
        (apex_r - wall, -apex_z),
        (radius - wall, -height),
    ]
    with BuildPart() as part:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline(*profile, close=True)
            make_face()
        revolve(axis=Axis.Z)

    fw, fh = spec.flange_width_mm, spec.flange_height_mm
    flange = Pos(0, 0, -height + fh / 2) * (
        Cylinder(radius + fw, fh) - Cylinder(radius - wall - 0.01, fh + 0.2)
    )
    return part.part + flange


def section_branches(cone_spec: ConeSpec, beta_deg: float, samples: int = 720) -> tuple[ConicSection, list[Branch]]:
    conic = section_for_card(cone_spec.cone, beta_deg)
    branches = clip_to_cone(conic, samples=samples)
    if not branches:
        raise ValueError(f"beta={beta_deg}: section is empty inside the finite cone")
    return conic, branches


def _branch_face(branch: Branch) -> Face:
    """Closed planar face of one branch: curve plus, for open branches, the end-face chord."""
    pts = [(float(u), float(v)) for u, v in branch.uv]
    with BuildSketch() as sketch:
        with BuildLine():
            Polyline(*pts, close=True)
        make_face()
    return sketch.sketch.face()


def _connector(branch_a: Branch, branch_b: Branch, width: float, overlap: float):
    """Rectangle joining the two hyperbola branches, shortest distance pair."""
    best: tuple[float, np.ndarray | None, np.ndarray | None] = (math.inf, None, None)
    for pa in branch_a.uv:
        d = np.linalg.norm(branch_b.uv - pa, axis=1)
        i = int(np.argmin(d))
        if float(d[i]) < best[0]:
            best = (float(d[i]), pa, branch_b.uv[i])
    distance, pa, pb = best
    if pa is None or pb is None or not math.isfinite(distance):
        raise ValueError("cannot connect branches: no finite separation")
    angle = math.degrees(math.atan2(float(pb[1] - pa[1]), float(pb[0] - pa[0])))
    length = distance + 2 * overlap
    centre = ((float(pa[0]) + float(pb[0])) / 2, (float(pa[1]) + float(pb[1])) / 2)
    return Pos(centre[0], centre[1]) * Rot(Z=angle) * Rectangle(length, width)


def _point_in_polygon(polygon: np.ndarray, point: tuple[float, float]) -> bool:
    """Even-odd ray cast; deterministic and dependency free."""
    x, y = point
    inside = False
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            t = (y - y1) / (y2 - y1)
            if x < x1 + t * (x2 - x1):
                inside = not inside
    return inside


def _label_placement(polygon: np.ndarray, width: float, height: float, margin: float = 0.8):
    """Scan for a spot where the whole label sits on material with a margin."""
    x_min, y_min = polygon.min(axis=0)
    x_max, y_max = polygon.max(axis=0)
    if x_max - x_min <= width + 2 * margin or y_max - y_min <= height + 2 * margin:
        raise ValueError("section is too small for the requested label")
    xs = np.linspace(x_min + width / 2 + margin, x_max - width / 2 - margin, 41)
    ys = np.linspace(y_min + height / 2 + margin, y_max - height / 2 - margin, 41)
    centroid = polygon.mean(axis=0)
    centres = sorted(
        ((float(x), float(y)) for y in ys for x in xs),
        key=lambda c: (c[0] - centroid[0]) ** 2 + (c[1] - centroid[1]) ** 2,
    )
    for cx, cy in centres:
        corners = [
            (cx + fx * (width / 2 + margin), cy + fy * (height / 2 + margin))
            for fx in (-1.0, 0.0, 1.0)
            for fy in (-1.0, 0.0, 1.0)
        ]
        if all(_point_in_polygon(polygon, c) for c in corners):
            return cx, cy
    raise ValueError("no position inside the section fits the label with margin")


def build_card(
    branch_list: Sequence[Branch],
    label: str,
    spec: CardSpec,
    conic: ConicSection,
):
    """Extrude the section into a card with an engraved angle label."""
    if not branch_list:
        raise ValueError("a card needs at least one branch")
    solids = [extrude(_branch_face(b), amount=spec.thickness_mm) for b in branch_list]
    if len(solids) > 1:
        largest = sorted(range(len(branch_list)), key=lambda i: -len(branch_list[i]))
        bridge = extrude(
            _connector(
                branch_list[largest[0]],
                branch_list[largest[1]],
                spec.connector_width_mm,
                spec.connector_overlap_mm,
            ),
            amount=spec.thickness_mm,
        )
        solids.append(bridge)
    card = solids[0]
    for extra in solids[1:]:
        card = card + extra

    width = text_width(label, spec.label_height_mm, spec.label_stroke_mm)
    height = spec.label_height_mm + spec.label_stroke_mm
    target = max(branch_list, key=lambda b: len(b)).uv
    cx, cy = _label_placement(target, width, height)
    glyphs = label_sketch(
        label,
        height_mm=spec.label_height_mm,
        stroke_mm=spec.label_stroke_mm,
        origin=(cx - width / 2, cy - height / 2),
    )
    pocket = Pos(0, 0, spec.thickness_mm - spec.label_depth_mm) * extrude(
        glyphs, amount=spec.label_depth_mm
    )
    # Self-check: the engraved volume must equal the glyph area times depth.
    # A shortfall means the label hung over the section edge and was only
    # partially cut, which would print as a broken glyph.
    expected = float(glyphs.area) * spec.label_depth_mm
    cut_volume = float((card & pocket).volume)
    if expected <= 0 or cut_volume < 0.98 * expected:
        raise ValueError(
            f"label {label!r} was only {cut_volume / max(expected, 1e-9):.1%} engraved; "
            "move it onto the section"
        )
    return card - pocket, (cx, cy)


def build_kit(
    spec: ConeSpec,
    card_spec: CardSpec,
    angles: Sequence[float] = CARD_ANGLES_DEG,
) -> tuple[dict[str, object], dict[str, dict]]:
    """Build every part; returns the parts, section metadata and label positions."""
    parts: dict[str, object] = {"cone": build_cone(spec)}
    metadata: dict[str, dict] = {}
    for beta in angles:
        conic, branches = section_branches(spec, beta, samples=card_spec.samples)
        expected = EXPECTED_KINDS.get(beta)
        if expected is not None and conic.kind != expected:
            raise ValueError(
                f"beta={beta}: expected {expected} from the angle rule, analytic result is {conic.kind}"
            )
        label = f"{beta:.0f}"
        card, label_xy = build_card(branches, label, card_spec, conic)
        parts[f"card-{label}"] = card
        metadata[f"card-{label}"] = {
            "beta_deg": beta,
            "kind": conic.kind,
            "eccentricity": round(conic.eccentricity, 12),
            "plane_offset_mm": round(conic.plane.offset_mm, 6),
            "semi_major_mm": round(conic.semi_major_mm, 6),
            "semi_minor_mm": round(conic.semi_minor_mm, 6),
            "focal_parameter_mm": round(conic.focal_parameter_p, 6),
            "branches": len(branches),
            "branch_closed": [bool(b.closed) for b in branches],
            "branch_ends_on_face": [[bool(x) for x in b.ends_on_face] for b in branches],
            "label_at_mm": [round(float(label_xy[0]), 3), round(float(label_xy[1]), 3)],
            "verification": verify_section(conic, samples=720),
        }
    return parts, metadata


# --------------------------------------------------------------------------- #
# Export
# --------------------------------------------------------------------------- #
def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def layout_parts(parts: dict[str, object], gap_mm: float = 5.0) -> Compound:
    """Shelf-pack parts into one compound that fits the build volume."""
    items = sorted(parts.items(), key=lambda kv: -float(kv[1].bounding_box().size.X))
    limit_x, limit_y, _ = BUILD_VOLUME_MM
    placed = []
    cursor_x = cursor_y = row_height = 0.0
    for name, part in items:
        size = part.bounding_box().size
        if size.X > limit_x or size.Y > limit_y:
            raise ValueError(f"{name} does not fit the build plate on its own")
        if cursor_x + size.X > limit_x and cursor_x > 0:
            cursor_x = 0.0
            cursor_y += row_height + gap_mm
            row_height = 0.0
        box = part.bounding_box()
        placed.append(Pos(cursor_x - box.min.X, cursor_y - box.min.Y) * part)
        cursor_x += size.X + gap_mm
        row_height = max(row_height, size.Y)
    if cursor_y + row_height > limit_y:
        raise ValueError("parts do not fit the build plate; reduce sizes or split the job")
    return Compound(children=placed)


def export_kit(
    out_dir: Path,
    spec: ConeSpec | None = None,
    card_spec: CardSpec | None = None,
    angles: Sequence[float] = CARD_ANGLES_DEG,
    plate: bool = True,
) -> dict:
    spec = spec or ConeSpec()
    card_spec = card_spec or CardSpec()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    parts, metadata = build_kit(spec, card_spec, angles)
    if plate:
        parts["plate"] = layout_parts(parts)

    manifest: dict = {
        "product": "MATH-001 conic sections teaching kit",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "cone_spec": asdict(spec),
        "card_spec": asdict(card_spec),
        "build_volume_mm": BUILD_VOLUME_MM,
        "sections": metadata,
        "parts": {},
    }
    for name, part in parts.items():
        step_path = out_dir / f"{name}.step"
        stl_path = out_dir / f"{name}.stl"
        if not export_step(part, str(step_path)):
            raise RuntimeError(f"{name}: STEP export failed")
        if not export_stl(part, str(stl_path), tolerance=0.02, angular_tolerance=0.15):
            raise RuntimeError(f"{name}: STL export failed")
        solid_report = check_solid(part, name, BUILD_VOLUME_MM)
        mesh_report = check_mesh(stl_path, name, BUILD_VOLUME_MM)
        manifest["parts"][name] = {
            "step": step_path.name,
            "stl": stl_path.name,
            "step_sha256": _sha256(step_path),
            "stl_sha256": _sha256(stl_path),
            "volume_mm3": solid_report.volume_mm3,
            "extents_mm": list(solid_report.extents_mm),
            "mesh": asdict(mesh_report),
        }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the MATH-001 conic kit")
    parser.add_argument("--out", type=Path, default=Path("build/math-001"))
    parser.add_argument("--half-angle", type=float, default=30.0)
    parser.add_argument("--nappe-height", type=float, default=60.0)
    parser.add_argument("--wall", type=float, default=1.2)
    parser.add_argument("--no-plate", action="store_true")
    args = parser.parse_args(argv)
    spec = ConeSpec(
        half_angle_deg=args.half_angle,
        nappe_height_mm=args.nappe_height,
        wall_mm=args.wall,
    )
    manifest = export_kit(args.out, spec, plate=not args.no_plate)
    for name, entry in manifest["parts"].items():
        print(f"{name:>14}: {entry['volume_mm3']:>10.1f} mm3  extents {entry['extents_mm']}")
    print(f"manifest: {args.out / 'manifest.json'}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
