"""Text as vector outlines from the brand's own TTF files (IBM Plex), with the font's GPOS pair kerning.

Everything is in millimetres. A card printed from outlines needs no fonts at all, so nothing can be substituted at the printer.
"""
import os
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

FONT_DIR = '/home/claude/aipapertrades/ops/fonts'
PT = 25.4 / 72.0          # one point in mm

FONTS = {
    'mono-400': 'IBMPlexMono-Regular.ttf', 'mono-500': 'IBMPlexMono-Medium.ttf',
    'mono-600': 'IBMPlexMono-SemiBold.ttf', 'mono-700': 'IBMPlexMono-Bold.ttf',
    'cond-400': 'IBMPlexSansCondensed-Regular.ttf', 'cond-500': 'IBMPlexSansCondensed-Medium.ttf',
    'cond-600': 'IBMPlexSansCondensed-SemiBold.ttf', 'cond-700': 'IBMPlexSansCondensed-Bold.ttf',
    'sans-400': 'IBMPlexSans-Regular.ttf', 'sans-450': 'IBMPlexSans-Text.ttf', 'sans-500': 'IBMPlexSans-Medium.ttf',
    'sans-600': 'IBMPlexSans-SemiBold.ttf',
    'pop-400': 'Poppins-Regular.ttf', 'pop-500': 'Poppins-Medium.ttf', 'pop-700': 'Poppins-Bold.ttf',
}


@lru_cache(None)
def font(key):
    return TTFont(os.path.join(FONT_DIR, FONTS[key]))


@lru_cache(None)
def kern_lookups(key):
    """The font's 'kern' lookups, in order. Each is a list of (format, coverage set, data). All lookups apply and add up;
    inside one lookup the first subtable that applies decides (OpenType rule, as HarfBuzz does it)."""
    f = font(key)
    out = []
    if 'GPOS' not in f:
        return out
    g = f['GPOS'].table
    idx = set()
    for fr in g.FeatureList.FeatureRecord:
        if fr.FeatureTag == 'kern':
            idx.update(fr.Feature.LookupListIndex)
    for li in sorted(idx):
        lk = g.LookupList.Lookup[li]
        subs = [getattr(st, 'ExtSubTable', st) for st in lk.SubTable]
        lst = []
        for st in subs:
            if not hasattr(st, 'Coverage'):
                continue
            cov = st.Coverage.glyphs
            if st.Format == 1:
                d = {}
                for i, first in enumerate(cov):
                    d[first] = {p.SecondGlyph: (getattr(p.Value1, 'XAdvance', 0) or 0) if p.Value1 is not None else 0
                                for p in st.PairSet[i].PairValueRecord}
                lst.append((1, set(cov), d))
            elif st.Format == 2:
                lst.append((2, set(cov), (st.ClassDef1.classDefs, st.ClassDef2.classDefs, st.Class1Record, st.Class1Count, st.Class2Count)))
        out.append(lst)
    return out


def kern(key, a, b):
    total = 0
    for lst in kern_lookups(key):
        for fmt, cov, data in lst:
            if a not in cov:
                continue
            if fmt == 1:
                if b in data[a]:
                    total += data[a][b]
                    break
                continue
            cd1, cd2, recs, n1, n2 = data
            c1, c2 = cd1.get(a, 0), cd2.get(b, 0)
            if c1 >= n1 or c2 >= n2:
                continue
            v = recs[c1].Class2Record[c2].Value1
            total += (getattr(v, 'XAdvance', 0) or 0) if v is not None else 0
            break
    return total


def layout(text, key, size_pt, tracking=0.0):
    """Glyph names and pen positions (font units) for a line; tracking in em (0.05 = +5 %)."""
    f = font(key)
    cmap = f.getBestCmap()
    upm = f['head'].unitsPerEm
    hmtx = f['hmtx']
    names = [cmap.get(ord(ch)) or '.notdef' for ch in text]
    missing = [ch for ch in text if ord(ch) not in cmap]
    if missing:
        raise ValueError(f'{FONTS[key]} has no glyph for {missing!r}')
    xs, x = [], 0.0
    for i, n in enumerate(names):
        xs.append(x)
        x += hmtx[n][0]
        if i + 1 < len(names):
            x += kern(key, n, names[i + 1]) + tracking * upm
    return names, xs, x, upm


def width_mm(text, key, size_pt, tracking=0.0):
    names, xs, adv, upm = layout(text, key, size_pt, tracking)
    return adv * size_pt * PT / upm


def path(text, key, size_pt, x_mm, y_mm, tracking=0.0, anchor='start'):
    """SVG path data (mm) for text whose baseline starts at (x_mm, y_mm). anchor: start, middle, end."""
    f = font(key)
    gs = f.getGlyphSet()
    names, xs, adv, upm = layout(text, key, size_pt, tracking)
    s = size_pt * PT / upm
    if anchor == 'middle':
        x_mm -= adv * s / 2
    elif anchor == 'end':
        x_mm -= adv * s
    pen = SVGPathPen(gs, ntos=lambda v: f'{v:.4f}'.rstrip('0').rstrip('.'))
    for n, gx in zip(names, xs):
        tp = TransformPen(pen, (s, 0, 0, -s, x_mm + gx * s, y_mm))
        gs[n].draw(tp)
    return pen.getCommands()


def ink_bounds(text, key, size_pt, x_mm, y_mm, tracking=0.0, anchor='start'):
    """Actual ink box (mm) of the outlined text: xmin, ymin, xmax, ymax (y down)."""
    f = font(key)
    gs = f.getGlyphSet()
    names, xs, adv, upm = layout(text, key, size_pt, tracking)
    s = size_pt * PT / upm
    if anchor == 'middle':
        x_mm -= adv * s / 2
    elif anchor == 'end':
        x_mm -= adv * s
    bp = BoundsPen(gs)
    for n, gx in zip(names, xs):
        gs[n].draw(TransformPen(bp, (s, 0, 0, -s, x_mm + gx * s, y_mm)))
    return bp.bounds


def cap_height_mm(key, size_pt):
    f = font(key)
    return f['OS/2'].sCapHeight * size_pt * PT / f['head'].unitsPerEm


if __name__ == '__main__':
    for p in ['Te', 'AV', 'To', 'Va', 'LT', 'y.', 'Pa', 'Fo']:
        print('kern', p, kern('cond-600', p[0], p[1]))
    print('width "Three AIs, Pretend Money, No Deposits." cond-600 7.5pt:',
          round(width_mm('Three AIs, Pretend Money, No Deposits.', 'cond-600', 7.5), 2), 'mm')
    print('cap height mono-600 14pt:', round(cap_height_mm('mono-600', 14), 2), 'mm')
    print(path('[founder initials]', 'mono-600', 14, 6, 12)[:120])
