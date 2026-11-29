"""Press PDF for the PaperTrades.AI card, drawn from the same SVG composition as the previews.

- Page = bleed box (95.25 x 57.15 mm); TrimBox 88.9 x 50.8 mm; BleedBox set.
- Colours: CMYK from the FOGRA39 profile (ISO coated, close to GRACoL), with agreed overrides (rich black 60/40/40/100,
  K-only for small dark marks on light). The brand green is a real spot ink (PANTONE 7479 C) in the 'press' variant.
- Text is already outlines (no fonts in the file). The front's soft background and glow are one 600 ppi CMYK image;
  everything sharp (arrow, robots, wordmark, text, QR) is vector on top.
- Spot UV is a separate overprinting plate ('Spot UV') in the press file, and also a separate one-page mask PDF.
"""
import math, os, re, subprocess, tempfile
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image, ImageCms
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import cardkit as K

MM = 72.0 / 25.4
NS = '{http://www.w3.org/2000/svg}'
ICC_DIR = '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles'
FOGRA = os.path.join(ICC_DIR, 'FOGRA39L_coated.icc')
SRGB = os.path.join(ICC_DIR, 'sRGB.icc')
RICH_BLACK = (60, 40, 40, 100)
GREEN_SPOT = 'PANTONE 7479 C'
_T = None


def icc_cmyk(hexcol):
    global _T
    if _T is None:
        _T = ImageCms.buildTransform(ImageCms.getOpenProfile(SRGB), ImageCms.getOpenProfile(FOGRA), 'RGB', 'CMYK',
                                     renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC, flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
    im = Image.new('RGB', (1, 1), tuple(int(hexcol[i:i + 2], 16) for i in (1, 3, 5)))
    return tuple(round(v / 2.55) for v in ImageCms.applyTransform(im, _T).getpixel((0, 0)))


class Palette:
    """hex -> how it prints. variant 'press' uses the green spot ink; 'cmyk' prints everything in CMYK."""
    def __init__(self, variant, overrides=None):
        self.variant = variant
        self.over = {k.lower(): v for k, v in (overrides or {}).items()}
        self.green_alt = icc_cmyk('#3DDC84')
        self.used = {}

    def color(self, hexcol, alpha=1.0):
        h = hexcol.lower()
        if h in ('#3ddc84',):
            if self.variant == 'press':
                c, m, y, k = self.green_alt
                col = CMYKColorSep(c / 100, m / 100, y / 100, k / 100, spotName=GREEN_SPOT, density=1.0)
                self.used[h] = GREEN_SPOT + ' 100%'
                return col
        if h in ('#b8f5d0',) and self.variant == 'press':
            # the arrow's light centre line: a 50 % tint of the same spot ink, knocking out the solid under it
            c, m, y, k = self.green_alt
            self.used[h] = GREEN_SPOT + ' 50% tint'
            return CMYKColorSep(c / 100, m / 100, y / 100, k / 100, spotName=GREEN_SPOT, density=0.5)
        cmyk = self.over.get(h) or icc_cmyk(h)
        self.used[h] = 'CMYK %d/%d/%d/%d' % cmyk
        return CMYKColor(*[v / 100 for v in cmyk])


def parse_transform(s):
    m = np.eye(3)
    for name, args in re.findall(r'(translate|scale|matrix)\(([^)]*)\)', s or ''):
        a = [float(v) for v in re.split(r'[ ,]+', args.strip()) if v]
        if name == 'translate':
            t = np.array([[1, 0, a[0]], [0, 1, a[1] if len(a) > 1 else 0], [0, 0, 1]])
        elif name == 'scale':
            sx = a[0]; sy = a[1] if len(a) > 1 else a[0]
            t = np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]])
        else:
            t = np.array([[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0, 0, 1]])
        m = m @ t
    return m


class RLPen(BasePen):
    def __init__(self, path, xf):
        super().__init__(None)
        self.p, self.xf = path, xf

    def _pt(self, pt):
        return self.xf(pt[0], pt[1])

    def _moveTo(self, pt):
        self.p.moveTo(*self._pt(pt))

    def _lineTo(self, pt):
        self.p.lineTo(*self._pt(pt))

    def _curveToOne(self, p1, p2, p3):
        self.p.curveTo(*self._pt(p1), *self._pt(p2), *self._pt(p3))

    def _closePath(self):
        self.p.close()

    def _endPath(self):
        pass


