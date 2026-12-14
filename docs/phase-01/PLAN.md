# Phase 01 — Foundation
Status: IN PROGRESS — digital work delivered 2026-12-14, physical gates open. See [`STATUS.md`](STATUS.md) for the item-by-item state.
Target two weeks after equipment is available. China mainland procurement assumed; budget and workspace not confirmed; no purchase made.
## Scope
Establish a safe, code-first CAD-to-print loop. Focus PLA, non-load-bearing educational prototypes. No unattended printing or automated purchasing. No multi-agent orchestration yet.
## Work packages
| ID | Work | Evidence | Status |
|---|---|---|---|
| P1-01 | Compare A1/P1S/P2S/X2D/P3C, Creality, Prusa, QIDI, total cost and workspace | `RESEARCH-HARDWARE.md` + 17 dated captures | listings captured; CNY Bambu and QIDI blocked; owner decision pending |
| P1-02 | Verify macOS environment (Intel/ARM, Python wheel, Codex actual model) | local version output, lockfile | DONE: arm64, Python 3.12.15, build123d 0.14.0, 158 pinned packages; Codex model not observable |
| P1-03 | Build 20 mm calibration cube and fit coupon | source, STEP/STL, test logs | DONE (digital): cube, 4-clearance coupon, 83 tests, manifests with hashes |
| P1-04 | Review slice profile, estimate grams/time and support | screenshot, printer/filament/profile versions | BLOCKED: no slicer installed, no machine chosen |
| P1-05 | Print coupon, measure X/Y/Z and fit gaps | photos, measurements, failures | BLOCKED: hardware; protocol in `experiments/E01-clearance-coupon/` |
| P1-06 | Design first conic-section teaching prototype | products/mathematics/conic-sections/SPEC.md | DONE (design + maths): 37 tests, STEP/STL, manifest; print BLOCKED |
| P1-07 | Survey 3 verticals and run content pilot | research evidence + content plan | PARTIAL: verticals sourced; all four platforms returned 403/reset, manual protocol written |
| P1-08 | Review release readiness | acceptance checklist | NOT STARTED: depends on P1-04/05/06 |
## First 14 days (relative to hardware availability)
Days 1–2: confirm budget, desk, ventilation, electrical and procurement. Install slicer and CAD toolchain. Days 3–4: generate coupon, verify STEP/STL and review slice. Days 5–7: print calibration pieces, measure each axis at least 3 times, test nominal diametral clearances 0.2/0.4/0.6/0.8 mm. Days 8–10: conic section prototype, angle and section checks, split parts if needed. Days 11–12: classroom-style comprehension test with consenting adult reviewers, revise. Days 13–14: photograph, create platform-specific drafts, review results and next-phase decision.
## Gates (all required)
- Dated price quotes incl. taxes/shipping/warranty; owner chooses machine and budget.
- Work area reviewed against manufacturer instructions and NIOSH guidance; ventilation and fire/electrical risks addressed.
- CAD environment reproducible with exact dependency versions; Python test output and artifacts recorded.
- Valid solid, positive volume, manifold/watertight STL, extents within selected build area, explicit mm convention. Geometry validity is not printability.
- Reviewed slicing for actual nozzle/material/profile; no unexpected islands, unsupported regions or collisions; time/material recorded.
- Calibration cube X/Y/Z measured; proposed initial tolerance ±0.3 mm per 20 mm dimension, revise from observations; at least three independent measurements per axis.
- Fit coupon measured and functional; one original conic model printed and learning goals demonstrated. No physical claims without logs.
- Cost record, real photos, content drafts and a documented go/no-go. Failures stay visible.
