# Phase 01 status — 2026-12-14

Three states only: **DONE** (verified in this session, with output),
**UNVERIFIED** (artefact exists, nobody has checked it against reality), and
**BLOCKED** (cannot proceed without something outside this session).

## Work packages

| ID | work | state | evidence | what is missing |
|---|---|---|---|---|
| P1-01 | hardware comparison and total cost | **DONE (partial) / owner gate** | `RESEARCH-HARDWARE.md`, `HARDWARE-QUOTES.md`, 17 captures in `experiments/quotes/` | CNY Bambu checkout quote; QIDI blocked (HTTP 429); independent reviews not retrievable (403); owner decides |
| P1-02 | verify macOS environment and pin dependencies | **DONE** | `LOCAL-SETUP.md`, `uv.lock` (158 packages), version output recorded | Codex's selected model is not recorded (not observable here) |
| P1-03 | calibration cube + fit coupon, STEP/STL, tests | **DONE (digital)** | `build/calibration/`, `build/coupon/`, manifests with hashes, 75 tests | nothing digital; physical fit is P1-05 |
| P1-04 | slice review, grams/minutes/support | **BLOCKED** | — | no slicer installed, no machine chosen, profile unknown; the review is a human step and was not performed |
| P1-05 | print coupon, measure X/Y/Z and fit gaps | **BLOCKED** | `experiments/E01-clearance-coupon/README.md` (protocol ready) | printer, filament, caliper, operator approval |
| P1-06 | conic-section teaching prototype | **DONE (design + digital verification) / BLOCKED (print)** | `products/mathematics/conic-sections/SPEC.md`, `build/math-001/`, 26 maths tests + 11 geometry tests, renders | slice review, print, measurement, reviewer test, licence |
| P1-07 | survey 3 verticals, content pilot | **PARTIAL / BLOCKED** | `RESEARCH.md` (verticals), `RESEARCH-CONTENT.md` (platform status) | all four platforms refused this client; manual protocol written |
| P1-08 | release readiness review | **NOT STARTED** | — | depends on P1-04/05/06; no publication is possible |

## Exit gates from `PLAN.md`

| gate | state | note |
|---|---|---|
| dated price quotes incl. tax, shipping, warranty; owner chooses machine | **FAIL** | captured listing prices only; no checkout quote, no CNY Bambu price, no owner decision |
| work area reviewed; ventilation, fire and electrical risks addressed | **FAIL** | requires the owner and a physical room; nothing reviewed |
| reproducible CAD environment with exact versions, test output, artefacts | **PASS** | `uv.lock`, `LOCAL-SETUP.md`, 75 tests, manifests with SHA-256 |
| valid solid, positive volume, manifold/watertight STL, extents within build area, explicit mm | **PASS** | `check_solid` + `check_mesh` on every export; geometry validity is explicitly not printability |
| reviewed slicing for the actual nozzle/material/profile | **FAIL** | no slicer, no machine |
| calibration cube measured, ±0.3 mm per 20 mm proposed, ≥3 readings per axis | **FAIL** | nothing printed |
| fit coupon measured and functional; one original conic model printed and learning goals demonstrated | **FAIL** | nothing printed |
| cost record, real photos, content drafts, documented go/no-go | **FAIL** | no physical object, therefore no photos, no drafts |

Phase 01 is **not complete**, and must not be marked complete until the six
failing gates above are closed by a human with hardware.

## What a human has to do next (in order)

1. Decide the machine and budget; capture a dated checkout quote including
   shipping and tax; record the decision in `DECISIONS.md`.
2. Review the workspace against the NIOSH makerspace guidance and the machine
   manual; write the outcome down.
3. Install the slicer that matches the chosen machine; slice `build/coupon` and
   `build/math-001/plate`; record profile version, grams, minutes, supports and
   any island/collision warning.
4. Approve the print in writing. Print the coupon first, then the cone.
5. Measure the coupon: 3 readings per hole with a caliper, plus the gauge boss
   and the pin shank; log in `experiments/PRINT-LOG-TEMPLATE.md`.
6. Measure the printed cone; compare with the digital extents in
   `build/math-001/manifest.json`.
7. Run the three-reviewer test in `experiments/E02-math-001-conic/README.md`.
8. Choose the model licence (blocks any distribution) and record it in
   `products/mathematics/conic-sections/SPEC.md`.

## Environment facts that changed in this session

- build123d 0.14.0 + OCCT 8.0.1.1 + trimesh 4.12.2 + numpy 2.5.5 installed and
  pinned; 75 tests pass in ~10 s.
- `brew install --cask openscad` is impossible (cask disabled 2026-09-01); the
  official 2021.01 dmg is x86_64-only. OpenSCAD 2026.11-RC0 (universal) is
  installed under `~/Applications` and renders offscreen. Details in
  `LOCAL-SETUP.md`.
- A real defect was found and fixed during development: trimesh's default
  loader repairs meshes, which hid a missing facet. Mesh checks now load
  unprocessed (`DECISIONS.md` D-006).
