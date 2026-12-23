#!/usr/bin/env python3
"""Generate assets/contributions.svg — architectural 3D isometric contribution graph.

Uses ONLY real GitHub contribution data. Data sources (in priority order):
  1. --input <file>  (local JSON file)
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
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "contributions.svg"
DEFAULT_USER = "bhavikpatil15"

WIDTH = 1200
HEIGHT = 360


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


def build_svg(days: list[dict], username: str) -> str:
    if not days:
        raise ValueError("Contribution dataset is empty")

    days = sorted(days, key=lambda d: d["date"])
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    peak_day = max(days, key=lambda d: d["count"])
    max_count = max(peak_day["count"], 1)

    # Align start to Sunday
    first_dt = dt.date.fromisoformat(days[0]["date"])
    leading_pad = (first_dt.weekday() + 1) % 7
    grid_cells: list[tuple[int, int, dict]] = []
    for idx, d in enumerate(days):
        slot = idx + leading_pad
        grid_cells.append((slot // 7, slot % 7, d))

    num_cols = max(c for c, _, _ in grid_cells) + 1
    num_rows = 7

    # Refined perspective-skewed architectural slab (wide 53-week sweep, natural depth)
    # Row increases toward the viewer (down-left slightly), column moves rightward (slightly up)
    col_x, col_y = 18.8, -0.85
    row_x, row_y = -11.5, 13.8

    # Tight machined gap between tiles (0.415 leaves crisp dark grooves)
    gap = 0.415
    cx_vec = (col_x * gap, col_y * gap)
    rx_vec = (row_x * gap, row_y * gap)

    def base_pt(c: int, r: int) -> tuple[float, float]:
        return c * col_x + r * row_x, c * col_y + r * row_y

    corners_raw = [base_pt(c, r) for c in (0, num_cols - 1) for r in (0, num_rows - 1)]
    min_x = min(p[0] for p in corners_raw)
    max_x = max(p[0] for p in corners_raw)
    min_y = min(p[1] for p in corners_raw)
    max_y = max(p[1] for p in corners_raw)

    offset_x = WIDTH / 2.0 - (min_x + max_x) / 2.0
    offset_y = 228.0 - (min_y + max_y) / 2.0

    def tile_corners(cx: float, cy: float) -> tuple[tuple[float, float], ...]:
        # Back-left, back-right, front-right, front-left
        bl = (cx - cx_vec[0] - rx_vec[0], cy - cx_vec[1] - rx_vec[1])
        br = (cx + cx_vec[0] - rx_vec[0], cy + cx_vec[1] - rx_vec[1])
        fr = (cx + cx_vec[0] + rx_vec[0], cy + cx_vec[1] + rx_vec[1])
        fl = (cx - cx_vec[0] + rx_vec[0], cy - cx_vec[1] + rx_vec[1])
        return bl, br, fr, fl

    def fmt(pts: tuple[tuple[float, float], ...]) -> str:
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    # Machined aluminum plinth tray beneath the entire 53x7 matrix
    pad = 0.65
    p_bl = base_pt(-pad, -pad)
    p_br = base_pt(num_cols - 1 + pad, -pad)
    p_fr = base_pt(num_cols - 1 + pad, num_rows - 1 + pad)
    p_fl = base_pt(-pad, num_rows - 1 + pad)
    plinth_pts = tuple((offset_x + x, offset_y + y + 3) for x, y in (p_bl, p_br, p_fr, p_fl))
    plinth_depth = 10.0
    plinth_front = (
        plinth_pts[3],
        plinth_pts[2],
        (plinth_pts[2][0], plinth_pts[2][1] + plinth_depth),
        (plinth_pts[3][0], plinth_pts[3][1] + plinth_depth),
    )
    plinth_right = (
        plinth_pts[2],
        plinth_pts[1],
        (plinth_pts[1][0], plinth_pts[1][1] + plinth_depth),
        (plinth_pts[2][0], plinth_pts[2][1] + plinth_depth),
    )

    # Month labels cleanly positioned below the plinth front edge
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
            px = offset_x + bx - 2
            py = offset_y + by + 29
            month_labels.append(
                f'    <text x="{px:.1f}" y="{py:.1f}" text-anchor="middle" fill="#6E7681" '
                f'font-size="9.5" font-weight="500" letter-spacing="0.5">{parsed.strftime("%b").upper()}</text>'
            )

    # Strict back-to-front painter's sort by screen Y, then X
    grid_cells.sort(key=lambda item: (base_pt(item[0], item[1])[1], base_pt(item[0], item[1])[0]))

    floor_glows: list[str] = []
    bars_svg: list[str] = []

    for col, row, d in grid_cells:
        count = d["count"]
        level = d["level"]
        if count > 0 and level == 0:
            ratio = count / max_count
            level = 1 if ratio < 0.25 else (2 if ratio < 0.5 else (3 if ratio < 0.78 else 4))

        bx, by = base_pt(col, row)
        cx, cy = offset_x + bx, offset_y + by

        if count <= 0:
            h = 6.0
        else:
            norm = math.sqrt(count / max_count)
            h = 22.0 + norm * 102.0

        bl, br, fr, fl = tile_corners(cx, cy)
        tbl = (bl[0], bl[1] - h)
        tbr = (br[0], br[1] - h)
        tfr = (fr[0], fr[1] - h)
        tfl = (fl[0], fl[1] - h)

        title = f"{d['date']}: {count} contribution{'s' if count != 1 else ''}"

        if level <= 0:
            # Subtle brushed dark graphite base tile with fine top-edge bevel
            bars_svg.append(
                f'    <g><title>{title}</title>'
                f'<polygon points="{fmt((tfl, tfr, fr, fl))}" fill="url(#zeroFront)"/>'
                f'<polygon points="{fmt((tfr, tbr, br, fr))}" fill="url(#zeroRight)"/>'
                f'<polygon points="{fmt((tbl, tbr, tfr, tfl))}" fill="url(#zeroTop)" stroke="#2A3444" stroke-width="0.45"/>'
                f'</g>'
            )
        else:
            # Cast realistic soft blue bounce light onto the matte plinth beneath active columns
            glow_op = {1: 0.22, 2: 0.32, 3: 0.44, 4: 0.58}[level]
            glow_rx = 16 + level * 5
            glow_ry = 7 + level * 2.2
            floor_glows.append(
                f'    <ellipse cx="{cx:.1f}" cy="{cy + 3:.1f}" rx="{glow_rx}" ry="{glow_ry:.1f}" '
                f'fill="#388BFD" opacity="{glow_op:.2f}"/>'
            )

            top_grad = f"url(#topL{level})"
            front_grad = f"url(#frontL{level})"
            right_grad = f"url(#rightL{level})"
            rim_col = {1: "#79C0FF", 2: "#A5D6FF", 3: "#CAE8FF", 4: "#FFFFFF"}[level]
            rim_op = {1: 0.45, 2: 0.6, 3: 0.78, 4: 0.92}[level]

            peak_shimmer = ""
            if level == 4:
                peak_shimmer = (
                    f'<polygon points="{fmt((tbl, tbr, tfr, tfl))}" fill="#FFFFFF" opacity="0.22">'
                    f'<animate attributeName="opacity" values="0.12;0.38;0.12" dur="5.5s" repeatCount="indefinite"/>'
                    f'</polygon>'
                )

            bars_svg.append(
                f'    <g><title>{title}</title>'
                # Front (key-lit) face with vertical light falloff + base ambient occlusion
                f'<polygon points="{fmt((tfl, tfr, fr, fl))}" fill="{front_grad}"/>'
                # Right (shadow) face
                f'<polygon points="{fmt((tfr, tbr, br, fr))}" fill="{right_grad}"/>'
                # Specular top cap
                f'<polygon points="{fmt((tbl, tbr, tfr, tfl))}" fill="{top_grad}"/>'
                f'{peak_shimmer}'
                # Crisp machined front edge highlight ridge
                f'<line x1="{tfl[0]:.1f}" y1="{tfl[1]:.1f}" x2="{tfr[0]:.1f}" y2="{tfr[1]:.1f}" '
                f'stroke="{rim_col}" stroke-width="0.9" opacity="{rim_op:.2f}"/>'
                f'<line x1="{tfr[0]:.1f}" y1="{tfr[1]:.1f}" x2="{tbr[0]:.1f}" y2="{tbr[1]:.1f}" '
                f'stroke="{rim_col}" stroke-width="0.6" opacity="{rim_op * 0.65:.2f}"/>'
                # Vertical corner specular edge
                f'<line x1="{tfr[0]:.1f}" y1="{tfr[1]:.1f}" x2="{fr[0]:.1f}" y2="{fr[1]:.1f}" '
                f'stroke="{rim_col}" stroke-width="0.5" opacity="{rim_op * 0.38:.2f}"/>'
                f'</g>'
            )

    legend_swatches = []
    swatch_fills = ("#1C2432", "#2563EB", "#388BFD", "#79C0FF", "#DDF4FF")
    for i, fill in enumerate(swatch_fills):
        lx = 1094 + i * 13
        legend_swatches.append(
            f'    <rect x="{lx}" y="324" width="9" height="9" rx="2" fill="{fill}" stroke="#30363D" stroke-width="0.4"/>'
        )

    updated = dt.date.today().isoformat()
    start_str = days[0]["date"]
    end_str = days[-1]["date"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="contribTitle contribDesc">
  <title id="contribTitle">Contributions — {username}</title>
  <desc id="contribDesc">Architectural 3D isometric GitHub contribution graph showing {total} contributions across {active_days} active days from {start_str} to {end_str}.</desc>
  <defs>
    <clipPath id="gClip"><rect width="{WIDTH}" height="{HEIGHT}" rx="12" ry="12"/></clipPath>

    <linearGradient id="gBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050810"/>
      <stop offset="58%" stop-color="#0A101B"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>

    <radialGradient id="gHorizonLight" cx="55%" cy="56%" r="54%">
      <stop offset="0%" stop-color="#1F6FEB" stop-opacity="0.22"/>
      <stop offset="52%" stop-color="#0E2242" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>

    <!-- Machined plinth tray gradients -->
    <linearGradient id="plinthTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#121926"/>
      <stop offset="100%" stop-color="#0A0F18"/>
    </linearGradient>
    <linearGradient id="plinthFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#161E2B"/>
      <stop offset="100%" stop-color="#060A10"/>
    </linearGradient>
    <linearGradient id="plinthRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0F1520"/>
      <stop offset="100%" stop-color="#05080D"/>
    </linearGradient>

    <!-- Zero-activity dark graphite tiles -->
    <linearGradient id="zeroTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#222B3B"/>
      <stop offset="100%" stop-color="#171E2A"/>
    </linearGradient>
    <linearGradient id="zeroFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#141B26"/>
      <stop offset="100%" stop-color="#0B0F17"/>
    </linearGradient>
    <linearGradient id="zeroRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0F141E"/>
      <stop offset="100%" stop-color="#080B11"/>
    </linearGradient>

    <!-- Active illuminated glass/cobalt tower gradients (Levels 1..4) -->
    <linearGradient id="topL1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#60A5FA"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
    <linearGradient id="frontL1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#3B82F6"/>
      <stop offset="55%" stop-color="#1D4ED8"/>
      <stop offset="100%" stop-color="#0E2661"/>
    </linearGradient>
    <linearGradient id="rightL1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1E40AF"/>
      <stop offset="100%" stop-color="#09183D"/>
    </linearGradient>

    <linearGradient id="topL2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#93C5FD"/>
      <stop offset="100%" stop-color="#388BFD"/>
    </linearGradient>
    <linearGradient id="frontL2" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#58A6FF"/>
      <stop offset="52%" stop-color="#1F6FEB"/>
      <stop offset="100%" stop-color="#0D2C6E"/>
    </linearGradient>
    <linearGradient id="rightL2" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1A54C4"/>
      <stop offset="100%" stop-color="#081C47"/>
    </linearGradient>

    <linearGradient id="topL3" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#CAE8FF"/>
      <stop offset="100%" stop-color="#58A6FF"/>
    </linearGradient>
    <linearGradient id="frontL3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#79C0FF"/>
      <stop offset="48%" stop-color="#2F81F7"/>
      <stop offset="100%" stop-color="#0F357F"/>
    </linearGradient>
    <linearGradient id="rightL3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1F6FEB"/>
      <stop offset="100%" stop-color="#092152"/>
    </linearGradient>

    <linearGradient id="topL4" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="65%" stop-color="#B6E3FF"/>
      <stop offset="100%" stop-color="#79C0FF"/>
    </linearGradient>
    <linearGradient id="frontL4" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#A5D6FF"/>
      <stop offset="38%" stop-color="#388BFD"/>
      <stop offset="100%" stop-color="#10398A"/>
    </linearGradient>
    <linearGradient id="rightL4" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#2F81F7"/>
      <stop offset="100%" stop-color="#0A245A"/>
    </linearGradient>

    <filter id="plinthShadow" x="-10%" y="-20%" width="120%" height="180%">
      <feGaussianBlur stdDeviation="12"/>
    </filter>
    <filter id="bounceBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="9"/>
    </filter>
  </defs>

  <g clip-path="url(#gClip)">
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#gBg)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#gHorizonLight)"/>

    <!-- Header stats strip -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <text x="28" y="34" fill="#F0F6FC" font-size="14.5" font-weight="600" letter-spacing="0.2">{total:,} contributions</text>
      <text x="158" y="34" fill="#8B949E" font-size="12">in the last year  ·  {active_days} active days  ·  peak {peak_day["count"]} on {peak_day["date"]}</text>
      <text x="{WIDTH - 28}" y="34" text-anchor="end" fill="#6E7681" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10">{start_str} → {end_str}</text>
    </g>

    <!-- Soft ambient ground shadow under plinth -->
    <polygon points="{fmt(plinth_pts)}" fill="#000000" opacity="0.65" transform="translate(0, 18)" filter="url(#plinthShadow)"/>

    <!-- Machined dark anodized plinth tray -->
    <polygon points="{fmt(plinth_front)}" fill="url(#plinthFront)"/>
    <polygon points="{fmt(plinth_right)}" fill="url(#plinthRight)"/>
    <polygon points="{fmt(plinth_pts)}" fill="url(#plinthTop)" stroke="#242E3F" stroke-width="0.9"/>

    <!-- Soft blue bounce-light pool cast by active contribution towers -->
    <g filter="url(#bounceBlur)">
{chr(10).join(floor_glows)}
    </g>

    <!-- 3D Isometric Contribution Matrix (painter-sorted back-to-front) -->
    <g>
{chr(10).join(bars_svg)}
    </g>

    <!-- Month Labels -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif">
{chr(10).join(month_labels)}
    </g>

    <!-- Footer & Legend -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="10" fill="#6E7681">
      <text x="28" y="333">Updated {updated} · Live GitHub data for @{username}</text>
      <text x="1086" y="332" text-anchor="end">Less</text>
{chr(10).join(legend_swatches)}
      <text x="1164" y="332">More</text>
    </g>
  </g>
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate architectural 3D GitHub contribution SVG.")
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
