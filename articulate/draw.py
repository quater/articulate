"""Scene pictures.

For every scene this runs the project's pictures.py (one function per scene, built
with artkit) and writes:
  out/pictures/NN-id.svg / .png     the full picture (slides, documents)
  .build/layers/<id>/               the picture split into its layer() steps, sized
                                    for the video frame, plus layers.json
Table and rules scenes get a picture generated from their table/items fields.
"""
import importlib.util
import json
import re
import shutil
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import artkit as ak
from .common import MUTED_COL, TEXT_COL, font, need, run, wrap
from .stage import geometry
from .styles import _rgb, current as current_style

STEP_RE = re.compile(r'<g id="step-([A-Za-z0-9_-]+)" class="step">')
CSS_BASE = "#body > .step{display:none}"


def css_only(step):
    return f"#bg{{display:none}} #body > :not(#step-{step}){{display:none}}"


# ---------------------------------------------------------------------- sources
def load_pictures(project):
    f = project.dir / "pictures.py"
    if not f.exists():
        return None
    spec = importlib.util.spec_from_file_location(f"pictures_{project.name.replace('-', '_')}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def scene_body(scene, mod):
    """(body, viewBox, background) for a scene; body is None if there is no picture.
    A picture function returns body, (body, viewBox) or (body, viewBox, background)."""
    fn = getattr(mod, scene.picture_fn, None) if mod else None
    if fn:
        r = fn()
        body, vb, bg = (tuple(r) if isinstance(r, tuple) else (r,)) + (None, None, None)[:3 - (len(r) if isinstance(r, tuple) else 1)]
        return body, vb, bg or ak.BG
    if scene.layout == "table":
        return table_picture(scene) + (ak.WHITE,)
    if scene.layout == "rules":
        return rules_picture(scene) + (ak.WHITE,)
    return None, None, ak.BG


def placeholder(scene):
    """Shown until the picture function exists, so timing and video can be previewed."""
    return (f'<rect x="60" y="60" width="1480" height="780" rx="24" fill="none" stroke="{ak.GREY}" '
            f'stroke-width="4" stroke-dasharray="18 14"/>'
            + ak.label(800, 450, f"picture '{scene.picture_fn}()' not drawn yet", size=40, color=ak.GREY_D)), None, ak.BG


# ---------------------------------------------------------------------- generated pictures
def _text_lines(x, y, lines, size, color, bold=False, anchor="start", lh=1.3):
    """Lines of text; y is the top of the first line."""
    out = []
    for i, ln in enumerate(lines):
        out.append(ak.label(x, y + size * 0.82 + i * size * lh, ln, anchor=anchor, size=size, color=color, bold=bold))
    return "".join(out)


def _hex(rgb):
    return "#%02X%02X%02X" % rgb


def table_picture(scene):
    """Matrix layout (STYLE-GUIDE 4.6 D): bold first column, alternating row bands.
    Each row is one build step: row-1, row-2, ..."""
    t = scene.raw.get("table") or {}
    header = [str(h or "") for h in (t.get("header") or [])]
    rows = [[str(c) for c in r] for r in (t.get("rows") or [])]
    ncol = max([len(header)] + [len(r) for r in rows] + [1])
    fs = 28 if scene.raw.get("dense") else 34
    lh = fs * 1.3
    x0, total = 40, 1520
    widest = max([font(fs, "Bold").getlength(r[0]) for r in rows if r] + [160])
    first = min(440, max(240, widest + 64)) if ncol > 1 else total
    rest = (total - first) / (ncol - 1) if ncol > 1 else 0
    widths = [first] + [rest] * (ncol - 1)
    xs = [x0 + sum(widths[:c]) for c in range(ncol)]
    parts, y = [], 30
    if any(header):
        hl = [wrap(h, fs, widths[c] - 48, "Bold") for c, h in enumerate(header)]
        hh = max(len(x) for x in hl) * lh
        for c, lines in enumerate(hl):
            parts.append(_text_lines(xs[c] + 26, y, lines, fs, ak.NAVY, bold=True))
        y += hh + 14
        parts.append(f'<line x1="{x0}" y1="{y}" x2="{x0 + total}" y2="{y}" stroke="{ak.GREY}" stroke-width="3"/>')
        y += 14
    for i, row in enumerate(rows):
        cells = [wrap(cell, fs, widths[c] - 52, "Bold" if c == 0 else "Regular") for c, cell in enumerate(row)]
        h = max(len(x) for x in cells) * lh + 40
        band = [ak.row_band(x0, y, total, h, i)]
        for c, lines in enumerate(cells):
            col = ak.NAVY if c == 0 else _hex(TEXT_COL)
            band.append(_text_lines(xs[c] + 26, y + 20, lines, fs, col, bold=(c == 0)))
        parts.append(ak.layer(f"row-{i + 1}", *band))
        y += h + 10
    return "".join(parts), (0, 0, 1600, max(int(y + 20), 300))


def rules_picture(scene):
    """Rules: a bold rule plus one sentence each, numbered, or marked when an item has a third
    element "ok" (do), "bad" (don't) or "warn" (careful). Each item is one build step: item-1, ..."""
    items = scene.raw.get("items") or []
    parts, y = [], 30
    for i, it in enumerate(items):
        rule, sentence, mark = (list(it) + ["", "", ""])[:3]
        rl = wrap(rule, 36, 1340, "Bold")
        sl = wrap(sentence, 30, 1340)
        h = len(rl) * 36 * 1.3 + len(sl) * 30 * 1.35 + 34
        badge = ak.tag(93, y + 36, mark, r=32) if mark in ("ok", "bad", "warn") else \
            ak.code_badge(60, y + 36, str(i + 1), ak.NAVY2, w=66, h=66, size=32)
        g = [badge,
             _text_lines(170, y + 4, rl, 36, ak.NAVY, bold=True),
             _text_lines(170, y + 4 + len(rl) * 36 * 1.3 + 6, sl, 30, _hex(MUTED_COL), lh=1.35)]
        parts.append(ak.layer(f"item-{i + 1}", *g))
        y += max(h, 96) + 18
    return "".join(parts), (0, 0, 1600, max(int(y + 10), 300))


# ---------------------------------------------------------------------- rendering
def rsvg(svg_text, png, width):
    svg_text = current_style().apply(svg_text)
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as f:
        f.write(svg_text)
    try:
        run(["rsvg-convert", "-w", str(int(width)), f.name, "-o", png])
    finally:
        Path(f.name).unlink(missing_ok=True)


def steps_in(body):
    seen = []
    for s in STEP_RE.findall(body):
        if s not in seen:
            seen.append(s)
    return seen


def build_scene(project, scene, mod, mode):
    from PIL import Image
    body, vb, bg = scene_body(scene, mod)
    missing = body is None
    if missing:
        body, vb, bg = placeholder(scene)
    vb = vb or (0, 0, ak.W, ak.H)
    aspect = vb[2] / vb[3]
    pics = project.out / "pictures"
    pics.mkdir(parents=True, exist_ok=True)
    # the still picture shows the end state: layers that fade out during the scene are left out
    gone = [str(b["step"]) for b in scene.build if b.get("out") is not None]
    hide = "".join(f"#step-{g}{{display:none}}" for g in gone) or None
    full = ak.svg(body, bg=bg, vb=vb, css=hide)
    (pics / f"{scene.stem}.svg").write_text(current_style().apply(full), encoding="utf-8")
    rsvg(full, pics / f"{scene.stem}.png", 1920)

    g = geometry(scene.layout, aspect, mode)
    pw = g["pic"][2]
    ldir = project.build_dir / "layers" / scene.id
    shutil.rmtree(ldir, ignore_errors=True)
    ldir.mkdir(parents=True)
    rsvg(ak.svg(body, bg=bg, vb=vb, css=CSS_BASE), ldir / "base.png", pw)
    steps, boxes = steps_in(body), {}
    for st in steps:
        f = ldir / f"step-{st}.png"
        rsvg(ak.svg(body, vb=vb, css=css_only(st)), f, pw)
        im = Image.open(f)
        bb = im.getbbox()
        if bb:
            im.crop(bb).save(f)
            boxes[st] = list(bb)
        else:
            boxes[st] = None
    size = Image.open(ldir / "base.png").size
    problems = [] if missing else lint(project, scene, body, vb, gone, pics / f"{scene.stem}.png", steps, boxes, size)
    meta = {"steps": steps, "boxes": boxes, "size": list(size), "units": size[0] / vb[2],
            "aspect": aspect, "layout": scene.layout, "mode": mode, "placeholder": missing, "lint": problems}
    (ldir / "layers.json").write_text(json.dumps(meta, indent=1))
    return scene, missing


# ---------------------------------------------------------------------- automatic picture checks
ORANGE_RGB = (0xF2, 0x8C, 0x28)


def _components(mask, w, h, min_size):
    """Connected regions (4-neighbour) of True pixels at least min_size large."""
    seen, count = bytearray(w * h), 0
    for start in range(w * h):
        if not mask[start] or seen[start]:
            continue
        stack, size = [start], 0
        seen[start] = 1
        while stack:
            i = stack.pop()
            size += 1
            x, y = i % w, i // w
            for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w if y else -1, i + w if y < h - 1 else -1):
                if j >= 0 and mask[j] and not seen[j]:
                    seen[j] = 1
                    stack.append(j)
        if size >= min_size:
            count += 1
    return count


