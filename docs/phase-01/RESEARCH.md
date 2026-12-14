# Phase 01 research ledger
Access date: 2026-12-14. Sources below were located via web search; manufacturer claims are not independent performance tests. No current checkout quotes or account analytics collected.
## Hardware
| Candidate | Evidence | Fit / decision |
|---|---|---|
| A1 | [official specifications](https://bambulab.cn/zh-cn/a1/tech-specs): 256 mm cube | open frame, PLA-first low-capital trial |
| P2S | [specs](https://bambulab.cn/zh-cn/p2s/specs), [product](https://bambulab.cn/zh-cn/p2s) | provisional balanced enclosure option; verify exact kit, nozzle and AMS options |
| X2D | [product](https://bambulab.cn/zh-cn/x2d), [comparison](https://bambulab.cn/zh-cn/compare) | dual nozzle option when support/multi-material experiments justify cost |
| P3C | [specs](https://bambulab.cn/zh-cn/p3c/specs), [product](https://bambulab.cn/zh-cn/p3c) | newer multi-head candidate; more complexity than MVP needs |
Decision hypothesis: P2S if all-in budget ~6000–7500 CNY and independent ventilation available; A1 if cost dominates; these are planning envelopes, not verified sales quotes. Do not buy until official/authorized checkout price and warranty confirmed. Compare non-Bambu alternatives (Creality, Prusa, QIDI) in next procurement pass; avoid premature vendor lock-in. Weighted criteria: reliable PLA output 25%, total cost 25%, safety/workspace 20%, CAD/slicer compatibility 15%, maintenance 10%, multicolor 5%. Safety is hard gate, not tradeoff.
## Safety
[NIOSH makerspace guide 2023](https://www.cdc.gov/niosh/docs/2024-103/default.html): particle/chemical exposure and controls are material considerations. Choose dedicated ventilated area, source control where feasible; enclosure alone is insufficient. Follow manufacturer instructions; avoid bedrooms and children/pets, hot/moving components; PLA is not emission-free. No unattended operation in Phase 01.
## CAD and slicing
- [build123d installation](https://build123d.readthedocs.io/en/stable/getting_started/installation.html), [export guide](https://build123d.readthedocs.io/en/stable/how_to/import_export.html), [FAQ](https://build123d.readthedocs.io/en/v0.14.0/how_to/faq.html): Python precise geometry, STEP for CAD exchange, STL triangulated and unitless, is_valid for solid checks. Pin verified version after local installation.
- [OpenSCAD CLI](https://files.openscad.org/documentation/manual/Using_OpenSCAD_in_a_command_line_environment.html): simple scripts and batch export; backup engine.
- [Bambu Studio CLI](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage): documented local slicing/export with machine/process/filament profiles. Version-specific executable paths and profile compatibility must be tested; no device control integration assumed.
- [Codex workflow](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex), [skill evals](https://developers.openai.com/blog/eval-skills): use repo instructions and measurable workflow tests; model availability must be confirmed in local Codex, no hard-coded model alias.
## Vertical opportunities
- [University of Virginia conic teaching dataset](https://dataverse.lib.virginia.edu/dataset.xhtml?persistentId=doi%3A10.18130%2FV3%2FRUNATA), [Kent State example](https://xr.kent.edu/conic-sections/): physical conic sections have concrete learning goals and low-material examples. These are precedents, not proof of demand or license for copying. Design independently.
- [Maker Math 2022](https://www.mdpi.com/2227-7390/10/17/3069): digitally fabricated tools in math education, including gears; motivates mechanics as a second pilot.
- [Jansen et al., CHI 2015](https://researchprofiles.ku.dk/en/publications/opportunities-and-challenges-for-data-physicalization/): data physicalization as a research field. Third pilot: non-map statistical bars with explicit encoding and labels, source and version. No market demand inferred.
- [MakerWorld commercial membership announcement](https://blog.bambulab.com/empowering-our-creators-with-new-commercial-license-membership/): potential license revenue channel; region, eligibility and per-model licenses need checking. Never assume downloaded models can be sold.
## Media
Official creator entry points to verify in logged-in account: https://creator.xiaohongshu.com/ ; https://creator.douyin.com/ ; https://mp.weixin.qq.com/ . Account-specific rules and publishing access not verified. Use manual publishing and measure own posts; no scraping login walls or automatic posting.
## Open questions / next research
Collect 2–3 dated official checkout quotes, 3 independent long-term hardware reviews including failures and noise; sample 20 public model listings per vertical (URL, license, date, downloads/comments if visible, pain points); sample 10 posts per platform (visible metrics only). Do not treat downloads/likes as sales. Record unavailable metrics as null.
