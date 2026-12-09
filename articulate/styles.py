"""Selectable looks: styles/<name>/ (style.yaml, optional GUIDE.md, deck.css, fonts/, logo).

Pictures are drawn in the house palette (palette.py). A style maps each palette role to its own
colour; every other colour in a picture follows the role it is closest to (keeping its relative
hue, saturation and lightness), so the library's shades and highlights stay consistent.
The style is applied where the engine renders: SVG -> PNG, video text, the deck theme and the
automatic picture checks. The active style travels in ARTICULATE_STYLE, so worker processes
see it too.
"""
import base64
import colorsys
import os
import re
import shutil
import sys
from functools import lru_cache
from pathlib import Path

import yaml

from . import palette
from .common import FONTS, ROOT, STYLE

STYLES = ROOT / "styles"
HOUSE = "house"
WEIGHTS = ("Regular", "Medium", "SemiBold", "Bold")
TEXT_ROLES = {"title": "#224466", "body": "#24292F", "subtitle": "#3D5A80", "muted": "#64748B"}
# variants that follow their parent role when a style doesn't set them
PARENT = {"navy2": "navy", "navy3": "navy", "teal_l": "teal", "orange_l": "orange", "wood_d": "wood", "team1": "teal"}
# shades the library and deck theme use, and the role each one is a shade of (None: a natural
# colour such as foliage that stays as it is). Other colours follow the nearest role.
DERIVED = {
    "#1F7A6F": "teal", "#E5F4F1": "teal", "#7CC4E8": "teal_l",
    "#C96A12": "orange", "#B25E0E": "orange", "#FFE9CF": "orange", "#FFF1E2": "orange", "#FFF6E5": "orange",
    "#FFE8B8": "lit", "#F4A6A6": "bad", "#FBE3E2": "bad", "#E3C7A6": "wood",
    "#8A94A6": "grey_d", "#D0D7DE": "grey", "#EDF1F5": "inside", "#F1F4F8": "bg", "#F6F8FA": "bg",
    "#D7EBE0": "ground", "#86C298": None, "#9BCFA9": None, "#F2A7BE": None,
}
HEX_RE = re.compile(r"(?<=[=\"':\s,])#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def house_colours():
    """{role: hex} of the house palette; TEAMS becomes team1..team6."""
    roles = {k.lower(): v.upper() for k, v in vars(palette).items() if k.isupper() and isinstance(v, str)}
    roles.update({f"team{i + 1}": c.upper() for i, c in enumerate(palette.TEAMS)})
    return roles


def names():
    return sorted(p.name for p in STYLES.iterdir() if (p / "style.yaml").exists()) if STYLES.exists() else []


def default_name():
    f = STYLES / "DEFAULT"
    return (f.read_text().strip() if f.exists() else "") or HOUSE


def _norm(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"not a hex colour: {h!r}")
    return "#" + h.upper()


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02X}" for c in rgb)


