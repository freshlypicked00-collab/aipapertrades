/* The clean-up pass, behaviours (owner, Dec 13; Claude and Gemini agreed: ops/review/declutter-dec13.json). Computers only, after the
   finish. 1) C3: one Settings button gathers language, Get the app, Sound, Colour theme and Full screen; Beginner stays out.
   2) C6: the podium line's words: "finished first overall: most profit" becomes "won Season 1 with". Words only, never a number. */
(function () {
  if (!window.matchMedia || !window.matchMedia('(min-width: 701px)').matches) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var over = function () { return document.documentElement.classList.contains('pt-finale'); };
  var done = false;
  var settings = function () {
    if (done || !over()) return;
    var head = $('header.st-head'), wrap = $('header.st-head .st-lang-wrap'); if (!head || !wrap) return;
    var beg = document.getElementById('beginner-btn'), snd = document.getElementById('sound-btn'), fs = document.getElementById('fs-btn');
    var theme = $('header.st-head .st-themepick'), row = wrap.parentNode; if (!row) return;
    done = true;
    var box = document.createElement('span'); box.className = 'pt-settings';
    var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'pt-settings-btn'; btn.textContent = '⚙ Settings';
    btn.setAttribute('aria-expanded', 'false'); btn.title = 'Language, colour theme, sound, full screen, get the app';
    var panel = document.createElement('div'); panel.className = 'pt-settings-panel';
    if (beg && beg.parentNode) beg.after(box); else row.insertBefore(box, wrap);   // next to Beginner
    box.appendChild(btn);
    panel.appendChild(wrap); [snd, theme, fs].forEach(function (n) { if (n) panel.appendChild(n); });
    box.appendChild(panel);
    btn.addEventListener('click', function () { var on = !box.classList.contains('is-open'); box.classList.toggle('is-open', on); btn.setAttribute('aria-expanded', String(on)); });
  };
  var podium = function () {
    if (!over()) return;
    document.querySelectorAll('.st-crown-chip:not(.st-allin-chip)').forEach(function (c) {
      var tw = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), n;
      while ((n = tw.nextNode())) { var v = n.nodeValue; if (v && /(finished first|leads) overall: most profit/.test(v)) n.nodeValue = v.replace(/(finished first|leads) overall: most profit/, 'won Season 1 with'); }
    });
  };
  var beside = function () {   // Settings sits right after Beginner, on its row, whichever script placed Beginner later
    var beg = document.getElementById('beginner-btn'), box = $('header.st-head .pt-settings'); if (beg && box && beg.parentNode !== box) box.prepend(beg);
  };
  var tick = function () { try { settings(); beside(); podium(); } catch (e) {} };
  setTimeout(tick, 1200); setTimeout(tick, 3000); setInterval(tick, 4000);
})();
