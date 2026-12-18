"""Validate the frozen documentary corpus and regenerate the manuscript tables."""

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "appendix" / "data"
GENERATED = ROOT / "appendix" / "generated"
PROJECTS = {"AGRO": "C1", "CFL": "C2", "PASCAL": "C3"}
PR_STATES = ("merged", "open", "closed_unmerged")
OUTCOMES = ("ACCEPTED", "CORRECTED", "REJECTED", "INCONCLUSIVE", "UNVERIFIABLE")
VERIFICATION = ("1", "0", "NA_NOT_APPLICABLE", "NA_UNAVAILABLE")
LEVELS = ("v1", "v2", "v3", "v4")
SCREEN = {
    "mathematical_formulation": r"objective|penalt|milp|formulation|nonanticip|recourse|scalar|constraint",
    "scientific_specification": r"contract|protocol|mandate|acceptance|specification|roadmap",
    "software_implementation": r"^src/|^scripts/|implement|solver integration|refactor",
    "verification_testing": r"tests?/|\.github/workflows/|regression|verif|qualification|checks?",
    "experimental_design": r"split|budget|benchmark|experiment|warm.start|campaign|evaluation",
    "hpc_instrumentation": r"slurm|npad|telemetry|profiling|gpu|memory|runtime|instrument|hpc",
    "scientific_validation": r"residual|narrative claims|independent audit|validation|optimality|scientific review",
    "data_provenance": r"provenance|checksum|lineage|dataset|checkpoint|receipt|manifest|data/",
    "documentation": r"docs/|readme|documentation|handoff|runbook",
    "manuscript_preparation": r"manuscript|appendi[xc]|editorial|quarto|pages|bibliograph|publication",
    "corrective_intervention": r"\bfix\b|correc|repair|reconcil|regression|restore|recover|retire|replac",
    "maintenance": r"chore|maintenance|dependency|release|format|lint",
}


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def read_csv(name):
    with (DATA / name).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
    require(rows and all(None not in row and None not in row.values() for row in rows), name)
    return rows


def indexed(rows, keys):
    result = {tuple(row[key] for key in keys): row for row in rows}
    require(len(result) == len(rows), f"Duplicate key: {keys}")
    return result


