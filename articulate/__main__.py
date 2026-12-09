"""articulate: explainer videos and decks from one scene list.

  ./art new <name> [--brief FILE ...]   start a project in projects/<name>/ (FILE: .md .docx .pdf .pptx .html ...)
  ./art source <project> FILE ...       add more source documents to a project's brief
  ./art check <project>                 style warnings for the scene list
  ./art pictures <project> [ids...]     draw the pictures (+ layers for the video, contact sheet)
  ./art stills <project> <id|id@sec>... preview video frames (a filmstrip per scene, or one frame)
  ./art voice <project>                 narration audio + timing (recordings > Piper > espeak-ng)
  ./art video <project> [ids...]        animate and stitch out/<project>.mp4
          --skip-voice                  keep the current audio (after visual-only edits)
          --burn-subtitles              draw the narration on screen instead of the caption
  ./art deck <project> [--pdf] [--pptx] [--images]   Marp deck (HTML always; PDF/PPTX via Chromium)
  ./art docs <project>                  storyboard, subtitles, recording sheet, article
  ./art build <project>                 everything above, in order
  ./art objects [project] [--only a,b]  object catalogue / review sheet for new objects
  ./art icons <project> [name[:ok|bad|warn] ...]   320 px icons into out/icons/
  ./art voices [name]                   download a Piper voice (default: en_GB-cori-high)
  ./art style list | new <name> | preview <name>   the looks under styles/ (add your own)
  ./art my-voice script|prepare|train|add|list ...  your own text-to-speech voice (kept out of git)

<project> is a name under projects/ or a path to a folder with scenes.yaml (e.g. examples/policy).
"""
import argparse
import shutil
import sys

from . import draw, icons, ingest, myvoice, outputs, styles, video, voice
from .common import PROJECTS, TEMPLATES
from .project import DEFAULT_VOICE, check, resolve, unrequested_metaphor


def cmd_new(a):
    dest = PROJECTS / a.name
    if dest.exists():
        sys.exit(f"{dest} already exists")
    shutil.copytree(TEMPLATES / "project", dest)
    sy = dest / "scenes.yaml"
    sy.write_text(sy.read_text(encoding="utf-8").replace("style: house ", f"style: {styles.default_name()} ", 1), encoding="utf-8")
    (dest / "recordings").mkdir(exist_ok=True)
    for f in a.brief or []:
        print(f"  added {f}: {ingest.add_source(dest, f)} words")
    print(f"created {dest}\nnext: put the topic into {dest / 'brief.md'}, then ask the agent (Claude or Copilot) to make the explainer.")


def warnings(project, timeline=None):
    durs = {p["id"]: p["duration"] for p in timeline} if timeline else None
    msgs = check(project, durs)
    if msgs:
        print("\nStyle warnings:")
        for m in msgs:
            print("  -", m)
    else:
        print("\nNo style warnings.")
    return msgs


