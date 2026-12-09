"""
artkit - drawing kit for the explainer style (direct and metaphor pictures).

Pure Python 3 (standard library only). Every function returns an SVG fragment
(a string). A project's pictures.py composes fragments into one function per
scene; the engine (./art pictures) wraps, renders and animates them.

Canvas: 1600 x 900 user units (16:9). Exported at 1920 x 1080.
Coordinates: x grows right, y grows down. Most objects are placed by their
bottom-centre or bottom-left so they "stand" on a ground line.

Build steps: wrap groups in layer(step, ...) in story order. Each layer becomes
one animation step in the video, revealed when the narration reaches it (see
the scene's `build:` list in scenes.yaml). Anything outside a layer is the
backdrop: it is always visible and sits BEHIND every layer.

Conventions (see style/STYLE-GUIDE.md for meaning):
    NAVY  = ours: the organisation, its boundaries, outlines, text
    TEAL  = the platform, the good path, capacity
    ORANGE = the single accent: the one thing that matters most
    Team colours (TEAMS) only distinguish teams or sources; they carry no meaning.

Function reference: style/KIT.md
"""
import math
import os
import random
from xml.sax.saxutils import escape as esc

# ------------------------------------------------------------------ canvas
W, H = 1600, 900

# ------------------------------------------------------------------ palette (STYLE-GUIDE §4.2)
from .palette import *  # noqa: E402,F401,F403
from .palette import BG, GREY, GREY_D, GREY_L, GROUND, INSIDE, LIT, METAL, NAVY, NAVY2, NAVY3, OK, BAD, ORANGE, ORANGE_L, SKIN, TEAL, TEAL_L, TEAMS, WHITE, WOOD, WOOD_D  # noqa: E402,F401

FONT = "Inter, Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif"


# ------------------------------------------------------------------ document
def svg(body, bg=BG, vb=None, css=None):
    """Wrap fragments in a complete SVG document. vb=(x, y, w, h) crops the canvas.
    The background rect has id="bg" and the content sits in <g id="body">, so the
    engine can render single layers with a css rule."""
    vx, vy, vw, vh = vb or (0, 0, W, H)
    style = f"<style>{css}</style>" if css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {vw} {vh}" width="{vw}" height="{vh}">'
        f'{style}<defs>'
        f'<radialGradient id="glowO"><stop offset="0" stop-color="{ORANGE}" stop-opacity="0.55"/>'
        f'<stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="glowT"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.45"/>'
        f'<stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
        '<filter id="sh" x="-20%" y="-20%" width="140%" height="140%">'
        '<feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#1F3A5F" flood-opacity="0.15"/></filter>'
        '</defs>'
        f'<rect id="bg" x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{bg}"/>'
        f'<g id="body">{body}</g></svg>'
    )