def validate(prs, paths, episodes, sources, models, refs, snapshot):
    pull_index = indexed(prs, ("project", "number"))
    episode_index = indexed(episodes, ("episode_id",))
    indexed(paths, ("project", "number", "path"))
    indexed(sources, ("source_id",))
    indexed(models, ("record_id",))
    indexed(refs, ("project", "branch"))
    require({row["project"] for row in prs} == set(PROJECTS), "Unexpected PR projects")
    require({(row["project"], row["branch"]) for row in refs} ==
            {(project, branch) for project in PROJECTS for branch in ("main", "develop")}, "Missing refs")
    require(all(re.fullmatch(r"[0-9a-f]{40}", row["commit_sha"]) for row in refs), "Invalid SHA")
    cutoff = snapshot["cutoff_utc"]
    observed_paths = {(row["project"], row["number"]) for row in paths}
    require(observed_paths <= pull_index.keys(), "Orphan changed path")
    for row in prs:
        repo = snapshot["repositories"][row["project"]]
        require(row["repository"] == repo, f"Repository mismatch: {row['url']}")
        require(row["created_at"] <= cutoff, f"PR after cut-off: {row['url']}")
        require(row["status"] in PR_STATES, f"Invalid PR state: {row['url']}")
        require(row["status"] == ("merged" if row["merged_at"] else
                "closed_unmerged" if row["closed_at"] else "open"), f"Inconsistent PR state: {row['url']}")
        for timestamp in (row["closed_at"], row["merged_at"]):
            require(not timestamp or row["created_at"] <= timestamp <= cutoff,
                    f"Inconsistent PR date: {row['url']}")
    require({row["episode_id"] for row in sources} == {key[0] for key in episode_index}, "Missing episode anchor")
    require(all(row["url"].startswith("https://github.com/") for row in sources), "Invalid source URL")
    for row in episodes:
        label = row["episode_id"]
        require(row["outcome"] in OUTCOMES, f"{label}: outcome")
        require(row["specification_basis"] in {"contemporaneous", "reconstructed", "unavailable"},
                f"{label}: specification basis")
        require(row["human_disposition"] in {"documented", "unavailable"}, f"{label}: disposition")
        require(row["ai_evidence"] in {"run_verified", "tool_only", "agent_only", "unattributed"}, f"{label}: AI evidence")
        for field in ("correction", "evidence_traceable"):
            require(row[field] in {"yes", "no"}, f"{label}: {field}")
        require((row["outcome"] == "CORRECTED") == (row["correction"] == "yes"), f"{label}: correction")
        start = date.fromisoformat(row["start_date"])
        end = date.fromisoformat(row["end_date"]) if row["end_date"] else None
        require(start.isoformat() <= cutoff[:10] and (end is None or start <= end), f"{label}: dates")
        require(end is not None or row["outcome"] in {"INCONCLUSIVE", "UNVERIFIABLE"}, f"{label}: missing endpoint")
        require(all(row[field] in VERIFICATION for field in LEVELS), f"{label}: verification")
        for number in row["pr_numbers"].split("|"):
            require((row["project"], number) in pull_index, f"{label}: PR {number} outside corpus")
    statuses = {"VERSION_UNRESOLVED", "INSUFFICIENT_EVIDENCE", "VERIFIED_2026_RELEASE", "VERIFIED_EARLIER_RELEASE"}
    for row in models:
        require(row["project"] in PROJECTS and row["status"] in statuses, f"Unknown model row: {row['record_id']}")
        if row["status"].startswith("VERIFIED"):
            require(all(row[field] for field in ("exact_model_id", "exact_version", "public_release_date", "access_date")),
                    f"Incomplete verified model record: {row['record_id']}")
    return observed_paths


def screen_prs(prs, paths):
    grouped_paths = defaultdict(list)
    for row in paths:
        grouped_paths[row["project"], row["number"]].append(row["path"])
    published = [["project", "number", "screening_tags"]]
    for pr in prs:
        scope = "\n".join([pr["title"], *grouped_paths[pr["project"], pr["number"]]])
        tags = [label for label, rule in SCREEN.items() if re.search(rule, scope, re.IGNORECASE | re.MULTILINE)]
        published.append([pr["project"], pr["number"], "|".join(tags) or "unclassified"])
    return published


def table(header, rows, caption, label):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines.extend("| " + " | ".join(map(str, row)) + " |" for row in rows)
    return "\n".join([*lines, "", f": {caption} {{#tbl-{label}}}", ""])


def render_tables(prs, episodes, paths, snapshot):
    statuses = Counter((row["project"], row["status"]) for row in prs)
    counts = [[name, *[statuses[project, state] for state in PR_STATES],
               sum(statuses[project, state] for state in PR_STATES)] for project, name in PROJECTS.items()]
    counts.append(["All", *[sum(statuses[project, state] for project in PROJECTS) for state in PR_STATES], len(prs)])
    stamp = snapshot["cutoff_utc"].replace("T", " ").replace("Z", " UTC")
    census = table(["Case", "Merged", "Open", "Closed unmerged", "Total"], counts,
                   f"Public pull requests at {stamp}. The inventory includes {len(paths):,} changed-path records.", "census")
    dispositions = Counter(row["outcome"] for row in episodes)
    n = len(episodes)
    assessable = [row for row in episodes if row["end_date"] and row["outcome"] != "UNVERIFIABLE"]
    measures = [
        ("Contemporaneous specification", sum(row["specification_basis"] == "contemporaneous" for row in episodes), n),
        ("Reconstructed specification", sum(row["specification_basis"] == "reconstructed" for row in episodes), n),
        ("Evidence traceability", sum(row["evidence_traceable"] == "yes" for row in episodes), n),
        ("Human decision", sum(row["human_disposition"] == "documented" for row in episodes), n),
        ("Documented correction", sum(row["correction"] == "yes" for row in assessable), len(assessable)),
    ]
    indicators = table(["Indicator", "Documented", "Eligible"], measures,
                       "Documentary coverage in the purposively selected episodes.", "indicators")
    outcomes = table(["Disposition", "Episodes"], [(outcome.title(), dispositions[outcome]) for outcome in OUTCOMES],
                     "Disposition of the selected episodes.", "outcomes")
    legend = {"1": "Performed", "0": "Omitted", "NA_NOT_APPLICABLE": "N/A", "NA_UNAVAILABLE": "Unknown"}
    rows = [[row["episode_id"], row["start_date"], row["end_date"] or "Unresolved",
             *[legend[row[level]] for level in LEVELS]] for row in episodes]
    coverage = table(["Episode", "Start", "End", "V1", "V2", "V3", "V4"], rows,
                     "Verification incidence and documentary date bounds.", "verification")
    return {"census.qmd": census, "indicators.qmd": indicators, "outcomes.qmd": outcomes, "verification.qmd": coverage}


