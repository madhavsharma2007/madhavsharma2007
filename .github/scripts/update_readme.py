import os, re, json, datetime, urllib.request

USER = "madhavsharma2007"
TOKEN = os.environ.get("GITHUB_TOKEN", "")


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
    return re.sub(pattern, lambda m: f"{m.group(1)}\n{content}\n{m.group(2)}", text, flags=re.S)


def fmt(d):
    return datetime.date.fromisoformat(d).strftime("%d %b")


def build_counters():
    now = datetime.datetime.utcnow()
    start = now - datetime.timedelta(days=365)
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    res = graphql(query, {
        "login": USER,
        "from": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "to": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    })
    if "errors" in res or not res.get("data", {}).get("user"):
        raise RuntimeError(res.get("errors"))

    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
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
    if idx >= 0:
        cur_end = days[idx][0]
    while idx >= 0 and days[idx][1] > 0:
        current += 1
        cur_start = days[idx][0]
        idx -= 1

    active = sum(1 for _, c in days if c > 0)

    cur_text = f"{fmt(cur_start)} - {fmt(cur_end)}" if current else "-"
    long_text = f"{fmt(longest_range[0])} - {fmt(longest_range[1])}" if longest else "-"

    return (
        "| Contributions (last year) | Current streak | Longest streak | Active days |\n"
        "|:--:|:--:|:--:|:--:|\n"
        f"| **{cal['totalContributions']}** | **{current} days**<br/><sub>{cur_text}</sub> "
        f"| **{longest} days**<br/><sub>{long_text}</sub> | **{active}** |"
    )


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

now = datetime.datetime.utcnow().strftime("%d %b %Y, %H:%M UTC")

with open("README.md", encoding="utf-8") as f:
    text = f.read()

text = replace(text, "STATS", stats)
text = replace(text, "REPOS", repo_table)
text = replace(text, "UPDATED", now)

try:
    text = replace(text, "COUNTERS", build_counters())
except Exception as e:
    print("Counters skipped:", e)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
