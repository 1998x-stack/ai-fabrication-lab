"""Generate a nominal cube: a digital reference, not a physical tolerance claim.

The cube is the X/Y/Z measurement artefact for the calibration print. It says
nothing about how far a printed cube will deviate; that number only exists once
a coupon is printed and measured with a caliper.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from build123d import Box, export_step, export_stl

from scripts.geometry_check import DEFAULT_BUILD_VOLUME_MM, check_mesh, check_solid

MIN_SIZE_MM = 10.0
MAX_SIZE_MM = 40.0


def generate(size: float, directory: Path, build_volume: Sequence[float] = DEFAULT_BUILD_VOLUME_MM):
    """Export a cube of ``size`` mm and verify the solid and the STL."""
    if not MIN_SIZE_MM <= size <= MAX_SIZE_MM:
        raise ValueError(f"size must be between {MIN_SIZE_MM:g} and {MAX_SIZE_MM:g} mm")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    solid = Box(size, size, size)
    if not solid.is_valid or abs(solid.volume - size**3) > 1e-5:
        raise RuntimeError("invalid solid or volume")
    step = directory / "cube.step"
    stl = directory / "cube.stl"
    if not export_step(solid, str(step)):
        raise RuntimeError("STEP export failed")
    if not export_stl(solid, str(stl), tolerance=0.001, angular_tolerance=0.1):
        raise RuntimeError("STL export failed")
    check_solid(solid, "cube", build_volume)
    check_mesh(stl, "cube", build_volume)
    return step, stl


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the calibration cube")
    parser.add_argument("--size", type=float, default=20.0)
    parser.add_argument("--out", type=Path, default=Path("build/calibration"))
    args = parser.parse_args(argv)
    step, stl = generate(args.size, args.out)
    print(step)
    print(stl)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
