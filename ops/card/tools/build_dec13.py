"""Print files for the Dec 13 card (design_dec13.py). Run from ops/card/tools: python3 build_dec13.py [OUT]."""
import os, sys, datetime
import pikepdf
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.colors import CMYKColor
import cardkit as K
import design_dec13 as D
import printpdf as P
from build_print import strip_unused_font, finish_pdfx

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dec13', 'print')
os.makedirs(OUT, exist_ok=True)
RICH = (62, 42, 48, 100)     # rich black for #0E1310 (a touch cooler than the Nov 29 C60 M40 Y40 K100, which was for #121210)
OVERRIDES = {
    '#0E1310': RICH,
    '#14120E': RICH,                  # robot outlines and eyes: the same rich black as the background
    '#FFFFFF': (0, 0, 0, 0),          # paper white: no ink
    '#D97757': (0, 60, 66, 0),        # Claude orange, two inks (agreed Nov 29)
    '#4F8FF7': (65, 41, 0, 0),        # Gemini blue, two inks (agreed Nov 29)
}
GREENS = ['#3DDC84', '#B8F5D0']


def draw_flat(c, svg_text, pal, choke_mm=0.1, spread_mm=0.06):
    """A flat rich-black side with reversed artwork: C/M/Y choked around every shape, K100 overprinting, shapes exact,
    K-free colours spread a little under the black (the Nov 29 prepress recipe, now for every element, not only paths)."""
    P.set_boxes(c)
    W, H = K.W * P.MM, K.H * P.MM
    any_el = lambda el, ctx: el.get('data-role') != 'bg'
    k_free = lambda el, ctx: bool(el.get('fill')) and el.get('fill') != 'none' and el.get('fill', '').lower() != '#ffffff' \
        and pal.color(el.get('fill')).black == 0
    c.setFillColor(CMYKColor(RICH[0] / 100, RICH[1] / 100, RICH[2] / 100, 0)); c.rect(0, 0, W, H, fill=1, stroke=0)
    P.Drawer(c, pal, K.H, only=any_el, mask_color=CMYKColor(0, 0, 0, 0), grow_mm=choke_mm, mask_overprint=False).run(svg_text)
    c.saveState(); c.setFillOverprint(True); c.setOverprintMask(True)
    c.setFillColor(CMYKColor(0, 0, 0, RICH[3] / 100)); c.rect(0, 0, W, H, fill=1, stroke=0); c.restoreState()
    P.Drawer(c, pal, K.H, only=any_el).run(svg_text)
    P.Drawer(c, pal, K.H, only=k_free, spread_mm=spread_mm).run(svg_text)


def build(variant, path):
    pal = P.Palette(variant, OVERRIDES)
    front_svg, fi = D.front(); back_svg, bi = D.back()
    c = rl_canvas.Canvas(path, pagesize=(K.W * P.MM, K.H * P.MM))
    c.setTitle('PaperTrades.AI business card (Dec 13, 2026): ' + ('press, PANTONE 2412 C' if variant == 'press' else 'plain CMYK'))
    c.setAuthor('PaperTrades.AI'); c.setSubject('88.9 x 50.8 mm trim, 3.175 mm bleed'); c.setCreator('Claude, from the owner\'s Gemini design')
    draw_flat(c, front_svg, pal); c.showPage()
    draw_flat(c, back_svg, pal); c.showPage()
    c.save()
    finish_pdfx(path, variant)
    return pal.used, fi, bi


def uv_mask(path):
    front_svg, _ = D.front()
    P.uv_mask_pdf(path, front_svg, GREENS, 'PaperTrades.AI card (Dec 13), front: spot UV mask (black = gloss)')
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        strip_unused_font(pdf); pdf.save(path)


if __name__ == '__main__':
    used, fi, bi = build('press', f'{OUT}/PaperTrades-card-press.pdf'); print('press colours:', used); print(fi, bi)
    used, _, _ = build('cmyk', f'{OUT}/PaperTrades-card-plain-CMYK.pdf'); print('plain colours:', used)
    uv_mask(f'{OUT}/PaperTrades-card-front-spot-UV-mask.pdf')
    f, _ = D.front(); b, _ = D.back()
    K.render(f, f'{OUT}/PaperTrades-card-front.png', dpi=600); K.render(b, f'{OUT}/PaperTrades-card-back.png', dpi=600)
    print('done')
