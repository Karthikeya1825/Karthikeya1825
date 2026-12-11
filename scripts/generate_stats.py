"""Generate an animated dark-obsidian GitHub telemetry & language breakdown SVG."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "Karthikeya1825")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "assets" / "stats-card.svg"

LANG_COLORS = {
    "Python": "#38BDF8",
    "TypeScript": "#60A5FA",
    "JavaScript": "#E3EF4F",
    "Jupyter Notebook": "#F59E0B",
    "HTML": "#FB7185",
    "CSS": "#C084FC",
    "C++": "#34D399",
    "Java": "#F97316",
}


def api_get(url: str) -> dict | list:
    headers = {
        "User-Agent": "Karthikeya1825-Profile-Generator",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    own_repos = [r for r in repos if not r.get("fork") and r.get("name") != USERNAME]
    public_repos = user.get("public_repos", len(own_repos))
    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)
    total_forks = sum(r.get("forks_count", 0) for r in own_repos)
    followers = user.get("followers", 0)

    lang_bytes: dict[str, int] = {}
    for repo in own_repos:
        langs = api_get(repo["languages_url"])
        for lang, count in langs.items():
            lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]

    # Build stacked bar segments (width 460)
    bar_width = 460
    bar_x = 670
    bar_y = 86
    cur_x = float(bar_x)
    segments_svg = []
    legend_svg = []

    for idx, (lang, byte_count) in enumerate(top_langs):
        pct = (byte_count / total_bytes) * 100.0
        seg_w = max(4.0, (byte_count / total_bytes) * bar_width)
        if idx == len(top_langs) - 1:
            seg_w = max(4.0, (bar_x + bar_width) - cur_x)
        color = LANG_COLORS.get(lang, "#94A3B8")
        segments_svg.append(
            f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="12" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{seg_w:.1f}" dur="1.1s" fill="freeze"/>'
            f"</rect>"
        )
        cur_x += seg_w

        row_y = 128 + idx * 24
        fill_w = max(8.0, (pct / 100.0) * 210.0)
        legend_svg.append(
            f'<g transform="translate(670, {row_y})">'
            f'<circle cx="6" cy="-4" r="4.5" fill="{color}"/>'
            f'<text x="20" y="0" fill="#E2E8F0" font-size="13" font-weight="600" class="sans">{lang}</text>'
            f'<rect x="190" y="-9" width="210" height="8" rx="4" fill="#161f38"/>'
            f'<rect x="190" y="-9" width="{fill_w:.1f}" height="8" rx="4" fill="{color}">'
            f'<animate attributeName="width" from="0" to="{fill_w:.1f}" dur="1.2s" fill="freeze"/>'
            f"</rect>"
            f'<text x="460" y="0" text-anchor="end" fill="#94A3B8" font-size="12" class="mono">{pct:.1f}%</text>'
            f"</g>"
        )

    tile3_label = "STARS &amp; FORKS" if (total_stars + total_forks) > 0 else "CERTIFICATIONS"
    tile3_value = (
        f'{total_stars} <tspan fill="#64748B" font-size="14">★</tspan>  {total_forks} <tspan fill="#64748B" font-size="14">⑂</tspan>'
        if (total_stars + total_forks) > 0
        else "Java 17 OCP • MongoDB"
    )
    tile3_size = "23" if (total_stars + total_forks) > 0 else "17"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 265" width="100%" height="100%" fill="none">
  <defs>
    <linearGradient id="card-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#080b16"/>
      <stop offset="100%" stop-color="#0e1426"/>
    </linearGradient>
    <clipPath id="bar-clip">
      <rect x="670" y="86" width="460" height="12" rx="6"/>
    </clipPath>
  </defs>

  <style>
    .title {{
      font-family: 'Segoe UI', system-ui, -apple-system, Roboto, sans-serif;
      font-weight: 700;
    }}
    .sans {{
      font-family: 'Segoe UI', system-ui, -apple-system, Roboto, sans-serif;
    }}
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
  </style>

  <!-- Card Frame -->
  <rect x="2" y="2" width="1196" height="261" rx="16" fill="url(#card-bg)" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Left Panel: GitHub Snapshot -->
  <text x="48" y="48" fill="#E3EF4F" font-size="17" class="title">GITHUB TELEMETRY</text>
  <text x="48" y="68" fill="#64748B" font-size="11.5" class="mono">@{USERNAME} • LIVE REPOSITORY METRICS</text>

  <!-- 2x2 Metric Tiles -->
  <g transform="translate(48, 92)">
    <rect x="0" y="0" width="250" height="62" rx="10" fill="#11182d" stroke="#223052" stroke-width="1"/>
    <text x="18" y="24" fill="#94A3B8" font-size="11" class="mono">PUBLIC REPOSITORIES</text>
    <text x="18" y="49" fill="#F8FAFC" font-size="23" class="title">{public_repos}</text>
    <circle cx="226" cy="31" r="5" fill="#E3EF4F">
      <animate attributeName="opacity" values="0.45;1;0.45" dur="2.4s" repeatCount="indefinite"/>
    </circle>

    <rect x="268" y="0" width="250" height="62" rx="10" fill="#11182d" stroke="#223052" stroke-width="1"/>
    <text x="286" y="24" fill="#94A3B8" font-size="11" class="mono">ACTIVE PROJECTS</text>
    <text x="286" y="49" fill="#38BDF8" font-size="23" class="title">{len(own_repos)}</text>
    <text x="498" y="46" text-anchor="end" fill="#64748B" font-size="11" class="mono">ML + WEB</text>

    <rect x="0" y="78" width="250" height="62" rx="10" fill="#11182d" stroke="#223052" stroke-width="1"/>
    <text x="18" y="102" fill="#94A3B8" font-size="11" class="mono">{tile3_label}</text>
    <text x="18" y="127" fill="#E3EF4F" font-size="{tile3_size}" class="title">{tile3_value}</text>

    <rect x="268" y="78" width="250" height="62" rx="10" fill="#11182d" stroke="#223052" stroke-width="1"/>
    <text x="286" y="102" fill="#94A3B8" font-size="11" class="mono">PRIMARY FOCUS</text>
    <text x="286" y="127" fill="#34D399" font-size="18" class="title">Vision &amp; RAG</text>
  </g>

  <!-- Center Vertical Divider -->
  <line x1="618" y1="34" x2="618" y2="232" stroke="#1e293b" stroke-width="1.5"/>

  <!-- Right Panel: Top Languages -->
  <text x="670" y="48" fill="#38BDF8" font-size="17" class="title">LANGUAGE DISTRIBUTION</text>
  <text x="670" y="68" fill="#64748B" font-size="11.5" class="mono">COMPUTED ACROSS OWNED REPOSITORIES</text>

  <rect x="670" y="86" width="460" height="12" rx="6" fill="#161f38"/>
  <g clip-path="url(#bar-clip)">
    {''.join(segments_svg)}
  </g>

  {''.join(legend_svg)}
</svg>
"""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Generated {OUTPUT_PATH} ({len(top_langs)} languages, {public_repos} public repos)")


if __name__ == "__main__":
    main()
