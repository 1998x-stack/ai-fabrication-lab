# Phase 01 — hardware survey (dated observations)

Access window: 2026-12-14 11:11–11:12 UTC. Every number below comes from a
capture in `experiments/quotes/*.json` (URL, UTC timestamp, HTTP status,
SHA-256 of the response, extracted schema.org offers). The generated table is
in [`HARDWARE-QUOTES.md`](HARDWARE-QUOTES.md) and is produced by
`uv run fablab-report`, so no price here is typed by hand.

**What these numbers are:** the cheapest and dearest *offers published on that
product page at that moment*, in the currency the page served. They exclude
tax, shipping, customs, warranty extensions and consumables unless a bundle
says otherwise. They are not quotes, and they are not purchase advice.

**What they are not:** China-mainland retail prices. Bambu's CN storefront
(`bambulab.cn`) returned HTTP 403 to this client, so no CNY Bambu price could
be observed. Prusa's site served CNY prices (it geolocated the request), which
gives one real CNY reference point but no Bambu equivalent. No FX rate was
captured, so no cross-currency conversion is performed anywhere in this repo.

## Observed listings

| model | class | lowest observed | highest observed | currency | build volume (page text) |
|---|---|---:|---:|---|---|
| Bambu Lab A1 mini | open frame, bed slinger | 199 | 329 | USD | 180 x 180 x 180 mm |
| Bambu Lab A1 | open frame, bed slinger | 259 | 471 | USD | 256 x 256 x 256 mm |
| Bambu Lab P1S | enclosed, CoreXY | 349 | 579 | USD | 256 x 256 x 256 mm |
| Bambu Lab P2S | enclosed, multi-filament | 449 | 821 | USD | 256 x 256 x 256 mm |
| Bambu Lab X2D | enclosed, dual nozzle | 599 | 899 | USD | 256 x 256 x 260 mm |
| Bambu Lab P3C | enclosed, tool changer | 1,149 | 1,699 | USD | 256 x 256 x 260 mm |
| Bambu Lab H2D | enclosed, dual nozzle + laser | 1,449 | 2,699 | USD | 350 x 320 x 325 mm |
| Creality Ender-3 V3 KE | open frame, budget | 279 | 279 | USD | not captured (spec block not in page HTML) |
| Creality K2 Plus Combo | enclosed, 350 mm class | 1,499 | 1,499 | USD | 350 x 350 x 350 mm |
| Original Prusa MINI+ (enclosure bundle) | open frame, small | 3,850 | 3,850 | CNY | 180 x 180 x 180 mm |
| Original Prusa MK4S kit | open frame, kit | 4,950 | 4,950 | CNY | 250 x 210 x 220 mm |
| CORE One+ (Gen 2) Ultimate Edition kit | enclosed, kit | 9,750 | 9,750 | CNY | 250 x 220 x 270 mm |
| QIDI Plus4 | — | no capture | no capture | — | — |

Evidence and caveats per row:

- Bambu prices are *variant* prices from the US storefront, so "lowest" is the
  machine alone and "highest" is the dearest bundle on that page (AMS combos,
  Christmas bundles, laser modules). The machine-only figure is the relevant
  one for this phase; bundles are not requirements.
- Creality serves a single variant per page but its JSON-LD did not expose the
  page's spec block; the Ender-3 V3 KE build volume is therefore **not
  captured** and is not asserted anywhere in this repo.
- Prusa prices were served in CNY. Whether that CNY price includes VAT, import
  duty or China delivery is **unknown**; the page did not state it in the
  captured text.
- QIDI could not be sampled: every request to the QIDI product surfaces
  returned HTTP 429 (seven requests across the session: three product pages, the
  storefront `products.json`, a product URL check, and two capture attempts).
  The storefront homepage itself answered, so this is rate limiting rather than
  a network failure. QIDI therefore has
  **no evidence** in this ledger and must not be ranked. The earlier assumption
  that QIDI is comparable on price is unsupported until a capture succeeds.

