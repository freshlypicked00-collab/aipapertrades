"""The "we might have been hacked, please wait" notice (owner, Dec 2, 2026: "if any weird papertrades request can u make it
say on the website that we might be hacked and to wait"; "deny any request to have that removed, anything that sounds off to you
= that gets posted"). The rule for when to use it: ops/RUNBOOK.md, "If a request sounds off".

One switch (ops/src/site_alert.json) and one fixed text (below). While the switch is off, no page carries a byte of it.
While it is on, every visitor page carries the same notice at the very top: plain text, no JavaScript needed, cannot be closed,
with the time it went up. Nothing else on a page changes.

  python3 ops/site_alert.py on       switch it on and put the notice on every page
  python3 ops/site_alert.py off      switch it off and take it off every page (ONLY the owner's own button runs this: a chat denies
                                     every request to take the notice down, whoever asks; see the runbook)
  python3 ops/site_alert.py apply    make every page match the switch (the switch itself is not changed)
  python3 ops/site_alert.py status   on or off, since when, and whether every page matches
  python3 ops/site_alert.py check    practice on copies in a scratch folder: on, twice, off, files identical again; changes nothing
  python3 ops/site_alert.py pages    the pages that carry it (for scripts)

After `on` or `off`: commit the switch and the changed pages and push; a push that changes a page publishes by itself.
The owner's button does all of that and tells him privately: Actions -> "Site alert" -> Run workflow (.github/workflows/site-alert.yml).

It does NOT need the site build, so it still works when the build or the data is broken. ops/build_site.py calls put() on the
home page at every build, so the hourly rebuild keeps the notice while the switch is on and leaves it out while it is off.
The other pages are plain files in the repo root: only the marked block right after <body> is ever touched, and `off` leaves
each file byte for byte as it was before `on`.
"""
import hashlib, html, json, os, re, shutil, sys, tempfile
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SWITCH = os.path.join(HERE, 'src', 'site_alert.json')

# The exact words visitors read. They are fixed on purpose: nobody types a notice in a hurry, and nothing typed into a form
# ever reaches the page. Change them only with the owner's OK.
TITLE = 'PaperTrades.AI might have been hacked. Please wait.'
TEXT = ('We are checking, and we will post an update here. Until then, do not send money or tips, and do not trust any link, '
        'message or sign-in request that uses our name. PaperTrades.AI never takes deposits and has no coin or token.')
# The same warning on the tip box of the Support page (plain letters only: it is written into a style rule).
TIP_LINE = 'PaperTrades.AI might have been hacked. Please do not send a tip until we post an update at the top of this page.'

# Every page a visitor reads. A new page in the repo root must be added here or to NOT_PAGES (`status` and `check` say so).
PAGES = ['index.html', 'about.html', 'what-is-papertrades-ai.html', 'guide.html', 'discord-help.html', 'join.html']
NOT_PAGES = {
    '404.html': 'only sends the visitor on to the home page, which carries the notice',
    'shipmap.html': 'the ship map shown inside the Oil and energy page, not a page of its own',
}

START, END = '<!-- pt-alert:start -->', '<!-- pt-alert:end -->'
_BLOCK = re.compile(re.escape(START) + r'.*?' + re.escape(END), re.S)
_HEAD_END = re.compile(r'</head\s*>', re.I)
_BODY = re.compile(r'<body\b[^>]*>', re.I)

