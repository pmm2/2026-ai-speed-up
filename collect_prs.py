#!/usr/bin/env python3
"""Collect every PR merged in 2025 and 2026 for the PR-based projects.

Needs GITHUB_TOKEN (or GH_TOKEN) with public read access only.
Writes data/prs/<owner>__<repo>.csv, one row per merged PR. Finished repos
are skipped on rerun. Usage: collect_prs.py [owner/repo ...]
"""
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPOS = """nginx/nginx redis/redis kubernetes/kubernetes python/cpython
rust-lang/rust react/react microsoft/vscode rails/rails apache/kafka
prometheus/prometheus grafana/grafana moby/moby hashicorp/terraform
envoyproxy/envoy llvm/llvm-project""".split()

OUT = Path(__file__).resolve().parent / "data" / "prs"
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
WORKERS = 4  # modest, to stay clear of GitHub's secondary rate limits
PAGE = 50
FIELDS = ["repo", "number", "year", "created_at", "merged_at", "author",
          "author_type", "base_branch", "additions", "deletions",
          "changed_files", "commits"]
QUERY = """query($q:String!,$n:Int!,$after:String){
 search(type:ISSUE,query:$q,first:$n,after:$after){
  issueCount pageInfo{hasNextPage endCursor}
  nodes{...on PullRequest{number createdAt mergedAt baseRefName
   author{login __typename} additions deletions changedFiles
   commits{totalCount}}}}}"""


def gql(variables):
    body = json.dumps({"query": QUERY, "variables": variables}).encode()
    error = None
    for attempt in range(8):
        wait = min(2 ** attempt, 60)
        try:
            req = urllib.request.Request(
                "https://api.github.com/graphql", data=body,
                headers={"Authorization": "Bearer " + TOKEN,
                         "User-Agent": "pr-stats-script"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
            if not data.get("errors"):
                return data["data"]["search"]
            error = data["errors"]
            if any(e.get("type") == "RATE_LIMITED" for e in error):
                reset = int(resp.headers.get("X-RateLimit-Reset", 0))
                wait = max(reset - time.time(), 0) + 5
        except urllib.error.HTTPError as e:
            if e.code == 401:
                raise SystemExit("GitHub rejected the token (401)")
            error = e
            if e.code in (403, 429):
                wait = int(e.headers.get("Retry-After") or 60)
        except (OSError, ValueError) as e:
            error = e
        time.sleep(wait)
    raise RuntimeError(f"giving up on {variables}: {error}")


def fetch(repo, start, end):
    """PRs merged in [start, end]. Search caps at 1000 hits, so split."""
    fmt = "%Y-%m-%dT%H:%M:%SZ"
    q = (f"repo:{repo} is:pr is:merged "
         f"merged:{start.strftime(fmt)}..{end.strftime(fmt)}")
    page = gql({"q": q, "n": PAGE, "after": None})
    if page["issueCount"] > 900:
        mid = start + timedelta(seconds=int((end - start).total_seconds()) // 2)
        return (fetch(repo, start, mid)
                + fetch(repo, mid + timedelta(seconds=1), end))
    expected, nodes = page["issueCount"], list(page["nodes"])
    while page["pageInfo"]["hasNextPage"]:
        page = gql({"q": q, "n": PAGE, "after": page["pageInfo"]["endCursor"]})
        nodes += page["nodes"]
    if len(nodes) != expected:
        print(f"WARNING {repo} {start:%F}..{end:%F}: expected {expected}, "
              f"got {len(nodes)}", file=sys.stderr, flush=True)
    return nodes


def months():
    for year in (2025, 2026):
        for m in range(1, 13):
            start = datetime(year, m, 1, tzinfo=timezone.utc)
            nxt = datetime(year + m // 12, m % 12 + 1, 1, tzinfo=timezone.utc)
            yield start, nxt - timedelta(seconds=1)


def main():
    if not TOKEN:
        raise SystemExit("Set GITHUB_TOKEN first")
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        jobs = []
        for repo in sys.argv[1:] or REPOS:
            path = OUT / (repo.replace("/", "__") + ".csv")
            if path.exists():
                print(f"{repo}: already collected, skipping")
                continue
            jobs.append((repo, path, [pool.submit(fetch, repo, a, b)
                                      for a, b in months()]))
        for repo, path, futures in jobs:
            prs = {n["number"]: n for f in futures for n in f.result()}
            tmp = path.with_suffix(".tmp")
            with tmp.open("w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(FIELDS)
                for n in sorted(prs.values(), key=lambda n: n["mergedAt"]):
                    a = n["author"] or {"login": "", "__typename": "Deleted"}
                    w.writerow([repo, n["number"], n["mergedAt"][:4],
                                n["createdAt"], n["mergedAt"], a["login"],
                                a["__typename"], n["baseRefName"],
                                n["additions"], n["deletions"],
                                n["changedFiles"], n["commits"]["totalCount"]])
            tmp.rename(path)
            print(f"{repo}: {len(prs)} merged PRs", flush=True)


if __name__ == "__main__":
    main()
