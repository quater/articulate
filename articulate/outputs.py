"""Text outputs from the scene list: Marp deck, storyboard, subtitles, recording sheet, article.

  out/<name>.md (+ .html / .pdf / .pptx) one scene = one slide, talk text as speaker notes
  out/storyboard.md                     per scene: timing, build order, narration, on-screen text
  out/narration.srt                     subtitles from the real narration timing
  out/RECORDING_SHEET.md                the lines to record, with their file names
  out/article.md                        document version: picture, italic caption, talk paragraph
"""
import shutil

from .common import need, run
from .project import clean
from .styles import current as current_style

SUB_CHARS = 84


def _md_table(header, rows):
    header = header or [""] * max(len(r) for r in rows)
    out = ["| " + " | ".join(h if h else " " for h in header) + " |", "|" + "---|" * len(header)]
    for r in rows:
        out.append("| **" + str(r[0]) + "** | " + " | ".join(str(c) for c in r[1:]) + " |")
    return "\n".join(out)


MARKS = {"ok": "✔", "bad": "✘", "warn": "⚠"}


def _rules(items):
    """Numbered rules, or a do/don't list when items carry a third element ok|bad|warn."""
    items = [(list(it) + ["", "", ""])[:3] for it in items]
    if any(m in MARKS for _, _, m in items):
        return "".join(f"- {MARKS.get(m, '•')} **{a}** {b}\n" for a, b, m in items)
    return "".join(f"{k}. **{a}** {b}\n" for k, (a, b, _) in enumerate(items, 1))


# ---------------------------------------------------------------------- deck
def deck_md(project):
    parts = [f"---\nmarp: true\ntheme: articulate\npaginate: true\nsize: 16:9\n"
             f"title: \"{project.title}\"\n---\n"]
    for i, s in enumerate(project.scenes):
        if i:
            parts.append("\n---\n")
        pic = f"pictures/{s.stem}.png"
        talk = s.talk
        lay = s.layout
        if lay == "title":
            parts.append(f"\n<!-- _class: title -->\n\n# {s.title}\n\n![h:380]({pic})\n\n{s.caption}\n")
        elif lay == "picture":
            parts.append(f"\n## {s.title}\n\n![h:440]({pic})\n\n{s.caption}\n")
        elif lay == "picture-wide":
            parts.append(f"\n## {s.title}\n\n![h:500]({pic})\n")
            if s.caption:
                talk = f"{s.caption} {talk}"
        elif lay == "table":
            t = s.raw.get("table", {})
            cls = "\n<!-- _class: dense -->\n" if s.raw.get("dense") else ""
            parts.append(f"{cls}\n## {s.title}\n\n{_md_table(t.get('header', []), t.get('rows', []))}\n")
        elif lay == "rules" and any(len(it) > 2 and it[2] in MARKS for it in s.raw.get("items", [])):
            # do/don't lists: the generated picture shows coloured ticks and crosses
            parts.append(f"\n## {s.title}\n\n![h:470]({pic})\n")
        elif lay == "rules":
            parts.append(f"\n<!-- _class: rules -->\n\n## {s.title}\n\n{_rules(s.raw.get('items', []))}")
        if talk:
            parts.append(f"\n<!--\n{talk}\n-->\n")
    return "".join(parts)


def deck(project, pdf=False, pptx=False):
    project.out.mkdir(parents=True, exist_ok=True)
    md = project.out / f"{project.name}.md"
    md.write_text(deck_md(project), encoding="utf-8")
    written = [md]
    if not shutil.which("marp"):
        print(f"  marp not found: wrote {md.name} only (open it with the Marp for VS Code extension)")
        return written
    theme = current_style().deck_theme(project.build_dir / "deck-theme.css")
    base = ["marp", "--no-stdin", "--theme-set", theme, "--allow-local-files", md]
    run(base + ["-o", md.with_suffix(".html")])
    written.append(md.with_suffix(".html"))
    if pdf:
        run(base + ["--pdf", "-o", md.with_suffix(".pdf")])
        written.append(md.with_suffix(".pdf"))
    if pptx:
        run(base + ["--pptx", "-o", md.with_suffix(".pptx")])
        written.append(md.with_suffix(".pptx"))
    for f in written:
        print(" ", f)
    return written


def deck_images(project):
    """Render each slide to PNG (for reviewing the deck visually)."""
    need("marp", "Install marp-cli.")
    md = project.out / f"{project.name}.md"
    outdir = project.build_dir / "slides"
    outdir.mkdir(parents=True, exist_ok=True)
    theme = current_style().deck_theme(project.build_dir / "deck-theme.css")
    run(["marp", "--no-stdin", "--theme-set", theme, "--allow-local-files",
         "--images", "png", md, "-o", outdir / "slide.png"])
    files = sorted(outdir.glob("slide*.png"))
    for f in files:
        print(" ", f)
    return files


