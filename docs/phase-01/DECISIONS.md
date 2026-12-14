# Decision log

Each decision records what was chosen, why, and what it costs if the call is
wrong. Prices and test results are never decided here; they are measured or
labelled as unknown.

## D-001 — No purchase in this phase
**Decision:** no printer is bought, ranked or recommended. Hardware evidence is
collected; the owner decides.
**Why:** `AGENTS.md` requires explicit human approval for purchases, and no CNY
checkout quote exists yet.
**Cost if wrong:** the phase stays blocked on hardware for longer; that is the
intended failure mode.

## D-002 — Double cone is a hollow shell with a truncated apex
**Parameters:** 1.2 mm wall (3 × 0.4 mm perimeters), apex radius 2.0 mm, 1.5 ×
3 mm ring flange.
**Why:** a solid double cone of this size is ~151 cm³ ≈ 187 g of PLA and takes
hours to print for a teaching aid. The shell is 19.0 cm³ ≈ 24 g. A
mathematically sharp apex would be a zero-thickness knife edge: unprintable,
and it would collapse. The wall forces the truncation radius because the radial
wall is 1.386 mm, so the apex radius must stay above it.
**Cost if wrong:** the waist has a 4 mm flat, which slightly weakens the
"two cones meet in a point" visual. A different apex treatment (solid waist
plug) is a v0.3 option if reviewers find the flat confusing.

## D-003 — Cards are true cross-sections of the finite solid, not stylised curves
**Decision:** the card outline is the exact intersection of the cutting plane
with the finite cone; open conics close on the cone's own end face.
**Why:** it keeps the card and the cone mutually consistent, and it makes the
"cut" metaphor literal. A stylised curve would be prettier and less true.
**Cost if wrong:** the parabola and hyperbola cards are visibly cut off at the
nappe face. If reviewers read that as "the curve ends there", a v0.3 card with a
ghost continuation (dotted engraving outside the solid) is the fix.

## D-004 — Hyperbola card at β = 10°, with a printed connector
**Decision:** 10°, both branches, joined by a 4 mm connector labelled as
non-section geometry.
**Why:** measured, not assumed: at β = 20° the far branch lies at
|z| ≈ 5·d and falls outside a 60 mm nappe, so the card would show a single
branch — exactly the misconception the SPEC forbids. At 10° both branches are
long (spans 53 mm and 49 mm) and the eccentricity is 1.137.
**Cost if wrong:** 10° is a steep-looking angle; a learner might not connect it
to "plane steeper than the cone side". The angle is engraved and the notes
explain it. A second hyperbola card at a shallower angle is a v0.3 option.

## D-005 — Seven-segment vector labels instead of a text engine
**Decision:** digits are rectangles on a fixed 7-segment grid; no font file.
**Why:** `build123d.Text` depends on a platform font and layout engine, so the
same script can produce different geometry on a different machine. Labels must
be reproducible; they only need digits and a degree mark.
**Cost if wrong:** labels are utilitarian rather than typographic. A learner
still reads "90", "60", "30", "10" unambiguously.

## D-006 — Mesh checks never repair the mesh
**Decision:** `geometry_check.load_mesh` loads with `process=False` and only
merges vertices; hole filling, normal repair and boolean repair are never
applied.
**Why:** trimesh's default processing fills holes, which would hide precisely
the defect the check exists to catch. Observed during development: a mesh with
a missing facet passed as watertight under default loading.
**Cost if wrong:** meshes that need repair are reported as failures and must be
fixed at export time, which is the honest place to fix them.

## D-007 — No currency conversion anywhere
**Decision:** prices are recorded with the currency the page served
(USD/CNY), and never converted.
**Why:** no FX rate was captured with a date; a converted price would be a
fabricated number with an authoritative-looking decimal point.
**Cost if wrong:** the comparison table has two currency columns' worth of
information instead of one ranked number. That is the correct trade.

## D-008 — Research tables are generated from captures
**Decision:** `scripts/capture_quote.py` records URL, UTC timestamp, HTTP
status, body SHA-256 and extracted offers; `scripts/procurement_report.py`
generates `docs/phase-01/HARDWARE-QUOTES.md`; a test fails if the committed
table drifts from the captures.
**Why:** hand-typed prices rot silently. A generated table cannot disagree with
its evidence.
**Cost if wrong:** refreshing a capture requires re-running the report, and the
raw page body is not stored (only its hash), so a parser bug requires a refetch.

## D-009 — OpenSCAD is a renderer here, not the build engine
**Decision:** build123d/OCCT builds geometry; OpenSCAD 2026.11-RC0 only imports
STL to produce PNG previews.
**Why:** the official 2021.01 macOS build is x86_64-only and will not run on
this arm64 machine without Rosetta; the Homebrew cask is disabled for Gatekeeper
reasons. A pre-release binary is acceptable for viewing, not for geometry.
**Cost if wrong:** none for deliverables; if OpenSCAD were needed for modelling,
a stable universal build would have to be sourced first.

## D-010 — Nothing is claimed about platforms
**Decision:** MakerWorld, Printables, 小红书 and 抖音 sampling is recorded as
BLOCKED, with the HTTP results, and a manual protocol is provided instead.
**Why:** all four refused this client; scraping behind a login wall is out of
scope; engagement counts are not demand.
**Cost if wrong:** the content pilot starts blind. The manual protocol is the
remedy, and it needs the operator, not the agent.

## D-011 — Print settings stay unstated
**Decision:** no layer height, speed, temperature or profile is written into
the docs.
**Why:** none was applied to a real slice; a plausible-looking table of slicer
settings would be fiction.
**Cost if wrong:** the first operator must choose settings and record them in
`experiments/PRINT-LOG-TEMPLATE.md` themselves.

## D-012 — Phase 01 is not complete
**Decision:** `PLAN.md` gates stay open. Digital artefacts exist; physical
verification does not.
**Why:** the exit condition is a measured print and an approved slice. Neither
happened.
**Cost if wrong:** none — the risk is the opposite, calling it done.