def save(name, body, bg=BG, vb=None, out_dir="."):
    """Write <out_dir>/<name>.svg and return its path."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg(body, bg, vb))
    return path


def layer(step, *parts):
    """Group fragments as one build step (one animation step in the video).
    step: a number or short name, referenced from the scene's `build:` list.
    Build order = story order: background -> main subject -> supporting -> accent last.
    Use layer() only at the top level of a picture (not nested inside another layer)."""
    return f'<g id="step-{step}" class="step">{"".join(parts)}</g>'


# ------------------------------------------------------------------ backgrounds
def ground(y=780, color=GROUND):
    """Ground band from y to the bottom edge."""
    return f'<rect x="0" y="{y}" width="{W}" height="{H-y}" fill="{color}"/>'


def zone(x, w, color=INSIDE, y=0, h=H):
    """Tinted vertical zone, e.g. the inside of the network."""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def split_halves(arrow_y=440):
    """Before/after layout: tinted left half + orange arrow in the centre gap.
    Draw the 'before' scene in x 40..760 and the 'after' scene in x 840..1560."""
    return (f'<rect x="0" y="0" width="800" height="{H}" fill="#EDF1F5"/>'
            + arrow(765, arrow_y, 845, arrow_y, ORANGE, 8, head=26))


def divider(x=800, y1=60, y2=780):
    """Dashed vertical divider for side-by-side comparisons."""
    return f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{GREY}" stroke-width="4" stroke-dasharray="14 12"/>'


# ------------------------------------------------------------------ people and small objects

def person(x, y, color, s=1.0, arms=None, head=None):
    """Feet at (x, y). arms: list of (hx, hy) hand points (absolute)."""
    out = []
    if arms:
        for hx, hy in arms:
            sx = x + (16 * s if hx >= x else -16 * s)
            sy = y - 50 * s
            out.append(
                f'<line x1="{sx}" y1="{sy}" x2="{hx}" y2="{hy}" stroke="{color}" '
                f'stroke-width="{11*s}" stroke-linecap="round"/>'
            )
    out.append(
        f'<rect x="{x-20*s}" y="{y-62*s}" width="{40*s}" height="{62*s}" rx="{18*s}" fill="{color}"/>'
    )
    out.append(f'<circle cx="{x}" cy="{y-80*s}" r="{15*s}" fill="{head or "#F2D3B3"}"/>')
    return "".join(out)


def key(x, y, s=1.0, color=METAL, rot=0):
    """Metal key with its bow at (x, y), pointing right; rot in degrees. Means access bound to a place."""
    return (
        f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
        f'<circle cx="0" cy="0" r="11" fill="none" stroke="{color}" stroke-width="6"/>'
        f'<line x1="11" y1="0" x2="48" y2="0" stroke="{color}" stroke-width="6" stroke-linecap="round"/>'
        f'<rect x="34" y="0" width="6" height="11" fill="{color}"/>'
        f'<rect x="43" y="0" width="5" height="8" fill="{color}"/>'
        '</g>'
    )


def card(x, y, s=1.0, color=ORANGE, rot=0, glow=True, stripe=None):
    """Key card centred at (x, y). Orange with glow by default = access granted per job. stripe = team colour."""
    g = ""
    if glow:
        g = f'<circle cx="0" cy="0" r="95" fill="url(#glowO)"/>'
    st = stripe or "#C96A12"
    return (
        f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">{g}'
        f'<rect x="-38" y="-24" width="76" height="48" rx="7" fill="{color}"/>'
        f'<rect x="-38" y="-12" width="76" height="9" fill="{st}"/>'
        f'<rect x="-28" y="5" width="14" height="11" rx="2" fill="#FFE9CF"/>'
        '</g>'
    )


def servers(x, y, s=1.0, color=NAVY, light=TEAL_L):
    """Stack of three server units centred at (x, y). A machine in our network."""
    out = [f'<g transform="translate({x},{y}) scale({s})">']
    for i in range(3):
        yy = -45 + i * 32
        out.append(f'<rect x="-40" y="{yy}" width="80" height="26" rx="5" fill="{color}"/>')
        out.append(f'<circle cx="-26" cy="{yy+13}" r="4" fill="{light}"/>')
        out.append(f'<rect x="-14" y="{yy+10}" width="40" height="6" rx="3" fill="{light}" opacity="0.5"/>')
    out.append("</g>")
    return "".join(out)


def rack(cx, cy, s=1.0):
    """Small server-rack icon centred at (cx, cy)."""
    return servers(cx, cy, s * 0.45, NAVY, TEAL_L)


def ticket(x, y, rot=0, s=1.0):
    """One paper ticket centred at (x, y). Stack many to show a backlog."""
    return (
        f'<g transform="translate({x},{y}) rotate({rot}) scale({s})">'
        f'<rect x="-46" y="-11" width="92" height="22" rx="2" fill="{WHITE}" stroke="{GREY}" stroke-width="2"/>'
        f'<rect x="-38" y="-4" width="44" height="3" fill="{GREY}"/>'
        f'<rect x="-38" y="2" width="60" height="3" fill="{GREY}"/>'
        f'<rect x="28" y="-6" width="12" height="12" rx="2" fill="#F4A6A6"/>'
        '</g>'
    )


def cbox(x, y, s=1.0, tag=None, glow=False):
    """Cardboard box = an artifact, centred at (x, y). tag: "ok" admitted, "bad" rejected, "warn" flagged."""
    o = [f'<g transform="translate({x},{y}) scale({s})">']
    if glow:
        o.append('<circle cx="0" cy="0" r="80" fill="url(#glowT)"/>')
    o.append(f'<rect x="-32" y="-26" width="64" height="52" rx="3" fill="{WOOD}" stroke="{WOOD_D}" stroke-width="3"/>')
    o.append(f'<rect x="-6" y="-26" width="12" height="52" fill="#E3C7A6"/>')
    o.append(f'<line x1="-32" y1="-14" x2="32" y2="-14" stroke="{WOOD_D}" stroke-width="2"/>')
    if tag == "ok":
        o.append(f'<circle cx="26" cy="-26" r="15" fill="{OK}"/><polyline points="19,-26 24,-21 33,-31" fill="none" stroke="white" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
    elif tag == "bad":
        o.append(f'<circle cx="26" cy="-26" r="15" fill="{BAD}"/><line x1="20" y1="-32" x2="32" y2="-20" stroke="white" stroke-width="4" stroke-linecap="round"/><line x1="32" y1="-32" x2="20" y2="-20" stroke="white" stroke-width="4" stroke-linecap="round"/>')
    elif tag == "warn":
        o.append(f'<circle cx="26" cy="-26" r="15" fill="{ORANGE}"/><rect x="24" y="-35" width="4" height="11" rx="2" fill="white"/><circle cx="26" cy="-18" r="2.5" fill="white"/>')
    o.append("</g>")
    return "".join(o)


def star(cx, cy, r, color=ORANGE, glow=False, stroke=None):
    """Five-point star centred at (cx, cy), radius r. glow=True for the North Star."""
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * 0.45
        pts.append(f"{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}")
    g = f'<circle cx="{cx}" cy="{cy}" r="{r*2.6}" fill="url(#glowO)"/>' if glow else ""
    st = f' stroke="{stroke}" stroke-width="3" stroke-linejoin="round"' if stroke else ""
    return g + f'<polygon points="{" ".join(pts)}" fill="{color}"{st}/>'


def flag(x, y, color=ORANGE):
    """Small flag on a pole, base at (x, y)."""
    return (f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-70}" stroke="{NAVY}" stroke-width="4"/>'
            f'<polygon points="{x},{y-70} {x+40},{y-58} {x},{y-46}" fill="{color}"/>')


def tree(x, y, s=1.0):
    """Decorative tree, base at (x, y)."""
    return (
        f'<rect x="{x-5*s}" y="{y-40*s}" width="{10*s}" height="{40*s}" fill="{WOOD_D}"/>'
        f'<circle cx="{x}" cy="{y-62*s}" r="{30*s}" fill="#9BCFA9"/>'
        f'<circle cx="{x-16*s}" cy="{y-48*s}" r="{20*s}" fill="#86C298"/>'
    )


def cloud(cx, cy, s=1.0, color=TEAL_L):
    """Cloud centred at (cx, cy). Means hosted outside."""
    return (f'<g transform="translate({cx},{cy}) scale({s})">'
            f'<circle cx="-16" cy="4" r="16" fill="{color}"/><circle cx="6" cy="-6" r="20" fill="{color}"/>'
            f'<circle cx="26" cy="6" r="14" fill="{color}"/><rect x="-16" y="4" width="42" height="16" fill="{color}"/></g>')


def gear(cx, cy, r, color):
    """Gear icon centred at (cx, cy)."""
    o = []
    for i in range(8):
        a = i * 45
        o.append(f'<rect x="{cx-r*0.22}" y="{cy-r*1.25}" width="{r*0.44}" height="{r*0.5}" fill="{color}" transform="rotate({a} {cx} {cy})"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/><circle cx="{cx}" cy="{cy}" r="{r*0.42}" fill="{WHITE}"/>')
    return "".join(o)


def clock(cx, cy, h, m, r=44):
    """Wall clock at (cx, cy) showing h:m."""
    ah = math.radians((h % 12 + m / 60) * 30 - 90)
    am = math.radians(m * 6 - 90)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{WHITE}" stroke="{NAVY}" stroke-width="6"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx+r*0.5*math.cos(ah):.1f}" y2="{cy+r*0.5*math.sin(ah):.1f}" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx+r*0.75*math.cos(am):.1f}" y2="{cy+r*0.75*math.sin(am):.1f}" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round"/>')


def no_entry(cx, cy, r=34):
    """Red no-entry sign at (cx, cy). Means blocked."""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BAD}"/>'
            f'<rect x="{cx-r*0.62}" y="{cy-r*0.17}" width="{r*1.24}" height="{r*0.34}" rx="3" fill="white"/>')



def calendar(x, y, w=260, circled=(3, 2), color=NAVY2):
    """Wall calendar, top-left at (x, y). circled=(col,row) gets an orange ring = a date that matters."""
    h = w * 0.96
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{w*0.215}" rx="14" fill="{color}"/>',
         f'<rect x="{x}" y="{y+w*0.115}" width="{w}" height="{w*0.1}" fill="{color}"/>']
    for k in range(2):
        o.append(f'<rect x="{x+w*0.2+k*w*0.5}" y="{y-18}" width="{w*0.054}" height="40" rx="6" fill="{NAVY}"/>')
    cw = w * 0.177
    for r in range(4):
        for c in range(5):
            cx = x + w * 0.1 + c * cw
            cy = y + w * 0.31 + r * w * 0.16
            o.append(f'<rect x="{cx}" y="{cy}" width="{w*0.108}" height="{w*0.092}" rx="4" fill="{GREY_L}"/>')
    if circled:
        c, r = circled
        cx = x + w * 0.1 + c * cw + w * 0.054
        cy = y + w * 0.31 + r * w * 0.16 + w * 0.046
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{w*0.092}" fill="none" stroke="{ORANGE}" stroke-width="6"/>')
    return "".join(o)


# ------------------------------------------------------------------ buildings and places

def house(x, y, w, roof, h=None):
    """House, bottom-left at (x, y), width w, roof colour. A team's own place."""
    h = h or w * 0.62
    rp = f"{x-10},{y-h} {x+w/2},{y-h-w*0.48} {x+w+10},{y-h}"
    return (
        f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{WHITE}" stroke="{NAVY}" stroke-width="3"/>'
        f'<polygon points="{rp}" fill="{roof}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round"/>'
        f'<rect x="{x+w*0.58}" y="{y-h*0.6}" width="{w*0.24}" height="{h*0.6}" fill="{NAVY}"/>'
        f'<rect x="{x+w*0.16}" y="{y-h*0.66}" width="{w*0.26}" height="{w*0.22}" fill="{TEAL_L}" stroke="{NAVY}" stroke-width="2"/>'
    )


