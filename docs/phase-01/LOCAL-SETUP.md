# Local setup — pending execution
Install uv, Bambu Studio, OpenSCAD from official distribution. On macOS record uname -m, sw_vers, uv --version, codex --version; verify actual selected model in Codex UI/CLI. Do not assume a model identifier.
From repo root:
```sh
uv sync --python 3.12
uv run python -m pytest
uv run python scripts/calibration.py --size 20
```
Commit generated uv.lock after dependency resolution and verification. If installation fails, capture error, resolve supported Python/architecture or use OpenSCAD. No installation or test was run in the initial design session; code is a starter and may require API fixes. Inspect STEP and STL in CAD/slicer, record printer/nozzle/material/profile versions, review sliced preview and manually approve physical print.
