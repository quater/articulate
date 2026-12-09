---
name: explainer
description: Create a new explainer video and/or presentation deck in this repository's style (house style, or a brand style under styles/) from a brief, a prompt or source documents (markdown, Word, PDF, PowerPoint, HTML), on any subject (policies, procedures, processes, strategy, products, finance, HR, training, compliance or technology), end to end, running every build step yourself. Use when the user asks to make, create or draft an explainer, explainer video, presentation, deck, slides, storyboard or illustrated summary, or points at a document to turn into one. Pictures show the real things; only when the user explicitly asks for a metaphor or analogy also load the explainer-metaphor skill.
---

# New explainer, end to end

The user talks to you in chat and does not run commands. You create the project, write everything, run the engine, check the results, fix them and report back. The engine is `./art` at the repo root; it enters the Nix dev shell itself (the first run can take a few minutes while packages download). Run commands from the repo root in the terminal.

**Approach.** Default to **direct**: pictures show the real things, simplified (people and roles, places, documents, money, time, systems), with short name tags. Use the **metaphor** approach only when the user explicitly asks for a metaphor or analogy; then load the `explainer-metaphor` skill too. Never suggest or choose a metaphor yourself, however abstract the material: explain it in real terms.

**Style.** Use the style the user names (`./art style list`), else the default (`styles/DEFAULT`); `./art new` writes it into `scenes.yaml` as `style:`. If `styles/<style>/GUIDE.md` exists, read it before writing: its brand rules (tone, spelling, terms, logo, things to avoid) override STYLE-GUIDE. Draw with the palette constants by role as usual; the style recolours at render time. If the user asks for a style that doesn't exist (e.g. "the ART style"), say so and offer to create it from their brand guidelines with the `explainer-style` skill.

**Before the first project in a session**, read `style/STYLE-GUIDE.md` Part A (rules, story shapes, staying true to the source, words, visual language). Worked examples: `examples/policy/` (a policy, non-technical), `examples/direct/` and `examples/metaphor/` (one technical topic, both approaches).

## 1. Set up the project

- Pick a short kebab-case name from the topic (`travel-policy`, `q3-strategy`). Create it with `./art new <name>`, adding source documents with `--brief <file> [<file> ...]`: .md, .txt, .docx, .odt, .pdf, .pptx, .html are converted to markdown into `brief.md` (originals kept in `source/`). More documents later: `./art source <name> <file>`.
- If the brief came as a chat message, write it into `projects/<name>/brief.md` under "Source material", verbatim. Never rewrite or delete the user's brief or sources.
- From the brief settle: topic, key message (one sentence), audience, facts and names that must be right, outputs (video, deck, both; default both), length (default about 60–90 s, 6–9 scenes), language (the source's, unless asked). Ask only about what is missing **and** matters; otherwise assume and say so later.

## 2. Outline: stop once for approval

Choose the **story shape** that fits the material (STYLE-GUIDE §2.2): change/proposal, policy/rule, process/how-to, concept/product, decision, announcement. Long sources: explain the few things most of the audience needs, and end with where to find the rest.

Write `scenes.yaml` (the template's header comments explain every field):

- `approach: direct`, and a `mapping:` legend (real thing → object) so each thing is always drawn the same way. Pick objects from STYLE-GUIDE §2.3 (abstract ideas as objects) and `style/reference/catalogue.png`.
- Per scene: `title` (a statement, not a topic), `caption` (≤ 85 characters, makes the point alone), `narration` (15–25 words as 2–3 short sentences, orienting in the picture first; each sentence is a cue the animation keys to), `talk` (3–6 sentences of speaker notes), `alt` (one literal sentence), `build` (layers in reveal order), `source` (the section or slide the facts come from).
- Rules, do's and don'ts: a `layout: rules` scene with `items:` (third element `ok`/`bad`/`warn` for ticks and crosses). Comparisons: `layout: table`.
- **Stay true to the source** (STYLE-GUIDE §2.5): exact numbers, dates, amounts and names; *must*/*should*/*may* keep their strength; nothing added. Flag anything ambiguous instead of guessing.
- `pronounce:` for acronyms and names the voice would mangle (`VPN: "V P N"`). If the user wants their own trained voice, set `voice: {model: <name>}` (see `./art my-voice list`). Non-English material: set `voice: {model: ...}` to a voice in that language (`./art voices de_DE-thorsten-high`, `fr_FR-siwis-medium`, `nl_NL-mls-medium`, …).

Run `./art check <name>` and fix every warning. Then show the user a compact outline (scene · title · caption · narration · source) plus your assumptions and anything you flagged, and **wait for a go-ahead**. Skip the wait only if the user already said to go straight through; then mention the outline in your final message.

## 3. Pictures

Load the `explainer-pictures` skill and follow it. When the library has no fitting object, load `explainer-objects` and design one.

## 4. Voice, video, deck

- `./art voice <name>`. If it reports that the Piper voice is missing, run `./art voices <model>` once (about 60–110 MB into `voices/`) and re-run; espeak-ng is the robotic fallback.
- `./art video <name> --skip-voice`, then review each scene's filmstrip (`./art stills <name> <scene-id>`) as described in `explainer-pictures`. Re-render single scenes after fixes: `./art video <name> <scene-id> --skip-voice`.
- `./art deck <name> --pdf --images` and check the title slide, one picture slide and any table or rules slide in `.build/slides/`. Add `--pptx` if the user wants PowerPoint.
- Deck only? Skip voice and video: `./art pictures`, `./art deck`, `./art docs`.
- Icons for a document or intranet page: list them under `icons:` in `scenes.yaml` and run `./art icons <name>`.

## 5. Check and report

Run `./art check <name>`: it reports style problems and automatic picture checks (clipping, empty layers, too much orange, too many tags, tiny content, words in metaphor pictures); scene durations should land in 6–12 s and the video in 60–150 s. Go through the checklist in STYLE-GUIDE §10, including the source check. Then report briefly in chat:

- where the outputs are: `projects/<name>/out/<name>.mp4`, `<name>.pdf`, `article.md`, `pictures/`, `storyboard.md` (with sources per scene, for a reviewer)
- length and number of scenes, what you assumed, and anything flagged as unclear in the source
- that they can ask for changes in plain words, including recording their own voice from `out/RECORDING_SHEET.md`

## Looking at images

Reviewing pictures matters. Open the PNGs with your file or image tool when you can view images. If you cannot view images in this environment, rely on `./art check` (its picture checks catch the common problems), keep compositions close to the worked examples, and ask the user to glance at `out/contact-sheet.png` before the video is final.
