/* The race section pass, behaviours (owner, Dec 13; Claude and Gemini agreed: ops/review/race-section-dec13.json). Computers only.
   D1: the head row (title, Model, Currency, a "?" tip in place of the helper sentence). D5: a busy chart hides its dots until hovered.
   D6: each bet row becomes a three-line card: the chips fold into one "Details" that shows them exactly as before. Gemini's extras:
   no ", newest first" in the list title (the pager says it), the "Open High risk" link joins the note line. Nothing is removed from the
   page and no number or word of an AI changes; a redraw (page, model, race) is handled again by the observer. */
(function () {
  if (!window.matchMedia || !window.matchMedia('(min-width: 701px)').matches) return;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var sec = null;
  var head = function () {   // D1
    var h = document.getElementById('h-ret'); if (!h) return; sec = h.closest('section'); if (!sec || $('.pt-rl-head', sec)) return;
    var row = document.createElement('div'); row.className = 'pt-rl-head'; h.before(row); row.appendChild(h);
    var note = row.nextElementSibling && row.nextElementSibling.classList.contains('sec-model') ? row.nextElementSibling.nextElementSibling : row.nextElementSibling;
    var model = row.nextElementSibling && row.nextElementSibling.classList.contains('sec-model') ? row.nextElementSibling : null;
    if (note && note.classList.contains('st-note')) { var tip = document.createElement('button'); tip.type = 'button'; tip.className = 'pt-rl-tip'; tip.textContent = '?'; tip.title = note.textContent.trim(); tip.setAttribute('aria-label', note.textContent.trim()); row.appendChild(tip); note.classList.add('pt-rl-note-hidden'); }
    if (model) row.appendChild(model);
  };
  var currency = function () {   // D1: the Currency menu joins the head row (it is redrawn with the chart, so it is moved again each time)
    var row = sec && $('.pt-rl-head', sec), cur = sec && $('#perf-overview .gx-who .gx-cur', sec); if (!row || !cur) return;
    $$('.gx-cur', row).forEach(function (old) { old.remove(); });   // the chart redraws its own menu: keep only the newest
    row.appendChild(cur);
  };
  var dots = function () {   // D5
    var plot = $('#perf-overview .gx-plot'); if (!plot) return; plot.classList.toggle('pt-many', plot.querySelectorAll('circle').length > 40);
  };
  var cards = function () {   // D6
    var hold = document.getElementById('perf-overview-hold'); if (!hold) return;
    var h3 = $('.st-h3', hold); if (h3 && /, newest first$/.test(h3.textContent)) h3.textContent = h3.textContent.replace(/, newest first$/, '');
    var note = $('.st-pager + .st-note', hold) || null, go = $('.st-model-cmp', hold); if (note && go && go.previousElementSibling === note) note.appendChild(go);
    $$('table.gx-hold-t', hold).forEach(function (t) {
      var th = t.tHead && t.tHead.rows[0]; if (!th || !/^Bet$/i.test((th.cells[0] || {}).textContent || '')) return;   // the bet list only
      t.classList.add('pt-cards');
      $$('tbody > tr.gx-hold-last', t).forEach(function (tr) {
        if (tr.dataset.ptCard) return; tr.dataset.ptCard = '1';
        var td = tr.cells[0]; if (!td) return;
        var sub = $('.gx-sub', td), placed = tr.cells[1], stake = tr.cells[2], odds = tr.cells[3];
        var meta = document.createElement('div'); meta.className = 'pt-bet-meta';
        var add = function (text, mono) { if (!text) return; if (meta.childNodes.length) meta.appendChild(document.createTextNode(' · ')); var s = document.createElement('span'); if (mono) s.className = 'pt-m'; s.textContent = text; meta.appendChild(s); };
        add(sub ? sub.textContent.trim() : '');
        var game = $('.tx-game', td); if (game) add(game.textContent.trim().replace(/^[·\s]+|[·\s]+$/g, ''));
        add(placed ? 'Placed ' + placed.textContent.trim() : '');
        add(stake ? 'Stake ' + stake.textContent.trim() : '', true);
        add(odds ? 'Odds ' + odds.textContent.trim() : '', true);
        var more = document.createElement('details'); more.className = 'pt-bet-more';
        var sm = document.createElement('summary'); sm.textContent = 'Details ▾'; more.appendChild(sm);
        var inner = document.createElement('div'); inner.className = 'pt-bet-inner'; more.appendChild(inner);
        ['.tx-wrap', '.pg .pg-out', '.tx-orig', 'details.bet-list'].forEach(function (s) { $$(s, td).forEach(function (n) { inner.appendChild(n); }); });
        var b = td.querySelector(':scope > b'); if (b) b.after(more); else meta.appendChild(more);   // Details sits on line 1, after the pick
        var pg = $('.pg', td); if (pg) pg.before(meta); else td.appendChild(meta);
      });
    });
  };
  var tick = function () { try { head(); currency(); dots(); cards(); } catch (e) {} };
  var run = function () { if (run._t) return; run._t = setTimeout(function () { run._t = 0; tick(); }, 120); };
  setTimeout(tick, 1500); setTimeout(tick, 4000);
  var mo = new MutationObserver(run); mo.observe(document.body, { childList: true, subtree: true });
})();
