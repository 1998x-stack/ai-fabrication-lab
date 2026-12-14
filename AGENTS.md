# Agent operating contract
## Mission
Develop original, reproducible, safe physical knowledge products. Start with Phase 01; read docs/phase-01/PLAN.md and RESEARCH.md before editing.
## Rules
- Research primary sources first; every material claim records URL, access date, evidence, limitations. Separate evidence, inference and hypothesis. Never invent prices, demand, print results or metrics.
- Prefer Python/build123d for exact geometry; OpenSCAD for simple constructive geometry. Use mm, explicit tolerances, deterministic parameters; keep STEP and STL distinct.
- Workflow: specification -> CAD -> geometry checks -> export -> manual slicer review -> human-approved print -> measurement -> retrospective -> publication.
- Never send print jobs, bypass firmware/security, purchase hardware or publish public posts without explicit human approval. No safety-critical/food-contact/medical parts in Phase 01.
- No secrets, private customer data, unlicensed models or copyrighted IP in this public repo. Document per-product license before distribution.
- Tests must report actual observations; missing dependencies or equipment = BLOCKED, never PASS.
- Make small commits; record design decisions and commands, versions, artifacts, test output, remaining blockers. Do not mark phase complete until exit gates pass.