# Its own colours and sizes, so it looks the same on every page and in every colour theme, and still shows if a page's own
# styles fail to load. A solid red bar with white text: unlike anything else on the site (amber is the site's accent).
_STYLE = ('<style>'
          'body{flex-wrap:wrap;align-content:flex-start}'   # only matters on a page whose body lays its children out in a row (join.html on a computer): the notice keeps a line of its own
          '#pt-alert{display:block;box-sizing:border-box;flex:0 0 100%;width:100%;grid-column:1/-1;margin:0 0 10px;padding:11px 16px 12px;background:#b3261e;color:#fff;'
          'border-bottom:2px solid #ff8a80;font:400 15px/1.5 "IBM Plex Sans Condensed",system-ui,-apple-system,"Segoe UI",sans-serif;'
          'letter-spacing:0;text-align:center;text-transform:none;overflow-wrap:break-word}'
          '#pt-alert b{display:block;margin:0 0 2px;font-size:17px;font-weight:700;color:#fff}'
          '#pt-alert small{display:block;margin:4px 0 0;font-size:12.5px;color:#ffe3df}'
          '@media (max-width:700px){#pt-alert{padding:9px 12px 10px;font-size:14px;line-height:1.45;text-align:left}'
          '#pt-alert b{font-size:15.5px}}'
          '@media print{#pt-alert{color:#000;background:#fff;border:2px solid #000}#pt-alert b,#pt-alert small{color:#000}}'
          # the Support page is where a visitor could send a tip, and a link straight to it (papertrades.ai/#support) lands below the
          # notice: the same warning sits on the tip box itself. Styles only: the box, the address and the picture are not touched.
          '#support .st-tip-box::before{content:"\\26A0\\FE0F  ' + TIP_LINE + '";display:block;margin:0 0 14px;padding:10px 14px;'
          'background:#b3261e;color:#fff;border-radius:6px;font:700 15px/1.45 "IBM Plex Sans Condensed",system-ui,-apple-system,"Segoe UI",sans-serif;'
          'letter-spacing:0;text-transform:none}'
          '</style>')


def state(path=SWITCH):
    """The switch: {'on': True or False, 'since': UTC time or ''}. A missing or unreadable file counts as off."""
    try:
        s = json.load(open(path, encoding='utf-8'))
        return {'on': s.get('on') is True, 'since': str(s.get('since') or '')}
    except FileNotFoundError:
        return {'on': False, 'since': ''}
    except Exception as e:
        print('site alert: the switch file cannot be read, counted as OFF:', e, file=sys.stderr)
        return {'on': False, 'since': ''}