def fence(x, y, w, h, color=GREY_D):
    """Fence around the rectangle (x, y, w, h). A boundary that limits growth."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="3"/>']
    step = 16
    n = int(w // step)
    for i in range(n + 1):
        px = x + i * (w / n)
        out.append(f'<rect x="{px-3}" y="{y-10}" width="6" height="16" rx="1" fill="{color}"/>')
        out.append(f'<rect x="{px-3}" y="{y+h-6}" width="6" height="16" rx="1" fill="{color}"/>')
    m = int(h // step)
    for j in range(1, m):
        py = y + j * (h / m)
        out.append(f'<rect x="{x-8}" y="{py-3}" width="16" height="6" rx="1" fill="{color}"/>')
        out.append(f'<rect x="{x+w-8}" y="{py-3}" width="16" height="6" rx="1" fill="{color}"/>')
    return "".join(out)


def workshop(x, y, w, roof=TEAL):
    """Sawtooth-roof workshop = a build runner. Bottom-left at (x, y)."""
    h = w * 0.5
    o = []
    teeth = 3
    tw = w / teeth
    th = w * 0.2
    for i in range(teeth):
        x0 = x + i * tw
        o.append(f'<polygon points="{x0},{y-h} {x0},{y-h-th} {x0+tw},{y-h}" fill="{roof}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round"/>')
        o.append(f'<rect x="{x0+4}" y="{y-h-th+12}" width="{tw*0.14}" height="{th-16}" fill="{TEAL_L}"/>')
    o.append(f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{WHITE}" stroke="{NAVY}" stroke-width="3"/>')
    dw = w * 0.34
    o.append(f'<rect x="{x+w*0.56}" y="{y-h*0.62}" width="{dw}" height="{h*0.62}" fill="{GREY}" stroke="{NAVY}" stroke-width="3"/>')
    for i in range(1, 5):
        yy = y - h * 0.62 + i * h * 0.62 / 5
        o.append(f'<line x1="{x+w*0.56}" y1="{yy}" x2="{x+w*0.56+dw}" y2="{yy}" stroke="{METAL}" stroke-width="2"/>')
    o.append(gear(x + w * 0.27, y - h * 0.5, w * 0.08, NAVY2))
    return "".join(o)


def stall(x, y, c, s=1.0):
    """Market stall = an external package source. Bottom-centre at (x, y)."""
    w = 120 * s
    o = []
    o.append(f'<rect x="{x-w/2+4*s}" y="{y-118*s}" width="{8*s}" height="{118*s}" fill="{NAVY}"/>')
    o.append(f'<rect x="{x+w/2-12*s}" y="{y-118*s}" width="{8*s}" height="{118*s}" fill="{NAVY}"/>')
    o.append(f'<rect x="{x-w/2}" y="{y-48*s}" width="{w}" height="{48*s}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{3*s}"/>')
    for i in range(3):
        o.append(f'<rect x="{x-w/2+14*s+i*32*s}" y="{y-70*s}" width="{24*s}" height="{22*s}" rx="{3*s}" fill="{c}" opacity="{0.55+0.15*i}"/>')
    aw = w + 20 * s
    ax = x - aw / 2
    ay = y - 140 * s
    o.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{26*s}" fill="{c}"/>')
    n = 6
    for i in range(n):
        if i % 2:
            o.append(f'<rect x="{ax+i*aw/n}" y="{ay}" width="{aw/n}" height="{26*s}" fill="{WHITE}" opacity="0.75"/>')
    for i in range(n):
        o.append(f'<circle cx="{ax+aw/n*(i+0.5)}" cy="{ay+26*s}" r="{aw/n/2}" fill="{c if i%2==0 else "#FFFFFF"}"/>')
    o.append(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{26*s}" fill="none" stroke="{NAVY}" stroke-width="{2*s}"/>')
    return "".join(o)


def hotel_mini(x, y, w, h):
    """Hotel with lit windows, bottom-left (x, y), size w x h. Shared capacity."""
    random.seed(5)
    o = [f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{NAVY2}"/>',
         f'<rect x="{x-8}" y="{y-h-10}" width="{w+16}" height="12" fill="{NAVY}"/>']
    cols, rows = 5, 6
    cw, ch = w / cols, (h - 50) / rows
    for r in range(rows):
        for c in range(cols):
            o.append(f'<rect x="{x+c*cw+cw*0.2:.1f}" y="{y-h+14+r*ch:.1f}" width="{cw*0.6:.1f}" height="{ch*0.6:.1f}" rx="2" fill="{LIT if random.random()<0.6 else NAVY3}"/>')
    o.append(f'<rect x="{x+w/2-26}" y="{y-38}" width="52" height="38" fill="{TEAL_L}"/>')
    return "".join(o)


def tent(x, y, w, color):
    """Bottom-centre (x, y)."""
    h = w * 0.75
    return (f'<polygon points="{x-w/2},{y} {x},{y-h} {x+w/2},{y}" fill="{color}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round"/>'
            f'<polygon points="{x-w*0.12},{y} {x},{y-h*0.55} {x+w*0.12},{y}" fill="{NAVY}"/>'
            f'<line x1="{x}" y1="{y-h}" x2="{x}" y2="{y-h-18}" stroke="{NAVY}" stroke-width="3"/>')


def shack(x, y, w, c, lean=1):
    """Crooked DIY shack, bottom-centre (x, y), width w, roof colour c; lean=+1/-1 tilts it."""
    h = w * 0.62
    o = [f'<polygon points="{x-w/2},{y} {x+w/2},{y} {x+w/2+6*lean},{y-h+8} {x-w/2-5*lean},{y-h}" fill="{WOOD}" stroke="{WOOD_D}" stroke-width="3" stroke-linejoin="round"/>']
    for k in range(1, 5):
        px = x - w / 2 + k * w / 5
        o.append(f'<line x1="{px}" y1="{y}" x2="{px+3*lean}" y2="{y-h+6}" stroke="{WOOD_D}" stroke-width="2"/>')
    o.append(f'<polygon points="{x-w/2-18},{y-h+4} {x+6*lean},{y-h-w*0.36} {x+w/2+20},{y-h+12}" fill="{c}" stroke="{NAVY}" stroke-width="3" stroke-linejoin="round"/>')
    o.append(f'<rect x="{x-w*0.2}" y="{y-h-w*0.14}" width="{w*0.22}" height="{w*0.1}" fill="{GREY}" stroke="{GREY_D}" stroke-width="2" transform="rotate({-14*lean} {x-w*0.1} {y-h-w*0.1})"/>')
    o.append(f'<polygon points="{x+w*0.08},{y} {x+w*0.3},{y} {x+w*0.31},{y-h*0.62} {x+w*0.09},{y-h*0.6}" fill="{NAVY3}"/>')
    o.append(f'<rect x="{x-w*0.36}" y="{y-h*0.66}" width="{w*0.24}" height="{w*0.17}" fill="{TEAL_L}" stroke="{WOOD_D}" stroke-width="2" transform="rotate({4*lean} {x-w*0.24} {y-h*0.58})"/>')
    return "".join(o)


def builder(x, y, c, s=1.0, right=True):
    """Person with a raised hammer, feet at (x, y); right=False swings to the left."""
    hx = x + (34 if right else -34) * s
    hy = y - 112 * s
    o = [person(x, y, c, s, arms=[(hx, hy)])]
    o.append(f'<line x1="{hx}" y1="{hy}" x2="{hx + (10 if right else -10)*s}" y2="{hy-30*s}" stroke="{WOOD_D}" stroke-width="{6*s}" stroke-linecap="round"/>')
    o.append(f'<rect x="{hx-6*s}" y="{hy-44*s}" width="{34*s}" height="{14*s}" rx="3" fill="{GREY_D}" transform="rotate(-20 {hx} {hy-38*s})"/>')
    return "".join(o)



# ------------------------------------------------------------------ walls and boundaries

def wall_v(x, w, y1, y2, gaps=()):
    """Vertical navy wall (a boundary we control) from y1 to y2 with crenellations; gaps = [(ya, yb)] openings."""
    o = []
    segs = []
    cur = y1
    for a, b in sorted(gaps):
        segs.append((cur, a))
        cur = b
    segs.append((cur, y2))
    for a, b in segs:
        if b - a <= 0:
            continue
        o.append(f'<rect x="{x}" y="{a}" width="{w}" height="{b-a}" fill="{NAVY}"/>')
        r = 0
        yy = a + 28
        while yy < b:
            o.append(f'<line x1="{x}" y1="{yy}" x2="{x+w}" y2="{yy}" stroke="{NAVY3}" stroke-width="3"/>')
            off = w / 2 if r % 2 else w / 4
            o.append(f'<line x1="{x+off}" y1="{yy-28}" x2="{x+off}" y2="{yy}" stroke="{NAVY3}" stroke-width="3"/>')
            yy += 28
            r += 1
    for i in range(int(w // 22)):
        o.append(f'<rect x="{x + 3 + i*22}" y="{y1-22}" width="14" height="24" fill="{NAVY}"/>')
    return "".join(o)


def hole(x, y, w, h, c, web=False):
    """Opening in a wall at (x, y, w, h) with a coloured frame; web=True adds cobwebs (stale)."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFF6E5" stroke="{c}" stroke-width="5"/>']
    if web:
        o.append(f'<path d="M{x+2},{y+2} L{x+20},{y+2} M{x+2},{y+2} L{x+2},{y+20} M{x+2},{y+2} L{x+16},{y+16} '
                 f'M{x+2},{y+10} Q{x+8},{y+8} {x+10},{y+2} M{x+2},{y+16} Q{x+13},{y+13} {x+16},{y+2}" '
                 f'fill="none" stroke="{GREY_D}" stroke-width="1.5"/>')
        xr = x + w - 2
        o.append(f'<path d="M{xr},{y+h-2} L{xr-18},{y+h-2} M{xr},{y+h-2} L{xr},{y+h-18} M{xr},{y+h-2} L{xr-13},{y+h-13} '
                 f'M{xr},{y+h-10} Q{xr-7},{y+h-7} {xr-9},{y+h-2}" fill="none" stroke="{GREY_D}" stroke-width="1.5"/>')
    return "".join(o)


