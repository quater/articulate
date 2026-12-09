# Styles

Each folder here is a style: the colours, font, logo and brand rules an explainer is rendered in. `house` is the built-in style and `art` the Australian Retirement Trust style (from the ART Brand Portal, see [art/GUIDE.md](art/GUIDE.md)); [DEFAULT](DEFAULT) names the style new projects use (`art`). A project picks one with `style: <name>` in its `scenes.yaml`.

Add one (e.g. your organisation's brand) by asking the agent: *"Add a style called art from these brand guidelines"*, or by hand: `./art style new <name>`, fill in `style.yaml` and `GUIDE.md`, then `./art style preview <name>`. Step by step: [README, "Styles"](../README.md#styles).

A style sets colours, font, logo and brand rules. How pictures and icons are designed (shapes, outlines, people, composition, new objects, icons) is the same for every style and lives in [STYLE-GUIDE §4](../style/STYLE-GUIDE.md#4-visual-language): §4.2 colour roles, §4.8 new objects, §4.9 icons. The drawing functions are in [KIT.md](../style/KIT.md), every existing object in [catalogue.png](../style/reference/catalogue.png). Pictures and icons are drawn in the house colours and recoloured into the active style when rendered, so they always follow `style.yaml`. `./art style preview <name>` shows the result and writes the [prompts for other AI tools](../style/prompts/) with the style's colours.

Font files whose licence doesn't allow sharing go into `<name>/fonts/local/`, which git ignores.
