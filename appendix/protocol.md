# Documentary audit protocol

## Scope and unit

The cut-off is 15 December 2026 at 13:37:12 UTC. The source projects share researchers and parts of the software and governance environment. They constitute related cases with embedded episodes. An episode is a bounded sequence around an OR objective or discrepancy. Identifiers and dates come from observable events. In-progress episodes retain a blank end date. The archival start of a project and the start of an episode are separate fields.

Level A is a census of public PRs fetched with pagination across all states. Creation, closure and merge timestamps define the state at cut-off. The titles and changed paths feed a rule-based multi-label screen. The PR tags identify what to inspect and are subject to false positives, false negatives and coverage differences across repositories. Editorial and automated metadata can change after collection. The source PR URLs permit verification of descriptions without copying entire conversations into the research release.

Level B is a retrospective purposive reconstruction. Include a distinct OR-related goal or discrepancy with a public anchor to the design, implementation, verification or disposition. Exclude generic repository setup, automated maintenance and unanchored retrospective recollections as episode evidence. Record documented approvals, cancellation, time limits, failures, corrections and unfinished work where available. Variation by project, technical task and documentary outcome guided initial selection. The episode set followed a preliminary reading of the source cases and is exploratory. It has one coding pass.

## Historical phases and observations

Code a phase only if an observed source relates to it. F1 is initial scientific formulation, F2 is program decomposition, F3 is AI-assisted implementation, F4 is verification and correction, F5 is specification consolidation and F6 is scientific consolidation. Phases may overlap. F1 and F2 are unassigned in this release because the available evidence does not date those program-level events. Phase labels describe work and cannot establish adoption of the later specification-driven approach at an earlier date.

## Coding decisions

| Field | Decision rule |
| --- | --- |
| Specification | A traceable contemporaneous contract, a later reconstruction grounded in a source, or unavailable. |
| AI evidence | A verified run identifies exact model and action. Tool-only attribution identifies a tool without sufficient run identity. Agent-only evidence records an agent role without verified tool and model identity. Unattributed means the inspected sources did not establish a role. |
| Human disposition | A dated record attributed to a human role documents intent, permission, acceptance, revision, deferral or rejection for the episode objective. Authorization to start alone does not establish acceptance. |
| Evidence traceability | An objective and implementation identity link to verification proportionate to the claim and a dated decision about the scoped outcome. Retrospective records carry their provenance limitations. |
| Outcome | Accepted, corrected, rejected, inconclusive or unverifiable. A result qualified at the software or contract scope may be accepted at that scope. Explicitly retired proposals are rejected. An inconclusive episode can include a qualified negative observation. |
| Corrective intervention | A substantive correction is recorded with its discrepancy, action and scope. The denominator is concluded episodes with assessable documentary outcomes. |
| V1–V4 | Code 1 for a documented performed check and 0 for a documented omission of an applicable check. Distinguish applicability from unavailable evidence. Record a check's unfavorable result in the verification or outcome text. |

A merge can integrate a scientific correction, an editorial decision, or even a cancellation with zero changed files. Authority and interpretation require their own documentary anchors. Cross-case proportions are descriptive for this episode set and carry no independence or population assumption.

## Reproduction and extension

Each evidence row names an observation and a URL. Prefer commit anchors for editable files and a dated source for decisions. Treat author-supplied execution receipts according to their recorded provenance. Do not change the frozen input when adding a new collection. An extension should freeze the revised selection rules, add the new source snapshot and keep disagreements between coders, if independent coding is performed.