## Independent long-term reviews

Not collected. `all3dp.com`, `tomshardware.com` and `reddit.com` returned HTTP
403 or refused the connection from this client during the session; YouTube and
Bilibili were not attempted because their terms and rate limits differ and the
operator has not approved that sampling.

Consequence: **reliability, noise, failure rates and maintenance burden are
unmeasured in this ledger.** The weighted criteria in `RESEARCH.md` cannot be
scored yet. Any ranking now would be a guess wearing a number.

## Reading the evidence against the phase-01 use case

Use case, restated from `PLAN.md`: PLA only, non-load-bearing educational
prototypes, one operator, dedicated ventilated area, no unattended printing,
one machine, lowest sensible capital at risk.

| criterion (weight) | what the captures support | what they do not support |
|---|---|---|
| reliable PLA output (25 %) | nothing — no test prints, no review sampling | reliability of any model |
| total cost (25 %) | machine-only offers for 12 models in two currencies | CNY Bambu prices, shipping, duty, filament, spares |
| safety / workspace (20 %) | open-frame vs enclosed is visible in the page titles and spec text | measured emissions; **enclosure is not a substitute for ventilation** (NIOSH) |
| CAD / slicer compatibility (15 %) | Bambu Studio CLI is documented; PrusaSlicer/Orca are open | whether a specific profile matches a specific firmware |
| maintenance (10 %) | nothing | nozzle/plate lifetimes, part availability in CN |
| multicolor (5 %) | AMS/CFS bundles are listed | whether multicolor is needed at all in phase 01 |

Safety stays a hard gate, not a weighted term: an open-frame machine is
acceptable only in a dedicated, ventilated, non-bedroom space with no
unattended runs; an enclosure adds containment but does not remove the need
for ventilation or filtering.

## Budget envelope (planning, not a quote)

`PROCUREMENT.md` carries a 3,500–5,000 CNY printer envelope. With no Bambu CNY
price captured, that envelope can be neither confirmed nor refuted. The only
CNY observations are Prusa kits (3,850 / 4,950 / 9,750 CNY), which sit at or
above the top of the envelope.

Inference (clearly labelled as inference): if the Bambu CN storefront prices
the A1/P1S class anywhere near the observed USD machine prices, the P1S class
would land inside the envelope and the A1 class well inside it. This inference
is **not** evidence and must be replaced by a dated CNY checkout capture before
any purchase.

## Decision hypothesis (unchanged in status)

Decision hypothesis, not a decision:

- **A1** — lowest capital, open frame, PLA-first trial. Cheapest path to a real
  measured print, but requires a genuinely ventilated workspace.
- **P1S** — enclosed for +90 USD over A1 at observed machine-only prices;
  better containment story, still 256 mm class.
- **P2S / X2D / P3C** — the multi-material and dual-nozzle features are not
  needed to prove the CAD→print loop. They add cost and failure surface. Revisit
  only if Phase 02 measured a real support-material or multi-material need.

Owner decision required. Purchase is gated on: dated CNY checkout capture
(model, kit, seller, total, shipping, tax, warranty), workspace review, and a
written go/no-go in `DECISIONS.md`.

## Open questions for the next procurement pass

1. Capture 3 dated CNY checkout quotes (A1, P1S, P2S) including shipping and tax.
2. Capture QIDI Plus4 / Q1 Pro when rate limiting permits; otherwise record as
   permanently unverifiable from this client and exclude from ranking.
3. Sample 3 independent long-term reviews per shortlisted model, recording URL,
   publication date, failure reports and noise complaints; note that a review is
   one operator's anecdote, not a reliability measurement.
4. Capture the official filament price list (PLA, one manufacturer) to convert
   the measured 63 g kit mass into a material cost.
5. Confirm spare-part availability and nozzle/plate compatibility for the
   shortlisted model in the operator's region.
