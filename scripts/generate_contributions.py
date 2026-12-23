#!/usr/bin/env python3
"""Generate assets/contributions.svg — THE CONTRIBUTION PLANET.

A mathematically generated 3D spherical planet mapping real GitHub contribution
history onto a Fibonacci sphere with radial extruded towers, directional lighting,
Fresnel atmospheric rim glow, true orbital occlusion, verified repository-level
project landmarks, and subtle SMIL animations.

Pure Python 3 standard library — zero external dependencies.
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
HEIGHT = 900
PLANET_CX = 900.0
PLANET_CY = 428.0
PLANET_R = 268.0

# Fixed project landmark definitions (lat_deg, lon_deg on front hemisphere)
LANDMARKS = [
    {"idx": "01", "name": "PORTFOLIO", "repo": "portfolio", "side": "left", "slot_y": 245, "lat": 32, "lon": -38, "featured": True},
    {"idx": "02", "name": "ROCKET LANDING PPO", "repo": "rocket-landing-ppo", "side": "left", "slot_y": 415, "lat": 4, "lon": -52, "featured": False},
    {"idx": "03", "name": "VEGA OS", "repo": "Vega-OS", "side": "left", "slot_y": 585, "lat": -26, "lon": -34, "featured": False},
    {"idx": "04", "name": "CHESS ENGINE", "repo": "Chess-engine", "side": "right", "slot_y": 245, "lat": 30, "lon": 36, "featured": False},
    {"idx": "05", "name": "NEAR EARTH OBJECT TRACKER", "repo": "Near-earth-object-tracker", "side": "right", "slot_y": 415, "lat": 2, "lon": 54, "featured": False},
    {"idx": "06", "name": "GRIEVEASE", "repo": "Complaint-management", "side": "right", "slot_y": 585, "lat": -28, "lon": 32, "featured": False},
]


def fetch_from_graphql(username: str, token: str) -> list[dict]:
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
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
            "User-Agent": "bhavikpatil15-planet-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    level_map = {
        "NONE": 0,
        "FIRST_QUARTILE": 1,
        "SECOND_QUARTILE": 2,
        "THIRD_QUARTILE": 3,
        "FOURTH_QUARTILE": 4,
    }
    days: list[dict] = []
    for w in body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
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
    req = urllib.request.Request(url, headers={"User-Agent": "bhavikpatil15-planet-generator"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return [
        {"date": d["date"], "count": int(d["count"]), "level": int(d.get("level", 0))}
        for d in body.get("contributions", [])
    ]


def fetch_repo_commits(username: str, repo: str, token: str | None) -> int | None:
    url = f"https://api.github.com/repos/{username}/{repo}/commits?per_page=100"
    headers = {"User-Agent": "bhavikpatil15-planet-generator"}
    if token:
        headers["Authorization"] = f"bearer {token}"
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            commits = json.loads(resp.read().decode("utf-8"))
        if not isinstance(commits, list):
            return None
        by_user = sum(
            1
            for c in commits
            if ((c.get("author") or {}).get("login") or "").lower() == username.lower()
            or "bhavik" in ((c.get("commit") or {}).get("author") or {}).get("name", "").lower()
        )
        return by_user
    except Exception:
        return None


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
            print(f"[warn] GraphQL failed, using public API: {exc}", file=sys.stderr)
    return fetch_from_public_api(username)


def load_repo_stats(username: str, stats_path: str | None) -> dict[str, int]:
    if stats_path and Path(stats_path).exists():
        return json.loads(Path(stats_path).read_text(encoding="utf-8"))
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    result: dict[str, int] = {}
    for lm in LANDMARKS:
        cnt = fetch_repo_commits(username, lm["repo"], token)
        if cnt is not None:
            result[lm["repo"]] = cnt
    return result


def compute_longest_streak(days: list[dict]) -> int:
    best = 0
    cur = 0
    for d in sorted(days, key=lambda x: x["date"]):
        if d["count"] > 0:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


# --- 3D Vector Math ---
def v_norm(v: tuple[float, float, float]) -> tuple[float, float, float]:
    l = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / l, v[1] / l, v[2] / l)


def v_dot(a: tuple[float, float, float], b: tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_cross(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def rotate_point(x: float, y: float, z: float, yaw_deg: float, pitch_deg: float, tilt_deg: float) -> tuple[float, float, float]:
    # Yaw around Y
    ry = math.radians(yaw_deg)
    x1 = x * math.cos(ry) + z * math.sin(ry)
    z1 = -x * math.sin(ry) + z * math.cos(ry)
    y1 = y
    # Pitch around X
    rx = math.radians(pitch_deg)
    y2 = y1 * math.cos(rx) - z1 * math.sin(rx)
    z2 = y1 * math.sin(rx) + z1 * math.cos(rx)
    x2 = x1
    # Axial tilt around Z (18 deg)
    rz = math.radians(tilt_deg)
    x3 = x2 * math.cos(rz) - y2 * math.sin(rz)
    y3 = x2 * math.sin(rz) + y2 * math.cos(rz)
    return (x3, y3, z2)


def project_3d(v: tuple[float, float, float]) -> tuple[float, float]:
    return (PLANET_CX + v[0], PLANET_CY - v[1])


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def mix_hex(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = hex_rgb(c1)
    r2, g2, b2 = hex_rgb(c2)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def build_starfield(seed: int = 77, count: int = 125) -> str:
    rng = random.Random(seed)
    tints = ["#F0F6FC", "#F0F6FC", "#D5F5FF", "#A5D6FF", "#73D7FF"]
    out: list[str] = []
    for i in range(count):
        x = rng.uniform(18, WIDTH - 18)
        y = rng.uniform(18, HEIGHT - 18)
        # Keep behind planet disk clear
        dx, dy = x - PLANET_CX, y - PLANET_CY
        if dx * dx + dy * dy < (PLANET_R + 36) ** 2:
            continue
        r = rng.choices([0.6, 0.95, 1.35, 1.75], weights=[58, 26, 12, 4])[0]
        op = rng.uniform(0.18, 0.78)
        c = rng.choice(tints)
        if i % 8 == 0:
            dur = rng.uniform(4.8, 9.2)
            begin = rng.uniform(0.0, 5.5)
            out.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{c}" opacity="{op:.2f}">'
                f'<animate attributeName="opacity" values="{op:.2f};{min(0.95, op*1.3):.2f};{max(0.08, op*0.3):.2f};{op:.2f}" '
                f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/></circle>'
            )
        else:
            out.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{c}" opacity="{op:.2f}"/>')
    return "\n".join(out)


def lat_lon_vec(lat_deg: float, lon_deg: float) -> tuple[float, float, float]:
    la = math.radians(lat_deg)
    lo = math.radians(lon_deg)
    return (math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo))


def build_grid_arcs(yaw: float, pitch: float, tilt: float) -> str:
    arcs: list[str] = []
    # Latitude parallels
    for lat in (-60, -30, 0, 30, 60):
        pts: list[str] = []
        for lon_i in range(-180, 181, 6):
            vx, vy, vz = lat_lon_vec(lat, lon_i)
            rx, ry, rz = rotate_point(vx, vy, vz, yaw, pitch, tilt)
            if rz > 0.0:
                px, py = project_3d((rx * PLANET_R, ry * PLANET_R, rz * PLANET_R))
                pts.append(f"{px:.1f},{py:.1f}")
            elif len(pts) >= 2:
                arcs.append(f'    <polyline points="{" ".join(pts)}" fill="none" stroke="#399BFF" stroke-width="0.6" opacity="0.16"/>')
                pts = []
            else:
                pts = []
        if len(pts) >= 2:
            arcs.append(f'    <polyline points="{" ".join(pts)}" fill="none" stroke="#399BFF" stroke-width="0.6" opacity="0.16"/>')
    # Longitude meridians
    for lon in range(-150, 181, 30):
        pts = []
        for lat_i in range(-84, 85, 6):
            vx, vy, vz = lat_lon_vec(lat_i, lon)
            rx, ry, rz = rotate_point(vx, vy, vz, yaw, pitch, tilt)
            if rz > 0.0:
                px, py = project_3d((rx * PLANET_R, ry * PLANET_R, rz * PLANET_R))
                pts.append(f"{px:.1f},{py:.1f}")
            elif len(pts) >= 2:
                arcs.append(f'    <polyline points="{" ".join(pts)}" fill="none" stroke="#399BFF" stroke-width="0.6" opacity="0.14"/>')
                pts = []
            else:
                pts = []
        if len(pts) >= 2:
            arcs.append(f'    <polyline points="{" ".join(pts)}" fill="none" stroke="#399BFF" stroke-width="0.6" opacity="0.14"/>')
    return "\n".join(arcs)


def build_orbit_arc(rx: float, ry: float, tilt_deg: float, start_deg: float, end_deg: float, steps: int = 90) -> str:
    tr = math.radians(tilt_deg)
    ct, st = math.cos(tr), math.sin(tr)
    pts = []
    for i in range(steps + 1):
        t = math.radians(start_deg + (end_deg - start_deg) * (i / steps))
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        px = PLANET_CX + ex * ct - ey * st
        py = PLANET_CY + ex * st + ey * ct
        pts.append(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}")
    return " ".join(pts)


def build_svg(
    days: list[dict],
    repo_stats: dict[str, int],
    username: str,
    yaw_deg: float = 48.0,
    sat_angle_deg: float = 35.0,
    static_sat: bool = False,
) -> str:
    if not days:
        raise ValueError("Contribution dataset is empty")

    rng = random.Random(99)
    days = sorted(days, key=lambda d: d["date"])
    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)
    longest_streak = compute_longest_streak(days)
    peak_day = max(days, key=lambda d: d["count"])
    max_count = max(peak_day["count"], 1)

    pitch_deg, tilt_deg = -34.0, -17.5
    light_dir = v_norm((-0.52, 0.44, 0.73))
    cam_dir = (0.0, 0.0, 1.0)

    # Map every real calendar day onto a Fibonacci sphere (N = len(days))
    n_days = len(days)
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))

    # Ensure active days cluster noticeably across the visible hemisphere while preserving deterministic mapping
    cells = []
    for i, d in enumerate(days):
        # y spans from +0.86 to -0.86 (keeping poles graceful)
        y = 0.86 - (i / max(n_days - 1, 1)) * 1.72
        rad = math.sqrt(max(0.0, 1.0 - y * y))
        theta = golden_angle * i
        ux = math.cos(theta) * rad
        uz = math.sin(theta) * rad
        n_rot = v_norm(rotate_point(ux, y, uz, yaw_deg, pitch_deg, tilt_deg))
        if n_rot[2] <= -0.05:
            continue
        cells.append((n_rot, d))

    # Strict back-to-front depth sort (ascending z)
    cells.sort(key=lambda item: item[0][2])

    tile_svg: list[str] = []
    peak_beacon_svg = ""
    peak_anchor: tuple[float, float] | None = None

    for n_vec, d in cells:
        count = d["count"]
        level = d["level"]
        if count > 0 and level == 0:
            ratio = count / max_count
            level = 1 if ratio < 0.25 else (2 if ratio < 0.5 else (3 if ratio < 0.78 else 4))

        # Local tangent frame on the sphere surface
        ref = (0.0, 1.0, 0.0) if abs(n_vec[1]) < 0.85 else (1.0, 0.0, 0.0)
        t1 = v_norm(v_cross(ref, n_vec))
        t2 = v_norm(v_cross(n_vec, t1))

        # Base lighting & atmospheric Fresnel rim
        ndotl = max(0.0, v_dot(n_vec, light_dir))
        fresnel = max(0.0, 1.0 - max(0.0, n_vec[2])) ** 2.6

        half_s = 15.0 if count == 0 else 11.4
        base_r = PLANET_R
        corners_local = [(-half_s, -half_s), (half_s, -half_s), (half_s, half_s), (-half_s, half_s)]

        def world_pt(u: float, v: float, r_len: float) -> tuple[float, float, float]:
            return (
                n_vec[0] * r_len + t1[0] * u + t2[0] * v,
                n_vec[1] * r_len + t1[1] * u + t2[1] * v,
                n_vec[2] * r_len + t1[2] * u + t2[2] * v,
            )

        base_3d = [world_pt(u, v, base_r) for u, v in corners_local]
        base_2d = [project_3d(p) for p in base_3d]
        title = f"{d['date']}: {count} contribution{'s' if count != 1 else ''}"

        if count <= 0:
            # Dark machined graphite surface facet with directional light & cyan rim hint
            base_col = mix_hex("#080F1C", "#1A2C47", 0.22 + 0.65 * ndotl)
            rim_col = mix_hex(base_col, "#73D7FF", fresnel * 0.42)
            pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in base_2d)
            tile_svg.append(
                f'    <polygon points="{pts_str}" fill="{rim_col}" stroke="#1E3557" stroke-width="0.5" opacity="0.86"><title>{title}</title></polygon>'
            )
            continue

        # Extruded crystalline tower shooting radially outward along surface normal
        norm_h = math.sqrt(count / max_count)
        height = 18.0 + norm_h * 92.0
        top_3d = [world_pt(u * 0.84, v * 0.84, base_r + height) for u, v in corners_local]
        top_2d = [project_3d(p) for p in top_3d]

        palette = {
            1: ("#123C83", "#2563EB", "#399BFF"),
            2: ("#1D4ED8", "#399BFF", "#73D7FF"),
            3: ("#2563EB", "#58B4FF", "#C2F5FF"),
            4: ("#399BFF", "#73D7FF", "#E6FAFF"),
        }[level]

        dark_c, mid_c, bright_c = palette

        # Draw only visible extruded side faces (normal facing camera)
        faces_svg = []
        for idx in range(4):
            nxt = (idx + 1) % 4
            b0, b1 = base_3d[idx], base_3d[nxt]
            t1_p, t0_p = top_3d[nxt], top_3d[idx]
            edge1 = (b1[0] - b0[0], b1[1] - b0[1], b1[2] - b0[2])
            edge2 = (t0_p[0] - b0[0], t0_p[1] - b0[1], t0_p[2] - b0[2])
            fn = v_norm(v_cross(edge1, edge2))
            if v_dot(fn, cam_dir) < -0.02:
                continue
            f_light = max(0.0, v_dot(fn, light_dir))
            f_col = mix_hex(dark_c, mid_c, 0.25 + 0.75 * f_light)
            p_str = " ".join(
                f"{p[0]:.1f},{p[1]:.1f}" for p in (base_2d[idx], base_2d[nxt], top_2d[nxt], top_2d[idx])
            )
            faces_svg.append(f'<polygon points="{p_str}" fill="{f_col}" stroke="{bright_c}" stroke-width="0.35" stroke-opacity="0.45"/>')

        # Illuminated crystalline cap
        cap_col = mix_hex(mid_c, bright_c, 0.48 + 0.52 * ndotl)
        cap_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in top_2d)
        breath = ""
        if level >= 2:
            dur = rng.uniform(4.8, 8.6)
            beg = rng.uniform(0.0, 4.5)
            breath = (
                f'<polygon points="{cap_str}" fill="#E6FAFF" opacity="0.16">'
                f'<animate attributeName="opacity" values="0.06;0.34;0.06" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/></polygon>'
            )

        tile_svg.append(
            f'    <g><title>{title}</title>{"".join(faces_svg)}'
            f'<polygon points="{cap_str}" fill="{cap_col}" stroke="#E6FAFF" stroke-width="0.6" stroke-opacity="0.82"/>'
            f'{breath}</g>'
        )

        if d["date"] == peak_day["date"]:
            # Delicate beacon shooting radially outward from peak skyscraper
            tip_3d = world_pt(0, 0, base_r + height + 108)
            base_tip_3d = world_pt(0, 0, base_r + height)
            p_start = project_3d(base_tip_3d)
            p_end = project_3d(tip_3d)
            peak_anchor = p_start
            peak_beacon_svg = f"""
    <!-- Peak Contribution Radial Zenith Beacon -->
    <g>
      <line x1="{p_start[0]:.1f}" y1="{p_start[1]:.1f}" x2="{p_end[0]:.1f}" y2="{p_end[1]:.1f}" stroke="#73D7FF" stroke-width="6" stroke-linecap="round" opacity="0.26" filter="url(#softGlow)">
        <animate attributeName="opacity" values="0.18;0.38;0.18" dur="5.2s" repeatCount="indefinite"/>
      </line>
      <line x1="{p_start[0]:.1f}" y1="{p_start[1]:.1f}" x2="{p_end[0]:.1f}" y2="{p_end[1]:.1f}" stroke="#D5F5FF" stroke-width="1.6" stroke-linecap="round" opacity="0.92">
        <animate attributeName="opacity" values="0.68;1;0.68" dur="5.2s" repeatCount="indefinite"/>
      </line>
      <circle cx="{p_start[0]:.1f}" cy="{p_start[1]:.1f}" r="4" fill="#FFFFFF"/>
    </g>"""

    # Project Landmarks with clean technical elbow connectors & real verified commit counts
    annotations_svg: list[str] = []
    for lm in LANDMARKS:
        vx, vy, vz = lat_lon_vec(lm["lat"], lm["lon"])
        # Anchor directly on planet surface using same axial tilt
        rx, ry, rz = rotate_point(vx, vy, vz, 0.0, 14.0, tilt_deg)
        if rz <= 0.05:
            continue
        ax, ay = project_3d((rx * PLANET_R, ry * PLANET_R, rz * PLANET_R))
        commits = repo_stats.get(lm["repo"], 0)
        commit_txt = f"{commits} commit{'s' if commits != 1 else ''}" if commits > 0 else "Active repo"
        is_feat = lm["featured"]
        sy = lm["slot_y"]

        if lm["side"] == "left":
            lx = 112
            elbow_x = 468
            tx_anchor = "start"
            line_end_x = 348
        else:
            lx = 1688
            elbow_x = 1332
            tx_anchor = "end"
            line_end_x = 1452

        stroke_c = "#73D7FF" if is_feat else "#399BFF"
        name_c = "#F0F6FC" if is_feat else "#C9D1D9"
        accent_op = "0.85" if is_feat else "0.48"
        dot_r = "4.8" if is_feat else "3.4"

        annotations_svg.append(f"""
    <g>
      <polyline points="{ax:.1f},{ay:.1f} {elbow_x},{sy} {line_end_x},{sy}" fill="none" stroke="{stroke_c}" stroke-width="{'1.25' if is_feat else '0.9'}" opacity="{accent_op}"/>
      <circle cx="{ax:.1f}" cy="{ay:.1f}" r="{dot_r}" fill="#D5F5FF" stroke="{stroke_c}" stroke-width="1.2"/>
      <circle cx="{ax:.1f}" cy="{ay:.1f}" r="{float(dot_r) + 4.5:.1f}" fill="none" stroke="#73D7FF" stroke-width="0.7" opacity="0.45">
        <animate attributeName="r" values="{float(dot_r)+2:.1f};{float(dot_r)+9:.1f};{float(dot_r)+2:.1f}" dur="4.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.6;0;0.6" dur="4.2s" repeatCount="indefinite"/>
      </circle>
      <text x="{lx}" y="{sy - 8}" text-anchor="{tx_anchor}" fill="{stroke_c}" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10.5" font-weight="600" letter-spacing="1.8">{lm["idx"]} /</text>
      <text x="{lx}" y="{sy + 14}" text-anchor="{tx_anchor}" fill="{name_c}" font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif" font-size="{'16.5' if is_feat else '14'}" font-weight="{'700' if is_feat else '600'}" letter-spacing="1.1">{lm["name"]}</text>
      <text x="{lx}" y="{sy + 33}" text-anchor="{tx_anchor}" fill="#8B949E" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5">{commit_txt} authored</text>
    </g>""")

    # Elliptical satellite orbit tilted ~30 degrees (split back/front for true occlusion!)
    orbit_rx, orbit_ry, orbit_tilt = 382.0, 114.0, -28.0
    orbit_back = build_orbit_arc(orbit_rx, orbit_ry, orbit_tilt, 180, 360)
    orbit_front = build_orbit_arc(orbit_rx, orbit_ry, orbit_tilt, 0, 180)
    orbit_full = build_orbit_arc(orbit_rx, orbit_ry, orbit_tilt, 0, 360, steps=150) + " Z"

    # Satellite position for exact multi-frame 3D occlusion rendering
    sat_rad = math.radians(sat_angle_deg)
    orbit_tr = math.radians(orbit_tilt)
    s_ex, s_ey = orbit_rx * math.cos(sat_rad), orbit_ry * math.sin(sat_rad)
    sat_px = PLANET_CX + s_ex * math.cos(orbit_tr) - s_ey * math.sin(orbit_tr)
    sat_py = PLANET_CY + s_ex * math.sin(orbit_tr) + s_ey * math.cos(orbit_tr)
    sat_in_front = math.sin(sat_rad) >= 0
    sat_scale = 0.86 + 0.24 * math.sin(sat_rad)
    sat_markup = f"""      <rect x="-24" y="-4.2" width="15" height="8.4" rx="1" fill="#123C83" stroke="#73D7FF" stroke-width="0.75"/>
      <line x1="-19" y1="-4.2" x2="-19" y2="4.2" stroke="#D5F5FF" stroke-width="0.55" opacity="0.7"/>
      <line x1="-14" y1="-4.2" x2="-14" y2="4.2" stroke="#D5F5FF" stroke-width="0.55" opacity="0.7"/>
      <rect x="9" y="-4.2" width="15" height="8.4" rx="1" fill="#123C83" stroke="#73D7FF" stroke-width="0.75"/>
      <line x1="14" y1="-4.2" x2="14" y2="4.2" stroke="#D5F5FF" stroke-width="0.55" opacity="0.7"/>
      <line x1="19" y1="-4.2" x2="19" y2="4.2" stroke="#D5F5FF" stroke-width="0.55" opacity="0.7"/>
      <line x1="-9" y1="0" x2="-5.5" y2="0" stroke="#D5F5FF" stroke-width="1.1"/>
      <line x1="5.5" y1="0" x2="9" y2="0" stroke="#D5F5FF" stroke-width="1.1"/>
      <rect x="-5.5" y="-5" width="11" height="10" rx="1.6" fill="#DCE6F2" stroke="#080F1C" stroke-width="0.7"/>
      <rect x="-2.8" y="-2.4" width="5.6" height="4.8" rx="0.6" fill="#399BFF"/>
      <line x1="0" y1="5" x2="0" y2="8.5" stroke="#D5F5FF" stroke-width="0.8"/>
      <circle cx="0" cy="-8" r="1.5" fill="#73D7FF"/>"""
    sat_back_svg = f'    <g transform="translate({sat_px:.1f},{sat_py:.1f}) rotate({orbit_tilt}) scale({sat_scale:.2f})" opacity="0.85">\n{sat_markup}\n    </g>' if (static_sat and not sat_in_front) else ""
    sat_front_svg = (
        f'    <g transform="translate({sat_px:.1f},{sat_py:.1f}) rotate({orbit_tilt}) scale({sat_scale:.2f})" opacity="0.98">\n{sat_markup}\n    </g>'
        if (static_sat and sat_in_front)
        else (
            "" if static_sat else f"""    <g opacity="0.96">
      <animateMotion dur="22s" begin="-4s" repeatCount="indefinite" rotate="auto" path="{orbit_full}"/>
{sat_markup}
    </g>"""
        )
    )

    stars_svg = build_starfield(seed=77, count=125)
    grid_svg = build_grid_arcs(yaw_deg, pitch_deg, tilt_deg)
    updated = dt.date.today().isoformat()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="planetTitle planetDesc">
  <title id="planetTitle">The Contribution Planet — {username}</title>
  <desc id="planetDesc">3D mathematically projected spherical planet displaying {total} real GitHub contributions across {active_days} active days, longest streak {longest_streak}, peak {peak_day["count"]} on {peak_day["date"]}, with orbiting satellite and verified repository landmarks.</desc>
  <defs>
    <clipPath id="pClip"><rect width="{WIDTH}" height="{HEIGHT}" rx="16" ry="16"/></clipPath>
    <clipPath id="globeClip"><circle cx="{PLANET_CX}" cy="{PLANET_CY}" r="{PLANET_R + 1}"/></clipPath>

    <radialGradient id="spaceGrad" cx="50%" cy="46%" r="64%">
      <stop offset="0%" stop-color="#0B162C"/>
      <stop offset="48%" stop-color="#050A14"/>
      <stop offset="100%" stop-color="#03060C"/>
    </radialGradient>

    <radialGradient id="atmoOuter" cx="50%" cy="50%" r="50%">
      <stop offset="68%" stop-color="#399BFF" stop-opacity="0"/>
      <stop offset="82%" stop-color="#399BFF" stop-opacity="0.22"/>
      <stop offset="92%" stop-color="#73D7FF" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#03060C" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="planetSphere" cx="34%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#1A3561"/>
      <stop offset="38%" stop-color="#101D30"/>
      <stop offset="76%" stop-color="#080F1C"/>
      <stop offset="100%" stop-color="#040812"/>
    </radialGradient>

    <radialGradient id="planetRim" cx="50%" cy="50%" r="50%">
      <stop offset="82%" stop-color="#73D7FF" stop-opacity="0"/>
      <stop offset="95%" stop-color="#399BFF" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#D5F5FF" stop-opacity="0.62"/>
    </radialGradient>

    <linearGradient id="scanSweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#73D7FF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#D5F5FF" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#73D7FF" stop-opacity="0"/>
    </linearGradient>

    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="8"/>
    </filter>
  </defs>

  <g clip-path="url(#pClip)">
    <!-- Deep Space Canvas -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="#03060C"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#spaceGrad)"/>

    <!-- Ambient Twinkling Starfield -->
    <g id="stars">
{stars_svg}
    </g>

    <!-- Aerospace Heading -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif" text-anchor="middle">
      <text x="900" y="62" fill="#F0F6FC" font-size="22" font-weight="600" letter-spacing="6.5">CONTRIBUTION UNIVERSE</text>
      <text x="900" y="88" fill="#8B949E" font-size="11.5" font-weight="500" letter-spacing="3.8">365 DAYS OF DEVELOPMENT</text>
    </g>

    <!-- Rear Orbital Path (behind planet for true 3D occlusion) -->
    <path d="{orbit_back}" fill="none" stroke="#73D7FF" stroke-width="1" stroke-dasharray="3 5" opacity="0.28"/>
{sat_back_svg}

    <!-- Atmospheric Halo -->
    <circle cx="{PLANET_CX}" cy="{PLANET_CY}" r="{PLANET_R + 74}" fill="url(#atmoOuter)">
      <animate attributeName="opacity" values="0.82;1;0.82" dur="9s" repeatCount="indefinite"/>
    </circle>

    <!-- Planet Base Sphere -->
    <circle cx="{PLANET_CX}" cy="{PLANET_CY}" r="{PLANET_R}" fill="url(#planetSphere)"/>

    <!-- Fine Spherical Latitude / Longitude Grid -->
    <g clip-path="url(#globeClip)">
{grid_svg}
      <!-- Subtle Atmospheric Scan Wave -->
      <rect x="{PLANET_CX - PLANET_R - 140}" y="{PLANET_CY - PLANET_R}" width="110" height="{PLANET_R * 2}" fill="url(#scanSweep)" transform="skewX(-18)">
        <animate attributeName="x" values="{PLANET_CX - PLANET_R - 160};{PLANET_CX + PLANET_R + 180};{PLANET_CX + PLANET_R + 180}" keyTimes="0;0.58;1" dur="16s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- 3D Fibonacci Sphere Tiles & Radial Extruded Contribution Cities -->
    <g id="planet-tiles">
{chr(10).join(tile_svg)}
    </g>

    <!-- Subtle Fresnel Atmospheric Rim Overlay -->
    <circle cx="{PLANET_CX}" cy="{PLANET_CY}" r="{PLANET_R}" fill="url(#planetRim)" pointer-events="none"/>
    <circle cx="{PLANET_CX}" cy="{PLANET_CY}" r="{PLANET_R}" fill="none" stroke="#73D7FF" stroke-width="1.2" opacity="0.45"/>

    {peak_beacon_svg}

    <!-- Front Orbital Path -->
    <path d="{orbit_front}" fill="none" stroke="#73D7FF" stroke-width="1.15" opacity="0.48"/>

    <!-- Detailed Orbiting Telemetry Satellite -->
{sat_front_svg}

    <!-- Fixed Scientific Project Landmark Callouts -->
    <g id="project-landmarks">
{chr(10).join(annotations_svg)}
    </g>

    <!-- Bottom Balanced Statistics Bar -->
    <line x1="120" y1="752" x2="1680" y2="752" stroke="#1E2C42" stroke-width="1"/>
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif" text-anchor="middle">
      <text x="340" y="794" fill="#8B949E" font-size="11" font-weight="600" letter-spacing="2.4">TOTAL CONTRIBUTIONS</text>
      <text x="340" y="838" fill="#F0F6FC" font-size="38" font-weight="700">{total:,}</text>

      <line x1="528" y1="776" x2="528" y2="844" stroke="#1E2C42" stroke-width="1"/>

      <text x="716" y="794" fill="#8B949E" font-size="11" font-weight="600" letter-spacing="2.4">ACTIVE DAYS</text>
      <text x="716" y="838" fill="#F0F6FC" font-size="38" font-weight="700">{active_days:,}</text>

      <line x1="900" y1="776" x2="900" y2="844" stroke="#1E2C42" stroke-width="1"/>

      <text x="1084" y="794" fill="#8B949E" font-size="11" font-weight="600" letter-spacing="2.4">LONGEST STREAK</text>
      <text x="1084" y="838" fill="#F0F6FC" font-size="38" font-weight="700">{longest_streak:,}d</text>

      <line x1="1272" y1="776" x2="1272" y2="844" stroke="#1E2C42" stroke-width="1"/>

      <text x="1460" y="794" fill="#8B949E" font-size="11" font-weight="600" letter-spacing="2.4">PEAK CONTRIBUTIONS</text>
      <text x="1460" y="838" fill="#73D7FF" font-size="38" font-weight="700">{peak_day["count"]:,}</text>
    </g>

    <!-- Quiet Footer & Intensity Legend -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="10.5" fill="#6E7E96" letter-spacing="1.2">
      <text x="96" y="878">UPDATED {updated} · LIVE DATA FOR @{username.upper()}</text>
      <text x="1592" y="878" text-anchor="end">LESS</text>
      <rect x="1604" y="868" width="11" height="11" rx="2.5" fill="#101D30" stroke="#1E3557" stroke-width="0.6"/>
      <rect x="1620" y="868" width="11" height="11" rx="2.5" fill="#123C83"/>
      <rect x="1636" y="868" width="11" height="11" rx="2.5" fill="#2563EB"/>
      <rect x="1652" y="868" width="11" height="11" rx="2.5" fill="#399BFF"/>
      <rect x="1668" y="868" width="11" height="11" rx="2.5" fill="#73D7FF"/>
      <rect x="1684" y="868" width="11" height="11" rx="2.5" fill="#D5F5FF"/>
      <text x="1704" y="878">MORE</text>
    </g>
  </g>

  <rect x="0.75" y="0.75" width="{WIDTH - 1.5}" height="{HEIGHT - 1.5}" rx="16" ry="16" fill="none" stroke="#1F2D42" stroke-width="1.2"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate The Contribution Planet 3D SVG.")
    parser.add_argument("--username", default=DEFAULT_USER)
    parser.add_argument("--input", default=None, help="Optional local contributions JSON file")
    parser.add_argument("--repo-stats", default=None, help="Optional local JSON mapping repo->commits")
    parser.add_argument("--output", default=str(DEFAULT_OUT))
    parser.add_argument("--yaw", type=float, default=48.0, help="Planet rotation yaw in degrees")
    parser.add_argument("--sat-angle", type=float, default=35.0, help="Satellite orbital angle in degrees")
    parser.add_argument("--static-sat", action="store_true", help="Render satellite at fixed angle for frame capture")
    args = parser.parse_args()

    try:
        days = load_contributions(args.username, args.input)
        repo_stats = load_repo_stats(args.username, args.repo_stats)
        svg = build_svg(days, repo_stats, args.username, yaw_deg=args.yaw, sat_angle_deg=args.sat_angle, static_sat=args.static_sat)
    except Exception as exc:
        print(f"[error] Failed to generate Contribution Planet: {exc}", file=sys.stderr)
        return 1

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(svg, encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes) — {sum(d['count'] for d in days)} contributions, {len(days)} days")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
