"""Load a project (projects/<name>/scenes.yaml) and check it against the style rules."""
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .common import PROJECTS

CAPTION_MAX = 85
NARRATION_WORDS = (15, 25)
DURATION = (6, 12)
LAYOUTS = ("title", "picture", "picture-wide", "table", "rules")
MOTIONS = ("fade", "draw", "draw-right", "draw-left", "draw-down", "draw-up", "pulse", "slide", "none")
DEFAULT_VOICE = "en_GB-cori-high"


@dataclass
class Sentence:
    text: str          # shown in subtitles and recording sheet
    say: str           # what the text-to-speech engine reads (pronunciation fixes applied)


@dataclass
class Scene:
    index: int
    id: str
    raw: dict
    sentences: list = field(default_factory=list)

    @property
    def layout(self):
        return self.raw.get("layout", "picture")

    @property
    def role(self):
        return self.raw.get("role", "")

    @property
    def title(self):
        return clean(self.raw.get("title"))

    @property
    def caption(self):
        return clean(self.raw.get("caption"))

    @property
    def talk(self):
        return clean(self.raw.get("talk"))

    @property
    def build(self):
        return self.raw.get("build") or []

    @property
    def picture_fn(self):
        return self.raw.get("picture") or self.id.replace("-", "_")

    @property
    def stem(self):
        """File name stem: scene order + id, e.g. 03-key-card."""
        return f"{self.index:02d}-{self.id}"

    @property
    def narration_text(self):
        return " ".join(s.text for s in self.sentences)


def clean(s):
    return " ".join(str(s or "").split())


def split_sentences(text):
    return [p for p in re.split(r"(?<=[.!?])\s+", clean(text)) if p]


class Project:
    def __init__(self, path):
        self.dir = Path(path).resolve()
        f = self.dir / "scenes.yaml"
        if not f.exists():
            sys.exit(f"{f} not found")
        self.data = load_yaml(f)
        self.build_dir = self.dir / ".build"
        self.out = self.dir / "out"
        self.pronounce = self.data.get("pronounce") or {}
        self.scenes = []
        for i, raw in enumerate(self.data.get("scenes") or []):
            sid = str(raw.get("id") or f"scene{i}")
            sc = Scene(i, sid, raw)
            sc.sentences = self._sentences(raw.get("narration"))
            self.scenes.append(sc)
        from .styles import activate
        activate(self.style)

    # ------------------------------------------------------------------ settings
    @property
    def name(self):
        return self.dir.name

    @property
    def title(self):
        return clean(self.data.get("title")) or self.name

    @property
    def approach(self):
        """direct (default): pictures show the real things, with short labels.
        metaphor: one everyday world stands in for the real things (see the explainer-metaphor skill)."""
        return str(self.data.get("approach") or "direct").lower()

    @property
    def style(self):
        """The look: a folder under styles/ (default: the name in styles/DEFAULT)."""
        from .styles import default_name
        return str(self.data.get("style") or default_name())

    @property
    def voice(self):
        v = self.data.get("voice") or {}
        if isinstance(v, str):
            v = {"model": v}
        return {"model": v.get("model", DEFAULT_VOICE), "pace": float(v.get("pace", 1.1))}

    @property
    def video(self):
        v = self.data.get("video") or {}
        return {"layout": v.get("layout", "stage"), "subtitles": v.get("subtitles", "file")}

    def scene(self, sid):
        for s in self.scenes:
            if s.id == sid or str(s.index) == str(sid):
                return s
        sys.exit(f"no scene '{sid}' in {self.name}. Scenes: {', '.join(s.id for s in self.scenes)}")

    def select(self, ids):
        return [self.scene(i) for i in ids] if ids else list(self.scenes)

    # ------------------------------------------------------------------ narration
    def _say(self, text):
        for word, spoken in self.pronounce.items():
            text = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", spoken, text)
        return text

    def _sentences(self, narration):
        if not narration:
            return []
        items = narration if isinstance(narration, list) else split_sentences(narration)
        out = []
        for it in items:
            if isinstance(it, dict):
                text = clean(it.get("text"))
                out.append(Sentence(text, clean(it.get("say")) or self._say(text)))
            else:
                text = clean(it)
                out.append(Sentence(text, self._say(text)))
        return [s for s in out if s.text]

    # ------------------------------------------------------------------ build state
    def path(self, *parts):
        p = self.build_dir.joinpath(*parts)
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    def timing(self):
        f = self.build_dir / "timing.json"
        return json.loads(f.read_text()) if f.exists() else None

    def layers(self, scene):
        f = self.build_dir / "layers" / scene.id / "layers.json"
        return json.loads(f.read_text()) if f.exists() else None


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        sys.exit("PyYAML missing: run inside the dev shell (nix develop, or ./art).")
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def resolve(name_or_path):
    """A project is given as a path or as a name under projects/."""
    p = Path(name_or_path)
    if (p / "scenes.yaml").exists():
        return Project(p)
    q = PROJECTS / name_or_path
    if (q / "scenes.yaml").exists():
        return Project(q)
    sys.exit(f"no project at '{name_or_path}' (looked for scenes.yaml in {p} and {q})")


