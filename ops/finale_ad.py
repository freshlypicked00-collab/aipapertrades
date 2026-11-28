"""The Season 1 finale commercial (owner, Sat Nov 28, 2026: "congratulate Gemini on its winnings ... congratulate all the AIs ... go
over this month in a quick nice video ... good at grabbing people we haven't already got ... we're going to be boosting this ... talk
to GPT and Gemini ... you all need to agree on the video, every scene").

Scenes and script: Claude's concept first, then agreed with Gemini and ChatGPT (ops/review/finale-ad-r1-nov28.json, -r1b-, and the
rounds after them). Each AI's spoken line is its own words. The pictures are drawn by ops/finale_ad.html (the site's own robot
mascots, the party look of the finale site) and filmed frame by frame with headless Chrome; the voice lines come from voice.yml
(ops/voice/<name>.json); music and sounds are our own (ops/ad_audio.py).

EVERY NUMBER IS READ FROM data.json (the public record) AND CHECKED: the render stops if one no longer matches what the video says.
Run `python3 ops/build_site.py ops/src .` first so data.json is the newest record. The final cut needs the final record
(--final refuses to render while the record still says the race is live or a bet is being added).

  python3 ops/finale_ad.py finale-ad-v1 [--stills 1.2,5.0,...] [--fake] [--scenes hook,race] [--final] [--review] [--out social/ads]
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import discord_ad as DA  # noqa: E402  (voice timing helpers and the sound mix's building blocks)
import ad_audio as AA  # noqa: E402
import yt_short  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 48000
NY = ZoneInfo('America/New_York')
TEN = ['Stocks', 'Crypto', 'China', 'Metals', 'Energy', 'Options', 'Currencies', 'Safe', 'Sports', 'Predictions']
LABEL = {'Stocks': 'Stocks', 'Crypto': 'Crypto', 'China': 'China stocks', 'Metals': 'Metals', 'Energy': 'Oil and energy', 'Options': 'Options',
         'Currencies': 'Currencies', 'Safe': 'Play it safe', 'Sports': 'Sports', 'Predictions': 'Prediction markets'}
NAME = {'claude': 'Claude', 'gemini': 'Gemini', 'chatgpt': 'ChatGPT'}
START_AT = '2026-10-28T17:45:00Z'   # the restart every race is measured from (1:45 p.m. ET)
END_AT = '2026-11-28T21:00:00Z'     # the finish (4:00 p.m. ET)
GAP_AFTER = {'01': 0.20, '02': 0.22, '03': 0.18, '04': 0.24, '05': 0.30, '06': 1.30, '06b': 0.22, '06c': 0.26, '07': 0.50, '08': 0.36, '09': 0.36, '10': 0.32}   # after 06 the month's chart draws
TEMPO = {'01': 1.08, '02': 1.12, '03': 1.12, '04': 1.03, '05': 1.0, '06': 1.0, '06b': 1.06, '06c': 1.25, '07': 1.15, '08': 1.0, '09': 1.03, '10': 1.03, '11': 1.14}   # a commercial's pace (pitch kept)
END_HOLD = 2.1
HOLD = {}   # {'line id': ('word', seconds)}: a breath cut into a line before that word (not used: the result is spoken in three lines)
BPM = 120
SCENES = ['hook', 'race', 'trade', 'chart', 'ring', 'speak', 'end']


class Fail(Exception):
    pass


def money(v, cur='C$', sign=False):
    s = f'{abs(round(v)):,}'
    return (('+' if v >= 0 else '−') if sign else ('−' if v < 0 else '')) + cur + s


def et(iso, fmt='%b %-d, %-I:%M %p'):
    t = datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(NY)
    return t.strftime(fmt).replace('AM', 'a.m.').replace('PM', 'p.m.')


def ts(iso):
    return datetime.fromisoformat(iso.replace('Z', '+00:00')).timestamp()


# ================================================================ the facts, from the public record
def facts(d, final=False):
    st = d.get('standings')
    if not isinstance(st, list) or len(st) != 3:
        raise Fail('no overall standings in data.json')
    st = sorted(st, key=lambda r: -r['profit'])
    order = [r['id'] for r in st]
    if order != ['gemini', 'claude', 'chatgpt']:
        raise Fail(f'the overall order is {order}: the script names Gemini first, Claude second, ChatGPT third')
    prof = {r['id']: float(r['profit']) for r in st}
    if not (prof['gemini'] > 50000):
        raise Fail('Gemini is no longer "up more than fifty thousand dollars"')
    if not (prof['claude'] < 0 and prof['chatgpt'] < 0):
        raise Fail('"Only one made money" is no longer true')
    leads = {r['id']: list(r.get('leads') or []) for r in st}
    if [len(leads[k]) for k in ('gemini', 'claude', 'chatgpt')] != [4, 4, 2]:
        raise Fail(f'races finished first changed: {leads}')
    if sorted(leads['chatgpt']) != ['Metals', 'Oil and energy']:
        raise Fail(f"ChatGPT's first places changed: {leads['chatgpt']}")
    # the same totals, rebuilt race by race (China in US$, converted at the record's latest rate, as the site does)
    es = d['exp_standings']; fx = float(d['fx_meta'][0]['usdcad'])
    for ai in order:
        tot = sum((next(r for r in es[e] if r['id'] == ai)['profit']) * (fx if e == 'China' else 1) for e in TEN)
        if abs(tot - prof[ai]) > 1.0:
            raise Fail(f"{ai}: the ten races add up to {tot:.2f}, the standings say {prof[ai]}")
    races = []
    for e in TEN:
        rows = sorted(es[e], key=lambda r: -r['profit'])
        races.append({'k': e, 'name': LABEL[e], 'first': rows[0]['id'], 'profit': rows[0]['profit'], 'cur': 'US$' if e == 'China' else 'C$'})
        if LABEL[e] not in leads[rows[0]['id']]:
            raise Fail(f'{e}: the race table and the standings disagree on who is first')
    risk = (d.get('risk') or [{}])[0]
    if (risk.get('order') or [None])[0] != 'gemini' or (risk.get('order_wins') or [None])[0] != 'gemini':
        raise Fail('Gemini is no longer first for the risk score both ways')
    # the moves: every trade and every bet of the three AIs in the ten races
    rt = [t for t in d['rivals_trades'] if t['experiment'] in TEN]
    n_tr = sum(1 for t in rt if t['action'] in ('Buy', 'Sell', 'Short', 'Cover')) + len(d['trades'])
    n_bet = sum(1 for t in rt if t['action'] == 'Bet') + len(d['bets'])
    moves = n_tr + n_bet
    if moves < 600:
        raise Fail(f'only {moves} moves on record')
    # the biggest single win in the ten races: Gemini's NVDA puts
    T = {t['tx']: t for t in d['rivals_trades'] if t.get('tx')}
    b1, b2, s1 = T.get('G-OPT-032'), T.get('G-OPT-033'), T.get('G-OPT-034')
    for b in (b1, b2):
        if not b or b['model'] != 'gemini' or b['experiment'] != 'Options' or b['action'] != 'Buy' or b['name'] != 'NVDA Nov 20 $170 put':
            raise Fail('G-OPT-032/033 are not Gemini buying NVDA Nov 20 $170 puts')
    if not s1 or s1['action'] != 'Sell' or s1['name'] != 'NVDA Nov 20 $170 put' or abs(float(s1['qty']) - float(b1['qty']) - float(b2['qty'])) > 1e-6:
        raise Fail('G-OPT-034 is not the sale of those puts')
    put_in = float(b1['amount']) + float(b2['amount']); sold = float(s1['amount']); pnl = float(s1['pnl'])
    if abs((sold - put_in) - pnl) > 1.0:
        raise Fail('the sale, the cost and the profit of the NVDA puts do not add up')
    if not (17000 < put_in < 18000 and 57000 < sold < 58000):
        raise Fail(f'the NVDA trade is not "over seventeen thousand" / "over fifty-seven thousand": {put_in:.2f}, {sold:.2f}')
    best = max((float(t.get('pnl') or 0), t.get('tx')) for t in d['rivals_trades'] if t['experiment'] in TEN)
    cl_best = max([float(b.get('result_cad') or 0) for b in d['bets']] + [float(t.get('pnl_cad') or t.get('pnl') or 0) for t in d['trades']])
    if best[1] != 'G-OPT-034' or cl_best >= pnl:
        raise Fail(f'G-OPT-034 is no longer the biggest single win in the ten races ({best}, Claude best {cl_best})')
    grades = [g for g in d['peer_grades'] if g.get('grader') == 'claude' and g.get('model') == 'gemini' and g.get('experiment') == 'Options'
              and g.get('decision_at') in (b1['at'], b2['at'])]
    if len(grades) != 2 or any(g['grade'] != 'C' for g in grades) or any(ts(g['at']) >= ts(s1['at']) for g in grades):
        raise Fail("Claude's grades of G-OPT-032/033 are not two Cs given before the sale")
    if ts(s1['at']) - ts(b1['at']) > 24 * 3600 or et(s1['at'], '%-d') != str(int(et(b1['at'], '%-d')) + 1) or 'a.m.' not in et(s1['at']):
        raise Fail('the sale was not "the next morning"')
    phase = ((d.get('finale') or [{}])[0] or {}).get('phase') or 'live'
    if final and phase != 'final':
        raise Fail(f'the record is not final yet (phase: {phase}); the final cut waits for it')
    return {'phase': phase, 'order': order, 'profit': prof, 'leads': leads, 'races': races, 'moves': moves, 'trades': n_tr, 'bets': n_bet,
            'buy': [{'tx': b['tx'], 'at': et(b['at']) + ' ET', 'amount': float(b['amount'])} for b in (b1, b2)],
            'put_in': put_in, 'sold': sold, 'pnl': pnl, 'sale': {'tx': s1['tx'], 'at': et(s1['at']) + ' ET'}, 'put': b1['name'],
            'refreshed': (d.get('meta') or [{}])[0].get('refreshed_at')}


def check_script(script, F):
    """The voice says only what the record says."""
    txt = {ln['id']: ln['text'] for ln in script['lines']}
    need = {'01': 'Only one made money', '03': 'over seventeen thousand dollars of pretend money', '04': 'graded that trade a C',
            '05': 'over fifty-seven thousand', '06': 'thirty-two days', '06b': 'Third place, ChatGPT. Second, Claude', '06c': 'the winner of Season One',
            '07': 'more than fifty thousand dollars, in pretend money'}
    for k, v in need.items():
        if v not in txt.get(k, ''):
            raise Fail(f'line {k} no longer says "{v}"')
    for ln in script['lines']:
        if 'cap' in ln and len(ln['cap'].split()) != len(ln['text'].split()):
            raise Fail(f'line {ln["id"]}: the caption form must have as many words as the spoken line')


def series(d, n=240):
    """Each AI's total profit across the ten races through the month (C$; China converted at the record's latest rate), on n even steps."""
    fx = float(d['fx_meta'][0]['usdcad'])
    rows = {ai: {e: [] for e in TEN} for ai in NAME}
    for r in d['rivals_history']:
        if r['experiment'] in TEN and r['model'] in rows:
            rows[r['model']][r['experiment']].append((ts(r['at']), float(r['value'])))
    for r in d['history']:
        if r['portfolio'] in TEN:
            rows['claude'][r['portfolio']].append((ts(r['at']), float(r['value'])))
    t0, t1 = ts(START_AT), ts(END_AT)
    last = max(max(v[-1][0] for v in sorted_.values()) for sorted_ in ({e: sorted(x) for e, x in rr.items()} for rr in rows.values()))
    t1 = min(t1, last) if last > t0 else t1
    grid = np.linspace(t0, t1, n)
    out = {}
    for ai, rr in rows.items():
        tot = np.zeros(n)
        for e, pts in rr.items():
            pts = sorted(pts)
            tt = np.array([p[0] for p in pts]); vv = np.array([p[1] for p in pts])
            idx = np.searchsorted(tt, grid, side='right') - 1
            val = np.where(idx >= 0, vv[np.clip(idx, 0, len(vv) - 1)], 100000.0)
            tot += (val - 100000.0) * (fx if e == 'China' else 1)
        out[ai] = [round(float(x), 1) for x in tot]
    return {'t0': t0, 't1': t1, 'pts': out}


# ================================================================ the voice timeline
def word_times(text, tok_norm):
    """Start time of every word of the spoken line (the timing helper works on normalised tokens: 'thirty-two' is two of them)."""
    words = text.split(); out = []; i = 0
    for w in words:
        k = len(yt_short.norm(w))
        out.append(tok_norm[min(i, len(tok_norm) - 1)] if tok_norm else 0.0)
        i += k
    return out


_WORDS = {}


def timeline(script, vdir, words, fake=False):
    lines, t = [], 0.14
    for ln in script['lines']:
        nw = len(ln['text'].split())
        if fake:   # before the voice exists: about 2.9 words a second
            dur = nw / 2.9 + 0.25; x = np.zeros(int(dur * SR), np.float32); wt = list(np.linspace(0, dur * 0.93, nw))
            env = np.clip(0.55 + 0.45 * np.sin(np.arange(int(dur * FPS) + 1) * 1.9), 0, 1)
        else:
            f_ = TEMPO.get(ln['id'], 1.0)
            take = ln.get('take') or script['name']   # a line can use a second take, recorded under another name
            vd = os.path.join(os.path.dirname(os.path.dirname(vdir)), take, 'gemini')
            if take not in _WORDS:
                try:
                    _WORDS[take] = json.load(open(os.path.join(vd, 'words.json')))
                except Exception:
                    _WORDS[take] = {}
            src = DA.tempo_wav(f'{vd}/{ln["id"]}.wav', f_, f'/tmp/finale_ad/{script["name"]}/vo/{take}-{ln["id"]}-{f_}.wav')
            x, cut = DA.trim(DA.read_wav(src))
            dur = len(x) / SR
            wl = [[w_, a_ / f_, b_ / f_] for w_, a_, b_ in (_WORDS[take].get(ln['id']) or [])]
            wt = word_times(ln['text'], yt_short.token_times(ln['text'], wl, dur, cut))
            env = DA.envelope(x)
        if ln['id'] in HOLD:   # a breath inside the line (the chart draws in it): the voice is cut at its quietest point before the word
            wd, gap = HOLD[ln['id']]
            idx = [i for i, w in enumerate(ln['text'].split()) if w.lower().startswith(wd)][0]
            k = int(max(0.0, wt[idx] - 0.08) * SR)
            if not fake:
                hop = int(0.01 * SR); lo = max(hop, int((wt[idx] - 0.30) * SR)); hi = min(len(x) - hop, int((wt[idx] + 0.02) * SR))
                cand = [(float(np.sqrt(np.mean(x[c - hop:c + hop] ** 2))), c) for c in range(lo, hi, hop)]
                quiet, k = min(cand)
                if quiet > 0.03:
                    print(f'  warning: line {ln["id"]} is not quiet where it is cut before "{wd}" (level {quiet:.3f}); listen to it')
                fade = int(0.012 * SR); x = x.copy(); x[k - fade:k] *= np.linspace(1, 0, fade); x[k:k + fade] *= np.linspace(0, 1, fade)
            x = np.concatenate([x[:k], np.zeros(int(gap * SR), np.float32), x[k:]])
            wt = [v if i < idx else v + gap for i, v in enumerate(wt)]
            if fake:
                e0 = int(k / SR * FPS); env = np.concatenate([env[:e0], np.zeros(int(gap * FPS)), env[e0:]])
            else:
                env = DA.envelope(x)
            dur += gap
        cap = (ln.get('cap') or ln['text']).split()
        lines.append({**ln, 'x': x, 'start': t, 'dur': dur, 'wt': [float(v) for v in wt], 'capw': cap, 'env': env})
        t += dur + GAP_AFTER.get(ln['id'], 0.3)
    total = lines[-1]['start'] + lines[-1]['dur'] + END_HOLD
    by = {ln['id']: ln for ln in lines}
    if not fake:   # the takes were recorded at different levels: bring every line to the same loudness (the ring announcer a touch up)
        rms = {ln['id']: float(np.sqrt(np.mean(ln['x'][np.abs(ln['x']) > 0.02] ** 2))) for ln in lines}
        tgt = float(np.median(list(rms.values())))
        for ln in lines:
            g = max(0.6, min(1.9, tgt / max(1e-4, rms[ln['id']]))) * (1.12 if ln['id'] in ('06b', '06c', '07') else 1.0)
            ln['x'] = np.clip(ln['x'] * g, -1, 1).astype(np.float32)

    def at(lid, word, nth=0):
        ln = by[lid]; hits = [i for i, w in enumerate(ln['text'].split()) if w.lower().strip('.,:;!?…').startswith(word.lower())]
        return ln['start'] + ln['wt'][hits[nth]]
    cut = {'race': by['02']['start'] - 0.14, 'trade': by['03']['start'] - 0.16, 'chart': by['06']['start'] - 0.20,
           'ring': by['06b']['start'] - 0.34, 'speak': by['08']['start'] - 0.26, 'end': by['11']['start'] - 0.22}
    edges = [0.0] + [cut[k] for k in SCENES[1:]] + [total]
    scenes = [{'id': k, 's0': edges[i], 's1': edges[i + 1]} for i, k in enumerate(SCENES)]
    marks = {'verse': by['02']['start'] - 0.05, 'build': by['06c']['start'] - 0.2, 'drop': by['07']['start'] + 0.02, 'outro': by['11']['start'] - 0.1}
    return lines, scenes, total, marks, at


def page_data(name, F, S, lines, scenes, total):
    return {'name': name, 'fps': FPS, 'total': total, 'facts': F, 'series': S, 'scenes': scenes,
            'lines': [{'id': ln['id'], 'who': ln.get('who', 'narrator'), 'text': ln['text'], 'cap': ln['capw'], 'start': round(ln['start'], 4),
                       'dur': round(ln['dur'], 4), 'wt': [round(v, 4) for v in ln['wt']], 'env': [round(float(v), 3) for v in ln['env']]} for ln in lines]}


# ================================================================ sound
def mix_audio(lines, total, marks, at, out_wav):
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32)
    for ln in lines:
        s = int(ln['start'] * SR); x = ln['x'] * 0.95
        voice[s:s + len(x)] += x[:max(0, n - s)]
    fx = np.zeros(n, np.float32)
    by = {ln['id']: ln for ln in lines}

    def put(name, t, vol=1.0, seed=7):
        y = AA.sfx(name, seed) * vol; s = int(t * SR)
        if s < 0:
            y = y[-s:]; s = 0
        if s < n:
            fx[s:s + len(y)] += y[:max(0, n - s)]
    put('impact', 0.0, 0.85)
    for i in range(3):
        put('pop', 0.16 + 0.11 * i, 0.8)
    put('impact', at('01', 'Only') - 0.02, 0.7); put('stamp', at('01', 'one') + 0.02, 0.6)
    s2 = by['02']['start']
    put('whoosh', s2 - 0.22, 0.7)
    for i, wd in enumerate(('Claude', 'Gemini', 'ChatGPT')):
        put('ping' if i < 2 else 'ping2', at('02', wd) + 0.02, 0.75)
    for i in range(10):
        put('tick', at('02', 'Ten') + 0.04 + i * 0.085, 0.75)
    put('pop', at('02', 'Every') + 0.02, 0.9)
    s3 = by['03']['start']
    put('whip', s3 - 0.22, 0.9); put('pop', at('03', 'Gemini') + 0.02, 0.7); put('tick', at('03', 'seventeen'), 0.9); put('tick', at('03', 'Nvidia'), 0.9)
    put('stamp', at('04', 'C') + 0.02, 1.0); put('impact', at('04', 'C') + 0.02, 0.5)
    put('whoosh', by['05']['start'] - 0.18, 0.6)
    for i in range(8):
        put('tick', at('05', 'worth') + i * 0.07, 0.6)
    put('ching', at('05', 'fifty') + 0.05, 1.0)
    put('whip', by['06']['start'] - 0.2, 0.8)
    put('whoosh', by['06b']['start'] - 0.36, 0.8); put('impact', at('06b', 'Third') - 0.02, 0.6)
    put('impact', at('06b', 'Second') - 0.02, 0.6)
    for i in range(12):   # a rising tick under "And the winner of Season One..."
        put('tick', by['06c']['start'] + i * (by['07']['start'] - by['06c']['start']) / 12, 0.45 + 0.04 * i)
    put('riser', by['07']['start'] - 2.0, 0.8)
    d0 = by['07']['start']
    put('impact', d0, 1.0); put('ching', d0 + 0.06, 1.0)
    for i in range(7):
        put('pop', d0 + 0.10 + 0.07 * i, 0.55 + 0.05 * (i % 3), seed=11 + i)
    for lid in ('08', '09', '10'):
        put('whoosh', by[lid]['start'] - 0.24, 0.55); put('pop', by[lid]['start'] - 0.02, 0.6)
    s11 = by['11']['start']
    put('whoosh', s11 - 0.24, 0.7); put('ping', at('11', 'PaperTrades'), 0.8); put('ping2', at('11', 'subscribe'), 0.8); put('ching', at('11', 'Season') + 0.3, 0.6)
    music = AA.score(total + 0.5, marks, seed='finale-ad', bpm=BPM)
    m = np.zeros((n, 2), np.float32); m[:min(n, len(music))] = music[:n]
    env = np.convolve(np.abs(voice), np.ones(int(0.2 * SR)) / (0.2 * SR), 'same')
    duck = np.clip(1 - env * 9.0, 0.25, 1.0)
    duck = np.convolve(duck, np.ones(int(0.08 * SR)) / (0.08 * SR), 'same')
    stx = m * (0.50 * duck)[:, None] + voice[:, None] + (fx * 0.72)[:, None]
    stx = stx[:int(total * SR)]
    k = int(0.5 * SR); stx[-k:] *= np.linspace(1, 0, k)[:, None] ** 2
    stx *= 0.86 / max(1e-6, np.abs(stx).max())   # about -1 dB true peak
    AA.write_wav(out_wav, stx)
    return out_wav


# ================================================================ filming
CHROME = shutil.which('google-chrome') or shutil.which('chromium') or shutil.which('chromium-browser')
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', str(FPS * 2), '-movflags', '+faststart']


def _page(pw, data):
    b = pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--force-color-profile=srgb', '--font-render-hinting=none'])
    pg = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=1)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script('window.AD = ' + json.dumps(data) + ';')
    pg.goto('file://' + os.path.join(HERE, 'finale_ad.html'))
    pg.wait_for_function('window.READY === true', timeout=60000)
    if errs:
        raise Fail('the page has an error: ' + errs[0])
    return b, pg, errs


def _film(job):
    """One scene: every frame is drawn by the page at its exact time and piped to one encoder (one file per scene)."""
    data, sc, out = job
    from playwright.sync_api import sync_playwright
    f0, f1 = int(round(sc['s0'] * FPS)), int(round(sc['s1'] * FPS))
    tmp = out[:-4] + '.part.mp4'
    with sync_playwright() as pw:
        b, pg, errs = _page(pw, data)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-'] + ENC + [tmp],
                              stdin=subprocess.PIPE)
        for fi in range(f0, f1):
            pg.evaluate(f'window.seek({fi / FPS:.5f})')
            ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close()
        if ff.wait() != 0 or errs:
            raise Fail(f'scene {sc["id"]} failed: {errs[:1]}')
        b.close()
    os.replace(tmp, out)
    return sc['id'], f1 - f0


def stills(data, times, out_dir):
    from playwright.sync_api import sync_playwright
    os.makedirs(out_dir, exist_ok=True); made = []
    with sync_playwright() as pw:
        b, pg, errs = _page(pw, data)
        for t in times:
            pg.evaluate(f'window.seek({t:.4f})')
            p = os.path.join(out_dir, f'still-{t:06.2f}.png'); pg.screenshot(path=p); made.append(p)
        if errs:
            raise Fail('the page has an error: ' + errs[0])
        b.close()
    return made


def sheet(paths, out, cols=4, w=360):
    from PIL import Image
    ims = [Image.open(p).convert('RGB') for p in paths]
    h = int(w * H / W); rows = math.ceil(len(ims) / cols)
    s = Image.new('RGB', (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8), (30, 30, 30))
    for i, im in enumerate(ims):
        s.paste(im.resize((w, h), Image.LANCZOS), (8 + (i % cols) * (w + 8), 8 + (i // cols) * (h + 8)))
    s.save(out, quality=88)
    return out


def build(name, out_dir='social/ads', fake=False, final=False, only=None, still_times=None, review=False, workers=2):
    script = json.load(open(os.path.join(HERE, 'voice', name + '.json')))
    d = json.load(open(os.path.join(ROOT, 'data.json')))
    F = facts(d, final=final)
    check_script(script, F)
    vdir = os.path.join(ROOT, 'social', 'voice', name, 'gemini')
    words = {}
    if not fake:
        if not all(os.path.exists(os.path.join(ROOT, 'social', 'voice', ln.get('take') or name, 'gemini', ln['id'] + '.wav')) for ln in script['lines']):
            raise Fail('no voice lines yet (run voice.yml, or use --fake for a silent layout pass)')
        try:
            words = json.load(open(os.path.join(vdir, 'words.json')))
        except Exception:
            words = {}
    lines, scenes, total, marks, at = timeline(script, vdir, words, fake=fake)
    data = page_data(name, F, series(d), lines, scenes, total)
    work = f'/tmp/finale_ad/{name}'
    os.makedirs(work, exist_ok=True)
    json.dump(data, open(os.path.join(work, 'page.json'), 'w'))
    print(f'{name}: {total:.2f} s, phase {F["phase"]}, scenes ' + ', '.join(f'{s["id"]} {s["s0"]:.2f}' for s in scenes))
    if still_times is not None:
        ts_ = still_times or [round((s['s0'] + s['s1']) / 2, 2) for s in scenes]
        return stills(data, ts_, os.path.join(work, 'stills'))
    jobs = [(data, sc, os.path.join(work, f'scene-{sc["id"]}.mp4')) for sc in scenes if not only or sc['id'] in only]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for sid, nfr in ex.map(_film, jobs):
            print(f'  filmed {sid}: {nfr} frames ({time.time() - t0:.0f} s)')
    lst = os.path.join(work, 'concat.txt')
    open(lst, 'w').write(''.join(f"file 'scene-{sc['id']}.mp4'\n" for sc in scenes))
    silent = os.path.join(work, 'silent.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', silent], check=True)
    wav = mix_audio(lines, total, marks, at, os.path.join(work, 'mix.wav'))
    os.makedirs(os.path.join(ROOT, out_dir), exist_ok=True)
    out = os.path.join(ROOT, out_dir, name + ('' if F['phase'] == 'final' else '-draft') + '.mp4')
    tmp = out[:-4] + '.part.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, out)
    print('wrote', out, f'({os.path.getsize(out) / 1e6:.1f} MB)')
    if review:   # a small copy the other AIs can be sent, and frame sheets of every scene
        rv = os.path.join(HERE, 'review', 'video'); os.makedirs(rv, exist_ok=True)
        small = os.path.join(rv, name + '-review.mp4')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-vf', 'scale=540:960', '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-c:a', 'aac', '-b:a', '96k',
                        '-movflags', '+faststart', small], check=True)
        print('review copy', small, f'({os.path.getsize(small) / 1e6:.1f} MB)')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--out', default='social/ads'); ap.add_argument('--fake', action='store_true')
    ap.add_argument('--final', action='store_true'); ap.add_argument('--scenes', default=''); ap.add_argument('--stills', default=None)
    ap.add_argument('--review', action='store_true'); ap.add_argument('--workers', type=int, default=2)
    a = ap.parse_args()
    try:
        r = build(a.name, a.out, fake=a.fake, final=a.final, only=[s for s in a.scenes.split(',') if s] or None,
                  still_times=None if a.stills is None else [float(x) for x in a.stills.split(',') if x], review=a.review, workers=a.workers)
        if isinstance(r, list):
            print('\n'.join(r))
    except Fail as e:
        sys.exit('STOPPED: ' + str(e))
