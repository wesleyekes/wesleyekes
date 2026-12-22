"""Drawing helpers for the profile card: the portrait and the three project diagrams.

Each diagram is drawn into a box (x, y, w, h). The colour constants below are
reassigned per theme by make_profile_card.py before drawing.
"""

import base64
import io
from html import escape
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SERIF = "Georgia, 'Times New Roman', serif"

PRINT_BG = "#f6f8fa"
INK = "#1f3b57"
ACCENT = "#d9662b"
SOFT = "#e1e4e8"
LABEL = "#8a857a"
BOX = "#ffffff"
RIVER = "#cfe0ee"


def portrait(fw, fh):
    img = Image.open(HERE / "avatar.jpg").convert("RGB")
    img = ImageOps.fit(img, (fw * 2, fh * 2), Image.LANCZOS, centering=(0.5, 0.35))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=78, optimize=True)
    uri = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

    def draw(x, y, w, h):
        return (f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                f'preserveAspectRatio="xMidYMid slice" href="{uri}"/>')
    return draw


def bg(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{PRINT_BG}"/>'


def label(x, y, s, anchor="start", size=10, fill=None, weight="400"):
    fill = fill or LABEL
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" font-family="{MONO}" fill="{fill}">{escape(s)}</text>')


def path(pts):
    return "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)


def bike_route(x, y, w, h):
    """Schematic map: Yard, Houses, the river, the SEC; bike straight, shuttle around."""
    out = [bg(x, y, w, h)]
    # Charles River as a soft band.
    river = [(x, y + 128), (x + 70, y + 120), (x + 150, y + 134), (x + 230, y + 122), (x + w, y + 130)]
    out.append(f'<path d="{path(river)}" fill="none" stroke="{RIVER}" stroke-width="16" '
               f'stroke-linecap="butt" stroke-linejoin="round"/>')
    out.append(label(x + 12, y + 112, "charles river", "start", 9))
    yard, houses, sec = (x + 210, y + 46), (x + 196, y + 96), (x + 92, y + 168)
    # Shuttle: the long way round, grey and dashed.
    shuttle = f"M{yard[0]} {yard[1]} C{x + 300} {y + 80} {x + 285} {y + 200} {sec[0]} {sec[1]}"
    out.append(f'<path d="{shuttle}" fill="none" stroke="{LABEL}" stroke-width="2" stroke-dasharray="5 5"/>')
    # Bike: straight over the bridge.
    bike = f"M{houses[0]} {houses[1]} Q{x + 150} {y + 128} {sec[0]} {sec[1]}"
    out.append(f'<path d="{bike}" fill="none" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round"/>')
    # Docks near the Houses.
    for dx, dy in ((-16, -8), (-4, -14), (10, -6), (-22, 6), (14, 8), (2, 10)):
        out.append(f'<circle cx="{houses[0] + dx}" cy="{houses[1] + dy}" r="3" fill="{INK}" opacity="0.55"/>')
    for (px, py), name, anchor, ox in ((yard, "YARD", "start", 10), (houses, "HOUSES", "end", -30),
                                       (sec, "SEC", "end", -10)):
        out.append(f'<circle cx="{px}" cy="{py}" r="5.5" fill="{PRINT_BG}" stroke="{INK}" stroke-width="2"/>')
        out.append(label(px + ox, py + 4, name, anchor, 10, INK, "700"))
    out.append(label(x + 14, y + 22, "bike", fill=ACCENT, weight="700"))
    out.append(f'<line x1="{x + 48}" y1="{y + 18}" x2="{x + 66}" y2="{y + 18}" stroke="{ACCENT}" stroke-width="3"/>')
    out.append(label(x + 78, y + 22, "shuttle", fill=LABEL, weight="700"))
    out.append(f'<line x1="{x + 132}" y1="{y + 18}" x2="{x + 150}" y2="{y + 18}" stroke="{LABEL}" '
               f'stroke-width="2" stroke-dasharray="5 4"/>')
    return "\n".join(out)


def axes(x, y, w, h, xl, yl):
    left, base = x + 34, y + h - 30
    return left, base, "\n".join([
        f'<path d="M{left} {y + 30} V{base} H{x + w - 16}" fill="none" stroke="{INK}" stroke-width="1.2"/>',
        label(x + w - 16, base + 16, xl, "end"),
        f'<text x="{x + 20}" y="{y + 30}" font-size="10" font-family="{MONO}" fill="{LABEL}" '
        f'transform="rotate(-90 {x + 20} {y + 30})" text-anchor="end">{escape(yl)}</text>',
    ])


def sim_demand(x, y, w, h):
    """Demand curve with a chosen price and the revenue rectangle under it."""
    left, base, ax = axes(x, y, w, h, "patients", "price")
    right, top = x + w - 24, y + 36
    def price(q):  # convex, downward sloping
        return top + (base - top) * (1 - (1 - q) ** 2.2)
    pts = [(left + (right - left) * q, price(q)) for q in [i / 40 for i in range(41)]]
    q0 = 0.42
    qx, py = left + (right - left) * q0, price(q0)
    out = [bg(x, y, w, h), ax,
           f'<rect x="{left}" y="{py}" width="{qx - left}" height="{base - py}" fill="{ACCENT}" opacity="0.18"/>',
           f'<path d="M{left} {py} H{qx} V{base}" fill="none" stroke="{ACCENT}" stroke-width="1.2" '
           f'stroke-dasharray="4 3"/>',
           f'<path d="{path(pts)}" fill="none" stroke="{INK}" stroke-width="2.4"/>',
           f'<circle cx="{qx}" cy="{py}" r="5" fill="{ACCENT}"/>',
           label((left + qx) / 2, (py + base) / 2 + 4, "revenue", "middle", 10, ACCENT, "700"),
           label(right, top + 30, "demand", "end", 10, INK, "700")]
    return "\n".join(out)


def basys_diagram(x, y, w, h):
    """The retrieval pipeline for the private Basys.ai work."""
    steps = ["clinician's question", "LLM rewrites query", "dense + BM25 search",
             "evidence-aware rerank", "answer + cited pages"]
    out = [bg(x, y, w, h)]
    bw, bh, top = 190, 26, y + 14
    for i, s in enumerate(steps):
        by = top + i * 36
        bx = x + (w - bw) / 2
        hot = i in (2, 3)
        out.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" '
                   f'fill="{INK if hot else BOX}" stroke="{INK}" stroke-width="1.2"/>')
        out.append(f'<text x="{x + w / 2}" y="{by + 17}" text-anchor="middle" font-size="12" '
                   f'font-family="{MONO}" fill="{PRINT_BG if hot else INK}">{escape(s)}</text>')
        if i < len(steps) - 1:
            ax = x + w / 2
            out.append(f'<path d="M{ax} {by + bh} v8 m-4 -4 l4 4 l4 -4" fill="none" '
                       f'stroke="{ACCENT if hot else INK}" stroke-width="1.2"/>')
    return "\n".join(out)


