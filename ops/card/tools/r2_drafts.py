"""Round 2 drafts: Gemini's concept as written, Claude's front, and Claude's proposed merge for the back."""
import os
import cardkit as K
from cardkit import tx, C

OUT = '/home/claude/card/r2'
os.makedirs(OUT, exist_ok=True)
URL = 'https://papertrades.ai/?utm_source=card'


def front_bg():
    return f'<rect width="{K.W}" height="{K.H}" fill="#0B0B0A"/><rect width="{K.W}" height="{K.H}" fill="url(#bgfront)"/>'


def front_gemini(width_mm=45.0):
    g, box, k = K.place_lockup('stacked', tx(44.45), tx(25.4), width=width_mm)
    return K.svg_doc(front_bg() + g), box


def front_stacked_fit(height_mm=37.0):
    g, box, k = K.place_lockup('stacked', tx(44.45), tx(25.4), height=height_mm)
    return K.svg_doc(front_bg() + g), box


def front_claude(width_mm=74.0):
    g, box, k = K.place_lockup('wide', tx(44.45), tx(23.6), width=width_mm)
    # CLAUDE · GEMINI · CHATGPT under the wordmark, each in its robot's colour (Claude R1)
    y = box[1] + box[3] + 4.6
    parts, x = [], 0
    words = [('CLAUDE', C['claude']), (' · ', C['muted_dark']), ('GEMINI', C['gemini']), (' · ', C['muted_dark']), ('CHATGPT', C['chatgpt'])]
    tw = sum(K.width(w, 'mono-500', 5.5, 0.08) for w, _ in words) + K.T.width_mm(' ', 'mono-500', 5.5, 0.08) * 0
    x = tx(44.45) - tw / 2
    for w, col in words:
        parts.append(K.text(w, 'mono-500', 5.5, x, y, col, 0.08))
        x += K.width(w, 'mono-500', 5.5, 0.08)
    return K.svg_doc(front_bg() + g + ''.join(parts)), box


def back_gemini():
    """Gemini R1 as written: flat #121210, text at 6 mm, cream QR on dark 20 mm at (62.9, 15.4)."""
    p = [f'<rect width="{K.W}" height="{K.H}" fill="#121210"/>']
    x = tx(6)
    p.append(K.text('[founder initials]', 'mono-700', 11, x, tx(8.8), C['cream'], 0.5 / 11))
    p.append(K.text('Founder', 'cond-400', 7, x, tx(12.6), C['muted_dark']))
    p.append(K.text('Three AIs, Pretend Money, No Deposits.', 'cond-600', 8, x, tx(18.6), C['cream']))
    for i, line in enumerate(['papertrades.ai', 'hello@papertrades.ai', 'X / YouTube: @PaperTradesAI']):
        p.append(K.text(line, 'mono-400', 7, x, tx(24.4 + i * 3.5), C['muted_dark']))
    p.append(K.text('Season 1 Profit:', 'cond-400', 6, x, tx(38.2), C['cream']))
    xx = x
    for seg, col in [('Gemini +C$50,654', C['gemini']), (' | ', C['muted_dark']), ('Claude -C$16,301', C['claude']),
                     (' | ', C['muted_dark']), ('ChatGPT -C$29,881', C['chatgpt'])]:
        p.append(K.text(seg, 'mono-500', 5.5, xx, tx(41.2), col))
        xx += K.width(seg, 'mono-500', 5.5)
    p.append(K.text('No deposits, no accounts, no token. Not a broker or exchange. Not investment advice.', 'cond-400', 5, x,
                    tx(50.8 - 6), C['muted_dark']))
    q, info = K.qr_group('https://papertrades.ai', tx(62.9), tx(15.4), 20, C['cream'], None, 'M')
    p.append(q)
    return K.svg_doc(''.join(p)), info