def crack(x, y):
    """Crack marks on a wall near (x, y)."""
    return (f'<polyline points="{x},{y} {x-14},{y-12} {x-8},{y-24} {x-20},{y-36}" fill="none" stroke="{NAVY3}" stroke-width="3"/>'
            f'<polyline points="{x+60},{y+30} {x+74},{y+42} {x+68},{y+56}" fill="none" stroke="{NAVY3}" stroke-width="3"/>')


def chain(x, y1, y2, color):
    """Vertical chain at x from y1 down to y2, in a team colour."""
    o = []
    y = y1
    i = 0
    while y < y2:
        if i % 2 == 0:
            o.append(f'<ellipse cx="{x}" cy="{y+9}" rx="7" ry="12" fill="none" stroke="{color}" stroke-width="4"/>')
        else:
            o.append(f'<line x1="{x}" y1="{y+2}" x2="{x}" y2="{y+16}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
        y += 18
        i += 1
    return "".join(o)



# ------------------------------------------------------------------ flow, gates and vehicles

def scanner(x, y1, y2, w=150):
    """Customs scanner arch. x = left edge."""
    o = [f'<rect x="{x}" y="{y1}" width="{w}" height="{y2-y1}" rx="14" fill="none" stroke="{ORANGE}" stroke-width="22"/>',
         f'<rect x="{x+11}" y="{y1+11}" width="{w-22}" height="{y2-y1-11}" fill="{TEAL}" opacity="0.13"/>']
    for i, c in enumerate((TEAMS[0], TEAMS[1], TEAMS[2])):
        o.append(f'<circle cx="{x+w/2-34+i*34}" cy="{y1-30}" r="12" fill="{c}" stroke="{NAVY}" stroke-width="3"/>')
    o.append(f'<rect x="{x+w/2-56}" y="{y1-50}" width="112" height="40" rx="10" fill="none" stroke="{NAVY}" stroke-width="3"/>')
    return "".join(o)


def conveyor(x1, x2, y):
    """Conveyor belt from x1 to x2 with its top at y."""
    o = [f'<rect x="{x1}" y="{y}" width="{x2-x1}" height="20" rx="10" fill="{GREY_D}"/>']
    for xx in range(int(x1) + 20, int(x2) - 10, 46):
        o.append(f'<circle cx="{xx}" cy="{y+10}" r="6" fill="{GREY}"/>')
    for xx in range(int(x1) + 40, int(x2) - 10, 260):
        o.append(f'<rect x="{xx}" y="{y+20}" width="10" height="{70}" fill="{GREY_D}"/>')
    return "".join(o)


def truck(x, y, s=1.0, cargo=True):
    """Delivery truck facing right, wheels on y, rear at x."""
    o = [f'<g transform="translate({x},{y}) scale({s})">']
    o.append(f'<rect x="0" y="-150" width="230" height="120" rx="8" fill="{WHITE}" stroke="{NAVY}" stroke-width="4"/>')
    if cargo:
        o.append(cbox(70, -70, 0.9))
        o.append(cbox(150, -70, 0.9))
    o.append(f'<path d="M234,-30 L234,-120 L300,-120 L338,-72 L338,-30 Z" fill="{TEAL}" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>')
    o.append(f'<path d="M248,-108 L294,-108 L322,-76 L248,-76 Z" fill="{TEAL_L}"/>')
    o.append(f'<rect x="-4" y="-34" width="346" height="12" rx="4" fill="{NAVY}"/>')
    for wx in (60, 270):
        o.append(f'<circle cx="{wx}" cy="-12" r="26" fill="{NAVY}"/><circle cx="{wx}" cy="-12" r="10" fill="{GREY}"/>')
    o.append("</g>")
    return "".join(o)


def arrow(x1, y1, x2, y2, color=NAVY2, w=4, dash=None, head=14):
    """Straight arrow from (x1, y1) to (x2, y2); dash e.g. '10 8' for dashed."""
    ang = math.atan2(y2 - y1, x2 - x1)
    bx = x2 - head * math.cos(ang)
    by = y2 - head * math.sin(ang)
    lx = bx + head * 0.55 * math.sin(ang)
    ly = by - head * 0.55 * math.cos(ang)
    rx = bx - head * 0.55 * math.sin(ang)
    ry = by + head * 0.55 * math.cos(ang)
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{bx}" y2="{by}" stroke="{color}" stroke-width="{w}"{d} stroke-linecap="round"/>'
        f'<polygon points="{x2},{y2} {lx},{ly} {rx},{ry}" fill="{color}"/>'
    )


