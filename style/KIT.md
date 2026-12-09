# artkit reference

`articulate/artkit.py` is a pure-Python 3 kit (standard library only). Every function returns an SVG fragment string. In a project, `pictures.py` has one function per scene that composes fragments and returns the body; `./art pictures <project>` wraps, renders and splits it into layers for the video.

- Canvas: 1600 × 900. Place objects by bottom-centre or bottom-left so they stand on a ground line (usually y = 780–860).
- Colours: use the palette constants (`NAVY`, `TEAL`, `ORANGE`, `TEAMS[i]`, …), never raw hex.
- **Build steps:** wrap groups in `layer(name, …)` in story order (background → main subject → supporting → accent last). The scene's `build:` list in `scenes.yaml` says when each layer appears and how. Keep layers at the top level (not nested). Anything outside a layer is the backdrop: always visible, behind every layer. To scale a whole composition, scale inside each layer (see `zoom()` in the example project).
- **Return value:** `body`, `(body, viewBox)` to crop (e.g. `(body, (0, 80, W, 680))` for a wide diagram), or `(body, viewBox, background)`.
- Words: only `name_tag`, `label`, `diagram_box`, `code_badge`, `badge` and `chip` write text. Direct pictures may name key objects with `name_tag` (1–3 words); metaphor pictures carry no words except in labelled diagrams, matrices and grids.
- **New objects:** follow STYLE-GUIDE §4.8. Write a function `name(x, y, s=1.0, …)` with its bottom-centre at (x, y), use `OUTLINE` and palette constants, and make the docstring a one-line recipe. Copy `database()`, `padlock()` or `robot()`. Add states with `tag`, `ghost`, `tilt` and `glow` rather than changing the object. Start it in the project's `pictures.py`; move it into `artkit.py` (and this table) once a second project needs it.
- **Icons:** `save_icon(name, obj(0, 0), s, out_dir=...)` writes a 320 × 320 icon on a soft circle; render with `rsvg-convert -w 320`.
- Worked layouts: `examples/direct/pictures.py` (direct: zones, name tags, one layout reused across scenes) and `examples/metaphor/pictures.py` (metaphor: split, scenes, labelled diagram, project objects).


## Document

| Function | What it draws / means |
|---|---|
| `svg(body, bg=BG, vb=None, css=None)` | Wrap fragments in a complete SVG document. vb=(x, y, w, h) crops the canvas. The engine calls this for you. |
| `save(name, body, bg=BG, vb=None, out_dir=".")` | Write <out_dir>/<name>.svg and return its path. |
| `layer(step, *parts)` | Group fragments as one build step: one animation step in the video, named in the scene's `build:` list. Build order = story order. |

## Backgrounds

| Function | What it draws / means |
|---|---|
| `ground(y=780, color=GROUND)` | Ground band from y to the bottom edge. |
| `zone(x, w, color=INSIDE, y=0, h=H)` | Tinted vertical zone, e.g. the inside of the network. |
| `split_halves(arrow_y=440)` | Before/after layout: tinted left half + orange arrow in the centre gap. Draw the 'before' scene in x 40..760 and the 'after' scene in x 840..1560. |
| `divider(x=800, y1=60, y2=780)` | Dashed vertical divider for side-by-side comparisons. |

## People and small objects

| Function | What it draws / means |
|---|---|
| `person(x, y, color, s=1.0, arms=None, head=None)` | Feet at (x, y). arms: list of (hx, hy) hand points (absolute). |
| `key(x, y, s=1.0, color=METAL, rot=0)` | Metal key with its bow at (x, y), pointing right; rot in degrees. Means access bound to a place. |
| `card(x, y, s=1.0, color=ORANGE, rot=0, glow=True, stripe=None)` | Key card centred at (x, y). Orange with glow by default = access granted per job. stripe = team colour. |
| `servers(x, y, s=1.0, color=NAVY, light=TEAL_L)` | Stack of three server units centred at (x, y). A machine in our network. |
| `rack(cx, cy, s=1.0)` | Small server-rack icon centred at (cx, cy). |
| `ticket(x, y, rot=0, s=1.0)` | One paper ticket centred at (x, y). Stack many to show a backlog. |
| `cbox(x, y, s=1.0, tag=None, glow=False)` | Cardboard box = an artifact, centred at (x, y). tag: "ok" admitted, "bad" rejected, "warn" flagged. |
| `star(cx, cy, r, color=ORANGE, glow=False, stroke=None)` | Five-point star centred at (cx, cy), radius r. glow=True for the North Star. |
| `flag(x, y, color=ORANGE)` | Small flag on a pole, base at (x, y). |
| `tree(x, y, s=1.0)` | Decorative tree, base at (x, y). |
| `cloud(cx, cy, s=1.0, color=TEAL_L)` | Cloud centred at (cx, cy). Means hosted outside. |
| `gear(cx, cy, r, color)` | Gear icon centred at (cx, cy). |
| `clock(cx, cy, h, m, r=44)` | Wall clock at (cx, cy) showing h:m. |
| `no_entry(cx, cy, r=34)` | Red no-entry sign at (cx, cy). Means blocked. |
| `calendar(x, y, w=260, circled=(3, 2), color=NAVY2)` | Wall calendar, top-left at (x, y). circled=(col,row) gets an orange ring = a date that matters. |

