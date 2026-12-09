# Style "art": brand rules

The agent reads this file for every project that uses `style: art`. Rules here override
[STYLE-GUIDE.md](../../style/STYLE-GUIDE.md) where they conflict; everything not mentioned
follows STYLE-GUIDE.

Source: Australian Retirement Trust Brand Portal (sign-in required),
<https://brand.australianretirementtrust.com.au/document/90> (Guidelines: Logo, Colours,
Typography, Iconography, Graphic elements; Written style: How to use, Writing tips, Fund, product
and account names, Numbers, Style sheet) and the Logo library (document/99). Read on
9 December 2026. When the portal changes, update this file and [style.yaml](style.yaml).

## Colours

| ART colour | Hex | Role here |
|---|---|---|
| True Blue (hero colour) | `#0051FF` | primary: the organisation, outlines; headings |
| Deep Blue | `#1C355E` | positive (the good path, what is provided), dark detail; subheadings |
| Living Coral | `#F24E49` | the one accent, the "pop of coral" |
| Pure White | `#FFFFFF` | backgrounds (ART is white-dominant) |
| Sky Blue | `#A1D0F9` | light fills: glass, screens |
| Clear Blue | `#D1F2FF` | "inside" zones, panels, capsules |
| Seagull Grey | `#F2F2F2` | floors, panels, ground (ART has no green) |
| Salmon | `#EECBBC` | soft accent: trails, halos |
| Charcoal Grey | `#333333` | body text |
| Success / error | `#19A5A4` / `#BB261A` | ok / bad (ART's alert icon colours) |

- Coral is a pop, never dominant: one or two coral things per picture, never a large coral area.
- Never put True Blue and Living Coral side by side as colour blocks (they vibrate). Separate them
  with white or a background colour; never coral on a True Blue background.
- Never put two background colours (Clear Blue, Sky Blue, salmons, Seagull Grey) side by side.
- Coral is not a text colour, except inside a capsule (below). Name tags and labels stay in the
  blues or Charcoal Grey.
- The portal lists Light Salmon as `#F6E5DD` in the palette but `#EECBBC` (the palette's Dark
  Salmon) in the chart colours. This style uses `#EECBBC` because the lighter one disappears on white.

## Typography

- Headings: **Merriweather**, sentence case, True Blue. Subheadings: Merriweather, Deep Blue.
- Body text and pictures: **Noto Sans**, Charcoal Grey.
- The engine uses Merriweather for video titles and deck headings (`font.headings` in style.yaml)
  and Noto Sans for everything else. Both are SIL Open Font License (`fonts/OFL-*.txt`).
- Write titles in sentence case.

## Logo

- `logo.svg` is the official Preferred logo (3-line stacked, True Blue, RGB) from the Logo library.
  The deck shows it on every slide, top right, 56 px high (about 156 px wide).
- Never redraw, recolour, stretch or crop the logo, and never put it in a picture. Keep it at
  least 110 px wide and keep its exclusion zone (the circle of the Progress Mark) clear.
- Use it on white only. On True Blue use the WHITE version from the Logo library.
- Only the logo carries the full name as a graphic; in text, see Words.

## Words

These override STYLE-GUIDE §3 where they differ.

- **Name:** write "Australian Retirement Trust" in full the first time, in text and narration;
  "ART" after that (spoken: "Art"). No "the" before the name. "We" and "our" for ART, "you" for
  the reader.
- **Tone:** friendly yet professional, positive and empathetic. Active voice (under 5% passive),
  simple words, explain jargon, prefer verbs to noun phrases, inclusive language.
- **Readability:** Flesch-Kincaid grade 7 (9 at most for corporate documents), Reading Ease 50 or
  more, sentences 14 words or fewer on average.
- **Spelling:** Australian English: -ise endings, "program" (not "programme"), "%" (not "per cent").
- **Names:** full product and account names take capitals; general descriptions of them don't.
  No italics.
- **Numbers:** zero and one in words, 2 and more in numerals; always numerals for units, %, $, dates
  and steps. Commas from 1,000; "2.23 million" or "2.23m"; "$" with no space. Fees to 2 decimal
  places, returns to 1 or 2, and a 0 before a decimal point ("0.5%").

## Pictures

- ART's hero icons are flat, solid, rounded shapes in True Blue with a coral pop: the same
  language as STYLE-GUIDE §4, so pictures use the object library as it is, recoloured by this style.
- To highlight one thing to act on (a web address, phone number, call to action), use a capsule:
  Noto Sans Bold in Living Coral on a Clear Blue capsule, or white on a True Blue capsule.
- ART's own Icon Library and photography are for ART's channels; explainers draw with the library.
