/* Stocktier Global — static page language switch (KO / EN / JA / ZH)
   Guides and stock pages are written in Korean and English; Japanese and Simplified Chinese
   selections switch the header/app language and fall back to the English text. */
(function () {
  'use strict';
  var KEY = 'stg_site_lang';
  var APP_KEY = 'stg_lang';
  var LANGS = ['ko', 'en', 'ja', 'zh'];
  var NOTE = {
    ja: 'このガイドページは現在、韓国語・英語のみで提供しています（日本語選択時は英語で表示）。ティアボードは日本語でもご覧いただけます。',
    zh: '本指南页面目前仅提供韩语和英语（选择中文时显示英文）。分级看板支持简体中文。'
  };
  function norm(l) { return LANGS.indexOf(l) >= 0 ? l : 'en'; }
  function contentLang(l) { return (l === 'ja' || l === 'zh') ? 'en' : l; }
  function syncAppLinks(lang) {
    var as = document.querySelectorAll('a[href*="index.html?market="], a[href*="index.html?lang="]');
    for (var i = 0; i < as.length; i++) {
      var h = (as[i].getAttribute('href') || '').replace(/[&?]lang=(ko|en|ja|zh)/g, '');
      if (lang === 'en' && !/[?&]market=/.test(h)) { as[i].setAttribute('href', h); continue; }
      as[i].setAttribute('href', h + (h.indexOf('?') >= 0 ? '&' : '?') + 'lang=' + lang);
    }
  }
  function syncLocalLinks(lang) {
    var as = document.querySelectorAll('main a[href], footer a[href], nav a[href]');
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute('href') || '';
      if (/^(https?:|mailto:|tel:|#|data:|javascript:)/i.test(h)) continue;
      if (h.indexOf('index.html') >= 0) continue;
      var base = h.replace(/([?&])lang=(ko|en|ja|zh)(&|$)/, function (m, p1, p2, p3) { return p3 ? p1 : ''; }).replace(/[?&]$/, '');
      if (lang === 'en') { as[i].setAttribute('href', base); continue; }
      as[i].setAttribute('href', base + (base.indexOf('?') >= 0 ? '&' : '?') + 'lang=' + lang);
    }
  }
  function showNote(lang) {
    var old = document.querySelector('.lang-note');
    if (old) old.parentNode.removeChild(old);
    if (!NOTE[lang]) return;
    var main = document.querySelector('main');
    if (!main) return;
    var d = document.createElement('div');
    d.className = 'lang-note';
    d.textContent = NOTE[lang];
    main.insertBefore(d, main.firstChild);
  }
  function setLang(lang) {
    var l = norm(String(lang || '').toLowerCase());
    document.documentElement.lang = l;
    var cl = contentLang(l);
    var tt = document.querySelector('title[data-ko]');
    if (tt) document.title = cl === 'en' ? tt.getAttribute('data-en') : tt.getAttribute('data-ko');
    var md = document.querySelector('meta[name="description"][data-ko]');
    if (md) md.setAttribute('content', cl === 'en' ? md.getAttribute('data-en') : md.getAttribute('data-ko'));
    var btns = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < btns.length; i++) {
      btns[i].setAttribute('aria-pressed', btns[i].getAttribute('data-set-lang') === l ? 'true' : 'false');
    }
    syncAppLinks(l);
    syncLocalLinks(l);
    showNote(l);
    try { localStorage.setItem(KEY, l); localStorage.setItem(APP_KEY, l); } catch (e) {}
  }
  var initial = null;
  try {
    var sp = new URLSearchParams(location.search || '');
    var ql = (sp.get('lang') || '').toLowerCase();
    if (LANGS.indexOf(ql) >= 0) initial = ql;
  } catch (e) {}
  if (!initial) { try { initial = localStorage.getItem(KEY) || localStorage.getItem(APP_KEY); } catch (e) {} }
  initial = norm(initial || 'en');
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { setLang(initial); });
  else setLang(initial);
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-set-lang]') : null;
    if (!b) return;
    e.preventDefault();
    setLang(b.getAttribute('data-set-lang'));
  });
})();
