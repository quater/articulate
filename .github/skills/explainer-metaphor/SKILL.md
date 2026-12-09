---
name: explainer-metaphor
description: Build an explainer around one everyday metaphor (an analogy such as a hotel and key cards, a workshop and a customs gate, a nightclub door) instead of showing the real things. Use only when the user explicitly asks for a metaphor, an analogy or "the metaphor style", for a new explainer or to convert an existing one. Never load it on your own initiative. Works together with the explainer and explainer-pictures skills.
---

# Metaphor approach

Only on the user's explicit request. If they haven't asked, stop here and use the direct approach. Record their request verbatim in `scenes.yaml` as `metaphor_request: "<their words>"` (without it, every `./art` build command stops with an error).

Same style, same engine, same outputs as the default direct approach; what changes is what the pictures show. One familiar, physical world stands in for the real things across every scene, and the pictures carry **no words at all** (labelled diagrams, tables and grids excepted). Rules: STYLE-GUIDE §2.4 and the metaphor notes in §1, §3, §4.6. Worked example: `examples/metaphor/` (compare `examples/direct/`, the same topic shown directly).

## Choose the metaphor: stop for approval

1. From the brief, list the real things that matter (5–8: systems, people, boundaries, the problem, the fix, the key mechanism).
2. Propose 2–3 metaphor worlds, one line each, scored as in `templates/metaphor.md`: physical and familiar (buildings, keys, doors, shops, parcels, roads, queues; no sport, films or brands), shows today's pain, shows tomorrow's fix in the same world, holds 4–6 scenes, maps one-to-one.
3. Recommend one and write `projects/<name>/metaphor.md` from `templates/metaphor.md`: candidates table plus the mapping (real thing → metaphor object → how it is drawn → colour role). The single most important real thing gets the orange accent.
4. Show the user the recommendation and the mapping, and **wait**. This replaces nothing: the outline stop of the `explainer` skill still follows (the user may approve both at once).

If no candidate maps cleanly, say so and recommend the direct approach instead.

## Scene list differences

- `approach: metaphor`, `metaphor_request: "<the user's words>"`, `metaphor: "<one line, e.g. houses → hotel → key cards>"`, and the `mapping:` list (required; `./art check` warns without it).
- Talk text and narration map the picture first ("The hotel is the shared runner pool; the key card is access for one job."), then make the point. Keep the metaphor's words in captions only where the audience will get them without the picture.
- The how-it-works scene is a labelled diagram (`diagram_box(..., metaphor="the front desk")`) that ties each real component back to its metaphor object with an orange italic label.
- Never mix two worlds, and never let a scene introduce an object that is not in the mapping.

## Pictures differences

- No `name_tag`, labels, numbers or letters in scene pictures.
- Reuse library objects (STYLE-GUIDE §4.7 lists the metaphor favourites: wall, hole, chain and key, key card, house and fence, hotel, workshop, stall, box, scanner, conveyor, truck, tickets, tent, star, shack) with the meaning the mapping gives them; draw new world objects with the `explainer-objects` skill.
- A before/after split (`split_halves`-style: tinted left, orange arrow, plain right) makes a strong title picture.

## Converting an existing direct explainer

Keep the brief, key message and scene order. Choose and approve the metaphor as above, then rewrite titles, captions, talk and narration to map the picture first, set `approach: metaphor` and `mapping:`, and redraw every picture function. Rebuild with `./art build <name>`, then review as in `explainer-pictures`.
