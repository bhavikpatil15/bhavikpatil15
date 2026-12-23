#!/usr/bin/env python3
"""Generate assets/hero.svg — Cosmic Minimalism hero banner for bhavikpatil15.

Uses authentic public-domain NASA ISS photography (Expedition 30, iss030e010008,
Iberian Peninsula night limb) embedded as base64 JPEG so the SVG is completely
self-contained and renders reliably through GitHub's camo image proxy.
"""

import base64
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EARTH_IMG_PATH = ROOT / "assets" / "earth-limb-nasa.jpg"
OUTPUT_PATH = ROOT / "assets" / "hero.svg"

WIDTH = 1200
HEIGHT = 400


def build_stars(seed: int = 42, count: int = 165) -> str:
    rng = random.Random(seed)
    tints = [
        "#F0F6FC",
        "#F0F6FC",
        "#F0F6FC",
        "#C8E1FF",
        "#A5D6FF",
        "#FFE8CC",
    ]
    elements = []
    for i in range(count):
        x = rng.uniform(12, WIDTH - 12)
        y = rng.uniform(10, HEIGHT - 12)
        # Keep the bright lower-right Earth body slightly sparser
        if x > 640 and y > 260 and rng.random() < 0.72:
            continue
        # Slightly lower density directly behind main text block
        if 40 < x < 620 and 130 < y < 265 and rng.random() < 0.45:
            continue
        r = rng.choices([0.55, 0.85, 1.15, 1.55], weights=[55, 28, 12, 5])[0]
        base_opacity = rng.uniform(0.28, 0.90)
        color = rng.choice(tints)

        if i % 9 == 0:
            dur = rng.uniform(4.2, 8.2)
            begin = rng.uniform(0.0, 5.0)
            lo = max(0.15, base_opacity * 0.35)
            hi = min(1.0, base_opacity * 1.15)
            elements.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{base_opacity:.2f}">'
                f'<animate attributeName="opacity" values="{base_opacity:.2f};{hi:.2f};{lo:.2f};{base_opacity:.2f}" '
                f'dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>'
                f"</circle>"
            )
        else:
            elements.append(
                f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" opacity="{base_opacity:.2f}"/>'
            )
    return "\n".join(elements)


def build_earth_limb_arc(cx: float, cy: float, r: float, deg_start: float, deg_end: float, steps: int = 80) -> str:
    pts = []
    for i in range(steps + 1):
        t = deg_start + (deg_end - deg_start) * (i / steps)
        rad = math.radians(t)
        px = cx + r * math.cos(rad)
        py = cy + r * math.sin(rad)
        cmd = "M" if i == 0 else "L"
        pts.append(f"{cmd} {px:.1f} {py:.1f}")
    return " ".join(pts)


def build_ellipse_path(cx: float, cy: float, rx: float, ry: float, rot_deg: float, start_deg: float, end_deg: float, steps: int = 90) -> str:
    rot = math.radians(rot_deg)
    cos_r, sin_r = math.cos(rot), math.sin(rot)
    pts = []
    for i in range(steps + 1):
        t = math.radians(start_deg + (end_deg - start_deg) * (i / steps))
        ex = rx * math.cos(t)
        ey = ry * math.sin(t)
        px = cx + ex * cos_r - ey * sin_r
        py = cy + ex * sin_r + ey * cos_r
        cmd = "M" if i == 0 else "L"
        pts.append(f"{cmd} {px:.1f} {py:.1f}")
    return " ".join(pts)