def line(x1, y1, x2, y2, c, w=4, dash="10 8", op=1):
    """Straight line; dash=None for solid; op = opacity."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}"{d} stroke-linecap="round" opacity="{op}"/>'



# ------------------------------------------------------------------ gauges

def dial(cx, cy, r, v, icon, glow=None):
    """Gauge at (cx, cy), needle at v in 0..1. Returns (svg, knob_args); then add knob(*knob_args)."""
    o = []
    if glow:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r*1.7}" fill="url(#{glow})"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{WHITE}" stroke="{NAVY}" stroke-width="7"/>')
    for i in range(11):
        a = math.radians(135 + 27 * i)
        r1, r2 = r * 0.78, r * 0.9
        o.append(
            f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" '
            f'x2="{cx+r2*math.cos(a):.1f}" y2="{cy+r2*math.sin(a):.1f}" stroke="{GREY_D}" '
            f'stroke-width="{5 if i%5==0 else 3}" stroke-linecap="round"/>'
        )
    a = math.radians(135 + 270 * v)
    col = {"glowT": TEAL, "glowO": ORANGE}.get(glow, NAVY2)
    o.append(
        f'<line x1="{cx}" y1="{cy}" x2="{cx+r*0.72*math.cos(a):.1f}" y2="{cy+r*0.72*math.sin(a):.1f}" '
        f'stroke="{col}" stroke-width="9" stroke-linecap="round"/>'
    )
    return "".join(o), (cx, cy, r, col, icon)


def knob(cx, cy, r, col, icon):
    """Centre knob for a dial, with an icon ('servers' or a key)."""
    o = [f'<circle cx="{cx}" cy="{cy}" r="{r*0.36}" fill="{WHITE}" stroke="{col}" stroke-width="6"/>']
    if icon == "servers":
        o.append(servers(cx, cy + 3, 0.42, NAVY, TEAL_L))
    else:
        o.append(key(cx - 14, cy, 0.62, NAVY))
    return "".join(o)



# ------------------------------------------------------------------ diagram parts (labelled diagrams only)

def tick(cx, cy, color=TEAL):
    """Round tick at (cx, cy) for matrices (orange for the risky column)."""
    return (f'<circle cx="{cx}" cy="{cy}" r="22" fill="{color}"/>'
            f'<polyline points="{cx-10},{cy} {cx-3},{cy+8} {cx+11},{cy-8}" fill="none" stroke="white" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')


def dash(cx, cy):
    """Grey dash meaning 'not applicable'."""
    return f'<rect x="{cx-16}" y="{cy-3}" width="32" height="6" rx="3" fill="{GREY}"/>'


def badge(x, y, kind, fs=24, text=None):
    """Verdict pill, left edge x, centre y. kind: 'star' (goal, default text "North Star"), 'interim' ("Interim"),
    'nogo' ("No-go"), 'info' (teal, needs text). text overrides the label (keep it to 1-3 words)."""
    styles = {
        "star": ("#FFF1E2", None, "#B25E0E", "North Star"),
        "interim": ("#FFF1E2", ORANGE, "#C96A12", "Interim"),
        "nogo": ("#FBE3E2", BAD, BAD, "No-go"),
        "info": ("#E5F4F1", None, "#1F7A6F", ""),
        "public": ("#E5F4F1", None, "#1F7A6F", "Public targets only"),  # kept for the reference decks
    }
    fill, stroke, ink, default = styles.get(kind, styles["info"])
    t = text if text is not None else default
    icon_w = 34 if kind == "star" else 0
    w = len(t) * fs * 0.62 + 36 + icon_w
    st = f' stroke="{stroke}" stroke-width="3"' if stroke else ""
    o = f'<rect x="{x}" y="{y-23}" width="{w}" height="46" rx="23" fill="{fill}"{st}/>'
    if kind == "star":
        o += star(x + 27, y, 16)
    o += (f'<text x="{x + icon_w + (w - icon_w)/2}" y="{y+fs*0.37}" text-anchor="middle" font-family="{FONT}" '
          f'font-size="{fs}" font-weight="700" fill="{ink}">{esc(t)}</text>')
    return o


def chip(x, y, code, kind):
    """Path chip with a short code. kind: star (target) | base (interim) | ado (grey: stays where it is). Returns (svg, width)."""
    w, h = 80, 48
    if kind == "star":
        body = (f'<rect x="{x}" y="{y-h/2}" width="{w}" height="{h}" rx="12" fill="{TEAL}"/>'
                f'<text x="{x+34}" y="{y+10}" text-anchor="middle" font-family="{FONT}" font-size="27" font-weight="800" fill="white">{code}</text>'
                + star(x + w - 14, y - h / 2 + 4, 13, ORANGE, stroke=WHITE))
    elif kind == "base":
        body = (f'<rect x="{x+2}" y="{y-h/2+2}" width="{w-4}" height="{h-4}" rx="12" fill="{WHITE}" stroke="{ORANGE}" stroke-width="4"/>'
                f'<text x="{x+w/2}" y="{y+10}" text-anchor="middle" font-family="{FONT}" font-size="27" font-weight="800" fill="#C96A12">{code}</text>')
    else:
        w = 86
        body = (f'<rect x="{x}" y="{y-h/2}" width="{w}" height="{h}" rx="12" fill="{GREY_L}"/>'
                f'<text x="{x+w/2}" y="{y+9}" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="800" fill="{GREY_D}">{code}</text>')
    return body, w


def later_arrow(x, y, length=46):
    """Short dashed teal arrow meaning 'later step'."""
    return (f'<line x1="{x+6}" y1="{y}" x2="{x+length-12}" y2="{y}" stroke="{TEAL}" stroke-width="4" stroke-dasharray="7 6"/>'
            f'<polygon points="{x+length-4},{y} {x+length-16},{y-8} {x+length-16},{y+8}" fill="{TEAL}"/>')


def path_line(x, y, items, cond=None):
    """items: list of (code, kind); a later arrow between consecutive items."""
    o = []
    for i, (code, kind) in enumerate(items):
        svgc, w = chip(x, y, code, kind)
        o.append(svgc)
        x += w
        if i < len(items) - 1:
            o.append(later_arrow(x, y))
            x += 46
    if cond:
        o.append(f'<text x="{x+16}" y="{y+8}" font-family="{FONT}" font-size="23" fill="{GREY_D}">{cond}</text>')
    return "".join(o)



def diagram_box(x, y, w, h, title, lines=(), metaphor=None, accent=NAVY):
    """White rounded box with a coloured top bar. lines = grey sub-lines.
    metaphor = orange italic label under the box, tying it back to the picture story."""
    o = []
    if metaphor:
        pw = len(metaphor) * 12.5 + 30
        o.append(f'<rect x="{x+w/2-pw/2}" y="{y+h+14}" width="{pw}" height="40" rx="20" fill="#FFFFFF"/>')
    o += [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{WHITE}" stroke="{accent}" stroke-width="4" filter="url(#sh)"/>',
          f'<path d="M{x+2},{y+20} a18,18 0 0 1 18,-18 h{w-40} a18,18 0 0 1 18,18 v-6 h-{w-4}z" fill="{accent}"/>',
          f'<text x="{x+w/2}" y="{y+60}" text-anchor="middle" font-family="{FONT}" font-size="32" font-weight="700" fill="{NAVY}">{esc(title)}</text>']
    for i, ln in enumerate(lines):
        o.append(f'<text x="{x+w/2}" y="{y+104+i*36}" text-anchor="middle" font-family="{FONT}" font-size="25" fill="{GREY_D}">{esc(ln)}</text>')
    if metaphor:
        o.append(f'<text x="{x+w/2}" y="{y+h+42}" text-anchor="middle" font-family="{FONT}" font-size="25" font-style="italic" fill="{ORANGE}">{esc(metaphor)}</text>')
    return "".join(o)


def label(x, y, text, anchor="middle", size=22, color=GREY_D, italic=False, bold=False):
    """Text label. Use only in labelled diagrams, matrices and grids."""
    it = ' font-style="italic"' if italic else ''
    bd = ' font-weight="700"' if bold else ''
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{FONT}" font-size="{size}"{it}{bd} fill="{color}">{esc(str(text))}</text>'


def name_tag(x, y, text, color=NAVY, size=24, sub=None):
    """Short name under or beside an object in a DIRECT picture (1-3 words, e.g. "Runner pool").
    White pill with bold navy text, centred at (x, y); sub = optional grey second line (<= 4 words).
    Not used in metaphor pictures, which carry no words."""
    w = max(len(text) * size * 0.6, len(sub or "") * (size - 4) * 0.55) + 32
    h = size + 20 + (size + 4 if sub else 0)
    o = (f'<rect class="nametag" x="{x - w/2}" y="{y - (size + 20)/2}" width="{w}" height="{h}" rx="{min(h/2, 18)}" '
         f'fill="{WHITE}" stroke="{GREY_L}" stroke-width="2"/>'
         f'<text x="{x}" y="{y + size*0.36}" text-anchor="middle" font-family="{FONT}" font-size="{size}" '
         f'font-weight="700" fill="{color}">{esc(text)}</text>')
    if sub:
        o += (f'<text x="{x}" y="{y + size*0.36 + size + 2}" text-anchor="middle" font-family="{FONT}" '
              f'font-size="{size - 4}" fill="{GREY_D}">{esc(sub)}</text>')
    return o


def dashed_path(d, color=ORANGE, width=4, dash="12 9"):
    """Control / asynchronous path (orange) or 'later' path (teal)."""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'


def code_badge(x, cy, code, color=NAVY2, w=70, h=54, size=28):
    """Rounded square with a short code such as S1, T3, X2."""
    return (f'<rect x="{x}" y="{cy-h/2}" width="{w}" height="{h}" rx="11" fill="{color}"/>'
            f'<text x="{x+w/2}" y="{cy+size*0.36}" text-anchor="middle" font-family="{FONT}" font-size="{size}" font-weight="800" fill="white">{code}</text>')


def row_band(x, y, w, h, i):
    """Alternating rounded row background for matrices and grids."""
    fill = WHITE if i % 2 == 0 else "#F1F4F8"
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{GREY_L}" stroke-width="2"/>'


# ------------------------------------------------------------------ construction helpers (use these when inventing new objects)
OUTLINE = 3          # navy outline width for objects; 4 for big structures; none for small details
OUTLINE_BIG = 4
PERSON_H = 95        # a person at s=1 is ~95 units tall: use it to size new objects


def place(fragment, x, y, s=1.0, rot=0):
    """Move/scale/rotate a fragment drawn around its own origin (0, 0) = its bottom-centre."""
    r = f" rotate({rot})" if rot else ""
    return f'<g transform="translate({x},{y}) scale({s}){r}">{fragment}</g>'


def tag(x, y, kind="ok", r=15):
    """State tag at (x, y), usually the object's top-right corner. kind: ok (tick) | bad (cross) | warn (!)."""
    if kind == "ok":
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{OK}"/>'
                f'<polyline points="{x-r*0.47},{y} {x-r*0.13},{y+r*0.33} {x+r*0.47},{y-r*0.33}" fill="none" stroke="white" stroke-width="{r*0.27}" stroke-linecap="round" stroke-linejoin="round"/>')
    if kind == "bad":
        k = r * 0.4
        return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{BAD}"/>'
                f'<line x1="{x-k}" y1="{y-k}" x2="{x+k}" y2="{y+k}" stroke="white" stroke-width="{r*0.27}" stroke-linecap="round"/>'
                f'<line x1="{x+k}" y1="{y-k}" x2="{x-k}" y2="{y+k}" stroke="white" stroke-width="{r*0.27}" stroke-linecap="round"/>')
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ORANGE}"/>'
            f'<rect x="{x-r*0.13}" y="{y-r*0.6}" width="{r*0.27}" height="{r*0.73}" rx="{r*0.13}" fill="white"/>'
            f'<circle cx="{x}" cy="{y+r*0.53}" r="{r*0.17}" fill="white"/>')