class Drawer:
    """Draws the SVG subset used by the card (rect, circle, line, polyline, polygon, path, nested g) onto a ReportLab canvas."""
    def __init__(self, c, pal, page_h_mm, skip_filtered=True, skip_url_fills=True, only=None, mask_color=None, overprint_k=None):
        self.c, self.pal, self.H = c, pal, page_h_mm
        self.skip_filtered, self.skip_url_fills = skip_filtered, skip_url_fills
        self.only = only                  # predicate(el, ctx) -> draw this element?
        self.mask_color = mask_color      # draw everything in this one colour (masks)
        self.overprint_k = overprint_k or set()   # hex colours that overprint (K-only darks on light)

    def to_pt(self, m):
        def f(x, y):
            v = m @ np.array([x, y, 1.0])
            return v[0] * MM, (self.H - v[1]) * MM
        return f

    def run(self, svg_text):
        root = ET.fromstring(svg_text)
        self.walk(root, np.eye(3), 1.0, {})

    def walk(self, el, m, opacity, ctx):
        tag = el.tag.replace(NS, '')
        if tag in ('defs', 'title', 'desc', 'filter', 'radialGradient', 'linearGradient'):
            return
        m = m @ parse_transform(el.get('transform'))
        op = opacity * float(el.get('opacity', '1'))
        ctx = dict(ctx)
        if el.get('filter'):
            if self.skip_filtered:
                return
            ctx['filtered'] = True
        for k in ('data-role',):
            if el.get(k):
                ctx[k] = el.get(k)
        if tag in ('svg', 'g'):
            for ch in el:
                self.walk(ch, m, op, ctx)
            return
        if self.only and not self.only(el, ctx):
            return
        self.shape(tag, el, m, op)

    def _paint(self, el, kind):
        v = el.get(kind)
        if not v or v == 'none':
            return None
        if v.startswith('url('):
            return 'url' if not self.skip_url_fills else None
        return v

    def shape(self, tag, el, m, op):
        c = self.c
        fill, stroke = self._paint(el, 'fill') if el.get('fill') is not None else ('#000000' if tag in ('path', 'rect', 'circle', 'polygon') else None), self._paint(el, 'stroke')
        if fill == 'url' or stroke == 'url':
            return
        scale = math.sqrt(abs(np.linalg.det(m[:2, :2])))
        sw = float(el.get('stroke-width', '1')) * scale * MM
        f = self.to_pt(m)
        p = c.beginPath()
        if tag == 'rect':
            x, y = float(el.get('x', 0)), float(el.get('y', 0))
            w, h = float(el.get('width')), float(el.get('height'))
            rx = float(el.get('rx', 0) or 0)
            self._rounded_rect(p, f, x, y, w, h, rx)
        elif tag == 'circle':
            cx, cy, r = float(el.get('cx')), float(el.get('cy')), float(el.get('r'))
            self._circle(p, f, cx, cy, r)
        elif tag == 'line':
            p.moveTo(*f(float(el.get('x1')), float(el.get('y1'))))
            p.lineTo(*f(float(el.get('x2')), float(el.get('y2'))))
            fill = None
        elif tag in ('polyline', 'polygon'):
            pts = [float(v) for v in re.split(r'[ ,]+', el.get('points').strip()) if v]
            pairs = list(zip(pts[::2], pts[1::2]))
            p.moveTo(*f(*pairs[0]))
            for q in pairs[1:]:
                p.lineTo(*f(*q))
            if tag == 'polygon':
                p.close()
        elif tag == 'path':
            parse_path(el.get('d'), RLPen(p, f))
        else:
            return
        c.saveState()
        cap = {'round': 1, 'square': 2}.get(el.get('stroke-linecap', 'butt'), 0)
        join = {'round': 1, 'bevel': 2}.get(el.get('stroke-linejoin', 'miter'), 0)
        c.setLineCap(cap); c.setLineJoin(join); c.setLineWidth(sw)
        if self.mask_color is not None:
            if fill:
                c.setFillColor(self.mask_color)
            if stroke:
                c.setStrokeColor(self.mask_color)
            c.setFillOverprint(True); c.setStrokeOverprint(True)
        else:
            if fill:
                c.setFillColor(self.pal.color(fill))
                if fill.lower() in self.overprint_k:
                    c.setFillOverprint(True)
            if stroke:
                c.setStrokeColor(self.pal.color(stroke))
            if op < 0.999:
                c.setFillAlpha(op); c.setStrokeAlpha(op)
        c.drawPath(p, fill=1 if fill else 0, stroke=1 if stroke else 0, fillMode=0)
        c.restoreState()

    @staticmethod
    def _circle(p, f, cx, cy, r):
        k = 0.5522847498 * r
        p.moveTo(*f(cx + r, cy))
        p.curveTo(*f(cx + r, cy + k), *f(cx + k, cy + r), *f(cx, cy + r))
        p.curveTo(*f(cx - k, cy + r), *f(cx - r, cy + k), *f(cx - r, cy))
        p.curveTo(*f(cx - r, cy - k), *f(cx - k, cy - r), *f(cx, cy - r))
        p.curveTo(*f(cx + k, cy - r), *f(cx + r, cy - k), *f(cx + r, cy))
        p.close()

    @staticmethod
    def _rounded_rect(p, f, x, y, w, h, r):
        r = min(r, w / 2, h / 2)
        if r <= 0:
            p.moveTo(*f(x, y)); p.lineTo(*f(x + w, y)); p.lineTo(*f(x + w, y + h)); p.lineTo(*f(x, y + h)); p.close()
            return
        k = 0.5522847498 * r
        p.moveTo(*f(x + r, y))
        p.lineTo(*f(x + w - r, y)); p.curveTo(*f(x + w - r + k, y), *f(x + w, y + r - k), *f(x + w, y + r))
        p.lineTo(*f(x + w, y + h - r)); p.curveTo(*f(x + w, y + h - r + k), *f(x + w - r + k, y + h), *f(x + w - r, y + h))
        p.lineTo(*f(x + r, y + h)); p.curveTo(*f(x + r - k, y + h), *f(x, y + h - r + k), *f(x, y + h - r))
        p.lineTo(*f(x, y + r)); p.curveTo(*f(x, y + r - k), *f(x + r - k, y), *f(x + r, y))
        p.close()