def main() -> None:
    earth_b64 = ""
    if EARTH_IMG_PATH.exists():
        raw = EARTH_IMG_PATH.read_bytes()
        earth_b64 = base64.b64encode(raw).decode("ascii")

    # Giant sphere centered well below bottom-right corner to match ISS horizon curvature
    earth_cx, earth_cy, earth_r = 1090.0, 1235.0, 1045.0
    limb_arc = build_earth_limb_arc(earth_cx, earth_cy, earth_r, 224.0, 286.0)
    earth_clip_path = (
        limb_arc
        + f" L {earth_cx + 420:.1f} {HEIGHT + 60} L {earth_cx - 820:.1f} {HEIGHT + 60} Z"
    )

    # Sunrise point on the curved horizon (centered cleanly in upper-right vista)
    sun_angle = math.radians(255.5)
    sun_x = earth_cx + earth_r * math.cos(sun_angle)
    sun_y = earth_cy + earth_r * math.sin(sun_angle)

    # Keplerian orbital trajectories
    orbit_primary = build_ellipse_path(770, 178, 295, 76, -24.5, 210, 385)
    orbit_secondary = build_ellipse_path(860, 240, 380, 96, -21.0, 198, 355)

    stars_svg = build_stars(seed=42, count=165)

    earth_image_layer = ""
    if earth_b64:
        earth_image_layer = f"""
  <!-- Authentic NASA ISS Photograph: Expedition 30 (iss030e010008), Public Domain -->
  <g clip-path="url(#earthClip)" mask="url(#earthFadeMask)">
    <image href="data:image/jpeg;base64,{earth_b64}"
           x="420" y="135" width="900" height="391"
           preserveAspectRatio="xMidYMid slice"
           transform="rotate(-11 900 320)"
           opacity="1"/>
    <!-- Subtle midnight-blue atmospheric scattering tint over night hemisphere -->
    <rect x="380" y="120" width="900" height="360" fill="url(#earthAtmoTint)" style="mix-blend-mode:screen"/>
  </g>"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="heroTitle heroDesc">
  <title id="heroTitle">Bhavik Patil — Exploring the universe, one line of code at a time.</title>
  <desc id="heroDesc">Cosmic Minimalism banner featuring an authentic NASA ISS Earth horizon photograph, atmospheric blue rim lighting, orbital trajectories, an orbiting satellite, and subtle twinkling stars.</desc>
  <defs>
    <clipPath id="frameClip">
      <rect width="{WIDTH}" height="{HEIGHT}" rx="12" ry="12"/>
    </clipPath>

    <clipPath id="earthClip">
      <path d="{earth_clip_path}"/>
    </clipPath>

    <linearGradient id="spaceBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050810"/>
      <stop offset="55%" stop-color="#070C17"/>
      <stop offset="100%" stop-color="#0A1628"/>
    </linearGradient>

    <radialGradient id="deepGlowLeft" cx="18%" cy="32%" r="48%">
      <stop offset="0%" stop-color="#0F2547" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="earthAtmoGlow" cx="62%" cy="10%" r="58%">
      <stop offset="0%" stop-color="#79C0FF" stop-opacity="0.48"/>
      <stop offset="35%" stop-color="#388BFD" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0A1628" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="earthAtmoTint" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#388BFD" stop-opacity="0.34"/>
      <stop offset="32%" stop-color="#1F6FEB" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0.1"/>
    </linearGradient>

    <linearGradient id="earthMaskGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#000000"/>
      <stop offset="18%" stop-color="#000000"/>
      <stop offset="46%" stop-color="#FFFFFF"/>
      <stop offset="100%" stop-color="#FFFFFF"/>
    </linearGradient>
    <mask id="earthFadeMask">
      <rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="url(#earthMaskGrad)"/>
    </mask>

    <linearGradient id="limbStroke" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1F6FEB" stop-opacity="0"/>
      <stop offset="22%" stop-color="#388BFD" stop-opacity="0.72"/>
      <stop offset="56%" stop-color="#79C0FF" stop-opacity="0.95"/>
      <stop offset="82%" stop-color="#DDF4FF" stop-opacity="0.92"/>
      <stop offset="100%" stop-color="#388BFD" stop-opacity="0.55"/>
    </linearGradient>

    <linearGradient id="orbitStroke" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#79C0FF" stop-opacity="0.06"/>
      <stop offset="40%" stop-color="#79C0FF" stop-opacity="0.48"/>
      <stop offset="78%" stop-color="#F0F6FC" stop-opacity="0.58"/>
      <stop offset="100%" stop-color="#79C0FF" stop-opacity="0.08"/>
    </linearGradient>

    <linearGradient id="orbitStrokeMuted" x1="0%" y1="100%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#388BFD" stop-opacity="0.04"/>
      <stop offset="45%" stop-color="#79C0FF" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#79C0FF" stop-opacity="0.05"/>
    </linearGradient>

    <radialGradient id="sunriseHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="14%" stop-color="#FFF2D6" stop-opacity="0.92"/>
      <stop offset="34%" stop-color="#F2B872" stop-opacity="0.46"/>
      <stop offset="68%" stop-color="#388BFD" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#050810" stop-opacity="0"/>
    </radialGradient>

    <linearGradient id="sunriseStreak" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFF4E0" stop-opacity="0"/>
      <stop offset="45%" stop-color="#FFF4E0" stop-opacity="0.6"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#FFF4E0" stop-opacity="0.6"/>
      <stop offset="100%" stop-color="#FFF4E0" stop-opacity="0"/>
    </linearGradient>

    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="10"/>
    </filter>

    <filter id="thinGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <g clip-path="url(#frameClip)">
    <!-- Deep Space Base -->
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#spaceBg)"/>
    <rect width="{WIDTH}" height="{HEIGHT}" fill="url(#deepGlowLeft)"/>

    <!-- Subtle Star Field -->
    <g id="stars">
{stars_svg}
    </g>

    <!-- Rear Orbital Trajectory -->
    <path d="{orbit_secondary}" fill="none" stroke="url(#orbitStrokeMuted)" stroke-width="1"/>

    <!-- Earth Horizon Atmosphere Backdrop Glow -->
    <path d="{limb_arc}" fill="none" stroke="#1F6FEB" stroke-width="38" stroke-linecap="round" opacity="0.28" filter="url(#softGlow)"/>
    <path d="{limb_arc}" fill="none" stroke="#388BFD" stroke-width="14" stroke-linecap="round" opacity="0.52" filter="url(#softGlow)"/>

    {earth_image_layer}

    <!-- Atmospheric Rayleigh Blue Rim along Earth's Limb -->
    <path d="{limb_arc}" fill="none" stroke="#388BFD" stroke-width="5.5" stroke-linecap="round" opacity="0.55" filter="url(#thinGlow)"/>
    <path d="{limb_arc}" fill="none" stroke="url(#limbStroke)" stroke-width="2.1" stroke-linecap="round" filter="url(#thinGlow)"/>

    <!-- Orbital Sunrise Emergence -->
    <g transform="translate({sun_x:.1f}, {sun_y:.1f})">
      <circle cx="0" cy="0" r="92" fill="url(#sunriseHalo)" opacity="0.9">
        <animate attributeName="opacity" values="0.84;0.96;0.84" dur="9s" repeatCount="indefinite"/>
      </circle>
      <ellipse cx="0" cy="0" rx="115" ry="2.2" fill="url(#sunriseStreak)" transform="rotate(-5)" opacity="0.72"/>
      <circle cx="0" cy="0" r="3.4" fill="#FFFFFF"/>
    </g>

    <!-- Foreground Keplerian Orbital Path -->
    <path id="primaryOrbitPath" d="{orbit_primary}" fill="none" stroke="url(#orbitStroke)" stroke-width="1.25" stroke-linecap="round"/>

    <!-- Subtle orbital tick nodes -->
    <circle cx="523" cy="245" r="2" fill="#79C0FF" opacity="0.55"/>
    <circle cx="1019" cy="128" r="1.8" fill="#F0F6FC" opacity="0.5"/>

    <!-- Animated Satellite traveling along orbital trajectory (starts at apex for static fallback) -->
    <g id="satellite" opacity="0.96">
      <animateMotion dur="32s" begin="0s" repeatCount="indefinite" rotate="auto" keyPoints="0.52;1;0;0.52" keyTimes="0;0.48;0.48;1" calcMode="linear">
        <mpath href="#primaryOrbitPath"/>
      </animateMotion>
      <!-- Solar arrays -->
      <rect x="-19" y="-3.2" width="12" height="6.4" rx="0.8" fill="#1C2E4A" stroke="#79C0FF" stroke-width="0.6"/>
      <line x1="-15" y1="-3.2" x2="-15" y2="3.2" stroke="#79C0FF" stroke-width="0.45" opacity="0.7"/>
      <line x1="-11" y1="-3.2" x2="-11" y2="3.2" stroke="#79C0FF" stroke-width="0.45" opacity="0.7"/>
      <rect x="7" y="-3.2" width="12" height="6.4" rx="0.8" fill="#1C2E4A" stroke="#79C0FF" stroke-width="0.6"/>
      <line x1="11" y1="-3.2" x2="11" y2="3.2" stroke="#79C0FF" stroke-width="0.45" opacity="0.7"/>
      <line x1="15" y1="-3.2" x2="15" y2="3.2" stroke="#79C0FF" stroke-width="0.45" opacity="0.7"/>
      <!-- Connecting trusses -->
      <line x1="-7" y1="0" x2="-4.2" y2="0" stroke="#C9D1D9" stroke-width="0.9"/>
      <line x1="4.2" y1="0" x2="7" y2="0" stroke="#C9D1D9" stroke-width="0.9"/>
      <!-- Spacecraft bus -->
      <rect x="-4.2" y="-3.6" width="8.4" height="7.2" rx="1.2" fill="#DCE6F2" stroke="#30363D" stroke-width="0.5"/>
      <rect x="-2.2" y="-1.8" width="4.4" height="3.6" rx="0.5" fill="#79C0FF" opacity="0.85"/>
      <!-- Subtle specular beacon -->
      <circle cx="0" cy="-6" r="1.1" fill="#79C0FF" opacity="0.7">
        <animate attributeName="opacity" values="0.2;0.9;0.2" dur="2.6s" repeatCount="indefinite"/>
      </circle>
    </g>

    <!-- Soft left-edge vignette for crisp typography contrast -->
    <rect x="0" y="0" width="600" height="{HEIGHT}" fill="url(#deepGlowLeft)" opacity="0.65"/>

    <!-- Left-Aligned Typography -->
    <g font-family="-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Segoe UI', Inter, Helvetica, Arial, sans-serif">
      <text x="58" y="188" fill="#F0F6FC" font-size="50" font-weight="700" letter-spacing="11.5">BHAVIK PATIL</text>
      <text x="61" y="226" fill="#C9D1D9" font-size="18.5" font-weight="400" letter-spacing="0.45">Exploring the universe, one line of code at a time.</text>
      <line x1="61" y1="252" x2="128" y2="252" stroke="#388BFD" stroke-width="1.5" opacity="0.85"/>
      <text x="142" y="256" fill="#8B949E" font-size="11.5" font-weight="500" letter-spacing="2.2">NAVI MUMBAI, INDIA</text>
      <circle cx="318" cy="252" r="1.8" fill="#388BFD" opacity="0.85"/>
      <text x="331" y="256" fill="#8B949E" font-size="11.5" font-weight="500" letter-spacing="2.2">DMCE</text>
    </g>

    <!-- Subtle NASA photo credit (very quiet, bottom-left corner) -->
    <text x="58" y="378" fill="#484F58" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="9.5" letter-spacing="0.8">EARTH IMAGERY: NASA ISS030-E-010008</text>
  </g>

  <!-- Crisp Minimal Border -->
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="12" ry="12" fill="none" stroke="#30363D" stroke-width="1"/>
</svg>
"""

    OUTPUT_PATH.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH} ({OUTPUT_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