def timeline_or_none(project):
    try:
        return video.plan(project)
    except SystemExit:
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="art", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new")
    p.add_argument("name")
    p.add_argument("--brief", nargs="+")
    p = sub.add_parser("source")
    p.add_argument("project")
    p.add_argument("files", nargs="+")
    for name in ("check", "voice", "docs", "build"):
        sub.add_parser(name).add_argument("project")
    p = sub.add_parser("pictures")
    p.add_argument("project")
    p.add_argument("ids", nargs="*")
    p = sub.add_parser("stills")
    p.add_argument("project")
    p.add_argument("specs", nargs="+")
    p.add_argument("--burn-subtitles", action="store_true")
    p = sub.add_parser("video")
    p.add_argument("project")
    p.add_argument("ids", nargs="*")
    p.add_argument("--skip-voice", action="store_true")
    p.add_argument("--burn-subtitles", action="store_true", default=None)
    p = sub.add_parser("deck")
    p.add_argument("project")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--pptx", action="store_true")
    p.add_argument("--images", action="store_true", help="also render each slide to PNG for review")
    p = sub.add_parser("objects")
    p.add_argument("project", nargs="?")
    p.add_argument("--only", help="comma-separated object names: review sheet with a true-size lineup")
    p = sub.add_parser("icons")
    p.add_argument("project")
    p.add_argument("names", nargs="*")
    p.add_argument("--size", type=int, default=320)
    p = sub.add_parser("voices")
    p.add_argument("name", nargs="?", default=DEFAULT_VOICE)
    p = sub.add_parser("style")
    p.add_argument("action", choices=["list", "new", "preview"])
    p.add_argument("name", nargs="?")
    p = sub.add_parser("my-voice", description=myvoice.__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("action", choices=["script", "prepare", "train", "add", "list"])
    p.add_argument("name", nargs="?")
    p.add_argument("files", nargs="*", help="script: documents to take sentences from; add: FILE.onnx [FILE.onnx.json]")
    p.add_argument("--lang", default="en-gb", help="train: espeak-ng language of the recordings (en-gb, en-us, de, ...)")
    p.add_argument("--epochs", type=int, default=2000)
    a = ap.parse_args(argv)

    if a.cmd == "new":
        return cmd_new(a)
    if a.cmd == "voices":
        return voice.download(a.name)
    if a.cmd == "style":
        if a.action == "list":
            for n in styles.names():
                d = styles.get(n).data
                print(f"  {n}{' (default)' if n == styles.default_name() else ''}: {d.get('description', '')}")
            return
        if not a.name:
            sys.exit(f"./art style {a.action} <name>")
        return styles.new(a.name) if a.action == "new" else styles.preview(a.name)
    if a.cmd == "my-voice":
        if a.action == "list":
            return myvoice.listing()
        if not a.name:
            sys.exit(f"./art my-voice {a.action} <name>")
        if a.action == "script":
            return myvoice.script(a.name, a.files)
        if a.action == "prepare":
            return myvoice.prepare(a.name)
        if a.action == "train":
            return myvoice.train(a.name, a.lang, a.epochs)
        if not a.files:
            sys.exit("./art my-voice add <name> FILE.onnx [FILE.onnx.json]")
        return myvoice.add(a.name, *a.files[:2])
    if a.cmd == "objects":
        return icons.objects_command(resolve(a.project) if a.project else None, a.only)

    project = resolve(a.project)
    print(f"[{project.name}] {a.cmd}")
    if a.cmd not in ("check", "source") and unrequested_metaphor(project):
        sys.exit(f"stopped: {unrequested_metaphor(project)}")
    if a.cmd == "check":
        warnings(project, timeline_or_none(project))
    elif a.cmd == "pictures":
        draw.build(project, a.ids)
        warnings(project)
    elif a.cmd == "source":
        for f in a.files:
            print(f"  added {f}: {ingest.add_source(project.dir, f)} words")
    elif a.cmd == "icons":
        icons.icons_command(project, a.names, a.size)
    elif a.cmd == "stills":
        video.stills(project, a.specs, a.burn_subtitles)
    elif a.cmd == "voice":
        voice.build(project)
    elif a.cmd == "video":
        if not a.skip_voice:
            voice.build(project)
        _, tl = video.build(project, a.ids, a.burn_subtitles)
        outputs.docs(project, tl)
        warnings(project, tl)
    elif a.cmd == "deck":
        outputs.deck(project, a.pdf, a.pptx)
        if a.images:
            outputs.deck_images(project)
    elif a.cmd == "docs":
        outputs.docs(project, timeline_or_none(project))
    elif a.cmd == "build":
        print("pictures"); draw.build(project)
        print("voice"); voice.build(project)
        print("video"); _, tl = video.build(project)
        print("deck"); outputs.deck(project, pdf=True)
        print("docs"); outputs.docs(project, tl)
        warnings(project, tl)


if __name__ == "__main__":
    main()