## Buildings and places

| Function | What it draws / means |
|---|---|
| `house(x, y, w, roof, h=None)` | House, bottom-left at (x, y), width w, roof colour. A team's own place. |
| `fence(x, y, w, h, color=GREY_D)` | Fence around the rectangle (x, y, w, h). A boundary that limits growth. |
| `workshop(x, y, w, roof=TEAL)` | Sawtooth-roof workshop = a build runner. Bottom-left at (x, y). |
| `stall(x, y, c, s=1.0)` | Market stall = an external package source. Bottom-centre at (x, y). |
| `hotel_mini(x, y, w, h)` | Hotel with lit windows, bottom-left (x, y), size w x h. Shared capacity. |
| `tent(x, y, w, color)` | Bottom-centre (x, y). |
| `shack(x, y, w, c, lean=1)` | Crooked DIY shack, bottom-centre (x, y), width w, roof colour c; lean=+1/-1 tilts it. |
| `builder(x, y, c, s=1.0, right=True)` | Person with a raised hammer, feet at (x, y); right=False swings to the left. |

## Walls and boundaries

| Function | What it draws / means |
|---|---|
| `wall_v(x, w, y1, y2, gaps=())` | Vertical navy wall (a boundary we control) from y1 to y2 with crenellations; gaps = [(ya, yb)] openings. |
| `hole(x, y, w, h, c, web=False)` | Opening in a wall at (x, y, w, h) with a coloured frame; web=True adds cobwebs (stale). |
| `crack(x, y)` | Crack marks on a wall near (x, y). |
| `chain(x, y1, y2, color)` | Vertical chain at x from y1 down to y2, in a team colour. |

## Flow, gates and vehicles

| Function | What it draws / means |
|---|---|
| `scanner(x, y1, y2, w=150)` | Customs scanner arch. x = left edge. |
| `conveyor(x1, x2, y)` | Conveyor belt from x1 to x2 with its top at y. |
| `truck(x, y, s=1.0, cargo=True)` | Delivery truck facing right, wheels on y, rear at x. |
| `arrow(x1, y1, x2, y2, color=NAVY2, w=4, dash=None, head=14)` | Straight arrow from (x1, y1) to (x2, y2); dash e.g. '10 8' for dashed. |
| `line(x1, y1, x2, y2, c, w=4, dash="10 8", op=1)` | Straight line; dash=None for solid; op = opacity. |

## Gauges

| Function | What it draws / means |
|---|---|
| `dial(cx, cy, r, v, icon, glow=None)` | Gauge at (cx, cy), needle at v in 0..1. Returns (svg, knob_args); then add knob(*knob_args). |
| `knob(cx, cy, r, col, icon)` | Centre knob for a dial, with an icon ('servers' or a key). |

## Diagram parts (labelled diagrams only)

