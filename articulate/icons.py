"""Object catalogue, size lineup and icon export.

  ./art objects                    style/reference/catalogue.png: every library object as an icon,
                                   with its name, usual meaning and a 64 px silhouette test
  ./art objects <p>                the same plus the project's own objects (@obj in pictures.py),
                                   written to projects/<p>/.build/objects.png
  ./art objects <p> --only a,b,c   review sheet for new objects: icons + 64 px + a lineup at true
                                   size next to a person (STYLE-GUIDE §4.8 rules 6 and 10)
  ./art icons <p> [name[:state] ...]   320 px icons (SVG + PNG) into projects/<p>/out/icons/;
                                   without names, the `icons:` list in scenes.yaml. state: ok|bad|warn

Objects are measured by rendering them once, so any object fits its icon regardless of anchor.
"""
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import artkit as ak
from .common import MUTED_COL, STYLE, TEXT_COL, font, need, run, wrap
from .styles import current as current_style

MEASURE_VB = (-800, -1000, 1600, 1200)     # objects are drawn around (0, 0) and fit in here
CAT_ORDER = ["people", "places", "money", "rules", "time", "world", "care", "states", "general", "project"]


def _render(svg_text, width):
    from PIL import Image
    with tempfile.TemporaryDirectory() as td:
        f, png = Path(td) / "o.svg", Path(td) / "o.png"
        f.write_text(current_style().apply(svg_text), encoding="utf-8")
        run(["rsvg-convert", "-w", str(int(width)), f, "-o", png])
        return Image.open(png).convert("RGBA").copy()


def measure(fragment):
    """Bounding box (x0, y0, x1, y1) of a fragment in canvas units (faint glows ignored)."""
    vx, vy, vw, vh = MEASURE_VB
    im = _render(ak.svg(fragment, bg="none", vb=MEASURE_VB, css="#bg{display:none}"), vw / 2)
    bb = im.getchannel("A").point(lambda a: 255 if a > 60 else 0).getbbox()
    if not bb:
        return (-50, -100, 50, 0)
    k = vw / im.width
    return (vx + bb[0] * k, vy + bb[1] * k, vx + bb[2] * k, vy + bb[3] * k)


def fitted(fragment, box, cx, cy, bbox=None):
    """The fragment scaled and moved so its bounding box is centred in a box x box square at (cx, cy)."""
    x0, y0, x1, y1 = bbox or measure(fragment)
    k = box / max(x1 - x0, y1 - y0, 1)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<g transform="translate({cx:.1f},{cy:.1f}) scale({k:.4f}) translate({-mx:.1f},{-my:.1f})">{fragment}</g>',
            ((x1 - x0) * k, (y1 - y0) * k))


def icon_svg(fragment, size=320, state=None, backdrop=True, bbox=None):
    """STYLE-GUIDE §4.9: one object on a soft circle, about 62 % of the canvas; optional state tag."""
    c = size / 2
    body, (w, h) = fitted(fragment, size * 0.62, c, c, bbox)
    bd = f'<circle cx="{c}" cy="{c}" r="{c - 10}" fill="#EDF1F5"/>' if backdrop else ""
    tag = ""
    if state:
        tx, ty = min(c + w / 2, size * 0.80), max(c - h / 2, size * 0.20)
        tag = ak.tag(tx, ty, state, r=size * 0.075)
    return ak.svg(bd + body + tag, bg="none", vb=(0, 0, size, size), css="#bg{display:none}")


# ---------------------------------------------------------------------- collecting objects
def collect(project=None):
    """[(name, entry, is_project_object)] for the library and, if given, the project's pictures.py."""
    before = set(ak.OBJECTS)
    if project is not None:
        from .draw import load_pictures
        load_pictures(project)
    own = set(ak.OBJECTS) - before
    items = [(n, e, n in own) for n, e in ak.OBJECTS.items()]
    key = lambda it: (0 if it[2] else 1, CAT_ORDER.index(it[1]["category"]) if it[1]["category"] in CAT_ORDER else 99, it[0])  # noqa: E731
    return sorted(items, key=key)