class Style:
    def __init__(self, name):
        self.name = name
        self.dir = STYLES / name
        f = self.dir / "style.yaml"
        if not f.exists():
            sys.exit(f"style '{name}' not found (no {f}); available: {', '.join(names()) or 'none'}")
        self.data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        house = house_colours()
        given = {str(k).lower(): v for k, v in (self.data.get("colours") or {}).items() if v}
        unknown = sorted(set(given) - set(house))
        if unknown:
            sys.exit(f"style '{name}': unknown colour roles {', '.join(unknown)} (see styles/house/style.yaml)")
        # role -> (house hex, style hex), plus the text colours the engine uses for titles and captions
        self.roles = {r: (h, _norm(given.get(r, h))) for r, h in house.items()}
        for r, p in PARENT.items():
            if r not in given and p in given:
                self.roles[r] = (house[r], self._shift(house[r], house[p], self.roles[p][1]))
        text = {str(k).lower(): v for k, v in (self.data.get("text") or {}).items() if v}
        self.exact = {h: _norm(text[r]) for r, h in TEXT_ROLES.items() if r in text}
        for r, (h, s) in self.roles.items():
            self.exact.setdefault(h, s)
        self.changed = any(h != s for h, s in self.exact.items())
        font = self.data.get("font") or {}
        self.family = str(font.get("family") or "Inter")
        self.font_files = self._files(font)
        # optional heading font for video titles and deck headings; pictures always use the body font
        head = font.get("headings") or {}
        self.head_family = str(head.get("family") or self.family)
        self.head_files = self._files(head) if head.get("family") else self.font_files
        self._cache = {}

    def _files(self, font):
        files = {}
        for w, rel in (font.get("files") or {}).items():
            p = self.dir / str(rel)
            if p.exists():
                files[str(w)] = p
            else:
                print(f"  style '{self.name}': font file {p} missing, using Inter for {w}", file=sys.stderr)
        return files

    # ------------------------------------------------------------------ colours
    def colour(self, h):
        """The style's colour for any hex colour drawn in the house palette."""
        h = _norm(h)
        if not self.changed:
            return h
        if h in self._cache:
            return self._cache[h]
        out = self.exact.get(h)
        if out is None:
            if h in DERIVED:
                base, new = self.roles[DERIVED[h]] if DERIVED[h] else (h, h)
            else:
                rgb = _rgb(h)
                base, new = min(((b, s) for b, s in self.roles.values()),
                                key=lambda bs: sum((x - y) ** 2 for x, y in zip(rgb, _rgb(bs[0]))))
            out = h if base == new else self._shift(h, base, new)
        self._cache[h] = out
        return out

    @staticmethod
    def _shift(h, base, new):
        """Move h the way base moved to new: same hue offset and saturation ratio, and the same
        relative step towards white (tints) or black (shades)."""
        def hls(x):
            return colorsys.rgb_to_hls(*(c / 255 for c in _rgb(x)))
        hh, hl, hs = hls(h)
        bh, bl, bs = hls(base)
        nh, nl, ns = hls(new)
        hue = (nh + hh - bh) % 1.0
        if hl >= bl:
            light = nl + (hl - bl) / (1 - bl) * (1 - nl) if bl < 1 else nl
        else:
            light = nl * hl / bl
        sat = min(1.0, max(0.0, ns * (hs / bs) if bs > 0.02 else hs))
        return _hex(c * 255 for c in colorsys.hls_to_rgb(hue, light, sat))

    def rgb(self, rgb):
        """Same as colour() for an (r, g, b) tuple, for text the engine draws itself."""
        return _rgb(self.colour(_hex(rgb)))

    def apply(self, text):
        """Recolour and re-font an SVG or CSS document drawn in the house style."""
        if self.changed:
            text = HEX_RE.sub(lambda m: self.colour("#" + m.group(1)), text)
        if self.family != "Inter":
            text = text.replace("font-family=\"Inter", f"font-family=\"{self.family}, Inter")
            text = text.replace("'Inter'", f"'{self.family}', 'Inter'")
            text = text.replace("font-family:Inter", f"font-family:{self.family}, Inter")
        return text

    # ------------------------------------------------------------------ fonts
    def font_file(self, weight, heading=False):
        files = self.head_files if heading else self.font_files
        for w in (weight, {"Medium": "Regular", "SemiBold": "Bold"}.get(weight), "Regular"):
            if w and w in files:
                return files[w]
        return FONTS / f"Inter-{weight}.otf"

    def fontconfig(self):
        """A fontconfig file that knows Inter and the style's own fonts (for rsvg-convert and Marp)."""
        dirs = [FONTS] + sorted({p.parent for p in [*self.font_files.values(), *self.head_files.values()]})
        if len(dirs) == 1:
            return FONTS / "fonts.conf"
        out = ROOT / ".build" / f"fonts-{self.name}.conf"
        out.parent.mkdir(exist_ok=True)
        body = "".join(f"  <dir>{d}</dir>\n" for d in dirs)
        out.write_text('<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">\n<fontconfig>\n'
                       '  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>\n'
                       f'{body}  <cachedir prefix="xdg">fontconfig</cachedir>\n</fontconfig>\n')
        return out

    # ------------------------------------------------------------------ deck
    def deck_theme(self, dest):
        """Write the Marp theme for this style to dest and return it."""
        own = self.dir / "deck.css"
        css = own.read_text(encoding="utf-8") if own.exists() else self.apply((STYLE / "marp-theme.css").read_text(encoding="utf-8"))
        css = re.sub(r"/\*\s*@theme\s+\S+\s*\*/", "/* @theme articulate */", css, count=1)
        if "@theme" not in css:
            css = "/* @theme articulate */\n" + css
        if self.head_family != self.family and not own.exists():
            css += f"\nh1, h2 {{ font-family: '{self.head_family}', '{self.family}', 'Inter', serif; }}\n"
        logo = self.logo()
        if logo:
            f, v, h, height = logo["file"], logo["v"], logo["h"], logo["height"]
            mime = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(f.suffix.lower(), "image/png")
            uri = f"data:{mime};base64,{base64.b64encode(f.read_bytes()).decode()}"
            sel = "section" if logo["on"] == "all" else "section.title"
            # the logo sits in the slide margin and the content keeps clear of it
            css += (f"\n{sel} {{ background-image: url('{uri}'); background-repeat: no-repeat;"
                    f" background-position: {h if h == 'center' else h + ' 32px'} {v} 24px;"
                    f" background-size: auto {height}px; background-origin: border-box;"
                    f" padding-{v}: {max(64, height + 48)}px; }}\n")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(css, encoding="utf-8")
        return dest

    # ------------------------------------------------------------------ logo
    def logo(self):
        """The style's logo: {file, on: title|all, v: top|bottom, h: left|center|right, height}
        (height in px on a 1280x720 slide), or None."""
        logo = self.data.get("logo") or {}
        if isinstance(logo, str):
            logo = {"file": logo}
        if not logo.get("file"):
            return None
        f = self.dir / str(logo["file"])
        if not f.exists():
            print(f"  style '{self.name}': logo {f} missing", file=sys.stderr)
            return None
        # YAML 1.1 reads the bare key `on` as True
        on = logo.get("on", logo.get(True))
        pos = str(logo.get("position", "top right"))
        return {"file": f, "on": "all" if on == "all" else "title",
                "v": "bottom" if "bottom" in pos else "top",
                "h": "left" if "left" in pos else "center" if "center" in pos else "right",
                "height": int(logo.get("height", 56))}

    def logo_image(self, height):
        """The logo as an RGBA image `height` px high (SVG through rsvg-convert), or None."""
        from PIL import Image
        logo = self.logo()
        if not logo:
            return None
        f = logo["file"]
        if f.suffix.lower() == ".svg":
            from .common import run
            png = ROOT / ".build" / f"logo-{self.name}-{height}.png"
            if not png.exists() or png.stat().st_mtime < f.stat().st_mtime:
                png.parent.mkdir(exist_ok=True)
                tmp = png.with_suffix(f".{os.getpid()}.png")
                run(["rsvg-convert", "-h", str(int(height)), f, "-o", tmp])
                tmp.replace(png)
            return Image.open(png).convert("RGBA")
        im = Image.open(f).convert("RGBA")
        return im.resize((round(im.width * height / im.height), int(height)), Image.LANCZOS)


