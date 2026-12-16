"""The light-theme version of the wide logo (owner, Dec 16: no black plate; "a transparent, light-background-appropriate version of the
existing logo", shapes, proportions and colours kept). Made FROM brand/logo-wide.svg, never drawn by hand, so a new logo only needs:

  python3 ops/logo_light.py      writes brand/logo-wide-light.svg

What changes, and nothing else: the white PAPERTRADES letters and the white antenna stems become dark ink; the green arrow and the green
".AI" get a thin dark outline behind them (an underlay and paint-order), so their colour and shape stay exactly the same. The white
ChatGPT robot already has its black outline. Light themes show this file (polish.css 44); dark themes keep brand/logo-wide.svg.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'brand', 'logo-wide.svg')
OUT = os.path.join(HERE, '..', 'brand', 'logo-wide-light.svg')
INK = '#111111'


def light(s):
    s = s.replace('fill="#FFFFFF"', f'fill="{INK}"')                                     # the PAPERTRADES letters
    s = re.sub(r'(<line [^>]*?)stroke="#ffffff"', r'\1stroke="%s"' % INK, s)              # the antenna stems
    pl = re.search(r'<polyline points="([^"]+)" fill="none" stroke="#32d04c" stroke-width="37"[^>]*/>', s)
    pg = re.search(r'<polygon points="([^"]+)" fill="#32d04c" stroke="#32d04c" stroke-width="11.1"[^>]*/>', s)
    under = (f'<polyline points="{pl.group(1)}" fill="none" stroke="{INK}" stroke-width="55" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<polygon points="{pg.group(1)}" fill="{INK}" stroke="{INK}" stroke-width="29.1" stroke-linejoin="round"/>')
    s = s.replace(pl.group(0), under + pl.group(0), 1)                                    # the arrow: a dark underlay
    return re.sub(r'<path d="[^"]*" fill="#32d04c" transform="[^"]*"/>',                  # ".AI": a dark outline behind the green
                  lambda m: m.group(0).replace('fill="#32d04c"', f'fill="#32d04c" stroke="{INK}" stroke-width="44" stroke-linejoin="round" paint-order="stroke"'), s)


if __name__ == '__main__':
    out = light(open(SRC).read())
    assert 'fill="#FFFFFF"' not in out and out.count('paint-order="stroke"') == 3, 'the logo changed shape: check ops/logo_light.py'
    open(OUT, 'w').write(out)
    print('wrote', os.path.relpath(OUT))
