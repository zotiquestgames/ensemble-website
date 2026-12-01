"""Build Ensemble logo, favicon and the Tuned for Ensemble stamp as outlined SVG.

Usage: python3 make.py <fonts_dir> <out_dir>
Text is converted to paths, so the SVGs need no font at view time.
"""
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

INK = "#0d0805"
PAPER = "#f9f5eb"
BLUE = "#359bd9"   # Ensemble chance-500 (favicon bar)
RED = "#ff4955"    # the 4E of the Loner logo; Ensemble uses it for 2E

BRUSH = TTFont(os.path.join(FONTS, "TAKOTA-7LRL.OTF"))
CAPS = TTFont(os.path.join(FONTS, "OSWALD-BOLD.TTF"))


def run(font, text, tracking=0):
    """Return (path_d, xmin, ymin, xmax, ymax) in font units, y down."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    pen = SVGPathPen(gs)
    bpen = BoundsPen(gs)
    x = 0
    for ch in text:
        name = cmap[ord(ch)]
        t = (1, 0, 0, -1, x, 0)
        gs[name].draw(TransformPen(pen, t))
        gs[name].draw(TransformPen(bpen, t))
        x += gs[name].width + tracking
    return pen.getCommands(), bpen.bounds


def placed(d, bounds, target_w=None, scale=None, x=0, y=0, fill=INK):
    xmin, ymin, xmax, ymax = bounds
    s = scale if scale is not None else target_w / (xmax - xmin)
    tx, ty = x - xmin * s, y - ymin * s
    g = f'<path fill="{fill}" transform="matrix({s:.5f} 0 0 {s:.5f} {tx:.2f} {ty:.2f})" d="{d}"/>'
    return g, (xmax - xmin) * s, (ymax - ymin) * s


def svg(w, h, body, label, bg=None):
    rect = f'<rect width="{w:.0f}" height="{h:.0f}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" '
            f'width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{label}">{rect}{body}</svg>\n')


def edition(word_x, word_y, ww, wh, fill):
    """2E as in LONER 4E: top on the word's top, half its height, touching the last letter."""
    d, b = run(BRUSH, "2E")
    s = wh * 0.5 / (b[3] - b[1])
    gap = -ww * 0.012
    g, sw, _ = placed(d, b, scale=s, x=word_x + ww + gap, y=word_y - wh * 0.02, fill=fill)
    return g, sw + gap


def logo(main, accent):
    """ENSEMBLE in Takota with 2E aligned to its top, like LONER 4E."""
    pad = 20
    d, b = run(BRUSH, "ENSEMBLE")
    word, ww, wh = placed(d, b, target_w=1000, x=pad, y=pad, fill=main)
    sup, extra = edition(pad, pad, ww, wh, accent)
    return svg(pad * 2 + ww + extra, pad * 2 + wh, word + sup, "Ensemble 2e")


def stamp(main):
    """TUNED FOR in Oswald Bold over ENSEMBLE in Takota, same width."""
    pad = 20
    width = 1000
    d2, b2 = run(BRUSH, "ENSEMBLE")
    brush_h = (b2[3] - b2[1]) * width / (b2[2] - b2[0])
    # Caps at about 45 percent of the brush height, centred, as in the GTL stamp.
    d1, b1 = run(CAPS, "TUNED FOR", tracking=30)
    s1 = brush_h * 0.45 / (b1[3] - b1[1])
    tw = (b1[2] - b1[0]) * s1
    top, _, th = placed(d1, b1, scale=s1, x=pad + (width - tw) / 2, y=pad, fill=main)
    word, ww, wh = placed(d2, b2, target_w=width, x=pad, y=pad + th + 24, fill=main)
    return svg(width + pad * 2, pad * 2 + th + 24 + wh, top + word, "Tuned for Ensemble")


def built_on(main, accent):
    """BUILT ON in Oswald Bold over the ENSEMBLE 2E logo, like Built on Loner 4E.

    BUILT ON spans the whole logo, edition included.
    """
    pad = 20
    d2, b2 = run(BRUSH, "ENSEMBLE")
    ww = 1000
    wh = (b2[3] - b2[1]) * ww / (b2[2] - b2[0])
    _, extra = edition(0, 0, ww, wh, accent)
    full = ww + extra
    d1, b1 = run(CAPS, "BUILT ON", tracking=20)
    top, _, th = placed(d1, b1, target_w=full, x=pad, y=pad, fill=main)
    y = pad + th + 40
    word, _, _ = placed(d2, b2, target_w=ww, x=pad, y=y, fill=main)
    sup, _ = edition(pad, y, ww, wh, accent)
    return svg(pad * 2 + full, y + wh + pad, top + word + sup, "Built on Ensemble 2e")


def favicon():
    d, b = run(BRUSH, "E")
    xmin, ymin, xmax, ymax = b
    s = 40 / (ymax - ymin)
    gw = (xmax - xmin) * s
    letter, _, _ = placed(d, b, scale=s, x=(64 - gw) / 2, y=8, fill=PAPER)
    body = (f'<rect width="64" height="64" rx="10" fill="{INK}"/>{letter}'
            f'<rect x="12" y="52" width="40" height="4" rx="2" fill="{BLUE}"/>')
    return svg(64, 64, body, "Ensemble")


files = {
    "ensemble-logo.svg": logo(INK, RED),
    "ensemble-logo-neg.svg": logo(PAPER, RED),
    "tuned-for-ensemble-stamp.svg": stamp(INK),
    "tuned-for-ensemble-stamp-neg.svg": stamp("#ffffff"),
    "built-on-ensemble-stamp.svg": built_on(INK, RED),
    "built-on-ensemble-stamp-neg.svg": built_on("#ffffff", RED),
    "favicon.svg": favicon(),
}
for name, text in files.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(text)
    print(name)