@lru_cache(maxsize=None)
def get(name):
    return Style(name)


def activate(name=None):
    """Make a style the active one for this process and its children."""
    name = str(name or default_name())
    get(name)
    os.environ["ARTICULATE_STYLE"] = name
    return get(name)


def current():
    return get(os.environ.get("ARTICULATE_STYLE") or default_name())


# ---------------------------------------------------------------------- commands
def new(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        sys.exit("style names are lower-case kebab-case, e.g. art or my-team")
    dest = STYLES / name
    if dest.exists():
        sys.exit(f"{dest} already exists")
    shutil.copytree(ROOT / "templates" / "style", dest)
    for f in dest.rglob("*"):
        if f.is_file() and f.suffix in (".yaml", ".md"):
            f.write_text(f.read_text(encoding="utf-8").replace("{name}", name), encoding="utf-8")
    print(f"created {dest}\nnext: fill in style.yaml and GUIDE.md from the brand guidelines, then ./art style preview {name}")


def preview(name):
    """styles/<name> as a palette sheet and the object catalogue, in .build/ (to review a style)."""
    from PIL import Image, ImageDraw
    from . import icons
    from .common import font
    st = activate(name)
    out = ROOT / ".build" / f"style-{name}"
    out.mkdir(parents=True, exist_ok=True)
    roles = list(st.roles.items()) + [(f"text: {r}", (h, st.colour(h))) for r, h in TEXT_ROLES.items()]
    cols, cw, ch = 6, 300, 150
    rows = -(-len(roles) // cols)
    im = Image.new("RGB", (cols * cw + 40, rows * ch + 110), "white")
    d = ImageDraw.Draw(im)
    d.text((20, 20), f"Style '{name}': house colour (left) -> style colour (right)", font=font(30, "Bold"), fill=(0x22, 0x44, 0x66))
    for i, (role, (h, s)) in enumerate(roles):
        x, y = 20 + (i % cols) * cw, 80 + (i // cols) * ch
        d.rectangle([x, y, x + 120, y + 90], fill=_rgb(h), outline=(200, 200, 200))
        d.rectangle([x + 130, y + 0, x + 250, y + 90], fill=_rgb(s), outline=(200, 200, 200))
        d.text((x, y + 98), f"{role}  {s}", font=font(20, "Medium"), fill=st.rgb((0x24, 0x29, 0x2F)))
    im.save(out / "palette.png")
    print(" ", out / "palette.png")
    icons.sheet(icons.collect(None), out / "catalogue.png", title=f"Object catalogue in the '{name}' style")
    _prompts(st, out)


def _prompts(st, out):
    """style/prompts/*.md with the style's colours, for AIs that draw without the engine."""
    dest = out / "prompts"
    dest.mkdir(exist_ok=True)
    rel = dest.relative_to(ROOT).parent
    note = (f"> Copy of `style/prompts/` for the style **{st.name}** (written by `./art style preview {st.name}`; "
            f"don't edit, regenerate). Hex codes are this style's colours; colour words such as navy, teal and "
            f"orange name the role (primary, positive, accent), so always use the hex code. Font: {st.family}"
            f"{f' (headings: {st.head_family})' if st.head_family != st.family else ''}. "
            f"Attach `{rel}/palette.png` and `{rel}/catalogue.png` instead of the house reference sheets.\n\n")
    for f in sorted((ROOT / "style" / "prompts").glob("*.md")):
        text = "".join(l for l in f.read_text(encoding="utf-8").splitlines(True) if not l.startswith("> Colours here are the house style"))
        (dest / f.name).write_text(note + st.apply(text), encoding="utf-8")
    print(" ", dest)
