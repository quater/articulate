# Image prompts (for image-generation AIs)

> Colours here are the house style. For another style (for example your brand), use the copy that `./art style preview <name>` writes to `.build/style-<name>/prompts/`.

Use these prompts for scene pictures (for slides, videos or documents) when the AI can't run code, for example Microsoft Designer in M365 Copilot, ChatGPT or Gemini. For an exact match, use `articulate/artkit.py (or the project's pictures.py)` instead.

**Always attach** `style/reference/style-sheet.png` and 2–3 images from `style/reference/` that are close to the picture you want, and say: *"Match the style of the attached reference images exactly."*

## The style line (append to every prompt)

```
Flat vector illustration in a calm corporate explainer style. Use only this palette:
navy #1F3A5F, slate blue #3D5A80, teal #2A9D8F, light teal #8FD3C9, a single orange
accent #F28C28, cardboard brown #C9A27E, light grey background #F7F9FB with a pale
green ground band #E6F2EC along the bottom. Clean simple shapes with 3-4 px navy
outlines and rounded corners; soft shadow only under large objects. People are
faceless: round peach heads and pill-shaped bodies in solid colours, no legs, no
facial features. Wide 16:9 composition with generous empty space. No text, no
letters, no numbers, no labels, no logos, no photos, no 3D, no gradients except a
soft orange glow behind the single most important object.
```

## Templates by layout

**A · Before/after split (title image)**
```
Split composition. The left half has a slightly grey-blue tint and shows {BEFORE,
in metaphor objects}. The right half shows {AFTER}, using the same objects so the
change is obvious. A thick orange arrow in the centre gap points from left to right.
{STYLE LINE}
```

**B · Metaphor scene**
```
{MAIN SUBJECT} stands in the centre of the image on the ground band. Around it,
smaller: {SUPPORTING OBJECTS}. {ACCENT OBJECT} is the only orange element and glows
softly. {OPTIONAL: Outside is on the left, inside a navy brick wall on the right.}
{STYLE LINE}
```

**C · Labelled diagram.** Don't use an image AI: it garbles text. Build the diagram with `artkit.diagram_box`, or with slide shapes that follow STYLE-GUIDE §4.6 C.

## Worked examples (from the reference decks)

1. **Today: every team builds its own house**
   *Six small houses, each on its own tightly fenced plot side by side. Above them a long navy fortress with six coloured doors; a chain with a metal key hangs from each house up to its matching door. One dashed red outline of an extra house that doesn't fit its plot.* + style line

2. **Access is a key card, issued per job**
   *Split scene. Left: a hotel front desk; a clerk encodes a glowing orange key card and hands it to a guest. Right: the same guest drops the card into a slot by an exit door, and the card dissolves into small orange squares.* + style line

3. **Check at the gate**
   *A conveyor belt runs left to right. On the left a sawtooth-roof workshop puts cardboard boxes on the belt. In the middle an orange scanner arch with three small coloured lights on top; one box drops down a chute into a red bin. On the right, through a gap in a navy brick wall, boxes with green tick tags enter a warehouse.* + style line

4. **Not everything is ready yet**
   *Two grassy cliffs with a gap between them. On the left cliff a comfortable base camp: two teal tents, a flag, people relaxing. Across the gap a half-built wooden bridge, an orange crane lowering a plank, traffic cones. On the far side a trail climbs to a navy mountain with a glowing orange star above it.* + style line

5. **The biggest risk: teams building their own runners**
   *A tidy teal workshop sits unused inside a dashed outline. Several crooked wooden shacks with different coloured roofs spring up across a field, each with a faceless person hammering. From each shack a dashed line runs to a new hole punched in a navy brick wall. Behind the wall a person in slate blue is buried beside a tall pile of paper tickets. A small truck speeds in from the bottom left dropping boxes.* + style line

## New objects and icons

For something the reference sheets don't show, use `prompts/new-object-prompt.md` and attach `new-objects-sheet.png`. It contains the construction rules.

## Reject and regenerate if you see

Any text or letters · faces or facial features · extra colours (purple gradients, neon) · photographic or 3D rendering · more than two orange elements · busy backgrounds · logos or brand marks.
