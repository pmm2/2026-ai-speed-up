#!/usr/bin/env python3
"""Combine the collected data and compute the 2025 vs 2026 comparison.

Writes to <out> (default: this folder): data/combined.csv, data/summary.csv,
data/tables.md and charts/*.svg. Missing projects are reported, not hidden.
Usage: build_report.py [out]
"""
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
EXPECTED = 20
CUTOFF = "12-30"  # compare Jan 1 - Dec 30 (UTC) in both years
CAP = 1000        # lines counted per change in the capped total
AGENTS = {"copilot-swe-agent", "cursor", "claude", "devin-ai-integration",
          "google-labs-jules", "chatgpt-codex-connector", "openhands-agent"}
USER_BOTS = {"renovate-bot", "rails-bot", "rustbot", "vscodebot-pr",
             "facebook-github-bot", "miss-islington", "llvmbot",
             "k8s-ci-robot", "k8s-release-robot", "bors", "rust-bors",
             "hc-github-team-tf-core", "forking-google-bazel-bot",
             "google-llvm-bazel-bot", "git-hub-robot"}
BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
COLUMNS = ["repo", "unit", "id", "year", "landed_at", "created_at", "author",
           "author_kind", "base_branch", "is_default_branch", "additions",
           "deletions", "size", "changed_files"]


def kind(row):
    if row["author"] in AGENTS:
        return "ai_agent"
    if row["author_type"] == "Bot" or row["author"] in USER_BOTS:
        return "bot"
    return "deleted" if row["author_type"] == "Deleted" else "human"


def load():
    rows = []
    for path in sorted((ROOT / "data" / "prs").glob("*.csv")):
        with path.open(newline="") as fh:
            prs = list(csv.DictReader(fh))
        # main and master both count: some projects renamed mid-period.
        default = {"main", "master",
                   Counter(r["base_branch"] for r in prs).most_common(1)[0][0]}
        for r in prs:
            rows.append([r["repo"], "pr", r["number"], r["year"],
                         r["merged_at"], r["created_at"], r["author"], kind(r),
                         r["base_branch"], int(r["base_branch"] in default),
                         int(r["additions"]), int(r["deletions"]),
                         int(r["additions"]) + int(r["deletions"]),
                         int(r["changed_files"])])
    for path in sorted((ROOT / "data" / "commits").glob("*.csv")):
        with path.open(newline="") as fh:
            for r in csv.DictReader(fh):
                rows.append([r["repo"], "commit", r["sha"], r["year"],
                             r["committed_at"], r["authored_at"], "",
                             "unknown", "", 1, int(r["additions"]),
                             int(r["deletions"]),
                             int(r["additions"]) + int(r["deletions"]),
                             int(r["changed_files"])])
    return [dict(zip(COLUMNS, r)) for r in rows]


