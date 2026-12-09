"""Animate scene pictures in time with the narration and stitch the explainer video.

Each scene's picture is split into layers (draw.py). A scene's `build:` list says
when each layer appears and how, keyed to the narration:

    build:
      - {step: 1, what: "fortress wall", at: 0}                     # with sentence 0
      - {step: 2, what: "houses", at: 0.5}                          # halfway through sentence 0
      - {step: 3, what: "chains", at: 1, motion: draw-down}         # draws on, top to bottom
      - {step: 4, what: "key card", at: 2, motion: pulse}           # the accent: last, one pulse
      - {step: 5, what: "old key", at: 0, out: 2}                   # fades out again at sentence 2

Motion vocabulary (STYLE-GUIDE 6): fade (fade + rise, default), draw[-right|-left|-down|-up]
(draw-on wipe for arrows and paths), pulse (fade in, then one soft 1.0 -> 1.06 -> 1.0 pulse),
slide (moves in from `from: [dx, dy]`, for vehicles and conveyors), none (there from the start).
Optional per step: dur (seconds), delay (seconds), out (when to fade out, same units as at).

Without a build list, layers appear in document order, spread over the narration.
Scenes are joined with 400 ms cross-fades. The video opens on out/<name>-poster.png (the faded title
picture with a play button, also the file's cover) and carries the style's logo like the deck.
"""
import json
import math
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from .common import SUB_COL, TEXT_COL, TITLE_COL, env, ffmpeg, font, need, wrap
from .stage import FPS, H, W, geometry
from .styles import current as current_style
from .voice import LEAD

TAIL = 1.0       # quiet time after the last sentence
XFADE = 0.4      # cross-fade between scenes
RISE = 20        # fade-in rise, canvas units
DUR = {"fade": 0.4, "draw": 0.7, "pulse": 1.2, "slide": 1.4, "none": 0.0}
FRAME_BG = (255, 255, 255)
PIC_BG = (0xF7, 0xF9, 0xFB)
LOGO_MARGIN = (48, 36)   # the deck's 32 x 24 px logo margin at 1920 px wide
POSTER = 0.4             # the video opens on the poster and fades into the first scene


def clamp(x):
    return max(0.0, min(1.0, x))


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------------- planning
def at_time(at, sents, delay=0.0):
    """Sentence index (+ fraction) -> seconds into the scene."""
    at = float(at)
    if not sents:
        return LEAD + at * 2.5 + delay
    k = int(math.floor(at))
    if k >= len(sents):
        return sents[-1]["end"] + delay
    s = sents[k]
    return s["start"] + (at - k) * (s["end"] - s["start"]) + delay


def plan_scene(scene, timing, meta):
    t = (timing or {}).get(scene.id) or {"sentences": [], "end": LEAD}
    sents = t["sentences"]
    steps = meta["steps"]
    entries = scene.build or [{"step": s} for s in steps]
    n = max(len(sents), 1)
    plan, settled = {}, LEAD
    for i, e in enumerate(entries):
        sid = str(e.get("step"))
        if sid not in steps:
            continue
        motion = e.get("motion", "fade")
        kind = "draw" if motion.startswith("draw") else motion
        at = e.get("at", i * n / len(entries))
        t0 = 0.0 if motion == "none" else at_time(at, sents, float(e.get("delay", 0)))
        d = float(e.get("dur", DUR.get(kind, 0.4)))
        p = {"motion": motion, "t0": round(t0, 3), "dur": d, "from": e.get("from", [-240, 0])}
        if e.get("out") is not None:
            p["out"] = round(at_time(e["out"], sents), 3)
        plan[sid] = p
        settled = max(settled, t0 + d)
    for sid in steps:                      # layers not in the build list: there from the start
        plan.setdefault(sid, {"motion": "none", "t0": 0.0, "dur": 0.0})
    if scene.raw.get("caption_at") is not None:
        cap = at_time(scene.raw["caption_at"], sents)
    else:
        cap = settled + 0.2
        if sents:
            cap = min(cap, sents[-1]["start"])
    cap = max(cap, 0.8)
    outs = [p["out"] + 0.5 for p in plan.values() if "out" in p]
    dur = max(t["end"] + TAIL, settled + 1.0, cap + 2.5, *outs, 3.0) + float(scene.raw.get("hold", 0))
    dur = round(dur * FPS) / FPS
    return {"id": scene.id, "duration": dur, "caption_at": round(cap, 3), "steps": plan,
            "sentences": sents}


