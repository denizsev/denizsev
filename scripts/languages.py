"""Write assets/languages.svg: share of code by language across public, non-fork repos."""
import json, os, urllib.request
from xml.sax.saxutils import escape

USER = "denizsev"
SKIP = {USER, f"{USER}.github.io"}
TOKEN = os.environ.get("GITHUB_TOKEN", "")
COLORS = {"JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399", "Python": "#3572A5",
          "Java": "#b07219", "TypeScript": "#3178c6", "Shell": "#89e051"}


def get(url):
    headers = {"Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)


totals = {}
for repo in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"):
    if repo["fork"] or repo["archived"] or repo["private"] or repo["name"] in SKIP:
        continue
    for lang, size in get(repo["languages_url"]).items():
        totals[lang] = totals.get(lang, 0) + size

items = sorted(totals.items(), key=lambda kv: -kv[1])[:6]
total = sum(v for _, v in items) or 1
width, bar_y = 480, 34
parts, legend, x = [], [], 0.0
for i, (lang, size) in enumerate(items):
    share = size / total
    w = share * (width - 32)
    color = COLORS.get(lang, "#8b949e")
    parts.append(f'<rect x="{16 + x:.1f}" y="{bar_y}" width="{w:.1f}" height="10" fill="{color}"/>')
    x += w
    col, row = i % 3, i // 3
    lx, ly = 16 + col * 152, 70 + row * 22
    legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                  f'<text x="{lx + 16}" y="{ly}">{escape(lang)} <tspan class="m">{share * 100:.1f}%</tspan></text>')

height = 70 + ((len(items) + 2) // 3) * 22
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Languages in public repositories">
<style>text{{font:13px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#57606a}} .t{{font-weight:600;fill:#24292f}} .m{{fill:#8c959f}}
@media (prefers-color-scheme:dark){{text{{fill:#8b949e}} .t{{fill:#e6edf3}} .m{{fill:#6e7681}}}}</style>
<text class="t" x="16" y="22">Languages in my public repositories</text>
<clipPath id="r"><rect x="16" y="{bar_y}" width="{width - 32}" height="10" rx="5"/></clipPath>
<g clip-path="url(#r)">{"".join(parts)}</g>
{"".join(legend)}
</svg>
'''
os.makedirs("assets", exist_ok=True)
open("assets/languages.svg", "w", encoding="utf-8").write(svg)
print(items)
