"""Fit coupon: a printed check of nominal diametral clearance.

The coupon is a plate with one through-hole per nominal clearance plus a 20 mm
gauge boss, and a matching pin. Both features are printed on the *same*
machine, so the coupon measures the *relative* fit the printer produces; it
does not measure absolute accuracy. Absolute error must be measured separately
with calipers on the gauge boss and on the calibration cube.

Nominal clearances are design intent. What the printer actually delivers is
unknown until the coupon is printed and measured with a caliper - that step is
blocked until hardware exists and is recorded in the print log.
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

from build123d import (
    Box,
    BuildPart,
    BuildSketch,
    Cylinder,
    Locations,
    Mode,
    Plane,
    Pos,
    Rectangle,
    export_step,
    export_stl,
    extrude,
    fillet,
)

from scripts.geometry_check import DEFAULT_BUILD_VOLUME_MM, GeometryError, check_mesh, check_solid
from scripts.labels import label_sketch, text_width


@dataclass(frozen=True)
class CouponSpec:
    """Every dimension the printed coupon claims, in millimetres."""

    pin_diameter_mm: float = 8.0
    clearances_mm: tuple[float, ...] = (0.2, 0.4, 0.6, 0.8)
    plate_thickness_mm: float = 6.0
    pitch_mm: float = 22.0
    hole_row_y_mm: float = -12.0
    label_row_y_mm: float = -25.0
    plate_depth_mm: float = 60.0
    margin_mm: float = 8.0
    corner_radius_mm: float = 4.0
    gauge_size_mm: float = 20.0
    gauge_height_mm: float = 4.0
    gauge_y_mm: float = 14.0
    pin_length_mm: float = 18.0
    pin_head_diameter_mm: float = 14.0
    pin_head_height_mm: float = 3.0
    label_height_mm: float = 5.0
    label_stroke_mm: float = 0.7
    label_depth_mm: float = 0.5

    def __post_init__(self) -> None:
        if not 3.0 <= self.pin_diameter_mm <= 20.0:
            raise ValueError("pin_diameter_mm must be within [3, 20]")
        if not self.clearances_mm:
            raise ValueError("at least one clearance is required")
        if len(set(self.clearances_mm)) != len(self.clearances_mm):
            raise ValueError("clearances must be unique")
        if list(self.clearances_mm) != sorted(self.clearances_mm):
            raise ValueError("clearances must be listed in ascending order")
        if any(not 0.05 <= c <= 2.0 for c in self.clearances_mm):
            raise ValueError("each clearance must be within [0.05, 2.0] mm diametral")
        if not 2.0 <= self.plate_thickness_mm <= 12.0:
            raise ValueError("plate_thickness_mm must be within [2, 12]")
        if self.pitch_mm <= self.pin_diameter_mm + max(self.clearances_mm) + 2.0:
            raise ValueError("pitch_mm leaves no material between holes")
        if not 1.0 <= self.margin_mm <= 20.0:
            raise ValueError("margin_mm must be within [1, 20]")
        if not 0.0 <= self.corner_radius_mm <= 10.0:
            raise ValueError("corner_radius_mm must be within [0, 10]")
        if not 10.0 <= self.gauge_size_mm <= 60.0:
            raise ValueError("gauge_size_mm must be within [10, 60]")
        if not 1.0 <= self.gauge_height_mm <= 10.0:
            raise ValueError("gauge_height_mm must be within [1, 10]")
        if self.label_depth_mm >= self.plate_thickness_mm / 2:
            raise ValueError("label_depth_mm must stay below half the plate thickness")
        if self.label_stroke_mm >= self.label_height_mm / 4:
            raise ValueError("label_stroke_mm must stay below height / 4")

    @property
    def hole_diameters_mm(self) -> tuple[float, ...]:
        return tuple(self.pin_diameter_mm + c for c in self.clearances_mm)

    @property
    def plate_width_mm(self) -> float:
        return (len(self.clearances_mm) - 1) * self.pitch_mm + 2 * self.margin_mm

    def hole_centres(self) -> list[tuple[float, float]]:
        n = len(self.clearances_mm)
        x0 = -((n - 1) * self.pitch_mm) / 2
        return [(x0 + i * self.pitch_mm, self.hole_row_y_mm) for i in range(n)]


def _label_text(clearance: float) -> str:
    """0.2 mm -> '02', 0.35 mm -> '035' (hundredths of a millimetre)."""
    hundredths = round(clearance * 100)
    if abs(hundredths / 100 - clearance) > 1e-9:
        raise ValueError(f"clearance {clearance} is not a whole number of hundredths")
    return f"{hundredths:02d}" if hundredths < 100 else f"{hundredths}"


def build_plate(spec: CouponSpec):
    """Rounded plate with one through-hole per clearance, a gauge boss and labels."""
    thickness = spec.plate_thickness_mm
    with BuildPart() as part:
        with BuildSketch(Plane.XY.offset(thickness / 2)) as profile:
            Rectangle(spec.plate_width_mm, spec.plate_depth_mm)
            if spec.corner_radius_mm > 0:
                fillet(profile.vertices(), radius=spec.corner_radius_mm)
        extrude(amount=thickness / 2, both=True)
        for (x, y), diameter in zip(spec.hole_centres(), spec.hole_diameters_mm):
            with Locations((x, y, thickness / 2)):
                Cylinder(diameter / 2, thickness + 2, mode=Mode.SUBTRACT)
        with Locations((0, spec.gauge_y_mm, (thickness + spec.gauge_height_mm) / 2)):
            Box(spec.gauge_size_mm, spec.gauge_size_mm, thickness + spec.gauge_height_mm)

    # engraved clearance labels: hundredths of a millimetre, centred under each hole
    pockets = []
    for (x, _), clearance in zip(spec.hole_centres(), spec.clearances_mm):
        text = _label_text(clearance)
        width = text_width(text, spec.label_height_mm, spec.label_stroke_mm)
        glyphs = label_sketch(
            text,
            height_mm=spec.label_height_mm,
            stroke_mm=spec.label_stroke_mm,
            origin=(x - width / 2, spec.label_row_y_mm - spec.label_height_mm / 2),
        )
        pockets.append(Pos(0, 0, thickness - spec.label_depth_mm) * extrude(glyphs, amount=spec.label_depth_mm))
    plate = part.part
    for pocket in pockets:
        plate = plate - pocket
    return plate


def build_pin(spec: CouponSpec):
    """Pin: printed flange (base) plus a nominal-diameter shank."""
    with BuildPart() as part:
        with Locations((0, 0, spec.pin_head_height_mm / 2)):
            Cylinder(spec.pin_head_diameter_mm / 2, spec.pin_head_height_mm)
        with Locations((0, 0, spec.pin_head_height_mm + spec.pin_length_mm / 2)):
            Cylinder(spec.pin_diameter_mm / 2, spec.pin_length_mm)
    return part.part


def verify_hole(plate, centre: tuple[float, float], diameter: float, thickness: float) -> dict:
    """Probe a printed hole with two cylinders 0.02 mm apart in diameter.

    A cylinder smaller than the hole must not intersect the plate at all; a
    slightly larger one must intersect it in a thin annulus. Together they
    locate the hole diameter to +-0.01 mm.
    """
    x, y = centre
    height = thickness + 4
    inner = Pos(x, y, thickness / 2) * Cylinder(diameter / 2 - 0.01, height)
    outer = Pos(x, y, thickness / 2) * Cylinder(diameter / 2 + 0.01, height)
    inner_volume = float((plate & inner).volume)
    annulus = float((plate & outer).volume)
    expected = math.pi / 4 * ((diameter + 0.02) ** 2 - diameter**2) * thickness
    return {
        "centre_mm": [x, y],
        "nominal_diameter_mm": diameter,
        "inner_probe_volume_mm3": round(inner_volume, 6),
        "annulus_volume_mm3": round(annulus, 6),
        "annulus_expected_mm3": round(expected, 6),
        "annulus_ratio": round(annulus / expected, 6) if expected else 0.0,
    }


def verify_coupon(spec: CouponSpec, plate, pin) -> dict:
    checks = {}
    for (centre, diameter) in zip(spec.hole_centres(), spec.hole_diameters_mm):
        report = verify_hole(plate, centre, diameter, spec.plate_thickness_mm)
        if report["inner_probe_volume_mm3"] > 0.05:
            raise GeometryError(
                f"hole at {centre} is smaller than {diameter} mm "
                f"(inner probe removed {report['inner_probe_volume_mm3']} mm^3)"
            )
        if not 0.85 <= report["annulus_ratio"] <= 1.15:
            raise GeometryError(f"hole at {centre} diameter is off: {report}")
        checks[_label_text(diameter - spec.pin_diameter_mm)] = report

    shank_mid = (0, 0, spec.pin_head_height_mm + spec.pin_length_mm / 2)
    probe_small = Pos(*shank_mid) * Cylinder(spec.pin_diameter_mm / 2 - 0.01, spec.pin_length_mm - 1)
    probe_big = Pos(*shank_mid) * Cylinder(spec.pin_diameter_mm / 2 + 0.01, spec.pin_length_mm - 1)
    if float((pin & probe_big).volume) < 1e-6:
        raise GeometryError("pin shank is not present where expected")
    if float((pin - probe_small).volume) <= 0:
        raise GeometryError("pin is empty")
    pin_probe = float((pin & probe_big).volume)
    pin_expected = math.pi / 4 * (spec.pin_diameter_mm**2) * (spec.pin_length_mm - 1)
    if not 0.95 <= pin_probe / pin_expected <= 1.05:
        raise GeometryError(f"pin shank diameter is off: {pin_probe} vs {pin_expected}")
    return checks


def generate(
    out_dir: Path,
    spec: CouponSpec | None = None,
    build_volume: Sequence[float] = DEFAULT_BUILD_VOLUME_MM,
) -> dict:
    spec = spec or CouponSpec()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    plate, pin = build_plate(spec), build_pin(spec)
    hole_checks = verify_coupon(spec, plate, pin)

    manifest: dict = {
        "coupon": "diametral clearance coupon",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "spec": asdict(spec),
        "design_intent": {
            "pin_nominal_diameter_mm": spec.pin_diameter_mm,
            "hole_nominal_diameters_mm": list(spec.hole_diameters_mm),
            "diametral_clearances_mm": list(spec.clearances_mm),
            "note": (
                "nominal intent only; actual printed clearance unknown until measured "
                "with a caliper and logged in the print log"
            ),
        },
        "hole_checks": hole_checks,
        "parts": {},
    }
    for name, part in (("coupon_plate", plate), ("coupon_pin", pin)):
        step_path = out_dir / f"{name}.step"
        stl_path = out_dir / f"{name}.stl"
        if not export_step(part, str(step_path)):
            raise RuntimeError(f"{name}: STEP export failed")
        if not export_stl(part, str(stl_path), tolerance=0.01, angular_tolerance=0.1):
            raise RuntimeError(f"{name}: STL export failed")
        solid = check_solid(part, name, build_volume)
        mesh = check_mesh(stl_path, name, build_volume)
        manifest["parts"][name] = {
            "step": step_path.name,
            "stl": stl_path.name,
            "step_sha256": hashlib.sha256(step_path.read_bytes()).hexdigest(),
            "stl_sha256": hashlib.sha256(stl_path.read_bytes()).hexdigest(),
            "volume_mm3": solid.volume_mm3,
            "extents_mm": list(solid.extents_mm),
            "mesh": asdict(mesh),
        }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the clearance coupon")
    parser.add_argument("--out", type=Path, default=Path("build/coupon"))
    parser.add_argument("--pin-diameter", type=float, default=8.0)
    parser.add_argument(
        "--clearances",
        nargs="+",
        type=float,
        default=[0.2, 0.4, 0.6, 0.8],
        help="diametral clearances in mm, ascending",
    )
    args = parser.parse_args(argv)
    spec = CouponSpec(
        pin_diameter_mm=args.pin_diameter,
        clearances_mm=tuple(sorted(args.clearances)),
    )
    manifest = generate(args.out, spec)
    for name, entry in manifest["parts"].items():
        print(f"{name:>14}: {entry['volume_mm3']:>9.1f} mm3  extents {entry['extents_mm']}")
    print(f"manifest: {args.out / 'manifest.json'}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
