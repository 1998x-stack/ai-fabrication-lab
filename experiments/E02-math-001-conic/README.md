# E02 — MATH-001 conic-section kit

State: **designed, exported and mathematically verified. Print and teaching
test: BLOCKED.**

Product specification: `products/mathematics/conic-sections/SPEC.md`.
Artefacts: `build/math-001/` (STEP + STL + `manifest.json` with SHA-256).

## Hypothesis

Given an opaque double cone and four plane cards whose outlines are the true
cross-sections at β = 90°, 60°, 30°, 10°, a learner who has seen the four
curves once can, without notes, (a) name the curve produced at a stated angle
and (b) explain why the hyperbola needs both nappes.

Falsifiable: if reviewers name the curves by guessing or cannot link the angle
to the curve, the hypothesis fails and the kit needs a different interaction
(not different typography).

## Digital verification already performed

- 26 mathematics tests, all passing: classification from geometry with a
  quadratic-form cross-check, closed-form eccentricity `e = cos β / cos α`,
  residuals against the cone and the cutting plane (max 5.7e-13 mm over 720
  sampled points per card), ellipse focal sum, hyperbola focal difference on
  both branches, parabola focus/directrix equality, apex-degeneracy rejection.
- 11 geometry tests, all passing: valid solids, positive volumes, card outline
  points on the cone and plane (≤ 1e-6 mm), card volume vs shoelace area, STL
  watertight single body, plate layout inside 256³.
- Finding recorded in `DECISIONS.md` D-004: at β = 20° only one hyperbola
  branch fits inside a 60 mm nappe, so the card uses β = 10°.

None of this says the kit teaches anything. That is what the reviewer test is
for.

## Procedure (human, when hardware exists)

1. Slice and print `build/math-001/plate.stl` (or the parts separately). Record
   profile, grams, minutes.
2. Inspect: is the apex flat acceptable, do the cards sit flat, is the engraved
   angle legible at arm's length, does the 121 mm hyperbola card warp?
3. Measure the printed cone: base diameter, total height, card thickness,
   3 readings each, caliper. Compare with the manifest (72.28 mm diameter,
   120.00 mm height, 3.00 mm cards).
4. Reviewer test with three consenting adults (not children, no recording
   without consent):
   - show the cone only: "what happens if I cut it with a plane?" (open
     question, no leading);
   - hand over the four cards one at a time, shuffled: "name the curve";
   - "why does this one have two pieces?" (hyperbola);
   - "which angle gives a circle?" and "what changes between 60° and 30°?".
   Record verbatim answers, including wrong ones. Do not coach.
5. Photograph the real kit; keep renders labelled as renders.

## Results

| date | reviewer | names 4 curves correctly | explains angle | explains two nappes | notes |
|---|---|---|---|---|---|
| — | BLOCKED: not printed | — | — | — | — |

## Decision rule

- 3/3 name all four curves and explain the angle relation, and at least 2/3
  explain the two-nappe requirement: the kit is worth publishing as a teaching
  aid, subject to licence and safety review.
- 2/3 or fewer: the concept survives but the artefact does not; revise the
  interaction (larger cards, colour coding, a physical cut-plane guide) before
  more printing.
- A wrong answer is data, not a failure of the reviewer. Record it.