# ---------------------------------------------------------------------- sheets
def tile(name, entry, own, tw=300):
    from PIL import Image, ImageDraw
    frag = entry["draw"]()
    bb = measure(frag)
    big = _render(icon_svg(frag, 320, bbox=bb), 230)
    small = _render(icon_svg(frag, 320, bbox=bb), 64)
    im = Image.new("RGB", (tw, 350), (255, 255, 255))
    im.paste(big, ((tw - 230) // 2, 10), big)
    d = ImageDraw.Draw(im)
    d.rectangle([tw - 76, 10, tw - 8, 78], outline=(226, 232, 240))
    im.paste(small, (tw - 74, 12), small)
    d.text((14, 248), name + ("  ·  project" if own else ""), font=font(20, "SemiBold"), fill=TEXT_COL)
    for i, ln in enumerate(wrap(entry["meaning"], 16, tw - 28)[:3]):
        d.text((14, 278 + i * 21), ln, font=font(16), fill=MUTED_COL)
    return im, bb


def lineup(items, width=1800):
    """Objects at their true relative size, standing on one line next to a person."""
    from PIL import Image
    parts, x = [], 0.0
    entries = [("person", {"draw": lambda: ak.person(0, 0, ak.TEAMS[1])})] + [(n, e) for n, e, _ in items if n != "person"]
    top = 0
    for name, e in entries:
        frag = e["draw"]()
        x0, y0, x1, y1 = measure(frag)
        parts.append(f'<g transform="translate({x - x0:.1f},{-y1:.1f})">{frag}</g>')
        top = min(top, y0 - y1)
        x += (x1 - x0) + 60
    vb = (-40, top - 40, x + 20, -top + 70)
    ground = f'<line x1="-40" y1="2" x2="{x}" y2="2" stroke="{ak.GREY}" stroke-width="4"/>'
    im = _render(ak.svg(ground + "".join(parts), bg="#FFFFFF", vb=vb), width)
    return im


def sheet(items, out, cols=6, with_lineup=False, title=None):
    from PIL import Image, ImageDraw
    need("rsvg-convert", "Install librsvg.")
    with ThreadPoolExecutor(max_workers=8) as ex:
        tiles = list(ex.map(lambda it: tile(*it)[0], items))
    tw, th = 300, 350
    rows = (len(tiles) + cols - 1) // cols
    head = 70 if title else 10
    lu = lineup(items, cols * tw) if with_lineup else None
    H = head + rows * th + (lu.height + 60 if lu else 0) + 10
    page = Image.new("RGB", (cols * tw + 20, H), (255, 255, 255))
    d = ImageDraw.Draw(page)
    if title:
        d.text((14, 18), title, font=font(30, "Bold"), fill=(0x22, 0x44, 0x66))
    for i, t in enumerate(tiles):
        page.paste(t, (10 + (i % cols) * tw, head + (i // cols) * th))
    if lu:
        y = head + rows * th + 20
        d.text((14, y), "True size, next to a person (95 units tall)", font=font(20, "SemiBold"), fill=TEXT_COL)
        page.paste(lu, (10, y + 36))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    page.save(out)
    print(" ", out)
    return out


def objects_command(project=None, only=None):
    items = collect(project)
    if only:
        names = [n.strip() for n in only.split(",") if n.strip()]
        missing = [n for n in names if n not in ak.OBJECTS]
        if missing:
            raise SystemExit(f"not registered: {', '.join(missing)} (decorate the function with @obj(...))")
        items = [it for it in items if it[0] in names]
        items.sort(key=lambda it: names.index(it[0]))
        base = project.build_dir if project else STYLE.parent / ".build"
        return sheet(items, base / "objects-review.png", cols=min(6, max(3, len(items))), with_lineup=True,
                     title="Object review: icon, 64 px silhouette, true size")
    if project is None:
        return sheet(items, STYLE / "reference" / "catalogue.png", title="Object catalogue")
    return sheet(items, project.build_dir / "objects.png", title=f"Objects for {project.name}")


def icons_command(project, names=None, size=320):
    from .draw import load_pictures
    load_pictures(project)
    names = names or [str(n) for n in (project.data.get("icons") or [])]
    if not names:
        raise SystemExit("no icon names given and no `icons:` list in scenes.yaml")
    out = project.out / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for spec in names:
        name, _, state = spec.partition(":")
        if name not in ak.OBJECTS:
            raise SystemExit(f"'{name}' is not a registered object (see ./art objects)")
        stem = name + (f"-{state}" if state else "")
        svg_text = icon_svg(ak.OBJECTS[name]["draw"](), size, state or None)
        (out / f"{stem}.svg").write_text(current_style().apply(svg_text), encoding="utf-8")
        _render(svg_text, size).save(out / f"{stem}.png")
        print(" ", out / f"{stem}.png")
