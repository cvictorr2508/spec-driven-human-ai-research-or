# Data appendix

The inventory and coding refer to the three public repositories listed in [collection metadata](data/inventory-metadata.json). Timestamps are UTC. Each episode carries its research scope, date bounds and evidence limits. Empty fields in the model register represent unavailable evidence.

| File | Unit and identifiers | Use |
| --- | --- | --- |
| [pull-requests.csv](data/pull-requests.csv) | A PR identified by project and number | Public census and observed state, refs, timestamps and SHAs |
| [changed-paths.csv](data/changed-paths.csv) | A path identified by project, PR number and file path | Changes as reported by GitHub REST, including prior paths for renames |
| [pr-screening.csv](data/pr-screening.csv) | One row per PR | Pipe-delimited, rule-based screening tags derived from titles and paths |
| [episodes.csv](data/episodes.csv) | An episode identified by episode ID | Scoped objective, specification, implementation, checks, dispositions and limits |
| [evidence-sources.csv](data/evidence-sources.csv) | A documented observation linked to an episode | Source type, support and link |
| [model-attribution.csv](data/model-attribution.csv) | A reported tool or attribution gap | Provider, exact identifier, version, dates, configuration and eligibility evidence |
| [openai-account-models.csv](data/openai-account-models.csv) | An observed model label in an account dashboard window | Supplemental account-level evidence. See the [attribution notes](attribution.md) for provenance and limits. |
| [repository-refs.csv](data/repository-refs.csv) | One observed branch tip per project and branch | Branch and immutable commit identities |
| [inventory-metadata.json](data/inventory-metadata.json) | Collection event | Repositories, UTC cut-off, retrieval time and source endpoints |

The source contains 326 PRs and 9,445 changed-path records. CFL-GNN PR 4 has zero changed files in the REST metadata. Its recorded change cancellation remains in the PR inventory. [PR 4](https://github.com/unb-lamfo-or-ai-hpc/cfl-gurobi-gnn/pull/4).

The V1–V4 columns use `1` for performed, `0` for documented omission, `NA_NOT_APPLICABLE` for out-of-scope and `NA_UNAVAILABLE` for unknown. The episode and evidence registers contain public source links and interpretive summaries. They exclude private prompts and restricted HPC materials. See the [audit protocol](protocol.md) for coding thresholds and the repository README for regeneration.
