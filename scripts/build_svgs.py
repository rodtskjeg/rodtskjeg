#!/usr/bin/env python3
"""Build the profile's SVGs in a light, slightly pixelated green style.

All colours live in PALETTE, so the whole profile can be re-tinted here.
Run from the repo root:  python3 scripts/build_svgs.py
"""
import hashlib
import struct
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

PALETTE = {
    "card": "#f4f8f4",
    "border": "#d6e4d8",
    "ink": "#1c2b20",
    "muted": "#5b7062",
    "accent": "#1f7a3a",
    "rule": "#a9c9b1",
    "heading": "#3fa863",  # readable on GitHub light and dark
    # light -> dark, used for the green-tinted avatar
    "avatar": ["#0f2a18", "#1f4d2c", "#2f7a45", "#5fae74", "#a6d8b0", "#e3f4e6"],
}

# Identicon tints per project: (tile background, light pixel, dark pixel)
TINTS = {
    "mint": ("#dff3e4", "#5cc47f", "#1f7a3a"),
    "emerald": ("#d9f2ea", "#2fbf90", "#0b6b50"),
    "sage": ("#e9f0e4", "#9bb88a", "#4d6b40"),
    "forest": ("#e2ece5", "#4f9468", "#1b4a2d"),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# ---------------------------------------------------------------- 5x7 font
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "10001", "11001", "10101", "10011", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10011", "10101", "10101", "10101", "11001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ">": ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "/": ["00001", "00001", "00010", "00100", "01000", "10000", "10000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "*": ["00100", "10101", "01110", "11111", "01110", "10101", "00100"],
    " ": ["00000"] * 7,
}


def pixel_text(text, x, y, scale, fill, cls=""):
    """Render text with the bitmap font. Returns (svg, width)."""
    rects = []
    cx = x
    for ch in text.upper():
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            c = 0
            while c < 5:
                if row[c] == "1":
                    start = c
                    while c < 5 and row[c] == "1":
                        c += 1
                    rects.append(
                        f'<rect x="{cx + start * scale}" y="{y + r * scale}" '
                        f'width="{(c - start) * scale}" height="{scale}"/>'
                    )
                else:
                    c += 1
        cx += 6 * scale
    attr = f' class="{cls}"' if cls else ""
    return f'<g fill="{fill}"{attr}>{"".join(rects)}</g>', cx - x - scale


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def svg(w, h, label, body, extra_style=""):
    style = (
        "<style>.blink{animation:blink 1s steps(1) infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
        f"{extra_style}</style>"
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n'
        f"  <title>{escape(label)}</title>\n  <defs>{style}</defs>\n{body}\n</svg>\n"
    )


def card(w, h, x=1, y=1, r=14):
    p = PALETTE
    return (
        f'<rect x="{x}" y="{y}" width="{w - 2 * x}" height="{h - 2 * y}" rx="{r}" '
        f'fill="{p["card"]}" stroke="{p["border"]}" stroke-width="1.5"/>'
    )


def wrap(text, limit):
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + (1 if line else 0) > limit:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}" if line else w
    if line:
        lines.append(line)
    return lines


# ---------------------------------------------------------------- avatar
def load_bmp(path):
    data = path.read_bytes()
    offset = struct.unpack("<I", data[10:14])[0]
    w, h = struct.unpack("<ii", data[18:26])
    bpp = struct.unpack("<H", data[28:30])[0]
    assert bpp == 24, "expected a 24-bit BMP"
    row_size = (w * 3 + 3) // 4 * 4
    top_down = h < 0
    h = abs(h)
    pixels = []
    for row in range(h):
        src = row if top_down else h - 1 - row
        base = offset + src * row_size
        line = []
        for col in range(w):
            b, g, r = data[base + col * 3: base + col * 3 + 3]
            line.append((r, g, b))
        pixels.append(line)
    return pixels


