---
name: explainer-objects
description: Find or design objects and icons in this repository's illustration style. Use when a picture needs something the object library does not have (any subject - a passport, a ship, a vaccine, a contract, a forklift, a ballot box), when the user wants new icons or an icon set for a document, intranet page or slide, or when an existing object needs a variant. Covers searching the catalogue, writing the one-line recipe, drawing the object in code with the @obj decorator, reviewing it at icon size, 64 px and true size, and exporting icons.
---

# Objects and icons

Every picture and icon is built from objects: small functions that return SVG, drawn by the ten construction rules in STYLE-GUIDE §4.8. The library has about 80 (people, places, money, rules, time, world, care); any new one you draw by the same rules looks like it belongs.

## 1. Look first

- The catalogue `style/reference/catalogue.png` shows every library object with its usual meaning; `style/KIT.md` lists the functions and their options. A project's own objects: `./art objects <project>` (writes `projects/<project>/.build/objects.png`).
- STYLE-GUIDE §2.3 maps abstract ideas to objects (approval → `stamp`, fairness → `scales`, a deadline → `hourglass` or `calendar`, privacy → `padlock` …).
- Prefer a state add-on or a combination over a new object: `tag(x, y, "ok"|"bad"|"warn")`, `ghost()` (legacy), `tilt()` (makeshift), `glow()` (the one that matters), a `person` with a prop.

## 2. Design a new object

1. **Recipe first**, one line: shapes · colours · outline. Example: *"Passport: NAVY2 rounded rect booklet + LIT emblem circle + 2 grey bars · navy 3 px outline."*
2. **Rules** (STYLE-GUIDE §4.8): flat front or side view; 4–12 simple shapes (rounded rects, circles, ellipses, simple polygons, thick round-capped lines); 3 px navy outline on the object (4 px for big structures), none on small details; one body colour + one detail colour **by meaning** (ours NAVY/NAVY2, the good path or what is provided TEAL, outside/third party a TEAMS colour, materials WOOD/METAL/WHITE/LIT, the single most important thing ORANGE); at most 3 detail motifs; grey bars instead of text; no letters, logos or faces; size against a person (95 units tall).
3. **Code** it in the project's `pictures.py` (copy the pattern of an object in `articulate/objects.py`, e.g. `stamp`, `hourglass`, `id_badge`):

   ```python
   @obj("travel documents, identity abroad", "world")
   def passport(x, y, s=1.0, color=NAVY2):
       """Passport: NAVY2 rounded booklet + LIT emblem circle + 2 grey bars · navy 3 px outline."""
       return (f'<g transform="translate({x},{y}) scale({s})">'
               f'<rect x="-46" y="-130" width="92" height="130" rx="10" fill="{color}" stroke="{NAVY}" stroke-width="3"/>'
               f'<circle cx="0" cy="-82" r="20" fill="none" stroke="{LIT}" stroke-width="5"/>'
               f'<rect x="-26" y="-40" width="52" height="7" rx="3" fill="{GREY}"/>'
               f'<rect x="-18" y="-26" width="36" height="7" rx="3" fill="{GREY}"/></g>')
   ```

   Bottom-centre at (x, y); everything scales with `s`; palette constants only (they come with `from articulate.artkit import *`). The `@obj(meaning, category)` decorator registers it for the catalogue and icon export.
4. **Review**: `./art objects <project> --only passport,person,document` writes `projects/<project>/.build/objects-review.png`: the icon, the 64 px silhouette next to it, and a lineup at true size next to a person. Check that it reads at 64 px, sits well beside its neighbours (outline weight, level of detail, colours), and has a sensible size. Iterate until it does.
5. Used in more than one project? Move it into `articulate/objects.py`, then run `./art objects` (regenerates the catalogue) and update the table at the end of `style/KIT.md`.

## 3. Icons

- Any registered object is an icon: `./art icons <project> passport padlock document:ok` writes `out/icons/<name>[-state].svg` and `.png` (320 × 320, on a soft circle, auto-centred; `:ok`, `:bad`, `:warn` add a state tag). Or list them under `icons:` in `scenes.yaml` and run `./art icons <project>`.
- A set shares scale and view angle (rule from STYLE-GUIDE §4.9); use icons at 120 px or larger. For tiny sizes, draw a simpler variant instead of shrinking.
- Check the set side by side: `./art objects <project> --only a,b,c,d`.
