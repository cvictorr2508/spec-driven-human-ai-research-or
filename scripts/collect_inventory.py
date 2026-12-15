"""Collect a public pull-request census and changed paths from GitHub REST."""

import argparse
import csv
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

REPOSITORIES = {
    "AGRO": "unb-lamfo-or-ai-hpc/model-agrologistic",
    "CFL": "unb-lamfo-or-ai-hpc/cfl-gurobi-gnn",
    "PASCAL": "cvictorr2508/pascal-suite-python",
}
API = "https://api.github.com"
ROOT = Path(__file__).resolve().parents[1]


def credential():
    token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    if token:
        return token
    process = subprocess.run(
        ["git", "-c", "credential.interactive=never", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n", text=True,
        capture_output=True, check=False,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"},
    )
    return dict(line.split("=", 1) for line in process.stdout.splitlines() if "=" in line).get("password")


def request(path, token, *, method="GET", payload=None):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "M04-documentary-audit"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    with urlopen(Request(f"{API}{path}", headers=headers, data=data, method=method), timeout=55) as response:
        return json.load(response) if response.status != 204 else None, response.headers


def pages(path, token):
    separator = "&" if "?" in path else "?"
    page = 1
    while True:
        rows, headers = request(f"{path}{separator}per_page=100&page={page}", token)
        yield from rows
        if 'rel="next"' not in headers.get("Link", ""):
            return
        page += 1


def census(project, repo, cutoff, token):
    rows = []
    for item in pages(f"/repos/{repo}/pulls?state=all&sort=created&direction=asc", token):
        if item["created_at"] > cutoff:
            continue
        merged = item.get("merged_at") or ""
        closed = item.get("closed_at") or ""
        merged = merged if merged <= cutoff else ""
        closed = closed if closed <= cutoff else ""
        rows.append({
            "project": project, "repository": repo, "number": item["number"],
            "title": item["title"], "url": item["html_url"], "created_at": item["created_at"],
            "closed_at": closed, "merged_at": merged,
            "status": "merged" if merged else "closed_unmerged" if closed else "open",
            "base_ref": item["base"]["ref"], "head_ref": item["head"]["ref"],
            "head_sha": item["head"]["sha"], "merge_sha": item["merge_commit_sha"] if merged else "",
        })
    return rows


def changed(row, token):
    route = f"/repos/{row['repository']}/pulls/{row['number']}/files"
    files = list(pages(route, token))
    return [{"project": row["project"], "number": row["number"], "path": item["filename"],
             "change": item["status"], "previous_path": item.get("previous_filename", "")}
            for item in files]


def timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cutoff", default=timestamp(), help="UTC ISO 8601 timestamp, ending in Z")
    parser.add_argument("--output", type=Path, default=ROOT / "appendix" / "data")
    parser.add_argument("--files", action="store_true", help="Also retrieve file lists for every PR (authenticated API recommended)")
    args = parser.parse_args()
    if datetime.strptime(args.cutoff, "%Y-%m-%dT%H:%M:%SZ").strftime("%Y-%m-%dT%H:%M:%SZ") != args.cutoff:
        parser.error("use a zero-padded UTC timestamp")
    token = credential()
    print(f"Cut-off {args.cutoff}; API authentication {'present' if token else 'absent'}", flush=True)
    args.output.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as executor:
        batches = executor.map(lambda pair: census(*pair, args.cutoff, token), REPOSITORIES.items())
        rows = [row for batch in batches for row in batch]
        write_csv(args.output / "pull-requests.csv", rows)
        print(f"{len(rows)} PRs captured", flush=True)
        if args.files:
            batches = executor.map(lambda row: changed(row, token), rows)
            paths = [item for batch in batches for item in batch]
            write_csv(args.output / "changed-paths.csv", paths)
            print(f"{len(paths)} changed path records captured", flush=True)
    (args.output / "inventory-metadata.json").write_text(
        json.dumps({"cutoff_utc": args.cutoff, "retrieved_utc": timestamp(), "repositories": REPOSITORIES,
                    "source": "GitHub REST /repos/{owner}/{repo}/pulls?state=all",
                    "include_changed_paths": args.files}, indent=2) + "\n", encoding="utf-8",
    )


if __name__ == "__main__":
    main()
