"""Your own text-to-speech voice: a Piper voice fine-tuned on your recordings.

  ./art my-voice script <name> [FILE ...]   reading script: voices/personal/<name>/script.txt
                                            (sentences from FILEs, or from your projects and the examples)
  ./art my-voice prepare <name>             recordings/0001.m4a ... -> dataset/wavs/*.wav + metadata.csv
  ./art my-voice train <name> [--lang en-gb] [--epochs 2000]
                                            writes train.sh (run it on a machine with an NVIDIA GPU)
  ./art my-voice add <name> FILE.onnx [FILE.onnx.json]   install a voice trained elsewhere
  ./art my-voice list                       installed personal voices

Everything lives in voices/personal/, which git ignores: your recordings and your voice never
leave your machine. Use the voice in a project with  voice: {model: <name>}  in scenes.yaml.
"""
import re
import shutil
import sys
from pathlib import Path

from .common import PROJECTS, ROOT, VOICES, duration, ffmpeg, need

PERSONAL = VOICES / "personal"
REC_EXT = (".wav", ".m4a", ".mp3", ".flac", ".ogg", ".aac", ".webm")
# fine-tuning start point (TRAINING.md in OHF-Voice/piper1-gpl); any medium checkpoint works
CKPT_PAGE = "https://huggingface.co/datasets/rhasspy/piper-checkpoints/tree/main/en/en_US/lessac/medium"
CKPT_URL = ("https://huggingface.co/datasets/rhasspy/piper-checkpoints/resolve/main/"
            "en/en_US/lessac/medium/epoch%3D2164-step%3D1355540.ckpt")
# training audio: mono 22.05 kHz 16-bit, low rumble removed, silence trimmed, even loudness
PREP = ("highpass=f=60,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.1,"
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse,"
        "loudnorm=I=-20:TP=-2:LRA=11")


