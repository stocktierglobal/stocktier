/* StockTier Global — StockAnalysis-style left drawer navigation (mobile-first, <1024px)
 *
 * One shared script for every surface (main board, stock/guide/compare/policy pages, /etf/, /pulse/).
 * It reads the current UI language from <html lang> (every surface's language switch already updates it)
 * and re-renders the drawer labels when the language changes.
 *
 * Include:  <link rel="stylesheet" href="{root}assets/nav-drawer.css">
 *           <script src="{root}assets/nav-drawer.js" data-root="{root}" data-surface="main|etf|pulse" defer></script>
 *   data-root   prefix that turns "index.html" / "etf/" into a working link from this page ("" · "../" · "../../" · "/")
 *   data-surface main | etf | pulse   (etf hides only the horizontal nav; its market tabs stay visible)
 *
 * Desktop (>=1024px) is untouched: CSS hides the burger and drawer there, and without JS nothing changes at all.
 */
(function () {
  'use strict';
  var script = document.currentScript || (function () { var a = document.getElementsByTagName('script'); return a[a.length - 1]; })();
  var ROOT = (script && script.getAttribute('data-root')) || '';
  var SURFACE = (script && script.getAttribute('data-surface')) || 'main';
  var de = document.documentElement;
  var meta = document.querySelector('meta[name="st-runtime"]');
  if (meta && meta.getAttribute('content') === 'mini') return;           /* Pickle mini-app keeps its own modal navigation */
  var header = document.querySelector('header.site-head, header.top');
  var row = header ? header.querySelector('.head-row, .top-row') : null;
  if (!row) return;                                                        /* detail pages (no global header) */

  de.classList.add('nav-js');
  de.classList.add('surface-' + SURFACE);

  var T = {
    en: {
      menu: 'Menu', close: 'Close menu', home: 'Home', watchlist: 'Watchlist', pulse: 'Market Pulse',
      stocks: 'Stocks', etfs: 'ETFs', etfBoard: 'ETF Board', etfCompare: 'ETF Compare', calc: 'Dividend Calculator',
      compare: 'Stock Compare', track: 'Track Record', guides: 'Guides', method: 'Methodology',
      glossary: 'Glossary', about: 'About', contact: 'Contact',
      sTier: 'S-Tier', stockBoard: 'Stock Board', globalMarkets: 'Global Markets',
      searchPh: 'Search ticker or company...', searchLabel: 'Search ticker or company'
    },
    ko: {
      menu: '메뉴', close: '메뉴 닫기', home: '홈', watchlist: '관심종목', pulse: '시황 트래커',
      stocks: '종목', etfs: 'ETF', etfBoard: 'ETF 보드', etfCompare: 'ETF 비교', calc: '배당 계산기',
      compare: '주식 비교', track: '검증 기록', guides: '가이드', method: '산출 방법론',
      glossary: '지표 용어사전', about: '소개', contact: '문의',
      sTier: 'S등급', stockBoard: '주식 보드', globalMarkets: '해외 기타 시장',
      searchPh: '종목·티커 검색...', searchLabel: '종목 또는 티커 검색'
    },
    ja: {
      menu: 'メニュー', close: 'メニューを閉じる', home: 'ホーム', watchlist: 'ウォッチリスト', pulse: '市況',
      stocks: '銘柄', etfs: 'ETF', etfBoard: 'ETFボード', etfCompare: 'ETF比較', calc: '配当計算機',
      compare: '株式比較', track: '実績', guides: 'ガイド', method: '算出方法',
      glossary: '指標用語集', about: '紹介', contact: 'お問い合わせ',
      sTier: 'S評価', stockBoard: '株式ボード', globalMarkets: '海外のその他市場',
      searchPh: '銘柄・ティッカーを検索...', searchLabel: '銘柄またはティッカーを検索'
    },
    zh: {
      menu: '菜单', close: '关闭菜单', home: '首页', watchlist: '自选', pulse: '大盘',
      stocks: '股票', etfs: 'ETF', etfBoard: 'ETF看板', etfCompare: 'ETF对比', calc: '股息计算器',
      compare: '股票对比', track: '战绩', guides: '指南', method: '计算方法',
      glossary: '指标词典', about: '关于', contact: '联系我们',
      sTier: 'S级', stockBoard: '股票看板', globalMarkets: '海外其他市场',
      searchPh: '搜索股票或代码...', searchLabel: '搜索股票或代码'
    },
    id: {
      menu: 'Menu', close: 'Tutup menu', home: 'Beranda', watchlist: 'Daftar pantau', pulse: 'Pasar',
      stocks: 'Saham', etfs: 'ETF', etfBoard: 'Papan ETF', etfCompare: 'Bandingkan ETF', calc: 'Kalkulator Dividen',
      compare: 'Bandingkan Saham', track: 'Rekam Jejak', guides: 'Panduan', method: 'Metodologi',
      glossary: 'Glosarium', about: 'Tentang', contact: 'Kontak',
      sTier: 'Tier S', stockBoard: 'Papan Saham', globalMarkets: 'Pasar Global',
      searchPh: 'Cari ticker atau perusahaan...', searchLabel: 'Cari ticker atau perusahaan'
    }
  };
  /* 16×16 단색 선 아이콘 (currentColor stroke — 컬러 이모지 금지, StockAnalysis처럼 얇고 단정한 톤) */
  var ICO = {
    home: '<path d="M2.3 6.7 8 2.1l5.7 4.6v6.1a1 1 0 0 1-1 1H3.3a1 1 0 0 1-1-1z"/><path d="M6.2 13.8V9.3h3.6v4.5"/>',
    watch: '<path d="M8 2.1 9.9 6l4.2.6-3 3 .7 4.2L8 11.8l-3.8 2 .7-4.2-3-3L6.1 6z"/>',
    pulse: '<path d="M1.6 8.6h3L6.4 4l3 8.2 1.8-3.6h3.2"/>',
    stocks: '<path d="M2.2 2.4v11.4h11.6"/><path d="M4.6 10.6V8.4M7 10.6V5.6M9.4 10.6V7.2M11.8 10.6V4"/>',
    etfs: '<path d="M8 2.2 13.7 5.1 8 8 2.3 5.1z"/><path d="M2.3 8.1 8 11l5.7-2.9"/><path d="M2.3 11.1 8 14l5.7-2.9"/>',
    track: '<circle cx="8" cy="8" r="5.9"/><path d="m5.3 8.2 1.9 1.9 3.5-4"/>',
    guides: '<path d="M8 4.3C6.6 3.2 4.6 2.9 2.4 3.1v9c2.2-.2 4.2.1 5.6 1.2 1.4-1.1 3.4-1.4 5.6-1.2v-9C11.4 2.9 9.4 3.2 8 4.3z"/><path d="M8 4.3v9"/>',
    method: '<path d="M2.4 4.4h5.2M11.2 4.4h2.4M2.4 8h1.6M7.6 8h6M2.4 11.6h5.2M11.2 11.6h2.4"/><circle cx="9.4" cy="4.4" r="1.5"/><circle cx="5.8" cy="8" r="1.5"/><circle cx="9.4" cy="11.6" r="1.5"/>'
  };
  function svgIco(name) {
    var p = ICO[name];
    if (!p) return '';
    return '<svg class="nd-svg" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + p + '</svg>';
  }
  var MARKETS = ['US', 'KR', 'JP', 'HK', 'TW', 'IN', 'AU', 'CA', 'EU', 'ID'];
  var ETF_MARKETS = ['US', 'KR', 'JP', 'HK', 'TW', 'IN', 'AU', 'CA', 'EU'];
  /* 앞줄 시장 — EN: US 전용처럼 US만 · KO: KR·US · JA: JP·US · ZH: HK·US · ID: ID·US.
     나머지 시장은 Stocks ▾ 안의 'Global Markets ▾'(KO: 해외 기타 시장 ▾) 하위 아코디언에 접어 둔다. */
  var PINNED = { en: ['US'], ko: ['KR', 'US'], ja: ['JP', 'US'], zh: ['HK', 'US'], id: ['ID', 'US'] };
  function pinnedFor(lg) { return PINNED[lg] || PINNED.en; }

  function lang() {
    var l = String(de.getAttribute('lang') || 'en').toLowerCase();
    if (l.indexOf('zh') === 0) return 'zh';
    if (l.indexOf('ko') === 0) return 'ko';
    if (l.indexOf('ja') === 0) return 'ja';
    if (l.indexOf('id') === 0 || l.indexOf('in') === 0) return 'id';
    return 'en';
  }
  function L(k) { var t = T[lang()] || T.en; return t[k] != null ? t[k] : T.en[k]; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function withLang(u) {
    var lg = lang();
    if (lg === 'en' || u.indexOf('lang=') >= 0) return u;
    var h = '', i = u.indexOf('#');
    if (i >= 0) { h = u.slice(i); u = u.slice(0, i); }
    return u + (u.indexOf('?') >= 0 ? '&' : '?') + 'lang=' + lg + h;
  }
  function homeHref() { return withLang(ROOT + 'index.html'); }

  function activeState() {
    var path = location.pathname || '';
    var res = { market: '', home: false, compare: false, etf: false, etfSlug: '', etfMarket: '', slug: '', grade: '' };
    try { res.grade = String(new URLSearchParams(location.search || '').get('grade') || '').toUpperCase(); } catch (e) {}
    var m = /^\/(us|kr|jp|hk|tw|in|au|ca|eu|id)\/[^\/]+\/?$/i.exec(path);
    if (m) res.market = m[1].toUpperCase();
    if (/^\/compare\//.test(path)) res.compare = true;
    if (/^\/etf\//.test(path)) {
      res.etf = true;
      try { res.etfMarket = String(new URLSearchParams(location.search || '').get('market') || '').toUpperCase(); } catch (e) {}
      if (/^\/etf\/compare\//.test(path)) res.etfSlug = 'compare';
      else if (/^\/etf\/calculator\//.test(path)) res.etfSlug = 'calc';
      else if (/^\/etf\/track-record\//.test(path)) res.etfSlug = 'track';
      else if (/^\/etf\/methodology\//.test(path)) res.etfSlug = 'method';
      else if (/^\/etf\/guides\//.test(path)) res.etfSlug = 'guides';
      else if (/^\/etf\/glossary\//.test(path)) res.etfSlug = 'glossary';
      else if (/^\/etf\/about\//.test(path)) res.etfSlug = 'about';
      else if (/^\/etf\/contact\//.test(path)) res.etfSlug = 'contact';
      else res.etfSlug = 'board';
    }
    if (/^\/track-record\//.test(path)) res.slug = 'track';
    else if (/^\/guides\//.test(path)) res.slug = 'guides';
    else if (/^\/methodology\//.test(path)) res.slug = 'methodology';
    else if (/^\/glossary\//.test(path)) res.slug = 'glossary';
    else if (/^\/about\//.test(path)) res.slug = 'about';
    else if (/^\/contact\//.test(path)) res.slug = 'contact';
    else if (/^\/pulse\//.test(path)) res.slug = 'pulse';
    else if (/^\/charttier\//.test(path)) res.slug = 'charttier';
    if (!res.market && !res.etf && !res.compare && !res.slug && (/^\/$/.test(path) || /\/index\.html$/i.test(path))) {
      var mk = '';
      try { mk = String(new URLSearchParams(location.search || '').get('market') || '').toUpperCase(); } catch (e) {}
      if (!mk) mk = String(de.getAttribute('data-st-market') || '').toUpperCase();
      res.market = mk || 'US';
      res.home = true;
    }
    return res;
  }

  var burger = document.createElement('button');
  burger.type = 'button';
  burger.className = 'nd-burger';
  burger.setAttribute('aria-controls', 'ndDrawer');
  burger.setAttribute('aria-expanded', 'false');
  burger.setAttribute('aria-label', L('menu'));
  burger.innerHTML = '<svg class="nd-burger-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>';
  row.insertBefore(burger, row.firstChild);

  var scrim = null, drawer = null, lastFocus = null, renderedLang = '';

  function build() {
    scrim = document.createElement('div');
    scrim.className = 'nd-scrim';
    scrim.setAttribute('aria-hidden', 'true');
    document.body.appendChild(scrim);
    drawer = document.createElement('aside');
    drawer.className = 'nd-drawer';
    drawer.id = 'ndDrawer';
    drawer.setAttribute('role', 'dialog');
    drawer.setAttribute('aria-modal', 'true');
    drawer.setAttribute('aria-hidden', 'true');
    document.body.appendChild(drawer);
    scrim.addEventListener('click', close);
    drawer.addEventListener('click', function (e) {
      var t = e.target;
      var a = t && t.closest ? t.closest('a') : null;
      if (a) {
        if (a.getAttribute('data-nd-watch') === '1') {
          var chip = document.querySelector('#gradeChips .chip.watch');
          if (chip) {
            e.preventDefault();
            if (chip.getAttribute('aria-pressed') !== 'true') chip.click();
            close();
            scrollTopNow();
            return;
          }
        }
        close();          /* normal link — navigation takes over */
        return;
      }
      var b = t && t.closest ? t.closest('.nd-close') : null;
      if (b) { close(); }
    });
    drawer.addEventListener('submit', function (e) {
      var f = e.target && e.target.closest ? e.target.closest('.nd-search') : null;
      if (!f) return;
      var inp = f.querySelector('input[name="q"]');
      var v = inp ? String(inp.value || '').trim() : '';
      var s = document.getElementById('search') || document.getElementById('etfQ');
      if (!v || s) {
        e.preventDefault();
        if (v && s) {
          s.value = v;
          try { s.dispatchEvent(new Event('input', { bubbles: true })); } catch (err) { if (s.oninput) s.oninput(); }
          scrollTopNow();
          try { s.blur(); } catch (err2) {}
        }
        close();
      }
    });
  }

  function scrollTopNow() { try { window.scrollTo({ top: 0, behavior: 'instant' }); } catch (e) { window.scrollTo(0, 0); } }

  function render() {
    if (!drawer) return;
    var st = activeState();
    var cur = lang();
    renderedLang = cur;
    /* 메뉴는 이모지 없는 텍스트 + 16×16 단색 선 아이콘 — StockAnalysis처럼 단정한 금융 사이트 느낌(하위 항목은 들여쓰기만) */
    var item = function (href, label, active, ico) {
      return '<a class="nd-item" href="' + esc(href) + '"' + (active ? ' aria-current="page"' : '') + '>' + svgIco(ico) + '<span class="nd-tx">' + esc(label) + '</span></a>';
    };
    var sub = function (href, label, active) {
      return '<a href="' + esc(withLang(href)) + '"' + (active ? ' aria-current="page"' : '') + '>' + esc(label) + '</a>';
    };
    var stocksOpen = st.market || st.compare || st.grade === 'S';
    var pinned = pinnedFor(cur);
    var defMk = pinned[0] || 'US';
    var restMk = MARKETS.filter(function (m) { return m !== defMk; });
    var restOpen = !!st.market && st.market !== defMk;
    var etfDefMk = ETF_MARKETS.indexOf(defMk) >= 0 ? defMk : 'US';
    var etfRest = ETF_MARKETS.filter(function (m) { return m !== etfDefMk; });
    var etfRestOpen = st.etf && st.etfSlug === 'board' && !!st.etfMarket && st.etfMarket !== etfDefMk;
    var etfOpen = st.etf;
    var searchAction = SURFACE === 'etf' ? ROOT + 'etf/' : ROOT + 'index.html';
    var h = '';
    h += '<div class="nd-head"><span class="nd-brand">STOCKTIER<span class="nd-badge">GLOBAL</span></span>' +
         '<button type="button" class="nd-close" aria-label="' + esc(L('close')) + '">\u2715</button></div>';
    h += '<div class="nd-scroll">';
    h += '<form class="nd-search" role="search" action="' + esc(searchAction) + '" method="get">' +
         '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>' +
         '<input type="search" name="q" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="' + esc(L('searchPh')) + '" aria-label="' + esc(L('searchLabel')) + '">' +
         (cur !== 'en' ? '<input type="hidden" name="lang" value="' + esc(cur) + '">' : '') +
         '</form>';
    h += '<nav class="nd-nav" aria-label="' + esc(L('menu')) + '">';
    h += item(homeHref(), L('home'), st.home, 'home');
    h += '<a class="nd-item" data-nd-watch="1" href="' + esc(withLang(ROOT + 'index.html?watch=1')) + '">' + svgIco('watch') + '<span class="nd-tx">' + esc(L('watchlist')) + '</span></a>';
    h += item(withLang(ROOT + 'pulse/'), L('pulse'), st.slug === 'pulse', 'pulse');
    /* Stocks ▾ — Stock Board(언어 기본 시장) · Stock Compare · Global Markets ▾(나머지 시장) */
    h += '<details class="nd-acc"' + (stocksOpen ? ' open' : '') + '><summary>' + svgIco('stocks') + '<span class="nd-tx">' + esc(L('stocks')) + '</span>' +
         '<span class="nd-chev" aria-hidden="true">\u25BE</span></summary><div class="nd-sub nd-sub-list">';
    h += sub(ROOT + 'index.html?market=' + defMk.toLowerCase(), L('stockBoard'), st.home && st.market === defMk);
    h += sub(ROOT + 'compare/', L('compare'), st.compare);
    h += '<details class="nd-subacc"' + (restOpen ? ' open' : '') + '><summary>' + esc(L('globalMarkets')) +
         '<span class="nd-chev" aria-hidden="true">\u25BE</span></summary><div class="nd-sub">';
    for (var j = 0; j < restMk.length; j++) {
      var rmk = restMk[j];
      h += sub(ROOT + 'index.html?market=' + rmk.toLowerCase(), rmk, st.market === rmk);
    }
    h += '</div></details>';
    h += '</div></details>';
    /* ETFs ▾ — ETF Board(언어 기본 시장) · ETF Compare · Dividend Calculator · Global Markets ▾(ETF 나머지 시장) */
    h += '<details class="nd-acc"' + (etfOpen ? ' open' : '') + '><summary>' + svgIco('etfs') + '<span class="nd-tx">' + esc(L('etfs')) + '</span>' +
         '<span class="nd-chev" aria-hidden="true">\u25BE</span></summary><div class="nd-sub nd-sub-list">';
    h += sub(ROOT + 'etf/index.html?market=' + etfDefMk.toLowerCase(), L('etfBoard'), st.etf && st.etfSlug === 'board' && (!st.etfMarket || st.etfMarket === etfDefMk));
    h += sub(ROOT + 'etf/compare/', L('etfCompare'), st.etf && st.etfSlug === 'compare');
    h += sub(ROOT + 'etf/calculator/', L('calc'), st.etf && st.etfSlug === 'calc');
    h += '<details class="nd-subacc"' + (etfRestOpen ? ' open' : '') + '><summary>' + esc(L('globalMarkets')) +
         '<span class="nd-chev" aria-hidden="true">\u25BE</span></summary><div class="nd-sub">';
    for (var e = 0; e < etfRest.length; e++) {
      var emk = etfRest[e];
      h += sub(ROOT + 'etf/index.html?market=' + emk.toLowerCase(), emk, st.etf && st.etfSlug === 'board' && st.etfMarket === emk);
    }
    h += '</div></details>';
    h += '</div></details>';
    h += item(withLang(ROOT + 'track-record/'), L('track'), st.slug === 'track' || st.etfSlug === 'track', 'track');
    h += item(withLang(ROOT + 'guides/'), L('guides'), st.slug === 'guides' || st.etfSlug === 'guides', 'guides');
    h += item(withLang(ROOT + 'methodology/'), L('method'), st.slug === 'methodology' || st.etfSlug === 'method', 'method');
    h += '</nav>';
    h += '<div class="nd-sep" aria-hidden="true"></div>';
    h += '<div class="nd-more">' +
         '<a href="' + esc(withLang(ROOT + 'glossary/')) + '"' + ((st.slug === 'glossary' || st.etfSlug === 'glossary') ? ' aria-current="page"' : '') + '>' + esc(L('glossary')) + '</a>' +
         '<a href="' + esc(withLang(ROOT + 'about/')) + '"' + ((st.slug === 'about' || st.etfSlug === 'about') ? ' aria-current="page"' : '') + '>' + esc(L('about')) + '</a>' +
         '<a href="' + esc(withLang(ROOT + 'contact/')) + '"' + ((st.slug === 'contact' || st.etfSlug === 'contact') ? ' aria-current="page"' : '') + '>' + esc(L('contact')) + '</a>' +
         '<a href="' + esc(withLang(ROOT + 'charttier/')) + '">ChartTier</a>' +
         '</div>';
    h += '</div>';
    drawer.innerHTML = h;
  }

  function onKey(e) {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); return; }
    if (e.key === 'Tab' && drawer) {
      var els = drawer.querySelectorAll('a[href], button:not([disabled]), input:not([type="hidden"]), summary');
      if (!els.length) return;
      var first = els[0], last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  }

  function open() {
    if (!drawer) build();
    render();
    lastFocus = document.activeElement;
    burger.setAttribute('aria-label', L('menu'));
    burger.setAttribute('aria-expanded', 'true');
    scrim.classList.add('open');
    drawer.classList.add('open');
    drawer.setAttribute('aria-hidden', 'false');
    drawer.setAttribute('aria-modal', 'true');
    de.classList.add('nd-lock');
    document.addEventListener('keydown', onKey, true);
    var f = drawer.querySelector('.nd-search input') || drawer.querySelector('.nd-close');
    if (f) { try { f.focus({ preventScroll: true }); } catch (e) {} }
  }

  function close() {
    if (!drawer) return;
    drawer.classList.remove('open');
    scrim.classList.remove('open');
    drawer.setAttribute('aria-hidden', 'true');
    burger.setAttribute('aria-expanded', 'false');
    de.classList.remove('nd-lock');
    document.removeEventListener('keydown', onKey, true);
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  }

  burger.addEventListener('click', function () {
    if (drawer && drawer.classList.contains('open')) close(); else open();
  });

  /* Language switch on any surface changes <html lang> — relabel the drawer (open or next time it opens). */
  if (window.MutationObserver) {
    var mo = new MutationObserver(function () {
      if (!drawer) return;
      if (lang() !== renderedLang) render();
    });
    mo.observe(de, { attributes: true, attributeFilter: ['lang', 'data-st-market'] });
  }
})();
