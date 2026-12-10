import json, os, urllib.request
USERNAME = os.environ.get("GITHUB_USERNAME", "harijp04")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = {"User-Agent": "harijp04-profile-stats", "Accept": "application/vnd.github+json"}
if TOKEN: HEADERS["Authorization"] = f"Bearer {TOKEN}"
def fetch(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers=HEADERS), timeout=20) as r: return json.loads(r.read().decode())
user = fetch(f"https://api.github.com/users/{USERNAME}")
repos = fetch(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
stars = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))
pub, fol = user.get("public_repos", len(repos)), user.get("followers", 0)
lb = {}
for r in repos:
    if not r.get("fork"):
        for k, v in fetch(r["languages_url"]).items(): lb[k] = lb.get(k, 0) + v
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
