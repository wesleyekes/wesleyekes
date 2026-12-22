#!/usr/bin/env python3
"""Build the profile README images, in light and dark versions.

Usage: python3 make_profile_card.py

Writes header_<theme>.svg (portrait, name, focus line) and one card per project,
card_<slug>_<theme>.svg (a small drawn diagram, title, short description, tools).
The cards are separate images so the README can link each one. The diagrams
come from drawings.py. The portrait is embedded as base64 because GitHub blocks
external images inside SVGs.
"""

from html import escape
from pathlib import Path

import drawings as dw

HERE = Path(__file__).resolve().parent
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
SERIF = dw.SERIF
MONO = dw.MONO

THEMES = {
    "light": {"bg": "#ffffff", "border": "#d0d7de", "ink": "#1f2328", "muted": "#59636e",
              "panel": "#f6f8fa", "draw_ink": "#1f3b57", "soft": "#e1e4e8", "label": "#8a857a",
              "box": "#ffffff", "river": "#cfe0ee", "accent": "#d9662b"},
    "dark": {"bg": "#0d1117", "border": "#30363d", "ink": "#e6edf3", "muted": "#9198a1",
             "panel": "#161b22", "draw_ink": "#c9d6e3", "soft": "#2a313a", "label": "#7d8590",
             "box": "#0d1117", "river": "#1d3550", "accent": "#f0883e"},
}

# (slug, drawing, title, description lines, tools, linked?)
PROJECTS = [
    ("bike", dw.bike_route, "Bike or Shuttle?",
     ["A scrollytelling data story on when a", "Bluebike beats the shuttle to class."],
     "D3.js · Python · team of three", True),
    ("pricing", dw.sim_demand, "Healthcare Pricing Simulator",
     ["Models how a procedure's price moves", "patient demand, revenue and margin."],
     "Flask · pandas · OpenAI API", True),
    ("basys", dw.basys_diagram, "Medical-record retrieval",
     ["Search for clinicians across records", "of 400+ pages. Basys.ai internship."],
     "Hybrid search · LLM reranking", False),
    ("tabin", dw.tabin_zstack, "3D microscopy pipeline",
     ["Tracks cell nuclei across image layers.", "Tabin Lab, Harvard Medical School."],
     "Python · NumPy · OpenCV", False),
]

CARD_W, PANEL_H, CARD_H, PAD = 300, 200, 318, 16
HEADER_W, AV = 960, 104      # header art is 960 wide; 30px right inset lines it up with the cards row
HEADER_H = AV + 58


def use_theme(t):
    """Point the shared drawing helpers at this theme's colours."""
    dw.PRINT_BG, dw.INK, dw.SOFT = t["panel"], t["draw_ink"], t["soft"]
    dw.LABEL, dw.BOX, dw.RIVER, dw.ACCENT = t["label"], t["box"], t["river"], t["accent"]


def header(theme, portrait):
    t = THEMES[theme]
    tx = AV + 26
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{HEADER_W + 30}" height="{HEADER_H}" '
        f'viewBox="0 0 {HEADER_W + 30} {HEADER_H}" font-family="{SANS}">',
        f'<defs><clipPath id="av"><circle cx="{AV / 2}" cy="{AV / 2 + 2}" r="{AV / 2}"/></clipPath></defs>',
        f'<g clip-path="url(#av)">{portrait(0, 2, AV, AV)}</g>',
        f'<text x="{tx}" y="44" font-size="34" font-family="{SERIF}" fill="{t["ink"]}">Wesley Ekes</text>',
        f'<text x="{tx}" y="72" font-size="15" fill="{t["muted"]}">'
        f'Computer Science + Economics at Harvard, Class of 2028</text>',
        f'<text x="{tx}" y="94" font-size="15" fill="{t["muted"]}">Applied AI and data products</text>',
        f'<text x="{HEADER_W}" y="44" text-anchor="end" font-size="12" font-family="{MONO}" '
        f'fill="{t["muted"]}" letter-spacing="0.5">CAMBRIDGE, MA</text>',
        f'<line x1="0" y1="{AV + 22}" x2="{HEADER_W}" y2="{AV + 22}" stroke="{t["border"]}"/>',
        f'<text x="0" y="{HEADER_H - 6}" font-size="11" font-family="{MONO}" fill="{t["muted"]}" '
        f'letter-spacing="1.5">SELECTED WORK</text>',
        "</svg>",
    ])


def card(theme, draw, title, blurb, stack, linked):
    t = THEMES[theme]
    use_theme(t)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{CARD_W}" height="{CARD_H}" '
         f'viewBox="0 0 {CARD_W} {CARD_H}" font-family="{SANS}">',
         f'<defs><clipPath id="c"><rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="8"/>'
         f'</clipPath></defs>',
         f'<g clip-path="url(#c)">',
         f'<rect width="{CARD_W}" height="{CARD_H}" fill="{t["bg"]}"/>',
         draw(0, 0, CARD_W, PANEL_H),
         f'<line x1="0" y1="{PANEL_H}" x2="{CARD_W}" y2="{PANEL_H}" stroke="{t["border"]}"/>',
         "</g>",
         f'<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{CARD_H - 1}" rx="8" fill="none" '
         f'stroke="{t["border"]}"/>']
    ty = PANEL_H + 32
    p.append(f'<text x="{PAD}" y="{ty}" font-size="18" font-family="{SERIF}" fill="{t["ink"]}">'
             f'{escape(title)}</text>')
    tag = "VIEW ↗" if linked else "PRIVATE"
    p.append(f'<text x="{CARD_W - PAD}" y="{CARD_H - 16}" text-anchor="end" font-size="10" font-family="{MONO}" '
             f'fill="{t["accent"] if linked else t["label"]}" letter-spacing="0.8">{tag}</text>')
    for k, line in enumerate(blurb):
        p.append(f'<text x="{PAD}" y="{ty + 25 + k * 19}" font-size="13.5" fill="{t["muted"]}">'
                 f'{escape(line)}</text>')
    p.append(f'<text x="{PAD}" y="{CARD_H - 16}" font-size="11" font-family="{MONO}" fill="{t["label"]}" '
             f'letter-spacing="0.3">{escape(stack)}</text>')
    p.append("</svg>")
    return "\n".join(p)


def main():
    portrait = dw.portrait(AV, AV)
    for theme in THEMES:
        (HERE / f"header_{theme}.svg").write_text(header(theme, portrait))
        for slug, draw, title, blurb, stack, linked in PROJECTS:
            (HERE / f"card_{slug}_{theme}.svg").write_text(card(theme, draw, title, blurb, stack, linked))
    print("wrote", ", ".join(sorted(p.name for p in HERE.glob("*.svg"))))


if __name__ == "__main__":
    main()
