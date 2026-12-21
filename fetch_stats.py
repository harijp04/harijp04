import json, os, re, urllib.request
from datetime import date

USERNAME = os.environ.get("GITHUB_USERNAME", "harijp04")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {"User-Agent": "harijp04-profile-stats", "Accept": "application/vnd.github+json"}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

def fetch(u, data=None):
    headers = {**HEADERS, 'Content-Type': 'application/json'} if data is not None else HEADERS
    req = urllib.request.Request(u, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

user = fetch(f"https://api.github.com/users/{USERNAME}")
repos = fetch(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))
pub, fol = user.get("public_repos", len(repos)), user.get("followers", 0)

lb = {}
for r in repos:
    if not r.get("fork"):
        for k, v in fetch(r["languages_url"]).items():
            lb[k] = lb.get(k, 0) + v

open("assets/stats.svg", "w").write(f"""<svg viewBox="0 0 440 165" width="440" height="165" xmlns="http://www.w3.org/2000/svg"><rect width="440" height="165" rx="12" fill="#111a2e" stroke="#1e293b" stroke-width="1.5"/><text x="22" y="32" fill="#22d3ee" font-family="Inter, sans-serif" font-size="14" font-weight="700">GitHub Stats · @{USERNAME}</text><text x="22" y="64" fill="#94a3b8" font-family="Inter, sans-serif" font-size="12">Public Repositories</text><text x="416" y="64" text-anchor="end" fill="#f1f5f9" font-family="ui-monospace, monospace" font-size="13" font-weight="700">{pub}</text><text x="22" y="92" fill="#94a3b8" font-family="Inter, sans-serif" font-size="12">Total Stars Earned</text><text x="416" y="92" text-anchor="end" fill="#f1f5f9" font-family="ui-monospace, monospace" font-size="13" font-weight="700">{stars}</text><text x="22" y="120" fill="#94a3b8" font-family="Inter, sans-serif" font-size="12">Followers</text><text x="416" y="120" text-anchor="end" fill="#f1f5f9" font-family="ui-monospace, monospace" font-size="13" font-weight="700">{fol}</text><text x="22" y="146" fill="#818cf8" font-family="ui-monospace, monospace" font-size="11">Synced via GitHub Actions</text></svg>""")

tot = sum(lb.values()) or 1
top = sorted(lb.items(), key=lambda x: x[1], reverse=True)[:4]
pal = ["#22d3ee", "#818cf8", "#38bdf8", "#94a3b8"]
bx, bars, leg = 22, [], []
for i, (k, v) in enumerate(top):
    p = v / tot; wd = max(4, round(p * 396)); c = pal[i % 4]
    bars.append(f'<rect x="{bx}" y="50" width="{wd}" height="12" fill="{c}"/>'); bx += wd; y = 92 + i * 20
    leg.append(f'<circle cx="30" cy="{y-4}" r="5" fill="{c}"/><text x="42" y="{y}" fill="#f1f5f9" font-family="ui-monospace, monospace" font-size="12">{k} ({p*100:.1f}%)</text>')
open("assets/languages.svg", "w").write(f"""<svg viewBox="0 0 440 165" width="440" height="165" xmlns="http://www.w3.org/2000/svg"><rect width="440" height="165" rx="12" fill="#111a2e" stroke="#1e293b" stroke-width="1.5"/><text x="22" y="32" fill="#818cf8" font-family="Inter, sans-serif" font-size="14" font-weight="700">Top Languages</text><rect x="22" y="50" width="396" height="12" rx="6" fill="#0b1120"/>{"".join(bars)}{"".join(leg)}</svg>""")

if not TOKEN:
    raise SystemExit("A GitHub token is required for the contribution calendar.")

query = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays { date contributionCount color }
        }
      }
    }
  }
}
"""
q = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode()
res = fetch("https://api.github.com/graphql", data=q)
if res.get("errors"):
    raise SystemExit("GitHub rejected the contribution calendar query; keeping the previous animation.")
weeks = res.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("contributionCalendar", {}).get("weeks")
if not weeks or not all(week.get("contributionDays") for week in weeks):
    raise SystemExit("GitHub returned no contribution calendar; keeping the previous animation.")

cell, gap, pad_x, pad_y = 12, 3, 24, 34
step = cell + gap
w, h = pad_x * 2 + len(weeks) * step - gap, pad_y + 7 * step + 33
rects = []
for c, week in enumerate(weeks):
    for day in week["contributionDays"]:
        day_date = date.fromisoformat(day["date"])
        r = (day_date.weekday() + 1) % 7  # GitHub's columns begin on Sunday.
        cnt = day["contributionCount"]
        color = day["color"]
        if type(cnt) is not int or cnt < 0 or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise SystemExit("Invalid contribution data; keeping the previous animation.")
        x, y = pad_x + c * step, pad_y + r * step
        fill = color if cnt else "#131c31"
        rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"><title>{day_date}: {cnt} contributions</title></rect>')

# Keep animation in its own lane so it cannot hide any contribution cells.
row_y = pad_y + 7 * step + 12
pac_path = f"M {pad_x},{row_y} L {w - pad_x},{row_y}"
pacman_svg = f"""<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{w}" height="{h}" rx="12" fill="#111a2e" stroke="#1e293b" stroke-width="1.5"/>
  <text x="24" y="22" fill="#22d3ee" font-family="ui-monospace, Menlo, monospace" font-size="11" font-weight="700">PAC-COMMIT · @{USERNAME}</text>
  <text x="{w-24}" y="22" text-anchor="end" fill="#818cf8" font-family="ui-monospace, Menlo, monospace" font-size="10">CHOMPING CONTRIBUTIONS</text>
  {"".join(rects)}
  <rect x="{pad_x - 2}" y="{row_y - 8}" width="{w - 2 * pad_x + 4}" height="16" rx="4" fill="#0b1120" fill-opacity="0.72"/>
  <g>
    <animateMotion dur="9.8s" repeatCount="indefinite" path="{pac_path}"/>
    <path d="M 0,0 L 8,-6 A 10,10 0 1 0 8,6 Z" fill="#22d3ee"/>
    <circle cx="-1" cy="-5" r="1.4" fill="#0b1120"/>
  </g>
  <g>
    <animateMotion dur="9.8s" begin="-1.1s" repeatCount="indefinite" path="{pac_path}"/>
    <path d="M -9,8 L -9,-2 A 9,9 0 0 1 9,-2 L 9,8 L 5,4 L 0,8 L -5,4 Z" fill="#818cf8"/>
    <circle cx="-3" cy="-2" r="2" fill="#f1f5f9"/><circle cx="3" cy="-2" r="2" fill="#f1f5f9"/>
    <circle cx="-2.2" cy="-2" r="1" fill="#0b1120"/><circle cx="3.8" cy="-2" r="1" fill="#0b1120"/>
  </g>
</svg>"""
open("assets/pacman-dark.svg", "w").write(pacman_svg)
