#!/usr/bin/env python3
"""Per-commit sizes for projects that do not merge through GitHub PRs.

Usage: collect_commits.py <dir with bare clones> [name ...]
Clones need history from before 2025-01-01. Merge commits are excluded.
Year is the UTC committer date (when the change landed or was last rebased).
Writes data/commits/<name>.csv, one row per commit.
"""
import csv
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

REPOS = {"linux": "torvalds/linux", "sqlite": "sqlite/sqlite",
         "postgres": "postgres/postgres", "git": "git/git", "go": "golang/go"}
OUT = Path(__file__).resolve().parent / "data" / "commits"
WORKERS = max(1, (os.cpu_count() or 2) // 2)
CHUNK = 2000


def git(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=stdin,
                          check=True, stdout=subprocess.PIPE).stdout


def sizes(repo, shas):
    out = git(repo, "log", "--no-walk=unsorted", "--stdin", "--numstat",
              "-M", "--format=%x01%H%x02%at%x02%ct",
              stdin="\n".join(shas).encode()).decode("utf-8", "replace")
    rows = []
    for rec in out.split("\x01")[1:]:
        lines = rec.splitlines()
        sha, authored, committed = lines[0].split("\x02")
        added = deleted = files = 0
        for line in lines[1:]:
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            files += 1
            if parts[0] != "-":  # "-" marks a binary file
                added += int(parts[0])
                deleted += int(parts[1])
        when = [datetime.fromtimestamp(int(t), timezone.utc)
                for t in (authored, committed)]
        if when[1].year in (2025, 2026):
            rows.append([sha, when[1].year]
                        + [w.strftime("%Y-%m-%dT%H:%M:%SZ") for w in when]
                        + [added, deleted, files])
    return rows


def main():
    clones = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as pool:
        jobs = []
        for name in sys.argv[2:] or REPOS:
            repo = clones / f"{name}.git"
            # Shallow boundary commits would show the whole tree as added.
            shallow = repo / "shallow"
            skip = set(shallow.read_text().split()) if shallow.exists() else set()
            shas = [s for s in git(repo, "rev-list", "--no-merges",
                                   "HEAD").decode().split() if s not in skip]
            jobs.append((name, [pool.submit(sizes, repo, shas[i:i + CHUNK])
                                for i in range(0, len(shas), CHUNK)]))
        for name, futures in jobs:
            rows = sorted((r for f in futures for r in f.result()),
                          key=lambda r: r[3])
            with (OUT / f"{name}.csv").open("w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["repo", "sha", "year", "authored_at",
                            "committed_at", "additions", "deletions",
                            "changed_files"])
                w.writerows([REPOS[name]] + r for r in rows)
            n25 = sum(r[1] == 2025 for r in rows)
            print(f"{REPOS[name]}: 2025={n25} 2026={len(rows) - n25}", flush=True)


if __name__ == "__main__":
    main()
