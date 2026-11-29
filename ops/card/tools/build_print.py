"""Build every print file of the agreed card into OUT."""
import os, subprocess, sys, datetime
import pikepdf
from reportlab.pdfgen import canvas as rl_canvas
import cardkit as K
import design as D
import printpdf as P

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/card/out'
os.makedirs(OUT, exist_ok=True)
POLICY = os.environ.get('POLICY', 'C')

OVERRIDES = {
    '#14120E': P.RICH_BLACK,          # robot outlines and eyes on the front: the same rich black as the background
    '#9B927F': (44, 38, 50, 0),       # muted text: K-free build so its trap spread never lightens the black
    '#FFFFFF': (0, 0, 0, 0),          # paper white
    '#D97757': (0, 60, 66, 0),        # Claude orange, two inks (small type on black)
    '#4F8FF7': (65, 41, 0, 0),        # Gemini blue, two inks
    '#5E584C': (55, 48, 58, 0),       # the separator dots, K-free
}
UV = lambda el, ctx: (el.get('fill', '') or '').lower() in ('#3ddc84', '#b8f5d0') or (el.get('stroke', '') or '').lower() in ('#3ddc84', '#b8f5d0')


def build(variant, path):
    pal = P.Palette(variant, OVERRIDES)
    front_svg, _ = D.front()
    back_svg, info, _ = D.back(POLICY)
    soft, gmax = P.soft_layer_cmyk(front_svg)
    c = rl_canvas.Canvas(path, pagesize=(K.W * P.MM, K.H * P.MM))
    c.setTitle('PaperTrades.AI business card ([founder initials], Founder): %s' % ('press, PANTONE 2412 C + spot UV' if variant == 'press' else 'plain CMYK'))
    c.setAuthor('PaperTrades.AI'); c.setSubject('88.9 x 50.8 mm trim, 3.175 mm bleed'); c.setCreator('Claude and Gemini')
    P.draw_page(c, front_svg, pal, soft=soft)   # spot UV goes to its own file (printers ask for it separately)
    c.showPage()
    P.draw_back(c, back_svg, pal)
    c.showPage()
    c.save()
    finish_pdfx(path, variant)
    return pal.used, info, gmax


def strip_unused_font(pdf):
    """ReportLab opens every page with 'BT /F1 12 Tf 14.4 TL ET' (an unused, non-embedded Helvetica). All our text is
    outlines, so remove that preamble and the font resource: a PDF/X preflight would flag the font as not embedded."""
    for p in pdf.pages:
        cs = p.obj.Contents
        parts = list(cs) if isinstance(cs, pikepdf.Array) else [cs]
        for s in parts:
            data = s.read_bytes()
            new = data.replace(b'BT /F1 12 Tf 14.4 TL ET', b'')
            if b' Tf' in new:
                raise SystemExit('unexpected text left in the page content')
            s.write(new)
        res = p.obj.get('/Resources')
        if res is not None and '/Font' in res:
            del res['/Font']


def finish_pdfx(path, variant):
    """PDF/X-4 structure: FOGRA39 output intent, version 1.6, Trapped key, XMP identification; no unused fonts."""
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        strip_unused_font(pdf)
        icc = pikepdf.Stream(pdf, open(P.FOGRA, 'rb').read())
        icc['/N'] = 4
        oi = pikepdf.Dictionary({'/Type': pikepdf.Name('/OutputIntent'), '/S': pikepdf.Name('/GTS_PDFX'),
                                 '/OutputConditionIdentifier': 'FOGRA39', '/RegistryName': 'http://www.color.org',
                                 '/Info': 'Coated FOGRA39 (ISO 12647-2:2004)', '/DestOutputProfile': icc})
        pdf.Root['/OutputIntents'] = pikepdf.Array([oi])
        pdf.docinfo['/GTS_PDFXVersion'] = 'PDF/X-4'
        pdf.docinfo['/Trapped'] = pikepdf.Name('/False')
        with pdf.open_metadata() as meta:
            meta['pdfxid:GTS_PDFXVersion'] = 'PDF/X-4'
            meta['dc:title'] = str(pdf.docinfo.get('/Title', 'PaperTrades.AI business card'))
            meta['xmp:CreateDate'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        pdf.save(path, min_version='1.6')


def uv_mask(path):
    front_svg, _ = D.front()
    P.uv_mask_pdf(path, front_svg, ['#3DDC84', '#B8F5D0'], 'PaperTrades.AI card, front: spot UV mask (black = gloss)')
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        strip_unused_font(pdf)
        pdf.save(path)


if __name__ == '__main__':
    used, info, gmax = build('press', f'{OUT}/PaperTrades-card-press.pdf')
    print('press colours:', used)
    print('QR', info, '| glow max', round(gmax, 3))
    used, info, gmax = build('cmyk', f'{OUT}/PaperTrades-card-plain-CMYK.pdf')
    print('plain colours:', used)
    uv_mask(f'{OUT}/PaperTrades-card-front-spot-UV-mask.pdf')
    print('done')
