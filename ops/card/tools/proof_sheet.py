"""Crop-mark proof: the real vector card pages (spot ink and all) placed on a larger sheet with trim marks and a slug line."""
import sys
import pikepdf
from pikepdf import Name, Dictionary, Array
import cardkit as K

MM = 72 / 25.4


def make(press_pdf, uv_pdf, out_pdf, margin=14.0):
    src = pikepdf.open(press_pdf)
    uv = pikepdf.open(uv_pdf)
    out = pikepdf.new()
    import printpdf as P
    icc = pikepdf.Stream(out, open(P.FOGRA, 'rb').read()); icc['/N'] = 4
    out.Root['/OutputIntents'] = Array([Dictionary({'/Type': Name('/OutputIntent'), '/S': Name('/GTS_PDFX'),
                                                    '/OutputConditionIdentifier': 'FOGRA39', '/RegistryName': 'http://www.color.org',
                                                    '/DestOutputProfile': icc})])
    EXTRA = 16.0   # room under the bottom marks for the labels
    pw, ph = (K.TRIM_W + 2 * margin) * MM, (K.TRIM_H + 2 * margin + EXTRA) * MM
    pages = [(src.pages[0], 'FRONT / PANTONE 2412 C + CMYK / spot UV on its own plate (next page)'),
             (uv.pages[0], 'FRONT / SPOT UV MASK (black = raised gloss) / arrow and ".AI", only where visible'),
             (src.pages[1], 'BACK / CMYK, rich black C60 M40 Y40 K100 with a 0.1 mm C/M/Y choke / QR in K100 / no UV')]
    font = out.make_indirect(Dictionary(Type=Name.Font, Subtype=Name.Type1, BaseFont=Name.Helvetica))
    for pg, label in pages:
        owner = pg.obj.objgen and pg  # keep a handle on the page's own PDF
        fx = pikepdf.Page(pg).as_form_xobject()
        doc = src if pg in list(src.pages) else uv
        fx['/BBox'] = Array([0, 0, K.W * MM, K.H * MM])   # show the bleed, not just the trim
        f = out.copy_foreign(doc.make_indirect(fx))
        ox, oy = (margin - K.BLEED) * MM, (margin - K.BLEED + EXTRA) * MM
        x0, x1 = margin * MM, (margin + K.TRIM_W) * MM
        y0, y1 = (margin + EXTRA) * MM, (margin + EXTRA + K.TRIM_H) * MM
        off, ln = (K.BLEED + 1.0) * MM, 6.0 * MM
        marks = []
        for x in (x0, x1):
            marks += [f'{x:.3f} {y0 - off:.3f} m {x:.3f} {y0 - off - ln:.3f} l S', f'{x:.3f} {y1 + off:.3f} m {x:.3f} {y1 + off + ln:.3f} l S']
        for y in (y0, y1):
            marks += [f'{x0 - off:.3f} {y:.3f} m {x0 - off - ln:.3f} {y:.3f} l S', f'{x1 + off:.3f} {y:.3f} m {x1 + off + ln:.3f} {y:.3f} l S']
        import design as D
        slug1 = f'PaperTrades.AI business card, {D.founder()} (Founder) / trim 88.9 x 50.8 mm (3.5 x 2 in) / bleed 3.175 mm'
        slug2 = '32 pt duplex, soft-touch laminate both sides, raised spot UV (front), edges painted PANTONE 2412 C, square corners'
        esc = lambda s: s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
        content = (f'q {ox:.3f} 0 0 {oy:.3f} 0 0 cm Q '
                   f'q 1 0 0 1 {ox:.3f} {oy:.3f} cm /Card Do Q '
                   f'q 1 1 1 1 K 0.25 w {" ".join(marks)} Q '
                   f'q 0 0 0 1 k BT /F1 5.5 Tf {margin * MM:.3f} {9.0 * MM:.3f} Td ({esc(label)}) Tj ET '
                   f'BT /F1 4.5 Tf {margin * MM:.3f} {5.6 * MM:.3f} Td ({esc(slug1)}) Tj ET '
                   f'BT /F1 4.5 Tf {margin * MM:.3f} {3.4 * MM:.3f} Td ({esc(slug2)}) Tj ET Q')
        page = out.add_blank_page(page_size=(pw, ph))
        page.obj['/Resources'] = Dictionary(XObject=Dictionary(Card=f), Font=Dictionary(F1=font))
        page.obj['/Contents'] = out.make_stream(content.encode('latin-1', 'replace'))
        page.obj['/TrimBox'] = Array([0, 0, pw, ph])
    out.docinfo['/Title'] = 'PaperTrades.AI business card: proof with crop marks'
    out.save(out_pdf)


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/card/out'
    make(f'{d}/PaperTrades-card-press.pdf', f'{d}/PaperTrades-card-front-spot-UV-mask.pdf', f'{d}/PaperTrades-card-proof-with-crop-marks.pdf')
    print('ok')
