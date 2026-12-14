# E01 — diametral-clearance coupon

State: **generated and geometrically verified (digital). Print: BLOCKED.**

## Hypothesis

On the chosen printer, with a 0.4 mm nozzle and the machine's stock PLA
profile, a printed pin of nominal Ø8.00 mm will pass through printed holes of
Ø8.2 / 8.4 / 8.6 / 8.8 mm with noticeably increasing play, and the smallest
clearance that assembles by hand without force will be ≥ 0.4 mm diametral.

This is falsifiable: if the 0.2 mm hole already accepts the pin freely, or if
the 0.8 mm hole is still tight, the hypothesis is wrong and the printed
clearance budget is different from the assumed one.

## What the coupon measures — and what it does not

It measures the **relative** fit that one machine produces when both parts are
printed by that machine. It does not measure absolute accuracy: if the printer
oversizes every hole by 0.1 mm and every pin by 0.1 mm, the fit looks correct
while the part is out of tolerance. Absolute error is measured separately on
the 20 mm gauge boss of the same plate and on the calibration cube.

## Parts

| part | file | nominal geometry |
|---|---|---|
| plate | `build/coupon/coupon_plate.step` / `.stl` | 82 × 60 × 6 mm, 4 filleted corners (r4), holes Ø8.2/8.4/8.6/8.8, 20 × 20 × 4 mm gauge boss, engraved labels `02 04 06 08` |
| pin | `build/coupon/coupon_pin.step` / `.stl` | Ø8.00 × 18 mm shank on a Ø14 × 3 mm flange |

Volumes from the manifest: plate 29 633.0 mm³ (≈ 36.7 g PLA), pin 1 366.6 mm³
(≈ 1.7 g). Print four pins.

## Digital verification already performed

- Each hole diameter is probed with two cylinders 0.02 mm apart: the smaller
  probe removes < 0.05 mm³ (hole is not undersized), the larger one removes a
  ring whose volume matches the analytic annulus within 15 %
  (`verify_hole`). Observed annulus ratio: 1.000 for all four holes.
- The pin shank is probed the same way; volume within 5 % of the analytic
  cylinder.
- Plate volume matches the hand calculation (rounded rectangle − 4 holes +
  boss) within 2 %; the remainder is the engraved labels.
- STL: watertight, winding-consistent, one body, euler number −6 (genus 4, i.e.
  the four through-holes are real).
- All parts fit a 256³ build volume; an oversize coupon raises instead of
  exporting (`tests/test_fit_coupon.py`).

## Procedure (human, when hardware exists)

1. Slice `coupon_plate.stl` and four `coupon_pin.stl` with the actual machine,
   nozzle, material and profile. Record profile name and version.
2. Review the preview: no islands, supports only where expected, holes not
   bridged. Approve in writing.
3. Print. Record the manufacturer, lot and colour of the filament.
4. Measure, three readings each, with a caliper:
   - gauge boss X and Y (expected 20.00 mm),
   - hole diameters at each of the four positions (vertical and horizontal
     reading),
   - pin shank diameter at three heights.
5. Fit test: insert each pin by hand into each hole, in both orientations.
   Record PASS (drops in), SNUG (light force), FAIL (needs tools).
6. Log everything in `experiments/PRINT-LOG-TEMPLATE.md` and fill the table
   below.

## Results

| date | machine / profile | hole 02 | hole 04 | hole 06 | hole 08 | gauge X / Y | pin Ø | notes |
|---|---|---|---|---|---|---|---|---|
| — | BLOCKED: no printer | — | — | — | — | — | — | not run |

## Decision rule after measurement

- If the 0.2 mm hole is SNUG or FAIL and the 0.4 mm hole passes: use 0.4 mm
  diametral clearance as the default moving fit in Phase 02 and re-test after
  switching material or profile.
- If even 0.8 mm is tight: stop; the machine or profile has a problem, do not
  design around it.
- If 0.2 mm passes freely: the printer is generous; check absolute sizes before
  trusting the coupon, then tighten the default to 0.2–0.3 mm.

The observed numbers replace every clearance assumption in this repo; until
then, 0.2/0.4/0.6/0.8 mm are design intent only.
