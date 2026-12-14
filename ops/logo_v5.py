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


# ---------------------------------------------------------------- the site: header lockup and the opening animation (Dec 13)
def wide_transparent():
    """The wide lockup with no background and a tight viewBox: the site's header on desktop and phone (crisp at any size).
    The name's cap height is about 55 % of the emblem's height, 60 units after it, both centred on one line."""
    ex0, ey0, ex1, ey1 = 182 * .9 + 20, 257 * .9 + 40, 812 * .9 + 20, 771 * .9 + 40     # emblem ink box at scale .9, moved (20, 40)
    size = 0.55 * (ey1 - ey0) / 0.70                                                     # Poppins cap height is about 0.70 em
    w, wd = words(0, 0, size, 'start')
    x0 = ex1 + 60; base = (ey0 + ey1) / 2 + 0.35 * size
    body = f'<g transform="translate(20,40) scale(.9)">{V.emblem()}</g><g transform="translate({x0:.1f},{base:.1f})">{w}</g>'
    vb = (ex0 - 6, ey0 - 6, x0 + wd - ex0 + 12, ey1 - ey0 + 12)
    return recolour(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.0f} {vb[1]:.0f} {vb[2]:.0f} {vb[3]:.0f}" '
                    f'width="{vb[2]:.0f}" height="{vb[3]:.0f}" role="img" aria-label="PaperTrades.AI">{body}</svg>')


def splash_svg():
    """The opening animation's artwork: the stacked logo with every moving part named (CSS in build_site.SPLASH animates it)."""
    import math
    pts = V.LINE4
    length = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    line_head = V.arrow4()
    line, head = line_head.split('<polygon')
    line = line.replace('<polyline', f'<polyline class="sp-line" pathLength="{length:.0f}" style="stroke-dasharray:{length:.0f};stroke-dashoffset:{length:.0f}"', 1)
    head = '<polygon class="sp-head"' + head
    robots = ''.join(f'<g class="sp-r sp-r{i + 1}">{V.robot4(512 + (i - 1) * V.R_GAP, V.R_Y, V.AIC[k], V.R_S)}</g>'
                     for i, k in enumerate(('claude', 'gemini', 'chatgpt')))
    s = 1.05; row = (2 * 176 + 190 * 0.863) * s
    w, _ = words(512, 815, size_for(1.4 * row))
    letters = w.split('<path ')
    w = letters[0] + ''.join(f'<g class="sp-ch" style="animation-delay:{1.05 + i * .035:.3f}s"><path ' + p + '</g>' for i, p in enumerate(letters[1:]))
    body = (f'<g transform="translate(512,380) scale({s}) translate(-497,-514)">{line}{head}{robots}</g><g class="sp-word">{w}</g>')
    return recolour(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="150 180 724 680" width="724" height="680" aria-hidden="true">{body}</svg>')


if __name__ == '__main__' and len(sys.argv) > 1:
    open('brand/logo-wide.svg', 'w').write(wide_transparent())
    open('ops/src/splash-logo.svg', 'w').write(splash_svg())
    print('brand/logo-wide.svg', 'ops/src/splash-logo.svg')
