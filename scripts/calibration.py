"""Generate a nominal cube; digital reference, not a physical tolerance claim."""
from pathlib import Path
import argparse
from build123d import Box, export_step, export_stl
import trimesh

def generate(size: float, directory: Path):
    if not 10 <= size <= 40:
        raise ValueError("size must be between 10 and 40 mm")
    directory.mkdir(parents=True, exist_ok=True)
    solid = Box(size, size, size)
    if not solid.is_valid or abs(solid.volume - size**3) > 1e-5:
        raise RuntimeError("invalid solid or volume")
    step = directory / "cube.step"
    stl = directory / "cube.stl"
    if not export_step(solid, str(step)) or not export_stl(solid, str(stl)):
        raise RuntimeError("export failed")
    mesh = trimesh.load_mesh(stl)
    if not mesh.is_watertight or not mesh.is_winding_consistent or mesh.volume <= 0:
        raise RuntimeError("invalid mesh")
    if any(abs(float(x)-size) > 0.01 for x in mesh.extents):
        raise RuntimeError("mesh extent mismatch")
    return step, stl

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=float, default=20)
    parser.add_argument("--out", type=Path, default=Path("build/calibration"))
    args = parser.parse_args()
    print(generate(args.size, args.out))