# ---------------------------------------------------------------- the front's soft layer (background + glow) as CMYK
def soft_layer_cmyk(svg_text, dpi=600, center_cmyk=(72, 38, 58, 100), edge_cmyk=RICH_BLACK, glow_cmyk=None):
    """Background gradient and arrow glow as one CMYK image. The gradient is rebuilt in CMYK between a green-tinted rich black
    (centre) and the agreed rich black 60/40/40/100 (edges); the glow is mixed in towards the green's own CMYK by its strength."""
    glow_cmyk = glow_cmyk or icc_cmyk('#3DDC84')
    root = ET.fromstring(svg_text)
    px_w = round(K.W / 25.4 * dpi); px_h = round(K.H / 25.4 * dpi)
    # 1) glow strength: render only the glow group, white on black
    glow_only = re.sub(r'<rect width="[0-9.]+" height="[0-9.]+" fill="(#0B0B0A|url\(#bgfront\))"/>', '', svg_text)
    body = glow_only[glow_only.index('</defs>') + 7:glow_only.rindex('</svg>')]
    keep = re.findall(r'<g transform="[^"]+">', body)
    gl = re.search(r'<g filter="url\(#glow2\)"[^>]*>.*?</g>', body, re.S).group(0)
    gl = gl.replace('#3ddc84', '#ffffff').replace('#3DDC84', '#ffffff')
    wrapper = keep[0] if keep else '<g>'
    glow_svg = svg_text[:svg_text.index('</defs>') + 7] + f'<rect width="{K.W}" height="{K.H}" fill="#000"/>' + wrapper + gl + '</g></svg>'
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'g.svg'); o = os.path.join(d, 'g.png')
        open(p, 'w').write(glow_svg)
        subprocess.run(['rsvg-convert', '-w', str(px_w), '-h', str(px_h), p, '-o', o], check=True)
        g = np.asarray(Image.open(o).convert('L'), dtype=np.float32) / 255.0
    # 2) radial gradient position (same geometry as #bgfront: cx 50 %, cy 46 %, r 62 % of the box diagonal-normalised size)
    yy, xx = np.mgrid[0:px_h, 0:px_w].astype(np.float32)
    cx, cy = 0.5 * px_w, 0.46 * px_h
    rr = 0.62 * math.sqrt((px_w ** 2 + px_h ** 2) / 2)
    t = np.clip(np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / rr, 0, 1)
    t = np.clip(t / 0.7, 0, 1)            # the SVG reaches the edge colour at 70 % of the radius
    base = [(1 - t) * center_cmyk[i] + t * edge_cmyk[i] for i in range(4)]
    a = np.clip(g * 0.9, 0, 1)            # the glow group's opacity .9
    out = [(1 - a) * base[i] + a * glow_cmyk[i] for i in range(4)]
    arr = np.stack([np.clip(ch, 0, 100) * 2.55 for ch in out], axis=-1).astype(np.uint8)
    return Image.fromarray(arr, 'CMYK')


