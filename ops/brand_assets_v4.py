"""Write every brand file from logo v4 (variant B, the owner's choice, Dec 13, 2026): brand/, the app icons, favicon.ico,
social/brand/. Run from the repo root after ops/logo_v4.py; renders with ops/logo_render.js (Chromium)."""
import os, subprocess, shutil
from PIL import Image, ImageDraw

L = 'ops/logo'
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
render(f'{L}/v4-stacked-b.svg', '/tmp/v4/stacked.png', '1024')
render(f'{L}/v4-round-b.svg', '/tmp/v4/round.png', '1024')
render(f'{L}/v4-maskable-b.svg', '/tmp/v4/maskable.png', '1024')
render(f'{L}/v4-favicon-b.svg', '/tmp/v4/favicon.png', '1024')
render(f'{L}/v4-mark-transparent.svg', '/tmp/v4/mark.png', '1024')
render(f'{L}/v4-wide-b.svg', '/tmp/v4/wide.png', '2294x1000')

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
shutil.copy('/tmp/v4/stacked.png', 'social/brand/papertrades-logo-stacked.png'); shutil.copy(f'{L}/v4-stacked-b.svg', 'social/brand/papertrades-logo-stacked.svg')
shutil.copy('/tmp/v4/wide.png', 'social/brand/papertrades-logo-wide.png'); shutil.copy(f'{L}/v4-wide-b.svg', 'social/brand/papertrades-logo-wide.svg')
fit('/tmp/v4/round.png', 'social/brand/papertrades-logo-mark.png', 1024); shutil.copy(f'{L}/v4-round-b.svg', 'social/brand/papertrades-logo-mark.svg')
print('brand files written')
