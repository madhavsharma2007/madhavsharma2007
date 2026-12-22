import datetime
import html
import json
import os
import re
import urllib.request

USER = "madhavsharma2007"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SVG_PATH = os.path.join("assets", "activity-graph.svg")


def request(url, data=None):
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + TOKEN,
            "User-Agent": "readme-updater",
        },
    )
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def api(path):
    return request("https://api.github.com" + path)


def graphql(query, variables):
    body = json.dumps({"query": query, "variables": variables}).encode()
    return request("https://api.github.com/graphql", data=body)


def replace(text, tag, content):
    pattern = rf"(<!--{tag}:START-->).*?(<!--{tag}:END-->)"
    return re.sub(
        pattern,
        lambda m: f"{m.group(1)}\n{content}\n{m.group(2)}",
        text,
        flags=re.S,
    )


def fmt(d):
    return datetime.date.fromisoformat(d).strftime("%d %b")


def fetch_activity():
    now = datetime.datetime.now(datetime.timezone.utc)
    start = now - datetime.timedelta(days=365)
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        pullRequests { totalCount }
        issues { totalCount }
        contributionsCollection(from: $from, to: $to) {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalPullRequestReviewContributions
          totalRepositoryContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    res = graphql(
        query,
        {
            "login": USER,
            "from": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
    )
    if "errors" in res or not res.get("data", {}).get("user"):
        raise RuntimeError(res.get("errors") or "Missing user data in GraphQL response")

    user_node = res["data"]["user"]
    cc = user_node["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [
        (d["date"], d["contributionCount"])
        for w in cal["weeks"]
        for d in w["contributionDays"]
    ]
    days.sort()

    longest, longest_range = 0, ("", "")
    run, run_start = 0, ""
    for date, count in days:
        if count > 0:
            if run == 0:
                run_start = date
            run += 1
            if run > longest:
                longest, longest_range = run, (run_start, date)
        else:
            run = 0

    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    current, cur_start, cur_end = 0, "", ""
    if idx >= 0 and days[idx][1] > 0:
        cur_end = days[idx][0]
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        cur_start = days[idx][0]
        idx -= 1

    active = sum(1 for _, c in days if c > 0)

    return {
        "total_contributions": cal["totalContributions"],
        "restricted": cc.get("restrictedContributionsCount", 0),
        "current_streak": current,
        "cur_range": f"{fmt(cur_start)} – {fmt(cur_end)}" if current else "—",
        "longest_streak": longest,
        "long_range": (
            f"{fmt(longest_range[0])} – {fmt(longest_range[1])}" if longest else "—"
        ),
        "active_days": active,
        "commits": cc.get("totalCommitContributions", 0),
        "prs": cc.get("totalPullRequestContributions", 0),
        "issues": cc.get("totalIssueContributions", 0),
        "reviews": cc.get("totalPullRequestReviewContributions", 0),
        "all_time_prs": user_node.get("pullRequests", {}).get("totalCount", 0),
        "all_time_issues": user_node.get("issues", {}).get("totalCount", 0),
        "updated": now.strftime("%d %b %Y, %H:%M UTC"),
    }


def pct(value, total):
    if total <= 0:
        return 0.0
    return (value / total) * 100.0


def fmt_pct(value, total):
    p = pct(value, total)
    if p == 0:
        return "0%"
    if p < 1:
        return f"{p:.1f}%"
    return f"{round(p)}%"


def build_counters_markdown(act):
    breakdown_total = act["commits"] + act["prs"] + act["issues"] + act["reviews"]
    row1 = (
        "| Contributions (last year) | Current streak | Longest streak | Active days |\n"
        "|:--:|:--:|:--:|:--:|\n"
        f"| **{act['total_contributions']}** | **{act['current_streak']} days**"
        f"<br/><sub>{act['cur_range']}</sub> "
        f"| **{act['longest_streak']} days**<br/><sub>{act['long_range']}</sub> "
        f"| **{act['active_days']}** |"
    )
    row2 = (
        "| Pull requests | Commits | Issues | Reviews |\n"
        "|:--:|:--:|:--:|:--:|\n"
        f"| **{act['prs']}**<br/><sub>{fmt_pct(act['prs'], breakdown_total)} · all-time: {act['all_time_prs']}</sub> "
        f"| **{act['commits']}**<br/><sub>{fmt_pct(act['commits'], breakdown_total)}</sub> "
        f"| **{act['issues']}**<br/><sub>{fmt_pct(act['issues'], breakdown_total)} · all-time: {act['all_time_issues']}</sub> "
        f"| **{act['reviews']}**<br/><sub>{fmt_pct(act['reviews'], breakdown_total)}</sub> |"
    )
    return row1 + "\n\n" + row2


def render_activity_svg(act):
    commits = act["commits"]
    prs = act["prs"]
    issues = act["issues"]
    reviews = act["reviews"]
    total_bd = commits + prs + issues + reviews
    max_bd = max(commits, prs, issues, reviews, 1)

    metrics = [
        ("Commits", commits, "#3fb950"),
        ("Pull requests", prs, "#58a6ff"),
        ("Issues", issues, "#f0883e"),
        ("Reviews", reviews, "#bc8cff"),
    ]

    # Top KPI cards
    cards = [
        (
            "CONTRIBUTIONS",
            str(act["total_contributions"]),
            f"{act['active_days']} active days",
            "#3fb950",
        ),
        (
            "CURRENT STREAK",
            f"{act['current_streak']}d",
            act["cur_range"],
            "#f0883e",
        ),
        (
            "LONGEST STREAK",
            f"{act['longest_streak']}d",
            act["long_range"],
            "#bc8cff",
        ),
        (
            "PULL REQUESTS",
            str(act["prs"]),
            f"all-time: {act['all_time_prs']}",
            "#58a6ff",
        ),
    ]

    card_svg = []
    for i, (label, value, sub, color) in enumerate(cards):
        x = 36 + i * 236
        card_svg.append(
            f'<rect x="{x}" y="92" width="220" height="82" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1.2"/>'
            f'<rect x="{x}" y="92" width="220" height="3" rx="1.5" fill="{color}" opacity="0.85"/>'
            f'<text x="{x + 16}" y="115" class="mo" font-size="10" font-weight="700" fill="{color}" letter-spacing="1.6">{html.escape(label)}</text>'
            f'<text x="{x + 16}" y="146" font-size="27" font-weight="800" fill="#ffffff">{html.escape(value)}</text>'
            f'<text x="{x + 16}" y="164" class="mo" font-size="10.5" fill="#8b949e">{html.escape(sub)}</text>'
        )

    # Left panel: horizontal bars
    bar_x = 178
    bar_max_w = 228
    bar_rows = []
    for i, (label, val, color) in enumerate(metrics):
        y = 240 + i * 31
        w = 0 if val == 0 else max(6.0, bar_max_w * (val / max_bd))
        stat_txt = f"{val}  ({fmt_pct(val, total_bd)})"
        bar_rows.append(
            f'<circle cx="62" cy="{y + 1}" r="4" fill="{color}"/>'
            f'<text x="74" y="{y + 5}" font-size="12.5" font-weight="600" fill="#e6edf3">{html.escape(label)}</text>'
            f'<rect x="{bar_x}" y="{y - 4}" width="{bar_max_w}" height="10" rx="5" fill="#161b22" stroke="#21262d" stroke-width="0.8"/>'
            f'<rect x="{bar_x}" y="{y - 4}" width="{w:.1f}" height="10" rx="5" fill="{color}" opacity="0.92"/>'
            f'<text x="506" y="{y + 5}" class="mo" font-size="11.5" font-weight="600" fill="#c9d1d9" text-anchor="end">{html.escape(stat_txt)}</text>'
        )

    # Right panel: 4-axis radar / activity overview
    cx, cy, max_r = 753.0, 286.0, 48.0

    def axis_r(val):
        if val <= 0:
            return 0.0
        # Ensure small non-zero counts are still visibly plotted along their axis.
        return max_r * (0.18 + 0.82 * (val / max_bd))

    rc, rp, ri, rr = axis_r(commits), axis_r(prs), axis_r(issues), axis_r(reviews)
    p_top = (cx, cy - rc)
    p_right = (cx + rp, cy)
    p_bottom = (cx, cy + ri)
    p_left = (cx - rr, cy)
    poly_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in (p_top, p_right, p_bottom, p_left))

    guides = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gr = max_r * frac
        gpts = f"{cx:.1f},{cy - gr:.1f} {cx + gr:.1f},{cy:.1f} {cx:.1f},{cy + gr:.1f} {cx - gr:.1f},{cy:.1f}"
        guides.append(
            f'<polygon points="{gpts}" fill="none" stroke="#21262d" stroke-width="1"/>'
        )

    dots = (
        f'<circle cx="{p_top[0]:.1f}" cy="{p_top[1]:.1f}" r="4" fill="#3fb950" stroke="#0d1117" stroke-width="1.5"/>'
        f'<circle cx="{p_right[0]:.1f}" cy="{p_right[1]:.1f}" r="4" fill="#58a6ff" stroke="#0d1117" stroke-width="1.5"/>'
        f'<circle cx="{p_bottom[0]:.1f}" cy="{p_bottom[1]:.1f}" r="4" fill="#f0883e" stroke="#0d1117" stroke-width="1.5"/>'
        f'<circle cx="{p_left[0]:.1f}" cy="{p_left[1]:.1f}" r="4" fill="#bc8cff" stroke="#0d1117" stroke-width="1.5"/>'
    )

    updated = html.escape(act["updated"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 412" width="1000" height="412" role="img" aria-label="GitHub activity graph for madhavsharma2007 showing contributions, streaks, commits, pull requests, issues, and code reviews.">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#050912"/>
    <stop offset="1" stop-color="#0a1322"/>
  </linearGradient>
  <linearGradient id="radarFill" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#3fb950" stop-opacity="0.32"/>
    <stop offset="0.5" stop-color="#58a6ff" stop-opacity="0.26"/>
    <stop offset="1" stop-color="#bc8cff" stop-opacity="0.28"/>
  </linearGradient>
  <pattern id="iso" width="52" height="30" patternUnits="userSpaceOnUse">
    <path d="M0 0 L52 30 M0 30 L52 0" stroke="#fff" stroke-opacity=".03" fill="none"/>
  </pattern>
  <clipPath id="clip"><rect width="1000" height="412" rx="18"/></clipPath>
</defs>
<style>
  text {{ font-family: 'Segoe UI', -apple-system, Helvetica, Arial, sans-serif; }}
  .mo {{ font-family: 'JetBrains Mono', 'Fira Code', Consolas, 'Courier New', monospace; }}
</style>
<g clip-path="url(#clip)">
  <rect width="1000" height="412" fill="url(#bg)"/>
  <rect width="1000" height="412" fill="url(#iso)"/>

  <text x="36" y="36" class="mo" font-size="10.5" font-weight="700" fill="#7ee787" letter-spacing="2">ACTIVITY · LAST 365 DAYS</text>
  <text x="36" y="61" font-size="22" font-weight="800" fill="#ffffff">Contributions &amp; Code Review Graph</text>
  <rect x="826" y="29" width="138" height="28" rx="14" fill="#0b1f1a" stroke="#3fb950" stroke-opacity="0.6"/>
  <circle cx="844" cy="43" r="4" fill="#3fb950"/>
  <text x="856" y="47" class="mo" font-size="11" font-weight="700" fill="#e6edf3">GET /activity</text>
  <line x1="36" y1="76" x2="964" y2="76" stroke="#21262d"/>

  {"".join(card_svg)}

  <rect x="36" y="192" width="490" height="176" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1.2"/>
  <text x="56" y="215" class="mo" font-size="10" font-weight="700" fill="#8b949e" letter-spacing="2">BREAKDOWN</text>
  <text x="506" y="215" class="mo" font-size="10" fill="#6e7681" text-anchor="end">{total_bd} total events</text>
  {"".join(bar_rows)}

  <rect x="542" y="192" width="422" height="176" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1.2"/>
  <text x="562" y="215" class="mo" font-size="10" font-weight="700" fill="#8b949e" letter-spacing="2">OVERVIEW</text>
  {"".join(guides)}
  <line x1="{cx - max_r:.1f}" y1="{cy:.1f}" x2="{cx + max_r:.1f}" y2="{cy:.1f}" stroke="#30363d" stroke-width="1.2"/>
  <line x1="{cx:.1f}" y1="{cy - max_r:.1f}" x2="{cx:.1f}" y2="{cy + max_r:.1f}" stroke="#30363d" stroke-width="1.2"/>
  <polygon points="{poly_pts}" fill="url(#radarFill)" stroke="#7ee787" stroke-width="2" stroke-linejoin="round"/>
  {dots}
  <text x="{cx:.1f}" y="226" font-size="11.5" font-weight="700" fill="#3fb950" text-anchor="middle">Commits · {commits} ({fmt_pct(commits, total_bd)})</text>
  <text x="{cx:.1f}" y="354" font-size="11.5" font-weight="700" fill="#f0883e" text-anchor="middle">Issues · {issues} ({fmt_pct(issues, total_bd)})</text>
  <text x="{cx + max_r + 12:.1f}" y="{cy - 3:.1f}" font-size="11.5" font-weight="700" fill="#58a6ff" text-anchor="start">Pull requests</text>
  <text x="{cx + max_r + 12:.1f}" y="{cy + 12:.1f}" class="mo" font-size="10.5" fill="#c9d1d9" text-anchor="start">{prs} ({fmt_pct(prs, total_bd)})</text>
  <text x="{cx - max_r - 12:.1f}" y="{cy - 3:.1f}" font-size="11.5" font-weight="700" fill="#bc8cff" text-anchor="end">Reviews</text>
  <text x="{cx - max_r - 12:.1f}" y="{cy + 12:.1f}" class="mo" font-size="10.5" fill="#c9d1d9" text-anchor="end">{reviews} ({fmt_pct(reviews, total_bd)})</text>

  <text x="36" y="393" class="mo" font-size="10.5" fill="#6e7681">{USER} · github.com/{USER}</text>
  <text x="964" y="393" class="mo" font-size="10.5" fill="#6e7681" text-anchor="end">Updated {updated}</text>
</g>
<rect x="1" y="1" width="998" height="410" rx="18" fill="none" stroke="#30363d"/>
</svg>
'''


def main():
    with open("README.md", encoding="utf-8") as f:
        text = f.read()

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%d %b %Y, %H:%M UTC")
    text = replace(text, "UPDATED", now)

    try:
        user = api(f"/users/{USER}")
        repos = api(f"/users/{USER}/repos?per_page=100&sort=pushed")
        own = [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()]

        stars = sum(r["stargazers_count"] for r in own)
        langs = {}
        for r in own:
            if r["language"]:
                langs[r["language"]] = langs.get(r["language"], 0) + 1
        top_lang = max(langs, key=langs.get) if langs else "-"

        stats = (
            "| Public repos | Followers | Stars earned | Top language |\n"
            "|:--:|:--:|:--:|:--:|\n"
            f"| **{user['public_repos']}** | **{user['followers']}** | **{stars}** | **{top_lang}** |"
        )

        rows = ["| Repository | About | Language | Last push |", "|:--|:--|:--|:--|"]
        for r in own[:6]:
            desc = (r["description"] or "-").replace("|", "/")
            lang = r["language"] or "-"
            pushed = r["pushed_at"][:10]
            rows.append(f"| [{r['name']}]({r['html_url']}) | {desc} | {lang} | {pushed} |")
        repo_table = "\n".join(rows)

        text = replace(text, "STATS", stats)
        text = replace(text, "REPOS", repo_table)
    except Exception as e:
        print("REST stats skipped:", e)

    try:
        activity = fetch_activity()
        text = replace(text, "COUNTERS", build_counters_markdown(activity))
        os.makedirs(os.path.dirname(SVG_PATH), exist_ok=True)
        with open(SVG_PATH, "w", encoding="utf-8") as f:
            f.write(render_activity_svg(activity))
        print(f"Updated counters and wrote {SVG_PATH}")
    except Exception as e:
        print("Activity counters/graph skipped:", e)

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
