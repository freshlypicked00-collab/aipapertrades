"""Front options for the Dec 13 card (the Gemini-agreed layout, rebuilt with the real vector logo). Run from ops/card/tools."""
import os, sys
import cardkit as K
from cardkit import tx, C

TAG = 'Three AIs. One race. Paper money only.'
FLAT = '#0E1310'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dec13')
os.makedirs(OUT, exist_ok=True)

def bg(glow):
    r = f'<rect width="{K.W}" height="{K.H}" fill="{FLAT}" data-role="bg"/>'
    if glow:
        r += f'<rect width="{K.W}" height="{K.H}" fill="url(#bgfront)" data-role="bg"/>'
    return r

def front(name, kind='stacked', h=30.0, tag=True, glow=True, tag_pt=8.0, gap=5.0):
    cy = 25.4 - (K.T.cap_height_mm('sans-500', tag_pt) + gap) / 2 if tag else 25.4
    g, box, k = K.place_lockup(kind, tx(44.45), tx(cy), height=h) if kind != 'wide' else K.place_lockup(kind, tx(44.45), tx(cy), width=h)
    inner = bg(glow) + f'<g data-role="logo">{g}</g>'
    if tag:
        y = box[1] + box[3] - K.BLEED + gap + K.T.cap_height_mm('sans-500', tag_pt)
        inner += K.text(TAG, 'sans-500', tag_pt, tx(44.45), tx(y), C['green'], 0.0, 'middle')
    svg = K.svg_doc(inner)
    K.render(svg, os.path.join(OUT, name + '.png'), dpi=300)
    open(os.path.join(OUT, name + '.svg'), 'w').write(svg)
    return box

if __name__ == '__main__':
    print('A', front('A-stacked-glow-tagline', 'stacked', 30, True, True))
    print('B', front('B-stacked-flat-tagline', 'stacked', 30, True, False))
    print('C', front('C-wide-glow-tagline', 'wide', 66, True, True, 8.0, 5.5))
    print('D', front('D-stacked-glow-alone', 'stacked', 37, False, True))