# ---------------------------------------------------------------------- checks
def unrequested_metaphor(project):
    """Metaphors are only built on the user's explicit request (quoted in metaphor_request:)."""
    if project.approach == "metaphor" and not clean(project.data.get("metaphor_request")):
        return ("approach: metaphor without metaphor_request: metaphors are only built when the user explicitly "
                "asks for one. Quote their request in metaphor_request:, or use approach: direct.")
    return None


def check(project, durations=None):
    """Style warnings for the scene list. durations: {scene_id: seconds} once timing exists."""
    msgs = []
    d = project.data
    if project.approach not in ("direct", "metaphor"):
        msgs.append(f"approach '{project.approach}' unknown (use direct or metaphor)")
    keys = ["title", "key_message", "audience"]
    if project.approach == "metaphor":
        keys.append("metaphor")
        if not d.get("mapping"):
            msgs.append("metaphor approach without a mapping table: write real thing -> metaphor object first")
        if unrequested_metaphor(project):
            msgs.append(unrequested_metaphor(project) + " (blocks every build command)")
    for key in keys:
        if not clean(d.get(key)):
            msgs.append(f"top-level '{key}' is empty")
    seen = set()
    for s in project.scenes:
        w = lambda text: msgs.append(f"[{s.id}] {text}")  # noqa: E731
        if s.id in seen:
            w("duplicate scene id")
        seen.add(s.id)
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", s.id):
            w("id should be lower-case kebab-case (it names files and recordings)")
        if s.layout not in LAYOUTS:
            w(f"unknown layout '{s.layout}' (use one of {', '.join(LAYOUTS)})")
        if not s.title:
            w("title missing")
        if s.layout in ("title", "picture") and not s.caption:
            w("caption missing")
        if len(s.caption) > CAPTION_MAX:
            w(f"caption is {len(s.caption)} characters (max {CAPTION_MAX})")
        if not s.talk:
            w("talk (speaker notes) missing")
        if s.layout in ("title", "picture", "picture-wide") and not clean(s.raw.get("alt")):
            w("alt text missing (one literal sentence describing the picture)")
        words = len(s.narration_text.split())
        if not s.sentences:
            w("no narration: the video scene will be silent")
        elif not NARRATION_WORDS[0] <= words <= NARRATION_WORDS[1]:
            w(f"narration is {words} words (aim for {NARRATION_WORDS[0]}-{NARRATION_WORDS[1]})")
        n = len(s.sentences)
        for b in s.build:
            mo = b.get("motion", "fade")
            if mo not in MOTIONS:
                w(f"build step {b.get('step')}: unknown motion '{mo}' ({', '.join(MOTIONS)})")
            at = b.get("at")
            if at is not None and n and float(at) > n:
                w(f"build step {b.get('step')}: at={at} but the scene has only {n} sentence(s)")
        meta = project.layers(s)
        if meta is not None and s.build:
            have = set(meta["steps"])
            want = {str(b.get("step")) for b in s.build}
            for miss in sorted(want - have):
                w(f"build step '{miss}' is not a layer() in the picture")
            for extra in sorted(have - want):
                w(f"layer '{extra}' is not in build: it will be visible from the start")
        for problem in (meta or {}).get("lint", []):
            w(f"picture: {problem}")
        if durations and s.id in durations:
            sec = durations[s.id]
            if not DURATION[0] <= sec <= DURATION[1] + 1:
                w(f"scene runs {sec:.1f}s (aim for {DURATION[0]}-{DURATION[1]}s)")
    if durations:
        total = sum(durations.values())
        if not 45 <= total <= 160:
            msgs.append(f"video runs {total:.0f}s (aim for 60-150s)")
    return msgs