def extended_summary(rows, prs):
    inventory = indexed(prs, ("project", "number"))
    indexed(rows, ("project", "number"))
    support = ("native", "technical", "documentary", "limited")
    counts = Counter()
    for row in rows:
        key = (row["project"], row["number"])
        source = inventory.get(key)
        require(source is not None, f"Extended episode outside the frozen inventory: {key}")
        require((row["created_at"], row["url"]) == (source["created_at"], source["url"]),
                f"Extended episode identity mismatch: {key}")
        require(row["domain"] in {"formulation", "protocol", "evidence"} and row["support"] in support,
                f"Invalid extended episode coding: {key}")
        require(row["campaign_family"] and row["observation"], f"Missing audit evidence: {key}")
        counts[row["project"], row["support"]] += 1
    summary = []
    for project, name in PROJECTS.items():
        values = [counts[project, item] for item in support]
        summary.append([name, *values, sum(values)])
    summary.append(["All", *[sum(record[column] for record in summary) for column in range(1, 6)]])
    return table(["Case", "Native", "Technical", "Documentary", "Limited", "Total"], summary,
                 "Primary support recorded in the extended episode audit.", "extended-audit")


def write_csv(path, rows, check):
    from io import StringIO

    stream = StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    output(path, stream.getvalue(), check)


def output(path, content, check):
    if check:
        require(path.is_file() and path.read_text(encoding="utf-8") == content, f"Regenerate {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check committed analytical outputs without writing")
    args = parser.parse_args()
    inputs = ("pull-requests.csv", "changed-paths.csv", "episodes.csv", "evidence-sources.csv",
              "model-attribution.csv", "repository-refs.csv")
    prs, paths, episodes, sources, models, refs = [read_csv(name) for name in inputs]
    snapshot = json.loads((DATA / "inventory-metadata.json").read_text(encoding="utf-8"))
    covered_prs = validate(prs, paths, episodes, sources, models, refs, snapshot)
    account_models = read_csv("openai-account-models.csv")
    indexed(account_models, ("capture_id", "model_label"))
    for row in account_models:
        require(row["attribution_scope"] == "account" and row["model_label"].startswith("gpt-"),
                f"Unexpected account attribution: {row}")
        require(date.fromisoformat(row["period_start"]) <= date.fromisoformat(row["period_end"]),
                f"Invalid account dashboard window: {row}")
    write_csv(DATA / "pr-screening.csv", screen_prs(prs, paths), args.check)
    for name, content in render_tables(prs, episodes, paths, snapshot).items():
        output(GENERATED / name, content, args.check)
    extended = read_csv("extended-episodes.csv")
    output(GENERATED / "extended-audit.qmd", extended_summary(extended, prs), args.check)
    print(f"Verified {len(prs)} PRs, {len(paths)} paths across {len(covered_prs)} PRs, "
          f"{len(episodes)} detailed and {len(extended)} extended episodes, "
          f"{len(sources)} evidence links, {len(models)} model records "
          f"and {len(account_models)} supplemental account observations.")


if __name__ == "__main__":
    main()
