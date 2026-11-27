"""Generate a Dracula-themed contribution activity graph (last 31 days) as SVG."""
import json
import os
import sys
import urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "MrDolphin-gud")
TOKEN = os.environ["GITHUB_TOKEN"]
OUT = sys.argv[1] if len(sys.argv) > 1 else "activity-graph.svg"
DAYS = 31

query = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
with urllib.request.urlopen(req) as r:
    data = json.load(r)
weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
days = [d for w in weeks for d in w["contributionDays"]][-DAYS:]
counts = [d["contributionCount"] for d in days]

W, H = 1000, 300
L, R, T, B = 60, 30, 60, 50
pw, ph = W - L - R, H - T - B
peak = max(max(counts), 4)
step = -(-peak // 4)  # ceil
top = step * 4
xs = [L + i * pw / (len(counts) - 1) for i in range(len(counts))]
ys = [T + ph - c / top * ph for c in counts]

BG, FG, LINE, POINT, GRID, AXIS = "#282a36", "#f8f8f2", "#ff79c6", "#bd93f9", "#44475a", "#6272a4"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Ubuntu, sans-serif">',
     f'<rect width="{W}" height="{H}" rx="6" fill="{BG}"/>',
     f'<text x="{W/2}" y="34" text-anchor="middle" fill="{FG}" font-size="20" font-weight="600">{USER}\'s Contribution Graph</text>',
     f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LINE}" stop-opacity=".45"/><stop offset="1" stop-color="{LINE}" stop-opacity="0"/></linearGradient></defs>']
for k in range(5):
    v = step * k
    y = T + ph - v / top * ph
    o.append(f'<line x1="{L}" y1="{y:.1f}" x2="{W-R}" y2="{y:.1f}" stroke="{GRID}" stroke-dasharray="3 4"/>')
    o.append(f'<text x="{L-10}" y="{y+4:.1f}" text-anchor="end" fill="{AXIS}" font-size="12">{v}</text>')
for i, d in enumerate(days):
    if i % 3 == 0 or i == len(days) - 1:
        o.append(f'<text x="{xs[i]:.1f}" y="{H-B+20}" text-anchor="middle" fill="{AXIS}" font-size="12">{date.fromisoformat(d["date"]).day}</text>')
o.append(f'<text x="{W/2}" y="{H-8}" text-anchor="middle" fill="{AXIS}" font-size="12">Days</text>')
o.append(f'<text x="18" y="{T+ph/2}" text-anchor="middle" fill="{AXIS}" font-size="12" transform="rotate(-90 18 {T+ph/2})">Contributions</text>')
pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
o.append(f'<polygon points="{L},{T+ph} {pts} {W-R},{T+ph}" fill="url(#g)"/>')
o.append(f'<polyline points="{pts}" fill="none" stroke="{LINE}" stroke-width="2.5" stroke-linejoin="round"/>')
for x, y, c, d in zip(xs, ys, counts, days):
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{POINT}"><title>{d["date"]}: {c}</title></circle>')
o.append("</svg>")
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w") as f:
    f.write("\n".join(o))
print(f"wrote {OUT}: {sum(counts)} contributions in last {DAYS} days")
