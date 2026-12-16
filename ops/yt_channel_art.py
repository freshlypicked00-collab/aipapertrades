"""YouTube channel art (owner, Nov 3: the channel "looks like another AI slop project"; Gemini and Claude agreed on A7: the three AI
robots as the picture instead of a generic chart line, and a banner that says what the channel is and how often it posts).

  python3 ops/yt_channel_art.py social/yt/channel   -> avatar.png (800x800) and banner.png (2560x1440, text inside the 1546x423 safe area),
                                                        and email/banner.png (always in the repo's email/ folder)
  python3 ops/yt_channel_art.py <folder> --channel-only   -> avatar.png and banner.png only; email/banner.png is left alone
                                                        (use this for a test render into a temporary folder)

Season 1 is over (Dec 16 social review, ops/review/SOCIAL_S1_COMPLETE_DEC16.md): the old bottom line "New AI stories daily" was no longer
true (no Shorts since Nov 29), so the banner now says the season is complete. The exact words are an owner decision; SEASON_LINE holds the
draft. Nothing here uploads anything: a new banner goes up on YouTube by hand.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yt_short import AIC, AMBER, BG, F, FG, MUTED, UP, bot  # noqa: E402


def glow(size, spots):
    g = Image.new('RGB', size, BG); d = ImageDraw.Draw(g)
    for (x, y, r, col, a) in spots:
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(BG[i] + (col[i] - BG[i]) * a) for i in range(3)))
    return g.filter(ImageFilter.GaussianBlur(min(size) // 9))


# The banner's bottom line (draft wording, owner to confirm). Was: 'Season 1 · Oct 28 – Nov 28, 2026 · New AI stories daily'.
SEASON_LINE = 'Season 1 · Oct 28 – Nov 28, 2026 · Complete'

LOGO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'brand', 'logo.png')


def avatar(path):
    """The PaperTrades.AI logo, the only logo (owner, Nov 4: "use this logo everywhere going forward")."""
    Image.open(LOGO).convert('RGB').resize((800, 800), Image.LANCZOS).save(path)
    return path


def banner(path, line=None):
    Wd, Hd = 2560, 1440
    im = glow((Wd, Hd), [(1280, 720, 700, AIC['gemini'], .22), (700, 760, 520, AIC['claude'], .20), (1860, 760, 520, AIC['chatgpt'], .10)])
    d = ImageDraw.Draw(im)
    # faint price lines across the whole banner (seen on TVs and desktop only)
    import math
    for k, (col, ph) in enumerate(((AIC['claude'], 0.0), (AIC['gemini'], 1.7), (AIC['chatgpt'], 3.1))):
        pts = [(x, 720 + 140 * math.sin(x / 260 + ph) + 60 * math.sin(x / 97 + ph * 2) + (k - 1) * 90) for x in range(0, Wd + 20, 20)]
        d.line(pts, fill=tuple(int(BG[i] + (col[i] - BG[i]) * .35) for i in range(3)), width=6, joint='curve')
    # the safe area: 1546 x 423, centred; the lines fade behind the words so they stay easy to read
    x0, y0 = (Wd - 1546) // 2, (Hd - 423) // 2
    shade = Image.new('L', (Wd, Hd), 0); ImageDraw.Draw(shade).rounded_rectangle([x0 - 60, y0 - 40, x0 + 1606, y0 + 463], radius=60, fill=200)
    shade = shade.filter(ImageFilter.GaussianBlur(50))
    im = Image.composite(Image.new('RGB', (Wd, Hd), BG), im, shade); d = ImageDraw.Draw(im)
    lg = Image.open(LOGO.replace('logo.png', 'logo-circle-512.png')).convert('RGBA').resize((380, 380), Image.LANCZOS)
    im.paste(lg, (x0 + 10, y0 + 22), lg); d = ImageDraw.Draw(im)   # the logo (owner, Nov 4: this logo everywhere)
    tx = x0 + 420
    d.text((tx, y0 + 60), 'PAPERTRADES.AI', font=F('mono', 'Bold', 84), fill=FG)
    d.text((tx, y0 + 168), '3 AIs. C$100,000 of pretend money each. Real prices.', font=F('sans', 'Bold', 46), fill=FG)
    d.text((tx, y0 + 232), 'Claude', font=F('sans', 'Bold', 46), fill=AIC['claude'])
    xx = tx + d.textlength('Claude', font=F('sans', 'Bold', 46))
    d.text((xx, y0 + 232), ' vs ', font=F('sans', 'Bold', 46), fill=MUTED); xx += d.textlength(' vs ', font=F('sans', 'Bold', 46))
    d.text((xx, y0 + 232), 'Gemini', font=F('sans', 'Bold', 46), fill=AIC['gemini']); xx += d.textlength('Gemini', font=F('sans', 'Bold', 46))
    d.text((xx, y0 + 232), ' vs ', font=F('sans', 'Bold', 46), fill=MUTED); xx += d.textlength(' vs ', font=F('sans', 'Bold', 46))
    d.text((xx, y0 + 232), 'ChatGPT', font=F('sans', 'Bold', 46), fill=AIC['chatgpt'])
    d.text((tx, y0 + 305), line or SEASON_LINE, font=F('mono', 'Bold', 30), fill=AMBER)
    if d.textlength(line or SEASON_LINE, font=F('mono', 'Bold', 30)) > x0 + 1546 - tx:   # stay inside the safe area
        raise SystemExit('banner line is wider than the YouTube safe area: shorten it')
    im.save(path)
    return path


def email_banner(path):
    """email/banner.png (1200x300) for the auto-reply and copy pages: the logo and the line (owner, Nov 4)."""
    W, H = 1200, 300
    im = glow((W, H), [(220, 150, 200, UP, .18), (900, 150, 260, AIC['gemini'], .10)]); d = ImageDraw.Draw(im)
    lg = Image.open(LOGO.replace('logo.png', 'logo-circle-512.png')).convert('RGBA').resize((236, 236), Image.LANCZOS)
    im.paste(lg, (48, 32), lg); d = ImageDraw.Draw(im)
    d.text((320, 70), 'PAPERTRADES.AI', font=F('mono', 'Bold', 58), fill=FG)
    d.text((320, 150), 'Three AIs. Pretend money. Real prices.', font=F('sans', 'Bold', 34), fill=FG)
    d.text((320, 205), 'Claude vs Gemini vs ChatGPT · Oct 28 – Nov 28, 2026', font=F('mono', 'Bold', 22), fill=AMBER)
    im.save(path)
    return path


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    out = args[0] if args else 'social/yt/channel'
    os.makedirs(out, exist_ok=True)
    made = [avatar(os.path.join(out, 'avatar.png')), banner(os.path.join(out, 'banner.png'))]
    if '--channel-only' not in sys.argv:
        made.append(email_banner('email/banner.png'))
    print(*made)
