"""Pictures: one function per scene, named after the scene id (dashes -> underscores).

Return an SVG body string, or (body, viewBox) to crop, e.g. (body, (0, 80, W, 680)) for a wide
diagram, or (body, viewBox, background). Wrap groups in layer(name, ...) in story order: the
names are the `step:` values in scenes.yaml. Anything outside a layer is the backdrop (always
visible, behind every layer). Keep layer() at the top level, not nested.

Canvas 1600 x 900; objects stand on a ground line around y = 780-860.
Style rules: style/STYLE-GUIDE.md §4.   Function reference: style/KIT.md.
Worked examples: examples/direct/pictures.py (default), examples/metaphor/pictures.py
Direct pictures name key objects with name_tag(x, y, "Runner pool"); metaphor pictures carry no words.
New objects: write a one-line recipe as the docstring and follow STYLE-GUIDE §4.8.
"""
from articulate.artkit import *  # noqa: F403


def title():
    """Before/after split: tinted left half (before), orange arrow, plain right half (after)."""
    back = f'<rect x="0" y="0" width="800" height="{H}" fill="#EDF1F5"/>' + ground(760)
    before = "".join(servers(x, 560, 0.9) for x in (200, 400, 600)) + name_tag(400, 680, "Before")
    after = servers(1200, 560, 1.4, TEAL) + name_tag(1200, 680, "After")
    return (back
            + layer("before", before)
            + layer("arrow", arrow(742, 440, 868, 440, ORANGE, 12, head=36))
            + layer("after", after))


# def today():
#     return ground(800) + layer("scene", ...) + layer("problem", ...)
