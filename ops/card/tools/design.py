"""The agreed PaperTrades.AI card, as one parameterised design (front and back), used for previews and the press PDF.

Every value here is either agreed by Claude and Gemini (see ops/card/DECISIONS.md) or marked OPEN while a round is running.
"""
import cardkit as K
from cardkit import tx, C

URL = 'https://papertrades.ai/?utm_source=card'


def founder():
    """The founder's initials. Kept OUT of this public repo (owner, Nov 29): put them in ops/card/founder.local
    (git-ignored) or in the FOUNDER_INITIALS environment variable before building."""
    import os
    v = os.environ.get('FOUNDER_INITIALS')
    if v:
        return v.strip()
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'founder.local')
    try:
        return open(p, encoding='utf-8').read().strip()
    except OSError:
        raise SystemExit('founder initials missing: write them to ops/card/founder.local (git-ignored) or set FOUNDER_INITIALS')
WHITE = '#FFFFFF'          # paper white: no ink at all (small reversed text, so nothing can fill in on press)
ROBOT_RADIUS_MM = 1.91     # the robot faces' corner radius on the front (37 mm lockup), reused for the QR tile


def front(lockup_h=37.0):
    bg = (f'<rect width="{K.W}" height="{K.H}" fill="#0B0B0A" data-role="bg"/>'
          f'<rect width="{K.W}" height="{K.H}" fill="url(#bgfront)" data-role="bg"/>')
    g, box, k = K.place_lockup('stacked', tx(44.45), tx(25.4), height=lockup_h)
    return K.svg_doc(bg + f'<g data-role="logo">{g}</g>'), box


def back(policy='C', name_pt=13.0, tag_pt=7.5, contact_pt=7.0, s1_pt=6.5, tile=22.0):
    """policy A: muted tints everywhere (round-2 draft); B: Gemini's list in paper white (disclaimer, Season 1 header,
    platform names); C: every text under 7 pt in paper white except the three coloured Season 1 figures."""
    cream, muted = C['cream'], C['muted_dark']
    small = WHITE if policy in ('B', 'C') else muted
    plat_col = WHITE if policy == 'B' else ('#7A7262' if policy == 'A' else muted)
    plat_pt = 6.0 if policy in ('A', 'B') else contact_pt
    cpt = 6.8 if policy in ('A', 'B') else contact_pt
    p = [f'<rect width="{K.W}" height="{K.H}" fill="#121210" data-role="bg"/>']
    x = tx(6)
    cap = K.T.cap_height_mm('mono-600', name_pt)
    base = 6 + cap
    p.append(K.text(founder(), 'mono-600', name_pt, x, tx(base), cream, 0.04))
    p.append(K.text('Founder', 'cond-400', 7, x, tx(base + 3.9), muted))
    p.append(K.text('Three AIs, Pretend Money, No Deposits.', 'cond-600', tag_pt, x, tx(base + 9.4), cream))
    y0 = base + 15.0
    lead = 3.45
    p.append(K.text('PaperTrades.AI', 'mono-400', cpt, x, tx(y0), muted))
    p.append(K.text('hello@papertrades.ai', 'mono-400', cpt, x, tx(y0 + lead), muted))
    h = '@PaperTradesAI'
    p.append(K.text(h, 'mono-400', cpt, x, tx(y0 + 2 * lead), muted))
    plat = 'on X · YouTube · Telegram' if policy == 'C' else 'X · YouTube · Telegram'
    p.append(K.text(plat, 'cond-400', plat_pt, x + K.width(h, 'mono-400', cpt) + 1.5, tx(y0 + 2 * lead), plat_col))
    # QR on a cream tile; corner radius = the robots' faces; modules print as K100 only
    t0x, t0y = tx(88.9 - 6 - tile), tx(6)
    p.append(f'<rect x="{t0x:.4f}" y="{t0y:.4f}" width="{tile}" height="{tile}" rx="{ROBOT_RADIUS_MM}" fill="{cream}" data-role="qr-tile"/>')
    q, info = K.qr_group(URL, t0x + 2.6, t0y + 2.6, tile - 5.2, '#000000', None, 'M')
    p.append(f'<g data-role="qr">{q}</g>')
    # Season 1 and the disclaimer
    p.append(K.text('SEASON 1 · TOTAL PROFIT, TEN RACES', 'cond-600', 5.5, x, tx(38.0), small, 0.06))
    xx = x
    sep = ' · ' if s1_pt > 6.2 else '  ·  '
    segs = [('Gemini +C$50,654', C['gemini']), (sep, '#5E584C'), ('Claude −C$16,301', C['claude']),
            (sep, '#5E584C'), ('ChatGPT −C$29,881', WHITE if policy in ('B', 'C') else C['chatgpt'])]
    for s, col in segs:
        p.append(K.text(s, 'mono-500', s1_pt, xx, tx(41.6), col)); xx += K.width(s, 'mono-500', s1_pt)
    p.append(K.text('Not investment advice. Not a broker or exchange. No accounts, no token.', 'cond-400', 5.5, x, tx(45.6), small))
    return K.svg_doc(''.join(p)), info, xx - K.BLEED
