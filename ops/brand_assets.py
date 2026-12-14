"""Write every brand file from the current logo (v5, the owner's final choice, Dec 13, 2026; v4 B before it): brand/, the app icons, favicon.ico,
social/brand/. Run from the repo root after ops/logo_v4.py; renders with ops/logo_render.js (Chromium)."""
import os, subprocess, shutil
from PIL import Image, ImageDraw

L = 'ops/logo'
V = os.environ.get('LOGO_V', 'v5')     # v5 files: v5-stacked, v5-round, v5-maskable, v5-favicon, v5-mark-transparent, v5-wide
def render(svg, png, size):
    subprocess.run(['node', 'ops/logo_render.js', svg, png, size], check=True, capture_output=True)

def fit(src, dst, n, circle=False):
    im = Image.open(src).convert('RGBA').resize((n, n), Image.LANCZOS)
    if circle:
        m = Image.new('L', (n * 4, n * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, n * 4 - 1, n * 4 - 1), fill=255)
        im.putalpha(m.resize((n, n), Image.LANCZOS))
        im.save(dst)
    else:
        im.convert('RGB').save(dst)

os.makedirs('/tmp/v4', exist_ok=True)
render(f'{L}/{V}-stacked.svg', '/tmp/v4/stacked.png', '1024')
render(f'{L}/{V}-round.svg', '/tmp/v4/round.png', '1024')
render(f'{L}/{V}-maskable.svg', '/tmp/v4/maskable.png', '1024')
render(f'{L}/{V}-favicon.svg', '/tmp/v4/favicon.png', '1024')
render(f'{L}/{V}-mark-transparent.svg', '/tmp/v4/mark.png', '1024')
render(f'{L}/{V}-wide.svg', '/tmp/v4/wide.png', '2294x1000')

shutil.copy('/tmp/v4/stacked.png', 'brand/logo.png')
fit('/tmp/v4/stacked.png', 'brand/logo-512.png', 512); fit('/tmp/v4/stacked.png', 'brand/logo-256.png', 256)
fit('/tmp/v4/round.png', 'brand/logo-circle-512.png', 512, circle=True); fit('/tmp/v4/round.png', 'brand/logo-circle-256.png', 256, circle=True)
fit('/tmp/v4/favicon.png', 'brand/mark-192.png', 192)      # the splash (160 px, shown round): emblem only, the name is written under it
fit('/tmp/v4/favicon.png', 'brand/mark-96.png', 96)        # the header mark (40 px, shown round): emblem only, the name is printed beside it
for n in (48, 32, 16):
    fit('/tmp/v4/favicon.png', f'brand/favicon-{n}.png', n)
Image.open('/tmp/v4/favicon.png').convert('RGB').resize((64, 64), Image.LANCZOS).save('favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
fit('/tmp/v4/round.png', 'icon-512.png', 512); fit('/tmp/v4/round.png', 'icon-192.png', 192); fit('/tmp/v4/round.png', 'apple-touch-icon.png', 180)
fit('/tmp/v4/maskable.png', 'icon-maskable-512.png', 512)
shutil.copy('/tmp/v4/stacked.png', 'social/brand/papertrades-logo-stacked.png'); shutil.copy(f'{L}/{V}-stacked.svg', 'social/brand/papertrades-logo-stacked.svg')
shutil.copy('/tmp/v4/wide.png', 'social/brand/papertrades-logo-wide.png'); shutil.copy(f'{L}/{V}-wide.svg', 'social/brand/papertrades-logo-wide.svg')
fit('/tmp/v4/round.png', 'social/brand/papertrades-logo-mark.png', 1024); shutil.copy(f'{L}/{V}-round.svg', 'social/brand/papertrades-logo-mark.svg')
print('brand files written')
