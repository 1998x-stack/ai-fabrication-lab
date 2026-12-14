# Phase 01 research ledger

Access date 2026-12-14. Sources were read from a single client; manufacturer
claims are not independent performance tests. No checkout quote, cart total or
account analytics were collected inside a logged-in session.

Details and captures live in dedicated files:

- hardware prices and availability: [`RESEARCH-HARDWARE.md`](RESEARCH-HARDWARE.md)
  plus the generated table [`HARDWARE-QUOTES.md`](HARDWARE-QUOTES.md)
- platform/content sampling status: [`RESEARCH-CONTENT.md`](RESEARCH-CONTENT.md)
- environment as measured: [`LOCAL-SETUP.md`](LOCAL-SETUP.md)
- current completion state: [`STATUS.md`](STATUS.md)
- design rulings: [`DECISIONS.md`](DECISIONS.md)

## Hardware (status: partially verified)

Machine-only offers were captured for 12 models on 2026-12-14 (Bambu US store,
Prusa in CNY, Creality in USD). Bambu's CN storefront returned HTTP 403 and QIDI
returned HTTP 429, so **no China-mainland Bambu price and no QIDI price exists in
this ledger**. Reliability, noise and maintenance data: not collected (review
sites blocked). See `RESEARCH-HARDWARE.md` for the table, the per-row caveats and
the decision hypothesis (A1 vs P1S, nothing bought).

## Safety

[NIOSH makerspace guide 2023](https://www.cdc.gov/niosh/docs/2024-103/default.html):
particle and chemical exposure are material considerations; enclosure alone is
insufficient, source control and ventilation matter. Consequences adopted here:
dedicated ventilated area, no bedrooms, no children/pets, no unattended PLA
runs in Phase 01, manufacturer instructions for the chosen machine. PLA is not
emission-free. No safety-critical, food-contact or medical parts in Phase 01.

## CAD and slicing

- [build123d installation](https://build123d.readthedocs.io/en/stable/getting_started/installation.html),
  [export guide](https://build123d.readthedocs.io/en/stable/how_to/import_export.html),
  [FAQ](https://build123d.readthedocs.io/en/v0.14.0/how_to/faq.html): precise
  Python geometry, STEP for exchange, STL triangulated and unitless, `is_valid`
  for solid checks. Version pinned: build123d 0.14.0 with OCCT 8.0.1.1.
- [OpenSCAD CLI](https://files.openscad.org/documentation/manual/Using_OpenSCAD_in_a_command_line_environment.html):
  used here as a renderer; the official 2021.01 macOS build is x86_64-only and
  does not run on arm64 without Rosetta. Universal 2026.11-RC0 build used
  instead (see `LOCAL-SETUP.md`).
- [Bambu Studio CLI](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage):
  documented local slicing/export; **not installed and not tested**, so no print
  time or material estimate exists yet.
- [Codex CLI](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex),
  [skill evals](https://developers.openai.com/blog/eval-skills): repo
  instructions plus measurable workflow tests. `codex --version` reports
  0.177.4; the model selected inside Codex was not observed and is not recorded.

## Vertical opportunities (unchanged, still hypothesis-level)

- Conic sections have documented teaching goals and cheap physical precedents:
  [University of Virginia dataset](https://dataverse.lib.virginia.edu/dataset.xhtml?persistentId=doi%3A10.18130%2FV3%2FRUNATA),
  [Kent State example](https://xr.kent.edu/conic-sections/). Precedents, not
  demand evidence, and no licence to copy: MATH-001 is an independent design
  (see `products/mathematics/conic-sections/SPEC.md`).
- [Maker Math 2022](https://www.mdpi.com/2227-7390/10/17/3069): digitally
  fabricated math tools, gears included; motivates mechanics as a second pilot.
- [Jansen et al., CHI 2015](https://researchprofiles.ku.dk/en/publications/opportunities-and-challenges-for-data-physicalization/):
  data physicalization as a field; third pilot with explicit encoding and a
  dated data source, no market inference.
- [MakerWorld commercial membership announcement](https://blog.bambulab.com/empowering-our-creators-with-new-commercial-license-membership/):
  possible licence channel; eligibility and per-model terms unchecked because
  the platform blocked this client.

## Media

Official creator entry points, to be checked inside a logged-in account:
https://creator.xiaohongshu.com/ ; https://creator.douyin.com/ ;
https://mp.weixin.qq.com/ . All three consumer surfaces refused this client
(see `RESEARCH-CONTENT.md`); nothing was published and nothing was sampled.
Publishing stays manual; no scraping behind login walls; no automatic posting.

## Open questions

1. Dated CNY checkout quotes for A1 / P1S / P2S including shipping and tax.
2. QIDI pricing or a decision to exclude QIDI as unverifiable from this client.
3. Three independent long-term reviews per shortlisted machine, with failure
   and noise reports.
4. A dated PLA price so the measured part masses (63 g kit, 38 g coupon) become
   a material cost.
5. Slice profile review on the actual machine: grams, minutes, supports,
   collisions - none of it exists before hardware arrives.
6. Manual platform sample (10 items per platform) using the protocol in
   `RESEARCH-CONTENT.md`.
