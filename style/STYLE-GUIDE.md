# Explainer style guide

Use this style to explain something to people who need to understand it quickly and are not experts in it: employees, customers, leaders, stakeholders and new joiners. It works for any subject: policies and procedures, processes and how-tos, strategy and change, products and services, finance, compliance, training, and technology. Explanations are drawn as calm, flat illustrations in one palette, with very few words inside the pictures. The words go around the pictures: a title, a one-line caption, and talk text (speaker notes or narration).

**Two approaches, one style.**

- **Direct (the default).** The pictures show the real things, simplified: people and roles, places (an office, a home, a shop), documents and forms, money, time, systems, and flows as arrows. Key objects may carry a short name tag. Always use this unless the user explicitly asks for a metaphor or analogy.
- **Metaphor (only on explicit request; never proposed by the agent).** One everyday world stands in for the real things (a hotel and key cards, a workshop and a customs gate), and the pictures carry no words at all. It suits audiences far from the subject and ideas that are abstract. §2.4 says how to choose and map one; the `explainer-metaphor` skill has the workflow.

Everything else (palette, shapes, faceless people, the scene, the story shapes, captions, motion, outputs) is the same for both.

**Styles.** This guide describes the drawing language, in the colours and type of the built-in **house** style. A brand style (`styles/<name>/`) remaps the colours by role (§4.2) and swaps the font and deck theme; everything else here still applies. Where the style's `GUIDE.md` says something different (tone of voice, spelling, logo use, what to avoid), it wins.

**It works for any topic and any medium.** The unit is the **scene**: one point, one picture, one title, one caption and some talk text. A story is an ordered list of scenes. The same scene list becomes a slide deck (Part B, §5), an explainer video (§6), or pictures and icons for documents (§7).

The style started from three technical decks (Appendix A), but nothing in it is technical: the object library (§4.7) covers people, places, money, rules, time, care and travel, and §4.8 gives the rules for drawing any new object or icon so it stays in style. Worked examples: `examples/policy/` (a policy), `examples/direct/` and `examples/metaphor/` (one technical topic, both approaches).

**Contents**

- **Part A, Core (every output):** 1 Rules · 2 Scenes and story · 3 Words · 4 Visual language
- **Part B, Outputs:** 5 Slides · 6 Explainer videos · 7 Pictures and icons in documents
- **Part C, Production:** 8 Making the pictures · 9 From scene list to outputs · 10 Quality checklist
- **Appendix A:** the reference decks

---

# Part A: Core

## 1. The seven rules

1. **One visual world per story.** Direct: the real things, each always drawn as the same object (the runner pool is always the same server stack). Metaphor: one familiar, physical world kept across every picture; never mix two worlds.
2. **Few words in pictures.** Direct pictures name key objects with short tags (1–3 words, §3), never sentences. Metaphor pictures carry no words at all. In both, labelled diagrams, matrices and path grids (§4.6 C–E) carry their labels. No numbers or logos unless the number is the point.
3. **One point per scene.** Every scene answers one question. If a picture needs two captions, it is two scenes.
4. **The caption makes the point.** One plain sentence of 85 characters or fewer that still makes sense without the picture.
5. **Talk text carries the detail.** Speaker notes and narration first orient the viewer in the picture ("On the left, the office; on the right, home."; for a metaphor: "The hotel rooms are the shared servers."), then make the point.
7. **True to the source.** Every fact, number, date and obligation comes from the source material, with its original strength (*must* stays *must*). Simplify the wording, never the meaning (§2.5).
6. **Calm and consistent.** The same palette, line weights, faceless figures and layouts everywhere. One orange accent, used for the thing that matters most.

## 2. Scenes and story

### 2.1 The scene

| Field | What it holds | Used by |
|---|---|---|
| `role` | Its job in the story (§2.2) | Planning |
| `title` | A short statement (§3) | Slide title, video title text |
| `picture` | The picture, plus its **build order** (background → main subject → supporting → accent) | Slide picture, animated video shot |
| `caption` | One sentence of 85 characters or fewer | Text under a slide picture, video caption, figure caption |
| `talk` | 3–6 sentences, orienting in the picture first, then the argument | Speaker notes |
| `narration` | The spoken version, 15–25 words, as short sentences | Video voice-over and subtitles |
| `layout` | `title`, `picture`, `picture-wide` (no caption), `table`, `rules` | Slide layout |

