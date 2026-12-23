#!/usr/bin/env python3
"""Generate assets/contributions.svg — Contribution Observatory.

A cinematic, architectural 3D isometric contribution landscape floating in deep space.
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
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "assets" / "contributions.svg"
DEFAULT_USER = "bhavikpatil15"

WIDTH = 1800
HEIGHT = 720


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
            "User-Agent": "bhavikpatil15-observatory-generator",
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
    req = urllib.request.Request(url, headers={"User-Agent": "bhavikpatil15-observatory-generator"})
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


def build_starfield(seed: int = 2026, count: int = 105) -> str:
    rng = random.Random(seed)
    tints = ["#E2FAFF", "#E2FAFF", "#F0F6FC", "#C2F5FF", "#8FB8E8"]
    nodes: list[str] = []
    for i in range(count):
        x = rng.uniform(24, WIDTH - 24)
        y = rng.uniform(20, HEIGHT - 20)
        # Keep the statistics header clean and readable
        if x < 920 and y < 160 and rng.random() < 0.72:
            continue
        r = rng.choices([0.65, 1.0, 1.4, 1.85], weights=[58, 26, 12, 4])[0]
        op = rng.uniform(0.18, 0.72)
        color = rng.choice(tints)
        if i % 8 == 0:
            dur = rng.uniform(4.8, 9.2)
            begin = rng.uniform(0.0, 5.5)
            lo = max(0.08, op * 0.3)
            hi = min(0.95, op * 1.25)
            nodes.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op:.2f};{hi:.2f};{lo:.2f};{op:.2f}" '
                f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
            )
        else:
            nodes.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{op:.2f}"/>')
    return "\n".join(nodes)


def build_ellipse_path(cx: float, cy: float, rx: float, ry: float, rot_deg: float, start_deg: float, end_deg: float, steps: int = 120) -> str:
    rot = math.radians(rot_deg)
    cos_r, sin_r = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(steps + 1):
        t = math.radians(start_deg + (end_deg - start_deg) * (i / steps))
        ex = rx * math.cos(t)
        ey = ry * math.sin(t)
        px = cx + ex * cos_r - ey * sin_r
        py = cy + ex * sin_r + ey * cos_r
        pts.append(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}")
    return " ".join(pts)


def fmt_pts(pts: tuple[tuple[float, float], ...]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def draw_prism(
    bl: tuple[float, float],
    br: tuple[float, float],
    fr: tuple[float, float],
    fl: tuple[float, float],
    z_bot: float,
    z_top: float,
    front_fill: str,
    right_fill: str,
    top_fill: str,
    edge_stroke: str = "",
    edge_width: float = 0.0,
    edge_opacity: float = 1.0,
    top_stroke: str = "",
    top_stroke_width: float = 0.0,
) -> str:
    b_bl = (bl[0], bl[1] - z_bot)
    b_br = (br[0], br[1] - z_bot)
    b_fr = (fr[0], fr[1] - z_bot)
    b_fl = (fl[0], fl[1] - z_bot)

    t_bl = (bl[0], bl[1] - z_top)
    t_br = (br[0], br[1] - z_top)
    t_fr = (fr[0], fr[1] - z_top)
    t_fl = (fl[0], fl[1] - z_top)

    ts_attr = f' stroke="{top_stroke}" stroke-width="{top_stroke_width:.2f}"' if top_stroke else ""
    parts = [
        f'<polygon points="{fmt_pts((t_fl, t_fr, b_fr, b_fl))}" fill="{front_fill}"/>',
        f'<polygon points="{fmt_pts((t_fr, t_br, b_br, b_fr))}" fill="{right_fill}"/>',
        f'<polygon points="{fmt_pts((t_bl, t_br, t_fr, t_fl))}" fill="{top_fill}"{ts_attr}/>',
    ]
    if edge_stroke and edge_width > 0:
        parts.append(
            f'<line x1="{t_fl[0]:.1f}" y1="{t_fl[1]:.1f}" x2="{t_fr[0]:.1f}" y2="{t_fr[1]:.1f}" '
            f'stroke="{edge_stroke}" stroke-width="{edge_width:.2f}" opacity="{edge_opacity:.2f}"/>'
            f'<line x1="{t_fr[0]:.1f}" y1="{t_fr[1]:.1f}" x2="{t_br[0]:.1f}" y2="{t_br[1]:.1f}" '
            f'stroke="{edge_stroke}" stroke-width="{edge_width * 0.72:.2f}" opacity="{edge_opacity * 0.78:.2f}"/>'
            f'<line x1="{t_fr[0]:.1f}" y1="{t_fr[1]:.1f}" x2="{b_fr[0]:.1f}" y2="{b_fr[1]:.1f}" '
            f'stroke="{edge_stroke}" stroke-width="{edge_width * 0.58:.2f}" opacity="{edge_opacity * 0.55:.2f}"/>'
        )
    return "".join(parts)


def build_svg(days: list[dict], username: str) -> str:
    if not days:
        raise ValueError("Contribution dataset is empty")

    rng = random.Random(42)
    days = sorted(days, key=lambda d: d["date"])
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    peak_day = max(days, key=lambda d: d["count"])
    max_count = max(peak_day["count"], 1)

    first_dt = dt.date.fromisoformat(days[0]["date"])
    leading_pad = (first_dt.weekday() + 1) % 7
    grid_cells: list[tuple[int, int, dict]] = []
    for idx, d in enumerate(days):
        slot = idx + leading_pad
        grid_cells.append((slot // 7, slot % 7, d))

    num_cols = max(c for c, _, _ in grid_cells) + 1
    num_rows = 7

    # Elevated Monument Valley-inspired isometric platform occupying ~90% width
    col_x, col_y = 26.8, -1.65
    row_x, row_y = -17.5, 22.8

    def base_pt(c: int, r: int) -> tuple[float, float]:
        return c * col_x + r * row_x, c * col_y + r * row_y

    corners_raw = [base_pt(c, r) for c in (0, num_cols - 1) for r in (0, num_rows - 1)]
    min_x = min(p[0] for p in corners_raw)
    max_x = max(p[0] for p in corners_raw)
    min_y = min(p[1] for p in corners_raw)
    max_y = max(p[1] for p in corners_raw)

    offset_x = WIDTH / 2.0 - (min_x + max_x) / 2.0
    offset_y = 456.0 - (min_y + max_y) / 2.0

    def tile_quad(cx: float, cy: float, scale: float) -> tuple[tuple[float, float], ...]:
        vx, vy = col_x * scale, col_y * scale
        rx, ry = row_x * scale, row_y * scale
        bl = (cx - vx - rx, cy - vy - ry)
        br = (cx + vx - rx, cy + vy - ry)
        fr = (cx + vx + rx, cy + vy + ry)
        fl = (cx - vx + rx, cy - vy + ry)
        return bl, br, fr, fl

    # Floating layered architectural foundation
    def slab_corners(pad_c: float, pad_r: float, y_drop: float) -> tuple[tuple[float, float], ...]:
        pts = [
            base_pt(-pad_c, -pad_r),
            base_pt(num_cols - 1 + pad_c, -pad_r),
            base_pt(num_cols - 1 + pad_c, num_rows - 1 + pad_r),
            base_pt(-pad_c, num_rows - 1 + pad_r),
        ]
        return tuple((offset_x + x, offset_y + y + y_drop) for x, y in pts)

    deck_top = slab_corners(0.75, 0.72, 4.0)
    deck_mid = slab_corners(1.05, 0.96, 22.0)
    deck_sub = slab_corners(1.32, 1.18, 42.0)

    def side_faces(top_q: tuple[tuple[float, float], ...], depth: float, front_fill: str, right_fill: str) -> str:
        front = (top_q[3], top_q[2], (top_q[2][0], top_q[2][1] + depth), (top_q[3][0], top_q[3][1] + depth))
        right = (top_q[2], top_q[1], (top_q[1][0], top_q[1][1] + depth), (top_q[2][0], top_q[2][1] + depth))
        return f'<polygon points="{fmt_pts(front)}" fill="{front_fill}"/><polygon points="{fmt_pts(right)}" fill="{right_fill}"/>'

    # Fine architectural grid lines etched cleanly on top deck
    grid_lines: list[str] = []
    for c in range(0, num_cols + 1, 4):
        p1 = base_pt(c - 0.5, -0.5)
        p2 = base_pt(c - 0.5, num_rows - 0.5)
        grid_lines.append(
            f'    <line x1="{offset_x + p1[0]:.1f}" y1="{offset_y + p1[1] + 3:.1f}" '
            f'x2="{offset_x + p2[0]:.1f}" y2="{offset_y + p2[1] + 3:.1f}"/>'
        )
    for r in range(0, num_rows + 1):
        p1 = base_pt(-0.5, r - 0.5)
        p2 = base_pt(num_cols - 0.5, r - 0.5)
        grid_lines.append(
            f'    <line x1="{offset_x + p1[0]:.1f}" y1="{offset_y + p1[1] + 3:.1f}" '
            f'x2="{offset_x + p2[0]:.1f}" y2="{offset_y + p2[1] + 3:.1f}"/>'
        )

    # Month labels cleanly aligned beneath the floating deck edge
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
            px = offset_x + bx - 6
            py = offset_y + by + 74
            month_labels.append(
                f'    <text x="{px:.1f}" y="{py:.1f}" text-anchor="middle" fill="#6E7E96" '
                f'font-size="11.5" font-weight="500" letter-spacing="1.6">{parsed.strftime("%b").upper()}</text>'
            )

    # Strict back-to-front painter's sort by screen Y, then X
    grid_cells.sort(key=lambda item: (base_pt(item[0], item[1])[1], base_pt(item[0], item[1])[0]))

    floor_glows: list[str] = []
    towers_svg: list[str] = []
    peak_beam_svg = ""

    for col, row, d in grid_cells:
        count = d["count"]
        level = d["level"]
        if count > 0 and level == 0:
            ratio = count / max_count
            level = 1 if ratio < 0.25 else (2 if ratio < 0.5 else (3 if ratio < 0.78 else 4))

        bx, by = base_pt(col, row)
        cx, cy = offset_x + bx, offset_y + by
        title = f"{d['date']}: {count} contribution{'s' if count != 1 else ''}"

        if count <= 0:
            bl, br, fr, fl = tile_quad(cx, cy, 0.425)
            prism = draw_prism(
                bl, br, fr, fl, 0, 7.5,
                front_fill="url(#zeroFront)",
                right_fill="url(#zeroRight)",
                top_fill="url(#zeroTop)",
                top_stroke="#263347",
                top_stroke_width=0.55,
            )
            towers_svg.append(f'    <g><title>{title}</title>{prism}</g>')
            continue

        # Balanced square-root height curve
        norm = math.sqrt(count / max_count)
        h_total = 42.0 + norm * 172.0

        # Subtle bounce-light pool cast onto foundation
        glow_op = {1: 0.22, 2: 0.34, 3: 0.46, 4: 0.64}[level]
        glow_rx = 24 + level * 8
        glow_ry = 11 + level * 3.5
        floor_glows.append(
            f'    <ellipse cx="{cx:.1f}" cy="{cy + 4:.1f}" rx="{glow_rx}" ry="{glow_ry:.1f}" '
            f'fill="#3898FF" opacity="{glow_op:.2f}"/>'
        )

        # Tier 0: Recessed metallic collar plinth
        p_bl, p_br, p_fr, p_fl = tile_quad(cx, cy, 0.445)
        collar_h = 8.5
        collar = draw_prism(
            p_bl, p_br, p_fr, p_fl, 0, collar_h,
            front_fill="#182336",
            right_fill="#0F1726",
            top_fill="#22324A",
            edge_stroke="#67CDFF",
            edge_width=0.55,
            edge_opacity=0.42,
        )

        # Tier 1: Primary translucent blue glass tower body
        body_scale = 0.365
        b_bl, b_br, b_fr, b_fl = tile_quad(cx, cy, body_scale)
        main_top = h_total if level < 3 else h_total * 0.78
        edge_c = {1: "#3898FF", 2: "#67CDFF", 3: "#C2F5FF", 4: "#E2FAFF"}[level]
        edge_o = {1: 0.55, 2: 0.68, 3: 0.85, 4: 0.96}[level]
        body = draw_prism(
            b_bl, b_br, b_fr, b_fl, collar_h, main_top,
            front_fill=f"url(#frontL{level})",
            right_fill=f"url(#rightL{level})",
            top_fill=f"url(#topL{level})",
            edge_stroke=edge_c,
            edge_width=1.05,
            edge_opacity=edge_o,
        )

        # Subtle architectural floor mullion bands on taller glass towers
        mullions = ""
        if main_top - collar_h > 36:
            step = 18.0
            z = collar_h + step
            lines = []
            while z < main_top - 8:
                f_l = (b_fl[0], b_fl[1] - z)
                f_r = (b_fr[0], b_fr[1] - z)
                b_r = (b_br[0], b_br[1] - z)
                lines.append(
                    f'<polyline points="{f_l[0]:.1f},{f_l[1]:.1f} {f_r[0]:.1f},{f_r[1]:.1f} {b_r[0]:.1f},{b_r[1]:.1f}" '
                    f'fill="none" stroke="#E2FAFF" stroke-width="0.55" opacity="0.22"/>'
                )
                z += step
            mullions = "".join(lines)

        # Tier 2: Stepped crystalline crown for high/peak towers
        crown = ""
        if level >= 3:
            c_bl, c_br, c_fr, c_fl = tile_quad(cx, cy, 0.255)
            crown = draw_prism(
                c_bl, c_br, c_fr, c_fl, main_top, h_total,
                front_fill=f"url(#frontL{min(4, level + 1)})" if level == 3 else "url(#frontPeak)",
                right_fill=f"url(#rightL{level})",
                top_fill="url(#topPeak)",
                edge_stroke="#E2FAFF",
                edge_width=1.0,
                edge_opacity=0.92,
            )

        # Subtle desynchronized breathing illumination overlay
        breath_dur = rng.uniform(4.8, 8.6)
        breath_begin = rng.uniform(0.0, 4.5)
        breath_lo = 0.05
        breath_hi = 0.22 if level < 4 else 0.36
        cap_bl, cap_br, cap_fr, cap_fl = tile_quad(cx, cy, 0.255 if level >= 3 else body_scale)
        cap_pts = tuple((p[0], p[1] - h_total) for p in (cap_bl, cap_br, cap_fr, cap_fl))
        breath_overlay = (
            f'<polygon points="{fmt_pts(cap_pts)}" fill="#E2FAFF" opacity="0.14">'
            f'<animate attributeName="opacity" values="{breath_lo:.2f};{breath_hi:.2f};{breath_lo:.2f}" '
            f'dur="{breath_dur:.1f}s" begin="{breath_begin:.1f}s" repeatCount="indefinite"/></polygon>'
        )

        # Spectacular zenith vertical light beam on the single highest peak day
        if d["date"] == peak_day["date"]:
            top_y = cy - h_total
            peak_beam_svg = f"""
    <!-- Peak Contribution Zenith Light Beam -->
    <g>
      <rect x="{cx - 9:.1f}" y="{top_y - 240:.1f}" width="18" height="240" fill="url(#peakBeamSoft)" opacity="0.58">
        <animate attributeName="opacity" values="0.42;0.74;0.42" dur="6.2s" repeatCount="indefinite"/>
      </rect>
      <rect x="{cx - 2.2:.1f}" y="{top_y - 265:.1f}" width="4.4" height="265" fill="url(#peakBeamCore)" opacity="0.92">
        <animate attributeName="opacity" values="0.72;1.0;0.72" dur="6.2s" repeatCount="indefinite"/>
      </rect>
      <ellipse cx="{cx:.1f}" cy="{top_y:.1f}" rx="18" ry="8" fill="#C2F5FF" opacity="0.45" filter="url(#softBloom)"/>
      <circle cx="{cx:.1f}" cy="{top_y - 1:.1f}" r="3.4" fill="#FFFFFF"/>
    </g>"""

        towers_svg.append(
            f'    <g><title>{title}</title>{collar}{body}{mullions}{crown}{breath_overlay}</g>'
        )

    # Orbiting telemetry satellite elliptical path wrapping gently around the landscape
    orbit_back = build_ellipse_path(900, 398, 760, 148, -6.5, 185, 355)
    orbit_front = build_ellipse_path(900, 398, 760, 148, -6.5, 5, 175)
    orbit_full = build_ellipse_path(900, 398, 760, 148, -6.5, 0, 360, steps=160) + " Z"

    stars_svg = build_starfield(seed=2026, count=105)
    updated = dt.date.today().isoformat()
    start_str = days[0]["date"]
    end_str = days[-1]["date"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="obsTitle obsDesc">
  <title id="obsTitle">Contribution Observatory — {username}</title>
  <desc id="obsDesc">Animated 3D isometric Contribution Observatory showcasing {total} real GitHub contributions across {active_days} active days, with a peak of {peak_day["count"]} on {peak_day["date"]}.</desc>
  <defs>
    <clipPath id="obsClip"><rect width="{WIDTH}" height="{HEIGHT}" rx="16" ry="16"/></clipPath>
    <clipPath id="deckClip"><polygon points="{fmt_pts(deck_top)}"/></clipPath>

    <linearGradient id="spaceBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050810"/>
      <stop offset="52%" stop-color="#080E1A"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>

    <radialGradient id="ambientSpace" cx="56%" cy="56%" r="54%">
      <stop offset="0%" stop-color="#183E87" stop-opacity="0.28"/>
      <stop offset="48%" stop-color="#0C1B38" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="underPlatformGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#3898FF" stop-opacity="0.34"/>
      <stop offset="45%" stop-color="#183E87" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>

    <!-- Floating Platform Gradients -->
    <linearGradient id="deckSurface" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#182233"/>
      <stop offset="50%" stop-color="#141C29"/>
      <stop offset="100%" stop-color="#0E1520"/>
    </linearGradient>
    <linearGradient id="deckFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1A263A"/>
      <stop offset="100%" stop-color="#090F1A"/>
    </linearGradient>
    <linearGradient id="deckRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121B2B"/>
      <stop offset="100%" stop-color="#060A12"/>
    </linearGradient>
    <linearGradient id="rimGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#183E87" stop-opacity="0.45"/>
      <stop offset="35%" stop-color="#3898FF" stop-opacity="0.88"/>
      <stop offset="72%" stop-color="#67CDFF" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#183E87" stop-opacity="0.5"/>
    </linearGradient>

    <!-- Inactive Brushed Graphite Tiles -->
    <linearGradient id="zeroTop" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#222E42"/>
      <stop offset="100%" stop-color="#17202F"/>
    </linearGradient>
    <linearGradient id="zeroFront" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#161F2E"/>
      <stop offset="100%" stop-color="#0C121D"/>
    </linearGradient>
    <linearGradient id="zeroRight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#101723"/>
      <stop offset="100%" stop-color="#080C14"/>
    </linearGradient>

    <!-- Crystalline Glass Tower Gradients (Levels 1..4 + Peak) -->
    <linearGradient id="topL1" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#3898FF"/>
      <stop offset="100%" stop-color="#183E87"/>
    </linearGradient>
    <linearGradient id="frontL1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#3898FF" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#2563EB" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#10275C" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="rightL1" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#183E87"/>
      <stop offset="100%" stop-color="#0B1B40"/>
    </linearGradient>

    <linearGradient id="topL2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#67CDFF"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
    <linearGradient id="frontL2" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#67CDFF" stop-opacity="0.96"/>
      <stop offset="50%" stop-color="#2563EB" stop-opacity="0.93"/>
      <stop offset="100%" stop-color="#122E6E" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="rightL2" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1C4BA8"/>
      <stop offset="100%" stop-color="#0B1F4C"/>
    </linearGradient>

    <linearGradient id="topL3" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#C2F5FF"/>
      <stop offset="100%" stop-color="#3898FF"/>
    </linearGradient>
    <linearGradient id="frontL3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#67CDFF"/>
      <stop offset="45%" stop-color="#3898FF"/>
      <stop offset="100%" stop-color="#143780"/>
    </linearGradient>
    <linearGradient id="rightL3" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="100%" stop-color="#0D255A"/>
    </linearGradient>

    <linearGradient id="topL4" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E2FAFF"/>
      <stop offset="100%" stop-color="#67CDFF"/>
    </linearGradient>
    <linearGradient id="frontL4" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#C2F5FF"/>
      <stop offset="38%" stop-color="#3898FF"/>
      <stop offset="100%" stop-color="#183E87"/>
    </linearGradient>
    <linearGradient id="rightL4" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#3898FF"/>
      <stop offset="100%" stop-color="#102963"/>
    </linearGradient>

    <linearGradient id="frontPeak" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#E2FAFF"/>
      <stop offset="52%" stop-color="#67CDFF"/>
      <stop offset="100%" stop-color="#2563EB"/>
    </linearGradient>
    <linearGradient id="topPeak" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="65%" stop-color="#C2F5FF"/>
      <stop offset="100%" stop-color="#67CDFF"/>
    </linearGradient>

    <!-- Peak Vertical Light Beam -->
    <linearGradient id="peakBeamSoft" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#67CDFF" stop-opacity="0.52"/>
      <stop offset="55%" stop-color="#3898FF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#3898FF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="peakBeamCore" x1="0%" y1="100%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="40%" stop-color="#C2F5FF" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#67CDFF" stop-opacity="0"/>
    </linearGradient>

    <!-- Travelling Scanning Light Wave -->
    <linearGradient id="scanWaveGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#67CDFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#C2F5FF" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#67CDFF" stop-opacity="0"/>
    </linearGradient>

    <filter id="softBloom" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="12"/>
    </filter>
    <filter id="bounceBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="15"/>
    </filter>
  </defs>

  <g clip-path="url(#obsClip)">
    <!-- Deep Space Atmosphere -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#spaceBg)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#ambientSpace)"/>

    <!-- Ambient Starfield -->
    <g id="starfield">
{stars_svg}
    </g>

    <!-- Integrated Statistics Header -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <!-- Metric 1 -->
      <text x="64" y="68" fill="#6E7E96" font-size="11" font-weight="600" letter-spacing="2.4">TOTAL CONTRIBUTIONS</text>
      <text x="64" y="114" fill="#E2FAFF" font-size="44" font-weight="700" letter-spacing="-0.5">{total:,}</text>

      <!-- Subtle hairline divider -->
      <line x1="280" y1="60" x2="280" y2="116" stroke="#243247" stroke-width="1"/>

      <!-- Metric 2 -->
      <text x="314" y="68" fill="#6E7E96" font-size="11" font-weight="600" letter-spacing="2.4">ACTIVE DAYS</text>
      <text x="314" y="114" fill="#E2FAFF" font-size="44" font-weight="700" letter-spacing="-0.5">{active_days:,}</text>

      <!-- Subtle hairline divider -->
      <line x1="484" y1="60" x2="484" y2="116" stroke="#243247" stroke-width="1"/>

      <!-- Metric 3 -->
      <text x="518" y="68" fill="#6E7E96" font-size="11" font-weight="600" letter-spacing="2.4">PEAK CONTRIBUTIONS</text>
      <text x="518" y="114" fill="#67CDFF" font-size="44" font-weight="700" letter-spacing="-0.5">{peak_day["count"]:,}</text>
      <text x="588" y="112" fill="#6E7E96" font-size="12" letter-spacing="0.4">{peak_day["date"]}</text>

      <!-- Right-aligned live freshness & window (kept clear of peak light beam) -->
      <circle cx="1418" cy="64" r="3.5" fill="#67CDFF">
        <animate attributeName="opacity" values="0.35;1;0.35" dur="3.4s" repeatCount="indefinite"/>
      </circle>
      <text x="1430" y="68" fill="#C2F5FF" font-size="10.5" font-weight="600" letter-spacing="2">DAILY SYNC</text>
      <text x="1522" y="92" text-anchor="end" fill="#6E7E96" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">{start_str} → {end_str}</text>
      <text x="1522" y="112" text-anchor="end" fill="#4E5D73" font-size="10.5">Updated {updated}</text>
    </g>

    <!-- Rear Elliptical Orbital Trajectory -->
    <path d="{orbit_back}" fill="none" stroke="#67CDFF" stroke-width="1" opacity="0.22"/>

    <!-- Soft Floating Light Underneath Platform -->
    <ellipse cx="900" cy="545" rx="710" ry="72" fill="url(#underPlatformGlow)" filter="url(#softBloom)"/>

    <!-- Layered Architectural Foundation -->
    <g>
      {side_faces(deck_sub, 14.0, "#070C16", "#05080F")}
      <polygon points="{fmt_pts(deck_sub)}" fill="#0A101B" stroke="#183E87" stroke-width="0.6" opacity="0.85"/>
      {side_faces(deck_mid, 16.0, "#0E1522", "#090E18")}
      <polygon points="{fmt_pts(deck_mid)}" fill="#101827" stroke="#2563EB" stroke-width="0.7" opacity="0.75"/>
      {side_faces(deck_top, 16.0, "url(#deckFront)", "url(#deckRight)")}
      <polygon points="{fmt_pts(deck_top)}" fill="url(#deckSurface)" stroke="url(#rimGlow)" stroke-width="1.35"/>
    </g>

    <!-- Fine Perspective Grid Lines -->
    <g stroke="#3898FF" stroke-width="0.45" opacity="0.14">
{chr(10).join(grid_lines)}
    </g>

    <!-- Travelling Luminous Scanning Wave across Deck -->
    <g clip-path="url(#deckClip)">
      <rect x="-260" y="260" width="210" height="360" fill="url(#scanWaveGrad)" transform="skewX(-28)">
        <animate attributeName="x" values="-280;1960;1960" keyTimes="0;0.55;1" dur="14s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Bounce Light Pool under Active Towers -->
    <g filter="url(#bounceBlur)">
{chr(10).join(floor_glows)}
    </g>

    <!-- Crystalline Contribution Towers (strictly back-to-front sorted) -->
    <g id="observatory-city">
{chr(10).join(towers_svg)}
    </g>

    {peak_beam_svg}

    <!-- Front Elliptical Orbital Trajectory -->
    <path d="{orbit_front}" fill="none" stroke="#67CDFF" stroke-width="1" opacity="0.32"/>

    <!-- Orbiting Telemetry Satellite -->
    <g opacity="0.92">
      <animateMotion dur="34s" begin="-11s" repeatCount="indefinite" rotate="auto" path="{orbit_full}"/>
      <rect x="-22" y="-3.8" width="14" height="7.6" rx="1" fill="#183E87" stroke="#67CDFF" stroke-width="0.7"/>
      <line x1="-17.5" y1="-3.8" x2="-17.5" y2="3.8" stroke="#C2F5FF" stroke-width="0.5" opacity="0.75"/>
      <line x1="-12.5" y1="-3.8" x2="-12.5" y2="3.8" stroke="#C2F5FF" stroke-width="0.5" opacity="0.75"/>
      <rect x="8" y="-3.8" width="14" height="7.6" rx="1" fill="#183E87" stroke="#67CDFF" stroke-width="0.7"/>
      <line x1="12.5" y1="-3.8" x2="12.5" y2="3.8" stroke="#C2F5FF" stroke-width="0.5" opacity="0.75"/>
      <line x1="17.5" y1="-3.8" x2="17.5" y2="3.8" stroke="#C2F5FF" stroke-width="0.5" opacity="0.75"/>
      <line x1="-8" y1="0" x2="-5" y2="0" stroke="#C2F5FF" stroke-width="1"/>
      <line x1="5" y1="0" x2="8" y2="0" stroke="#C2F5FF" stroke-width="1"/>
      <rect x="-5" y="-4.4" width="10" height="8.8" rx="1.4" fill="#E2FAFF" stroke="#141C29" stroke-width="0.6"/>
      <circle cx="0" cy="-7" r="1.4" fill="#67CDFF">
        <animate attributeName="opacity" values="0.2;1;0.2" dur="2.4s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- Readable Month Labels -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', sans-serif">
{chr(10).join(month_labels)}
    </g>

    <!-- Subtle Bottom-Right Intensity Legend -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="10.5" fill="#6E7E96" letter-spacing="1.2">
      <text x="1612" y="684" text-anchor="end">LESS</text>
      <rect x="1624" y="674" width="11" height="11" rx="2.5" fill="#1C2636" stroke="#2C3C54" stroke-width="0.6"/>
      <rect x="1640" y="674" width="11" height="11" rx="2.5" fill="#183E87"/>
      <rect x="1656" y="674" width="11" height="11" rx="2.5" fill="#2563EB"/>
      <rect x="1672" y="674" width="11" height="11" rx="2.5" fill="#3898FF"/>
      <rect x="1688" y="674" width="11" height="11" rx="2.5" fill="#67CDFF"/>
      <rect x="1704" y="674" width="11" height="11" rx="2.5" fill="#C2F5FF"/>
      <text x="1726" y="684">MORE</text>
    </g>
  </g>

  <!-- Crisp Outer Border -->
  <rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{HEIGHT - 1.5}" rx="16" ry="16" fill="none" stroke="#243044" stroke-width="1.2"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the animated 3D Contribution Observatory SVG.")
    parser.add_argument("--username", default=DEFAULT_USER, help="GitHub username")
    parser.add_argument("--input", default=None, help="Optional local JSON file with contribution data")
    parser.add_argument("--output", default=str(DEFAULT_OUT), help="Output SVG path")
    args = parser.parse_args()

    try:
        days = load_contributions(args.username, args.input)
        svg = build_svg(days, args.username)
    except Exception as exc:
        print(f"[error] Failed to generate Contribution Observatory: {exc}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    total = sum(d["count"] for d in days)
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes) — {total} contributions across {len(days)} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