# ---------------------------------------------------------------- pages
def set_boxes(c):
    b = K.BLEED * MM
    c.setTrimBox((b, b, (K.W - K.BLEED) * MM, (K.H - K.BLEED) * MM))
    c.setBleedBox((0, 0, K.W * MM, K.H * MM))


def draw_page(c, svg_text, pal, soft=None, uv_pred=None, overprint_k=None):
    set_boxes(c)
    if soft is not None:
        with tempfile.NamedTemporaryFile(suffix='.tif', delete=False) as tf:
            soft.save(tf.name, compression='tiff_lzw', dpi=(600, 600))
            c.drawImage(tf.name, 0, 0, width=K.W * MM, height=K.H * MM)
            os.unlink(tf.name)
    Drawer(c, pal, K.H, skip_filtered=True, skip_url_fills=True, overprint_k=overprint_k).run(svg_text)
    if uv_pred is not None and pal.variant == 'press':
        uv = CMYKColorSep(0, 1, 0, 0, spotName='Spot UV', density=1.0)    # shown magenta in viewers; it is a varnish plate
        Drawer(c, pal, K.H, skip_filtered=True, only=uv_pred, mask_color=uv).run(svg_text)


def uv_mask_pdf(path, svg_text, uv_pred, title):
    c = rl_canvas.Canvas(path, pagesize=(K.W * MM, K.H * MM))
    c.setTitle(title); c.setAuthor('PaperTrades.AI'); c.setCreator('Claude and Gemini, PaperTrades.AI card build')
    set_boxes(c)
    Drawer(c, Palette('cmyk'), K.H, skip_filtered=True, only=uv_pred, mask_color=CMYKColor(0, 0, 0, 1)).run(svg_text)
    c.showPage(); c.save()


def crop_marks_sheet(path, page_pngs, labels, margin_mm=14.0):
    """A proof sheet: each side with its trim marks and a slug line (for the printer and for checking)."""
    pw, ph = K.TRIM_W + 2 * margin_mm, K.TRIM_H + 2 * margin_mm
    c = rl_canvas.Canvas(path, pagesize=(pw * MM, ph * MM))
    c.setTitle('PaperTrades.AI business card: proof with crop marks')
    for png, label in zip(page_pngs, labels):
        ox = margin_mm - K.BLEED
        oy = margin_mm - K.BLEED
        c.drawImage(png, ox * MM, oy * MM, width=K.W * MM, height=K.H * MM)
        reg = CMYKColor(1, 1, 1, 1)
        c.setStrokeColor(reg); c.setLineWidth(0.25)
        x0, x1 = margin_mm, margin_mm + K.TRIM_W
        y0, y1 = margin_mm, margin_mm + K.TRIM_H
        off, ln = K.BLEED + 1.0, 6.0
        for x in (x0, x1):
            c.line(x * MM, (y0 - off) * MM, x * MM, (y0 - off - ln) * MM)
            c.line(x * MM, (y1 + off) * MM, x * MM, (y1 + off + ln) * MM)
        for y in (y0, y1):
            c.line((x0 - off) * MM, y * MM, (x0 - off - ln) * MM, y * MM)
            c.line((x1 + off) * MM, y * MM, (x1 + off + ln) * MM, y * MM)
        c.setFillColor(CMYKColor(0, 0, 0, 1)); c.setFont('Helvetica', 5)
        c.drawString(margin_mm * MM, (margin_mm - 9.5) * MM, label)
        c.showPage()
    c.save()
