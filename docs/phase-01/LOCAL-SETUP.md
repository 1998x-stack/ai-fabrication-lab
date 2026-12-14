# Local setup — measured on 2026-12-14

This file records what was actually installed and observed, with the commands
that produced the observations. Everything here was run on the machine that
generated the artefacts in `build/`.

## Machine and toolchain

| item | observed value | command |
|---|---|---|
| platform | macOS 27.3 (build 26C5035r), arm64 | `sw_vers`, `uname -m` |
| Python | 3.12.15 (CPython, arm64) | `uv run python -c "import sys; print(sys.version)"` |
| uv | 0.12.2 (aarch64-apple-darwin) | `uv --version` |
| build123d | 0.14.0 | `build123d.__version__` |
| OCCT (OCP) | 8.0.1.1 | `OCP.__version__` |
| trimesh | 4.12.2 | `trimesh.__version__` |
| numpy | 2.5.5 | `numpy.__version__` |
| pytest | 9.2.0 | `pytest.__version__` |
| OpenSCAD | 2026.11-RC0 (universal x86_64 + arm64) | `~/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD --version` |
| Codex CLI | codex-cli 0.177.4 | `codex --version` |
| resolved packages | 158 package entries pinned in `uv.lock` | `grep -c 'name = ' uv.lock` |

The Codex CLI reports its own version; the model actually selected inside
Codex is **not** recorded here because it is chosen per session in the client
and was not observed in this run. Do not assume a model identifier.

## Install commands that worked

```sh
uv sync --python 3.12          # resolves uv.lock, installs build123d/trimesh/pytest
uv lock                        # after editing pyproject.toml
uv run python -m pytest        # 83 tests
```

Console entry points (installed as a package, `[tool.uv]`-free hatchling build):

```sh
uv run fablab-calibration --size 20 --out build/calibration
uv run fablab-coupon --out build/coupon
uv run fablab-conic --out build/math-001
uv run fablab-check build/math-001/*.stl
uv run fablab-capture --out experiments/quotes <URL>
uv run fablab-report
```

## OpenSCAD: three attempts, one working path

1. `brew install --cask openscad` — **failed**: the cask is disabled
   ("does not pass the macOS Gatekeeper check", disabled 2026-09-01).
2. `https://files.openscad.org/OpenSCAD-2021.01.dmg` (official 2021.01 release)
   — downloaded (SHA-256 `4e4568e19992636ba497c04bc2238399c92314fcb7bf75dc3632aa623ca3635e`)
   but the app binary is **x86_64 only** and exited with "Bad CPU type in
   executable" on this arm64 machine (no Rosetta 2 installed).
3. `https://github.com/openscad/openscad/releases/download/openscad-2026.11-RC0/OpenSCAD-2026.11-RC0.dmg`
   — **works**. Universal binary, installed to `~/Applications/OpenSCAD.app`
   (user scope, no sudo). CLI offscreen rendering also works, which is how the
   PNG previews in `docs/phase-01/renders/` were produced:

```sh
printf 'import("%s");\n' "$PWD/build/math-001/plate.stl" > /tmp/r.scad
~/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD \
  --imgsize=1000,750 --camera=0,0,0,55,0,25,0 --viewall --autocenter \
  --colorscheme=Tomorrow /tmp/r.scad -o docs/phase-01/renders/plate.png
```

Note that the RC is a pre-release; it is used here only as a viewer/renderer.
The build path of the project does not depend on it (build123d + OCCT does the
geometry, trimesh does the mesh checks).

## Verification commands and their observed results

```sh
$ uv run python -m pytest
83 passed in 9.34s          # one observed run; wall time varies a few seconds

$ uv run fablab-conic --out build/math-001
          cone:    18968.4 mm3  extents [72.282032, 72.282032, 120.0]
       card-90:     9561.3 mm3  extents [63.73947, 63.73947, 3.0]
       card-60:     5850.9 mm3  extents [55.2, 45.070611, 3.0]
       card-30:     5514.3 mm3  extents [40.982028, 67.401727, 3.0]
       card-10:    11253.6 mm3  extents [121.13193, 67.63754, 3.0]
         plate:    51148.6 mm3  extents [198.413962, 144.683759, 120.0]

$ uv run fablab-coupon --out build/coupon
  coupon_plate:   29633.0 mm3  extents [82.0, 60.0, 10.0]
    coupon_pin:    1366.6 mm3  extents [14.0, 14.0, 21.0]

$ uv run fablab-check build/math-001/*.stl build/coupon/*.stl
{"ok": true, ...}      # every mesh watertight, winding-consistent, volume > 0
```

Artefact hashes are in `build/math-001/manifest.json` and
`build/coupon/manifest.json`. `build/` is git-ignored: the manifests are
reproducible from the pinned environment, and committing large binaries to a
public repository is a licence and size problem, not evidence.

## Known environment limitations

- **No slicer installed.** Bambu Studio / Orca / PrusaSlicer were not installed
  and no slicing was performed, so print time, material use and support
  placement are **unknown**. This blocks P1-04 and therefore P1-05.
- **No printer.** Nothing in this session touched hardware. No print, no
  measurement.
- **No visual verification by the agent.** The renderer produced PNGs, but this
  session had no image-viewing capability, so the renders were not inspected.
  A human must look at `docs/phase-01/renders/*.png` and at the slicer preview.
- `gmsh`/`ocp_vscode` are not installed; neither is needed by the tests.
