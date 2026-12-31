# Did open source speed up in 2026?

Compares 20 established projects, January 1 to December 30 of each year, bots excluded. Data collected December 31, 2026.

## Summary

**The typical project merged 40% more changes in 2026 than in 2025, and the changes were larger. But the typical contributor did not merge more PRs, and typical PRs did not merge faster.** The data shows more output. It does not show that AI caused it.

- **Volume:** 17 of 20 projects merged more changes. React (-53%), Moby (-24%) and Terraform (-9%) merged fewer.
- **Size:** the median change grew in 17 of 20 projects. The typical project's median rose 33%.
- **People:** 14 of 15 PR projects had more authors, typically 41% more. PRs per author were flat (0%) and rose in only 7 of 15.
- **Timing:** the gap opened during the year, from +6% in the first quarter to +83% in the fourth.

"Typical" means the median project, so Linux and LLVM don't dominate the result.

## Volume

![Change in merged changes by project](charts/volume.svg)

The largest percentage, nginx, comes from a small base (94 to 237 PRs), and nginx only moved its development to GitHub in late 2024. Read it as adoption of GitHub at least as much as speed.

## Timing

![Monthly merged changes, 2025 and 2026](charts/monthly.svg)

| Quarter | Typical change from 2025 | Projects up |
|---|---:|---:|
| Q1 | +6% | 11 of 20 |
| Q2 | +30% | 15 of 20 |
| Q3 | +39% | 18 of 20 |
| Q4 | +83% | 18 of 20 |

## Size

![Median size of a merged change, 2025 and 2026](charts/size.svg)

VS Code changed most: its median PR went from 20 to 88 lines. Moby, nginx and Linux are the three whose median shrank.

Raw line totals are unreliable, because the largest 1% of changes often make up a third to a half of all lines (generated code, vendored files, mass renames). The tables therefore include "capped lines", which counts at most 1,000 lines per change. On that measure the typical project rose 55%.

## Contributors

![Merged PRs per active author, 2025 and 2026](charts/per_author.svg)

If AI mainly made existing contributors faster, PRs per author should rise broadly. They rose clearly in VS Code (+43%), Terraform (+69%) and Rails (+90%), modestly in Redis, Prometheus and LLVM, and were flat or down elsewhere. In most projects, the growth came with more people.

This does not rule out an AI effect. AI may help new people contribute, which would show up as more authors with few PRs each and pull the average down. Larger PRs per person would also be missed by a PR count.

**Time from opening to merge did not improve.** The median rose in 11 of 15 PR projects. Review may be a limit on speed, but this data doesn't test that.

**AI agents are rarely the named author.** They account for 691 of about 120,900 non-bot PRs in 2026 (0.6%), up from 297, nearly all in VS Code and Grafana. AI-assisted work submitted under a person's name is invisible here.

## What this can't tell you

- **Cause.** Funding, staffing, release cycles, project moves and AI all affect these numbers, and there is no comparison group.
- **A clean "before".** Agentic coding tools were already in use during 2025, so it is not a pre-AI year. That could hide part of an effect.
- **The earlier trend.** Without 2023 and 2024, normal growth can't be separated from a change in 2026.
- **Value.** More and larger changes are not the same as more useful software. Quality, reverts and bugs were not measured.
- **Other projects.** These 20 were chosen by hand for being well established. They are not a random sample.

## Method

- **Period:** January 1 to December 30 (UTC) of each year, so both years cover the same days.
- **PR projects:** every merged PR from GitHub's API, dated by merge. Size is lines added plus deleted.
- **Commit projects (marked \*):** Linux, SQLite, Postgres, Git and Go don't merge through GitHub PRs, so non-merge commits on the main branch are counted, dated by commit. A commit is usually smaller than a PR, so compare a project with itself, not with others. Author data was not collected for these.
- **Bots:** dependency, backport and release bots are excluded, using GitHub's account type plus a hand-checked list. AI coding agents are kept. PRs from deleted accounts count toward volume but not toward authors.
- **Backports:** PRs to release branches are included. The "Main branch only" column shows the result without them. CPython's growth falls from +24% to +11% on that basis.
- **Rust:** its "rollup" PRs bundle other PRs, so some of its work is counted twice in both years.

## Full tables

\* = commits, not PRs.

### Typical (median) project

| Group | Projects | Went up | Changes | Pooled changes | Median size | Capped lines | Authors | PRs per author |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 20 | 17 | +40% | +43% | +33% | +55% | n/a | n/a |
| PR projects | 15 | 12 | +40% | +47% | +44% | +80% | +41% | -0% |
| Commit projects | 5 | 5 | +40% | +39% | +23% | +36% | n/a | n/a |

"Pooled changes" adds all projects together, so Linux and LLVM dominate it.

### Volume and size

