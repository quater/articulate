"""Narration audio and timing.

For every sentence of every scene, in order of preference:
  1. your recording:   projects/<name>/recordings/<scene-id>_<n>.(wav|m4a|mp3|flac|ogg|aac|webm)
  2. Piper neural TTS:  voices/personal/<model>.onnx (your own, ./art my-voice) or
                        voices/<model>.onnx (./art voices downloads one)
  3. espeak-ng:         robotic, but always available offline
  4. silence sized to the sentence, so timing can still be previewed

Recordings and TTS are trimmed of silence at both ends and loudness-normalised.
Writes .build/audio/<scene-id>_<n>.wav and .build/timing.json (sentence start/end
per scene). The animation follows these timings, so speak at your own pace.
Unchanged sentences are not regenerated.
"""
import json
import shutil
import tarfile
import tempfile
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .common import VOICES, duration, ffmpeg, need, run

LEAD = 0.6   # silence at the start of each scene (the title fades in)
GAP = 0.35   # pause between sentences
WPS = 2.4    # words per second, only for silent placeholders
REC_EXT = (".wav", ".m4a", ".mp3", ".flac", ".ogg", ".aac", ".webm")

CLEAN = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
         "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1,areverse,"
         "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000")


def model_path(name):
    """A personal voice (voices/personal/<name>.onnx, never committed) wins over a downloaded one."""
    own = VOICES / "personal" / f"{name}.onnx"
    return own if own.exists() else VOICES / f"{name}.onnx"


def recording(project, name):
    d = project.dir / "recordings"
    for ext in REC_EXT:
        f = d / f"{name}{ext}"
        if f.exists():
            return f
    return None


def synth(src, text, out, voice, rec=None):
    if src == "silence":
        secs = max(1.0, len(text.split()) / WPS)
        ffmpeg("-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{secs:.2f}", out)
        return
    if src == "recording":
        ffmpeg("-i", rec, "-af", CLEAN, "-ac", "1", out)
        return
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        if src == "piper":
            run(["piper", "-m", model_path(voice["model"]), "-f", raw, "--length-scale", str(voice["pace"])],
                input=text)
        else:
            loc = voice["model"].split("-")[0]                  # en_GB-cori-high -> en_GB
            lang = "en-gb" if loc == "en_GB" else loc.split("_")[0]
            run(["espeak-ng", "-v", lang, "-s", "150", "-w", raw, text])
        ffmpeg("-i", raw, "-af", CLEAN, "-ac", "1", out)


def build(project):
    need("ffmpeg", "Install ffmpeg.")
    voice = project.voice
    if shutil.which("piper") and not model_path(voice["model"]).exists():
        try:                                    # first run on a fresh clone: fetch the voice once
            download(voice["model"])
        except (OSError, SystemExit) as e:
            print(f"  could not download voice {voice['model']} ({e}); using espeak-ng")
    piper_ok = model_path(voice["model"]).exists() and shutil.which("piper")
    espeak_ok = shutil.which("espeak-ng")
    idx_f = project.path("audio", "index.json")
    idx = json.loads(idx_f.read_text()) if idx_f.exists() else {}
    # 1. decide the source of every sentence; (re)generate only what changed, in parallel
    plan, todo, used = {}, [], Counter()
    for sc in project.scenes:
        for k, s in enumerate(sc.sentences):
            name = f"{sc.id}_{k}"
            out = project.path("audio", f"{name}.wav")
            rec = recording(project, name)
            if rec:
                src, key = "recording", f"rec:{rec.name}:{rec.stat().st_mtime_ns}:{rec.stat().st_size}"
            elif piper_ok:
                src, key = "piper", f"piper:{voice['model']}:{voice['pace']}:{s.say}"
            elif espeak_ok:
                src, key = "espeak", f"espeak:{s.say}"
            else:
                src, key = "silence", f"silence:{s.say}"
            plan[name] = (out, src)
            used[src] += 1
            if idx.get(name) != key or not out.exists():
                todo.append((name, key, src, s.say, out, rec))
    if todo:
        print(f"  generating {len(todo)} of {len(plan)} sentences")
        with ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(lambda j: synth(j[2], j[3], j[4], voice, j[5]), todo))
        for name, key, *_ in todo:
            idx[name] = key
    # 2. lay the sentences out in time, scene by scene
    timing = {}
    for sc in project.scenes:
        t, sents = LEAD + float(sc.raw.get("lead", 0)), []
        for k, s in enumerate(sc.sentences):
            out, src = plan[f"{sc.id}_{k}"]
            d = duration(out)
            sents.append({"start": round(t, 3), "end": round(t + d, 3), "text": s.text,
                          "file": str(out), "source": src})
            t += d + GAP
        timing[sc.id] = {"sentences": sents, "end": round(t - GAP if sents else LEAD, 3)}
    project.path("timing.json").write_text(json.dumps(timing, indent=1))
    idx_f.write_text(json.dumps(idx, indent=1))
    speech = sum(v["end"] for v in timing.values())
    print(f"  voice: {dict(used)}  ·  narration ≈ {speech:.0f}s")
    if not piper_ok and not used.get("recording"):
        print(f"  note: espeak-ng used; ./art voices {voice['model']} fetches the neural voice")
    return timing


# ---------------------------------------------------------------------- voice download
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main"
# the same voices packed per voice on GitHub, for networks that block Hugging Face
MIRROR = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-{}.tar.bz2"


def download(name):
    """Fetch a Piper voice, e.g. en_GB-cori-high or en_US-lessac-medium, into voices/."""
    try:
        lang_region, speaker, quality = name.split("-", 2)
    except ValueError:
        raise SystemExit("voice names look like en_GB-cori-high (language_REGION-speaker-quality)")
    lang = lang_region.split("_")[0]
    VOICES.mkdir(exist_ok=True)
    files = [VOICES / f"{name}{ext}" for ext in (".onnx", ".onnx.json")]
    try:
        for dest in files:
            if dest.exists():
                print("  have", dest.name)
                continue
            url = f"{HF}/{lang}/{lang_region}/{speaker}/{quality}/{dest.name}"
            print("  downloading", url)
            part = dest.with_name(dest.name + ".part")     # no half-written model if interrupted
            urllib.request.urlretrieve(url, part)
            part.replace(dest)
    except OSError as e:
        print(f"  Hugging Face failed ({e}); trying the GitHub mirror")
        download_mirror(name, [f for f in files if not f.exists()])
    print("  voices available:", ", ".join(sorted(p.stem for p in VOICES.glob("*.onnx"))
                                         + sorted(p.stem for p in (VOICES / "personal").glob("*.onnx"))))


def download_mirror(name, files):
    url = MIRROR.format(name)
    print("  downloading", url)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "voice.tar.bz2"
        urllib.request.urlretrieve(url, archive)
        with tarfile.open(archive) as tar:
            members = {Path(m.name).name: m for m in tar.getmembers() if m.isfile()}
            for dest in files:
                if dest.name not in members:
                    raise SystemExit(f"{dest.name} is not in {url}")
                part = dest.with_name(dest.name + ".part")
                with tar.extractfile(members[dest.name]) as src, open(part, "wb") as out:
                    shutil.copyfileobj(src, out)
                part.replace(dest)