def back_merge():
    """Claude's proposed merge: cream paper (Claude), Gemini's type system and grid, dark ink only for small text."""
    ink, mut = C['ink'], C['muted_cream']
    p = [f'<rect width="{K.W}" height="{K.H}" fill="{C["cream"]}"/>']
    x = tx(6)
    p.append(K.text('[founder initials]', 'mono-600', 14, x, tx(9.45), ink, 0.02))
    p.append(K.text('Founder', 'cond-400', 7, x, tx(13.4), mut))
    p.append(K.text('Three AIs, Pretend Money, No Deposits.', 'cond-600', 7.5, x, tx(19.0), ink))
    # contacts: Mono, ink; the shared handle once, the three platforms in small muted type
    p.append(K.text('PaperTrades.AI', 'mono-500', 7, x, tx(24.4), ink))
    p.append(K.text('hello@papertrades.ai', 'mono-500', 7, x, tx(27.9), ink))
    h = '@PaperTradesAI'
    p.append(K.text(h, 'mono-500', 7, x, tx(31.4), ink))
    p.append(K.text('X · YouTube · Telegram', 'cond-400', 6, x + K.width(h, 'mono-500', 7) + 1.6, tx(31.4), mut))
    # QR, dark on cream, top-aligned with the name, 6 mm from the right trim
    q, info = K.qr_group(URL, tx(88.9 - 6 - 18), tx(6.0), 18, ink, None, 'M')
    p.append(q)
    # Season 1 line: label, then three entries led by small robot heads (outlined, so white ChatGPT shows on cream)
    p.append(K.text('SEASON 1 · TOTAL PROFIT, TEN RACES', 'cond-600', 5.5, x, tx(37.4), mut, 0.06))
    xx = x
    entries = [('Gemini', '+C$50,654', C['gemini']), ('Claude', '−C$16,301', C['claude']), ('ChatGPT', '−C$29,881', C['chatgpt'])]
    for name, num, col in entries:
        p.append(K.robot(xx + 1.35, tx(40.15), 2.5, col, antenna=False, eye_hi=False))
        xx += 3.6
        p.append(K.text(name, 'cond-600', 6.5, xx, tx(41.3), ink))
        xx += K.width(name, 'cond-600', 6.5) + 1.0
        p.append(K.text(num, 'mono-500', 6.5, xx, tx(41.3), ink))
        xx += K.width(num, 'mono-500', 6.5) + 3.6
    p.append(K.text('Not investment advice. Not a broker or exchange. No accounts, no token.', 'cond-400', 5.5, x, tx(46.0), mut))
    return K.svg_doc(''.join(p)), info, xx


if __name__ == '__main__':
    s, box = front_gemini(); K.render(s, f'{OUT}/front-A-gemini-45mm.png')
    K.render(K.svg_doc(s[s.index('<rect'):s.rindex('</svg>')], show_trim=True) if False else s.replace('</svg>', '') +
             f'<rect x="{K.BLEED}" y="{K.BLEED}" width="{K.TRIM_W}" height="{K.TRIM_H}" fill="none" stroke="#ff00ff" stroke-width="0.15"/>'
             f'<rect x="{K.BLEED + 3.175}" y="{K.BLEED + 3.175}" width="{K.TRIM_W - 6.35}" height="{K.TRIM_H - 6.35}" fill="none" '
             f'stroke="#00c8ff" stroke-width="0.15" stroke-dasharray="0.6 0.5"/></svg>', f'{OUT}/front-A-gemini-45mm-safe-area.png', crop_trim=False)
    print('front A (Gemini, 45 mm wide): ink box', [round(v - K.BLEED, 2) for v in box[:2]], 'size', [round(v, 2) for v in box[2:]])
    s, box = front_stacked_fit(); K.render(s, f'{OUT}/front-A2-stacked-37mm.png')
    print('front A2 (stacked, 37 mm tall): box', [round(v - K.BLEED, 2) for v in box[:2]], [round(v, 2) for v in box[2:]])
    s, box = front_claude(); K.render(s, f'{OUT}/front-B-claude-wide.png')
    print('front B (wide 74 mm): box', [round(v - K.BLEED, 2) for v in box[:2]], [round(v, 2) for v in box[2:]])
    s, info = back_gemini(); K.render(s, f'{OUT}/back-A-gemini-dark.png'); print('back A QR', info)
    s, info, end = back_merge(); K.render(s, f'{OUT}/back-M-claude-merge-cream.png'); print('back M QR', info, 'S1 line ends at', round(end - K.BLEED, 1), 'mm')