| Function | What it draws / means |
|---|---|
| `tick(cx, cy, color=TEAL)` | Round tick at (cx, cy) for matrices (orange for the risky column). |
| `dash(cx, cy)` | Grey dash meaning 'not applicable'. |
| `badge(x, y, kind, fs=24, text=None)` | Verdict pill: kind "star" (North Star), "interim" (Interim), "nogo" (No-go), "info" (teal); text= overrides the label. |
| `chip(x, y, code, kind)` | Path chip with a short code. kind: star (target) / base (interim) / ado (grey: stays where it is). Returns (svg, width). |
| `later_arrow(x, y, length=46)` | Short dashed teal arrow meaning 'later step'. |
| `path_line(x, y, items, cond=None)` | items: list of (code, kind); a later arrow between consecutive items. |
| `diagram_box(x, y, w, h, title, lines=(), metaphor=None, accent=NAVY)` | White rounded box with a coloured top bar. lines = grey sub-lines. metaphor = orange italic label under the box, tying it back to the picture story. |
| `name_tag(x, y, text, color=NAVY, size=24, sub=None)` | Short name for an object in a direct picture: white pill, bold navy text, optional grey sub-line. |
| `label(x, y, text, anchor="middle", size=22, color=GREY_D, italic=False, bold=False)` | Text label. Use only in labelled diagrams, matrices and grids. |
| `dashed_path(d, color=ORANGE, width=4, dash="12 9")` | Control / asynchronous path (orange) or 'later' path (teal). |
| `code_badge(x, cy, code, color=NAVY2, w=70, h=54, size=28)` | Rounded square with a short code such as S1, T3, X2. |
| `row_band(x, y, w, h, i)` | Alternating rounded row background for matrices and grids. |

## Construction helpers (use these when inventing new objects)

| Function | What it draws / means |
|---|---|
| `place(fragment, x, y, s=1.0, rot=0)` | Move/scale/rotate a fragment drawn around its own origin (0, 0) = its bottom-centre. |
| `tag(x, y, kind="ok", r=15)` | State tag at (x, y), usually the object's top-right corner. kind: ok (tick) / bad (cross) / warn (!). |
| `ghost(fragment, opacity=0.45)` | Legacy / old / going away: the same object at 45 % opacity (draw it in METAL greys if possible). |
| `tilt(fragment, deg, cx, cy)` | Makeshift / unmanaged / at risk: tilt 2-5 degrees around (cx, cy). |
| `glow(cx, cy, r=95, color="orange")` | Soft radial glow behind the one thing that matters most (orange) or healthy capacity (teal). |
| `icon_svg(fragment, s=1.0, backdrop=True, size=320)` | Stand-alone icon: object drawn around (0, 0) = bottom-centre, fitting x -140..140, y -250..0. Display at 120 px or larger so outlines stay crisp. |
| `save_icon(name, fragment, s=1.0, backdrop=True, out_dir=".")` | Write <out_dir>/<name>.svg as a 320 x 320 icon. |

## New objects built only from the construction rules (examples to copy)

| Function | What it draws / means |
|---|---|
| `database(x, y, s=1.0, body=NAVY2, top=TEAL_L)` | Data store. Recipe: rect + bottom ellipse + top ellipse + 2 band arcs. Body NAVY2 (ours), top TEAL_L. |
| `padlock(x, y, s=1.0, color=NAVY2)` | Lock / protected. Recipe: METAL arc shackle + rounded body + keyhole (circle + bar) in TEAL_L. |
| `shield(x, y, s=1.0, color=NAVY2, mark=True)` | Protection / policy. Recipe: one shield path + white tick. |
| `document(x, y, s=1.0, stripe=TEAMS[5])` | Document / policy / spec. Recipe: white page with folded corner, a colour stripe, grey bars instead of text. |
| `magnifier(x, y, s=1.0)` | Inspection / review. Recipe: NAVY ring with translucent TEAL_L lens + thick WOOD_D handle. |
| `laptop(x, y, s=1.0)` | Workstation / developer. Recipe: NAVY lid + TEAL_L screen with two pale bars + NAVY3 trapezoid base. |
| `robot(x, y, s=1.0, color=NAVY2)` | AI agent / automation. Recipe: pill body like a person + white head with a TEAL visor (no face) + antenna. |
| `lightbulb(x, y, s=1.0)` | Idea / insight. Recipe: LIT circle + METAL bands + NAVY tip; ORANGE_L rays (not the accent orange). |
| `signpost(x, y, s=1.0, left=NAVY2, right=TEAL)` | Choice / options / direction. Recipe: WOOD_D post + two arrow-shaped boards (no words on them). |
| `coins(x, y, s=1.0, n=4)` | Cost / budget. Recipe: stacked discs (rect + ellipse each) in LIT with navy edges. |
| `clipboard(x, y, s=1.0, done=3, rows=4)` | Checklist / compliance. Recipe: WOOD board + white paper + METAL clip + rows of OK ticks and grey bars. |

## Constants

