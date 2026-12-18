# Data appendix

The inventory and coding refer to the three public repositories listed in [collection metadata](data/inventory-metadata.json). Timestamps are UTC. Each episode carries its research scope, date bounds and evidence limits. Empty fields in the model register represent unavailable evidence.

| File | Unit and identifiers | Use |
| --- | --- | --- |
| [pull-requests.csv](data/pull-requests.csv) | A PR identified by project and number | Public census and observed state, refs, timestamps and SHAs |
| [changed-paths.csv](data/changed-paths.csv) | A path identified by project, PR number and file path | Changes as reported by GitHub REST, including prior paths for renames |
| [pr-screening.csv](data/pr-screening.csv) | One row per PR | Pipe-delimited, rule-based screening tags derived from titles and paths |
| [episodes.csv](data/episodes.csv) | An episode identified by episode ID | Scoped objective, specification, implementation, checks, dispositions and limits |
| [extended-episodes.csv](data/extended-episodes.csv) | One substantive episode per source PR | Documented evidence domain, support, campaign family and public source. See the [extended audit protocol](expanded-audit.md). |
| [agrologistic-gurobi14-hpc.csv](data/agrologistic-gurobi14-hpc.csv) | One validated fixed-policy AMD run per warehouse population | Native version, model dimensions, quality, timing, distinct memory measures and archive check |
| [evidence-sources.csv](data/evidence-sources.csv) | A documented observation linked to an episode | Source type, support and link |
| [model-attribution.csv](data/model-attribution.csv) | A reported tool or attribution gap | Provider, exact identifier, version, dates, configuration and eligibility evidence |
| [openai-account-models.csv](data/openai-account-models.csv) | An observed model label in an account dashboard window | Supplemental account-level evidence. See the [attribution notes](attribution.md) for provenance and limits. |
| [repository-refs.csv](data/repository-refs.csv) | One observed branch tip per project and branch | Branch and immutable commit identities |
| [inventory-metadata.json](data/inventory-metadata.json) | Collection event | Repositories, UTC cut-off, retrieval time and source endpoints |

The source contains 326 PRs and 9,445 changed-path records. CFL-GNN PR 4 has zero changed files in the REST metadata. Its recorded change cancellation remains in the PR inventory. [PR 4](https://github.com/unb-lamfo-or-ai-hpc/cfl-gurobi-gnn/pull/4).

The V1–V4 columns use `1` for performed, `0` for documented omission, `NA_NOT_APPLICABLE` for out-of-scope and `NA_UNAVAILABLE` for unknown. The episode and evidence registers contain public source links and interpretive summaries. They exclude private prompts and restricted HPC materials. See the [audit protocol](protocol.md) for coding thresholds and the repository README for regeneration.

The Gurobi 14 extract supplies run-level detail for AGRO-03. The three rows refer to the nine-scenario $K=4$ campaign and retain the project's independent validation and remote archive checksum fields. The clocks use seconds, and the final relative gap uses percent. Worker-tree RSS and the cgroup and Slurm measures use GiB. Solver-managed memory uses decimal GB. The [case synthesis](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/559990c39e9bf3b6b8f4ee6ace2fcf5edd082124/docs/evidence/mvp3_sto_scale_synthesis_20261207.json) gives the original values, job profiles, phase samples and effective input and archive identities. The historic h215 interruption, accepted retry and replication appear in [Agrologistic Appendix G](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e8944d9bab0bd59c31f80df6f3467587f451b8cf/manuscript/mvp3-review/supplement.tex#L4438).

The methodology reproduces the [Human–AI workflow figure](https://github.com/unb-lamfo-or-ai-hpc/model-agrologistic/blob/e8944d9bab0bd59c31f80df6f3467587f451b8cf/manuscript/figures/human_ai_workflow.png) from Agrologistic Appendix B. The original figure carries the [Model Agrologistic MIT notice](../figures/human-ai-workflow.LICENSE).
