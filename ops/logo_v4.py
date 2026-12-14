"""Logo v4 (Dec 13, 2026): the emblem redrawn after the owner's Gemini (Nano Banana 3) picture, ops/logo/gemini-dec13-emblem.png.
Changes from v3: the three robots in a tight row (faces 12 units apart instead of 46), solid black eyes (no highlight), a thicker
rising line with a much bigger arrowhead, no glow, flat #0E1310 background (the look the owner chose for the card, Dec 13).
Measured from the Gemini picture (1024 px): faces 164 wide, pitch 176, line 37 thick, head about 125 x 130, tip at (812, 257).

  python3 ops/logo_v4.py ops/logo   -> v4-mark, v4-mark-transparent, v4-stacked, v4-round, v4-wide (SVG); PNGs via logo_render.js
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logo import INK, CREAM, BALL, AIC, GREEN, WORD, text_path

FLAT = '#0e1310'
LINE4 = [(192, 664), (410, 442), (510, 530), (752, 300)]   # the rising line; the head grows out of its last point
R_S, R_GAP, R_Y = 0.863, 176, 687                            # robot scale, pitch and face-middle y (Gemini picture)


def robot4(x, y, col, s=1.0):
    """The site's robot with solid eyes (owner, Dec 13: 'solid black dots with no white highlight')."""
    sw = lambda v: f'{v * s:.2f}'
    return (f'<g>'
            f'<line x1="{x}" y1="{y - 118 * s}" x2="{x}" y2="{y - 162 * s}" stroke="{CREAM}" stroke-width="{sw(10)}" stroke-linecap="round"/>'
            f'<circle cx="{x}" cy="{y - 178 * s}" r="{sw(22)}" fill="{BALL}" stroke="{INK}" stroke-width="{sw(7)}"/>'
            f'<rect x="{x - 95 * s}" y="{y - 120 * s}" width="{190 * s}" height="{200 * s}" rx="{46 * s}" fill="{col}" stroke="{INK}" stroke-width="{sw(11)}"/>'
            + ''.join(f'<circle cx="{x + ex * s}" cy="{y - 40 * s}" r="{sw(20)}" fill="{INK}"/>' for ex in (-38, 38))
            + f'<polyline points="{x - 35 * s},{y + 25 * s} {x},{y + 45 * s} {x + 35 * s},{y + 25 * s}" fill="none" stroke="{INK}" stroke-width="{sw(10)}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'</g>')


def robots4(y=R_Y, s=R_S, gap=R_GAP):
    return ''.join(robot4(512 + (i - 1) * gap, y, AIC[k], s) for i, k in enumerate(('claude', 'gemini', 'chatgpt')))


def arrow4(pts=LINE4, w=37, col=GREEN, head_len=2.9, head_half=1.75):
    """Thick rounded line; a big swept arrowhead whose notch sits on the line's last point."""
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1); ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
    tip = (x2 + ux * head_len * w, y2 + uy * head_len * w)
    w1 = (x2 - ux * 0.45 * w + px * head_half * w, y2 - uy * 0.45 * w + py * head_half * w)
    w2 = (x2 - ux * 0.45 * w - px * head_half * w, y2 - uy * 0.45 * w - py * head_half * w)
    p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    head = ' '.join(f'{x:.1f},{y:.1f}' for x, y in (tip, w1, (x2, y2), w2))
    return (f'<polyline points="{p}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polygon points="{head}" fill="{col}" stroke="{col}" stroke-width="{w * 0.3:.1f}" stroke-linejoin="round"/>')


def emblem():
    """The emblem in the Gemini picture's own 1024 frame: line first (behind), then the robots."""
    return arrow4() + robots4()


def doc(body, w=1024, h=1024, bg=FLAT):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            + (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else '') + body + '</svg>')


def mark(bg=FLAT):
    """Emblem alone, centred and large (favicon, app icon, small circles)."""
    return doc(f'<g transform="translate(512,512) scale(1.45) translate(-497,-514)">{emblem()}</g>', bg=bg)


def stacked():
    """Emblem with PAPERTRADES.AI under it, square (the profile picture, the card, the site)."""
    words, wd = text_path('', 512, 868, 64, parts=WORD)
    return doc(f'<g transform="translate(512,405) scale(1.2) translate(-497,-514)">{emblem()}</g>' + words)


POPPINS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Poppins-Bold.ttf')


def stacked_b():
    """Variant B (the owner's second Gemini picture, Dec 13): the name in Poppins Bold, white with '.AI' green, no letter
    spacing, close under the robots. Lettering 1.1x the robots' row width, like the picture."""
    import logo
    old = logo.FONT; logo.FONT = POPPINS
    try:
        words, wd = text_path('', 512, 790, 88, tracking=0.0, parts=[('PAPERTRADES', '#FFFFFF'), ('.AI', GREEN)])
    finally:
        logo.FONT = old
    return doc(f'<g transform="translate(512,380) scale(1.05) translate(-497,-514)">{emblem()}</g>' + words)


def _poppins_words(x, y, size, anchor='middle'):
    import logo
    old = logo.FONT; logo.FONT = POPPINS
    try:
        return text_path('', x, y, size, tracking=0.0, anchor=anchor, parts=[('PAPERTRADES', '#FFFFFF'), ('.AI', GREEN)])
    finally:
        logo.FONT = old


def round_b():
    """Profile picture (B): emblem and name well inside the circle the social sites cut out."""
    words, wd = _poppins_words(512, 760, 66)
    return doc(f'<g transform="translate(512,430) scale(.78) translate(-497,-514)">{emblem()}</g>' + words)


def maskable_b():
    """Android maskable icon: everything inside the central 80 % safe zone."""
    words, wd = _poppins_words(512, 700, 58)
    return doc(f'<g transform="translate(512,440) scale(.68) translate(-497,-514)">{emblem()}</g>' + words)


def favicon_b():
    """Tiny sizes (16 to 48 px): the emblem alone, filling the square."""
    return doc(f'<g transform="translate(512,512) scale(1.5) translate(-497,-514)">{emblem()}</g>')


def wide_b():
    words, wd = _poppins_words(0, 0, 150, anchor='start')
    W = int(1024 * 0.9 + 40 + wd + 80)
    return doc(f'<g transform="translate(20,40) scale(.9)">{emblem()}</g><g transform="translate({int(1024 * .9 + 40)},560)">{words}</g>', W, 1000)


def round_():
    """Profile-picture version: everything well inside the circle the social sites cut out."""
    words, wd = text_path('', 512, 790, 50, parts=WORD)
    return doc(f'<g transform="translate(512,420) scale(.9) translate(-497,-514)">{emblem()}</g>' + words)


def wide():
    words, wd = text_path('', 0, 0, 120, anchor='start', parts=WORD)
    W = int(1024 * 0.9 + 60 + wd + 80)
    return doc(f'<g transform="translate(20,40) scale(.9)">{emblem()}</g><g transform="translate({int(1024 * .9 + 60)},560)">{words}</g>', W, 1000)


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'ops/logo'
    for n, s in (('mark', mark()), ('mark-transparent', mark(bg=None)), ('stacked', stacked()), ('stacked-b', stacked_b()), ('round', round_()), ('round-b', round_b()), ('maskable-b', maskable_b()), ('favicon-b', favicon_b()), ('wide-b', wide_b()), ('wide', wide())):
        open(os.path.join(out, f'v4-{n}.svg'), 'w').write(s); print(os.path.join(out, f'v4-{n}.svg'))