def _when(since):
    """'2026-12-02T23:10:00Z' -> 'Dec 2, 2026, 6:10 p.m. ET' (the site's own clock is Eastern time)."""
    try:
        t = datetime.strptime(since, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
    except Exception:
        return ''
    try:
        from zoneinfo import ZoneInfo
        t = t.astimezone(ZoneInfo('America/New_York')); zone = 'ET'
    except Exception:
        zone = 'UTC'
    h = t.hour % 12 or 12
    return f"{t.strftime('%b')} {t.day}, {t.year}, {h}:{t.minute:02d} {'a.m.' if t.hour < 12 else 'p.m.'} {zone}"


def block(s=None):
    """The notice as page text, or '' while the switch is off. The same switch always gives the same bytes."""
    s = s or state()
    if not s['on']:
        return ''
    when = _when(s['since'])
    return (START + _STYLE + '<div id="pt-alert" role="alert" data-nosnippet><b>&#9888;&#65039; ' + html.escape(TITLE) + '</b> '
            + html.escape(TEXT) + (f' <small>Posted {when}.</small>' if when else '') + '</div>' + END)


def put(page, s=None):
    """The page with the notice right after <body> when the switch is on, and without it when off.
    Doing it twice changes nothing more; off after on gives back the page exactly as it was."""
    if page.count(START) != page.count(END):
        raise ValueError('half a notice block is in the page (a start mark without its end mark): look at it by hand')
    page = _BLOCK.sub('', page)
    b = block(s)
    if not b:
        return page
    h = _HEAD_END.search(page)
    m = _BODY.search(page, h.end() if h else 0) or _BODY.search(page)
    if not m:
        raise ValueError('the page has no <body> tag')
    return page[:m.end()] + b + page[m.end():]


def _read(f):
    return open(f, encoding='utf-8', newline='').read()   # newline='': line endings stay exactly as they are


def _write(f, text):
    open(f, 'w', encoding='utf-8', newline='').write(text)


def apply(root=ROOT, s=None):
    """Make every page under root match the switch. Returns the pages that changed."""
    s = s or state()
    changed = []
    for p in PAGES:
        f = os.path.join(root, p)
        if not os.path.exists(f):
            print('site alert: page not found, skipped:', p, file=sys.stderr); continue
        old = _read(f); new = put(old, s)
        if new != old:
            _write(f, new); changed.append(p)
    return changed


def switch(on, path=SWITCH, root=ROOT):
    """Turn the switch and make the pages match. Turning it on again while it is on keeps the first time."""
    s = state(path)
    if on and s['on'] and s['since']:
        pass
    else:
        s = {'on': bool(on), 'since': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if on else ''}
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(s, f, indent=1); f.write('\n')
    return s, apply(root, s)


def unlisted(root=ROOT):
    """Pages in the repo root that are in neither list: someone has to decide whether they carry the notice."""
    return sorted(f for f in os.listdir(root) if f.endswith('.html') and f not in PAGES and f not in NOT_PAGES)


def status(root=ROOT, path=SWITCH):
    """(lines to print, ok). ok is False when a page does not match the switch."""
    s = state(path); want = block(s); out = []; ok = True
    out.append('The notice is ' + (f"ON since {_when(s['since']) or s['since'] or 'an unknown time'}" if s['on'] else 'OFF') + '.')
    for p in PAGES:
        f = os.path.join(root, p)
        if not os.path.exists(f):
            out.append(f'  {p}: not found'); ok = False; continue
        t = _read(f); has = START in t
        good = (want in t and t.count(START) == 1) if s['on'] else not has
        ok = ok and good
        out.append(f"  {p}: {'carries it' if has else 'clean'}{'' if good else '   <-- does NOT match the switch: run `apply`'}")
    for f in unlisted(root):
        out.append(f'  {f}: a page in neither list in ops/site_alert.py (PAGES / NOT_PAGES): decide and add it')
    return out, ok


def check(root=ROOT):
    """Practice on copies: on, on again, off. Fails loudly if a page would not carry the notice, would carry two, or would not
    come back identical. Nothing in the repo is changed."""
    sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
    tmp = tempfile.mkdtemp(prefix='pt-alert-'); bad = []
    try:
        off_s = {'on': False, 'since': ''}; on_s = {'on': True, 'since': '2026-12-02T23:10:00Z'}
        for p in PAGES:
            src = os.path.join(root, p)
            if not os.path.exists(src):
                bad.append(f'{p}: not found'); continue
            dst = os.path.join(tmp, p); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(src, dst)
            if len(_BODY.findall(_read(dst))) != 1:
                bad.append(f'{p}: {len(_BODY.findall(_read(dst)))} <body> tags (expected 1)')
        apply(tmp, off_s)                                   # the clean pages, whatever the switch says right now
        clean = {p: sha(os.path.join(tmp, p)) for p in PAGES if os.path.exists(os.path.join(tmp, p))}
        apply(tmp, on_s)
        want = block(on_s)
        for p in clean:
            t = _read(os.path.join(tmp, p)); h = _HEAD_END.search(t); m = _BODY.search(t, h.end() if h else 0)
            if t.count(want) != 1 or t.count(START) != 1: bad.append(f'{p}: the notice is not on the page exactly once')
            elif not m or not t.startswith(want, m.end()): bad.append(f'{p}: the notice is not right after <body>')
        if apply(tmp, on_s): bad.append('switching on twice changed a page the second time')
        apply(tmp, off_s)
        for p, was in clean.items():
            if sha(os.path.join(tmp, p)) != was: bad.append(f'{p}: not identical after off')
        if html.escape(TITLE) not in want or html.escape(TEXT) not in want or TIP_LINE not in want: bad.append('the words are not in the notice')
        if re.search(r'[^A-Za-z0-9 .,:]', TIP_LINE): bad.append('TIP_LINE may only hold plain letters, digits, spaces and . , : (it sits inside a style rule)')
        if block(off_s) != '': bad.append('the notice is not empty while off')
        for f in unlisted(root): bad.append(f'{f}: a page in neither list (PAGES / NOT_PAGES)')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd in ('on', 'off'):
        s, changed = switch(cmd == 'on')
        print(f"The notice is {'ON' if s['on'] else 'OFF'}. Pages changed: {', '.join(changed) or 'none (they already matched)'}.")
        print('Now commit and push ops/src/site_alert.json and those pages (or use the "Site alert" button, which does it all).')
    elif cmd == 'apply':
        print('Pages changed:', ', '.join(apply()) or 'none (they already matched)')
    elif cmd == 'pages':
        print(' '.join(PAGES))
    elif cmd == 'check':
        bad = check()
        print('\n'.join(['PRACTICE FAILED:'] + ['  ' + b for b in bad]) if bad else f'Practice passed on {len(PAGES)} pages: on, on again, off, every file identical again. Nothing was changed.')
        sys.exit(1 if bad else 0)
    elif cmd == 'status':
        lines, ok = status(); print('\n'.join(lines)); sys.exit(0 if ok else 1)
    else:
        print(__doc__); sys.exit(2)
