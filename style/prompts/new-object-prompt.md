# Prompt: a new object or icon in the style

> Colours here are the house style. For another style (for example your brand), use the copy that `./art style preview <name>` writes to `.build/style-<name>/prompts/`.

Use this when a story needs something the kit doesn't have yet (a ship, a contract, a robot, a data centre). Attach `style/reference/style-sheet.png` and `style/reference/new-objects-sheet.png`.

## With a coding agent (exact style)

```
Add a new object to articulate/artkit.py (or the project's pictures.py) in the Metaphor Explainer style.

Object: {what it is, e.g. "a cargo ship"}
It stands for: {its meaning in the story, e.g. "a release leaving for production"}
Colour role: {ours = NAVY/NAVY2 | platform/good = TEAL | outside = a TEAMS colour |
              material = WOOD/METAL/WHITE/LIT | the accent = ORANGE}
Needed states: {none | ok/bad/warn tag | legacy | at risk | the one that matters}
Also as an icon: {yes/no}

Follow STYLE-GUIDE.md section 4.8 exactly (the same rules apply whether the object goes into slides, a video or a document):
1. Write the one-line recipe first (shapes + colours + outline), e.g.
   "Cargo ship: hull polygon + 3 stacked container rects + funnel rect ·
   NAVY2 hull, TEAMS container colours, WHITE cabin · 3 px navy outline".
2. Implement it as a function name(x, y, s=1.0, ...) with its bottom-centre at
   (x, y), using palette constants and OUTLINE, with the recipe as its docstring.
   Copy the pattern of database(), padlock() or robot().
3. Use 4-12 shapes, flat front or side view, no words, no faces, at most
   3 detail motifs, orange only if it is the accent of the picture.
4. Size it against person() (95 units tall).
5. Render it next to 2-3 existing objects (for example person, workshop and
   cbox) and at 64 px. Check that it looks like it belongs, and fix it if it
   doesn't.
6. If an icon is needed: save_icon("icon-<name>", <name>(0, 0), s=...) and
   render it at 320 px.
```

## With an image-generation AI (close style)

```
Draw a single {OBJECT} as a flat vector icon, front or side view, matching the
attached style sheets exactly. Build it from a few simple shapes (rectangles,
circles, ellipses, simple polygons, thick rounded lines) with a 3 px navy
#1F3A5F outline and round joins. Colours: body {BODY COLOUR, e.g. slate blue
#3D5A80}, details {DETAIL COLOUR, e.g. light teal #8FD3C9}; no other colours
{except one orange #F28C28 element if it is the key item}. At most three kinds
of detail, laid out neatly. Centred on a soft light grey circle #EDF1F5, square
canvas, nothing else in the image. No text, letters, numbers, faces, 3D,
perspective, gradients, textures or shadows.
```

Then compare the result side by side with `new-objects-sheet.png`. Regenerate if the outline weight, colours or level of detail differ.
