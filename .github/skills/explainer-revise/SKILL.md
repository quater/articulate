---
name: explainer-revise
description: Change an existing explainer project in this repository and rebuild only what is affected, without the user running commands. Use for feedback such as reword a caption or narration, change, move, enlarge or recolour something in a picture, change timing or pacing, add, remove or reorder scenes, make it shorter or longer, update it to a new version of the source document, switch the voice, its speed or its language, use the user's own voice recordings or their trained personal voice, switch to another style or brand, export icons, add PowerPoint or burned-in subtitles, or rebuild after manual edits.
---

# Revising an explainer

Find the project (`projects/<name>/`; if unclear which, list `projects/` and ask). Read its `scenes.yaml` and, for picture changes, its `pictures.py`. Make the change at the source (never edit files in `out/` or `.build/`), rebuild the smallest affected part, look at the result and report what changed.

| The user wants | Edit | Then run |
|---|---|---|
| Different title or caption | `scenes.yaml` | `./art video <p> <id> --skip-voice` (on-screen text) and `./art deck <p> --pdf` |
| Different speaker notes (`talk`) or alt text | `scenes.yaml` | `./art deck <p> --pdf` and `./art docs <p>` |
| Different narration | `scenes.yaml` (keep 15–25 words; split sentences where the picture should change; check `build:` cues still fit) | `./art video <p>` (only changed lines are re-voiced; every scene re-times) and `./art deck <p> --pdf` |
| Something in a picture | `pictures.py` (follow the `explainer-pictures` skill) | `./art pictures <p> <id>`, `./art video <p> <id> --skip-voice`, `./art deck <p> --pdf` |
| Timing (too fast, too slow, something appears too early) | `build:` (`at`, `delay`, `motion`), `hold:` for a longer pause, `lead:` for a pause before the first line, `caption_at:` | `./art video <p> <id> --skip-voice` (after `lead:`, `./art voice <p>` first) |
| Slower or faster voice | `voice: pace:` (1.0 normal, 1.1 default, higher is slower) | `./art video <p>` |
| Another voice | `voice: model:`; fetch it with `./art voices <model>` (e.g. `en_US-lessac-medium`, `en_GB-alan-medium`, `en_GB-jenny_dioco-medium`) | `./art video <p>` |
| A word pronounced wrongly | `pronounce:` map, or a narration line as `{text: "...", say: "..."}` | `./art video <p>` |
| Add / remove / reorder scenes, shorter / longer | `scenes.yaml` (+ `pictures.py` for new scenes); keep the arc and 60–150 s | `./art build <p>` |
| Their own voice | They record lines from `out/RECORDING_SHEET.md` into `projects/<p>/recordings/` named `<scene-id>_<n>.m4a` (wav/mp3/flac/ogg also fine); you only rebuild | `./art video <p>` |
| Their trained personal voice ("use my voice") | `voice: model: <name>` from `./art my-voice list`; if they have none, explain the `my-voice` route (README, "Route 2") and run the script/prepare/train steps for them | `./art video <p>` |
| Another style ("in the ART style") | `style: <name>` (`./art style list`); read `styles/<name>/GUIDE.md` and adjust words that break its rules. If the style doesn't exist, use the `explainer-style` skill first | `./art build <p>` |
| PowerPoint | nothing | `./art deck <p> --pptx` |
| Narration burned into the video | `video: subtitles: burn` | `./art video <p> --skip-voice` |
| Picture fills the frame, text on panels | `video: layout: overlay` (keep the top and bottom of pictures free) | `./art pictures <p>` and `./art video <p> --skip-voice` |
| Switch to a metaphor (only if the user explicitly asks) or back to direct | follow the `explainer-metaphor` skill (record `metaphor_request:`); back to direct: `approach: direct`, remove `metaphor_request:`/`metaphor:`, redraw in real terms | `./art build <p>` |
| A new version of the source document | `./art source <p> <file>` (appends it to `brief.md`); compare with the old version, update every affected scene and its `source:` | `./art build <p>` |
| Another language | translate `scenes.yaml` text (keep facts exact), `voice: model:` in that language (`./art voices de_DE-thorsten-high`, …) | `./art build <p>` |
| Icons for a document or page | `icons:` list in `scenes.yaml` (e.g. `[padlock, document:ok]`), or a new object via the `explainer-objects` skill | `./art icons <p>` |
| Something the library cannot draw | follow the `explainer-objects` skill | `./art pictures <p> <id>` and the video step |

After every rebuild: look at the affected output (contact sheet, `./art stills <p> <id>` filmstrip, or `./art deck <p> --images` slides), run `./art check <p>`, and fix new warnings. Report in one or two lines what changed and which files were regenerated. If the user's own recordings exist, mention which lines still use the synthetic voice (`./art voice <p>` prints the count).