def tabin_zstack(x, y, w, h):
    """Stacked microscopy slices with one nucleus followed through every layer."""
    out = [bg(x, y, w, h)]
    sw, sh, skew, n = 158, 30, 36, 4
    sx0, sy0, dx, dy = x + 54, y + 34, 14, 38
    others = [(0.12, 0.45), (0.30, 0.78), (0.62, 0.25), (0.82, 0.62), (0.70, 0.88), (0.20, 0.15)]
    track = []

    def at(sx, sy, u, v):
        return sx + skew * (1 - v) + u * sw, sy + v * sh

    for i in range(n):
        sx, sy = sx0 + i * dx, sy0 + i * dy
        poly = [(sx + skew, sy), (sx + skew + sw, sy), (sx + sw, sy + sh), (sx, sy + sh)]
        out.append(f'<path d="{path(poly)} Z" fill="{BOX}" stroke="{INK}" stroke-opacity="0.55"/>')
        for k, (u, v) in enumerate(others):
            jx = 0.025 * ((i * 7 + k * 3) % 5 - 2)
            cx, cy = at(sx, sy, u + jx, v)
            out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="6.5" ry="4" fill="{INK}" opacity="0.32"/>')
        cx, cy = at(sx, sy, 0.46 + 0.03 * i, 0.5)
        track.append((cx, cy))
    out.append(f'<path d="{path(track)}" fill="none" stroke="{ACCENT}" stroke-width="1.6" stroke-dasharray="3 3"/>')
    for cx, cy in track:
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="7.5" ry="4.6" fill="{ACCENT}"/>')
    # Depth axis.
    out.append(f'<path d="M{x + 26} {y + 44} V{y + 176} m-4 -6 l4 6 l4 -6" fill="none" stroke="{LABEL}" '
               f'stroke-width="1.2"/>')
    out.append(label(x + 22, y + 40, "z", "middle", 10))
    out.append(f'<ellipse cx="{x + 19}" cy="{y + 18}" rx="6" ry="3.8" fill="{ACCENT}"/>')
    out.append(label(x + 31, y + 22, "same nucleus, every layer", fill=ACCENT, weight="700"))
    return "\n".join(out)
