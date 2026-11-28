/* THE FINALE LAYER (owner, Sat Nov 28, 2026, the last day of Season 1: "make the website themed for the last day of the race ... make it
   look like a party ... I also want the UI to improve: how it looks, how it feels, how to navigate it ... very human-like, with a hint
   of AI ... make it easy, because sometimes people complain it's not easy to track").

   THE RULES OF THIS FILE
   1. Looks and finding your way only. It adds a party banner on the Overview, a "ten races at a glance" board on computers and tablets
      (phones already have the same list, ops/phone.js P2), confetti, and a festive frame. It never changes a number, a rule or a word an
      AI wrote, and every safety line stays where it is.
   2. No new numbers. The board reads the same standings data and the same formatter as the Scoreboard and the phone list (who is first
      in a race = the standings data's own `leads` list; level races lead nothing). The banner names who is first overall from the same
      standings the leader box uses, and shows no amount of its own.
   3. "Finished first", never "won": "won" is kept for the final post (all three AIs agreed, Nov 19; ops/FINALE_RUNSHEET.md).
   4. On by itself from Sat Nov 28, 12:00 a.m. ET until Sun Dec 6, 12:00 a.m. ET; before 4:00 p.m. it is the "final day" party with a
      countdown, after it the "Season 1 is over" party. Preview any time: ?party (as it is now), ?party=after (as after the finish).
      Reverse it: PARTY = false below, or empty this file and ops/finale.css. A visitor who asked for less motion gets no confetti and
      no moving parts. */