def ghost(fragment, opacity=0.45):
    """Legacy / old / going away: the same object at 45 % opacity (draw it in METAL greys if possible)."""
    return f'<g opacity="{opacity}">{fragment}</g>'


def tilt(fragment, deg, cx, cy):
    """Makeshift / unmanaged / at risk: tilt 2-5 degrees around (cx, cy)."""
    return f'<g transform="rotate({deg} {cx} {cy})">{fragment}</g>'


def glow(cx, cy, r=95, color="orange"):
    """Soft radial glow behind the one thing that matters most (orange) or healthy capacity (teal)."""
    gid = "glowO" if color == "orange" else "glowT"
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>'


def icon_svg(fragment, s=1.0, backdrop=True, size=320):
    """Stand-alone icon: object drawn around (0, 0) = bottom-centre, fitting x -140..140, y -250..0.
    Display at 120 px or larger so outlines stay crisp."""
    bd = f'<circle cx="{size/2}" cy="{size/2}" r="{size/2-10}" fill="#EDF1F5"/>' if backdrop else ""
    return svg(bd + place(fragment, size / 2, size * 0.82, s), bg="none", vb=(0, 0, size, size))


def save_icon(name, fragment, s=1.0, backdrop=True, out_dir="."):
    """Write <out_dir>/<name>.svg as a 320 x 320 icon."""
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".svg")
    with open(path, "w", encoding="utf-8") as f:
        f.write(icon_svg(fragment, s, backdrop))
    return path


