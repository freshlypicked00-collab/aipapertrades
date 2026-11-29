"""PaperTrades.AI business card: shared building blocks (sizes in mm, logo pieces, robots, QR, text, rendering).

One composition is written as SVG in millimetres (bleed box 95.25 x 57.15 mm, trim 88.9 x 50.8 mm inside it).
Previews come from rsvg-convert; the print PDF is made from the same pieces later (see printpdf.py).
"""
import os, re, subprocess, tempfile
from functools import lru_cache
import numpy as np
from PIL import Image
import textpath as T
import qr as QR

TRIM_W, TRIM_H = 88.9, 50.8          # 3.5 x 2 in
BLEED = 3.175                        # 0.125 in
W, H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED
LOGO_DIR = '/home/claude/aipapertrades/ops/logo'

C = {   # brand colours (sRGB hex)
    'bg_edge': '#0B0B0A', 'bg_mid': '#0C0F0D', 'bg_glow': '#13201A', 'panel': '#121210',
    'cream': '#F2E9D8', 'muted_dark': '#9B927F', 'ink': '#14120E', 'muted_cream': '#6B6253',
    'green': '#3DDC84', 'green_hi': '#B8F5D0', 'claude': '#D97757', 'gemini': '#4F8FF7', 'chatgpt': '#F2F2F2',
    'antenna': '#FFCB66', 'eye_hi': '#D9FBE7', 'loss': '#F0605A',
}


def tx(x):          # trim coordinate -> bleed-box coordinate
    return x + BLEED


# ---------------------------------------------------------------- logo lockups (exact brand vectors)
@lru_cache(None)
def lockup(kind):
    """Inner SVG of the brand lockup without its background, plus its ink box (logo units).
    kind: 'stacked', 'wide' or 'mark'. The glow group keeps filter="url(#glow2)" (defined in card_defs)."""
    s = open(os.path.join(LOGO_DIR, f'v3-{kind}.svg')).read()
    body = s[s.index('</defs>') + len('</defs>'):s.rindex('</svg>')]
    body = re.sub(r'<rect width="\d+" height="\d+" fill="url\(#bg2\)"/>', '', body, count=1)
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    # ink box without the glow (the glow is a soft halo, not part of the shape)
    noglow = re.sub(r'<g filter="url\(#glow2\)"[^>]*>.*?</g>', '', body, count=1, flags=re.S)
    bb = ink_box(noglow, vb)
    return body, vb, bb


def ink_box(inner, vb, scale=2.0):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" '
           f'width="{int(vb[2] * scale)}" height="{int(vb[3] * scale)}">{inner}</svg>')
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'x.svg'); o = os.path.join(d, 'x.png')
        open(p, 'w').write(svg)
        subprocess.run(['rsvg-convert', p, '-o', o], check=True)
        a = np.array(Image.open(o).convert('RGBA'))[:, :, 3]
    ys, xs = np.where(a > 8)
    return (xs.min() / scale + vb[0], ys.min() / scale + vb[1], (xs.max() + 1) / scale + vb[0], (ys.max() + 1) / scale + vb[1])


def place_lockup(kind, cx, cy, width=None, height=None):
    """SVG group drawing the lockup with its ink box centred at (cx, cy) mm (bleed-box coordinates)."""
    body, vb, (x0, y0, x1, y1) = lockup(kind)
    k = (width / (x1 - x0)) if width else (height / (y1 - y0))
    w, h = (x1 - x0) * k, (y1 - y0) * k
    ox, oy = cx - w / 2 - x0 * k, cy - h / 2 - y0 * k
    return f'<g transform="translate({ox:.4f},{oy:.4f}) scale({k:.6f})">{body}</g>', (cx - w / 2, cy - h / 2, w, h), k


