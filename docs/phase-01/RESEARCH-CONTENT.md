# Phase 01 — content platform survey (status: blocked)

Attempted 2026-12-14, 11:11 UTC, from a single client with no logged-in
session. Captures are in `experiments/quotes/`.

| platform | URL attempted | result |
|---|---|---|
| MakerWorld | `https://makerworld.com/en/3d-models` | HTTP 403 Forbidden |
| Printables | `https://www.printables.com/` | connection reset by peer |
| 小红书 (Xiaohongshu) | `https://www.xiaohongshu.com/explore` | connection reset by peer |
| 抖音 (Douyin) | `https://www.douyin.com/` | connection reset by peer |

**Status: BLOCKED.** No listing, model, caption, view count, save count or
comment from any of these platforms was observed in this session. Nothing in
this repository describes what is popular on those platforms, because nothing
was seen. Board-level claims such as "conic-section kits are trending" would be
invented and are therefore absent.

Why automated sampling stops here (and should):

- MakerWorld and Printables gate anonymous traffic; circumventing that gate
  (rotating user agents, proxies, headless browsers with stealth patches) is
  both fragile and against the spirit of the platform terms.
- 小红书 and 抖音 require a logged-in session for most surfaces, and scraping
  behind a login wall is explicitly out of scope in `AGENTS.md`.
- Visible engagement numbers are not demand. A model with many downloads is not
  evidence that anyone will pay for a physical kit; the Phase 05 gate needs
  qualified demand signals, not counters.

## Manual protocol for the operator (replaces automated sampling)

Run this with a normal logged-in browser, one sitting, and record only what is
visibly on screen. Ten items per platform is the target; record `null` for
anything not displayed.

For each sampled item record:

1. URL, platform, date observed.
2. Title, hook (first 3 seconds for video), format (images / video length).
3. Visible metrics exactly as shown: views, likes, saves, comments, downloads.
4. Whether the item sells something, links to a shop, or is free.
5. License shown on the model page (MakerWorld / Printables), verbatim.
6. The audience question in the comments ("where do I buy this?", "does it fit
   a 50 mm cone?"), paraphrased, no usernames.
7. One line on what the creator did that we could reproduce with our own
   geometry and our own footage.

Storage: one row per item in a new file `docs/phase-01/CONTENT-SAMPLE.md`, with
an `observed_at` column. Do not paste screenshots of other people's content
into this repository.

## What must be true before the content pilot can start

- A physical MATH-001 kit exists and has been photographed (blocked on hardware).
- The model licence for the kit is chosen and written into
  `products/mathematics/conic-sections/SPEC.md` (not done; needs the owner).
- Platform publisher accounts and their current creator rules are checked
  inside the logged-in account (Xiaohongshu creator centre, Douyin creator
  centre, WeChat MP). Rules change; a rule read today is only valid today.
- Publication remains manual. No automation, no scheduled posting, no paid
  boost in the initial pilot.

## Content hypotheses (untested, to be falsified by the pilot)

Each hypothesis is written so that it can fail:

- H1: a 15–20 s clip showing one plane angle producing one curve family
  (circle → ellipse → parabola → hyperbola) holds attention past 50 % on Douyin.
- H2: a 6–9 image Xiaohongshu post that pairs the printed kit with the equation
  `x^2 + y^2 = z^2 tan^2(30°)` earns saves rather than likes.
- H3: a WeChat long post that documents the design decisions (apex truncation,
  why the hyperbola needs two nappes) attracts qualified questions, defined as a
  question about use in a classroom, not a compliment.

Evidence needed: own-post analytics (24 h and 7 d), plus at least two
independent qualified demand signals before Phase 05 treats interest as real.
