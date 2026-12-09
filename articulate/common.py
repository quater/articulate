"""Paths, external tools and fonts shared by every engine module."""
import os
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE = ROOT / "style"
FONTS = ROOT / "fonts"
VOICES = ROOT / "voices"
TEMPLATES = ROOT / "templates"
PROJECTS = ROOT / "projects"

# Typography and colours used by the engine's own text (titles, captions, tables).
TITLE_COL = (0x22, 0x44, 0x66)   # #224466
TEXT_COL = (0x24, 0x29, 0x2F)    # #24292f
SUB_COL = (0x3D, 0x5A, 0x80)     # #3D5A80 (NAVY2)
MUTED_COL = (0x64, 0x74, 0x8B)   # #64748B (GREY_D)


def env():
    """Environment for subprocesses: makes rsvg-convert and Chromium (Marp) find Inter and the style's fonts."""
    from .styles import current
    e = os.environ.copy()
    e["FONTCONFIG_FILE"] = str(current().fontconfig())
    return e


def run(cmd, **kw):
    """Run a command, raising with its stderr on failure."""
    kw.setdefault("env", env())
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd))}\n{r.stderr.strip()}")
    return r


def ffmpeg(*args):
    return run(["ffmpeg", "-y", "-hide_banner", "-v", "error", *args])


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout
    return float(out.strip())


def need(tool, hint):
    if not shutil.which(tool):
        sys.exit(f"'{tool}' not found. {hint}\nRun inside the dev shell: nix develop (or use ./art, which does it for you).")


def font(size, weight="Regular", heading=False):
    """The active style's font (Inter by default) at a pixel size. weight: Regular | Medium | SemiBold | Bold.
    heading: the style's heading font (font.headings), if it sets one."""
    from .styles import current
    return _font(str(current().font_file(weight, heading)), int(round(size)), weight)


WGHT = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}


@lru_cache(maxsize=None)
def _font(path, size, weight):
    from PIL import ImageFont
    f = ImageFont.truetype(path, size)
    try:                                  # variable fonts: one file, the weight is an axis
        axes = f.get_variation_axes()
    except (OSError, AttributeError):
        return f
    f.set_variation_by_axes([max(a["minimum"], min(a["maximum"], WGHT.get(weight, 400)))
                             if a.get("name") in (b"Weight", "Weight") else a["default"] for a in axes])
    return f


def wrap(text, size, max_w, weight="Regular", heading=False):
    """Greedy word wrap using real font metrics. Returns a list of lines."""
    f = font(size, weight, heading)
    lines, cur = [], ""
    for word in str(text).split():
        trial = f"{cur} {word}".strip()
        if f.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines
