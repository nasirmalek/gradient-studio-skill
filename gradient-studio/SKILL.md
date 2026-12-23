---
name: gradient-studio
description: Design gradients, animated (live) gradients, logo tiles and posters for a brand, website or product. Use when the user asks for a gradient, mesh or glow background, live or animated background, hero background, logo, logo edit, poster, banner, story or social post graphic, or brand visuals in gradient style.
---

# Gradient studio

Makes on-brand gradients, animated gradients, logo tiles and posters. `assets/studio.html` is a
self-contained visual editor. `scripts/make.py` fills it from a brief and exports PNG, CSS and video.

## 1. Ask before making

First take everything you can from the request, the project (CSS variables, Tailwind config,
theme files, logo files, fonts) and earlier messages. Then ask only for what is missing, in one
message. Use your question tool with choices if you have one.

| Ask | Options or example | If the user says "you choose" |
|---|---|---|
| Name, and is it a brand, website or product | "Acme, a product" | required, never invent it |
| Brand colors | hex codes, or a site or file to take them from | 3 neighbouring hues that fit the subject |
| What to make | background, animated background, logo, poster | background |
| Gradient style | **glow** (soft blooms rising from below), **mesh** (free color spots), **linear** (angled bands), **radial** (from one center), **conic** (sweeps around a point) | glow |
| Background tone | light, dark, or a hex | light |
| Font | Google Font name or a font file | match the site, else Bricolage Grotesque |
| Text (posters) | tag, headline, subline, words to color differently | name as tag; ask for the headline |
| Logo or image | file path, or none | first letter of the name |
| Size | 16:9 wallpaper, 1:1 post, 4:5 poster, 9:16 story, 3:1 banner, 1:1 logo | by what is being made |
| Motion (if animated) | loop seconds, movement 10 to 100 | 12 and 55 |

Adapt to the situation: a hero background needs no headline, a logo needs no size question, a
sale poster needs the offer and dates. Do not repeat questions already answered. Never make up
prices, dates, offers or claims for poster text.

## 2. Write the brief

Save `brief.json`. Only `name` and `colors` are required. Paths are relative to the brief.

```json
{
  "name": "Acme", "kind": "product", "mode": "poster", "style": "glow",
  "colors": ["#7fa6ff", "#ff7ac8", "#ff8a1f"], "background": "light",
  "size": "4:5 poster", "font": "Poppins", "body_font": "Figtree",
  "tag": "NEW", "headline": "Ship faster\nwith Acme", "subline": "acme.example",
  "highlight": [{"text": "faster", "color": "#3d63ff"}],
  "animated": false
}
```

Other keys: `font_file`, `text_color`, `logo`, `image`, `loop`, `movement`, `softness` (0-100),
`grain` (0-60), `spread` (40-180), `angle` (0-360).

For glow and mesh a background color is added in front of `colors`. For linear, radial and
conic the colors are used as given, unless `background` is set.

## 3. Build

```bash
python3 scripts/make.py brief.json --out out --export
```

Writes `<name>-studio.html` (editor, pre-filled), `<name>.css` (background only), `<name>.png`,
and `<name>.mp4` or `.webm` when animated. Export needs `pip install playwright` and
`playwright install chromium`. Without them, drop `--export` and give the user the editor, where
they press Download PNG, Download video or Copy CSS.

If you cannot run code at all, give the user `assets/studio.html` with the settings to enter.

## 4. Check, then deliver

Open the PNG and look: text readable on the colors behind it, nothing overlapping or cut off,
logo clear. Fix the brief and rebuild if not. Fonts come from Google Fonts, so heed any
"did not load" warning and tell the user.

Deliver the files, and say they can open the editor to drag, recolor, undo and re-export.

## Editing an existing logo

- Raster logo (PNG, JPG): place it on a gradient with `"mode": "logo"` and `"logo": "path"`.
  The shapes and colors inside the file stay as they are.
- SVG logo: to put a gradient inside the logo's shapes, edit a copy of the SVG. Add a
  `<linearGradient>` in `<defs>` with the brand colors and set `fill="url(#id)"` on the shapes.
  Keep the original file.
- Only edit logos the user owns or has permission to use.

## What makes it look good

A near-white or near-black background, 2 to 4 neighbouring hues (opposite hues turn grey where
they meet), large soft areas partly off the canvas, and 10 to 25% grain.
