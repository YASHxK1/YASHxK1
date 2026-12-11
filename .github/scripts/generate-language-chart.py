#!/usr/bin/env python3
"""Build a language breakdown SVG from the owner's public GitHub repositories."""
import json
import os
import urllib.request
from collections import Counter
from html import escape

OWNER = "YASHxK1"
TOKEN = os.environ.get("GH_TOKEN", "")
HEADERS = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
if TOKEN:
    HEADERS["Authorization"] = f"Bearer {TOKEN}"

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

totals = Counter()
page = 1
while True:
    repos = get_json(f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}")
    if not repos:
        break
    for repo in repos:
        if repo.get("fork"):
            continue
        languages = get_json(repo["languages_url"])
        totals.update(languages)
    if len(repos) < 100:
        break
    page += 1

items = totals.most_common(8)
total = sum(totals.values())
width, bar_height = 820, 14
palette = ["#3572A5", "#f1e05a", "#3178c6", "#e34c26", "#563d7c", "#00ADD8", "#dea584", "#89e051"]
x, segments = 0.0, []
for i, (name, size) in enumerate(items):
    segment_width = width * size / total if total else 0
    segments.append(f'<rect x="{x:.2f}" y="0" width="{segment_width:.2f}" height="{bar_height}" fill="{palette[i % len(palette)]}"/>')
    x += segment_width

legend = []
for i, (name, size) in enumerate(items):
    col, row = i % 4, i // 4
    lx, ly = 4 + col * 205, 43 + row * 34
    pct = size * 100 / total if total else 0
    legend.append(
        f'<circle cx="{lx}" cy="{ly-5}" r="5" fill="{palette[i % len(palette)]}"/>'
        f'<text x="{lx+13}" y="{ly}" class="label">{escape(name)}</text>'
        f'<text x="{lx+198}" y="{ly}" class="pct" text-anchor="end">{pct:.1f}%</text>'
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="125" viewBox="0 0 840 125">
<style>
.bg {{ fill: #0d1117; stroke: #30363d; }}
.label {{ fill: #c9d1d9; font: 13px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
.pct {{ fill: #8b949e; font: 12px -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif; }}
</style>
<rect class="bg" x="0.5" y="0.5" width="839" height="124" rx="8"/>
<g transform="translate(10 12)">{''.join(segments)}</g>
<g>{''.join(legend)}</g>
</svg>"""
with open("language-stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print(f"Generated language-stats.svg from {len(items)} languages across public repositories.")