# ------------------------------------------------------------------ new objects built only from the construction rules (examples to copy)
def database(x, y, s=1.0, body=NAVY2, top=TEAL_L):
    """Data store. Recipe: rect + bottom ellipse + top ellipse + 2 band arcs. Body NAVY2 (ours), top TEAL_L."""
    w, h, ry = 120 * s, 130 * s, 18 * s
    o = [f'<ellipse cx="{x}" cy="{y-ry}" rx="{w/2}" ry="{ry}" fill="{body}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>',
         f'<rect x="{x-w/2}" y="{y-ry-h}" width="{w}" height="{h}" fill="{body}"/>',
         f'<line x1="{x-w/2}" y1="{y-ry-h}" x2="{x-w/2}" y2="{y-ry}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>',
         f'<line x1="{x+w/2}" y1="{y-ry-h}" x2="{x+w/2}" y2="{y-ry}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>']
    for k in (1, 2):
        yy = y - ry - h * k / 3
        o.append(f'<path d="M{x-w/2},{yy} a{w/2},{ry} 0 0 0 {w},0" fill="none" stroke="{top}" stroke-width="{4*s}"/>')
    o.append(f'<ellipse cx="{x}" cy="{y-ry-h}" rx="{w/2}" ry="{ry}" fill="{top}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>')
    return "".join(o)


def padlock(x, y, s=1.0, color=NAVY2):
    """Lock / protected. Recipe: METAL arc shackle + rounded body + keyhole (circle + bar) in TEAL_L."""
    return (f'<path d="M{x-30*s},{y-84*s} v{-28*s} a{30*s},{30*s} 0 0 1 {60*s},0 v{28*s}" fill="none" stroke="{METAL}" stroke-width="{13*s}" stroke-linecap="round"/>'
            f'<rect x="{x-52*s}" y="{y-92*s}" width="{104*s}" height="{92*s}" rx="{14*s}" fill="{color}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>'
            f'<circle cx="{x}" cy="{y-56*s}" r="{11*s}" fill="{TEAL_L}"/><rect x="{x-5*s}" y="{y-54*s}" width="{10*s}" height="{24*s}" rx="{4*s}" fill="{TEAL_L}"/>')


def shield(x, y, s=1.0, color=NAVY2, mark=True):
    """Protection / policy. Recipe: one shield path + white tick."""
    def p(dx, dy):
        return f"{x+dx*s},{y+dy*s}"
    d = (f"M{p(0,-150)} C{p(30,-136)} {p(58,-130)} {p(72,-130)} L{p(72,-76)} C{p(72,-36)} {p(36,-12)} {p(0,0)} "
         f"C{p(-36,-12)} {p(-72,-36)} {p(-72,-76)} L{p(-72,-130)} C{p(-58,-130)} {p(-30,-136)} {p(0,-150)} Z")
    o = f'<path d="{d}" fill="{color}" stroke="{NAVY}" stroke-width="{OUTLINE}" stroke-linejoin="round"/>'
    if mark:
        o += f'<polyline points="{p(-28,-76)} {p(-8,-56)} {p(30,-98)}" fill="none" stroke="white" stroke-width="{12*s}" stroke-linecap="round" stroke-linejoin="round"/>'
    return o


def document(x, y, s=1.0, stripe=TEAMS[5]):
    """Document / policy / spec. Recipe: white page with folded corner, a colour stripe, grey bars instead of text."""
    def p(dx, dy):
        return f"{x+dx*s},{y+dy*s}"
    o = [f'<path d="M{p(-55,0)} L{p(-55,-140)} L{p(28,-140)} L{p(55,-113)} L{p(55,0)} Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OUTLINE}" stroke-linejoin="round"/>',
         f'<path d="M{p(28,-140)} L{p(28,-113)} L{p(55,-113)} Z" fill="{GREY_L}" stroke="{NAVY}" stroke-width="2" stroke-linejoin="round"/>',
         f'<rect x="{x-40*s}" y="{y-120*s}" width="{48*s}" height="{10*s}" rx="{3*s}" fill="{stripe}"/>']
    for i, w in enumerate((80, 68, 80, 52)):
        o.append(f'<rect x="{x-40*s}" y="{y-(92-i*18)*s}" width="{w*s}" height="{7*s}" rx="{3*s}" fill="{GREY}"/>')
    return "".join(o)


def magnifier(x, y, s=1.0):
    """Inspection / review. Recipe: NAVY ring with translucent TEAL_L lens + thick WOOD_D handle."""
    return (f'<line x1="{x+14*s}" y1="{y-60*s}" x2="{x+50*s}" y2="{y-16*s}" stroke="{WOOD_D}" stroke-width="{18*s}" stroke-linecap="round"/>'
            f'<circle cx="{x-18*s}" cy="{y-96*s}" r="{44*s}" fill="{TEAL_L}" fill-opacity="0.35" stroke="{NAVY}" stroke-width="{10*s}"/>')


def laptop(x, y, s=1.0):
    """Workstation / developer. Recipe: NAVY lid + TEAL_L screen with two pale bars + NAVY3 trapezoid base."""
    def p(dx, dy):
        return f"{x+dx*s},{y+dy*s}"
    return (f'<rect x="{x-80*s}" y="{y-132*s}" width="{160*s}" height="{106*s}" rx="{8*s}" fill="{NAVY}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>'
            f'<rect x="{x-68*s}" y="{y-121*s}" width="{136*s}" height="{84*s}" rx="{4*s}" fill="{TEAL_L}"/>'
            f'<rect x="{x-52*s}" y="{y-104*s}" width="{70*s}" height="{8*s}" rx="{4*s}" fill="white" opacity="0.8"/>'
            f'<rect x="{x-52*s}" y="{y-88*s}" width="{96*s}" height="{8*s}" rx="{4*s}" fill="white" opacity="0.6"/>'
            f'<path d="M{p(-100,0)} L{p(100,0)} L{p(86,-24)} L{p(-86,-24)} Z" fill="{NAVY3}" stroke="{NAVY}" stroke-width="{OUTLINE}" stroke-linejoin="round"/>'
            f'<rect x="{x-20*s}" y="{y-14*s}" width="{40*s}" height="{6*s}" rx="{3*s}" fill="{METAL}"/>')