def pct(a, b):
    return (b / a - 1) * 100 if a else float("nan")


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        if r["landed_at"][5:10] <= CUTOFF:
            groups[r["unit"], r["repo"], r["year"]].append(r)
    result = []
    for unit, repo in sorted({k[:2] for k in groups}, reverse=True):
        s = {"repo": repo, "unit": unit}
        for y in ("2025", "2026"):
            every = groups[unit, repo, y]
            main = [r for r in every if r["author_kind"] != "bot"]
            sizes = sorted(r["size"] for r in main)
            total = sum(sizes)
            top = sum(sizes[-max(1, len(sizes) // 100):]) if sizes else 0
            people = {r["author"] for r in main if r["author_kind"] == "human"}
            human = sum(r["author_kind"] == "human" for r in main)
            s.update({
                f"all_{y}": len(every), f"n_{y}": len(main),
                f"agent_{y}": sum(r["author_kind"] == "ai_agent" for r in main),
                f"trunk_{y}": sum(r["is_default_branch"] for r in main),
                f"median_{y}": median(sizes) if sizes else 0,
                f"lines_{y}": total,
                f"capped_{y}": sum(min(v, CAP) for v in sizes),
                f"top1_{y}": round(100 * top / total, 1) if total else 0,
                f"authors_{y}": len(people),
                f"per_author_{y}": round(human / len(people), 2) if people else 0,
            })
        for m in ("all", "n", "trunk", "median", "capped", "lines",
                  "authors", "per_author"):
            s[f"{m}_pct"] = round(pct(s[f"{m}_2025"], s[f"{m}_2026"]), 1)
        result.append(s)
    return result


# ---- charts: plain SVG, white background so they read in dark viewers too
def text(x, y, s, size=12, fill=INK, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def line(x1, y1, x2, y2, color=GRID, w=1):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{w}"/>')


def dot(x, y, color):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}" '
            'stroke="#ffffff" stroke-width="2"/>')


def save(name, title, sub, w, h, body):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{title}" '
            'font-family="system-ui,-apple-system,Segoe UI,Arial,sans-serif">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>')
    parts = [head, text(20, 28, title, 16, weight=600),
             text(20, 48, sub, 12, MUTED), *body, "</svg>"]
    (OUT / "charts" / name).write_text("\n".join(parts))


def label(s):
    return s["repo"].split("/")[1] + (" *" if s["unit"] == "commit" else "")


def bars(name, title, sub, items):
    items = sorted(items, key=lambda i: -i[1])
    w, top, step, left, right = 760, 70, 24, 130, 60
    lo, hi = min(0, min(v for _, v in items)), max(0, max(v for _, v in items))
    if lo < 0:
        left += 45  # room for value labels on negative bars
    sx = lambda v: left + (v - lo) / ((hi - lo) or 1) * (w - left - right)
    bottom, body = top + step * len(items), []
    for i, (lab, v) in enumerate(items):
        y, x0, x1 = top + i * step, sx(0), sx(v)
        body.append(text(120, y + 16, lab, 12, anchor="end"))
        d, r = (1 if v >= 0 else -1), min(4, abs(x1 - x0))
        body.append(f'<path d="M{x0:.1f},{y + 5}H{x1 - d * r:.1f}'
                    f'Q{x1:.1f},{y + 5} {x1:.1f},{y + 5 + r:.1f}'
                    f'V{y + 19 - r:.1f}Q{x1:.1f},{y + 19} {x1 - d * r:.1f},'
                    f'{y + 19}H{x0:.1f}Z" fill="{BLUE}"/>')
        body.append(text(x1 + d * 6, y + 16, f"{v:+.0f}%", 12,
                         anchor="start" if v >= 0 else "end"))
    body.append(line(sx(0), top, sx(0), bottom, MUTED))
    save(name, title, sub, w, bottom + 20, body)


def columns(name, title, sub, items):
    """Side-by-side columns per project: 2025 on the left, 2026 on the right."""
    items = sorted(items, key=lambda i: -i[2])
    w, top, bottom, left, right, bar = 1000, 100, 400, 50, 20, 16
    hi = max(max(a, b) for _, a, b in items)
    tick = next(t for t in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 10 ** 6)
                if hi / t <= 8)
    hi = (int(hi // tick) + 1) * tick
    sy = lambda v: bottom - v / hi * (bottom - top)
    step = (w - left - right) / len(items)
    body = []
    for x, color, year in ((20, BLUE, "2025"), (90, ORANGE, "2026")):
        body += [f'<rect x="{x}" y="64" width="12" height="12" rx="2" '
                 f'fill="{color}"/>', text(x + 18, 74, year, 12)]
    for t in range(0, hi + 1, tick):
        body += [line(left, sy(t), w - right, sy(t)),
                 text(left - 8, sy(t) + 4, t, 11, MUTED, "end")]
    for i, (lab, a, b) in enumerate(items):
        mid = left + (i + 0.5) * step
        for x, v, color in ((mid - bar - 1, a, BLUE), (mid + 1, b, ORANGE)):
            y, r = sy(v), min(4, bottom - sy(v))
            body.append(f'<path d="M{x:.1f},{bottom}V{y + r:.1f}'
                        f'Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}'
                        f'H{x + bar - r:.1f}Q{x + bar:.1f},{y:.1f} '
                        f'{x + bar:.1f},{y + r:.1f}V{bottom}Z" fill="{color}"/>')
        body.append(f'<g transform="translate({mid + 4:.1f},{bottom + 16}) '
                    f'rotate(-40)">{text(0, 0, lab, 12, anchor="end")}</g>')
    body.append(line(left, bottom, w - right, bottom, MUTED))
    save(name, title, sub, w, bottom + 80, body)


def monthly(rows):
    """Median across projects of monthly volume; 100 = own 2025 average."""
    n = Counter((r["repo"], r["year"], int(r["landed_at"][5:7])) for r in rows
                if r["author_kind"] != "bot" and r["landed_at"][5:10] <= CUTOFF)
    repos = sorted({k[0] for k in n})
    base = {p: sum(n[p, "2025", m] for m in range(1, 13)) / 12 for p in repos}
    return {y: [median(100 * n[p, y, m] / base[p] for p in repos if base[p])
                for m in range(1, 13)] for y in ("2025", "2026")}


def month_chart(series):
    w, top, bottom, left, right = 760, 70, 320, 50, 70
    hi = (max(max(v) for v in series.values()) // 50 + 1) * 50
    sx = lambda i: left + i * (w - left - right) / 11
    sy = lambda v: bottom - v / hi * (bottom - top)
    body = []
    for t in range(0, int(hi) + 1, 50):
        body += [line(left, sy(t), w - right, sy(t)),
                 text(left - 8, sy(t) + 4, t, 11, MUTED, "end")]
    for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
        body.append(text(sx(i), bottom + 18, m, 11, MUTED, "middle"))
    for color, (y, v) in zip((BLUE, ORANGE), series.items()):
        pts = " ".join(f"{sx(i):.1f},{sy(p):.1f}" for i, p in enumerate(v))
        body += [f'<polyline points="{pts}" fill="none" stroke="{color}" '
                 'stroke-width="2" stroke-linejoin="round"/>',
                 dot(sx(11), sy(v[-1]), color),
                 text(sx(11) + 10, sy(v[-1]) + 4, y, 12, weight=600)]
    save("monthly.svg", "Monthly merged changes, median project",
         "Index: 100 = each project's own 2025 monthly average. Bots excluded. "
         "December stops at the 30th.", w, bottom + 36, body)


def table(head, body):
    return "\n".join(["| " + " | ".join(head) + " |",
                      "|---|" + "---:|" * (len(head) - 1)]
                     + ["| " + " | ".join(map(str, r)) + " |" for r in body])


def tables(summary, months):
    out = []
    P = lambda v: f"{v:+.0f}%"
    out.append("### Volume and size\n\n" + table(
        ["Project", "2025", "2026", "Change", "Median size 2025",
         "Median size 2026", "Capped lines", "Raw lines",
         "Top 1% share 2025", "Top 1% share 2026"],
        [[label(s), f"{s['n_2025']:,}", f"{s['n_2026']:,}", P(s["n_pct"]),
          f"{s['median_2025']:g}", f"{s['median_2026']:g}", P(s["capped_pct"]),
          P(s["lines_pct"]), f"{s['top1_2025']:.0f}%", f"{s['top1_2026']:.0f}%"]
         for s in summary]))
    prs = [s for s in summary if s["unit"] == "pr"]
    out.append("### People, bots and agents (PR projects)\n\n" + table(
        ["Project", "Authors 2025", "Authors 2026", "Change",
         "PRs per author 2025", "PRs per author 2026", "Change",
         "With bots", "Main branch only", "Agent PRs 2025", "Agent PRs 2026"],
        [[label(s), s["authors_2025"], s["authors_2026"], P(s["authors_pct"]),
          s["per_author_2025"], s["per_author_2026"], P(s["per_author_pct"]),
          P(s["all_pct"]), P(s["trunk_pct"]), s["agent_2025"], s["agent_2026"]]
         for s in prs]))
    stats = []
    for name, group in (("All", summary), ("PR projects", prs),
                        ("Commit projects",
                         [s for s in summary if s["unit"] == "commit"])):
        if not group:
            continue
        a, b = (sum(s[f"n_{y}"] for s in group) for y in (2025, 2026))
        med = lambda m: P(median(s[f"{m}_pct"] for s in group))
        stats.append([name, len(group), sum(s["n_pct"] > 0 for s in group),
                      med("n"), P(pct(a, b)), med("median"), med("capped"),
                      med("authors") if name == "PR projects" else "n/a",
                      med("per_author") if name == "PR projects" else "n/a"])
    out.append("### Median project\n\n" + table(
        ["Group", "Projects", "Went up", "Changes", "Pooled changes",
         "Median size", "Capped lines", "Authors", "PRs per author"], stats))
    out.append("### Monthly index\n\n" + table(
        ["Year"] + [str(m) for m in range(1, 13)],
        [[y] + [f"{v:.0f}" for v in vs] for y, vs in months.items()]))
    return "\n\n".join(out) + "\n"


def main():
    (OUT / "data").mkdir(parents=True, exist_ok=True)
    (OUT / "charts").mkdir(exist_ok=True)
    rows = load()
    assert len({(r["repo"], r["id"]) for r in rows}) == len(rows), "duplicates"
    with (OUT / "data" / "combined.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, COLUMNS)
        w.writeheader()
        w.writerows(rows)
    summary = summarize(rows)
    with (OUT / "data" / "summary.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    prs = [s for s in summary if s["unit"] == "pr"]
    note = "Jan 1 - Dec 30 of each year. Bots excluded. * = commits, not PRs."
    bars("volume.svg", "Change in merged changes, 2025 to 2026", note,
         [(label(s), s["n_pct"]) for s in summary])
    columns("size.svg", "Median size of a merged change (lines added + deleted)",
             note, [(label(s), s["median_2025"], s["median_2026"])
                   for s in summary])
    columns("per_author.svg", "Merged PRs per active author",
             "Human authors with at least one merged PR that year. "
             "PR projects only.",
             [(label(s), s["per_author_2025"], s["per_author_2026"])
              for s in prs])
    months = monthly(rows)
    month_chart(months)
    (OUT / "data" / "tables.md").write_text(tables(summary, months))
    print(f"{len(rows):,} rows from {len(summary)} of {EXPECTED} projects")
    if len(summary) != EXPECTED:
        print("INCOMPLETE: do not publish these numbers yet")


if __name__ == "__main__":
    main()
