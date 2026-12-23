#!/usr/bin/env python3
"""Generate the 3 selected project card SVGs in Cosmic Minimalism style.

Outputs (all exact 400x240, viewBox="0 0 400 240", identical framing):
  - assets/rocket-landing.svg
  - assets/vega-os.svg
  - assets/chess-engine.svg
"""

import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

W, H = 400, 240


def generate_rocket_landing() -> None:
    rng = random.Random(101)
    stars = []
    for _ in range(52):
        x = rng.uniform(10, W - 10)
        y = rng.uniform(8, 150)
        r = rng.choices([0.45, 0.7, 1.0], weights=[62, 28, 10])[0]
        op = rng.uniform(0.22, 0.78)
        stars.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="#E6EDF3" opacity="{op:.2f}"/>')

    # Lunar/planetary distant horizon silhouette
    horizon = (
        "M 0 184 Q 42 174 84 180 T 165 178 Q 200 182 238 179 T 325 174 Q 368 172 400 180 "
        f"L {W} {H} L 0 {H} Z"
    )
    mid_ridge = (
        "M 0 198 Q 62 189 124 195 T 250 193 Q 330 188 400 196 "
        f"L {W} {H} L 0 {H} Z"
    )

    # Parabolic descent trajectory from upper-left to landing pad at (200, 186)
    traj_pts = []
    for i in range(41):
        t = i / 40.0
        px = 58 + 142 * t
        py = 26 + 150 * (t ** 1.38)
        traj_pts.append(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}")
    traj_d = " ".join(traj_pts)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Rocket Landing PPO">
  <defs>
    <clipPath id="rClip"><rect width="{W}" height="{H}" rx="12" ry="12"/></clipPath>
    <linearGradient id="rSky" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050810"/>
      <stop offset="68%" stop-color="#091322"/>
      <stop offset="100%" stop-color="#0E1A2B"/>
    </linearGradient>
    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#8B949E" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="earthSmall" cx="35%" cy="30%" r="72%">
      <stop offset="0%" stop-color="#9BA8B7"/>
      <stop offset="48%" stop-color="#4B5563"/>
      <stop offset="86%" stop-color="#141923"/>
      <stop offset="100%" stop-color="#050810"/>
    </radialGradient>
    <linearGradient id="hull" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#6E7681"/>
      <stop offset="32%" stop-color="#F0F6FC"/>
      <stop offset="62%" stop-color="#C9D1D9"/>
      <stop offset="100%" stop-color="#30363D"/>
    </linearGradient>
    <linearGradient id="plumeCore" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="28%" stop-color="#FFE4A3"/>
      <stop offset="65%" stop-color="#F2994A" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="#388BFD" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="plumeDust" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#F2C98A" stop-opacity="0.48"/>
      <stop offset="48%" stop-color="#79C0FF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="groundGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1D2633"/>
      <stop offset="100%" stop-color="#090D14"/>
    </linearGradient>
    <linearGradient id="cardFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050810" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0.92"/>
    </linearGradient>
    <filter id="pGlow" x="-50%" y="-30%" width="200%" height="160%">
      <feGaussianBlur stdDeviation="4.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <g clip-path="url(#rClip)">
    <rect width="{W}" height="{H}" fill="url(#rSky)"/>
    <!-- Subtle Stars -->
{chr(10).join(stars)}

    <!-- Subtle Distant Moon -->
    <circle cx="322" cy="64" r="46" fill="url(#moonGlow)"/>
    <circle cx="322" cy="64" r="24" fill="url(#earthSmall)" opacity="0.85"/>

    <!-- Engineering Reference Grid (ultra-subtle) -->
    <g stroke="#30363D" stroke-width="0.5" opacity="0.28">
      <line x1="28" y1="42" x2="28" y2="180"/>
      <line x1="24" y1="62" x2="32" y2="62"/>
      <line x1="24" y1="98" x2="32" y2="98"/>
      <line x1="24" y1="134" x2="32" y2="134"/>
      <line x1="24" y1="170" x2="32" y2="170"/>
    </g>

    <!-- Descent Trajectory Curve -->
    <path d="{traj_d}" fill="none" stroke="#79C0FF" stroke-width="1" stroke-dasharray="3 4" opacity="0.48"/>
    <circle cx="58" cy="26" r="2.2" fill="#79C0FF" opacity="0.65"/>
    <circle cx="109" cy="65" r="1.6" fill="#79C0FF" opacity="0.5"/>
    <circle cx="154" cy="116" r="1.6" fill="#79C0FF" opacity="0.5"/>

    <!-- Terrain Layers -->
    <path d="{horizon}" fill="#141B26" opacity="0.92"/>
    <path d="{mid_ridge}" fill="url(#groundGrad)"/>
    <path d="M 0 184 Q 42 174 84 180 T 165 178 Q 200 182 238 179 T 325 174 Q 368 172 400 180" fill="none" stroke="#30363D" stroke-width="0.7" opacity="0.6"/>

    <!-- Landing Pad Target -->
    <ellipse cx="200" cy="189" rx="54" ry="7" fill="url(#plumeDust)"/>
    <ellipse cx="200" cy="190" rx="34" ry="3.8" fill="none" stroke="#388BFD" stroke-width="0.9" opacity="0.52"/>
    <line x1="164" y1="190" x2="236" y2="190" stroke="#79C0FF" stroke-width="0.7" opacity="0.42"/>

    <!-- Propulsive Plume -->
    <g filter="url(#pGlow)">
      <path d="M 193 139 Q 200 178 207 139 Z" fill="url(#plumeCore)" opacity="0.92">
        <animate attributeName="opacity" values="0.82;1;0.85;0.96;0.82" dur="1.4s" repeatCount="indefinite"/>
      </path>
      <path d="M 196.5 139 Q 200 164 203.5 139 Z" fill="#FFFFFF" opacity="0.92"/>
    </g>

    <!-- Reusable Orbital Booster (Vector Engineering Illustration) -->
    <g transform="translate(200, 96)">
      <!-- Grid fins -->
      <rect x="-12.5" y="-26" width="4" height="3.2" rx="0.5" fill="#484F58"/>
      <rect x="8.5" y="-26" width="4" height="3.2" rx="0.5" fill="#484F58"/>
      <!-- Landing legs deployed -->
      <path d="M -8 24 L -26 52 L -23 53.5 L -6.5 34 Z" fill="#2D333B" stroke="#6E7681" stroke-width="0.5"/>
      <path d="M 8 24 L 26 52 L 23 53.5 L 6.5 34 Z" fill="#2D333B" stroke="#6E7681" stroke-width="0.5"/>
      <line x1="-8" y1="38" x2="-19" y2="41" stroke="#6E7681" stroke-width="0.8"/>
      <line x1="8" y1="38" x2="19" y2="41" stroke="#6E7681" stroke-width="0.8"/>
      <!-- Booster nose / interstage -->
      <path d="M -8 -29 Q 0 -54 8 -29 Z" fill="url(#hull)"/>
      <!-- Fuselage -->
      <rect x="-8.5" y="-29" width="17" height="68" rx="1" fill="url(#hull)"/>
      <!-- Subtle panel lines & dark interstage band -->
      <rect x="-8.5" y="-27" width="17" height="7" fill="#161B22" opacity="0.88"/>
      <line x1="-8.5" y1="4" x2="8.5" y2="4" stroke="#6E7681" stroke-width="0.5" opacity="0.7"/>
      <line x1="-8.5" y1="31" x2="8.5" y2="31" stroke="#161B22" stroke-width="1.2" opacity="0.85"/>
      <circle cx="0" cy="14" r="1.6" fill="#388BFD" opacity="0.75"/>
      <!-- Engine nozzle -->
      <path d="M -5 39 L -7 44 L 7 44 L 5 39 Z" fill="#1F242C" stroke="#6E7681" stroke-width="0.5"/>
    </g>

    <!-- Quiet Telemetry Readout -->
    <g font-family="ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace" font-size="7.5" fill="#6E7681" letter-spacing="0.8">
      <text x="36" y="65">ALT 142m</text>
      <text x="36" y="101">VZ -4.8</text>
      <text x="36" y="137">PPO v2</text>
    </g>

    <!-- Bottom Fade for Clean Integration -->
    <rect x="0" y="182" width="{W}" height="58" fill="url(#cardFade)"/>
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <text x="18" y="213" fill="#F0F6FC" font-size="13.5" font-weight="600" letter-spacing="0.2">Rocket Landing PPO</text>
      <text x="18" y="229" fill="#8B949E" font-size="10.2" letter-spacing="0.15">Reinforcement learning · Autonomous descent</text>
    </g>
    <text x="382" y="220" text-anchor="end" fill="#79C0FF" font-family="ui-monospace, Menlo, monospace" font-size="9.5" opacity="0.78">01</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""
    (ASSETS / "rocket-landing.svg").write_text(svg, encoding="utf-8")


def generate_vega_os() -> None:
    paths = []
    # Smooth mathematically generated harmonic blue wave ribbon family
    num_curves = 18
    for i in range(num_curves):
        t = i / (num_curves - 1)
        phase = t * 1.48 - 0.74
        amp1 = 36 + 18 * math.sin(t * math.pi)
        amp2 = 12 * math.cos(t * math.pi * 1.6)
        y_center = 104 + (t - 0.5) * 44
        pts = []
        steps = 72
        for s in range(steps + 1):
            u = s / steps
            x = -12 + u * (W + 24)
            # Gaussian envelope keeps edges serene and center luminous
            env = math.exp(-((u - 0.52) ** 2) / 0.19)
            y = (
                y_center
                + amp1 * math.sin(u * math.pi * 2.15 + phase) * (0.45 + 0.55 * env)
                + amp2 * math.sin(u * math.pi * 4.3 - phase * 0.8) * env
                - 18 * (u - 0.5)
            )
            pts.append(f"{'M' if s == 0 else 'L'} {x:.1f} {y:.1f}")
        d = " ".join(pts)
        opacity = 0.08 + 0.58 * math.sin(t * math.pi) ** 1.4
        width = 0.75 + 1.15 * math.sin(t * math.pi) ** 2
        color = "#A5D6FF" if 0.42 < t < 0.58 else ("#79C0FF" if 0.28 < t < 0.72 else "#388BFD")
        paths.append(
            f'    <path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.2f}" opacity="{opacity:.2f}"/>'
        )

    # Filled translucent wave ribbons for silky depth
    def filled_wave(offset: float, amp: float, phase: float) -> str:
        pts = []
        steps = 60
        for s in range(steps + 1):
            u = s / steps
            x = -10 + u * (W + 20)
            y = 104 + offset + amp * math.sin(u * math.pi * 2.1 + phase) - 18 * (u - 0.5)
            pts.append(f"{'M' if s == 0 else 'L'} {x:.1f} {y:.1f}")
        for s in range(steps, -1, -1):
            u = s / steps
            x = -10 + u * (W + 20)
            y = 104 + offset + 30 + (amp * 0.65) * math.sin(u * math.pi * 2.0 + phase + 0.5) - 14 * (u - 0.5)
            pts.append(f"L {x:.1f} {y:.1f}")
        return " ".join(pts) + " Z"

    ribbon1 = filled_wave(-18, 42, -0.35)
    ribbon2 = filled_wave(-2, 34, 0.28)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Vega OS">
  <defs>
    <clipPath id="vClip"><rect width="{W}" height="{H}" rx="12" ry="12"/></clipPath>
    <linearGradient id="vBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050810"/>
      <stop offset="52%" stop-color="#06101F"/>
      <stop offset="100%" stop-color="#0A1A33"/>
    </linearGradient>
    <radialGradient id="vAura" cx="54%" cy="46%" r="52%">
      <stop offset="0%" stop-color="#388BFD" stop-opacity="0.34"/>
      <stop offset="48%" stop-color="#1F6FEB" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="vRib1" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1F6FEB" stop-opacity="0.02"/>
      <stop offset="45%" stop-color="#388BFD" stop-opacity="0.36"/>
      <stop offset="72%" stop-color="#79C0FF" stop-opacity="0.46"/>
      <stop offset="100%" stop-color="#1F6FEB" stop-opacity="0.04"/>
    </linearGradient>
    <linearGradient id="vRib2" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0A1628" stop-opacity="0"/>
      <stop offset="38%" stop-color="#79C0FF" stop-opacity="0.28"/>
      <stop offset="68%" stop-color="#388BFD" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="#0A1628" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="vFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050810" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0.95"/>
    </linearGradient>
    <filter id="vBlur" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="5.5"/>
    </filter>
  </defs>

  <g clip-path="url(#vClip)">
    <rect width="{W}" height="{H}" fill="url(#vBg)"/>
    <rect width="{W}" height="{H}" fill="url(#vAura)"/>

    <!-- Translucent Harmonic Wave Ribbons -->
    <path d="{ribbon1}" fill="url(#vRib1)" filter="url(#vBlur)"/>
    <path d="{ribbon2}" fill="url(#vRib2)" filter="url(#vBlur)"/>

    <!-- Crisp Mathematical Sine Curves -->
    <g>
{chr(10).join(paths)}
    </g>

    <!-- Minimal 4-Point Vega Star Mark -->
    <g transform="translate(24, 24)" opacity="0.88">
      <path d="M 0 -7.5 L 1.6 -1.6 L 7.5 0 L 1.6 1.6 L 0 7.5 L -1.6 1.6 L -7.5 0 L -1.6 -1.6 Z" fill="#A5D6FF"/>
    </g>

    <!-- Bottom Fade for Label -->
    <rect x="0" y="172" width="{W}" height="68" fill="url(#vFade)"/>
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <text x="18" y="213" fill="#F0F6FC" font-size="13.5" font-weight="600" letter-spacing="0.2">Vega OS</text>
      <text x="18" y="229" fill="#8B949E" font-size="10.2" letter-spacing="0.15">Web operating system · Spatial workspace</text>
    </g>
    <text x="382" y="220" text-anchor="end" fill="#79C0FF" font-family="ui-monospace, Menlo, monospace" font-size="9.5" opacity="0.78">02</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""
    (ASSETS / "vega-os.svg").write_text(svg, encoding="utf-8")


def generate_chess_engine() -> None:
    # Project a true perspective 8x8 chessboard floor receding to a horizon
    vx, vy = 200.0, 92.0
    near_y, far_y = 202.0, 134.0
    near_half_w = 240.0

    def project(col: float, row: float) -> tuple[float, float]:
        # row: 0 = far, 1 = near (perspective warp)
        t = (row ** 1.65)
        y = far_y + (near_y - far_y) * t
        scale = (y - vy) / (near_y - vy)
        x = vx + (col - 4.0) * (near_half_w / 4.0) * scale
        return x, y

    squares = []
    for r in range(8):
        r0 = r / 8.0
        r1 = (r + 1) / 8.0
        for c in range(8):
            p1 = project(c, r0)
            p2 = project(c + 1, r0)
            p3 = project(c + 1, r1)
            p4 = project(c, r1)
            is_light = (r + c) % 2 == 0
            fill = "#232A36" if is_light else "#0C1017"
            op = 0.25 + 0.72 * ((r + 1) / 8.0)
            pts = f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}"
            squares.append(f'    <polygon points="{pts}" fill="{fill}" opacity="{op:.2f}"/>')

    # Sculptural minimalist monochrome chess knight silhouette
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Chess Engine">
  <defs>
    <clipPath id="cClip"><rect width="{W}" height="{H}" rx="12" ry="12"/></clipPath>
    <radialGradient id="cSpot" cx="50%" cy="32%" r="62%">
      <stop offset="0%" stop-color="#262E3D" stop-opacity="0.72"/>
      <stop offset="52%" stop-color="#0D1117" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#050810"/>
    </radialGradient>
    <linearGradient id="knightBody" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F0F6FC"/>
      <stop offset="22%" stop-color="#B1BAC4"/>
      <stop offset="54%" stop-color="#3B434E"/>
      <stop offset="86%" stop-color="#161B22"/>
      <stop offset="100%" stop-color="#0B0F16"/>
    </linearGradient>
    <linearGradient id="knightRim" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="45%" stop-color="#C9D1D9" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="#30363D" stop-opacity="0.1"/>
    </linearGradient>
    <radialGradient id="knightShadow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#000000" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#050810" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0.96"/>
    </linearGradient>
    <linearGradient id="cSideFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#050810" stop-opacity="0.9"/>
      <stop offset="22%" stop-color="#050810" stop-opacity="0"/>
      <stop offset="78%" stop-color="#050810" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0.9"/>
    </linearGradient>
  </defs>

  <g clip-path="url(#cClip)">
    <rect width="{W}" height="{H}" fill="#050810"/>
    <rect width="{W}" height="{H}" fill="url(#cSpot)"/>

    <!-- Perspective 8x8 Chessboard -->
    <g>
{chr(10).join(squares)}
    </g>
    <rect x="0" y="128" width="{W}" height="82" fill="url(#cSideFade)"/>

    <!-- Subtle Engine Evaluation Arc -->
    <path d="M 136 164 Q 158 138 180 132" fill="none" stroke="#79C0FF" stroke-width="0.9" stroke-dasharray="2.5 3.5" opacity="0.34"/>
    <circle cx="136" cy="164" r="2.2" fill="#79C0FF" opacity="0.45"/>

    <!-- Grounded Shadow -->
    <ellipse cx="204" cy="172" rx="34" ry="8" fill="url(#knightShadow)"/>

    <!-- Minimalist Monochrome Staunton Knight -->
    <g transform="translate(200, 108) scale(1.06)">
      <!-- Base Pedestal -->
      <path d="M -26 54 L 26 54 C 26 48 22 44 17 42 L -17 42 C -22 44 -26 48 -26 54 Z" fill="url(#knightBody)" stroke="url(#knightRim)" stroke-width="0.7"/>
      <ellipse cx="0" cy="54" rx="26" ry="3.2" fill="#161B22" stroke="#6E7681" stroke-width="0.5"/>
      <!-- Sculpted Knight Head & Neck -->
      <path d="M -16 42
               C -18 28 -10 18 -6 10
               C -10 11 -16 14 -21 15
               C -26 16 -30 12 -29 6
               C -28 1 -20 -8 -14 -17
               C -11 -22 -12 -28 -9 -32
               C -7 -35 -4 -33 -3 -28
               C 0 -30 4 -34 7 -36
               C 9 -32 7 -26 8 -23
               C 18 -17 24 -3 25 14
               C 26 28 22 36 17 42 Z"
            fill="url(#knightBody)" stroke="url(#knightRim)" stroke-width="0.9" stroke-linejoin="round"/>
      <!-- Subtle Mane Ridge Highlight -->
      <path d="M 6 -23 C 15 -16 20 -3 21 13 C 22 25 19 33 14 39" fill="none" stroke="#8B949E" stroke-width="0.9" opacity="0.48"/>
      <!-- Jawline Contour -->
      <path d="M -26 10 C -20 9 -13 6 -6 3" fill="none" stroke="#0D1117" stroke-width="1.1" opacity="0.55"/>
      <!-- Subtle Eye -->
      <ellipse cx="-11" cy="-11" rx="2.1" ry="1.3" transform="rotate(-18 -11 -11)" fill="#050810" opacity="0.78"/>
      <circle cx="-11.6" cy="-11.4" r="0.5" fill="#F0F6FC" opacity="0.75"/>
    </g>

    <!-- Bottom Fade for Label -->
    <rect x="0" y="176" width="{W}" height="64" fill="url(#cFade)"/>
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, sans-serif">
      <text x="18" y="213" fill="#F0F6FC" font-size="13.5" font-weight="600" letter-spacing="0.2">Chess Engine</text>
      <text x="18" y="229" fill="#8B949E" font-size="10.2" letter-spacing="0.15">Alpha-beta search · Game analysis</text>
    </g>
    <text x="382" y="220" text-anchor="end" fill="#79C0FF" font-family="ui-monospace, Menlo, monospace" font-size="9.5" opacity="0.78">03</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""
    (ASSETS / "chess-engine.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    generate_rocket_landing()
    generate_vega_os()
    generate_chess_engine()
    for name in ("rocket-landing.svg", "vega-os.svg", "chess-engine.svg"):
        p = ASSETS / name
        print(f"Wrote {p} ({p.stat().st_size:,} bytes)")