| Project | 2025 | 2026 | Change | Median size 2025 | Median size 2026 | Capped lines | Raw lines | Top 1% share 2025 | Top 1% share 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rust | 7,970 | 9,159 | +15% | 72 | 81 | +20% | +15% | 48% | 39% |
| redis | 410 | 777 | +90% | 24.5 | 46 | +116% | +174% | 38% | 56% |
| react | 1,435 | 673 | -53% | 77 | 111 | -44% | -35% | 51% | 49% |
| rails | 1,240 | 2,832 | +128% | 16 | 27 | +176% | +169% | 34% | 30% |
| cpython | 5,652 | 7,035 | +24% | 27 | 34 | +30% | +31% | 53% | 52% |
| prometheus | 737 | 1,273 | +73% | 40 | 54 | +108% | +181% | 24% | 35% |
| nginx | 94 | 237 | +152% | 22 | 15 | +124% | +106% | 34% | 16% |
| moby | 1,662 | 1,262 | -24% | 50 | 37 | -26% | +70% | 56% | 64% |
| vscode | 10,170 | 19,929 | +96% | 20 | 88 | +406% | +640% | 38% | 42% |
| llvm-project | 34,108 | 51,928 | +52% | 55 | 68 | +67% | +104% | 58% | 65% |
| kubernetes | 2,999 | 4,090 | +36% | 51 | 97 | +80% | +107% | 48% | 47% |
| terraform | 714 | 648 | -9% | 87.5 | 151.5 | -1% | -38% | 33% | 13% |
| grafana | 10,158 | 14,228 | +40% | 54 | 102 | +80% | +70% | 53% | 51% |
| envoy | 2,438 | 4,284 | +76% | 46 | 106.5 | +174% | +191% | 44% | 35% |
| kafka | 2,350 | 2,524 | +7% | 63 | 83 | +18% | -35% | 53% | 16% |
| linux * | 78,041 | 109,019 | +40% | 14 | 13 | +36% | +48% | 34% | 40% |
| sqlite * | 1,663 | 2,637 | +59% | 37 | 46 | +42% | +69% | 31% | 43% |
| postgres * | 2,816 | 3,428 | +22% | 26 | 32 | +12% | +25% | 61% | 67% |
| go * | 3,157 | 4,504 | +43% | 38 | 54 | +68% | +101% | 52% | 62% |
| git * | 2,502 | 2,923 | +17% | 21 | 24 | +19% | +39% | 38% | 46% |

### People, bots and agents (PR projects)

| Project | Authors 2025 | Authors 2026 | Change | PRs per author 2025 | PRs per author 2026 | Change | With bots | Main branch only | Agent PRs 2025 | Agent PRs 2026 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| rust | 777 | 954 | +23% | 10.26 | 9.6 | -6% | +15% | +15% | 0 | 0 |
| redis | 79 | 131 | +66% | 5.19 | 5.84 | +12% | +90% | +80% | 0 | 0 |
| react | 97 | 100 | +3% | 14.79 | 6.73 | -54% | -53% | -61% | 0 | 0 |
| rails | 394 | 474 | +20% | 3.15 | 5.97 | +90% | +153% | +135% | 0 | 1 |
| cpython | 695 | 887 | +28% | 8.13 | 7.93 | -2% | +36% | +11% | 0 | 0 |
| prometheus | 187 | 298 | +59% | 3.94 | 4.27 | +8% | +55% | +71% | 0 | 1 |
| nginx | 19 | 55 | +190% | 4.95 | 4.31 | -13% | +152% | +150% | 0 | 0 |
| moby | 84 | 134 | +60% | 19.79 | 9.42 | -52% | -5% | -24% | 0 | 0 |
| vscode | 322 | 442 | +37% | 30.66 | 43.88 | +43% | +104% | +97% | 296 | 532 |
| llvm-project | 2244 | 3159 | +41% | 15.17 | 16.44 | +8% | +52% | +51% | 0 | 0 |
| kubernetes | 500 | 677 | +35% | 6.0 | 6.04 | +1% | +36% | +38% | 0 | 0 |
| terraform | 89 | 48 | -46% | 7.98 | 13.5 | +69% | -17% | -3% | 0 | 0 |
| grafana | 404 | 619 | +53% | 23.46 | 22.15 | -6% | +42% | +59% | 0 | 148 |
| envoy | 232 | 408 | +76% | 10.5 | 10.48 | -0% | +68% | +79% | 1 | 9 |
| kafka | 216 | 308 | +43% | 10.87 | 8.19 | -25% | +7% | +6% | 0 | 0 |

### Monthly index

100 = each project's own 2025 monthly average. Values are the median across projects.

| Year | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025 | 100 | 104 | 113 | 96 | 96 | 84 | 106 | 95 | 103 | 121 | 99 | 80 |
| 2026 | 102 | 96 | 134 | 113 | 118 | 122 | 149 | 131 | 130 | 189 | 184 | 159 |

## Files

- `data/combined.csv`: one row per PR or commit
- `data/summary.csv`: one row per project
- `collect_prs.py`, `collect_commits.py`, `build_report.py`: scripts that produced the data, charts and tables
