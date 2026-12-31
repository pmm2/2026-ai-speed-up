# Did open source speed up in 2026?

A comparison of 20 established open source projects in 2025 and 2026, the year agentic AI coding tools took off. It covers 429,228 merged PRs and commits.

**The typical (median) project merged 40% more changes, but PRs per contributor stayed flat.** The data shows what changed, not how much of it AI caused.

| Typical project | 2025 → 2026 |
|---|---:|
| Merged changes | +40% |
| Median size of a change | +33% |
| Active contributors* | +41% |
| Merged PRs per contributor* | flat |

\* 15 projects that merge through GitHub PRs. Linux, SQLite, Postgres, Git and Go are measured by commits instead.

![Merged PRs per active author, 2025 and 2026](charts/per_author.svg)

**[Read the full report](REPORT.md)** for all charts, the method and the limitations.

## Data

- `data/combined.csv`: one row per PR or commit
- `data/summary.csv`: one row per project
- `data/prs/`, `data/commits/`: the collected data for each project

## Reproduce

Needs Python 3.9+ and Git, with no extra packages. To rebuild the tables and charts from the included data:

```sh
python3 build_report.py
```

To collect the PRs again, delete `data/prs/` and run the collector with a GitHub token that can read public repositories. It took almost two hours.

```sh
GITHUB_TOKEN=... python3 collect_prs.py
```

To collect the commits again:

```sh
mkdir -p clones
for r in torvalds/linux sqlite/sqlite postgres/postgres git/git golang/go; do
  git clone --bare --single-branch --shallow-since=2024-12-01 \
    "https://github.com/$r.git" "clones/${r#*/}.git"
done
python3 collect_commits.py clones
```

The text in `REPORT.md` is written by hand, so update it if the numbers change.
