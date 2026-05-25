"""Generate labeled product images with clear product names (SVG)."""

from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "frontend" / "public" / "products"

CATEGORY_COLORS = {
    "Guitars": ("#5b21b6", "#a78bfa"),
    "Keyboards": ("#1e3a8a", "#60a5fa"),
    "Drums": ("#991b1b", "#f87171"),
    "Strings": ("#92400e", "#fbbf24"),
    "Studio": ("#374151", "#9ca3af"),
    "Indian Classical": ("#9a3412", "#fb923c"),
}

PRODUCTS = [
    {
        "file": "01-yamaha-guitar.svg",
        "lines": ["Yamaha FG800", "Acoustic Guitar"],
        "brand": "Yamaha",
        "category": "Guitars",
        "icon": "Acoustic Guitar",
    },
    {
        "file": "02-fender-strat.svg",
        "lines": ["Fender Player", "Stratocaster Electric"],
        "brand": "Fender",
        "category": "Guitars",
        "icon": "Electric Guitar",
    },
    {
        "file": "03-yamaha-piano.svg",
        "lines": ["Yamaha P-45", "Digital Piano"],
        "brand": "Yamaha",
        "category": "Keyboards",
        "icon": "Digital Piano",
    },
    {
        "file": "04-pearl-drums.svg",
        "lines": ["Pearl Export", "EXX725S Drum Kit"],
        "brand": "Pearl",
        "category": "Drums",
        "icon": "Drum Kit",
    },
    {
        "file": "05-stentor-violin.svg",
        "lines": ["Stentor Student II", "Violin"],
        "brand": "Stentor",
        "category": "Strings",
        "icon": "Violin",
    },
    {
        "file": "06-shure-mic.svg",
        "lines": ["Shure SM7B", "Studio Microphone"],
        "brand": "Shure",
        "category": "Studio",
        "icon": "Microphone",
    },
    {
        "file": "07-korg-synth.svg",
        "lines": ["Korg Minilogue XD", "Synthesizer"],
        "brand": "Korg",
        "category": "Keyboards",
        "icon": "Synthesizer",
    },
    {
        "file": "08-tabla-set.svg",
        "lines": ["Professional Tabla Set", "Bayan + Dayan"],
        "brand": "Akbar Miyan",
        "category": "Indian Classical",
        "icon": "Tabla",
    },
    {
        "file": "09-harmonium.svg",
        "lines": ["Paloma Deluxe", "9-Stop Harmonium"],
        "brand": "Paloma",
        "category": "Indian Classical",
        "icon": "Harmonium",
    },
    {
        "file": "10-ibanez-bass.svg",
        "lines": ["Ibanez SR400E", "Bass Guitar"],
        "brand": "Ibanez",
        "category": "Guitars",
        "icon": "Bass Guitar",
    },
]


def instrument_shape(category: str, icon: str) -> str:
    """Simple SVG silhouette hints per instrument type."""
    if "Guitar" in icon or "Bass" in icon:
        return """
        <g stroke="#ffffff" stroke-width="3" fill="none" opacity="0.35">
          <ellipse cx="400" cy="300" rx="95" ry="115"/>
          <rect x="470" y="250" width="180" height="14" rx="7" transform="rotate(24 470 250)"/>
          <circle cx="620" cy="310" r="28"/>
        </g>"""
    if "Piano" in icon or "Synthesizer" in icon:
        return """
        <g fill="#ffffff" opacity="0.2">
          <rect x="220" y="250" width="360" height="120" rx="8"/>
          <rect x="240" y="270" width="30" height="70" rx="2"/>
          <rect x="280" y="270" width="30" height="70" rx="2"/>
          <rect x="320" y="270" width="30" height="70" rx="2"/>
          <rect x="360" y="270" width="30" height="70" rx="2"/>
        </g>"""
    if "Drum" in icon:
        return """
        <g stroke="#ffffff" stroke-width="3" fill="none" opacity="0.35">
          <ellipse cx="400" cy="310" rx="120" ry="35"/>
          <path d="M280 310 L280 380 Q400 420 520 380 L520 310"/>
        </g>"""
    if "Violin" in icon:
        return """
        <g stroke="#ffffff" stroke-width="3" fill="none" opacity="0.35">
          <ellipse cx="400" cy="310" rx="55" ry="80"/>
          <rect x="395" y="180" width="10" height="70"/>
        </g>"""
    if "Microphone" in icon:
        return """
        <g fill="#ffffff" opacity="0.3">
          <rect x="370" y="220" width="60" height="120" rx="30"/>
          <rect x="385" y="340" width="30" height="50"/>
          <rect x="350" y="390" width="100" height="12" rx="6"/>
        </g>"""
    if "Tabla" in icon:
        return """
        <g stroke="#ffffff" stroke-width="3" fill="none" opacity="0.35">
          <ellipse cx="340" cy="320" rx="55" ry="18"/>
          <path d="M285 320 L285 380 Q340 400 395 380 L395 320"/>
          <ellipse cx="460" cy="330" rx="70" ry="22"/>
          <path d="M390 330 L390 395 Q460 420 530 395 L530 330"/>
        </g>"""
    if "Harmonium" in icon:
        return """
        <g fill="#ffffff" opacity="0.25">
          <rect x="280" y="260" width="240" height="100" rx="6"/>
          <rect x="300" y="280" width="20" height="60"/>
          <rect x="330" y="280" width="20" height="60"/>
          <rect x="360" y="280" width="20" height="60"/>
        </g>"""
    return ""


def build_svg(product: dict) -> str:
    c1, c2 = CATEGORY_COLORS.get(product["category"], ("#312e81", "#818cf8"))
    line1 = html.escape(product["lines"][0])
    line2 = html.escape(product["lines"][1])
    brand = html.escape(product["brand"])
    category = html.escape(product["category"])
    icon = html.escape(product["icon"])
    shape = instrument_shape(product["category"], product["icon"])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:{c1}"/>
      <stop offset="100%" style="stop-color:{c2}"/>
    </linearGradient>
  </defs>
  <rect width="800" height="600" fill="url(#bg)"/>
  {shape}
  <rect x="40" y="40" width="200" height="36" rx="18" fill="rgba(255,255,255,0.15)"/>
  <text x="140" y="64" text-anchor="middle" fill="#fff" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="600">{category}</text>
  <text x="400" y="420" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, Arial, sans-serif" font-size="42" font-weight="700">{line1}</text>
  <text x="400" y="475" text-anchor="middle" fill="#f3f4f6" font-family="Segoe UI, Arial, sans-serif" font-size="32" font-weight="500">{line2}</text>
  <text x="400" y="530" text-anchor="middle" fill="#e9d5ff" font-family="Segoe UI, Arial, sans-serif" font-size="22">{brand}</text>
  <text x="400" y="200" text-anchor="middle" fill="rgba(255,255,255,0.45)" font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="600" letter-spacing="2">{icon}</text>
  <text x="760" y="580" text-anchor="end" fill="rgba(255,255,255,0.35)" font-family="Segoe UI, Arial, sans-serif" font-size="14">SoundForge AI Demo</text>
</svg>"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for product in PRODUCTS:
        path = OUT_DIR / product["file"]
        path.write_text(build_svg(product), encoding="utf-8")
        print(f"Created {path.name}")
    print(f"Done — {len(PRODUCTS)} labeled product images in {OUT_DIR}")


if __name__ == "__main__":
    main()