def robot(x, y, s=1.0, color=NAVY2):
    """AI agent / automation. Recipe: pill body like a person + white head with a TEAL visor (no face) + antenna."""
    return (f'<line x1="{x-26*s}" y1="{y-56*s}" x2="{x-44*s}" y2="{y-28*s}" stroke="{color}" stroke-width="{11*s}" stroke-linecap="round"/>'
            f'<line x1="{x+26*s}" y1="{y-56*s}" x2="{x+44*s}" y2="{y-28*s}" stroke="{color}" stroke-width="{11*s}" stroke-linecap="round"/>'
            f'<rect x="{x-28*s}" y="{y-72*s}" width="{56*s}" height="{72*s}" rx="{16*s}" fill="{color}"/>'
            f'<line x1="{x}" y1="{y-130*s}" x2="{x}" y2="{y-150*s}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>'
            f'<circle cx="{x}" cy="{y-154*s}" r="{7*s}" fill="{TEAL}"/>'
            f'<rect x="{x-32*s}" y="{y-130*s}" width="{64*s}" height="{52*s}" rx="{14*s}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>'
            f'<rect x="{x-23*s}" y="{y-115*s}" width="{46*s}" height="{17*s}" rx="{8.5*s}" fill="{TEAL}"/>')


def lightbulb(x, y, s=1.0):
    """Idea / insight. Recipe: LIT circle + METAL bands + NAVY tip; ORANGE_L rays (not the accent orange)."""
    o = []
    for a in (-160, -125, -90, -55, -20):
        r = math.radians(a)
        cx, cy = x, y - 100 * s
        o.append(f'<line x1="{cx+56*s*math.cos(r):.1f}" y1="{cy+56*s*math.sin(r):.1f}" x2="{cx+76*s*math.cos(r):.1f}" y2="{cy+76*s*math.sin(r):.1f}" stroke="{ORANGE_L}" stroke-width="{7*s}" stroke-linecap="round"/>')
    o += [f'<circle cx="{x}" cy="{y-100*s}" r="{42*s}" fill="{LIT}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>',
          f'<rect x="{x-20*s}" y="{y-64*s}" width="{40*s}" height="{14*s}" fill="{LIT}"/>',
          f'<rect x="{x-22*s}" y="{y-54*s}" width="{44*s}" height="{13*s}" rx="{3*s}" fill="{METAL}" stroke="{NAVY}" stroke-width="2"/>',
          f'<rect x="{x-18*s}" y="{y-40*s}" width="{36*s}" height="{12*s}" rx="{3*s}" fill="{METAL}" stroke="{NAVY}" stroke-width="2"/>',
          f'<rect x="{x-9*s}" y="{y-27*s}" width="{18*s}" height="{9*s}" rx="{3*s}" fill="{NAVY}"/>']
    return "".join(o)


def signpost(x, y, s=1.0, left=NAVY2, right=TEAL):
    """Choice / options / direction. Recipe: WOOD_D post + two arrow-shaped boards (no words on them)."""
    def p(dx, dy):
        return f"{x+dx*s},{y+dy*s}"
    return (f'<rect x="{x-7*s}" y="{y-180*s}" width="{14*s}" height="{180*s}" rx="{3*s}" fill="{WOOD_D}"/>'
            f'<path d="M{p(-12,-172)} L{p(78,-172)} L{p(100,-150)} L{p(78,-128)} L{p(-12,-128)} Z" fill="{right}" stroke="{NAVY}" stroke-width="{OUTLINE}" stroke-linejoin="round"/>'
            f'<path d="M{p(12,-116)} L{p(-78,-116)} L{p(-100,-94)} L{p(-78,-72)} L{p(12,-72)} Z" fill="{left}" stroke="{NAVY}" stroke-width="{OUTLINE}" stroke-linejoin="round"/>')


def coins(x, y, s=1.0, n=4):
    """Cost / budget. Recipe: stacked discs (rect + ellipse each) in LIT with navy edges."""
    o = []
    for i in range(n):
        cy = y - 14 * s - i * 17 * s
        o.append(f'<rect x="{x-42*s}" y="{cy-8*s}" width="{84*s}" height="{17*s}" fill="{LIT}" stroke="{NAVY}" stroke-width="2"/>')
        o.append(f'<ellipse cx="{x}" cy="{cy+9*s}" rx="{42*s}" ry="{9*s}" fill="{LIT}" stroke="{NAVY}" stroke-width="2"/>')
        o.append(f'<rect x="{x-40*s}" y="{cy-6*s}" width="{80*s}" height="{15*s}" fill="{LIT}"/>')
        o.append(f'<ellipse cx="{x}" cy="{cy-8*s}" rx="{42*s}" ry="{9*s}" fill="#FFE8B8" stroke="{NAVY}" stroke-width="2"/>')
    return "".join(o)


def clipboard(x, y, s=1.0, done=3, rows=4):
    """Checklist / compliance. Recipe: WOOD board + white paper + METAL clip + rows of OK ticks and grey bars."""
    o = [f'<rect x="{x-56*s}" y="{y-152*s}" width="{112*s}" height="{152*s}" rx="{10*s}" fill="{WOOD}" stroke="{NAVY}" stroke-width="{OUTLINE}"/>',
         f'<rect x="{x-45*s}" y="{y-134*s}" width="{90*s}" height="{124*s}" rx="{4*s}" fill="{WHITE}"/>',
         f'<rect x="{x-22*s}" y="{y-162*s}" width="{44*s}" height="{20*s}" rx="{5*s}" fill="{METAL}" stroke="{NAVY}" stroke-width="2"/>']
    for i in range(rows):
        yy = y - (118 - i * 28) * s
        o.append(f'<rect x="{x-35*s}" y="{yy}" width="{16*s}" height="{16*s}" rx="{3*s}" fill="none" stroke="{GREY_D}" stroke-width="2"/>')
        if i < done:
            o.append(f'<polyline points="{x-32*s},{yy+8*s} {x-27*s},{yy+13*s} {x-18*s},{yy+2*s}" fill="none" stroke="{OK}" stroke-width="{4*s}" stroke-linecap="round" stroke-linejoin="round"/>')
        o.append(f'<rect x="{x-12*s}" y="{yy+5*s}" width="{44*s}" height="{6*s}" rx="{3*s}" fill="{GREY}"/>')
    return "".join(o)



# ------------------------------------------------------------------ general object library
# Everyday objects (people, money, rules, time, places, care) and the object registry used by
# `./art objects` (catalogue) and `./art icons`. See articulate/objects.py.
from .objects import *  # noqa: E402,F401,F403
from .objects import OBJECTS, obj, register  # noqa: E402,F401

if __name__ == "__main__":
    # Smoke test: one tiny scene using a few primitives.
    body = (ground(780) + workshop(200, 780, 300) + conveyor(480, 1300, 742)
            + scanner(900, 560, 742, 130) + cbox(700, 714, 1.0) + cbox(1150, 714, 1.0, "ok")
            + person(1400, 800, TEAMS[1], 1.6))
    print(save("artkit-smoke-test", body))