# ---------------------------------------------------------------- one robot head (for small icons)
def robot(cx, cy, size, fill, outline='#14120E', antenna=True, eye_hi=True):
    """A robot head like the logo's, its face box `size` mm wide, centred at (cx, cy). Proportions from v3."""
    k = size / 205.2
    rw, rh, rx, sw = 205.2 * k, 216.0 * k, 49.68 * k, 11.88 * k
    x, y = cx - rw / 2, cy - rh / 2
    parts = []
    if antenna:
        parts.append(f'<line x1="{cx:.4f}" y1="{y + 2.16 * k:.4f}" x2="{cx:.4f}" y2="{y - 45.36 * k:.4f}" stroke="#F2E9D8" '
                     f'stroke-width="{10.8 * k:.4f}" stroke-linecap="round"/>')
        parts.append(f'<circle cx="{cx:.4f}" cy="{y - 62.64 * k:.4f}" r="{23.76 * k:.4f}" fill="#FFCB66" stroke="{outline}" '
                     f'stroke-width="{7.56 * k:.4f}"/>')
    parts.append(f'<rect x="{x:.4f}" y="{y:.4f}" width="{rw:.4f}" height="{rh:.4f}" rx="{rx:.4f}" fill="{fill}" '
                 f'stroke="{outline}" stroke-width="{sw:.4f}"/>')
    for ex in (61.56, 143.64):
        parts.append(f'<circle cx="{x + ex * k:.4f}" cy="{y + 86.4 * k:.4f}" r="{21.6 * k:.4f}" fill="{outline}"/>')
        if eye_hi:
            parts.append(f'<circle cx="{x + (ex - 1.08) * k:.4f}" cy="{y + 78.84 * k:.4f}" r="{5.94 * k:.4f}" fill="#D9FBE7"/>')
    parts.append(f'<polyline points="{x + 64.8 * k:.4f},{y + 156.6 * k:.4f} {x + 102.6 * k:.4f},{y + 178.2 * k:.4f} '
                 f'{x + 140.4 * k:.4f},{y + 156.6 * k:.4f}" fill="none" stroke="{outline}" stroke-width="{10.8 * k:.4f}" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(parts)


# ---------------------------------------------------------------- text and QR
def text(s, font, pt, x, y, fill, tracking=0.0, anchor='start', extra=''):
    return f'<path d="{T.path(s, font, pt, x, y, tracking, anchor)}" fill="{fill}"{extra}/>'


def width(s, font, pt, tracking=0.0):
    return T.width_mm(s, font, pt, tracking)


def qr_group(url, x, y, size, dark, light=None, level='M', quiet=4, quiet_in_size=False):
    """QR at (x, y) mm. size = the code itself (quiet_in_size False) or code plus quiet zone (True)."""
    m = QR.matrix(url, level)
    n = m.shape[0]
    mod = size / (n + 2 * quiet) if quiet_in_size else size / n
    ox = x + (quiet * mod if quiet_in_size else 0)
    oy = y + (quiet * mod if quiet_in_size else 0)
    bg = ''
    if light:
        q = quiet * mod
        bg = f'<rect x="{ox - q:.4f}" y="{oy - q:.4f}" width="{n * mod + 2 * q:.4f}" height="{n * mod + 2 * q:.4f}" fill="{light}"/>'
    return bg + f'<path d="{QR.svg_path(m, ox, oy, mod)}" fill="{dark}"/>', {'modules': n, 'module_mm': mod, 'version': (n - 17) // 4}


# ---------------------------------------------------------------- whole card
def card_defs():
    return ('<defs>'
            '<radialGradient id="bgfront" cx="50%" cy="46%" r="62%">'
            '<stop offset="0" stop-color="#13201A"/><stop offset=".7" stop-color="#0C0F0D"/><stop offset="1" stop-color="#0B0B0A"/>'
            '</radialGradient>'
            '<filter id="glow2" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter>'
            '</defs>')


def svg_doc(inner, show_trim=False):
    trim = ''
    if show_trim:
        trim = (f'<rect x="{BLEED}" y="{BLEED}" width="{TRIM_W}" height="{TRIM_H}" fill="none" stroke="#ff00ff" stroke-width="0.12" '
                f'stroke-dasharray="0.8 0.6"/>'
                f'<rect x="{BLEED + 3.175}" y="{BLEED + 3.175}" width="{TRIM_W - 6.35}" height="{TRIM_H - 6.35}" fill="none" '
                f'stroke="#00c8ff" stroke-width="0.1" stroke-dasharray="0.5 0.5"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.3f} {H:.3f}" width="{W:.3f}mm" height="{H:.3f}mm">'
            f'{card_defs()}{inner}{trim}</svg>')


def render(svg, png, dpi=600, crop_trim=True):
    """PNG of the card; crop_trim=True cuts the bleed off (what the person holds)."""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'c.svg'); o = os.path.join(d, 'c.png')
        open(p, 'w').write(svg)
        px_w = round(W / 25.4 * dpi)
        subprocess.run(['rsvg-convert', '-w', str(px_w), p, '-o', o], check=True)
        im = Image.open(o).convert('RGB')
    if crop_trim:
        s = im.width / W
        im = im.crop((round(BLEED * s), round(BLEED * s), round((BLEED + TRIM_W) * s), round((BLEED + TRIM_H) * s)))
    im.save(png)
    return png
