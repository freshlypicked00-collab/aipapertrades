"""Ask Gemini and ChatGPT a question that is NOT a trading turn (feedback, code review); nothing in their books changes.

- ops/ask.txt: the question. ops/ask_files.txt (optional): repo files to attach, one path per line.
- First runs a short live diagnostic of each AI's web search and the OpenRouter credit left, saved to ops/review/diag.json.
- The answers are saved to ops/review/<ASK_NAME or 'answers'>.json (committed by the workflow) and printed as notices.
Both AIs are asked at the same time, so a long review fits in the job's time limit.
"""
import json, os, sys, textwrap, threading, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rivals as R

R.MODEL_TIMEOUT = 900   # a long review can take several minutes
NAME = os.environ.get('ASK_NAME') or 'answers'
os.makedirs('ops/review', exist_ok=True)


def keys():
    out = {}
    if os.environ.get('GEMINI_API_KEY'):
        out['gemini'] = ('gemini', os.environ['GEMINI_API_KEY'])
    if os.environ.get('OPENAI_API_KEY'):
        out['chatgpt'] = ('openai', os.environ['OPENAI_API_KEY'])
    elif os.environ.get('OPENROUTER_API_KEY'):
        out['chatgpt'] = ('openrouter', os.environ['OPENROUTER_API_KEY'])
    return out


def gemini(key, model, prompt, search):
    # Nov 28 (owner: "I want you guys to watch the video over and agree"): a .mp4 in the attachment list goes to Gemini as a video file
    # (it watches and hears it; sampled at VIDEO_FPS frames a second, and at the API's own rate if that setting is refused).
    # ChatGPT cannot take video files through OpenRouter: it reviews the frame sheets attached as pictures.
    imgs = [{'inline_data': {'mime_type': m, 'data': d}} for _, m, d in globals().get('IMAGES', [])]
    vids = globals().get('VIDEOS', [])

    def call(fps):
        vp = [dict({'inline_data': {'mime_type': 'video/mp4', 'data': d}}, **({'video_metadata': {'fps': fps}} if fps else {})) for _, d in vids]
        body = {'contents': [{'role': 'user', 'parts': vp + [{'text': prompt}] + imgs}]}
        if search:
            body['tools'] = [{'google_search': {}}]
        return R.get_json(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}',
                          {'Content-Type': 'application/json'}, json.dumps(body).encode(), timeout=R.MODEL_TIMEOUT)
    try:
        j = call(VIDEO_FPS if vids else 0)
    except urllib.error.HTTPError as e:
        if not vids or e.code != 400:
            raise
        j = call(0)
    cand = j['candidates'][0]
    gm = cand.get('groundingMetadata') or {}
    text = ''.join(p.get('text', '') for p in cand.get('content', {}).get('parts', []))
    return text, {'queries': gm.get('webSearchQueries', []), 'chunks': len(gm.get('groundingChunks', [])),
                  'finish': cand.get('finishReason'), 'usage': j.get('usageMetadata')}


def openrouter(key, model, prompt, variant='plugin', effort=None, max_tokens=None):
    hdr = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json', 'HTTP-Referer': R.SITE, 'X-Title': 'Paper Trades'}
    _im = globals().get('IMAGES', [])
    body = {'model': model, 'messages': [{'role': 'user', 'content': prompt if not _im else [{'type': 'text', 'text': prompt}] + [{'type': 'image_url', 'image_url': {'url': f'data:{m};base64,{d}'}} for _, m, d in _im]}]}
    if variant == 'plugin':
        body['plugins'] = [{'id': 'web', 'max_results': 6}]
    elif variant == 'online':
        body['model'] = model + ':online'
    elif variant == 'options':
        body['web_search_options'] = {'search_context_size': 'medium'}
    if effort:
        body['reasoning'] = {'effort': effort}
    if max_tokens:
        body['max_tokens'] = int(max_tokens)
    j = R.get_json('https://openrouter.ai/api/v1/chat/completions', hdr, json.dumps(body).encode(), timeout=R.MODEL_TIMEOUT)
    msg = j['choices'][0]['message']
    ann = msg.get('annotations') or []
    return msg.get('content') or '', {'annotations': len(ann), 'urls': [a.get('url_citation', {}).get('url') for a in ann][:5],
                                      'usage': j.get('usage'), 'model': j.get('model'), 'provider': j.get('provider')}