def plan(project):
    """Timeline for the whole video: per scene its plan and its start in the final cut."""
    timing = project.timing()
    if timing is None:
        raise SystemExit("no narration timing yet: run ./art voice (or ./art video without --skip-voice)")
    out, start = [], 0.0
    for sc in project.scenes:
        meta = project.layers(sc)
        if meta is None:
            raise SystemExit(f"no layers for scene '{sc.id}': run ./art pictures first")
        p = plan_scene(sc, timing, meta)
        p["start"] = round(start, 3)
        out.append(p)
        start += p["duration"] - XFADE
    return out


# ---------------------------------------------------------------------- frames
class Assets:
    """Everything one scene needs to draw a frame, loaded once."""

    def __init__(self, project, scene, burn=False):
        from PIL import Image
        self.scene = scene
        self.meta = project.layers(scene)
        mode = self.meta["mode"]
        self.mode = mode
        ldir = project.build_dir / "layers" / scene.id
        self.base = Image.open(ldir / "base.png").convert("RGB")
        self.layers = {}
        for sid in self.meta["steps"]:
            box = self.meta["boxes"].get(sid)
            if box:
                self.layers[sid] = (Image.open(ldir / f"step-{sid}.png").convert("RGBA"), box[0], box[1])
        g = geometry(scene.layout, self.meta["aspect"], mode)
        x, y, w, h = g["pic"]
        bw, bh = self.base.size
        self.pic_xy = (x + (w - bw) // 2, y + (h - bh) // 2)
        self.units = self.meta["units"]
        title_w = cap_w = W - 240
        self.logo = logo_sprite(scene)
        if self.logo and self.logo[3] != "center":
            # keep the title (logo at the top) or the caption (at the bottom) clear of the logo
            clear = W - 2 * (self.logo[0].width + LOGO_MARGIN[0] + 24)
            if self.logo[2] < H / 2:
                title_w = clear
            else:
                cap_w = clear
        self.title = self.text_sprite(scene.title, g["title"], "Bold", current_style().rgb(TITLE_COL), panel=(mode == "overlay"), grow="down", heading=True, max_w=title_w)
        self.caption = None
        if g["caption"] and scene.caption and not burn:
            col = current_style().rgb(SUB_COL if scene.layout == "title" else TEXT_COL)
            self.caption = self.text_sprite(scene.caption, g["caption"], "Regular", col, panel=(mode == "overlay"), max_w=cap_w)
        self.subs = []
        if burn:
            self.subs = [self.text_sprite(s["text"], (1012, 34), "Medium", (255, 255, 255), panel="dark")
                         for s in project.timing()[scene.id]["sentences"]]

    @staticmethod
    def text_sprite(text, spec, weight, col, panel=False, grow="up", heading=False, max_w=None):
        """Pre-rendered RGBA text block centred at (W/2, cy). panel: False | True (white 85 %) | 'dark'."""
        from PIL import Image, ImageDraw
        if not text:
            return None
        cy, size = spec
        f = font(size, weight, heading)
        lines = wrap(text, size, max_w or W - 240, weight, heading)
        lh = round(size * 1.28)
        tw = max(f.getlength(ln) for ln in lines)
        pad_x, pad_y = (36, 16) if panel else (4, 4)
        sw, sh = int(tw + 2 * pad_x), int(lh * len(lines) + 2 * pad_y)
        im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if panel == "dark":
            d.rounded_rectangle([0, 0, sw - 1, sh - 1], 12, fill=current_style().rgb((0x1F, 0x3A, 0x5F)) + (232,))
        elif panel:
            d.rounded_rectangle([0, 0, sw - 1, sh - 1], 14, fill=(255, 255, 255, 217))
        for i, ln in enumerate(lines):
            d.text((sw / 2, pad_y + lh * i + lh / 2), ln, font=f, fill=col + (255,), anchor="mm")
        # the first line of a title sits on cy and extra lines go down; captions grow upwards
        y = cy - lh / 2 - pad_y if grow == "down" else cy + lh / 2 + pad_y - sh
        return im, (W - sw) // 2, int(y)


def logo_sprite(scene):
    """(image, x, y, h) for the style's logo on this scene, placed as on the deck (scaled to 1920 px), or None."""
    lg = current_style().logo()
    if not lg or (lg["on"] != "all" and scene.layout != "title"):
        return None
    im = current_style().logo_image(round(lg["height"] * W / 1280))
    if im is None:
        return None
    mx, my = LOGO_MARGIN
    x = {"left": mx, "center": (W - im.width) // 2, "right": W - mx - im.width}[lg["h"]]
    y = my if lg["v"] == "top" else H - my - im.height
    return im, x, y, lg["h"]


def layer_state(p, t):
    """(alpha, dx, dy, scale, wipe) for one layer at time t, or None if hidden."""
    m = p["motion"]
    if m == "none":
        a, dx, dy, s, wipe = 1.0, 0, 0, 1.0, None
    else:
        if t < p["t0"]:
            return None
        u = (t - p["t0"]) / max(p["dur"], 1e-6)
        a, dx, dy, s, wipe = 1.0, 0, 0, 1.0, None
        if m == "fade":
            e = ease_out(u)
            a, dy = e, RISE * (1 - e)
        elif m == "pulse":
            e = ease_out((t - p["t0"]) / 0.4)
            a, dy = e, RISE * (1 - e)
            s = 1 + 0.06 * math.sin(math.pi * clamp((t - p["t0"] - 0.4) / 0.8))
        elif m.startswith("draw"):
            wipe = (m.split("-")[1] if "-" in m else "right", ease_io(u))
        elif m == "slide":
            e = ease_io(u)
            fx, fy = p.get("from", [-240, 0])
            dx, dy, a = fx * (1 - e), fy * (1 - e), clamp((t - p["t0"]) / 0.3)
    if "out" in p and t >= p["out"]:
        a *= 1 - ease_out((t - p["out"]) / 0.4)
    if a <= 0.001:
        return None
    return (round(a, 3), round(dx, 1), round(dy, 1), round(s, 4), wipe and (wipe[0], round(wipe[1], 3)))


def with_alpha(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def paste(dst, sprite, x, y, a=1.0):
    if sprite is None or a <= 0.001:
        return
    im = with_alpha(sprite, a)
    dst.paste(im, (int(x), int(y)), im)


def state(A, sp, t):
    """Everything that changes between frames; equal states give equal frames."""
    layers = tuple((sid, layer_state(sp["steps"][sid], t)) for sid in A.meta["steps"])
    title_a = round(ease_out((t - 0.1) / 0.5), 3)
    cap_a = round(ease_out((t - sp["caption_at"]) / 0.4), 3) if A.caption else 0
    sub = None
    for i, s in enumerate(sp["sentences"] if A.subs else []):
        if s["start"] - 0.1 <= t <= s["end"] + 0.25:
            sub = (i, round(min(clamp((t - s["start"] + 0.1) / 0.15), clamp((s["end"] + 0.25 - t) / 0.15)), 3))
    return layers, title_a, cap_a, sub


def draw_frame(A, st):
    from PIL import Image
    layers, title_a, cap_a, sub = st
    pic = A.base.copy()
    for sid, ls in layers:
        if ls is None or sid not in A.layers:
            continue
        im, bx, by = A.layers[sid]
        a, dx, dy, s, wipe = ls
        x, y = bx + dx * A.units, by + dy * A.units
        if wipe:
            d, q = wipe
            w, h = im.size
            if q <= 0:
                continue
            if d == "right":
                im = im.crop((0, 0, max(1, int(w * q)), h))
            elif d == "left":
                cut = int(w * (1 - q))
                im, x = im.crop((cut, 0, w, h)), x + cut
            elif d == "down":
                im = im.crop((0, 0, w, max(1, int(h * q))))
            elif d == "up":
                cut = int(h * (1 - q))
                im, y = im.crop((0, cut, w, h)), y + cut
        if s != 1.0:
            w, h = im.size
            im = im.resize((max(1, round(w * s)), max(1, round(h * s))), Image.BICUBIC)
            x, y = x - (im.width - w) / 2, y - (im.height - h) / 2
        paste(pic, im, x, y, a)
    frame = Image.new("RGB", (W, H), FRAME_BG if A.mode == "stage" else PIC_BG)
    frame.paste(pic, A.pic_xy)
    if A.title:
        paste(frame, A.title[0], A.title[1], A.title[2], title_a)
    if A.caption:
        paste(frame, A.caption[0], A.caption[1], A.caption[2], cap_a)
    if A.logo:
        paste(frame, *A.logo[:3])
    if sub:
        sp = A.subs[sub[0]]
        if sp:
            paste(frame, sp[0], sp[1], sp[2], sub[1])
    return frame


def render_scene(args):
    project_dir, sid, burn = args
    from .project import Project
    project = Project(project_dir)
    scene = project.scene(sid)
    sp = next(p for p in plan(project) if p["id"] == sid)
    A = Assets(project, scene, burn)
    n = round(sp["duration"] * FPS)
    tmp = project.path("scenes", f"{sid}.tmp.mp4")
    out = project.path("scenes", f"{sid}.mp4")
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                             "-crf", "16", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE, env=env())
    last_state, last_bytes = None, None
    for i in range(n):
        st = state(A, sp, i / FPS)
        if st != last_state:
            last_bytes = draw_frame(A, st).tobytes()
            last_state = st
        proc.stdin.write(last_bytes)
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for scene {sid}")
    tmp.replace(out)
    return sid, sp["duration"]


# ---------------------------------------------------------------------- whole video
def build(project, ids=None, burn=None):
    need("ffmpeg", "Install ffmpeg.")
    if burn is None:
        burn = project.video["subtitles"] == "burn"
    timeline = plan(project)
    todo = [s.id for s in project.select(ids)]
    jobs = [(str(project.dir), sid, burn) for sid in todo]
    if current_style().logo():
        current_style().logo_image(round(current_style().logo()["height"] * W / 1280))  # render once, before the workers
    with ProcessPoolExecutor() as ex:
        for sid, d in ex.map(render_scene, jobs):
            print(f"  scene {sid}: {d:.1f}s")
    out = stitch(project, timeline, poster(project, timeline))
    project.path("timeline.json").write_text(json.dumps(timeline, indent=1))
    return out, timeline


def stitch(project, timeline, poster_file):
    ins, vf = [], []
    for p in timeline:
        f = project.build_dir / "scenes" / f"{p['id']}.mp4"
        if not f.exists():
            raise SystemExit(f"scene {p['id']} not rendered yet: run ./art video without --scenes")
        ins += ["-i", str(f)]
    n = len(timeline)
    prev, acc = "[0:v]", timeline[0]["duration"]
    for k in range(1, n):
        off = acc - XFADE
        vf.append(f"{prev}[{k}:v]xfade=transition=fade:duration={XFADE}:offset={off:.3f}[v{k}]")
        prev, acc = f"[v{k}]", off + timeline[k]["duration"]
    total = acc
    # the video opens on the poster (play button over the faded first scene) and fades into the scene
    ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{POSTER + 0.1:.2f}", "-i", str(poster_file)]
    pi = n
    vf.append(f"[{pi}:v]format=rgba,fade=t=out:st={1 / FPS:.3f}:d={POSTER}:alpha=1[poster]")
    vf.append(f"{prev}[poster]overlay=eof_action=pass,"
              f"fade=t=out:st={total - 0.8:.3f}:d=0.8:color=white,format=yuv420p[vout]")
    # narration: every sentence placed at its absolute time
    clips = [(p["start"] + s["start"], s["file"]) for p in timeline for s in p["sentences"]]
    af = []
    for j, (t0, f) in enumerate(clips):
        ins += ["-i", f]
        ms = int(round(t0 * 1000))
        af.append(f"[{n + 1 + j}:a]adelay={ms}:all=1[a{j}]")
    if clips:
        af.append("".join(f"[a{j}]" for j in range(len(clips)))
                  + f"amix=inputs={len(clips)}:normalize=0:dropout_transition=0,apad,atrim=0:{total:.3f}[aout]")
    else:
        ins += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=mono"]
        af.append(f"[{n + 1}:a]anull[aout]")
    # the poster is also the file's cover picture (thumbnail in file managers and players)
    ci = n + 1 + max(len(clips), 1)
    ins += ["-i", str(poster_file)]
    project.out.mkdir(parents=True, exist_ok=True)
    out = project.out / f"{project.name}.mp4"
    ffmpeg(*ins, "-filter_complex", ";".join(vf + af), "-map", "[vout]", "-map", "[aout]", "-map", f"{ci}:v",
           "-c:v:0", "libx264", "-preset", "medium", "-crf", "18", "-r:v:0", str(FPS),
           "-c:v:1", "png", "-disposition:v:1", "attached_pic",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out))
    print(f"  wrote {out}  ({total:.1f}s, {n} scenes)")
    return out


def poster(project, timeline):
    """out/<name>-poster.png: the finished first scene, faded, with a play button in the middle.
    The video's opening frame and cover, and the picture to link to the video from a page."""
    from PIL import Image, ImageDraw
    sp = timeline[0]
    A = Assets(project, project.scene(sp["id"]))
    frame = draw_frame(A, state(A, sp, sp["duration"] - 0.05))
    frame = Image.blend(frame, Image.new("RGB", (W, H), (255, 255, 255)), 0.55)
    if A.logo:
        paste(frame, *A.logo[:3])
    k, r = 4, 104                      # drawn 4x larger and scaled down for smooth edges
    btn = Image.new("RGBA", (2 * r * k, 2 * r * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(btn)
    d.ellipse([0, 0, 2 * r * k - 1, 2 * r * k - 1], fill=current_style().rgb(TITLE_COL) + (245,))
    c, t = r * k, r * k * 0.42
    d.polygon([(c - t * 0.75, c - t), (c - t * 0.75, c + t), (c + t * 1.05, c)], fill=(255, 255, 255, 255))
    btn = btn.resize((2 * r, 2 * r), Image.LANCZOS)
    frame.paste(btn, (W // 2 - r, H // 2 - r), btn)
    project.out.mkdir(parents=True, exist_ok=True)
    out = project.out / f"{project.name}-poster.png"
    frame.save(out)
    print(f"  wrote {out}")
    return out


# ---------------------------------------------------------------------- stills
def stills(project, specs, burn=False):
    """'id@seconds' -> one frame; 'id' -> a filmstrip of the scene's key moments."""
    from PIL import Image, ImageDraw
    timeline = {p["id"]: p for p in plan(project)}
    outdir = project.build_dir / "stills"
    outdir.mkdir(parents=True, exist_ok=True)
    written = []
    for spec in specs:
        sid, _, at = spec.partition("@")
        scene = project.scene(sid)
        sp = timeline[scene.id]
        A = Assets(project, scene, burn)
        if at:
            t = float(at)
            f = outdir / f"{scene.id}@{t:.1f}.png"
            draw_frame(A, state(A, sp, t)).save(f)
            written.append(f)
            continue
        moments = sorted({round(min(p["t0"] + p["dur"] + 0.05, sp["duration"] - 0.05), 2)
                          for p in sp["steps"].values() if p["motion"] != "none"} | {sp["duration"] - 0.05})
        moments = moments[-9:]
        tw, th, cols = 640, 360, 3
        rows = (len(moments) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (tw + 16) + 16, rows * (th + 46) + 16), (255, 255, 255))
        d = ImageDraw.Draw(sheet)
        for i, t in enumerate(moments):
            im = draw_frame(A, state(A, sp, t)).resize((tw, th), Image.LANCZOS)
            x, y = 16 + (i % cols) * (tw + 16), 16 + (i // cols) * (th + 46)
            sheet.paste(im, (x, y))
            d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(203, 213, 225))
            d.text((x, y + th + 8), f"{scene.id} @ {t:.1f}s", font=font(20, "Medium"), fill=TEXT_COL)
        f = outdir / f"{scene.id}-filmstrip.png"
        sheet.save(f)
        written.append(f)
    for f in written:
        print(" ", f)
    return written