def home(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
        sys.exit("voice names are lower case, e.g. jane or jane-medium")
    return PERSONAL / name


def read_script(d):
    f = d / "script.txt"
    if not f.exists():
        sys.exit(f"{f} not found: run ./art my-voice script {d.name} first")
    rows = []
    for line in f.read_text(encoding="utf-8").splitlines():
        num, sep, text = line.partition("|")
        if sep and num.strip().isdigit() and text.strip():
            rows.append((num.strip(), text.strip()))
    return rows


# ---------------------------------------------------------------------- script
def _sentences(text):
    text = re.sub(r"<!--.*?-->|`[^`]*`|\[([^\]]*)\]\([^)]*\)|https?://\S+", r"\1", text, flags=re.S)
    for para in re.split(r"\n\s*\n", text):
        para = " ".join(ln.strip(" #>*-•\t") for ln in para.splitlines() if "|" not in ln)
        para = re.sub(r"\*+|_{2,}|\\", "", para)
        for s in re.split(r"(?<=[.!?])\s+", para):
            s = s.strip(" \"'")
            words = s.split()
            if 6 <= len(words) <= 22 and s[-1:] in ".!?" and s[:1].isupper() \
                    and sum(c.isalpha() for c in s) > 0.7 * len(s.replace(" ", "")):
                yield s


def _default_texts():
    """Text you already narrate: briefs and scene lists of your projects, then the examples."""
    import yaml
    for d in sorted(PROJECTS.glob("*")) + sorted((ROOT / "examples").glob("*")):
        if (d / "brief.md").exists():
            yield (d / "brief.md").read_text(encoding="utf-8", errors="replace")
        if (d / "scenes.yaml").exists():
            data = yaml.safe_load((d / "scenes.yaml").read_text(encoding="utf-8")) or {}
            for sc in data.get("scenes") or []:
                yield "\n\n".join(str(sc.get(k) or "") for k in ("narration", "talk"))


def script(name, files, limit=500):
    from .ingest import to_markdown
    d = home(name)
    d.mkdir(parents=True, exist_ok=True)
    f = d / "script.txt"
    if f.exists():
        sys.exit(f"{f} already exists (delete it to start a new script)")
    texts = [to_markdown(p) for p in files] if files else list(_default_texts())
    seen, rows = set(), []
    for t in texts:
        for s in _sentences(t):
            if s.lower() not in seen:
                seen.add(s.lower())
                rows.append(s)
    rows = rows[:limit]
    if len(rows) < 150:
        print(f"  only {len(rows)} sentences: add more documents (a few hundred sentences make a good voice)")
    f.write_text("# number|sentence: record each line as recordings/<number>.m4a (or .wav, .mp3, ...)\n"
                 + "".join(f"{i:04d}|{s}\n" for i, s in enumerate(rows, 1)), encoding="utf-8")
    (d / "recordings").mkdir(exist_ok=True)
    words = sum(len(s.split()) for s in rows)
    print(f"  {f}: {len(rows)} sentences, about {words / 140:.0f} minutes of reading")
    print(f"  record each line into {d / 'recordings'}/0001.m4a, 0002.m4a, ... then: ./art my-voice prepare {name}")


# ---------------------------------------------------------------------- prepare
def prepare(name):
    need("ffmpeg", "Install ffmpeg.")
    d = home(name)
    rows = read_script(d)
    wavs = d / "dataset" / "wavs"
    wavs.mkdir(parents=True, exist_ok=True)
    meta, missing, total = [], [], 0.0
    for num, text in rows:
        src = next((d / "recordings" / f"{num}{e}" for e in REC_EXT if (d / "recordings" / f"{num}{e}").exists()), None)
        if src is None:
            missing.append(num)
            continue
        out = wavs / f"{num}.wav"
        if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
            ffmpeg("-i", src, "-af", PREP, "-ac", "1", "-ar", "22050", "-sample_fmt", "s16", out)
        total += duration(out)
        meta.append(f"{out.name}|{text}\n")
    if not meta:
        sys.exit(f"no recordings found in {d / 'recordings'} (named 0001.m4a, 0002.wav, ...)")
    (d / "dataset" / "metadata.csv").write_text("".join(meta), encoding="utf-8")
    print(f"  {len(meta)} recordings, {total / 60:.1f} minutes of speech -> {d / 'dataset'}")
    if missing:
        print(f"  not recorded yet: {len(missing)} lines ({', '.join(missing[:8])}{' ...' if len(missing) > 8 else ''})")
    if total < 20 * 60:
        print("  aim for at least 20-30 minutes of speech; more gives a steadier voice")
    print(f"  next: ./art my-voice train {name}")


# ---------------------------------------------------------------------- train
TRAIN_SH = """#!/usr/bin/env bash
# Fine-tunes a Piper voice on your recordings and installs it as voices/personal/{name}.onnx.
# Needs an NVIDIA GPU with CUDA (on Windows: the NVIDIA driver; WSL2 passes the GPU through),
# Python 3.10-3.13 with venv, git, and: sudo apt install build-essential cmake ninja-build python3-dev python3-venv
# Run outside the Nix shell:  bash voices/personal/{name}/train.sh
# Time: about 25 s per hour of audio per epoch on an RTX 3090, so 2000 epochs of 1 h ~ 14 h.
# Stop and resume:  CKPT=<path to last.ckpt> bash train.sh
set -euo pipefail
cd "$(dirname "$0")"
EPOCHS="${{EPOCHS:-{epochs}}}"
BATCH="${{BATCH:-16}}"

nvidia-smi -L || {{ echo "No NVIDIA GPU found: training on a CPU takes days. Continue anyway with FORCE=1."; [ "${{FORCE:-}}" = 1 ]; }}
[ -f dataset/metadata.csv ] || {{ echo "run ./art my-voice prepare {name} first"; exit 1; }}

if [ ! -d piper1-gpl/.venv ]; then
  [ -d piper1-gpl ] || git clone --depth 1 https://github.com/OHF-Voice/piper1-gpl.git
  (cd piper1-gpl && python3 -m venv .venv && . .venv/bin/activate \\
     && python3 -m pip install -e '.[train]' && ./build_monotonic_align.sh && python3 setup.py build_ext --inplace)
fi
. piper1-gpl/.venv/bin/activate

if [ ! -f base.ckpt ]; then
  curl -fL -o base.ckpt.part "{ckpt_url}" && mv base.ckpt.part base.ckpt || {{
    echo "Could not download the starting checkpoint. Download a medium .ckpt by hand from"
    echo "  {ckpt_page}"
    echo "and save it as $(pwd)/base.ckpt, then run this script again."; exit 1; }}
fi

if [ -n "${{CKPT:-}}" ]; then START=(--ckpt_path "$CKPT"); else START=(--model.warmstart_ckpt base.ckpt); fi
python3 -m piper_tts.train fit \\
  --data.voice_name "{name}" \\
  --data.csv_path dataset/metadata.csv \\
  --data.audio_dir dataset/wavs \\
  --model.sample_rate 22050 \\
  --data.espeak_voice "{lang}" \\
  --data.cache_dir cache \\
  --data.config_path {name}.onnx.json \\
  --data.batch_size "$BATCH" \\
  --trainer.max_epochs "$EPOCHS" \\
  --trainer.default_root_dir training \\
  "${{START[@]}}"

LAST="$(ls -t training/lightning_logs/*/checkpoints/*.ckpt | head -1)"
python3 -m piper_tts.train.export_onnx --checkpoint "$LAST" --output-file ../{name}.onnx
cp {name}.onnx.json ../{name}.onnx.json
echo "Installed voices/personal/{name}.onnx. Use it with  voice: {{model: {name}}}  in scenes.yaml."
"""


def train(name, lang="en-gb", epochs=2000):
    d = home(name)
    if not (d / "dataset" / "metadata.csv").exists():
        sys.exit(f"no training set yet: ./art my-voice prepare {name}")
    f = d / "train.sh"
    f.write_text(TRAIN_SH.format(name=name, lang=lang, epochs=epochs, ckpt_url=CKPT_URL, ckpt_page=CKPT_PAGE))
    f.chmod(0o755)
    print(f"  wrote {f}\n  run it on a machine with an NVIDIA GPU, outside the Nix shell:  bash {f.relative_to(ROOT)}")


# ---------------------------------------------------------------------- add / list
def add(name, onnx, config=None):
    home(name)
    src = Path(onnx)
    cfg = Path(config) if config else src.with_name(src.name + ".json")
    for p in (src, cfg):
        if not p.exists():
            sys.exit(f"{p} not found (a Piper voice is a .onnx file plus its .onnx.json config)")
    PERSONAL.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, PERSONAL / f"{name}.onnx")
    shutil.copyfile(cfg, PERSONAL / f"{name}.onnx.json")
    print(f"  installed {PERSONAL / name}.onnx; use it with  voice: {{model: {name}}}  in scenes.yaml")


def listing():
    found = sorted(PERSONAL.glob("*.onnx")) if PERSONAL.exists() else []
    for p in found:
        print(f"  {p.stem}  ({p.stat().st_size / 1e6:.0f} MB)")
    if not found:
        print("  no personal voices yet (./art my-voice script <name> to start)")
    for d in sorted(x for x in PERSONAL.glob("*") if x.is_dir()) if PERSONAL.exists() else []:
        n = len(list((d / "recordings").glob("*"))) if (d / "recordings").exists() else 0
        print(f"  in progress: {d.name} ({n} recordings)")
