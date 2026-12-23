#!/usr/bin/env python3
"""Generate assets/contributions.svg — 3D isometric GitHub contribution graph.

Uses ONLY real GitHub contribution data. Data sources (in priority order):
  1. --input <file>  (local JSON file matching Jogruber or normalized format)
  2. GitHub GraphQL API (when GITHUB_TOKEN or GH_TOKEN is present)
  3. Public endpoint: https://github-contributions-api.jogruber.de/v4/<user>?y=last

Zero third-party dependencies required (pure Python 3 standard library).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "contributions.svg"
DEFAULT_USER = "bhavikpatil15"

WIDTH = 1200
HEIGHT = 330


def fetch_from_graphql(username: str, token: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "bhavikpatil15-profile-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    days: list[dict] = []
    for w in weeks:
        for d in w["contributionDays"]:
            days.append(
                {
                    "date": d["date"],
                    "count": int(d["contributionCount"]),
                    "level": level_map.get(d["contributionLevel"], 0),
                }
            )
    return days


def fetch_from_public_api(username: str) -> list[dict]:
    url = f"https://github-contributions-api.jogruber.de/v4/{username}?y=last"
    req = urllib.request.Request(url, headers={"User-Agent": "bhavikpatil15-profile-generator"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return [
        {"date": d["date"], "count": int(d["count"]), "level": int(d.get("level", 0))}
        for d in body.get("contributions", [])
    ]


def load_contributions(username: str, input_path: str | None) -> list[dict]:
    if input_path:
        raw = json.loads(Path(input_path).read_text(encoding="utf-8"))
        if isinstance(raw, dict) and "contributions" in raw:
            return [
                {"date": d["date"], "count": int(d["count"]), "level": int(d.get("level", 0))}
                for d in raw["contributions"]
            ]
        raise ValueError(f"Unrecognized JSON schema in {input_path}")

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        try:
            days = fetch_from_graphql(username, token)
            if days:
                return days
        except Exception as exc:
            print(f"[warn] GraphQL fetch failed, falling back to public API: {exc}", file=sys.stderr)

    return fetch_from_public_api(username)


def palette_for_level(level: int) -> tuple[str, str, str, str]:
    """Return (top_color, left_face, right_face, rim_stroke) for intensity 0..4."""
    if level <= 0:
        return ("#1C2330", "#11161F", "#0A0E15", "#263040")
    if level == 1:
        return ("#3B82F6", "#1D4ED8", "#173A9E", "#60A5FA")
    if level == 2:
        return ("#60A5FA", "#2563EB", "#1D4ED8", "#93C5FD")
    if level == 3:
        return ("#79C0FF", "#388BFD", "#1F6FEB", "#A5D6FF")
    return ("#C8E6FF", "#58A6FF", "#1F6FEB", "#F0F6FC")


def build_svg(days: list[dict], username: str) -> str:
    if not days:
        raise ValueError("Contribution dataset is empty")

    # Sort chronologically and group into 53-week x 7-day grid (Sun=0 .. Sat=6)
    days = sorted(days, key=lambda d: d["date"])
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    max_count = max((d["count"] for d in days), default=1) or 1

    # Align start to Sunday
    first_dt = dt.date.fromisoformat(days[0]["date"])
    leading_pad = (first_dt.weekday() + 1) % 7  # Python Mon=0 -> Sun=0
    grid_cells: list[tuple[int, int, dict]] = []
    for idx, d in enumerate(days):
        slot = idx + leading_pad
        col = slot // 7
        row = slot % 7
        grid_cells.append((col, row, d))

    num_cols = max(c for c, _, _ in grid_cells) + 1
    num_rows = 7

    # Isometric projection tuning — fits all 53 weeks cleanly with generous side margins
    tile_x = 18.2   # Horizontal step per week column
    tile_y = 6.5    # Vertical slant per week column
    row_x = -8.4    # Slight skew per weekday row
    row_y = 10.6    # Vertical depth per weekday row

    # Cube half-vectors on base plane
    wx, wy = tile_x * 0.42, tile_y * 0.42
    rx, ry = row_x * 0.42, row_y * 0.42

    # Compute raw bounding box to center cleanly
    def base_pt(c: int, r: int) -> tuple[float, float]:
        x = c * tile_x + r * row_x
        y = r * row_y - c * 0.72
        return x, y

    xs, ys = zip(*(base_pt(c, r) for c in (0, num_cols - 1) for r in (0, num_rows - 1)))
    mid_x = (min(xs) + max(xs)) / 2.0
    mid_y = (min(ys) + max(ys)) / 2.0
    offset_x = WIDTH / 2.0 - mid_x
    offset_y = 198.0 - mid_y

    # Subtle month labels along bottom-front edge (well above footer)
    month_labels: list[str] = []
    seen_months: set[tuple[int, int]] = set()
    for col, row, d in grid_cells:
        if row != num_rows - 1:
            continue
        parsed = dt.date.fromisoformat(d["date"])
        key = (parsed.year, parsed.month)
        if key not in seen_months and parsed.day <= 14:
            seen_months.add(key)
            bx, by = base_pt(col, row)
            px = offset_x + bx
            py = offset_y + by + 23
            month_labels.append(
                f'    <text x="{px:.1f}" y="{py:.1f}" text-anchor="middle" fill="#6E7681" '
                f'font-size="9.5" letter-spacing="0.4">{parsed.strftime("%b")}</text>'
            )

    # Painter's algorithm: draw back rows first (smaller row), left-to-right columns
    grid_cells.sort(key=lambda item: (item[1], item[0]))

    bars_svg: list[str] = []
    glow_svg: list[str] = []

    for col, row, d in grid_cells:
        count = d["count"]
        level = d["level"]
        if count > 0 and level == 0:
            ratio = count / max_count
            level = 1 if ratio < 0.25 else (2 if ratio < 0.5 else (3 if ratio < 0.78 else 4))

        bx, by = base_pt(col, row)
        cx = offset_x + bx
        cy = offset_y + by

        # Height curve: base graphite slab (6px) vs active soaring blue columns (up to 92px)
        if count <= 0:
            h = 6.5
        else:
            norm = math.sqrt(count / max_count)
            h = 18.0 + norm * 78.0

        top_c, left_c, right_c, stroke_c = palette_for_level(level)

        # Diamond corners on base plane (top, right, bottom, left)
        p_t = (cx - wx - rx, cy - wy - ry)
        p_r = (cx + wx - rx, cy + wy - ry)
        p_b = (cx + wx + rx, cy + wy + ry)
        p_l = (cx - wx + rx, cy - wy + ry)

        # Elevated top face corners
        t_t = (p_t[0], p_t[1] - h)
        t_r = (p_r[0], p_r[1] - h)
        t_b = (p_b[0], p_b[1] - h)
        t_l = (p_l[0], p_l[1] - h)

        def fmt(pts: tuple[tuple[float, float], ...]) -> str:
            return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

        title = f"{d['date']}: {count} contribution{'s' if count != 1 else ''}"
        sw = "0.55" if count > 0 else "0.4"

        if level >= 3:
            glow_svg.append(
                f'    <ellipse cx="{cx:.1f}" cy="{cy + 2:.1f}" rx="12" ry="6" '
                f'fill="#388BFD" opacity="{0.14 + 0.08 * level:.2f}"/>'
            )

        bars_svg.append(
            f'    <g><title>{title}</title>'
            f'<polygon points="{fmt((t_l, t_b, p_b, p_l))}" fill="{left_c}"/>'
            f'<polygon points="{fmt((t_b, t_r, p_r, p_b))}" fill="{right_c}"/>'
            f'<polygon points="{fmt((t_t, t_r, t_b, t_l))}" fill="{top_c}" stroke="{stroke_c}" stroke-width="{sw}"/>'
            f'</g>'
        )

    # Legend swatches
    legend_items = []
    for i, lvl in enumerate((0, 1, 2, 3, 4)):
        top_c, _, _, stroke_c = palette_for_level(lvl)
        lx = 1094 + i * 13
        legend_items.append(
            f'    <rect x="{lx}" y="297" width="9" height="9" rx="2" fill="{top_c}" stroke="{stroke_c}" stroke-width="0.4"/>'
        )

    updated = dt.date.today().isoformat()
    start_str = days[0]["date"]
    end_str = days[-1]["date"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="contribTitle contribDesc">
  <title id="contribTitle">Contributions — {username}</title>
  <desc id="contribDesc">Isometric 3D GitHub contribution calendar showing {total} contributions across {active_days} active days from {start_str} to {end_str}.</desc>
  <defs>
    <clipPath id="gClip"><rect width="{WIDTH}" height="{HEIGHT}" rx="12" ry="12"/></clipPath>
    <linearGradient id="gBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#070B12"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>
    <radialGradient id="gFloorGlow" cx="50%" cy="62%" r="48%">
      <stop offset="0%" stop-color="#1F6FEB" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0D1117" stop-opacity="0"/>
    </radialGradient>
    <filter id="gBlur" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
  </defs>

  <g clip-path="url(#gClip)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#gBg)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#gFloorGlow)"/>

    <!-- Subtle top metadata -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <text x="28" y="34" fill="#F0F6FC" font-size="14" font-weight="600" letter-spacing="0.2">{total:,} contributions</text>
      <text x="155" y="34" fill="#8B949E" font-size="12">in the last year  ·  {active_days} active days</text>
      <text x="{WIDTH - 28}" y="34" text-anchor="end" fill="#6E7681" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">{start_str} → {end_str}</text>
    </g>

    <!-- Soft ambient pool beneath taller bars -->
    <g filter="url(#gBlur)">
{chr(10).join(glow_svg)}
    </g>

    <!-- Isometric 3D Contribution Matrix -->
    <g>
{chr(10).join(bars_svg)}
    </g>

    <!-- Month Labels -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">
{chr(10).join(month_labels)}
    </g>

    <!-- Footer & Legend -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="10" fill="#6E7681">
      <text x="28" y="306">Updated {updated} · Live GitHub data for @{username}</text>
      <text x="1086" y="305" text-anchor="end">Less</text>
{chr(10).join(legend_items)}
      <text x="1164" y="305">More</text>
    </g>
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate 3D isometric GitHub contribution SVG.")
    parser.add_argument("--username", default=DEFAULT_USER, help="GitHub username")
    parser.add_argument("--input", default=None, help="Optional local JSON file with contribution data")
    parser.add_argument("--output", default=str(DEFAULT_OUT), help="Output SVG path")
    args = parser.parse_args()

    try:
        days = load_contributions(args.username, args.input)
        svg = build_svg(days, args.username)
    except Exception as exc:
        print(f"[error] Failed to generate contributions graph: {exc}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    total = sum(d["count"] for d in days)
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes) — {total} contributions across {len(days)} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
