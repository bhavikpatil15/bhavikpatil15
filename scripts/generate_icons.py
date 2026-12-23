#!/usr/bin/env python3
"""Generate clean monochromatic SVG icons (with subtle #79C0FF accents) for the tech stack."""

from pathlib import Path

ICONS_DIR = Path(__file__).resolve().parent.parent / "assets" / "icons"

ICONS = {
    "python": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="Python">
  <path d="M12 3c-2.5 0-4 1-4 3v2h4v1H7c-2 0-3 1.5-3 3.5S5 16 7 16h1v-2c0-1.6 1.4-3 3-3h4c1.1 0 2-.9 2-2V6c0-2-1.5-3-5-3Z"/>
  <path d="M12 21c2.5 0 4-1 4-3v-2h-4v-1h5c2 0 3-1.5 3-3.5S19 8 17 8h-1v2c0 1.6-1.4 3-3 3H9c-1.1 0-2 .9-2 2v3c0 2 1.5 3 5 3Z" stroke="#79C0FF"/>
  <circle cx="9.6" cy="5.8" r="0.7" fill="#F0F6FC" stroke="none"/>
  <circle cx="14.4" cy="18.2" r="0.7" fill="#79C0FF" stroke="none"/>
</svg>""",
    "java": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="Java">
  <path d="M9.5 4.5c0 1.5 1.8 1.8 1.8 3.3 0 .9-.6 1.5-1.1 2"/>
  <path d="M13.5 3.5c0 1.5 1.8 1.8 1.8 3.3 0 .9-.6 1.5-1.1 2" stroke="#79C0FF"/>
  <path d="M5 12h11v4a4 4 0 0 1-4 4H9a4 4 0 0 1-4-4v-4Z"/>
  <path d="M16 13h1.5a2.5 2.5 0 0 1 0 5H16"/>
  <line x1="4" y1="21.5" x2="17" y2="21.5" stroke="#79C0FF"/>
</svg>""",
    "c": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="C">
  <polygon points="12,2.5 20.2,7.25 20.2,16.75 12,21.5 3.8,16.75 3.8,7.25"/>
  <path d="M15.2 9.4a4.2 4.2 0 1 0 0 5.2" stroke="#79C0FF" stroke-width="2"/>
</svg>""",
    "javascript": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="JavaScript">
  <rect x="3" y="3" width="18" height="18" rx="3"/>
  <path d="M10.5 11v4.2a1.8 1.8 0 0 1-3 1.3" stroke="#79C0FF"/>
  <path d="M17.2 12a1.6 1.4 0 0 0-1.7-1c-1.1 0-1.8.6-1.8 1.4 0 1.9 3.6 1.1 3.6 3.2 0 .9-.8 1.6-2 1.6-1 0-1.7-.4-2-1.1"/>
</svg>""",
    "typescript": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="TypeScript">
  <rect x="3" y="3" width="18" height="18" rx="3" stroke="#79C0FF"/>
  <path d="M6.8 11h4.6M9.1 11v6.2"/>
  <path d="M17.2 12a1.6 1.4 0 0 0-1.7-1c-1.1 0-1.8.6-1.8 1.4 0 1.9 3.6 1.1 3.6 3.2 0 .9-.8 1.6-2 1.6-1 0-1.7-.4-2-1.1"/>
</svg>""",
    "react": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="React">
  <circle cx="12" cy="12" r="1.8" fill="#79C0FF" stroke="none"/>
  <ellipse cx="12" cy="12" rx="9.5" ry="3.8"/>
  <ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(60 12 12)"/>
  <ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(120 12 12)"/>
</svg>""",
    "postgresql": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="PostgreSQL">
  <ellipse cx="12" cy="6" rx="7" ry="2.8" stroke="#79C0FF"/>
  <path d="M5 6v6c0 1.55 3.13 2.8 7 2.8s7-1.25 7-2.8V6"/>
  <path d="M5 12v6c0 1.55 3.13 2.8 7 2.8s7-1.25 7-2.8v-6"/>
</svg>""",
    "mysql": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="MySQL">
  <path d="M4 17.5V7l3.5 5 3.5-5v10.5"/>
  <path d="M14.5 14.5a3 3 0 0 0 5.5-1.5c0-1.7-1.5-2.6-3-3.2s-2.5-1.3-2.5-2.6a2.3 2.3 0 0 1 4.4-.9" stroke="#79C0FF"/>
  <line x1="14" y1="18" x2="20.5" y2="18"/>
</svg>""",
    "supabase": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="Supabase">
  <path d="M13 3 5 13h7l-1 8 8-10h-7l1-8Z" stroke="#79C0FF"/>
</svg>""",
    "git": """<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#C9D1D9" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="Git">
  <circle cx="7" cy="6" r="2"/>
  <circle cx="7" cy="18" r="2"/>
  <circle cx="17" cy="12" r="2" stroke="#79C0FF"/>
  <line x1="7" y1="8" x2="7" y2="16"/>
  <path d="M15 12H10.5A3.5 3.5 0 0 1 7 8.5"/>
</svg>""",
}


def main() -> None:
    ICONS_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in ICONS.items():
        path = ICONS_DIR / f"{name}.svg"
        path.write_text(content + "\n", encoding="utf-8")
    print(f"Wrote {len(ICONS)} icons to {ICONS_DIR}")


if __name__ == "__main__":
    main()
