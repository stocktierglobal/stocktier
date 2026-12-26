/* Stocktier Global — static page language switch (KO / EN) */
(function () {
  'use strict';
  var KEY = 'stg_site_lang';
  function detect() {
    var nav = '';
    try { nav = String((navigator.languages && navigator.languages[0]) || navigator.language || ''); } catch (e) {}
    var tz = '';
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
    return (/^ko(?:[-_]|$)/i.test(nav) || tz === 'Asia/Seoul') ? 'ko' : 'en';
  }
  function syncAppLinks(lang) {
    var as = document.querySelectorAll('a[href*="index.html?market="]');
    for (var i = 0; i < as.length; i++) {
      var h = (as[i].getAttribute('href') || '').replace(/[&?]lang=(ko|en)/g, '');
      if (h.indexOf('?') >= 0) as[i].setAttribute('href', h + (h.indexOf('?') >= 0 ? '&' : '?') + 'lang=' + lang);
    }
  }
  function setLang(lang) {
    var l = lang === 'en' ? 'en' : 'ko';
    document.documentElement.lang = l;
    var tt = document.querySelector('title[data-ko]');
    if (tt) document.title = l === 'en' ? tt.getAttribute('data-en') : tt.getAttribute('data-ko');
    var md = document.querySelector('meta[name="description"][data-ko]');
    if (md) md.setAttribute('content', l === 'en' ? md.getAttribute('data-en') : md.getAttribute('data-ko'));
    var btns = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', btns[i].getAttribute('data-set-lang') === l ? 'true' : 'false');
    }
    syncAppLinks(l);
    try { localStorage.setItem(KEY, l); } catch (e) {}
  }
  var initial = null;
  try {
    var sp = new URLSearchParams(location.search || '');
    var ql = (sp.get('lang') || '').toLowerCase();
    if (ql === 'ko' || ql === 'en') initial = ql;
  } catch (e) {}
  if (!initial) { try { initial = localStorage.getItem(KEY); } catch (e) {} }
  if (initial !== 'ko' && initial !== 'en') initial = detect();
  setLang(initial);
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-set-lang]') : null;
    if (!b) return;
    e.preventDefault();
    setLang(b.getAttribute('data-set-lang'));
  });
})();