Palette: `NAVY NAVY2 NAVY3 TEAL TEAL_L ORANGE ORANGE_L BG GREY_L GREY GREY_D METAL WHITE GROUND INSIDE WOOD WOOD_D LIT OK BAD SKIN TEAMS[0..5]` (meanings in STYLE-GUIDE §4.2). Drawing: `W H FONT OUTLINE OUTLINE_BIG PERSON_H`.

## General object library

Defined in `articulate/objects.py`, all `name(x, y, s=1.0, ...)` with the bottom-centre at (x, y), registered with `@obj` (so `./art objects` and `./art icons` know them). Visual overview: `style/reference/catalogue.png`.

| Function | Recipe | Usual meaning |
|---|---|---|
| `group(x, y, s=1.0, colors=('#7C6FD0', '#4F8FD6', '#6BBF59'))` | Group: three faceless people, the middle one in front · TEAMS bodies, SKIN heads. | a team, a group of people |
| `speech(x, y, s=1.0, mark=None, color='#FFFFFF')` | Speech bubble: rounded rect + tail + 3 grey bars (or one mark '?'/'!') · WHITE, navy outline. | communication, a message, a question (mark='?') |
| `megaphone(x, y, s=1.0, color='#2A9D8F')` | Megaphone: cone polygon + rim ellipse + handle + back cap · TEAL body, TEAL_L rim, ORANGE_L sound arcs. | an announcement, a campaign |
| `envelope(x, y, s=1.0)` | Envelope: rect + V flap polyline · WHITE, navy outline. | a message, an email, a letter |
| `phone(x, y, s=1.0)` | Smartphone: NAVY rounded rect + TEAL_L screen + 2 white bars + home dot. | a phone, mobile, an app |
| `id_badge(x, y, s=1.0, color='#2A9D8F')` | ID badge on a lanyard: V lanyard + clip + WHITE card with colour stripe, SKIN head, body arc, 2 bars. | identity, a role, an employee |
| `briefcase(x, y, s=1.0, color='#3D5A80')` | Briefcase: rounded body + handle arc + band + METAL clasp · NAVY2 body, NAVY3 band. | work, business, a job |
| `building(x, y, s=1.0, color='#3D5A80')` | Office building: tall rect + roof cap + 3x5 window grid + glass entrance · NAVY2 body, TEAL_L/LIT windows. | an organisation, a company, an office |
| `desk_set(x, y, s=1.0)` | Desk with laptop: WOOD top + 2 legs + NAVY laptop with TEAL_L screen · navy outline on the top. | a desk, workplace, remote work |
| `store(x, y, s=1.0, color='#2A9D8F')` | Shopfront: WHITE front + striped awning with scalloped edge + TEAL_L window + NAVY2 door. | a shop, a supplier, retail |
| `banknote(x, y, s=1.0)` | Banknotes: two offset rounded rects + centre circle + corner dots · TEAL_L notes, TEAL details. | money, payment, salary |
| `piggy_bank(x, y, s=1.0)` | Piggy bank: ellipse body + snout + ear + 2 legs + slot + LIT coin · pink body, navy outline, no face. | savings, a budget, a reserve |
| `chart_bar(x, y, s=1.0, values=(0.35, 0.6, 0.9), accent=False)` | Bar chart: axes + 3 rising bars · TEAL bars (last ORANGE if accent), navy axes. | results, growth, metrics (accent=True: the bar that matters) |
| `pie(x, y, s=1.0, share=0.3, accent=False)` | Pie chart: circle + one wedge · TEAL_L disc, TEAL wedge (ORANGE if accent), navy outline. | a share, a split, a budget |
| `cart(x, y, s=1.0)` | Shopping cart: basket trapezoid + 2 grid lines + handle + base + 2 wheels · WHITE basket, navy lines. | buying, purchasing, procurement |
| `receipt(x, y, s=1.0)` | Receipt: tall paper with zig-zag bottom + grey bars + one NAVY2 total bar · WHITE, navy outline. | an expense, a receipt, a claim |
| `scales(x, y, s=1.0)` | Scales: post + base + beam + 2 hanging pans · NAVY metal, LIT pans, navy outline. | fairness, balance, law, a judgement |
| `certificate(x, y, s=1.0)` | Certificate: landscape page + inner border + grey bars + LIT seal with 2 TEAL ribbons · navy outline. | a qualification, an approval, a certificate |
| `stamp(x, y, s=1.0, color='#3D5A80')` | Rubber stamp: WOOD_D knob + neck + NAVY2 block + TEAL pad, above an OK-green imprint frame. | approval, sign-off, authorisation |
| `pen(x, y, s=1.0)` | Pen and signature: tilted NAVY2 pen with METAL tip and clip + one navy signature squiggle. | a signature, agreeing, a contract |
| `book(x, y, s=1.0, color='#3D5A80')` | Open book: cover under two curved WHITE pages + grey bars · NAVY2 cover, navy outline. | a handbook, guidance, rules, knowledge |
| `warning_sign(x, y, s=1.0)` | Warning sign: rounded triangle + exclamation (bar + dot) · LIT fill, navy outline and mark. | a risk, a warning, caution |
| `hourglass(x, y, s=1.0)` | Hourglass: 2 WOOD_D plates + 2 posts + 2 TEAL_L glass triangles + LIT sand · navy outline. | a deadline, waiting, time running out |
| `steps(x, y, s=1.0, n=4, flag_=True)` | Steps: n rising blocks + small flag on the top step · TEAL_L blocks with TEAL tops, navy outline. | progress, stages, levels, a career path |
| `cycle(x, y, s=1.0, color='#2A9D8F')` | Cycle: two thick arcs around one centre, each with an arrowhead · TEAL, no outline. | a cycle, a recurring review, renewal |
| `funnel(x, y, s=1.0, accent=False)` | Funnel: TEAL_L funnel polygon + TEAL rim + coloured dots in, one dot out (ORANGE if accent). | selection, filtering, prioritising |
| `puzzle(x, y, s=1.0, color='#2A9D8F')` | Puzzle piece: square with a round knob on top and right · TEAL, navy outline. | fit, integration, a missing piece |
| `target(x, y, s=1.0, accent=False)` | Target: 3 rings on a stand + arrow in the centre · WHITE/TEAL rings, NAVY2 arrow (centre ORANGE if accent). | a goal, an objective, a target |
| `trophy(x, y, s=1.0)` | Trophy: LIT cup + 2 handle arcs + stem + WOOD_D base + NAVY2 plinth · navy outline. | achievement, recognition, an award |
| `bell(x, y, s=1.0, ring=True)` | Bell: LIT bell path + rim + NAVY clapper + knob; optional ORANGE_L ring arcs · navy outline. | a notification, a reminder, an alert |
| `map_pin(x, y, s=1.0, color='#3D5A80')` | Map pin: teardrop path + WHITE inner circle · NAVY2 (or ORANGE as the accent), navy outline. | a location, a site, where |
| `globe(x, y, s=1.0)` | Globe: TEAL_L disc + meridian ellipse + vertical and 3 horizontal lines · navy outline and lines. | international, worldwide, global |
| `car(x, y, s=1.0, color='#3D5A80')` | Car, facing right: body + cabin + 2 TEAL_L windows + 2 wheels with METAL hubs · navy outline. | a car, commuting, travel by road |
| `plane(x, y, s=1.0)` | Plane, side view facing right: WHITE fuselage + TEAL tail fin + NAVY2 wing + TEAL_L window row. | a flight, business travel |
| `home(x, y, s=1.0, roof='#2A9D8F')` | Home: WHITE house + roof triangle + door + window + chimney · roof colour by meaning, navy outline. | home, private life, remote work |
| `heart(x, y, s=1.0, color='#E07A9B')` | Heart: one heart path · pink (or ORANGE as the accent), navy outline. | wellbeing, care, health |
| `first_aid(x, y, s=1.0)` | First-aid kit: WHITE box + handle + OK-green cross (not the red cross emblem) · navy outline. | first aid, health and safety, medical |
| `plant(x, y, s=1.0)` | Potted plant: WOOD pot + rim + stem + 4 leaf ellipses · leaf greens, navy outline on the pot. | growth, sustainability, the environment |
| `umbrella(x, y, s=1.0, color='#2A9D8F')` | Umbrella: canopy with scalloped edge + tip + shaft + hook · TEAL canopy, navy outline and shaft. | protection, insurance, cover |
| `hardhat(x, y, s=1.0)` | Hard hat: LIT dome + ridge + brim · navy outline. | safety at work, construction, a site |
| `grad_cap(x, y, s=1.0)` | Graduation cap: NAVY diamond board + NAVY2 cap + LIT tassel · navy outline. | learning, training, education |
| `easel(x, y, s=1.0)` | Easel board: WHITE board with a small TEAL bar chart + 3 WOOD_D legs · navy outline on the board. | a presentation, a training session, a meeting |
