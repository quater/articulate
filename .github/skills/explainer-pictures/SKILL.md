---
name: explainer-pictures
description: Draw, animate and review the scene pictures of an explainer project in this repository, on any subject (pictures.py with the artkit drawing kit and object library, layer() build steps timed to the narration, contact sheet, filmstrips and automatic picture checks). Use when writing or changing a project's pictures.py, when a picture or animation looks wrong, or when the explainer or explainer-revise skill reaches its pictures step.
---

# Pictures and animation

Each project's `pictures.py` has one function per scene, named after the scene id with dashes as underscores (`shared-pool` → `shared_pool()`). It returns an SVG body built with `articulate/artkit.py` (reference: `style/KIT.md`), or `(body, viewBox)` to crop, e.g. `(body, (0, 80, W, 680))` for a wide diagram. Table and rules scenes need no function; their picture is generated from `table:` / `items:`.

Start from the closest function in a worked example: `examples/policy/pictures.py` (non-technical: people, places, steps, a week, do/don't), `examples/direct/pictures.py` (a system shown directly) or `examples/metaphor/pictures.py` (metaphor). Pick objects from `style/reference/catalogue.png` (functions in `style/KIT.md`); if nothing fits, use the `explainer-objects` skill. Keep the style rules in STYLE-GUIDE §4 at hand.

## Composition

- Canvas 1600 × 900, objects standing on a ground line around y 780–860 or arranged in zones. Leave breathing space, but fill the frame: if the subject looks small, scale it up (see `zoom()` in the metaphor example).
- Inside/outside stories: outside left, inside right, flow left → right. Processes are stations left → right joined by arrows; schedules are a row of day tiles or a timeline; scope is a side-by-side with a divider (STYLE-GUIDE §4.6 patterns A–H).
- **Direct:** each real thing is always the same object (define small helpers such as `target(i)` or `firewall()` and reuse them across scenes, so scenes read as one picture changing). Name non-obvious objects with `name_tag(x, y, "Runner pool", sub="one subnet")`: 1–3 words, at most 8 tags per picture (fewer is better), never sentences. When several scenes share one layout, build it once (`net_parts()` in the direct example) and reuse it.
- **Metaphor:** no words at all in pictures, except labelled diagrams, tables and grids.
- One orange accent (at most two orange things per picture, e.g. the accent plus an orange arrow or control path). Good paths TEAL, control paths orange dashed, states as `tag(x, y, "ok"|"bad"|"warn")`, legacy with `ghost()`, the thing that matters with `glow()`.

## Layers = animation

- Wrap every group the narration talks about in `layer("name", ...)`, in story order. Names match `step:` in the scene's `build:` list. Layers stay at the top level (never nested). Everything outside a layer is the backdrop: always visible, behind all layers.
- `build:` entries: `at:` sentence index (fractions allowed: `1.5` = halfway through sentence 1), `motion:` `fade` (default) · `draw` / `draw-down` / `draw-up` / `draw-left` (arrows, paths, lines) · `pulse` (the accent, last) · `slide` with `from: [dx, dy]` (things that arrive) · `none` (there from the start). Optional `delay`, `dur`, and `out:` (fade out again at that cue: things that end or are removed).
- Still pictures (slides, documents) show the end state: layers with `out:` are left out of them.
- Background first, then the main subject, supporting things, and the accent last. Nothing should appear before the narration mentions it.

## New objects and icons

Follow the `explainer-objects` skill: recipe, `@obj` function in `pictures.py`, review with `./art objects <name> --only new,person,neighbour`, export icons with `./art icons`.

## Review loop (never skip)

1. `./art pictures <name> [scene-ids]` prints style warnings including automatic picture checks: anything cut off at the edge, empty layers, more than two orange areas, too many name tags, content that is too small, words in metaphor pictures, tiny text. Fix every one. Then look at `projects/<name>/out/contact-sheet.png` and any picture that looks off at full size (`out/pictures/NN-id.png`) for what the checks cannot see: overlaps, tags covering objects, crowding, a picture that does not show its point. If you cannot view images, say so and ask the user to glance at the contact sheet.
2. After voice and video exist: `./art stills <name> <scene-id>` → read `.build/stills/<scene-id>-filmstrip.png`. Check that layers arrive in story order and in step with the narration, the accent arrives last, nothing is clipped, and the caption appears once the picture has settled. A single frame: `./art stills <name> <scene-id>@4.5`.
3. Fix `pictures.py` or `build:` timing, then re-render just that scene: `./art pictures <name> <id>` and `./art video <name> <id> --skip-voice`.
