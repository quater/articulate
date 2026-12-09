# articulate

A workspace for explainer videos and presentations in one visual language (house style by default; brand styles under `styles/`): calm, flat navy/teal pictures with one orange accent, a short title and a one-line caption per scene, narrated animation that reveals each picture in step with the voice. Any subject: policies and procedures, processes, strategy and change, products, finance, HR, training, compliance, technology.

The user works through chat (GitHub Copilot in VS Code, or Claude Code) and does not run commands. They give a brief (a prompt, or documents: markdown, Word, PDF, PowerPoint, HTML) or feedback; you do everything else: create the project, write it, run the engine, check the output, fix it, report.

## Skills (`.github/skills/`; `.claude/skills` links to the same folder)

| Skill | Use it when |
|---|---|
| `explainer` | Making a new explainer video and/or deck from a brief or documents, end to end |
| `explainer-pictures` | Drawing, animating and reviewing scene pictures |
| `explainer-objects` | Something the object library can't draw, new objects, icons and icon sets |
| `explainer-metaphor` | Only when the user explicitly asks for a metaphor/analogy-based explainer |
| `explainer-revise` | Any change to an existing explainer, new source versions, voice, language, own recordings, personal voice, style, extra formats |
| `explainer-style` | Adding or changing a style (colours, font, logo, brand rules), e.g. from brand guidelines |

**Approach:** pictures show the real things (direct), always, unless the user explicitly asks for a metaphor or analogy. Never propose or switch to a metaphor yourself; when the user asks, record their words in `metaphor_request:` (without it, `./art` refuses to build the project). **Style:** a project's `style:` (default in `styles/DEFAULT`); read `styles/<style>/GUIDE.md` when it exists, its brand rules override STYLE-GUIDE. **Facts:** everything traces to the source, numbers and obligations exact (STYLE-GUIDE §2.5).

## Map

- `VOICE.md`: narration sources, own recordings, the audio processing chain and its limits
- `style/STYLE-GUIDE.md`: the style, the source of truth (rules, story shapes, fidelity, words, visual language, outputs, checklist)
- `style/reference/catalogue.png`: every object in the library with its meaning; `style/KIT.md`: the drawing functions; `style/reference/`: palette sheet, construction rules, examples; `style/prompts/`: prompts for image-generation AIs and chat assistants without code
- `articulate/`: the engine, run as `./art <command>` from the repo root
  - `artkit.py` drawing kit (scene helpers, diagrams, states) · `objects.py` general object library + registry (`@obj`) · `palette.py`
  - `draw.py` pictures → PNG + one PNG per layer + automatic picture checks · `icons.py` catalogue, object review, icon export
  - `voice.py` narration audio + timing · `video.py` layer animation keyed to the narration, stitching
  - `outputs.py` Marp deck, storyboard, subtitles, recording sheet, article · `ingest.py` documents → markdown · `project.py` scenes.yaml + checks
- `styles/<name>/`: one folder per style: `style.yaml` (colour roles → brand colours, font, logo), `GUIDE.md` (brand rules), `fonts/` (`fonts/local/` is gitignored for unshareable font licences). `styles/house/style.yaml` lists every role. `styles/DEFAULT` names the default. `articulate/styles.py` applies a style as a final pass over the house palette (pictures, icons, video text, deck theme), so drawing code always uses house colours
- `templates/project/`: what `./art new` copies (brief, annotated scenes.yaml, pictures.py); `templates/style/`: what `./art style new` copies; `templates/metaphor.md`: metaphor worksheet
- `projects/<name>/`: one folder per explainer: `brief.md` and `source/` (the user's material, never overwrite), `scenes.yaml` (single source), `pictures.py`, `recordings/`, `out/` (deliverables), `.build/` (intermediates). `out/<name>.mp4` / `.pdf` / `.html` / `.md` and `out/<name>-poster.png` are named after the folder. `projects/` is gitignored: each user's explainers stay on their machine (the exception is the committed showcase `projects/make-an-explainer-video/`, shown in the README)
- Worked examples (reference code, sources only; `./art build examples/<name>` renders them): `examples/policy/` (a non-technical policy), `examples/direct/` and `examples/metaphor/` (one technical topic, both approaches). Don't change them for a user's project; start new work with `./art new`
- `voices/`: Piper text-to-speech models (downloaded with `./art voices`, not committed); `voices/personal/`: the user's own trained voices and their recordings (`./art my-voice`, `articulate/myvoice.py`; gitignored, never commit or move them elsewhere) · `fonts/`: Inter

## Engine commands (you run these; the user doesn't)

```
./art new <name> [--brief FILE ...]   scaffold projects/<name>/; FILEs (.md .docx .pdf .pptx .html ...) become brief.md
./art source <p> FILE ...             add more source documents to the brief
./art check <p>                       style warnings + automatic picture checks
./art pictures <p> [ids]              pictures, layers, out/contact-sheet.png
./art objects [p] [--only a,b]        object catalogue / review sheet (icon, 64 px, true size)
./art icons <p> [name[:ok|bad|warn]]  320 px icons into out/icons/ (or the icons: list in scenes.yaml)
./art voice <p>                       narration audio + timing (recordings > Piper > espeak-ng)
./art stills <p> <id> | <id>@<sec>    filmstrip / single frame in .build/stills/ (to review)
./art video <p> [ids] [--skip-voice] [--burn-subtitles]
./art deck <p> [--pdf] [--pptx] [--images]
./art docs <p>                        storyboard (with sources), subtitles, recording sheet, article
./art build <p>                       pictures → voice → video → deck (HTML + PDF) → docs
./art voices [model]                  download a Piper voice (default en_GB-cori-high; any language)
./art style list | new <s> | preview <s>   styles; preview = palette, catalogue, prompts in .build/style-<s>/
./art my-voice script <v> [FILE ...]  reading script for training a personal voice
./art my-voice prepare|train <v>      recordings -> dataset; write train.sh (user runs it on an NVIDIA GPU)
./art my-voice add <v> FILE.onnx | list   install / list personal voices (use: voice: {model: <v>})
```

`./art` enters the Nix dev shell from `flake.nix` by itself (Python + Pillow + PyYAML + python-pptx, ffmpeg, librsvg, marp-cli, Chromium, piper-tts, espeak-ng, pandoc, poppler); the first run downloads packages. Don't install tools globally. `build` and `video` take one to two minutes; let them finish.

## Conventions

- `scenes.yaml` is the single source. Never hand-edit `out/` or `.build/`; regenerate.
- Pictures are code: one function per scene in the project's `pictures.py`, grouped in `layer()` steps named in the scene's `build:` list. New objects get `@obj(...)` and follow STYLE-GUIDE §4.8.
- Review what you render: fix every `./art check` warning, and look at the contact sheet, filmstrips and slide images when you can view images.
- British spelling unless the brief says otherwise; write in the language of the source.
- Never invent brand values (colours, fonts, rules) for a style: take them from the user's brand material, or ask.
- After changing the engine or the object library, rebuild the examples (`./art build examples/policy`, `examples/direct`, `examples/metaphor`), regenerate the catalogue (`./art objects`) and check their warnings.
