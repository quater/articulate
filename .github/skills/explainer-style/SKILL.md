---
name: explainer-style
description: Add or change a style (look) for explainers in this repository, such as an organisation's brand (for example the ART style), from brand guidelines, a PowerPoint template, a web page or values the user gives. Use when the user asks for a new style, a brand or corporate style, different colours, fonts or a logo across explainers, or to make a style the default. Covers style.yaml (colour roles, text colours, font, logo), GUIDE.md (brand rules), font licensing, preview and review.
---

# Adding or changing a style

A style is a folder `styles/<name>/`: `style.yaml` (colours, font, logo), `GUIDE.md` (brand rules in words), `fonts/`, and optionally a logo and an own `deck.css`. Pictures are always drawn in house colours by role; the engine recolours them, the video text and the deck at render time (`articulate/styles.py`). So a style never needs drawing code, and every existing object works in it.

**Never invent brand values.** Every colour, font and rule comes from the user's brand material or from the user. If something is missing (no accent colour defined, no font named), leave it out (it keeps the house value) and list it as an open question. Cite the source document and version at the top of `GUIDE.md`.

## 1. Gather

- Ask for the brand guidelines if you don't have them (PDF, PowerPoint template, intranet page). To read a document, convert it to markdown inside the dev shell: `nix --extra-experimental-features "nix-command flakes" develop . --quiet -c python3 -c "from articulate import ingest; print(ingest.to_markdown('FILE'))"`. For a PowerPoint template, also look at its theme colours and fonts.
- Note: primary, secondary and accent colours (hex), neutrals and backgrounds, text colours, typefaces and weights, logo files and usage rules, tone of voice, spelling, terms to use or avoid, disclaimers.

## 2. Create and map

1. `./art style new <name>` (short, lower case: `art`, `acme`). It copies `templates/style/`.
2. **Colours by role, not by hue** (`styles/house/style.yaml` lists every role and its meaning; STYLE-GUIDE §4.2):
   - `navy` = the brand's primary/dark colour (outlines, "ours", primary text); `navy2` lighter, `navy3` darker.
   - `orange` = the brand's **one** accent (used once or twice per picture for the thing that matters most); `orange_l` its light tint. Pick the colour the brand uses for emphasis or calls to action, and make sure it stands out from navy and teal.
   - `teal` = a supporting/positive colour; `teal_l` a light tint (set it: derived tints can come out too strong).
   - `bg` a very light background; `text:` title, body, subtitle, muted.
   - Keep `ok`/`bad` recognisably green/red unless the brand defines its own; leave the rest unset unless the brand defines matching colours (they follow their parent role).
3. **Font:** `font: {family: <Name>, files: {Regular: ..., Medium: ..., Bold: ...}}` (variable fonts work: point every weight at the one file). Check the font licence: commit files to `styles/<name>/fonts/` only if the licence allows sharing with everyone who can read the repository; otherwise put them in `styles/<name>/fonts/local/` (gitignored) and write in `GUIDE.md` where colleagues get them. Missing files fall back to Inter with a warning.
4. **Logo** (deck and video, never in pictures): put the file (SVG preferred) in the style folder, `logo: {file: logo.svg, on: title|all, position: top right, height: 56}` (`on: all`: every slide and every video scene; `title`: the title slide and scene only; height in px on a 1280×720 slide, scaled up for the 1920×1080 video). Follow the brand's clear-space and placement rules.
5. **GUIDE.md:** fill in the template's sections with what the brand says, briefly, and nothing it doesn't say. These rules override STYLE-GUIDE where they conflict; the drawing language (flat, faceless people, one accent, few words) stays.
6. Optional `deck.css`: a complete Marp theme (`/* @theme articulate */`), only if the brand needs more than recolouring `style/marp-theme.css`.

## 3. Preview and review

- `./art style preview <name>` writes `.build/style-<name>/palette.png` (house colour → style colour for every role) `catalogue.png` (every object in the style) and `prompts/` (the [style/prompts](../../../style/prompts/) files with the style's colours, for colleagues who draw with other AI tools). Look at both: the accent must stand out, outlines must read on the background, tints must stay light, ok/bad must be distinguishable, nothing should look muddy.
- Render a real example: copy `examples/policy` to `projects/<name>-sample/`, set `style: <name>` in its `scenes.yaml`, run `./art build <name>-sample`, and check the contact sheet, a filmstrip (`./art stills ...`) and slide images (`./art deck ... --pdf --images`). Show the user the palette sheet and a few pictures and slides, with the list of open questions, and adjust.

## 4. Finish

- Default for new projects: write `<name>` into `styles/DEFAULT` if the user wants it. Existing projects keep their `style:`.
- Tell the user to commit `styles/<name>/` (not `fonts/local/`) so colleagues get the style, and delete the sample project if they don't need it.