Write the scene list once (the project's `scenes.yaml`, see `templates/project/scenes.yaml`), then build the video, deck and documents from it (§9).

### 2.2 Story shapes

Pick the shape that matches the material; roles are free-form names, these are the usual ones.

| Material | Shape (one scene per step unless noted) |
|---|---|
| **Change, proposal, strategy** | title → **today** → **pain** (why it hurts, who carries it) → **turning-point** → **tomorrow** (one facet per scene) → **how-it-works** → **what-changes** (Today vs Tomorrow table) |
| **Policy, rule, standard** | title → **purpose** (why it exists) → **scope** (who and what it covers) → **core-rule** (one per scene) → **how-to** (what you do, as steps) → **support** (what you get) → **do-dont** (a rules scene with ticks and crosses) → **exceptions** / **consequences** if the source has them → **help** (where to ask, where the full text is) |
| **Process, procedure, how-to** | title → **goal** → **before-you-start** → **step** (one per scene) → **result** → **common-mistakes** (do/don't) |
| **Concept, product, service** | title → **question** (what problem it answers) → **idea** (in one picture) → **parts** → **how-it-works** → **example** → **takeaway** |
| **Decision, options** | title → **context** → **options** (scenario matrix) → **pros-cons** (table) → **recommendation** → **no-go** → **sequence** / **paths** |
| **Announcement, update** | title → **what-changes** → **why** → **what-it-means-for-you** → **when** (calendar, timeline) → **what-to-do-now** |

Mixed material is normal: a policy announcement can open with the announcement shape and use the policy shape for its rules.

**Length.** An idea takes 7–10 scenes; a decision takes 12–16. A video lasts 60–150 seconds, which is 6–14 scenes. When the source is long (a 20-page policy), explain the few things most people need and end with where to find the rest.

### 2.3 Drawing the real things (direct approach)

- **Pick one object per real thing and keep it.** Write a short legend before drawing: real thing → object → colour role. Look in the object library first (§4.7, `style/reference/catalogue.png`); draw a new object by §4.8 when nothing fits.
- **Show structure with places, not boxes.** Organisations, teams, networks and countries are tinted zones (outside left, inside right); boundaries are walls or fences; movement and sequence are arrows and dashed paths; time is a row of day tiles, a calendar or a timeline. Use boxes-and-arrows diagrams only for the how-it-works scene.
- **Name what is not obvious** with a `name_tag` (1–3 words) under or beside the object. Name each thing once per picture, at most 8 tags (fewer is better). Things that are obvious (a person, a laptop) need no tag.
- **States are visible:** tick, cross or warning tags, ghosting for legacy, glow for the thing that matters (§4.8, rule 8).
- **Simplify hard.** Three people stand for a department; one arrow stands for a whole approval chain.

**Abstract ideas as objects.** Most explanations are about abstract things. Show them with a concrete object, consistently within a story:

| Idea | Object |
|---|---|
| A rule, policy, guidance | `document`, `book`, `clipboard` (checklist) |
| Approval, sign-off, agreement | `stamp`, `pen` (signature), `certificate`, `tag(..., "ok")` |
| Not allowed, a risk, caution | `no_entry`, `tag(..., "bad")`, `warning_sign` |
| Fairness, law, a judgement | `scales` |
| Privacy, confidentiality, security | `padlock`, `shield`, `key`, `id_badge` |
| Money, cost, budget, savings | `coins`, `banknote`, `piggy_bank`, `receipt`, `pie`, `chart_bar` |
| A deadline, a date, time | `calendar` (circled date), `hourglass`, `clock` |
| Progress, stages, a career | `steps`, `flag`, `signpost`, `star` (the goal), `target` |
| Recurring, a review cycle | `cycle` |
| Choosing, filtering, priorities | `funnel`, `signpost` |
| Communication, a question, news | `speech` (`mark="?"`), `envelope`, `megaphone`, `bell`, `phone` |
| People, teams, roles | `person`, `group`, `id_badge`, `briefcase` |
| Places | `building` (organisation, office), `home`, `store`, `desk_set`, `map_pin`, `globe` |
| Wellbeing, health, safety | `heart`, `first_aid`, `hardhat`, `umbrella` (cover, insurance) |
| Learning, an idea, knowledge | `grad_cap`, `easel`, `lightbulb`, `book` |
| Growth, sustainability | `plant`, `chart_bar` |
| Travel | `car`, `plane`, `truck` |

### 2.4 Choosing a metaphor (metaphor approach)

A good metaphor is:

- **Physical and familiar.** Buildings, keys, doors, shops, parcels, roads, trails, queues. Avoid sport, films and branded characters.
- **Able to show the pain.** It has a believable "today" that hurts: queues, piles of tickets, holes in a wall.
- **Able to show the fix.** The same world has a natural "tomorrow".
- **Stretchy enough.** It holds 4–6 scenes without bending.
- **Mappable one-to-one.** Every important real thing has exactly one object.

Write the mapping before drawing anything (`templates/metaphor.md`). An example, **API rate limiting as a nightclub door**:

| Real thing | Metaphor object | Drawn as |
|---|---|---|
| API gateway | The club door | `wall_v` with a doorway |
| Rate limiter | Bouncer with a clicker counter | `person` in NAVY2 + small counter (new object, §4.8) |
| Client requests | People in the queue | `person` in TEAMS colours |
| Quota or token | Wristband | small orange band (the accent) |
| Rejected request (429) | Turned away | `tag(..., "bad")` on a person |

In metaphor stories the how-it-works diagram ties each box back to the picture world with an orange italic label (*the front desk*), and talk text maps the picture first ("The hotel rooms are the shared servers").

### 2.5 Staying true to the source

Explainers simplify; they must never change the meaning. This matters most for policies, contracts, compliance and anything people will act on.

- **Every claim traces to the source.** Note the section in each scene's `source:` field (e.g. `"§4"`, `"slide 7"`); the storyboard lists it for review.
- **Numbers, dates, amounts, thresholds and names are exact.** "EUR 300 one-off" stays exactly that; never round or convert.
- **Keep the strength of obligations.** *Must*, *should* and *may* are different; "at least two days" is not "two days".
- **Add nothing.** No invented rules, examples presented as rules, or advice the source does not give. Examples are fine when they are clearly examples.
- **Leave out, don't distort.** If something can't be said correctly in a caption, put it in the talk text, or leave it to the full document and say where that is (a **help** scene).
- **Unclear source?** Ask the owner, or flag it in the outline instead of guessing.

## 3. Words

**Title.** A short statement, not a topic. Use the "Today:" and "Tomorrow:" prefixes for before/after scenes.
- Good: *Two days in the office, one of them together*, *Today: every team runs its own pool*, *Approval takes one step*
- Bad: *Current state*, *Architecture overview*

**Caption.** One sentence of 85 characters or fewer, present tense, plain words, no acronyms unless the audience uses them daily.
- Good: *At least two office days a week, one of them your team's anchor day.*
- Bad: *Pursuant to section 3, attendance obligations apply as defined in the annex.*

**Talk text** (speaker notes). 3–6 sentences. Sentence 1 orients in the picture (direct: what is where; metaphor: what stands for what). The rest make the argument and add the detail the picture left out. Jargon is fine here.

**Narration** (video). The talk text rewritten to be spoken: 15–25 words per scene at about 140 words per minute, short sentences, orienting first. Each sentence is a cue the animation can follow, so break sentences where the picture should change. It must be readable as subtitles.

**Name tags** (direct pictures). 1–3 words, the name the audience uses ("Your manager", "HR team", "Runner pool"), optionally a grey sub-line of 4 words or fewer. Title case for the first word only.

**Diagram labels.** A bold box title of 1–3 words and 1–2 grey sub-lines of 4 words or fewer. Metaphor stories add an orange italic metaphor label under the box (*the front desk*).

**Tables.** First column bold and short. Cells of 20 words or fewer. A fit column uses short verdicts such as "★ North Star", "Interim, with an exit date" or "No-go".

**Lists.** At most 8 items. Each item is a **bold rule** followed by one short sentence. Do/don't lists mark each item with a tick or a cross instead of a number.

**Alt text** (documents and web). One literal sentence describing the picture ("Three runner pools, each in its own subnet with its own firewall rule.").

**Tone.** Confident, plain and friendly. Prefer "we" and "teams" over "users"; address the audience as "you" when the explainer tells them what to do (policies, how-tos). No legalese, no hype. Use one spelling convention throughout (British by default: *organisation*). Write in the language of the source unless asked otherwise.

## 4. Visual language

`style/reference/style-sheet.png` shows the palette, `style/reference/catalogue.png` every object in the library, and `style/reference/new-objects-sheet.png` the construction rules for new objects.

### 4.1 Canvas and export

- Scene pictures: canvas **1600 × 900** (16:9), exported as PNG at **1920 × 1080**. The same files serve slides, videos and documents.
- Labelled diagrams may be cropped vertically (for example 1600 × 680) so they fit under a title.
- Background `#F7F9FB`. Ground band at the bottom: `#E6F2EC` outdoors, `#E2E8F0` for indoor floors.
- When a story has an **inside and an outside** (a network, a company, a country), outside is on the left and inside on the right, tinted `#E6EBF2`. Flow reads left → right.
- Icons: 320 × 320 (§4.9).
- Hex values in this part are the house style; a brand style replaces them by role (§4.2), and its font replaces Inter (§4.3).

### 4.2 Palette

The names are **roles**: always draw with the constants by meaning (NAVY for ours, ORANGE for the one accent, ...). The hex values are the house style; a brand style maps each role to its own colour at render time (`styles/<name>/style.yaml`), so pictures never hard-code brand colours.

| Name | Hex | Meaning / use |
|---|---|---|
| NAVY | `#1F3A5F` | Ours: the organisation, its boundaries and core systems. Outlines. Primary text. |
| NAVY2 | `#3D5A80` | Secondary buildings; our own people in a role (managers, HR, specialists) |
| NAVY3 | `#2B4466` | Brick lines, dark windows, shade |
| TEAL | `#2A9D8F` | The good path, the recommended way, what is provided for you, healthy capacity |
| TEAL_L | `#8FD3C9` | Glass, screens, light fills |
| **ORANGE** | `#F28C28` | **The single accent**: the one thing that matters most in the picture. At most 1–2 orange things per picture. |
| ORANGE_L | `#FFD3A3` | Trails, soft halos, rays |
| GREY_L / GREY / GREY_D | `#E2E8F0` / `#CBD5E1` / `#64748B` | Floors / dividers, paper / secondary text, fences |
| METAL | `#94A3B8` | Metal, tools, legacy things |
| WOOD / WOOD_D | `#C9A27E` / `#A47E5C` | Cardboard boxes (deliverables), wood, makeshift things |
| LIT | `#FFD98E` | Light, lit windows, gold |
| OK / BAD | `#3DBE6A` / `#D9534F` | Accepted / rejected, no-go |
| TEAMS | `#2A9D8F #7C6FD0 #6BBF59 #E07A9B #E9B949 #4F8FD6` | Tell teams, suppliers or clients apart. Never carry meaning. |
| SKIN | `#F2D3B3` | One neutral tone for every head |

Glows (radial, fading to transparent) are the only gradients: orange behind the thing that matters most, teal behind healthy capacity.

### 4.3 Typography

- **Inter** (fallbacks: Segoe UI, Helvetica, Arial), or the active style's font.
- Titles: bold, navy `#224466`. Captions and body: regular, `#24292f`.
- In diagrams: box title 28–34 px bold navy, sub-lines 22–26 px `#64748B`, metaphor labels 22–25 px italic orange.
- Name tags in direct pictures: 22–26 px bold navy on a white pill.
- Sizes are for a 1600-wide canvas. Nothing smaller than 20 px.

### 4.4 Shape and line

- Flat fills with **3–4 px navy outlines** on objects. Round caps and joins.
- Rounded rectangles (radius 6–18) for panels, boxes and chips.
- A soft drop shadow (`dy 6, blur 8, navy 15 %`) only on large blocks and diagram boxes.
- Dashed lines: **orange** for control or asynchronous paths, **teal** for "later" steps, team colours for connections to suppliers.

### 4.5 People

- **Faceless**: a round head (`#F2D3B3`) on a rounded pill body. Arms are thick round-capped lines, and there are no legs.
- Body colour shows the role: TEAMS colours for teams or clients, NAVY2 for our own specialists, grey `#A9B4C2` for strangers or outsiders.
- Emotion comes from props and posture only: sweat drops, raised arms, a mug, a hammer.

### 4.6 Composition patterns

- **A · Before/after split.** The left half is tinted `#EDF1F5` (before) and the right half is plain (after). A thick orange arrow sits in the centre gap, and both halves use the same objects. Used for title pictures.
- **B · Scene.** One big subject in the middle third, supporting objects small, and a ground band. Direct scenes name key objects with tags; metaphor scenes have none.
- **C · Labelled diagram.** White rounded boxes with a coloured top bar, a left-to-right main flow (navy or teal arrows), and an orange dashed control path above. In metaphor stories each box has an orange italic metaphor label underneath. A boundary is a thin navy band when it matters.
- **D · Matrix.** Rows on alternating white and `#F1F4F8` bands, a coloured code badge (S1, T3, X2), ticks or dashes (orange ticks for the risky column), and pill badges for verdicts.
- **E · Path grid.** One row per starting point, lanes as columns. Teal chips with a star mark the target, orange-outlined chips mark interim steps, grey chips mean "stays where it is", and dashed teal arrows show later steps.
- **Side-by-side.** Two halves separated by a dashed grey divider, for contrasts that aren't about time (covered / not covered).
- **F · Steps.** Stations left → right on a ground line, joined by arrows, each with a name tag: for processes and how-tos.
- **G · Time row.** A row of day tiles, months or milestones; the one that matters gets the orange accent: for schedules, deadlines and phases.
- **H · Do / don't.** A rules scene whose items carry a tick or a cross (`items: [rule, sentence, ok|bad]`).

### 4.7 The object library

About 80 objects are ready to use, all drawn by the rules in §4.8. `style/reference/catalogue.png` shows each one as an icon with its usual meaning (regenerate with `./art objects`); `style/KIT.md` lists the functions. Meanings are typical, not fixed: each story's legend or mapping decides what an object stands for.

| Group | Objects |
|---|---|
| People | `person`, `group`, `id_badge`, `briefcase`, `speech`, `envelope`, `megaphone`, `phone`, `laptop`, `robot` |
| Places | `building`, `home`, `house`, `store`, `desk_set`, `hotel_mini`, `workshop`, `stall`, `tent` |
| Money | `coins`, `banknote`, `piggy_bank`, `receipt`, `cart`, `pie`, `chart_bar`, `cbox`, `ticket` |
| Rules | `document`, `book`, `clipboard`, `certificate`, `stamp`, `pen`, `scales`, `warning_sign`, `no_entry`, `padlock`, `shield`, `key`, `card`, `magnifier` |
| Time and progress | `calendar`, `clock`, `hourglass`, `steps`, `cycle`, `funnel`, `puzzle`, `target`, `trophy`, `bell`, `flag`, `star`, `signpost`, `lightbulb`, `gear` |
| World | `map_pin`, `globe`, `car`, `plane`, `truck`, `tree`, `cloud`, `servers`, `database`, `wall_v`, `scanner` |
| Care | `heart`, `first_aid`, `plant`, `umbrella`, `hardhat`, `grad_cap`, `easel` |
| States (add-ons) | `tag(..., "ok" / "bad" / "warn")`, `ghost`, `tilt`, `glow` |

Favourites of metaphor stories: wall with holes (a boundary and its exceptions), chain and key (access tied to a place), the orange key card (access just in time), house on a fenced plot, hotel (a shared pool), workshop, market stall, scanner arch (a checkpoint), conveyor, truck, tickets and a sweating person (an overloaded team), tents (an interim step), the glowing star (the goal), shacks (DIY work).

### 4.8 Making new objects (construction rules)

Any new object (a ship, a contract, a bouncer's counter) is drawn with the same ten rules, which keeps it in style. `new-objects-sheet.png` shows 11 objects built only from these rules.

1. **Flat, front or side view.** No perspective, isometric, 3D or cast shadows. Think of a children's-book elevation.
2. **4–12 simple shapes.** Rectangles (corner radius 3–18), circles, ellipses, simple polygons, and thick round-capped lines. Get the silhouette right first.
3. **Outline.** The object gets a **3 px navy (`#1F3A5F`) outline** (4 px for big structures). Small inner details have no outline. Joins and caps are round.
4. **Colour by meaning.** One body colour and one detail colour from the palette, plus white or a light tint if needed.
   - Ours: NAVY or NAVY2
   - The platform or the good path: TEAL
   - Outside or third-party: a TEAMS colour, or white with team-coloured trim
   - Materials: WOOD, METAL, WHITE (paper), LIT (light, gold)
   - The single most important thing: ORANGE
5. **Detail budget.** At most 3 detail motifs (for example window + door + stripe), repeated in tidy grids. No textures. Suggest text with rounded grey bars, never real letters.
6. **Proportions.** Size against a person: 95 units tall at `s=1`, head radius 15. Desks 100–190 wide, vehicles 220–350 wide, buildings 150–600 tall. Symbols and small items that carry the point (a heart, a stamp, a coin) are drawn larger than life at `s=1` so their outlines stay at 3 px; scale them in a picture so they stay consistent with each other. Oversize the parts that explain the object (doors, handles, lenses, screens).
7. **No words and no faces.** Robots and characters get a visor or a plain head. Show emotion with props (sweat drops `#7CC4E8`, raised arms).
8. **States are add-ons.** The object itself never changes:

   | State | How (artkit) |
   |---|---|
   | Accepted / rejected / flagged | `tag(x, y, "ok"/"bad"/"warn")` at the top-right corner |
   | Legacy, going away | `ghost(...)`: 45 % opacity, ideally redrawn in METAL greys |
   | Makeshift, at risk | `tilt(..., 2–5°)`, optional patches |
   | The one that matters | `glow(cx, cy)` behind it (orange), or teal for healthy capacity |
   | Inactive, unused | Grey fill, or a dashed outline around it |
9. **Orange only for the accent.** At most two orange things per picture, and never for decoration.
10. **Silhouette test.** Render it at 64 px. It must still be recognisable and look like it belongs next to the objects in the catalogue. `./art objects <project> --only new_thing,person,neighbour` draws exactly this: icon, 64 px version and a true-size lineup next to a person.

**Recipe first.** Describe a new object in one line before drawing it:
*"Data store: rectangle + 2 ellipses + 2 band arcs · NAVY2 body, TEAL_L top · 3 px navy outline."*

**In code.** Add a function `name(x, y, s=1.0, ...)` to the project's `pictures.py` that draws the object with its bottom-centre at `(x, y)`, uses palette constants and a 3 px navy outline, has the recipe as its docstring, and is decorated with `@obj("its usual meaning", "category")` so the catalogue and icon export know it. Copy the pattern of objects in `articulate/objects.py` (e.g. `stamp`, `hourglass`, `heart`). Move it into `articulate/objects.py` once a second project needs it.

### 4.9 Icons

The same objects double as stand-alone icons, so there is no separate icon style.

- Canvas **320 × 320**. The object sits on a soft circle (`#EDF1F5`, radius 150), filling about 62 % and centred automatically. `./art icons <project> padlock document:ok heart` writes SVG + PNG into `out/icons/`; any registered object, including new ones, can be an icon.
- Display at **120 px or larger** so the outlines stay crisp. For smaller sizes, redraw with fewer details instead of shrinking.
- One object per icon, plus at most one state tag.
- Icons in a set share scale and view angle.

### 4.10 Don'ts

- No sentences, logos, product icons or third-party brand colours (a product's or supplier's) inside illustrations; the active style's colours are the palette; no words at all in metaphor pictures (name tags only in direct pictures).
- No photographs, 3D, gradients (apart from glows), shadows on small objects, or textures.
- No faces, gender cues or skin-tone variation. No real people or known characters.
- No more than two orange elements in one picture.
- No clutter: if an object doesn't map to something in the story, leave it out.

---

# Part B: Outputs

## 5. Slides

One scene = one slide. Slides are 16:9, white, with the content centred.

| Layout | What goes on it |
|---|---|
| `title` | `# Title`, the picture at about 53 % of the slide height, a one-line subtitle |
| `picture` | `## Title`, the picture at **61 % of the slide height or less** (440 px of 720), the caption below |
| `picture-wide` | `## Title`, the picture at up to 70 % of the height (500 px) with no caption; the caption moves into the notes |
| `table` | `## Title` and a table; for 3–4 rows of sentences, use smaller text (the dense variant) |
| `rules` | `## Title` and a numbered list: a bold rule plus one sentence, left-aligned |

Speaker notes hold the talk text. Never let content overflow the slide: crop wide diagrams rather than shrinking their text. Name picture files `NN-kebab-case.png` in scene order (00 = title).

**Marp** (the reference format).
- Theme: `style/marp-theme.css` (`theme: articulate`). `./art deck <project>` writes `out/<project>.md` from the scene list and renders it.
- Picture: `![h:440](file.png)`; wide picture: `![h:500](file.png)`; title picture: `![h:380](file.png)`.
- Layout classes: `<!-- _class: title -->`, `<!-- _class: dense -->`, `<!-- _class: rules -->`. Notes go in `<!-- … -->`.
- Render with `./art deck <project> --pdf --pptx`, or the Marp for VS Code extension (add `style/marp-theme.css` to `markdown.marp.themes`).

**PowerPoint, Google Slides, Keynote.**
- 16:9, white background, Inter.
- Title 32–36 pt bold `#224466`, centred. Picture centred at 60 % or less of the slide height. Caption 18–20 pt `#24292f`, centred under the picture.
- Tables use Inter 14–16 pt with light grey borders `#D0D7DE` and alternating `#F6F8FA` rows. Talk text goes in the notes pane.

## 6. Explainer videos

One scene = one shot (a long scene may become 2–3 shots that reveal its build steps). Use no objects beyond the scene list.

**Format.** 1920 × 1080, 30 fps, 60–150 s. Scenes last 6–12 s each. Start with a title card (title picture plus title text) and end on the takeaway (the what-changes scene, or one sentence).

**Narration.** Use the scene's `narration`, or rewrite its `talk`: 15–25 words, about 140 words per minute, mapping the picture first. Use one calm voice, no music (or very low music), and no sound effects. Always deliver subtitles (`.srt`, generated in §9).

**On-screen text.** Only the title (top, 0.5 s fade in) and the caption (below the picture, after it settles). The default `stage` layout frames each scene like its slide: title above, picture in the middle, caption below, so text never covers the picture. The `overlay` layout fills the frame with the picture and puts title and caption on white panels at 85 % opacity. Inter, navy titles, 38–50 px. Diagrams keep their labels. A style's logo sits in the corner it has on the slides (`logo:` in its `style.yaml`). The video opens on its poster, the finished title picture faded with a play button in the middle, and fades into the first scene.

**Motion vocabulary** (keep it calm):

| Element | Motion |
|---|---|
| Background, ground, zones | Already there, or a 300 ms fade |
| Main subject | Fade + rise 20 px, 400 ms, ease-out |
| Supporting objects | Same motion, staggered 120 ms apart |
| Arrows and dashed paths | Draw on along the path, 600 ms |
| The orange accent | Arrives last, with one soft glow pulse (scale 1.0 → 1.06 → 1.0, 800 ms) |
| Conveyors, vehicles, queues | Slow constant movement, 40–60 px/s |
| Before/after split | The left half builds, the arrow draws, then the right half builds |
| Scene change | 400 ms cross-fade. No wipes, spins or zooms above 1.1× |

**Build order.** Group picture elements in the scene's build order with `layer(name, …)`. The engine renders each layer separately and reveals it when the narration reaches the scene's `build:` entry for it (`at:` a sentence index, fractions allowed), with the motion named there (`fade`, `draw`, `draw-down`, `pulse`, `slide`, `none`).

**Production.** `./art video <project>` does it end to end: narration audio (your recordings, else a neural text-to-speech voice), layer animation timed to the narration, 400 ms cross-fades, `out/<project>.mp4` and `out/narration.srt`. Alternatives when needed: export the deck to PowerPoint and add entrance animations in build order, or import the PNGs and narration into a video editor and follow `out/storyboard.md`.

## 7. Pictures and icons in documents

For wiki pages, Confluence, README files, Teams posts and reports:

- Use the scene picture at full width, with the caption under it in italics. Give every picture alt text (§3).
- Use icons (§4.9) at 120 px or larger next to headings or in tables. Keep one icon set per document.
- The talk text becomes the paragraph that follows the picture.

---

# Part C: Production

## 8. Making the pictures

**Route 1: code (exact match, the default here).** Each project has a `pictures.py` with one function per scene, built from `articulate/artkit.py` (reference: `style/KIT.md`). Compose in build order with `layer()`, then run `./art pictures <project>`; look at `out/contact-sheet.png` and the filmstrips from `./art stills`.

**Route 2: an image-generation AI (close match).** Use `style/prompts/image-prompts.md` for scenes and `style/prompts/new-object-prompt.md` for new objects and icons. Expect to regenerate, and reject anything with text, faces, gradients or extra colours.

**Route 3: by hand.** Use any vector tool (PowerPoint shapes, Figma, Inkscape) and follow §4.

**What to give other AIs.**

| AI type | Give it |
|---|---|
| Coding agent (Claude Code here) | The repository: `CLAUDE.md` and the `explainer` skill point to everything else. |
| Image generator (M365 Copilot / Designer, ChatGPT, Gemini) | `style-sheet.png` + `new-objects-sheet.png` + 2–3 `ref-*.png`, plus the matching prompt from `style/prompts/`. The sheets show the look and the prompt carries the rules. |
| Chat assistant (no images, no code) | This guide (or `style/prompts/m365-copilot-agent-instructions.md`) for scene lists, captions, notes, narration and image prompts. |

## 9. From scene list to outputs

1. Fill in the project's `scenes.yaml` (worked examples: `examples/direct/`, the default, and `examples/metaphor/`).
2. Draw the pictures in `pictures.py` (§8).
3. `./art build <project>` writes into `out/`:
   - `<project>.mp4`, `narration.srt`: the video and its subtitles (named after the project folder); `<project>-poster.png`: its opening frame and cover, the faded title picture with a play button, for linking to the video from a page
   - `<project>.md`, `<project>.html`, `<project>.pdf`: the Marp deck, talk text as speaker notes
   - `pictures/NN-id.png` (+ `.svg`), `article.md`: pictures and the document version (§7)
   - `storyboard.md`, `RECORDING_SHEET.md`, `contact-sheet.png`: for review and recording your own voice

## 10. Quality checklist

**Every output**
- [ ] One visual world: each real thing always drawn as the same object (direct legend or metaphor mapping written down)
- [ ] Every scene makes one point, and the caption is 85 characters or fewer
- [ ] Words in pictures: direct, only short name tags (at most 8 per picture); metaphor, none (diagrams, matrices and grids excepted)
- [ ] At most two orange elements per picture, used for what matters most
- [ ] Faceless figures, palette colours only, 3–4 px navy outlines, flat fills
- [ ] Every new object has a one-line recipe, follows §4.8 and passes the 64 px silhouette test
- [ ] Inside/outside stories: outside left, inside right; flow reads left → right
- [ ] Metaphor stories: the how-it-works diagram carries orange metaphor labels
- [ ] Talk text and narration orient in the picture before making the point
- [ ] Every fact, number, date and obligation matches the source, with its original strength (§2.5)
- [ ] Spelling and terminology are consistent everywhere

**Slides:** pictures are 61 % of the slide height or less when there is a caption; nothing overflows; notes are present on every scene slide.

**Video:** narration is 15–25 words per scene; motion uses §6 only; subtitles are delivered; the accent arrives last.

**Documents:** every picture has a caption and alt text; icons are 120 px or larger and come from one set.

---

# Appendix A: the reference decks

The style came out of three decks (all using the metaphor approach) about CI/CD runners at ART. Their pictures are in `style/reference/ref-*.png`.

| Deck | Metaphor | Key mappings |
|---|---|---|
| Decouple runner capacity from capability | Houses → hotel → key card | Team runners + IP range = house on a fenced plot; shared runner pool = hotel; per-job network access = key card; firewall policy = door readers programmed once; broker = front desk |
| Build outside, check at the gate | Workshop → market stalls → customs gate → warehouse | Build runner = workshop; package registries = market stalls; firewall exceptions = holes in the wall; artifact = cardboard box; scanning tools = scanner arch; internal repository = warehouse |
| Migration tactics with a North Star | Trail → base camps → bridge → North Star | Target state = North Star; interim runners = base camp; capabilities not ready = bridge under construction; exit date = calendar; team-built runners = shacks |

What the starter objects meant there: wall = ART's internal network · hole = firewall exception · chain and key = rules bound to an IP range · card = per-job network access · hotel = shared runner pool · workshop = build runner · stall = package registry · box = artifact · scanner = security gate · conveyor = pipeline · truck = deployment / migration tooling · tickets = network security's workload · tent = interim runners · star = the North Star · shack = team-built runners · cloud = GitHub-hosted · rack = self-hosted.