def lint(project, scene, body, vb, gone, png, steps, boxes, size):
    """Checks an agent can rely on without seeing the picture. Returns a list of problems."""
    from PIL import Image
    out = []
    for st in steps:
        if boxes.get(st) is None:
            out.append(f"layer '{st}' is empty")
    # clipping: draw with a wide margin and look for anything outside the canvas
    vx, vy, vw, vh = vb
    m = 300
    hide = "#bg{display:none}" + "".join(f"#step-{g}{{display:none}}" for g in gone)
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "wide.png"
        rsvg(ak.svg(body, vb=(vx - m, vy - m, vw + 2 * m, vh + 2 * m), css=hide), f, (vw + 2 * m) / 4)
        a = Image.open(f).convert("RGBA").getchannel("A")
    k = a.width / (vw + 2 * m)
    inner = (int(m * k) - 2, int(m * k) - 2, int((m + vw) * k) + 2, int((m + vh) * k) + 2)
    ab = a.point(lambda v: 255 if v > 40 else 0)
    whole = ab.getbbox()
    if whole and (whole[0] < inner[0] or whole[1] < inner[1] or whole[2] > inner[2] or whole[3] > inner[3]):
        out.append("something reaches past the edge of the picture and will be cut off")
    if scene.layout in ("title", "picture"):
        # composition size: the area the layers cover
        bbs = [b for b in boxes.values() if b]
        if bbs:
            x0, y0 = min(b[0] for b in bbs), min(b[1] for b in bbs)
            x1, y1 = max(b[2] for b in bbs), max(b[3] for b in bbs)
            frac = (x1 - x0) * (y1 - y0) / (size[0] * size[1])
            if frac < 0.3:
                out.append(f"the content covers only {frac:.0%} of the picture: scale it up or spread it out")
        # orange accent count
        im = Image.open(png).convert("RGB").resize((480, 270))
        px = im.load()
        st = current_style()
        accent = st.rgb(ORANGE_RGB)
        # a brand accent can sit close to another role (e.g. a coral accent and the red "bad"):
        # a pixel only counts when the accent is the nearest role colour
        others = [rgb for rgb in {_rgb(s) for _, s in st.roles.values()} if rgb != accent]

        def is_accent(p):
            if not all(abs(p[c] - accent[c]) <= 30 for c in range(3)):
                return False
            d = sum((p[c] - accent[c]) ** 2 for c in range(3))
            return all(d <= sum((p[c] - o[c]) ** 2 for c in range(3)) for o in others)
        mask = [is_accent(px[x, y]) for y in range(270) for x in range(480)]
        n = _components(mask, 480, 270, 120)
        if n > 2:
            out.append(f"{n} orange areas: keep the orange accent to one or two things")
        # words
        visible = body
        for g in gone:   # drop layers that are gone at the end (up to the next layer)
            visible = re.sub(rf'<g id="step-{re.escape(g)}" class="step">.*?(?=<g id="step-|$)', "", visible, flags=re.S)
        tags = len(re.findall(r'class="nametag"', visible))
        if tags > 8:
            out.append(f"{tags} name tags: name only what is not obvious (at most 8, fewer is better)")
        if project.approach == "metaphor" and "<text" in body:
            out.append("words in a metaphor picture: metaphor pictures carry no words")
    small = [int(float(v)) for v in re.findall(r'<text[^>]*font-size="([0-9.]+)"', body) if float(v) < 18]
    if small:
        out.append(f"text at {min(small)} units is too small to read (20 or more)")
    return out


