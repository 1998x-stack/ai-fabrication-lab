# Experiments

One directory per experiment. An experiment record exists so that a later
reader can tell the difference between "we designed this" and "we measured
this". Nothing here may contain a print result that did not happen.

Rules:

- Every experiment states a falsifiable hypothesis, the exact commands and
  parameter values used, the artefacts with hashes, and the acceptance limits
  *before* any observation is made.
- Measurements are recorded raw (each reading), never averaged over the log.
- A blocked step says BLOCKED and names the missing equipment or approval.
- Photographs go in `photos/` with a date and a one-line caption; renders are
  labelled as renders, never presented as photos.

| ID | experiment | digital state | physical state |
|---|---|---|---|
| E01 | diametral-clearance coupon | generated and geometrically verified | BLOCKED (no printer) |
| E02 | MATH-001 conic-section kit | designed, exported, maths verified | BLOCKED (no printer) |
