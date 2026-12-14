"""Logo v5 (the owner's final pick, Dec 13, 2026, 9:58 p.m. PT): ops/logo/gemini-dec13-final.png rebuilt as vectors.
Same emblem as v4 (tight robot row, solid eyes, big arrowhead), on PURE BLACK, with the picture's own colours (measured):
red robot #E9483B (was Claude orange), blue #3B80F3, white #FFFFFF, green #32D04C, antenna balls #FDC74E, no visible outlines.
The name in Poppins Bold, white with ".AI" green, about 1.4x the robots' row width, close under them.

  python3 ops/logo_v5.py ops/logo  -> v5-stacked, v5-round, v5-maskable, v5-favicon, v5-mark-transparent, v5-wide (SVG)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import logo_v4 as V

BLACK = '#000000'
GREEN5 = '#32d04c'
SWAP = {'#d97757': '#e9483b', '#4f8ff7': '#3b80f3', '#f2f2f2': '#ffffff', '#3ddc84': GREEN5, '#ffcb66': '#fdc74e',
        '#14120e': '#000000', '#f2e9d8': '#ffffff', '#0e1310': BLACK}


def recolour(svg):
    for a, b in SWAP.items():
        svg = svg.replace(a, b).replace(a.upper(), b)
    return svg


def words(x, y, size, anchor='middle'):
    return V._poppins_words(x, y, size, anchor)


def size_for(width_units):
    """Poppins Bold size whose PAPERTRADES.AI is width_units wide."""
    _, w = words(0, 0, 100, 'start')
    return 100.0 * width_units / w


def stacked():
    s = 1.05; row = (3 * 190 + 2 * (176 - 190 * 0.863 / 0.863)) * 0.863 * s   # the robots' row width at this scale
    row = (2 * 176 + 190 * 0.863) * s
    size = size_for(1.4 * row)
    w, _ = words(512, 815, size)
    return recolour(V.doc(f'<g transform="translate(512,380) scale({s}) translate(-497,-514)">{V.emblem()}</g>' + w, bg=BLACK))


def round_():
    s = .78; row = (2 * 176 + 190 * 0.863) * s
    w, _ = words(512, 772, size_for(1.3 * row))
    return recolour(V.doc(f'<g transform="translate(512,432) scale({s}) translate(-497,-514)">{V.emblem()}</g>' + w, bg=BLACK))


def maskable():
    s = .66; row = (2 * 176 + 190 * 0.863) * s
    w, _ = words(512, 712, size_for(1.3 * row))
    return recolour(V.doc(f'<g transform="translate(512,442) scale({s}) translate(-497,-514)">{V.emblem()}</g>' + w, bg=BLACK))


def favicon():
    return recolour(V.doc(f'<g transform="translate(512,512) scale(1.5) translate(-497,-514)">{V.emblem()}</g>', bg=BLACK))


def mark_transparent():
    return recolour(V.doc(f'<g transform="translate(512,512) scale(1.45) translate(-497,-514)">{V.emblem()}</g>', bg=None))


def wide():
    w, wd = words(0, 0, 150, 'start')
    W = int(1024 * 0.9 + 40 + wd + 80)
    return recolour(V.doc(f'<g transform="translate(20,40) scale(.9)">{V.emblem()}</g><g transform="translate({int(1024 * .9 + 40)},560)">{w}</g>', W, 1000, bg=BLACK))


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'ops/logo'
    for n, s in (('stacked', stacked()), ('round', round_()), ('maskable', maskable()), ('favicon', favicon()), ('mark-transparent', mark_transparent()), ('wide', wide())):
        open(os.path.join(out, f'v5-{n}.svg'), 'w').write(s); print(os.path.join(out, f'v5-{n}.svg'))