def avatar(x, y, size):
    """Green-tinted pixel avatar, framed like a sprite."""
    p = PALETTE
    src = ASSETS / "avatar-32.bmp"
    out = []
    frame = 4
    out.append(f'<rect x="{x - frame - 2}" y="{y - frame - 2}" width="{size + 2 * frame + 4}" '
               f'height="{size + 2 * frame + 4}" fill="{p["accent"]}"/>')
    out.append(f'<rect x="{x - frame}" y="{y - frame}" width="{size + 2 * frame}" '
               f'height="{size + 2 * frame}" fill="{p["card"]}"/>')
    if not src.exists():
        return "".join(out) + identicon("rodtskjeg", x, y, size, "mint", radius=0)
    px = load_bmp(src)
    n = len(px)
    cell = size / n
    shades = p["avatar"]
    for r, row in enumerate(px):
        for c, (R, G, B) in enumerate(row):
            lum = (0.299 * R + 0.587 * G + 0.114 * B) / 255
            colour = shades[min(len(shades) - 1, int(lum * len(shades)))]
            out.append(f'<rect x="{x + c * cell:.2f}" y="{y + r * cell:.2f}" '
                       f'width="{cell + 0.3:.2f}" height="{cell + 0.3:.2f}" fill="{colour}"/>')
    return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'


