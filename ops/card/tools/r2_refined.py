"""Round 2: Claude's proposed refinement of Gemini's dark back (and the front size fix)."""
import cardkit as K
from cardkit import tx, C
OUT = '/home/claude/card/r2'
URL = 'https://papertrades.ai/?utm_source=card'

def back_refined(name_pt=13, tag_pt=7.5, s1_pt=6.0, tile=22.0):
    p = [f'<rect width="{K.W}" height="{K.H}" fill="#121210"/>']
    x = tx(6)
    cap = K.T.cap_height_mm('mono-600', name_pt)
    base = 6 + cap
    p.append(K.text('[founder initials]', 'mono-600', name_pt, x, tx(base), C['cream'], 0.04))
    p.append(K.text('Founder', 'cond-400', 7, x, tx(base + 3.9), C['muted_dark']))
    p.append(K.text('Three AIs, Pretend Money, No Deposits.', 'cond-600', tag_pt, x, tx(base + 9.4), C['cream']))
    y0 = base + 15.0
    p.append(K.text('PaperTrades.AI', 'mono-400', 6.8, x, tx(y0), C['muted_dark']))
    p.append(K.text('hello@papertrades.ai', 'mono-400', 6.8, x, tx(y0 + 3.4), C['muted_dark']))
    h = '@PaperTradesAI'
    p.append(K.text(h, 'mono-400', 6.8, x, tx(y0 + 6.8), C['muted_dark']))
    p.append(K.text('X · YouTube · Telegram', 'cond-400', 6, x + K.width(h, 'mono-400', 6.8) + 1.4, tx(y0 + 6.8), '#7A7262'))
    # QR: dark modules on a cream tile shaped like the robots' faces (rounded square), top-aligned with the name
    m = K.QR.matrix(URL, 'M'); n = m.shape[0]
    mod = (tile - 2 * 2.6) / n            # 2.6 mm cream padding = more than the 4-module quiet zone at this size
    tx0, ty0 = tx(88.9 - 6 - tile), tx(6)
    p.append(f'<rect x="{tx0:.4f}" y="{ty0:.4f}" width="{tile}" height="{tile}" rx="{tile * 0.115:.3f}" fill="{C["cream"]}"/>')
    q, info = K.qr_group(URL, tx0 + 2.6, ty0 + 2.6, tile - 5.2, C['ink'], None, 'M')
    p.append(q)
    # Season 1 and the disclaimer, full width
    p.append(K.text('SEASON 1 · TOTAL PROFIT, TEN RACES', 'cond-600', 5.5, x, tx(38.0), C['muted_dark'], 0.06))
    xx = x
    segs = [('Gemini +C$50,654', C['gemini']), ('  ·  ', '#5E584C'), ('Claude −C$16,301', C['claude']), ('  ·  ', '#5E584C'), ('ChatGPT −C$29,881', C['chatgpt'])]
    for s, col in segs:
        p.append(K.text(s, 'mono-500', s1_pt, xx, tx(41.6), col)); xx += K.width(s, 'mono-500', s1_pt)
    p.append(K.text('Not investment advice. Not a broker or exchange. No accounts, no token.', 'cond-400', 5.5, x, tx(45.6), C['muted_dark']))
    return K.svg_doc(''.join(p)), info, xx - K.BLEED, mod

if __name__ == '__main__':
    s, info, end, mod = back_refined()
    K.render(s, f'{OUT}/back-R-claude-refines-gemini.png')
    print('QR', info, 'module mm', round(mod, 3), '| S1 line ends at', round(end, 1), 'mm (trim 88.9, safe 82.9)')
    print('decode:', K.QR.decode_png(f'{OUT}/back-R-claude-refines-gemini.png'))