(function () {
  'use strict';
  var PARTY = true;
  var START = Date.parse('2026-11-28T00:00:00-05:00'), END = Date.parse('2026-11-28T16:00:00-05:00'), UNTIL = Date.parse('2026-12-06T00:00:00-05:00');
  var LIVELY_UNTIL = Date.parse('2026-11-30T16:00:00-05:00');   // Gemini's change, Claude agreed (ops/review/finale-party-nov28.json, item 6): the party hats and the confetti that starts by itself stop 48 hours after the finish, so the site never looks like a party left unattended; the wrap-up banner stays until UNTIL
  var lively = function () { return PREV || Date.now() < LIVELY_UNTIL; };
  var Q = location.search, PREV = /[?&]party\b/.test(Q), PREV_AFTER = /[?&]party=after\b/.test(Q) || /[?&]finale\b/.test(Q);
  var root = document.documentElement;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var mk = function (tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  var later = function (fn, ms) { return setTimeout(function () { try { fn(); } catch (e) {} }, ms); };
  var calm = function () { try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
  var PH = window.matchMedia('(max-width: 700px)');
  var ais = function () { try { return AIS; } catch (e) { return null; } };
  var go = function (name) { try { goTab(name); } catch (e) { var b = $('.st-tab[data-tab="' + name + '"]'); if (b) b.click(); } };
  var spot = function (el) { if (!el) return; try { window.ptSpot(el); } catch (e) { try { el.scrollIntoView({ behavior: calm() ? 'auto' : 'smooth', block: 'start' }); } catch (e2) {} } };
  var addC = function (c) { if (!root.classList.contains(c)) root.classList.add(c); };
  var remC = function (c) { if (root.classList.contains(c)) root.classList.remove(c); };   // never writes the class when nothing changes (phone.js rule)
  var count = function (path, title) { try { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: path, title: title, event: true }); } catch (e) {} };

  var phase = function () {
    var n = Date.now();
    if (PREV_AFTER) return 'after';
    if (PREV) return n >= END ? 'after' : 'before';
    if (!PARTY || n < START || n >= UNTIL) return '';
    return n >= END ? 'after' : 'before';
  };

  /* who is first overall: the same standings, sorted the same way, as the leader box and the Final result card; a tie names no one */
  var order = function () {
    var A = ais(), st; try { st = dash.baseData('standings'); } catch (e) { return null; }
    if (!A || !Array.isArray(st)) return null;
    var rows = st.filter(function (r) { return A[r.id] && typeof r.profit === 'number'; }).slice().sort(function (a, b) { return b.profit - a.profit; });
    if (rows.length < 2) return null;
    return { ids: rows.map(function (r) { return r.id; }), tie: rows[0].profit === rows[1].profit };
  };
  var isFinal = function () { try { var f = (dash.baseData('finale') || [])[0]; return !!(f && f.phase === 'final'); } catch (e) { return false; } };

  /* ---------- confetti (three AI colours, gold and the site's green); one burst per visit on party days ---------- */
  var COLORS = ['#d97757', '#4f8ff7', '#f2f2f2', '#f5c542', '#3ddc84', '#ffb000'];
  var boom = function (big, asked) {
    if (calm()) { if (asked) toast('🎉 Cheers to Season 1, and thank you for watching!'); return; }
    var cv = mk('canvas', 'pt-confetti'); cv.setAttribute('aria-hidden', 'true');
    var W = window.innerWidth, H = window.innerHeight, dpr = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
    document.body.appendChild(cv);
    var cx = cv.getContext('2d'); if (!cx) { cv.remove(); return; } cx.scale(dpr, dpr);
    var N = Math.round((big ? 220 : 130) * Math.min(1, W / 900 + 0.35)), P = [];
    for (var i = 0; i < N; i++) {
      var fromLeft = i % 2 === 0;
      P.push({ x: fromLeft ? -10 : W + 10, y: H * (0.55 + Math.random() * 0.35), vx: (fromLeft ? 1 : -1) * (4 + Math.random() * 7) * (W / 1000 + 0.6),
        vy: -(9 + Math.random() * 9), r: 4 + Math.random() * 5, a: Math.random() * 6.3, va: (Math.random() - 0.5) * 0.35,
        c: COLORS[i % COLORS.length], s: Math.random() < 0.3 ? 'o' : 'r', tilt: Math.random() });
    }
    var t0 = performance.now(), DUR = big ? 4200 : 3200;
    var frame = function (t) {
      var k = t - t0; cx.clearRect(0, 0, W, H);
      P.forEach(function (p) {
        p.vy += 0.32; p.vx *= 0.985; p.vy *= 0.985; p.x += p.vx; p.y += p.vy; p.a += p.va;
        cx.save(); cx.globalAlpha = Math.max(0, Math.min(1, (DUR - k) / 700)); cx.translate(p.x, p.y); cx.rotate(p.a); cx.fillStyle = p.c;
        if (p.s === 'o') { cx.beginPath(); cx.arc(0, 0, p.r * 0.55, 0, 6.3); cx.fill(); }
        else cx.fillRect(-p.r / 2, -p.r / 4, p.r, p.r / 2 * (0.6 + Math.abs(Math.sin(p.a * 2)) * 0.9));
        cx.restore();
      });
      if (k < DUR) requestAnimationFrame(frame); else cv.remove();
    };
    requestAnimationFrame(frame);
  };

  /* ---------- the banner (Overview, above the logo) ---------- */
  var banner = null, bSig = '', cdEl = null;
  var left = function () {
    var s = Math.max(0, Math.floor((END - Date.now()) / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + 'h ' : '') + (h || m ? (h && m < 10 ? '0' : '') + m + 'm ' : '') + (x < 10 && (h || m) ? '0' : '') + x + 's';
  };
  var chip = function (label, fn, cls, aria) {
    var b = mk('button', 'pp-chip' + (cls ? ' ' + cls : ''), label); b.type = 'button'; if (aria) b.setAttribute('aria-label', aria);
    b.addEventListener('click', function () { try { fn(); } catch (e) {} }); return b;
  };
  var ON_DARK = { claude: '#e08a6c', gemini: '#6aa2ff', chatgpt: '#f2f2f2' };   // the banner is always dark: the AI colours as they read on dark, in every theme
  var hat = function (i) { var h = mk('span', 'pp-hat pp-hat' + i); h.setAttribute('aria-hidden', 'true'); return h; };
  var drawBanner = function () {
    var ph = phase(), hdr = $('div.st > header.st-head');
    if (!ph || !hdr) { if (banner) banner.remove(); banner = null; bSig = ''; return; }
    var o = order(), A = ais(), fin = ph === 'after', done = fin && isFinal();
    var sig = [ph, o ? o.ids.join() + o.tie : '', done, PH.matches, lively()].join('|');
    if (banner && banner.isConnected && sig === bSig) return;
    bSig = sig;
    var sec = mk('section', 'pt-party ' + (fin ? 'is-after' : 'is-before')); sec.id = 'pt-party'; sec.setAttribute('aria-label', fin ? 'Season 1 is over' : 'Final day of Season 1');
    var bun = mk('div', 'pp-bunting'); bun.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < 28; i++) bun.appendChild(mk('i'));
    sec.appendChild(bun);
    var glow = mk('div', 'pp-grid'); glow.setAttribute('aria-hidden', 'true'); sec.appendChild(glow);
    var inner = mk('div', 'pp-in');
    // the three robots with party hats, first overall in the middle (when nobody is level at the top)
    var bots = mk('div', 'pp-bots'); bots.setAttribute('aria-hidden', 'true');
    var ids = o ? o.ids.slice() : ['claude', 'gemini', 'chatgpt'];
    var stage = o && !o.tie ? [ids[1], ids[0], ids[2]] : ids;
    stage.forEach(function (id, n) {
      var w = mk('span', 'pp-bot' + (o && !o.tie && id === ids[0] ? ' is-first' : '')); w.style.setProperty('--d', (n * -0.9) + 's');
      try { w.appendChild(window.ptRobot(id, PH.matches ? (o && !o.tie && id === ids[0] ? 40 : 32) : (o && !o.tie && id === ids[0] ? 84 : 66), false)); } catch (e) {}
      if (lively()) w.appendChild(hat(n));
      var nm = mk('span', 'pp-bot-n', (A && A[id] && A[id].label) || id); nm.style.color = ON_DARK[id] || '#fff'; w.appendChild(nm);
      bots.appendChild(w);
    });
    var txt = mk('div', 'pp-txt');
    txt.appendChild(mk('p', 'pp-kick', fin ? '🏁 Season 1 is over · thank you for watching' : '🎉 Final day · Season 1 finale'));
    var h = mk('p', 'pp-h'); h.id = 'pp-h';   // not a heading: the page's first heading stays the site's own title
    if (fin) { h.textContent = '32 days. 3 AIs. 10 races. That’s a wrap!'; }
    else { h.appendChild(document.createTextNode('The race ends today at 4:00 p.m. ET')); }
    txt.appendChild(h);
    var sub = mk('p', 'pp-sub');
    var lead = o && !o.tie && A && A[ids[0]] ? A[ids[0]] : null;
    var nameB = function () { var b = mk('b', 'pp-who', lead.label); b.style.color = ON_DARK[ids[0]] || '#fff'; return b; };
    if (!fin) {
      cdEl = mk('b', 'pp-cd', left()); cdEl.setAttribute('role', 'timer'); cdEl.setAttribute('aria-live', 'off');
      sub.append(cdEl, document.createTextNode(' to go. '));
      var ld = mk('span', 'pp-lead');
      if (lead) ld.append(nameB(), document.createTextNode(' is first overall right now. '));
      else ld.appendChild(document.createTextNode('It is level at the top right now. '));
      sub.append(ld, document.createTextNode('Every number is pretend money.'));
    } else {
      cdEl = null;
      if (lead) { var ld2 = mk('span', 'pp-lead'); ld2.append(nameB(), document.createTextNode(' finished first overall, in pretend money. ')); sub.appendChild(ld2); }
      sub.appendChild(document.createTextNode(done ? 'The final numbers are in.' : 'The numbers become final once every open bet has settled.'));
    }
    txt.appendChild(sub);
    // one row of plain, big buttons to the places people look for (the "where is it?" complaint)
    var nav = mk('div', 'pp-nav'); nav.setAttribute('role', 'group'); nav.setAttribute('aria-label', 'Jump to');
    nav.appendChild(chip(fin ? '🏆 Final standings' : '🏆 Standings', function () {
      count('party/standings', 'Party: standings');
      spot(PH.matches ? ($('#pt-pod') || $('.pt-fr') || $('.st-crown-line')) : ($('.pt-welcome.pt-hero .pt-pod, .pt-welcome.pt-hero [class*="pod"]') || $('.pt-welcome.pt-hero') || $('.st-crown-line')));
    }, 'is-main'));
    nav.appendChild(chip('🏁 The ten races', function () { count('party/races', 'Party: ten races'); spot(PH.matches ? $('#pt-races') : ($('#pt-board') || $('#pt-races'))); }));
    nav.appendChild(chip('⚔️ AI vs AI', function () { count('party/h2h', 'Party: AI vs AI'); go('h2h'); }));
    nav.appendChild(chip('📒 Every trade', function () { count('party/ledger', 'Party: ledger'); go('ledger'); }));
    nav.appendChild(chip('📰 Big moments', function () { count('party/news', 'Party: news'); go('news'); }));
    nav.appendChild(chip('📣 Season 2', function () { count('party/s2', 'Party: Season 2'); spot($('.st-s2')); }));
    nav.appendChild(chip('🎉', function () { count('party/confetti', 'Party: confetti'); boom(true, true); }, 'is-pop', 'Celebrate (confetti)'));
    inner.append(bots, txt, nav);
    sec.appendChild(inner);
    if (banner) banner.remove();
    banner = sec; hdr.before(sec);
  };

  /* ---------- the ten races at a glance, on computers and tablets (phones have ops/phone.js P2, the same list) ---------- */
  var KEYS = ['Stocks', 'Crypto', 'China', 'Metals', 'Energy', 'Options', 'Currencies', 'Safe', 'Sports', 'Predictions'];
  var LEADS = { Stocks: 'Stocks', Crypto: 'Crypto', China: 'China stocks', Metals: 'Metals', Energy: 'Oil and energy', Options: 'Options', Currencies: 'Currencies', Safe: 'Play it safe', Sports: 'Sports', Predictions: 'Prediction markets' };
  var TABOF = { Stocks: 'stocks', Crypto: 'crypto', China: 'china', Metals: 'metals', Energy: 'energy', Options: 'options', Currencies: 'currencies', Safe: 'safe', Sports: 'sports', Predictions: 'predictions' };
  var ICON = { Stocks: '📈', Crypto: '🪙', China: '🏮', Metals: '🥇', Energy: '🛢️', Options: '🎯', Currencies: '💱', Safe: '🛡️', Sports: '🏈', Predictions: '🔮', AllInTrading: '🔥', AllInSports: '🔥' };
  var SIDE = [['AllInTrading', 'High risk: trading'], ['AllInSports', 'High risk: sports']];
  var useAi = function (id) { var s = document.getElementById('model-pick'); if (s && s.value !== id) { s.value = id; s.dispatchEvent(new Event('change')); } };
  var board = null, boardSig = '';
  var drawBoard = function () {
    var ph = phase(), hero = $('header.st-head > .pt-welcome.pt-hero'), A = ais();
    if (!ph || PH.matches || !hero || !A) { if (board) board.remove(); board = null; boardSig = ''; return; }
    var st, ES;
    try { st = dash.baseData('standings'); var all = dash.baseData('exp_standings'); ES = Array.isArray(all) ? all[0] : all; } catch (e) { return; }
    if (!Array.isArray(st) || !ES) return;
    var label = function (k) { try { return LABEL[k] || k; } catch (e) { return k; } };
    var rows = [], led = {};
    KEYS.forEach(function (k) {
      var rs = ES[k]; if (!Array.isArray(rs) || !rs.length) return;
      var who = null; st.forEach(function (s) { if (A[s.id] && (s.leads || []).indexOf(LEADS[k]) >= 0) who = s.id; });
      var r = who ? rs.filter(function (x) { return x.id === who; })[0] : null;
      if (r && typeof r.profit === 'number') { rows.push({ k: k, name: label(k), id: who, v: r.profit, txt: stFmt.signed(r.profit, k), tab: TABOF[k] }); led[who] = (led[who] || 0) + 1; }
      else rows.push({ k: k, name: label(k), id: null, tab: TABOF[k] });
    });
    if (rows.length < 2) return;
    var side = [];
    SIDE.forEach(function (s) { var rs; try { rs = allinRows(s[0]).slice().sort(function (a, b) { return b.profit - a.profit; }); } catch (e) { return; }
      if (!rs.length) return; var lead = rs.length > 1 && rs[0].profit - rs[1].profit >= 0.5 ? rs[0] : null;   // the same lead test as the side-race box
      side.push(lead && A[lead.id] ? { k: s[0], name: s[1], id: lead.id, v: lead.profit, txt: stFmt.signed(lead.profit, 'Stocks') } : { k: s[0], name: s[1], id: null }); });
    var fin = ph === 'after';
    var sig = JSON.stringify([rows, side, fin]);
    if (board && board.isConnected && sig === boardSig) return;
    boardSig = sig;
    var sec = mk('section', 'pt-board'); sec.id = 'pt-board'; sec.setAttribute('aria-labelledby', 'pt-board-h');
    var top = mk('div', 'pb-top');
    var h = mk('h2', 'pb-h', 'The ten races'); h.id = 'pt-board-h'; top.appendChild(h);
    top.appendChild(mk('p', 'pb-sub', (fin ? 'Who finished first in each race, and its profit or loss.' : 'Who is first in each race right now, and its profit or loss so far.') + ' Click a race to open it.'));
    sec.appendChild(top);
    var tile = function (r) {
      var li = mk('li'), b = mk('button', 'pb-t' + (r.id ? '' : ' is-level')); b.type = 'button';
      var hd = mk('span', 'pb-n'); var ic = mk('span', 'pb-i', ICON[r.k] || '🏁'); ic.setAttribute('aria-hidden', 'true'); hd.append(ic, document.createTextNode(r.name)); b.appendChild(hd);
      if (r.id) {
        b.style.setProperty('--ai', A[r.id].color);
        var w = mk('span', 'pb-w'); try { w.appendChild(window.ptRobot(r.id, 22, false)); } catch (e) {} w.appendChild(mk('span', 'pb-wn', A[r.id].label));
        w.appendChild(mk('span', 'pb-tag', '1st'));
        b.append(w, mk('span', 'pb-p ' + (r.v >= 0 ? 'up' : 'down'), r.txt));
        b.setAttribute('aria-label', r.name + ': ' + A[r.id].label + (fin ? ' finished first with ' : ' is first with ') + r.txt + '. Opens it as ' + A[r.id].label + '.');
      } else { b.appendChild(mk('span', 'pb-w pb-lv', 'all level so far')); b.setAttribute('aria-label', r.name + ': all level so far. Opens it.'); }
      b.addEventListener('click', function () { count('party/race/' + r.k, 'Party board: ' + r.name); if (r.id) useAi(r.id); if (r.tab) go(r.tab); else { try { window.ptGoAllin(r.k); } catch (e) { go('allin'); } } });
      li.appendChild(b); return li;
    };
    var ol = mk('ol', 'pb-l'); rows.forEach(function (r) { ol.appendChild(tile(r)); }); sec.appendChild(ol);
    if (side.length) {
      var sd = mk('div', 'pb-side'); sd.appendChild(mk('p', 'pb-side-h', 'Side race · its own C$100,000 · never counted in the ten'));
      var ol2 = mk('ol', 'pb-l pb-l2'); side.forEach(function (r) { ol2.appendChild(tile(r)); }); sd.appendChild(ol2); sec.appendChild(sd);
    }
    var tally = st.filter(function (s) { return A[s.id]; }).map(function (s) { return A[s.id].label + ' ' + (led[s.id] || 0); }).join(' · ');
    sec.appendChild(mk('p', 'pb-f', '🏁 Races ' + (fin ? 'finished first' : 'led') + ': ' + tally + '. This never decides the winner: the biggest total profit across the ten does.'));
    if (board) board.remove();
    board = sec; hero.after(sec);
  };

  /* ---------- N1. ON EVERY RACE PAGE, ALL THE RACES IN ONE ROW (permanent: not part of the party switch) ----------
     Before, a race page did not say which race it was except in a card title, and the only way to another race was the Menu or back to
     the Overview. Now the top of each race page has one row: "All races" (back to the board) and every race, the one open now lit up.
     The small dot is the colour of the AI that is first in that race (the standings data's own `leads` list; no dot when level). A
     click keeps the AI being viewed, as the Menu does. */
  var RACE_ORDER = KEYS.concat(['allin']);
  var rnav = null, rnSig = '';
  var leaderOf = function (k) {
    var A = ais(), st; try { st = dash.baseData('standings'); } catch (e) { return null; }
    if (!A || !Array.isArray(st) || !LEADS[k]) return null;
    var who = null; st.forEach(function (x) { if (A[x.id] && (x.leads || []).indexOf(LEADS[k]) >= 0) who = x.id; });
    return who;
  };
  var drawRaceNav = function () {
    var tab = root.getAttribute('data-tab') || '', A = ais();
    var key = null; KEYS.forEach(function (k) { if (TABOF[k] === tab) key = k; }); if (tab === 'allin') key = 'allin';
    var page = key ? document.getElementById(tab) : null;
    if (!page || !A) { if (rnav) rnav.remove(); rnav = null; rnSig = ''; return; }
    var leaders = KEYS.map(function (k) { return leaderOf(k) || ''; });
    var sig = [tab, leaders.join(), ph2()].join('|');
    if (rnav && rnav.isConnected && rnav.parentNode === page && sig === rnSig) return;
    if (!$(':scope > .pt-pagetop', page) && !later.__rn) { later.__rn = 1; later(function () { later.__rn = 0; rnSig = ''; drawRaceNav(); }, 900); }
    rnSig = sig;
    var label = function (k) { try { return LABEL[k] || k; } catch (e) { return k; } };
    var nav = mk('nav', 'pt-rnav'); nav.setAttribute('aria-label', 'All the races');
    var back = mk('button', 'pt-rn-all', '← All races'); back.type = 'button';
    back.addEventListener('click', function () { count('nav/all-races', 'Race row: all races'); go('overview');
      later(function () { spot(PH.matches ? $('#pt-races') : ($('#pt-board') || $('.st-crown-line'))); }, 120); });
    nav.appendChild(back);
    var row = mk('div', 'pt-rn-l');
    RACE_ORDER.forEach(function (k, i) {
      var isSide = k === 'allin', t = isSide ? 'allin' : TABOF[k], on = t === tab;
      var b = mk('button', 'pt-rn-c' + (on ? ' is-on' : '') + (isSide ? ' is-side' : '')); b.type = 'button';
      var who = isSide ? null : leaders[i];
      if (who && A[who]) { var d = mk('i', 'pt-rn-d'); d.style.background = A[who].color; d.setAttribute('aria-hidden', 'true'); b.appendChild(d); }
      b.appendChild(document.createTextNode(isSide ? 'High risk (side race)' : label(k)));
      b.setAttribute('aria-label', (isSide ? 'High risk side race' : label(k)) + (who && A[who] ? ', ' + A[who].label + (ph2() === 'after' ? ' finished first' : ' is first') : '') + (on ? ' (open now)' : ''));
      if (on) b.setAttribute('aria-current', 'page');
      b.addEventListener('click', function () { if (on) return; count('nav/race/' + t, 'Race row: ' + t); go(t); try { window.scrollTo({ top: 0, behavior: 'auto' }); } catch (e) {} });
      row.appendChild(b);
    });
    nav.appendChild(row);
    var key2 = mk('p', 'pt-rn-key'); key2.appendChild(document.createTextNode('Dot = the AI ' + (ph2() === 'after' ? 'that finished first' : 'first right now') + ' in that race: '));
    ['claude', 'gemini', 'chatgpt'].forEach(function (id) { if (!A[id]) return; var sp = mk('span', 'pt-rn-k'); var d = mk('i', 'pt-rn-d'); d.style.background = A[id].color; d.setAttribute('aria-hidden', 'true'); sp.append(d, document.createTextNode(A[id].label)); key2.appendChild(sp); });
    row.appendChild(key2);
    if (rnav) rnav.remove();
    rnav = nav;
    var top = $(':scope > .pt-pagetop', page);
    if (top) top.after(nav); else page.prepend(nav);   // under the page's own top lines (they leave room for the sticky bar), above the cards
    var cur = $('.pt-rn-c.is-on', nav); if (cur && row.scrollWidth > row.clientWidth) { try { row.scrollLeft = Math.max(0, cur.offsetLeft - row.offsetLeft - 6); } catch (e) {} }
  };
  var ph2 = function () { return Date.now() >= END ? 'after' : 'before'; };   // the words "finished first" only once the race is over, party or not

  /* ---------- the finish while the page is open: confetti and one short note ---------- */
  var toast = function (text) {
    var t = mk('div', 'pp-toast', text); t.setAttribute('role', 'status'); document.body.appendChild(t);
    later(function () { t.classList.add('is-in'); }, 30); later(function () { t.classList.remove('is-in'); later(function () { t.remove(); }, 500); }, 7000);
  };
  var lastPh = null;
  var tick = function () {
    var ph = phase();
    if (ph) { addC('pt-party-on'); if (ph === 'after') { addC('pt-party-after'); remC('pt-party-before'); } else { addC('pt-party-before'); remC('pt-party-after'); } }
    else { remC('pt-party-on'); remC('pt-party-after'); remC('pt-party-before'); }
    if (lastPh === 'before' && ph === 'after') { boom(true); toast('🏁 That’s the finish! Season 1 is over. Thank you for watching.'); }
    lastPh = ph;
    if (cdEl && cdEl.isConnected && ph === 'before') cdEl.textContent = left();
  };
  var all = function () { tick(); drawBanner(); drawBoard(); drawRaceNav(); };
  try {
    tick();
    try { dash.onData(function () { try { drawBanner(); drawBoard(); drawRaceNav(); } catch (e) {} }); } catch (e) {}
    try { new MutationObserver(function () { try { drawRaceNav(); } catch (e) {} }).observe(root, { attributes: true, attributeFilter: ['data-tab'] }); } catch (e) {}
    later(all, 300); later(all, 1400); later(all, 3200); later(all, 6000);
    setInterval(function () { try { tick(); if (phase() !== (banner && banner.classList.contains('is-after') ? 'after' : banner ? 'before' : '')) all(); } catch (e) {} }, 1000);
    setInterval(function () { try { drawBanner(); drawBoard(); } catch (e) {} }, 30000);
    try { PH.addEventListener('change', function () { later(all, 60); }); } catch (e) {}
    document.addEventListener('change', function (e) { if (e.target && e.target.id === 'cur-pick') later(drawBoard, 120); });   // the viewer's currency choice, as on the Scoreboard
    // one burst per visit on party days, after the opening animation has gone
    later(function () {
      if (!phase() || !lively()) return;
      var k = 'pt-party-boom-' + phase(); var seen = false; try { seen = !!sessionStorage.getItem(k); sessionStorage.setItem(k, '1'); } catch (e) {}
      if (!seen) boom(false);
    }, 2300);
  } catch (e) {}
})();