def openai(key, model, prompt, search=True):
    _im = globals().get('IMAGES', [])
    body = {'model': model, 'input': prompt if not _im else [{'role': 'user', 'content': [{'type': 'input_text', 'text': prompt}] + [{'type': 'input_image', 'image_url': f'data:{m};base64,{d}'} for _, m, d in _im]}]}
    if search:
        body['tools'] = [{'type': 'web_search'}]
    j = R.get_json('https://api.openai.com/v1/responses', {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'},
                   json.dumps(body).encode(), timeout=R.MODEL_TIMEOUT)
    out, urls, calls = [], [], 0
    for item in j.get('output', []):
        if item.get('type') == 'web_search_call':
            calls += 1
        for c in item.get('content', []) or []:
            if c.get('type') == 'output_text':
                out.append(c['text'])
                urls += [a.get('url') for a in c.get('annotations', []) or [] if a.get('url')]
    return '\n'.join(out), {'search_calls': calls, 'urls': urls[:5], 'usage': j.get('usage')}


def err(e):
    if isinstance(e, urllib.error.HTTPError):
        try:
            return f'HTTP {e.code}: ' + e.read().decode()[:400]
        except Exception:
            return f'HTTP {e.code}'
    return f'{type(e).__name__}: {str(e)[:300]}'


K = keys()
ONLY = [x.strip() for x in (os.environ.get('ASK_ONLY') or '').split(',') if x.strip()]
if ONLY:   # e.g. ASK_ONLY=gemini: ask just that AI (saves the other's credit)
    K = {k: v for k, v in K.items() if k in ONLY}
MODELS = {}
if 'gemini' in K:
    try:
        MODELS['gemini'] = R.pick_gemini(K['gemini'][1])[0]
    except Exception as e:
        MODELS['gemini'] = 'gemini-2.5-pro'
if 'chatgpt' in K:
    kind, key = K['chatgpt']
    try:
        MODELS['chatgpt'] = (R.pick_openrouter(key)[0] if kind == 'openrouter' else R.pick_openai(key))
    except Exception:
        MODELS['chatgpt'] = 'openai/gpt-5' if kind == 'openrouter' else 'gpt-5'

# ---- 1. live diagnostic: does each AI really search the web, and how much OpenRouter credit is left?
DQ = ('Use a web search now. What is the latest Brent crude oil price and the time of that quote, and what is one top business headline '
      'from today? Reply in 2 short lines and give the URL of each page you used.')
diag = {'at': R.iso(), 'models': MODELS}
TEST_SEARCH = bool(os.environ.get('ASK_DIAG'))   # the live search test costs credit; the credit balance check is free
if 'gemini' in K and TEST_SEARCH:
    try:
        t, meta = gemini(K['gemini'][1], MODELS['gemini'], DQ, True)
        diag['gemini_search'] = {'reply': t[:500], **meta}
    except Exception as e:
        diag['gemini_search'] = {'error': err(e)}
if 'chatgpt' in K:
    kind, key = K['chatgpt']
    if kind == 'openrouter':
        for v in (('plugin', 'options', 'online') if TEST_SEARCH else ()):
            try:
                t, meta = openrouter(key, MODELS['chatgpt'], DQ, v)
                diag['chatgpt_search_' + v] = {'reply': t[:500], **meta}
            except Exception as e:
                diag['chatgpt_search_' + v] = {'error': err(e)}
        for path in ('credits', 'key'):
            try:
                diag['openrouter_' + path] = R.get_json(f'https://openrouter.ai/api/v1/{path}', {'Authorization': f'Bearer {key}'})
            except Exception as e:
                diag['openrouter_' + path] = {'error': err(e)}
    elif TEST_SEARCH:
        try:
            t, meta = openai(key, MODELS['chatgpt'], DQ)
            diag['chatgpt_search_openai'] = {'reply': t[:500], **meta}
        except Exception as e:
            diag['chatgpt_search_openai'] = {'error': err(e)}
json.dump(diag, open('ops/review/diag.json', 'w'), indent=1, ensure_ascii=False)
print('::notice title=diag::' + json.dumps({k: (v if not isinstance(v, dict) else {x: v[x] for x in v if x in ('queries', 'chunks', 'annotations', 'search_calls', 'error', 'urls', 'data')}) for k, v in diag.items()})[:3800])

# ---- 2. the question, with the attached files
# Nov 1: a question can live in its own file, ops/asks/<name>.txt (attachments in ops/asks/<name>.files.txt), so two chats asking at the
# same time can't swap questions: a queued run checks out the newest main, where ops/ask.txt may already hold someone else's question.
_NAMED = f'ops/asks/{NAME}.txt'
ASK_FILE = os.environ.get('ASK_FILE') or (_NAMED if os.path.exists(_NAMED) else 'ops/ask.txt')   # the weekly stress drill uses its own question file (Oct 31)
q = open(ASK_FILE).read().strip()
SEARCH = q.startswith('[WEB SEARCH ON]')   # an audit that must check prices and results online (owner, Oct 30); off by default
if SEARCH:
    q = q[len('[WEB SEARCH ON]'):].strip()
files = []
# Nov 24: a question file named by the environment (the weekly stress drill's) brings no attachments. Until now it picked up the old list
# ops/ask_files.txt, so drill #1's question went out with six screenshots of another review (Nov 18) attached.
_FILES = f'ops/asks/{NAME}.files.txt' if ASK_FILE == _NAMED else ('' if os.environ.get('ASK_FILE') else 'ops/ask_files.txt')
if os.path.exists(_FILES):
    files = [x.strip() for x in open(_FILES) if x.strip() and not x.startswith('#')]
# Oct 31: a list left by an earlier question sent Gemini and ChatGPT the wrong Claude vote file. A claude-votes file is attached only if
# it belongs to THIS question (its "topic" is the answers name); Claude's own vote file for this question is attached automatically.
def _votes_topic(f):
    try:
        return json.load(open(f)).get('topic')
    except Exception:
        return None
_skipped = [f for f in files if os.path.basename(f).startswith('claude-votes-') and _votes_topic(f) != NAME]
files = [f for f in files if f not in _skipped]
if _skipped:
    print('::warning::not attached (Claude votes for another question):', ', '.join(_skipped))
_mine = f'ops/review/claude-votes-{NAME}.json'
if os.path.exists(_mine) and _mine not in files:
    files.append(_mine)
IMAGES = []   # screenshots (owner, Nov 3: a mobile design review needs the AIs to SEE the pages): .png/.jpg files go as pictures, in order
VIDEOS = []   # .mp4 files (owner, Nov 28: the AIs watch a video before agreeing on it): Gemini only, see gemini()
VIDEO_FPS = 4
for f in files:
    if f.lower().endswith('.mp4'):
        try:
            import base64 as _b64v
            VIDEOS.append((f, _b64v.b64encode(open(f, 'rb').read()).decode()))
            q += (f'\n\n===== VIDEO {len(VIDEOS)}: {f} (attached as a video file for Gemini, with its sound; ChatGPT cannot take video files '
                  'and reviews the frame sheets attached as pictures instead) =====')
        except Exception as e:
            q += f'\n\n===== VIDEO: {f} (could not be read: {e}) ====='
        continue
    if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        try:
            import base64 as _b64
            IMAGES.append((f, 'image/png' if f.lower().endswith('.png') else 'image/webp' if f.lower().endswith('.webp') else 'image/jpeg', _b64.b64encode(open(f, 'rb').read()).decode()))
            q += f'\n\n===== PICTURE {len(IMAGES)}: {f} (attached as an image, in this order) ====='
        except Exception as e:
            q += f'\n\n===== PICTURE: {f} (could not be read: {e}) ====='
        continue
    try:
        q += f'\n\n===== FILE: {f} =====\n' + open(f).read()
    except Exception as e:
        q += f'\n\n===== FILE: {f} (could not be read: {e}) ====='
# Every question starts with today's date (owner, Oct 30): Gemini once "corrected" the race year to 2024 because ask mode, unlike the
# trading check-ins, never told the AIs the date. The date line comes from the runner's clock, so no AI has to guess it.
from datetime import datetime as _dt
from zoneinfo import ZoneInfo as _ZI
_now = _dt.now(_ZI('America/New_York'))
q = (f"TODAY'S DATE (from the race runner's clock, authoritative): {_now.strftime('%A %B %-d, %Y, %-I:%M %p')} ET. "
     "Season 1 of PaperTrades.AI runs Oct 28 to Nov 28, 2026. Dates and years written in this question are correct; do not change them. "
     "If something conflicts with what you remember, trust this date and say what you are unsure of instead of guessing.\n\n") + q
print(f'question: {len(q):,} characters, {len(files)} files')

answers = {}


# Nov 28: the same question went to both AIs without saying who the reader is, and Gemini answered a line meant for "GEMINI" as if it
# were one of the others (it congratulated Gemini on the win). Each AI is now told who it is, above the question (not for the weekly
# drill, which brings its own question file).
_WHO = {'gemini': 'GEMINI (Google)', 'chatgpt': 'CHATGPT (OpenAI)'}


def _for(mid):
    if os.environ.get('ASK_FILE') or mid not in _WHO:
        return q
    me = _WHO[mid].split()[0]
    others = ' and '.join(x for x in ('CLAUDE', 'GEMINI', 'CHATGPT') if x != me)
    return (f"WHO YOU ARE (from the race runner's records, authoritative): you are {_WHO[mid]}, one of the three AIs competing in "
            f"PaperTrades.AI. Where this question speaks to {me} by name, that is you; {others} are the other two.\n\n") + q


def run(mid):
    kind, key = K[mid]
    model = MODELS[mid]
    q = _for(mid)
    try:
        if mid == 'gemini':
            text, meta = gemini(key, model, q, SEARCH)
        elif kind == 'openrouter':
            try:
                text, meta = openrouter(key, model, q, 'plugin' if SEARCH else 'none', 'high')
            except urllib.error.HTTPError as e:
                # Nov 28: with little credit left OpenRouter refuses a request that could cost more than the credit, though a normal
                # answer costs far less. It says so in two ways ("... can only afford N" tokens, or "maximum cost exceeds your
                # available credits"). Ask again for an answer that fits: at most ASK_CAP tokens (and never more than 85% of what
                # the credit can pay for, when it says), then shorter still. A refused request costs nothing. The answer's note says so.
                import re as _re
                try:
                    _body = e.read().decode()
                except Exception:
                    _body = ''
                if e.code != 402:
                    raise RuntimeError(f'HTTP {e.code}: {_body[:400]}')
                _m = _re.search(r'can only afford (\d+)', _body)
                _top = int(os.environ.get('ASK_CAP') or 12000)
                _caps = [c for c in ([min(_top, int(int(_m.group(1)) * 0.85))] if _m else [_top]) + [6000, 3500] if c >= 2500]
                _caps = sorted(set(_caps), reverse=True)
                text = None
                for _cap in _caps:
                    try:
                        text, meta = openrouter(key, model, q, 'none', 'medium', max_tokens=_cap)
                        meta['note'] = f'low credit: answered within {_cap} tokens (reasoning effort medium, no web search)'
                        break
                    except urllib.error.HTTPError as e2:
                        try:
                            _body = e2.read().decode()
                        except Exception:
                            _body = ''
                        if e2.code != 402:
                            raise RuntimeError(f'HTTP {e2.code}: {_body[:400]}')
                if text is None:
                    raise RuntimeError(f'HTTP 402 (even for a {_caps[-1]}-token answer): {_body[:400]}')
        else:
            text, meta = openai(key, model, q, SEARCH)
        answers[mid] = {'model': model, 'answer': text, 'meta': meta}
    except Exception as e:
        answers[mid] = {'model': model, 'answer': '', 'error': err(e)}


threads = [threading.Thread(target=run, args=(m,)) for m in K]
for t in threads:
    t.start()
for t in threads:
    t.join()
out = {'at': R.iso(), 'question': open(ASK_FILE).read().strip(), 'files': files, 'answers': answers}
json.dump(out, open(f'ops/review/{NAME}.json', 'w'), indent=1, ensure_ascii=False)
for mid, a in answers.items():
    head = a.get('error') or a['answer']
    print(f'::notice title={mid}::' + head[:3500].replace('\n', ' / ').replace('%', '%25').replace('\r', ''))