def build(project, ids=None):
    need("rsvg-convert", "Install librsvg.")
    mod = load_pictures(project)
    mode = project.video["layout"]
    scenes = project.select(ids)
    with ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(lambda s: build_scene(project, s, mod, mode), scenes))
    for sc, missing in results:
        note = "  (placeholder: no picture function yet)" if missing else ""
        print(f"  {sc.stem}.png{note}")
    print("  contact sheet:", contact_sheet(project))


def contact_sheet(project, cols=3, tw=600):
    """All scene pictures on one page, for a quick visual review."""
    from PIL import Image, ImageDraw
    th = round(tw * 9 / 16)
    n = len(project.scenes)
    rows = (n + cols - 1) // cols
    pad, lab = 24, 44
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lab + pad) + pad), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, sc in enumerate(project.scenes):
        x = pad + (i % cols) * (tw + pad)
        y = pad + (i // cols) * (th + lab + pad)
        f = project.out / "pictures" / f"{sc.stem}.png"
        d.rectangle([x, y, x + tw, y + th], fill=(247, 249, 251), outline=(226, 232, 240))
        if f.exists():
            im = Image.open(f).convert("RGB")
            im.thumbnail((tw, th))
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        d.text((x, y + th + 10), f"{sc.stem}  ·  {sc.title}"[:60], font=font(20, "SemiBold"), fill=TEXT_COL)
    out = project.out / "contact-sheet.png"
    sheet.save(out)
    return out
