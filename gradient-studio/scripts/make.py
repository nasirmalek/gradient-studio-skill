#!/usr/bin/env python3
"""Turn a brand brief (JSON) into a pre-filled gradient editor, and optionally PNG, CSS and video.

  python3 make.py brief.json --out out            # editor only, standard library
  python3 make.py brief.json --out out --export   # also files, needs Playwright + Chromium
"""
import argparse, base64, colorsys, hashlib, json, mimetypes, re, sys, urllib.parse
from pathlib import Path

STUDIO = Path(__file__).resolve().parent.parent / "assets" / "studio.html"
STYLES = ("glow", "mesh", "linear", "radial", "conic")
MODES = ("background", "poster", "logo")
SIZES = {"16:9 wallpaper": (1920, 1080), "1:1 post": (1080, 1080), "4:5 poster": (1080, 1350),
         "9:16 story": (1080, 1920), "3:1 banner": (1500, 500), "1:1 logo": (1024, 1024)}
BUILTIN_FONTS = ["Bricolage Grotesque", "Figtree", "Playfair Display", "Space Grotesk", "Bebas Neue", "Pacifico"]
KNOWN = {"name", "kind", "mode", "style", "colors", "background", "animated", "loop", "movement", "softness",
         "grain", "spread", "angle", "size", "font", "font_file", "body_font", "text_color", "tag", "headline",
         "subline", "highlight", "logo", "image"}


def fail(msg):
    sys.exit(f"brief error: {msg}")


def color(value):
    v = str(value).strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", v):
        fail(f"{value!r} is not a hex color")
    return "#" + v.lower()


