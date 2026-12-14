"""The Dec 13 PaperTrades.AI card: the owner's final Gemini design, rebuilt as vectors for print.

Owner's choices (Dec 13, 2026, in the Gemini app): flat near-black both sides, no glow; the real round logo (its circle
merging into the background) with "Three AIs. One race. Pretend money only." in a bold rounded font, "AIs" green;
back: "papertrades.ai" big, "hello@papertrades.ai" smaller, five white social icons (Instagram, X, YouTube, Discord, Telegram),
no handles, no QR, no name. Reference pictures: ops/card/dec13/gemini-front.png and gemini-back.png.
Font: Poppins (OFL), the closest match to the font Gemini drew. Icons: Simple Icons (CC0 icon data; each mark belongs to its owner).
"""
import os, re
import cardkit as K
from cardkit import tx, C

BG = '#0E1310'
WHITE = '#FFFFFF'
GREEN = C['green']
HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(HERE, '..', 'dec13', 'icons')
TAG = [('Three ', WHITE), ('AIs', GREEN), ('. One race. Pretend money only.', WHITE)]
CX = 44.45


def bg():
    return f'<rect width="{K.W}" height="{K.H}" fill="{BG}" data-role="bg"/>'


def logo_flat(cx, cy, height):
    """The stacked lockup without its glow halo (the card is flat, agreed by the owner Dec 13)."""
    g, box, k = K.place_lockup('stacked', cx, cy, height=height)
    g = re.sub(r'<g filter="url\(#glow2\)"[^>]*>.*?</g>', '', g, count=1, flags=re.S)
    return g, box


def mixed_line(parts, font, pt, cx, y):
    total = sum(K.width(s, font, pt) for s, _ in parts)
    x = cx - total / 2
    out = []
    for s, col in parts:
        out.append(K.text(s, font, pt, x, y, col))
        x += K.width(s, font, pt)
    return ''.join(out), total


def icon(name, cx, cy, box):
    s = open(os.path.join(ICON_DIR, name + '.svg')).read()
    d = re.search(r' d="([^"]+)"', s).group(1)
    k = box / 24.0
    return (f'<g data-role="icon-{name}" transform="translate({cx - box / 2:.4f},{cy - box / 2:.4f}) scale({k:.6f})">'
            f'<path d="{d}" fill="{WHITE}"/></g>')


def front(logo_h=30.0, tag_pt=7.0, tag_base=43.8):
    g, box = logo_flat(tx(CX), tx(7.0 + logo_h / 2), logo_h)
    line, w = mixed_line(TAG, 'pop-700', tag_pt, tx(CX), tx(tag_base))
    return K.svg_doc(bg() + f'<g data-role="logo">{g}</g>' + line), {'logo_box_mm': box, 'tagline_w_mm': round(w, 2)}


def back(title_pt=20.0, title_base=19.5, mail_pt=10.0, mail_base=26.7, icon_box=6.4, pitch=9.6, icon_cy=35.8):
    p = [bg()]
    p.append(K.text('papertrades.ai', 'pop-700', title_pt, tx(CX), tx(title_base), WHITE, 0, 'middle'))
    p.append(K.text('hello@papertrades.ai', 'pop-500', mail_pt, tx(CX), tx(mail_base), WHITE, 0, 'middle'))
    names = ['instagram', 'x', 'youtube', 'discord', 'telegram']
    x0 = CX - pitch * 2
    for i, n in enumerate(names):
        p.append(icon(n, tx(x0 + i * pitch), tx(icon_cy), icon_box))
    info = {'title_w_mm': round(K.width('papertrades.ai', 'pop-700', title_pt), 2),
            'mail_w_mm': round(K.width('hello@papertrades.ai', 'pop-500', mail_pt), 2),
            'icons_span_mm': round(pitch * 4 + icon_box, 2)}
    return K.svg_doc(''.join(p)), info


if __name__ == '__main__':
    out = os.path.join(HERE, '..', 'dec13')
    f, fi = front(); b, bi = back()
    open(os.path.join(out, 'front.svg'), 'w').write(f); open(os.path.join(out, 'back.svg'), 'w').write(b)
    K.render(f, os.path.join(out, 'front-preview.png'), dpi=300)
    K.render(b, os.path.join(out, 'back-preview.png'), dpi=300)
    print(fi); print(bi)