# ---------------------------------------------------------------------- storyboard
def storyboard(project, timeline=None):
    by_id = {p["id"]: p for p in timeline or []}
    total = sum(p["duration"] for p in timeline) - 0.4 * (len(timeline) - 1) if timeline else None
    d = project.data
    approach = (f"metaphor: {clean(d.get('metaphor'))}" if project.approach == "metaphor"
                else "direct (pictures show the real things)")
    out = [f"# Storyboard: {project.title}", "",
           f"**Key message:** {clean(d.get('key_message'))}  ",
           f"**Audience:** {clean(d.get('audience'))}  ",
           f"**Approach:** {approach}  ",
           f"**Length:** {f'{total:.0f} s' if total else 'not timed yet'}  ·  1920×1080, 30 fps  ·  "
           f"voice: {project.voice['model']}", ""]
    if d.get("mapping"):
        out += ["## Mapping", "", "| Real thing | Shown as | Drawn as |", "|---|---|---|"]
        for m in d["mapping"]:
            out.append(f"| {m.get('real', '')} | {m.get('object', '')} | {m.get('drawn_as', '')} |")
    sourced = any(sc.raw.get("source") for sc in project.scenes)
    out += ["", "## Scenes", "",
            "| # | Time | Picture | Build order (when · motion) | Narration | On-screen text |" + (" Source |" if sourced else ""),
            "|---|---|---|---|---|---|" + ("---|" if sourced else "")]
    for s in project.scenes:
        p = by_id.get(s.id)
        when = f"{p['start']:.1f}s +{p['duration']:.1f}s" if p else "–"
        steps = []
        for b in s.build:
            sid = str(b.get("step"))
            t0 = p["steps"].get(sid, {}).get("t0") if p else None
            at = f"{t0:.1f}s" if t0 is not None else f"at {b.get('at', '?')}"
            steps.append(f"{b.get('what', sid)} ({at} · {b.get('motion', 'fade')})")
        onscreen = s.title + (f"<br>*{s.caption}*" if s.caption and s.layout in ("title", "picture") else "")
        out.append(f"| {s.index} `{s.id}` | {when} | {s.stem}.png | {'<br>'.join(steps) or 'layers in order'} | "
                   f"{s.narration_text or '–'} | {onscreen} |" + (f" {s.raw.get('source', '–')} |" if sourced else ""))
    out += ["", "Motion, captions and audio follow style/STYLE-GUIDE.md §6. Scenes cross-fade in 400 ms."]
    f = project.out / "storyboard.md"
    f.write_text("\n".join(out) + "\n", encoding="utf-8")
    return f


# ---------------------------------------------------------------------- subtitles
def ts(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def chunks(text, limit=SUB_CHARS):
    """Split a sentence into as few cues as fit the limit, with balanced lengths."""
    words = text.split()
    n = max(1, -(-len(text) // limit))
    target = len(text) / n
    out, cur = [], ""
    for w in words:
        if cur and len(out) < n - 1 and (len(cur) + 1 + len(w) > limit or len(cur) + len(w) / 2 >= target):
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur] if cur else out


def srt(project, timeline):
    spans = []                                   # (start, end, text), absolute seconds
    for p in timeline:
        for s in p["sentences"]:
            parts = chunks(s["text"])
            t0, span = p["start"] + s["start"], s["end"] - s["start"]
            total = sum(len(x) for x in parts)
            for part in parts:
                d = span * len(part) / total
                spans.append([t0, t0 + d, part])
                t0 += d
    for i, sp in enumerate(spans):               # linger a little, but never into the next cue
        nxt = spans[i + 1][0] if i + 1 < len(spans) else sp[1] + 1
        sp[1] = min(sp[1] + 0.3, nxt - 0.05)
    cues = [f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(spans, 1)]
    f = project.out / "narration.srt"
    f.write_text("\n".join(cues), encoding="utf-8")
    return f


# ---------------------------------------------------------------------- recording sheet
def recording_sheet(project):
    lines = [f"# Recording sheet: {project.title}", "",
             "Record each line as its own file in `recordings/` (next to scenes.yaml), named as shown.",
             "Any of .wav .m4a .mp3 .flac .ogg works. Leave a little silence before and after: it is trimmed,",
             "and loudness is evened out. The animation re-times to your pace. Lines without a recording",
             "use the text-to-speech voice, so you can record in stages. Then run `./art video <project>`.", "",
             "Tips: one quiet room, the same spot for every take, phone about 20 cm away, a headset mic beats a laptop.",
             ""]
    for s in project.scenes:
        lines += [f"## {s.index} · {s.title}", ""]
        for k, sent in enumerate(s.sentences):
            lines.append(f"- `{s.id}_{k}`: {sent.text}")
        lines.append("")
    f = project.out / "RECORDING_SHEET.md"
    f.write_text("\n".join(lines), encoding="utf-8")
    return f


# ---------------------------------------------------------------------- article
def article(project):
    """STYLE-GUIDE §7: picture, italic caption, alt text, then the talk text as the paragraph."""
    d = project.data
    out = [f"# {project.title}", "", f"**{clean(d.get('key_message'))}**", ""]
    for s in project.scenes:
        out += [f"## {s.title}", ""]
        if s.layout == "table":
            t = s.raw.get("table", {})
            out += [_md_table(t.get("header", []), t.get("rows", [])), ""]
        elif s.layout == "rules":
            out += [_rules(s.raw.get("items", [])), ""]
        else:
            alt = clean(s.raw.get("alt")) or s.caption
            out += [f"![{alt}](pictures/{s.stem}.png)", ""]
            if s.caption:
                out += [f"*{s.caption}*", ""]
        if s.talk:
            out += [s.talk, ""]
    f = project.out / "article.md"
    f.write_text("\n".join(out), encoding="utf-8")
    return f


def docs(project, timeline=None):
    project.out.mkdir(parents=True, exist_ok=True)
    written = [storyboard(project, timeline), recording_sheet(project), article(project)]
    if timeline:
        written.append(srt(project, timeline))
    for f in written:
        print(" ", f)
    return written