def tint(base, lightness):
    """A near-white or near-black background carrying a little of the brand hue."""
    r, g, b = (int(base[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, _, s = colorsys.rgb_to_hls(r, g, b)
    rgb = colorsys.hls_to_rgb(h, lightness, min(s, 0.25))
    return "#" + "".join(f"{round(c * 255):02x}" for c in rgb)


def data_url(path, root):
    file = Path(path).expanduser()
    if not file.is_absolute():
        file = root / file
    if not file.is_file():
        fail(f"file not found: {path}")
    kind = {".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf",
            ".svg": "image/svg+xml", ".webp": "image/webp"}.get(file.suffix.lower()) or mimetypes.guess_type(file.name)[0]
    return f"data:{kind or 'application/octet-stream'};base64,{base64.b64encode(file.read_bytes()).decode()}"


def utf16(text):
    return len(text.encode("utf-16-le")) // 2


def build(brief, root):
    unknown = set(brief) - KNOWN
    if unknown:
        fail(f"unknown keys: {', '.join(sorted(unknown))}")
    name = str(brief.get("name", "")).strip() or fail("'name' is required")
    mode = brief.get("mode", "background")
    style = brief.get("style", "glow")
    if mode not in MODES:
        fail(f"mode must be one of {MODES}")
    if style not in STYLES:
        fail(f"style must be one of {STYLES}")
    colors = [color(c) for c in brief.get("colors", [])] or fail("'colors' needs at least one hex value")

    background = brief.get("background")
    if background or style in ("glow", "mesh"):
        background = background or "light"
        first = {"light": lambda: tint(colors[0], 0.98), "dark": lambda: tint(colors[0], 0.08)}
        colors.insert(0, first[background]() if background in first else color(background))
    if len(colors) < 2:
        fail("this style needs at least two colors")

    size = brief.get("size") or {"background": "16:9 wallpaper", "poster": "4:5 poster", "logo": "1:1 logo"}[mode]
    if size not in SIZES:
        fail(f"size must be one of {list(SIZES)}")

    state = {"mode": style, "colors": [{"c": c} for c in colors], "size": size, "round": mode == "logo",
             "anim": bool(brief.get("animated", False)), "layers": []}
    for key, target in (("loop", "loop"), ("movement", "amount"), ("softness", "soft"),
                        ("grain", "grain"), ("spread", "spread"), ("angle", "angle")):
        if key in brief:
            state[target] = brief[key]

    font = brief.get("font") or BUILTIN_FONTS[0]
    body = brief.get("body_font") or font
    head, fonts = [], []
    for family, is_main in ((font, True), (body, False)):
        if family in fonts:
            continue
        fonts.append(family)
        if is_main and brief.get("font_file"):
            head.append(f'<style>@font-face{{font-family:"{family}";src:url({data_url(brief["font_file"], root)})}}</style>')
        elif family not in BUILTIN_FONTS:
            if not re.fullmatch(r"[A-Za-z0-9 ]+", family):
                fail(f"font name {family!r} may only hold letters, digits and spaces")
            q = urllib.parse.quote_plus(family)
            # two links: the weighted request fails for single-weight families, the plain one still loads
            for spec in (q, q + ":wght@400;700;800"):
                head.append(f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={spec}&display=swap">')

    images, layers = {}, state["layers"]
    text_color = color(brief["text_color"]) if brief.get("text_color") else None

    def text(value, y, size_, family, weight):
        layers.append({"id": f"t{len(layers)}", "type": "text", "text": value, "x": 0.5, "y": y, "size": size_,
                       "font": family, "weight": weight, "color": text_color, "align": "center", "rot": 0, "op": 100})

    def image(path, y, fit, fill=False):
        key = f"img{len(images)}"
        images[key] = data_url(path, root)
        layer = {"id": key, "type": "image", "img": key, "name": Path(path).name, "x": 0.5, "y": y,
                 "size": 1, "radius": 0, "rot": 0, "op": 100}
        if not fill:
            layer["fit"] = fit
        layers.append(layer)

    if brief.get("image"):
        image(brief["image"], 0.5, 0.6)
    if mode == "logo":
        if brief.get("logo"):
            image(brief["logo"], 0.5, 0.62)
        else:
            text(name[0].upper(), 0.5, 0.55, font, 800)
    elif mode == "poster":
        if brief.get("logo"):
            image(brief["logo"], 0.13, 0.18)
        text(brief.get("tag", name), 0.25 if brief.get("logo") else 0.13, 0.034, body, 700)
        text(brief.get("headline", name), 0.48, 0.12, font, 800)
        if brief.get("subline"):
            text(brief["subline"], 0.84, 0.038, body, 400)

    for mark in brief.get("highlight", []):
        hit = False
        for layer in layers:
            if layer["type"] != "text" or mark["text"] not in layer["text"]:
                continue
            full, at = layer["text"], layer["text"].index(mark["text"])
            cc = layer.setdefault("cc", [None] * utf16(full))
            start = utf16(full[:at])
            cc[start:start + utf16(mark["text"])] = [color(mark["color"])] * utf16(mark["text"])
            hit = True
        if not hit:
            fail(f"highlight text {mark['text']!r} is not in any text layer")

    preset = {"state": state, "images": images, "fonts": fonts}
    preset["id"] = hashlib.sha1(json.dumps(preset, sort_keys=True).encode()).hexdigest()[:10]
    return preset, head


def export(page_file, preset, out, slug):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Export needs Playwright: pip install playwright && playwright install chromium")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        page.goto(page_file.resolve().as_uri())
        page.wait_for_function("window.GS_READY === true", timeout=60000)
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(1500)
        for family in preset["fonts"]:
            if not page.evaluate("f => [...document.fonts].some(x => x.family.replace(/\"/g,'') === f && x.status === 'loaded')", family):
                if any(layer["type"] == "text" for layer in preset["state"]["layers"]):
                    print(f"warning: font '{family}' did not load, a fallback was used")
        css = out / f"{slug}.css"
        css.write_text(page.input_value("#css"), encoding="utf-8")
        print(css)
        buttons = ["#png"] + (["#video"] if preset["state"]["anim"] else [])
        for button in buttons:
            with page.expect_download(timeout=120000) as info:
                page.click(button)
            ext = Path(info.value.suggested_filename).suffix
            target = out / f"{slug}{ext}"
            info.value.save_as(target)
            print(target)
        browser.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brief", type=Path)
    ap.add_argument("--out", type=Path, default=Path("gradient-out"))
    ap.add_argument("--export", action="store_true")
    args = ap.parse_args()
    brief = json.loads(args.brief.read_text(encoding="utf-8"))
    preset, head = build(brief, args.brief.resolve().parent)
    slug = re.sub(r"[^a-z0-9]+", "-", brief["name"].lower()).strip("-") or "brand"
    args.out.mkdir(parents=True, exist_ok=True)
    # "<" is escaped so brief text cannot close the script tag
    script = "<script>window.GS_PRESET=" + json.dumps(preset).replace("<", "\\u003c") + "</script>\n"
    html = STUDIO.read_text(encoding="utf-8").replace("<!doctype html>\n", "<!doctype html>\n" + "\n".join(head) + "\n" + script, 1)
    page = args.out / f"{slug}-studio.html"
    page.write_text(html, encoding="utf-8")
    print(page)
    if args.export:
        export(page, preset, args.out, slug)


if __name__ == "__main__":
    main()