# ---------------------------------------------------------------- identicon
def identicon(name, x, y, size, tint, radius=12, grid=8):
    bg, light, dark = TINTS[tint]
    digest = hashlib.sha256(name.encode()).digest()
    half = grid // 2
    pad = size * 0.1
    cell = (size - 2 * pad) / grid
    out = [f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>']
    for r in range(grid):
        for c in range(half):
            v = digest[(r * half + c) % len(digest)]
            if v % 3 == 0:
                continue
            colour = dark if v % 3 == 1 else light
            for cc in (c, grid - 1 - c):
                out.append(f'<rect x="{x + pad + cc * cell:.1f}" y="{y + pad + r * cell:.1f}" '
                           f'width="{cell:.1f}" height="{cell:.1f}" fill="{colour}"/>')
    return f'<g shape-rendering="crispEdges">{"".join(out)}</g>'


# ---------------------------------------------------------------- pieces
def header():
    p = PALETTE
    w, h = 900, 250
    label_svg, _ = pixel_text("> ABOUT", 44, 40, 3, p["accent"])
    meta = "Hannover  ·  Eventings  ·  Flutter  ·  Dart  ·  Firebase"
    body = [
        card(w, h),
        label_svg,
        f'<text x="44" y="112" font-family="{SANS}" font-size="38" font-weight="800" '
        f'fill="{p["ink"]}" letter-spacing="-0.5">Nikita Hazukin</text>',
        f'<text x="44" y="150" font-family="{SANS}" font-size="18" fill="{p["ink"]}">'
        "Flutter &amp; Dart developer. Building with Firebase + BLoC.</text>",
        f'<text x="44" y="204" font-family="{MONO}" font-size="14" fill="{p["muted"]}">'
        f"{escape(meta)}</text>",
        avatar(700, 45, 160),
    ]
    return svg(w, h, "Nikita Hazukin, Flutter and Dart developer", "\n".join(body))


def stats():
    p = PALETTE
    w, h = 900, 104
    tiles = [("4", "PROJECTS"), ("3", "LANGUAGES"), ("BLOC", "STATE MGMT"), ("HAN", "BASE")]
    body = [card(w, h)]
    col = (w - 2) / len(tiles)
    for i, (value, label) in enumerate(tiles):
        x = int(1 + i * col + 32)
        v, _ = pixel_text(value, x, 20, 5, p["ink"])
        l, _ = pixel_text(label, x, 68, 3, p["muted"])
        body += [v, l]
    return svg(w, h, "4 projects, 3 languages, BLoC, based in Hannover", "\n".join(body))


def section(title):
    p = PALETTE
    w, h = 900, 52
    t, tw = pixel_text(f"> {title}", 4, 12, 4, p["heading"])
    line_x = 4 + tw + 24
    body = [
        t,
        f'<line x1="{line_x}" y1="26" x2="{w - 4}" y2="26" stroke="{p["rule"]}" '
        'stroke-width="2" stroke-dasharray="6 6"/>',
    ]
    return svg(w, h, title, "\n".join(body))


def project(name, desc, lang, tint, action="> OPEN"):
    p = PALETTE
    w, h = 440, 168
    lines = wrap(desc, 34)[:3]
    if len(wrap(desc, 34)) > 3:
        lines[-1] = lines[-1].rstrip(".,") + "…"
    body = [
        card(w, h),
        identicon(name, 20, 34, 100, tint),
        f'<text x="140" y="50" font-family="{MONO}" font-size="17" font-weight="700" '
        f'fill="{p["ink"]}">{escape(name)}</text>',
    ]
    for i, line in enumerate(lines):
        body.append(f'<text x="140" y="{80 + i * 22}" font-family="{SANS}" font-size="15" '
                    f'fill="{p["muted"]}">{escape(line)}</text>')
    _, dark = TINTS[tint][0], TINTS[tint][2]
    lw = len(lang) * 8.4
    lx = w - 22 - lw
    body += [
        f'<rect x="{lx - 20:.0f}" y="141" width="10" height="10" fill="{dark}"/>',
        f'<text x="{lx:.0f}" y="151" font-family="{MONO}" font-size="14" '
        f'fill="{p["muted"]}">{escape(lang)}</text>',
    ]
    open_svg, _ = pixel_text(action, 140, 141, 2, p["accent"])
    body.append(open_svg)
    return svg(w, h, f"{name}: {desc}", "\n".join(body))


def stack_card():
    """One full-width card holding all stack chips."""
    p = PALETTE
    w, h = 900, 92
    widths = [text_width(label, 3) + 64 for label, _ in STACK]
    gap = 14
    x = (w - (sum(widths) + gap * (len(widths) - 1))) / 2
    body = [card(w, h)]
    for (label, tint), cw in zip(STACK, widths):
        _, light, dark = TINTS[tint]
        x0 = round(x)
        body += [
            f'<rect x="{x0}" y="22" width="{cw}" height="48" rx="10" fill="#ffffff" '
            f'stroke="{p["border"]}" stroke-width="1.5"/>',
            f'<g shape-rendering="crispEdges"><rect x="{x0 + 16}" y="38" width="8" height="8" fill="{dark}"/>'
            f'<rect x="{x0 + 24}" y="38" width="8" height="8" fill="{light}"/>'
            f'<rect x="{x0 + 16}" y="46" width="8" height="8" fill="{light}"/>'
            f'<rect x="{x0 + 24}" y="46" width="8" height="8" fill="{dark}"/></g>',
            pixel_text(label, x0 + 46, 36, 3, p["ink"])[0],
        ]
        x += cw + gap
    return svg(w, h, "Stack: " + ", ".join(l.title() for l, _ in STACK), "\n".join(body))


def languages_card():
    """Pixel bar of primary languages across public repos."""
    p = PALETTE
    w, h = 900, 150
    total = sum(n for _, n, _ in LANGUAGES)
    cells, cell, gap = 52, 15, 1
    bar_x = (w - cells * (cell + gap)) // 2
    body = [card(w, h), pixel_text("TOP LANGUAGES", 40, 24, 3, p["accent"])[0]]
    note = f"by public repos ({total})"
    body.append(f'<text x="{w - 40}" y="40" text-anchor="end" font-family="{MONO}" '
                f'font-size="13" fill="{p["muted"]}">{escape(note)}</text>')
    # segmented bar
    colours = []
    for _, n, colour in LANGUAGES:
        colours += [colour] * round(cells * n / total)
    colours = (colours + [LANGUAGES[-1][2]] * cells)[:cells]
    rects = "".join(
        f'<rect x="{bar_x + i * (cell + gap)}" y="62" width="{cell}" height="22" fill="{c}"/>'
        for i, c in enumerate(colours))
    body.append(f'<g shape-rendering="crispEdges">{rects}</g>')
    # legend
    x = bar_x
    for name, n, colour in LANGUAGES:
        pct = round(100 * n / total)
        label = f"{name} {pct}%"
        body += [
            f'<rect x="{x}" y="108" width="12" height="12" fill="{colour}" shape-rendering="crispEdges"/>',
            f'<text x="{x + 20}" y="119" font-family="{MONO}" font-size="15" '
            f'fill="{p["ink"]}">{escape(label)}</text>',
        ]
        x += 20 + len(label) * 9 + 40
    langs = ", ".join(f"{n} {round(100 * c / total)}%" for n, c, _ in LANGUAGES)
    return svg(w, h, f"Top languages: {langs}", "\n".join(body))


def end():
    p = PALETTE
    w, h = 900, 60
    t, tw = pixel_text("> END OF TRANSMISSION", 4, 18, 3, p["heading"])
    cursor = f'<rect class="blink" x="{4 + tw + 8}" y="{18 + 6 * 3}" width="15" height="3" fill="{p["heading"]}"/>'
    rule = (f'<line x1="4" y1="4" x2="{w - 4}" y2="4" stroke="{p["rule"]}" '
            'stroke-width="2" stroke-dasharray="6 6"/>')
    return svg(w, h, "End of transmission", "\n".join([rule, t, cursor]))


# ---------------------------------------------------------------- build
PROJECTS = [
    ("test-soc-net", "A test social network to learn how Firebase and BLoC work together.", "Dart", "mint"),
    ("my_crypto_app", "Lightweight Flutter app that shows real-time crypto prices from public APIs.", "Dart", "emerald"),
    ("soundbox-app", "A tutorial app for building a collection of sounds.", "Dart", "sage"),
    ("to-do-app-flutter", "A simple to-do app built with Flutter.", "C++", "forest"),
]

CONTACTS = [
    ("eventings.de", "Website of Eventings, the company I work for in Hannover.", "WEB", "emerald"),
    ("@rodtskjeg", "All my repositories, experiments and work in progress.", "GitHub", "mint"),
]

STACK = [("DART", "emerald"), ("FLUTTER", "mint"), ("FIREBASE", "sage"), ("GIT", "forest"), ("GITHUB", "mint")]

# Primary language of each public repo (gh repo list --visibility public). Update by hand.
LANGUAGES = [("Dart", 3, "#2f9e55"), ("Python", 1, "#9bc98a"), ("C++", 1, "#1b4a2d")]

SECTIONS = {"sec-inv": "STACK", "sec-data": "PROJECTS", "sec-map": "LANGUAGES", "sec-radio": "CONTACT"}


def main():
    (ROOT / "header.svg").write_text(header())
    (ASSETS / "stats.svg").write_text(stats())
    for fname, title in SECTIONS.items():
        (ASSETS / f"{fname}.svg").write_text(section(title))
    for name, desc, lang, tint in PROJECTS:
        (ASSETS / f"quest-{name}.svg").write_text(project(name, desc, lang, tint))
    for fname, (title, desc, tag, tint) in zip(("contact-web", "contact-github"), CONTACTS):
        (ASSETS / f"{fname}.svg").write_text(project(title, desc, tag, tint, action="> VISIT"))
    (ASSETS / "stack.svg").write_text(stack_card())
    (ASSETS / "languages.svg").write_text(languages_card())
    (ASSETS / "end.svg").write_text(end())
    print("built", len(SECTIONS) + len(PROJECTS) + len(CONTACTS) + 5, "SVGs")


if __name__ == "__main__":
    main()
