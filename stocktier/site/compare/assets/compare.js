/* StockTier Global — /compare/ 인터랙티브 비교 (2종목 + 최대 3종목)
   · /data/compare_data.json (주식 643 + ETF 535 = 1,178종목) 로드
   · ?a=US:SPY&b=US:QQQ (선택 ?c=…) 쿼리로 상태 공유 · Copy Compare Link
   · 언어(5개국어)·테마는 site.js(언어팩)와 공유 — html[lang] 변화를 감지해 동적 결과를 다시 그린다. */
(function () {
  'use strict';
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var DICT = {
    en: {
      tier: 'Tier', score: 'Score', five: 'Five-axis score comparison', levels: 'Reference price levels & key figures', scroll_hint: 'Swipe sideways to see every card →',
      axes: ['Trend', 'RS vs index', 'Volume & flow', 'Momentum', 'Valuation'],
      price: 'Price', support: 'Support zone', exit: 'Downside ref', resistance: 'Resistance +10%',
      size_stock: 'Market cap', size_etf: 'Net assets (AUM)', size_mixed: 'Market cap / AUM',
      fee: 'Expense ratio', div: 'Dividend yield',
      as_of: 'As of', view_detail: 'View detail page ↗', type_stock: 'STOCK', type_etf: 'ETF',
      sum_lead: '{w} has the higher score — {s} vs {s2} pts',
      sum_tie: 'Same score — {s} pts',
      sum_axes: '{w} leads {n} of 5 axes',
      copied: 'Compare link copied', copy_fail: 'Copy failed — copy the URL from the address bar',
      not_found: 'No matching ticker or name',
      placeholder: 'Ticker / name',
      add_c: '+ Add third', remove_c: 'Remove third',
      pick_hint: 'Pick two instruments above to compare.',
      aria_a: 'Search stock or ETF A', aria_b: 'Search stock or ETF B', aria_c: 'Search stock or ETF C',
      rm: 'Remove'
    },
    ko: {
      tier: '종합 등급', score: '종합 점수', five: '5대 축 점수 비교', levels: '참고 가격대 · 핵심 지표', scroll_hint: '옆으로 밀어 모든 카드 보기 →',
      axes: ['추세', '상대강도', '수급·거래량', '모멘텀', '가치'],
      price: '현재가', support: '지지 참고대', exit: '하방 이탈', resistance: '저항 +10%',
      size_stock: '시가총액', size_etf: '순자산 (AUM)', size_mixed: '시가총액 / 순자산',
      fee: '운용보수', div: '배당수익률',
      as_of: '기준일', view_detail: '상세 페이지 보기 ↗', type_stock: '주식', type_etf: 'ETF',
      sum_lead: '{w}가 {s}점으로 더 높습니다 ({s2}점 대비)',
      sum_tie: '종합 점수 동점 — {s}점',
      sum_axes: '{w}가 5대 축 중 {n}개에서 앞섬',
      copied: '비교 링크를 복사했어요', copy_fail: '복사에 실패했어요 — 주소창 URL을 복사해 주세요',
      not_found: '일치하는 티커·종목명이 없어요',
      placeholder: '종목·티커 검색',
      add_c: '+ 3번째 추가', remove_c: '3번째 빼기',
      pick_hint: '위에서 두 종목을 선택하면 나란히 비교합니다.',
      aria_a: '주식·ETF A 검색', aria_b: '주식·ETF B 검색', aria_c: '주식·ETF C 검색',
      rm: '빼기'
    },
    ja: {
      tier: '総合格付', score: '総合スコア', five: '5軸スコア比較', levels: '参考価格帯・主要指標', scroll_hint: '横にスワイプしてすべてのカードを表示 →',
      axes: ['トレンド', '相対強度', '需給・出来高', 'モメンタム', 'バリュエーション'],
      price: '現在値', support: 'サポート参考帯', exit: '下値参考', resistance: '上値抵抗 +10%',
      size_stock: '時価総額', size_etf: '純資産 (AUM)', size_mixed: '時価総額 / 純資産',
      fee: '経費率', div: '配当利回り',
      as_of: '基準日', view_detail: '詳細ページを見る ↗', type_stock: '株式', type_etf: 'ETF',
      sum_lead: '{w} が {s} 点で上回ります（{s2} 点比）',
      sum_tie: '総合スコア同点 — {s} 点',
      sum_axes: '{w} が5軸のうち {n} 軸で先行',
      copied: '比較リンクをコピーしました', copy_fail: 'コピーに失敗しました — アドレスバーのURLをコピーしてください',
      not_found: '一致するティッカー・銘柄名はありません',
      placeholder: 'ティッカー',
      add_c: '+ 3件目を追加', remove_c: '3件目を外す',
      pick_hint: '上で2銘柄を選ぶと並べて比較します。',
      aria_a: '株式・ETF A を検索', aria_b: '株式・ETF B を検索', aria_c: '株式・ETF C を検索',
      rm: '外す'
    },
    zh: {
      tier: '综合等级', score: '综合评分', five: '五大轴评分对比', levels: '参考价位 · 关键指标', scroll_hint: '左右滑动查看全部卡片 →',
      axes: ['趋势', '相对强度', '资金·成交量', '动量', '估值'],
      price: '现价', support: '支撑参考区', exit: '下行参考', resistance: '上方阻力 +10%',
      size_stock: '市值', size_etf: '净资产 (AUM)', size_mixed: '市值 / 净资产',
      fee: '费率', div: '股息率',
      as_of: '基准日', view_detail: '查看详情页 ↗', type_stock: '股票', type_etf: 'ETF',
      sum_lead: '{w} 评分更高 — {s} 分 vs {s2} 分',
      sum_tie: '综合评分相同 — {s} 分',
      sum_axes: '{w} 在五大轴中领先 {n} 轴',
      copied: '已复制对比链接', copy_fail: '复制失败 — 请复制地址栏中的 URL',
      not_found: '没有匹配的代码或名称',
      placeholder: '代码·名称',
      add_c: '+ 添加第三个', remove_c: '移除第三个',
      pick_hint: '选择上方两个标的即可并排对比。',
      aria_a: '搜索股票·ETF A', aria_b: '搜索股票·ETF B', aria_c: '搜索股票·ETF C',
      rm: '移除'
    },
    id: {
      tier: 'Tier', score: 'Skor', five: 'Perbandingan skor lima sumbu', levels: 'Level harga referensi & metrik utama', scroll_hint: 'Geser ke samping untuk melihat semua kartu →',
      axes: ['Tren', 'Kekuatan relatif', 'Volume & aliran', 'Momentum', 'Valuasi'],
      price: 'Harga', support: 'Zona support', exit: 'Referensi bawah', resistance: 'Resistance +10%',
      size_stock: 'Kapitalisasi pasar', size_etf: 'Aset bersih (AUM)', size_mixed: 'Kapitalisasi / AUM',
      fee: 'Beban pengelolaan', div: 'Imbal hasil dividen',
      as_of: 'Per tanggal', view_detail: 'Lihat halaman detail ↗', type_stock: 'SAHAM', type_etf: 'ETF',
      sum_lead: '{w} skornya lebih tinggi — {s} vs {s2} poin',
      sum_tie: 'Skor sama — {s} poin',
      sum_axes: '{w} unggul {n} dari 5 sumbu',
      copied: 'Tautan perbandingan disalin', copy_fail: 'Gagal menyalin — salin URL dari bilah alamat',
      not_found: 'Tidak ada ticker atau nama yang cocok',
      placeholder: 'Ticker / nama',
      add_c: '+ Tambah ketiga', remove_c: 'Hapus ketiga',
      pick_hint: 'Pilih dua instrumen di atas untuk membandingkan.',
      aria_a: 'Cari saham atau ETF A', aria_b: 'Cari saham atau ETF B', aria_c: 'Cari saham atau ETF C',
      rm: 'Hapus'
    }
  };

  var SIZE_SYM = { USD: '$', KRW: '₩', JPY: '¥', HKD: 'HK$', TWD: 'NT$', INR: '₹', CAD: 'C$', AUD: 'A$', IDR: 'Rp ', EUR: '€', GBP: '£', CHF: 'CHF ', DKK: 'kr ', SEK: 'kr ', NOK: 'kr ' };

  var state = { items: [], map: {}, boot: null, a: null, b: null, c: null, lastLang: 'en' };
  var els = {};

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function curLang() {
    var de = document.documentElement;
    var l = String(de.getAttribute('data-lang') || de.getAttribute('lang') || 'en').toLowerCase();
    if (l === 'zh-cn' || l === 'zh-tw' || l.indexOf('zh') === 0) return 'zh';
    return LANGS.indexOf(l) >= 0 ? l : 'en';
  }
  function T(lang) { return DICT[lang] || DICT.en; }
  function num(v, dec) {
    try {
      return Number(v).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
    } catch (e) { return String(v); }
  }
  function fmtScore(v) {
    if (v == null || isNaN(Number(v))) return '—';
    var n = Number(v);
    return (Math.round(n * 10) / 10 === Math.round(n)) ? String(Math.round(n)) : n.toFixed(1);
  }
  function fmtPct(v) {
    if (v == null || isNaN(Number(v))) return '—';
    var n = Number(v);
    return (n >= 0 ? '+' : '') + n.toFixed(2) + '%';
  }
  function fmtPrice(v, cur, lang) {
    if (v == null || isNaN(Number(v))) return '—';
    var f = Number(v);
    cur = cur || 'USD';
    if (cur === 'KRW') return num(f, 0) + (lang === 'ko' ? '원' : ' KRW');
    if (cur === 'JPY') return '¥' + num(f, 0);
    if (cur === 'HKD') return 'HK$' + num(f, 2);
    if (cur === 'TWD') return 'NT$' + num(f, 2);
    if (cur === 'INR') return '₹' + num(f, 2);
    if (cur === 'CAD') return 'C$' + num(f, 2);
    if (cur === 'AUD') return 'A$' + num(f, 2);
    if (cur === 'IDR') return 'Rp ' + num(f, 0);
    if (cur === 'EUR') return '€' + num(f, 2);
    if (cur === 'GBP') return '£' + num(f, 2);
    if (cur === 'CHF') return 'CHF ' + num(f, 2);
    if (cur === 'DKK' || cur === 'SEK' || cur === 'NOK') return 'kr ' + num(f, 2);
    return '$' + num(f, 2);
  }
  function sizeWest(v, sym) {
    if (v >= 1e12) return sym + (v / 1e12).toFixed(2) + 'T';
    if (v >= 1e9) return sym + (v / 1e9).toFixed(2) + 'B';
    if (v >= 1e6) return sym + (v / 1e6).toFixed(1) + 'M';
    if (v >= 1e3) return sym + (v / 1e3).toFixed(1) + 'K';
    return sym + num(v, 0);
  }
  function fmtSize(v, cur, lang) {
    if (v == null || isNaN(Number(v)) || Number(v) <= 0) return '—';
    v = Number(v); cur = cur || 'USD';
    var sym = SIZE_SYM[cur] || (cur + ' ');
    if (cur === 'KRW' && (lang === 'ko' || lang === 'ja' || lang === 'zh')) {
      if (lang === 'ko') return v >= 1e12 ? num(v / 1e12, 2) + '조 원' : num(v / 1e8, 0) + '억 원';
      if (lang === 'ja') return v >= 1e12 ? num(v / 1e12, 2) + '兆ウォン' : num(v / 1e8, 0) + '億ウォン';
      return v >= 1e12 ? num(v / 1e12, 2) + '万亿韩元' : num(v / 1e8, 0) + '亿韩元';
    }
    if (cur === 'JPY' && (lang === 'ko' || lang === 'ja' || lang === 'zh')) {
      if (lang === 'ko') return v >= 1e12 ? num(v / 1e12, 2) + '조 엔' : num(v / 1e8, 0) + '억 엔';
      if (lang === 'ja') return v >= 1e12 ? num(v / 1e12, 2) + '兆円' : num(v / 1e8, 0) + '億円';
      return v >= 1e12 ? num(v / 1e12, 2) + '万亿日元' : num(v / 1e8, 0) + '亿日元';
    }
    return sizeWest(v, sym);
  }
  function nm(it, lang) {
    if (!it || !it.nm) return it ? it.tk : '';
    return it.nm[lang] || it.nm.en || it.tk;
  }
  /* 표시명 — 한국(KR) 종목·ETF 는 종목코드 대신 종목명(한/영), 그 외는 티커 */
  function disp(it, lang) {
    if (!it) return '';
    return it.mk === 'KR' ? nm(it, lang) : it.tk;
  }
  function subDisp(it) {
    if (!it) return '';
    if (it.mk === 'KR') return it.ty === 'etf' ? 'KRX' : (it.ex || 'KRX');
    return it.tk;
  }
  function metaLine(it, lang, t) {
    var parts = [];
    var szLab = it.ty === 'etf' ? t.size_etf : t.size_stock;
    var sz = fmtSize(it.sz, it.szc, lang);
    if (sz !== '—') parts.push(szLab + ' ' + sz);
    if (it.ty === 'etf' && it.er != null && !isNaN(Number(it.er))) parts.push(t.fee + ' ' + Number(it.er).toFixed(2) + '%');
    if (it.bd) parts.push(t.as_of + ' ' + String(it.bd).replace(/-/g, '\u2011'));
    return parts.join(' · ');
  }
  function olText(it, lang) {
    var texts = (state.boot && state.boot.olTexts) || {};
    var row = texts[it.ol] || texts.b_mixed || texts.c_weak;
    return row ? (row[lang] || row.en || '') : '';
  }
  function olLabel(lang) {
    var lab = (state.boot && state.boot.olLabel) || {};
    return lab[lang] || lab.en || 'One-liner';
  }
  function typeLabel(it, t) { return it.ty === 'etf' ? t.type_etf : t.type_stock; }

  function selectedKeys() {
    var out = [];
    if (state.a) out.push(state.a);
    if (state.b) out.push(state.b);
    if (state.c) out.push(state.c);
    return out;
  }
  function selectedItems() {
    return selectedKeys().map(function (k) { return state.map[k]; }).filter(Boolean);
  }

  function syncUrl() {
    try {
      var sp = new URLSearchParams(location.search || '');
      var parts = [];
      sp.forEach(function (v, k) {
        if (k === 'a' || k === 'b' || k === 'c') return;
        parts.push(encodeURIComponent(k) + '=' + encodeURIComponent(v));
      });
      if (state.a) parts.push('a=' + state.a);
      if (state.b) parts.push('b=' + state.b);
      if (state.c) parts.push('c=' + state.c);
      var qs = parts.join('&');
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : '') + (location.hash || ''));
    } catch (e) {}
  }
  function parseQuery() {
    var sp;
    try { sp = new URLSearchParams(location.search || ''); } catch (e) { sp = null; }
    var a = sp ? sp.get('a') : null, b = sp ? sp.get('b') : null, c = sp ? sp.get('c') : null;
    var def = (state.boot && state.boot.default) || {};
    state.a = (a && state.map[a]) ? a : ((def.a && state.map[def.a]) ? def.a : state.items[0].k);
    state.b = (b && state.map[b]) ? b : ((def.b && state.map[def.b]) ? def.b : state.items[1].k);
    state.c = (c && state.map[c]) ? c : null;
  }

  /* ---------------- cards / results ---------------- */
  function cardHtml(it, lang, t) {
    var g = it.g || 'C';
    var ch = Number(it.ch || 0);
    var cls = ch > 0 ? 'up' : (ch < 0 ? 'down' : 'flat');
    var arrow = ch > 0 ? '▲' : (ch < 0 ? '▼' : '');
    var href = it.url + (lang !== 'en' ? ('?lang=' + encodeURIComponent(lang)) : '');
    var mkName = (state.boot.market && state.boot.market[it.mk]) ? (state.boot.market[it.mk][lang] || state.boot.market[it.mk].en) : it.mk;
    return '<article class="cmp-card g-' + esc(g) + '">' +
      '<div class="cmp-card-top">' +
        '<div class="cmp-card-id">' +
          '<div class="cmp-tags"><span class="badge brand">' + esc(typeLabel(it, t)) + '</span><span class="badge">' + esc(mkName) + '</span><span class="badge mono cmp-ex">' + esc(it.ex || it.mk) + '</span></div>' +
          '<h3 class="cmp-name">' + esc(nm(it, lang)) + '</h3>' +
          '<div class="cmp-ticker mono">' + esc(subDisp(it)) + '</div>' +
        '</div>' +
        '<div class="cmp-grade"><span class="grade lg ' + esc(g) + '">' + esc(g) + '</span>' +
          '<span class="cmp-score mono">' + fmtScore(it.s) + '<small>/100</small></span></div>' +
      '</div>' +
      '<div class="cmp-pxblock">' +
      '<div class="cmp-price-row"><span class="cmp-px-k">' + esc(t.price) + '</span>' +
        '<span class="cmp-price mono">' + esc(fmtPrice(it.px, it.cur, lang)) + '</span>' +
        '<span class="cmp-chg ' + cls + '">' + arrow + ' ' + esc(fmtPct(it.ch)) + '</span></div>' +
      '<div class="cmp-lv-grid">' +
        '<div class="cmp-lv"><span class="k">' + esc(t.support) + '</span><b class="mono">' + esc(fmtPrice(it.lv.sup, it.cur, lang)) + '</b></div>' +
        '<div class="cmp-lv"><span class="k">' + esc(t.exit) + '</span><b class="mono">' + esc(fmtPrice(it.lv.exit, it.cur, lang)) + '</b></div>' +
        '<div class="cmp-lv"><span class="k">' + esc(t.resistance) + '</span><b class="mono">' + esc(fmtPrice(it.lv.res, it.cur, lang)) + '</b></div>' +
      '</div>' +
      '</div>' +
      '<div class="onetake"><span class="ot-lab">' + esc(olLabel(lang)) + '</span><p class="ot-text">' + esc(olText(it, lang)) + '</p></div>' +
      '<div class="cmp-card-meta">' + esc(metaLine(it, lang, t)) + '</div>' +
      '<a class="btn ghost cmp-detail" href="' + esc(href) + '">' + esc(t.view_detail) + '</a>' +
    '</article>';
  }

  function tableHtml(list, lang, t) {
    var n = list.length;
    function best(vals, higherBetter) {
      var max = -Infinity, min = Infinity, i;
      for (i = 0; i < vals.length; i++) {
        var v = Number(vals[i]);
        if (!isNaN(v)) { if (v > max) max = v; if (v < min) min = v; }
      }
      return vals.map(function (v) { v = Number(v); if (isNaN(v)) return false; return higherBetter ? (v === max && max !== min) : false; });
    }
    function row(label, cells, wins) {
      var s = '<tr><th scope="row">' + esc(label) + '</th>';
      for (var i = 0; i < n; i++) {
        s += '<td class="mono' + (wins && wins[i] ? ' win' : '') + '">' + cells[i] + '</td>';
      }
      return s + '</tr>';
    }
    var rows = [];
    // 참고 가격대(현재가·지지 참고대·하방 이탈·상단 저항)를 먼저, 그 아래 등급·점수·규모 — 5대 축은 아래 컴팩트 바 전용
    rows.push(row(t.price, list.map(function (it) { return esc(fmtPrice(it.px, it.cur, lang)); })));
    rows.push(row(t.support, list.map(function (it) {
      var s = esc(fmtPrice(it.lv.sup, it.cur, lang));
      if (it.lv.smin != null && it.lv.smax != null) s += ' <span class="faint">(' + esc(fmtPrice(it.lv.smin, it.cur, lang)) + ' ~ ' + esc(fmtPrice(it.lv.smax, it.cur, lang)) + ')</span>';
      return s;
    })));
    rows.push(row(t.exit, list.map(function (it) { return esc(fmtPrice(it.lv.exit, it.cur, lang)); })));
    rows.push(row(t.resistance, list.map(function (it) { return esc(fmtPrice(it.lv.res, it.cur, lang)); })));
    rows.push(row(t.tier, list.map(function (it) { return '<span class="grade sm ' + esc(it.g) + '">' + esc(it.g) + '</span>'; })));
    var sv = list.map(function (it) { return it.s; });
    rows.push(row(t.score, sv.map(function (v) { return fmtScore(v) + ' <span class="faint">/ 100</span>'; }), best(sv, true)));
    var allEtf = list.every(function (it) { return it.ty === 'etf'; });
    var allStock = list.every(function (it) { return it.ty === 'stock'; });
    var szLab = allEtf ? t.size_etf : (allStock ? t.size_stock : t.size_mixed);
    rows.push(row(szLab, list.map(function (it) { return esc(fmtSize(it.sz, it.szc, lang)); })));
    if (allEtf) {
      rows.push(row(t.fee, list.map(function (it) { return it.er == null ? '—' : Number(it.er).toFixed(2) + '%'; })));
      rows.push(row(t.div, list.map(function (it) { return it.dy == null ? '—' : Number(it.dy).toFixed(2) + '%'; })));
    }
    rows.push(row(t.as_of, list.map(function (it) { return esc(it.bd || '—'); })));
    var head = '<tr><th></th>' + list.map(function (it) { return '<th scope="col" class="mono">' + esc(it.tk) + '</th>'; }).join('') + '</tr>';
    return '<div class="table-wrap cmp-table-wrap"><table class="cmp-table"><thead>' + head + '</thead><tbody>' + rows.join('') + '</tbody></table></div>';
  }

  function axesHtml(list, lang, t) {
    var n = list.length;
    var legend = list.map(function (it, j) {
      return '<span class="cmp-axleg s' + j + '"><i aria-hidden="true"></i>' + esc(disp(it, lang)) + '</span>';
    }).join('');
    var rows = '';
    for (var i = 0; i < 5; i++) {
      var max = -Infinity, min = Infinity, j;
      for (j = 0; j < n; j++) { var v0 = Number(list[j].ax[i]); if (v0 > max) max = v0; if (v0 < min) min = v0; }
      var bars = '';
      for (j = 0; j < n; j++) {
        var v = Number(list[j].ax[i]);
        var w = Math.max(2, Math.min(100, isNaN(v) ? 0 : v));
        var won = (!isNaN(v) && v === max && max !== min);
        bars += '<div class="cmp-axbar"><div class="cmp-axtrack"><span class="cmp-axfill s' + j + (won ? ' win' : '') + '" style="width:' + w + '%"></span></div>' +
          '<b class="cmp-axnum' + (won ? ' win' : '') + '">' + fmtScore(v) + '</b></div>';
      }
      rows += '<div class="cmp-axrow"><div class="cmp-axlab">' + esc(t.axes[i]) + '</div><div class="cmp-axbars">' + bars + '</div></div>';
    }
    return '<div class="cmp-axchart"><div class="cmp-axlegend">' + legend + '</div>' + rows + '</div>';
  }

  function summaryHtml(list, lang, t) {
    var s = '';
    if (list.length >= 2) {
      var sorted = list.slice().sort(function (x, y) { return (Number(y.s) || 0) - (Number(x.s) || 0); });
      var top = sorted[0], sec = sorted[1];
      if ((Number(top.s) || 0) > (Number(sec.s) || 0)) {
        s = t.sum_lead.replace('{w}', disp(top, lang)).replace('{s}', fmtScore(top.s)).replace('{s2}', fmtScore(sec.s));
      } else {
        s = t.sum_tie.replace('{s}', fmtScore(top.s));
      }
      // 5축 리드 개수
      var lead = 0;
      for (var i = 0; i < 5; i++) {
        var mx = -Infinity;
        for (var j = 0; j < list.length; j++) { var v = Number(list[j].ax[i]); if (v > mx) mx = v; }
        if (Number(top.ax[i]) === mx) lead++;
      }
      var sum = '<div class="cmp-res-bar"><span class="cmp-res-sum">' + esc(s) + '</span>' +
        '<span class="cmp-res-chip">' + esc(t.sum_axes.replace('{w}', disp(top, lang)).replace('{n}', String(lead))) + '</span>' +
        '<span class="cmp-res-chips">' + list.map(function (it) {
          return '<span class="cmp-res-chip"><b class="' + (it.mk === 'KR' ? 'cmp-chip-nm' : 'mono') + '">' + esc(disp(it, lang)) + '</b> · ' + esc(it.g) + ' · ' + fmtScore(it.s) + '</span>';
        }).join('') + '</span></div>';
      return sum;
    }
    return '';
  }

  function renderResults() {
    if (!els.result) return;
    var lang = curLang(), t = T(lang), list = selectedItems();
    if (!list.length) {
      els.result.innerHTML = '<div class="cmp-empty">' + esc(t.pick_hint) + '</div>';
      return;
    }
    var cards = list.map(function (it) { return cardHtml(it, lang, t); }).join('');
    var html = summaryHtml(list, lang, t) +
      '<div class="cmp-cards-grid" data-n="' + list.length + '" style="--n:' + list.length + '">' + cards + '</div>' +
      (list.length >= 3 ? '<div class="cmp-scroll-hint">' + esc(t.scroll_hint) + '</div>' : '') +
      '<div class="cmp-block-h">' + esc(t.five) + '</div>' + axesHtml(list, lang, t);
    els.result.innerHTML = html;
  }

  function renderChips() {
    ['a', 'b', 'c'].forEach(function (slot) {
      var chip = els['chip' + slot.toUpperCase()];
      if (!chip) return;
      var it = state[slot] ? state.map[state[slot]] : null;
      if (!it) { chip.innerHTML = ''; return; }
      var lang = curLang();
      var x = (slot === 'c')
        ? '<button type="button" class="cmp-chip-x" data-rm="c" aria-label="' + esc(T(lang).rm) + '">✕</button>'
        : '';
      var chipMain = it.mk === 'KR'
        ? '<b class="cmp-chip-nm">' + esc(nm(it, lang)) + '</b><span class="cmp-chip-ex">' + esc(it.ty === 'etf' ? 'KRX' : (it.ex || 'KRX')) + '</span>'
        : '<b class="mono">' + esc(it.tk) + '</b><span>' + esc(nm(it, lang)) + '</span>';
      chip.innerHTML = '<div class="cmp-chip-in">' + chipMain +
        '<span class="grade sm ' + esc(it.g) + '">' + esc(it.g) + '</span>' + x + '</div>';
    });
    var slotC = document.getElementById('cmpSlotC');
    if (slotC) slotC.hidden = !state.c;
    var addBtn = document.getElementById('cmpAddC');
    if (addBtn) addBtn.textContent = state.c ? T(curLang()).remove_c : T(curLang()).add_c;
    var presets = document.querySelectorAll('.cmp-preset');
    for (var i = 0; i < presets.length; i++) {
      var on = presets[i].getAttribute('data-a') === state.a && presets[i].getAttribute('data-b') === state.b;
      presets[i].classList.toggle('on', on);
    }
  }

  function updateStaticInputs() {
    var t = T(curLang());
    ['cmpSearchA', 'cmpSearchB', 'cmpSearchC'].forEach(function (id, i) {
      var el = document.getElementById(id);
      if (!el) return;
      el.setAttribute('placeholder', t.placeholder);
      el.setAttribute('aria-label', i === 0 ? t.aria_a : (i === 1 ? t.aria_b : t.aria_c));
    });
  }

  /* ---------------- search dropdown ---------------- */
  /* EN(비-KO)=US 전용 — 빈 검색어 기본 제안은 한국 종목을 빼고 미국(US)을 먼저 보여준다.
     직접 입력한 검색어(한국 티커·종목명 포함)에는 기존처럼 전 시장에서 찾아준다. */
  function defaultSuggestions(lang) {
    if (lang === 'ko') return state.items.slice(0, 12);
    var us = [], other = [], i, it;
    for (i = 0; i < state.items.length; i++) {
      it = state.items[i];
      if (it.mk === 'KR') continue;
      (it.mk === 'US' ? us : other).push(it);
    }
    return us.concat(other).slice(0, 12);
  }

  function searchItems(q) {
    q = String(q || '').trim().toLowerCase();
    if (!q) return defaultSuggestions(curLang());
    var exact = [], starts = [], contains = [];
    for (var i = 0; i < state.items.length; i++) {
      var it = state.items[i];
      var tk = String(it.tk).toLowerCase();
      var names = LANGS.map(function (lg) { return String((it.nm && it.nm[lg]) || '').toLowerCase(); }).join(' ');
      if (tk === q) exact.push(it);
      else if (tk.indexOf(q) === 0) starts.push(it);
      else if (names.indexOf(q) >= 0) contains.push(it);
      if (exact.length + starts.length + contains.length > 80) break;
    }
    return exact.concat(starts, contains).slice(0, 18);
  }

  function renderDropdown(slot) {
    var input = els['input' + slot.toUpperCase()];
    var dd = els['dd' + slot.toUpperCase()];
    if (!input || !dd) return;
    var lang = curLang(), t = T(lang);
    var list = searchItems(input.value);
    if (!list.length) {
      dd.innerHTML = '<div class="cmp-empty" style="border:0;padding:10px">' + esc(t.not_found) + '</div>';
    } else {
      dd.innerHTML = list.map(function (it) {
        var kr = it.mk === 'KR';
        return '<button type="button" class="cmp-opt" data-k="' + esc(it.k) + '" role="option">' +
          '<span class="' + (kr ? 'cmp-opt-nmk' : 'cmp-opt-tk') + '">' + esc(kr ? nm(it, lang) : it.tk) + '</span>' +
          '<span class="cmp-opt-ty">' + esc(typeLabel(it, t)) + '</span>' +
          '<span class="cmp-opt-nm">' + esc(kr ? (it.ty === 'etf' ? 'ETF' : (it.ex || it.mk)) : nm(it, lang)) + '</span>' +
          '<span class="cmp-opt-mk">' + esc(it.mk) + '</span>' +
          '<span class="grade sm ' + esc(it.g) + '">' + esc(it.g) + '</span>' +
        '</button>';
      }).join('');
    }
    dd.hidden = false;
  }

  function closeDropdowns(except) {
    ['A', 'B', 'C'].forEach(function (s) {
      var dd = els['dd' + s];
      if (dd && s !== except) dd.hidden = true;
    });
  }

  function selectItem(slot, key) {
    if (!state.map[key]) return;
    state[slot] = key;
    if (slot === 'c') {
      var slotC = document.getElementById('cmpSlotC');
      if (slotC) slotC.hidden = false;
    }
    var input = els['input' + slot.toUpperCase()];
    if (input) input.value = '';
    var dd = els['dd' + slot.toUpperCase()];
    if (dd) dd.hidden = true;
    syncUrl();
    renderChips();
    renderResults();
  }

  function toast(msg) {
    var el = document.getElementById('cmpToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'cmpToast';
      el.className = 'cmp-toast';
      el.setAttribute('role', 'status');
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { el.classList.remove('show'); }, 2300);
  }

  function copyLink() {
    var t = T(curLang());
    var url = location.href;
    function ok() { toast(t.copied); }
    function fail() { toast(t.copy_fail); }
    function fallback() {
      try {
        var ta = document.createElement('textarea');
        ta.value = url;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        var done = document.execCommand('copy');
        document.body.removeChild(ta);
        if (done) ok(); else fail();
      } catch (e) { fail(); }
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(ok, fallback);
    } else {
      fallback();
    }
  }

  function bind() {
    ['a', 'b', 'c'].forEach(function (slot) {
      var S = slot.toUpperCase();
      var input = els['input' + S];
      if (!input) return;
      input.addEventListener('focus', function () { renderDropdown(slot); closeDropdowns(S); });
      input.addEventListener('input', function () { renderDropdown(slot); });
      input.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape') { els['dd' + S].hidden = true; }
        else if (ev.key === 'Enter') {
          var first = els['dd' + S].querySelector('.cmp-opt');
          if (first && !els['dd' + S].hidden) { ev.preventDefault(); selectItem(slot, first.getAttribute('data-k')); }
        } else if (ev.key === 'ArrowDown') {
          ev.preventDefault();
          var opts = els['dd' + S].querySelectorAll('.cmp-opt');
          if (opts.length && !els['dd' + S].hidden) opts[0].focus();
        }
      });
    });
    ['A', 'B', 'C'].forEach(function (S) {
      var dd = els['dd' + S];
      if (!dd) return;
      dd.addEventListener('mousedown', function (ev) {
        var opt = ev.target.closest ? ev.target.closest('.cmp-opt') : null;
        if (opt) { ev.preventDefault(); selectItem(S.toLowerCase(), opt.getAttribute('data-k')); }
      });
    });
    document.addEventListener('click', function (ev) {
      if (ev.target.closest && ev.target.closest('.cmp-search')) return;
      closeDropdowns(null);
    });
    var swap = document.getElementById('cmpSwap');
    if (swap) swap.addEventListener('click', function () {
      var tmp = state.a; state.a = state.b; state.b = tmp;
      syncUrl(); renderChips(); renderResults();
    });
    var addC = document.getElementById('cmpAddC');
    if (addC) addC.addEventListener('click', function () {
      if (state.c) {
        state.c = null;
        syncUrl(); renderChips(); renderResults();
      } else {
        var slotC = document.getElementById('cmpSlotC');
        if (slotC) { slotC.hidden = false; }
        if (els.inputC) els.inputC.focus();
        addC.textContent = T(curLang()).remove_c;
      }
    });
    var copy = document.getElementById('cmpCopy');
    if (copy) copy.addEventListener('click', copyLink);
    var presets = document.querySelectorAll('.cmp-preset');
    for (var i = 0; i < presets.length; i++) {
      presets[i].addEventListener('click', function (ev) {
        var b = ev.currentTarget || ev.target;
        state.a = b.getAttribute('data-a');
        state.b = b.getAttribute('data-b');
        state.c = null;
        syncUrl(); renderChips(); renderResults();
      });
    }
    document.addEventListener('click', function (ev) {
      var rm = ev.target.closest ? ev.target.closest('[data-rm]') : null;
      if (rm) {
        var slot = rm.getAttribute('data-rm');
        state[slot] = null;
        syncUrl(); renderChips(); renderResults();
      }
    });
  }

  function onLangChange() {
    var l = curLang();
    if (l === state.lastLang) return;
    state.lastLang = l;
    updateStaticInputs();
    renderChips();
    renderResults();
  }

  function init() {
    var bootEl = document.getElementById('cmp-boot');
    if (!bootEl) return;
    try { state.boot = JSON.parse(bootEl.textContent); } catch (e) { state.boot = {}; }
    if (state.boot && state.boot.texts) {
      LANGS.forEach(function (lg) {
        if (state.boot.texts[lg]) Object.keys(state.boot.texts[lg]).forEach(function (k) { DICT[lg][k] = state.boot.texts[lg][k]; });
      });
    }
    els.result = document.getElementById('cmpResult');
    ['A', 'B', 'C'].forEach(function (S) {
      els['input' + S] = document.getElementById('cmpSearch' + S);
      els['dd' + S] = document.getElementById('cmpDd' + S);
      els['chip' + S] = document.getElementById('cmpChip' + S);
    });
    state.lastLang = curLang();
    var obs = null;
    if (window.MutationObserver) {
      obs = new MutationObserver(onLangChange);
      obs.observe(document.documentElement, { attributes: true, attributeFilter: ['lang', 'data-lang'] });
    }
    fetch(state.boot.dataUrl || '/data/compare_data.json')
      .then(function (r) { return r.json(); })
      .then(function (d) {
        state.items = (d && d.items) || [];
        state.map = {};
        for (var i = 0; i < state.items.length; i++) state.map[state.items[i].k] = state.items[i];
        if (!state.items.length) return;
        parseQuery();
        syncUrl();
        bind();
        updateStaticInputs();
        renderChips();
        renderResults();
        document.documentElement.setAttribute('data-cmp-ready', '1');
      })
      .catch(function (e) {
        if (els.result) els.result.innerHTML = '<div class="cmp-empty">Compare data failed to load.</div>';
      });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
