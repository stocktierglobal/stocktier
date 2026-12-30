/* StockTier ETF — /etf/calculator/ front-end (compile · dividend reinvestment · tax accounts) */
(function () {
  'use strict';
  var LANGS = ['ko', 'en', 'ja', 'zh', 'id'];
  var I18N = {};
  try { I18N = JSON.parse(document.getElementById('calcI18n').textContent) || {}; } catch (e) { I18N = {}; }

  function lang() {
    var d = document.documentElement.getAttribute('data-lang');
    return LANGS.indexOf(d) >= 0 ? d : 'en';
  }
  function t(key, vars) {
    var d = I18N[key];
    var s = d ? (d[lang()] || d.en || d.ko || key) : key;
    if (vars) for (var k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
  }
  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }
  function numVal(id, dflt) { var e = $(id); if (!e) return dflt; var v = parseFloat(e.value); return isFinite(v) ? v : dflt; }

  /* ================= accounts & tax rules ================= */
  var ACCTS = {
    kr_general: { family: 'kr', cur: 'KRW', divTax: 0.154, exit: function (bal, basis) { return 0.154 * Math.max(0, bal - basis); } },
    kr_us: { family: 'kr', cur: 'KRW', divTax: 0.154, exit: function (bal, basis) { return 0.22 * Math.max(0, bal - basis - 2500000); } },
    kr_isa: { family: 'kr', cur: 'KRW', divTax: 0, exit: function (bal, basis) { return 0.099 * Math.max(0, bal - basis - 2000000); } },
    kr_pension: { family: 'kr', cur: 'KRW', divTax: 0, exit: function (bal) { return 0.033 * bal; } },
    us_taxable: { family: 'us', cur: 'USD', divTax: 0.15, exit: function (bal, basis) { return 0.15 * Math.max(0, bal - basis); } },
    us_roth: { family: 'us', cur: 'USD', divTax: 0, exit: function () { return 0; } },
    us_trad_ira: { family: 'us', cur: 'USD', divTax: 0, exit: function (bal) { return 0.22 * bal; } },
    us_401k: { family: 'us', cur: 'USD', divTax: 0, exit: function (bal) { return 0.22 * bal; } }
  };
  var BASELINE = { kr: 'kr_general', us: 'us_taxable' };
  var FAMILY_DEFAULTS = {
    kr: { initial: 10000000, monthly: 300000, account: 'kr_isa' },
    us: { initial: 10000, monthly: 500, account: 'us_roth' }
  };
  var S = { family: 'us', account: 'us_roth', preset: null };
  function isDark() { return document.documentElement.getAttribute('data-theme') === 'dark'; }

  /* ================= simulation ================= */
  function simulate(p, accKey) {
    var a = ACCTS[accKey];
    var g = (p.ret - p.fee) / 100;
    if (!isFinite(g)) g = 0;
    if (g < -0.99) g = -0.99;
    var gm = Math.pow(1 + g, 1 / 12) - 1;
    if (!isFinite(gm)) gm = 0;
    var d = Math.max(0, p.div) / 100;
    var init = Math.max(0, p.initial), mon = Math.max(0, p.monthly);
    var bal = init, basis = init, principal = init;
    /* after = 그 시점에 인출세를 반영한 세후 자산 (최종 resMain·범례·그래프가 모두 같은 세후 기준) */
    var rows = [{ y: 0, bal: bal, principal: principal, after: bal - a.exit(bal, basis) }];
    var cumTax = 0, lastDist = 0;
    for (var y = 1; y <= p.years; y++) {
      for (var mo = 0; mo < 12; mo++) { bal = bal * (1 + gm) + mon; principal += mon; basis += mon; }
      var dist = bal * d;
      var dTax = dist * a.divTax;
      if (y === p.years) lastDist = dist;
      bal -= dTax;
      cumTax += dTax;
      basis += (dist - dTax);
      rows.push({ y: y, bal: bal, principal: principal, after: bal - a.exit(bal, basis) });
    }
    var exitTax = a.exit(bal, basis);
    var after = bal - exitTax;
    return { rows: rows, principal: principal, bal: bal, basis: basis, exitTax: exitTax, after: after, totalTax: cumTax + exitTax, lastDist: lastDist, gainAfter: after - principal };
  }

  function readParams() {
    var years = Math.round(clamp(numVal('calcYears', 20), 1, 40));
    return {
      initial: Math.max(0, numVal('calcInitial', 0)),
      monthly: Math.max(0, numVal('calcMonthly', 0)),
      years: years,
      ret: clamp(numVal('calcRet', 0), -20, 40),
      div: clamp(numVal('calcDiv', 0), 0, 20),
      fee: clamp(numVal('calcFee', 0), 0, 3),
      family: S.family,
      acc: S.account
    };
  }

  /* ================= formatting ================= */
  function fmtFull(v, cur) {
    if (!isFinite(v)) return '—';
    var L = lang(), neg = v < 0; v = Math.abs(v);
    var body = Math.round(v).toLocaleString('en-US');
    if (cur === 'KRW') return (neg ? '-' : '') + (L === 'ko' ? body + '원' : '₩' + body);
    return (neg ? '-' : '') + '$' + body;
  }
  function trimNum(x) { return (Math.round(x * 100) / 100).toLocaleString('en-US'); }
  function fmtCompact(v, cur) {
    if (!isFinite(v)) return '—';
    var L = lang(), neg = v < 0; v = Math.abs(v); var sg = neg ? '-' : '';
    if (cur === 'KRW') {
      if (L === 'ko') {
        if (v >= 1e12) return sg + (v / 1e12).toFixed(2) + '조원';
        if (v >= 1e8) return sg + (v / 1e8).toFixed(2) + '억원';
        if (v >= 1e4) return sg + Math.round(v / 1e4).toLocaleString('ko-KR') + '만원';
        return sg + Math.round(v).toLocaleString('ko-KR') + '원';
      }
      if (v >= 1e12) return sg + '₩' + (v / 1e12).toFixed(2) + 'T';
      if (v >= 1e9) return sg + '₩' + (v / 1e9).toFixed(2) + 'B';
      if (v >= 1e6) return sg + '₩' + (v / 1e6).toFixed(1) + 'M';
      return sg + '₩' + Math.round(v).toLocaleString('en-US');
    }
    if (v >= 1e9) return sg + '$' + (v / 1e9).toFixed(2) + 'B';
    if (v >= 1e6) return sg + '$' + (v / 1e6).toFixed(2) + 'M';
    if (v >= 1e5) return sg + '$' + Math.round(v / 1e3) + 'K';
    return sg + '$' + Math.round(v).toLocaleString('en-US');
  }
  function fmtAxis(v, cur) {
    if (v === 0) return '0';
    var L = lang();
    if (cur === 'KRW') {
      if (L === 'ko') {
        if (v >= 1e12) return trimNum(v / 1e12) + '조';
        if (v >= 1e8) return trimNum(v / 1e8) + '억';
        if (v >= 1e4) return trimNum(v / 1e4) + '만';
        return String(Math.round(v));
      }
      if (v >= 1e9) return '₩' + trimNum(v / 1e9) + 'B';
      if (v >= 1e6) return '₩' + trimNum(v / 1e6) + 'M';
      if (v >= 1e3) return '₩' + trimNum(v / 1e3) + 'K';
      return '₩' + Math.round(v);
    }
    if (v >= 1e6) return '$' + trimNum(v / 1e6) + 'M';
    if (v >= 1e3) return '$' + trimNum(v / 1e3) + 'K';
    return '$' + Math.round(v);
  }
  function fmtFee(f) { return String(parseFloat(Number(f).toFixed(3))); }
  function niceStep(x) {
    if (!(x > 0)) return 1;
    var exp = Math.floor(Math.log10(x));
    var f = x / Math.pow(10, exp);
    var nf = f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10;
    return nf * Math.pow(10, exp);
  }

  /* ================= chart ================= */
  function renderChart(sel, base, years, cur) {
    var svg = $('calcChart');
    if (!svg) return;
    var W = 720, H = 300, m = { l: 58, r: 14, t: 14, b: 26 };
    var maxV = 1;
    for (var i = 0; i < sel.rows.length; i++) {
      if (sel.rows[i].after > maxV) maxV = sel.rows[i].after;
      if (sel.rows[i].principal > maxV) maxV = sel.rows[i].principal;
      if (base.rows[i].after > maxV) maxV = base.rows[i].after;
    }
    var step = niceStep(maxV / 4);
    var ymax = Math.ceil(maxV / step) * step;
    if (ymax <= 0) ymax = 1;
    function X(idx) { return m.l + (idx / years) * (W - m.l - m.r); }
    function Y(v) { return H - m.b - (v / ymax) * (H - m.t - m.b); }
    function linePath(rows, key) {
      var out = [];
      for (var k = 0; k < rows.length; k++) out.push((k ? 'L' : 'M') + X(k).toFixed(1) + ' ' + Y(rows[k][key]).toFixed(1));
      return out.join(' ');
    }
    var parts = [];
    var dk = isDark();
    var cGrid = dk ? '#232734' : '#E2E8F0', cAxis = dk ? '#64748B' : '#94A3B8', cTick = dk ? '#343949' : '#CBD5E1';
    var cLine = dk ? '#60A5FA' : '#1D4ED8', cArea = dk ? 'rgba(96,165,250,.12)' : 'rgba(29,78,216,.07)';
    var cDot = dk ? '#0C0E13' : '#fff', cBase = dk ? '#94A3B8' : '#64748B', cPrinc = dk ? '#64748B' : '#94A3B8';
    // grid
    for (var v = 0; v <= ymax + step * 1e-6; v += step) {
      var gy = Y(v).toFixed(1);
      parts.push('<line x1="' + m.l + '" y1="' + gy + '" x2="' + (W - m.r) + '" y2="' + gy + '" stroke="' + cGrid + '" stroke-width="1"/>');
      parts.push('<text x="' + (m.l - 6) + '" y="' + (Number(gy) + 3.5).toFixed(1) + '" text-anchor="end" font-size="10.5" font-weight="700" fill="' + cAxis + '">' + esc(fmtAxis(v, cur)) + '</text>');
    }
    // x ticks
    var tickStep = years <= 5 ? 1 : (years <= 10 ? 2 : (years <= 20 ? 5 : 10));
    if (tickStep > years) tickStep = years;
    for (var yr = 0; yr <= years; yr += tickStep) {
      var tx = X(yr);
      var anchor = yr === 0 ? 'start' : (yr >= years ? 'end' : 'middle');
      parts.push('<line x1="' + tx.toFixed(1) + '" y1="' + (H - m.b) + '" x2="' + tx.toFixed(1) + '" y2="' + (H - m.b + 4) + '" stroke="' + cTick + '" stroke-width="1"/>');
      parts.push('<text x="' + tx.toFixed(1) + '" y="' + (H - 8) + '" text-anchor="' + anchor + '" font-size="10.5" font-weight="700" fill="' + cAxis + '">' + yr + (lang() === 'ko' ? '년' : 'y') + '</text>');
    }
    // selected area (after-tax curve)
    var area = linePath(sel.rows, 'after') + ' L ' + X(years).toFixed(1) + ' ' + Y(0).toFixed(1) + ' L ' + X(0).toFixed(1) + ' ' + Y(0).toFixed(1) + ' Z';
    parts.push('<path d="' + area + '" fill="' + cArea + '"/>');
    // principal
    parts.push('<path d="' + linePath(sel.rows, 'principal') + '" fill="none" stroke="' + cPrinc + '" stroke-width="1.6" stroke-dasharray="1.5 4" stroke-linecap="round"/>');
    // baseline (skip if identical curve)
    var same = Math.abs(base.after - sel.after) < Math.max(1, Math.abs(sel.after) * 1e-9);
    if (!same) {
      parts.push('<path d="' + linePath(base.rows, 'after') + '" fill="none" stroke="' + cBase + '" stroke-width="2" stroke-dasharray="6 5" stroke-linecap="round"/>');
    }
    // selected line (after-tax curve)
    parts.push('<path d="' + linePath(sel.rows, 'after') + '" fill="none" stroke="' + cLine + '" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"/>');
    // end points
    var ex = X(years), ey = Y(sel.after), by = Y(base.after);
    parts.push('<circle cx="' + ex.toFixed(1) + '" cy="' + ey.toFixed(1) + '" r="4.2" fill="' + cLine + '" stroke="' + cDot + '" stroke-width="1.6"/>');
    if (!same) parts.push('<circle cx="' + ex.toFixed(1) + '" cy="' + by.toFixed(1) + '" r="3.4" fill="' + cBase + '" stroke="' + cDot + '" stroke-width="1.4"/>');
    // end labels (after-tax final value — same basis as resMain)
    parts.push('<text x="' + (ex - 5).toFixed(1) + '" y="' + (ey - 9).toFixed(1) + '" text-anchor="end" font-size="11.5" font-weight="900" fill="' + cLine + '">' + esc(fmtCompact(sel.after, cur)) + '</text>');
    if (!same && Math.abs(ey - by) > 18) {
      parts.push('<text x="' + (ex - 5).toFixed(1) + '" y="' + (by + 16).toFixed(1) + '" text-anchor="end" font-size="11" font-weight="800" fill="' + cBase + '">' + esc(fmtCompact(base.after, cur)) + '</text>');
    }
    svg.innerHTML = parts.join('');
  }

  /* ================= render ================= */
  function render() {
    if (!$('calcForm')) return;
    var p = readParams();
    var cur = ACCTS[p.acc].cur;
    var baseKey = BASELINE[p.family];
    var sel = simulate(p, p.acc);
    var base = simulate(p, baseKey);
    var zero = simulate(Object.assign({}, p, { fee: 0 }), p.acc);
    /* 절세 효과 = 선택 계좌 세후 − 과세계좌 세후. resMain(세후, 정수 반올림 표시)끼리 뺀 값과 1달러도 어긋나지 않게 같은 반올림 기준 */
    var saved = Math.round(sel.after) - Math.round(base.after);
    var feeDrag = zero.after - sel.after;
    var L = lang();

    $('resMain').textContent = (cur === 'KRW' && L === 'ko') ? fmtCompact(sel.after, cur) : fmtFull(sel.after, cur);
    $('resMainFull').textContent = (cur === 'KRW' && L === 'ko') ? fmtFull(sel.after, cur) : '';
    $('resSub').textContent = t('res_sub', { years: p.years, acc: t('acc_' + p.acc) });

    $('kpiPrincipal').textContent = fmtCompact(sel.principal, cur);
    var gainEl = $('kpiGain');
    gainEl.textContent = fmtCompact(sel.gainAfter, cur);
    gainEl.className = 'v' + (sel.gainAfter > 0 ? ' pos' : (sel.gainAfter < 0 ? ' neg' : ''));
    $('kpiTax').textContent = fmtCompact(sel.totalTax, cur);
    var savedEl = $('kpiSaved');
    savedEl.textContent = fmtFull(saved, cur);
    savedEl.className = 'v' + (saved > 0.5 ? ' pos' : (saved < -0.5 ? ' neg' : ''));
    savedEl.title = t('formula_saved');
    var kf = $('kpiFormula'); if (kf) kf.textContent = t('formula_saved');

    $('resDist').textContent = fmtCompact(sel.lastDist, cur);
    $('resFeeDrag').textContent = fmtCompact(feeDrag, cur);

    // credit line (pension accounts)
    var cl = $('creditLine');
    if (p.acc === 'kr_pension') {
      var annual = Math.min(Math.max(0, p.monthly) * 12, 6000000);
      if (annual > 0) {
        var credit = annual * 0.132;
        cl.textContent = t('credit_line', { a: fmtCompact(credit, cur), b: fmtCompact(credit * p.years, cur), years: p.years });
        cl.hidden = false;
      } else { cl.hidden = true; cl.textContent = ''; }
    } else { cl.hidden = true; cl.textContent = ''; }

    // pre-tax account note (US Traditional IRA / 401k)
    var nl = $('noteLine');
    if (p.acc === 'us_trad_ira' || p.acc === 'us_401k') {
      nl.textContent = t('note_pretax'); nl.hidden = false;
    } else { nl.hidden = true; nl.textContent = ''; }

    // warnings
    var w = [];
    var annualContrib = Math.max(0, p.monthly) * 12;
    /* 첫 해 납입액 = 초기 투자금 + 12개월 적립액 (초기금만으로 한도를 넘어도 경고) */
    var firstYearContrib = Math.max(0, p.initial) + annualContrib;
    var totalContrib = Math.max(0, p.initial) + annualContrib * p.years;
    if (p.acc === 'kr_isa') {
      if (firstYearContrib > 20000000) w.push('warn_isa_annual');
      if (totalContrib > 100000000) w.push('warn_isa_total');
    } else if (p.acc === 'kr_pension') {
      if (firstYearContrib > 6000000) w.push('warn_pension');
    } else if (p.acc === 'us_roth') {
      if (firstYearContrib > 7500) w.push('warn_roth');
    } else if (p.acc === 'us_trad_ira') {
      if (firstYearContrib > 7500) w.push('warn_trad_ira');
    } else if (p.acc === 'us_401k') {
      if (firstYearContrib > 24500) w.push('warn_401k');
    }
    if (p.ret - p.fee <= 0) w.push('warn_fee');
    var warnEl = $('calcWarn');
    if (w.length) {
      warnEl.innerHTML = w.map(function (k) { return '<li>' + esc(t(k)) + '</li>'; }).join('');
      warnEl.hidden = false;
    } else { warnEl.hidden = true; warnEl.innerHTML = ''; }

    // legend (after-tax end values — same basis as the after-tax total above)
    $('lgSel').textContent = fmtFull(sel.after, cur);
    $('lgBase').textContent = fmtFull(base.after, cur);
    $('lgPrinc').textContent = fmtFull(sel.principal, cur);

    renderChart(sel, base, p.years, cur);
    renderFees(p, cur);
  }

  function renderFees(p, cur) {
    var host = $('feeRows');
    if (!host) return;
    var selFee = p.fee;
    var rows = [];
    function add(f, key) {
      var k = Number(f).toFixed(3);
      for (var i = 0; i < rows.length; i++) if (rows[i].k === k) return;
      rows.push({ f: f, k: k, key: key });
    }
    add(0, 'fee_zero'); add(0.03, 'fee_low'); add(0.78, 'fee_high');
    add(selFee, 'fee_sel');
    rows.forEach(function (r) { if (Math.abs(r.f - selFee) < 1e-9) r.sel = true; });
    rows.sort(function (a, b) { return a.f - b.f; });
    var sims = rows.map(function (r) { return simulate(Object.assign({}, p, { fee: r.f }), p.acc); });
    var maxV = 1;
    sims.forEach(function (s) { if (s.after > maxV) maxV = s.after; });
    var zeroV = sims[0].after;
    host.innerHTML = rows.map(function (r, i) {
      var v = sims[i].after;
      var width = Math.max(1.5, Math.min(100, (v / maxV) * 100));
      var label = t(r.key, { f: fmtFee(r.f) });
      var diff = v - zeroV;
      var diffTxt = r.f > 0 ? t('fee_diff', { x: fmtCompact(Math.abs(diff), cur) }) : '';
      return '<div class="fee-row' + (r.sel ? ' sel' : '') + '"><div class="fl">' + esc(label) + '</div>' +
        '<div class="fee-track"><div class="fee-fill" style="width:' + width.toFixed(1) + '%"></div></div>' +
        '<div class="fv">' + esc(fmtCompact(v, cur)) + (diffTxt ? '<small>' + esc(diffTxt) + '</small>' : '') + '</div></div>';
    }).join('');
  }

  /* ================= UI state ================= */
  function updateUI() {
    var famBtns = document.querySelectorAll('[data-family]');
    for (var i = 0; i < famBtns.length; i++) {
      var on = famBtns[i].getAttribute('data-family') === S.family;
      famBtns[i].classList.toggle('on', on);
      famBtns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
    }
    var groups = document.querySelectorAll('.acc-group');
    for (var g = 0; g < groups.length; g++) groups[g].hidden = groups[g].getAttribute('data-family') !== S.family;
    var accBtns = document.querySelectorAll('.acc-btn');
    for (var b = 0; b < accBtns.length; b++) {
      var sel = accBtns[b].getAttribute('data-acc') === S.account;
      accBtns[b].setAttribute('aria-checked', sel ? 'true' : 'false');
      accBtns[b].tabIndex = sel ? 0 : -1;
    }
    var descs = document.querySelectorAll('.acc-desc');
    for (var d = 0; d < descs.length; d++) descs[d].hidden = descs[d].getAttribute('data-acc') !== S.account;
    var unitK = S.family === 'kr' ? t('unit_krw') : t('unit_usd');
    ['unitInitial', 'unitMonthly'].forEach(function (id) { var e = $(id); if (e) e.textContent = unitK; });
    ['unitRet', 'unitDiv', 'unitFee'].forEach(function (id) { var e = $(id); if (e) e.textContent = '%'; });
  }

  function setFamily(fam) {
    if (fam !== 'kr' && fam !== 'us') return;
    if (fam === S.family) return;
    var prevDef = FAMILY_DEFAULTS[S.family], nextDef = FAMILY_DEFAULTS[fam];
    var ci = numVal('calcInitial', NaN), cm = numVal('calcMonthly', NaN);
    var blank = (isNaN(ci) || ci === prevDef.initial) && (isNaN(cm) || cm === prevDef.monthly);
    S.family = fam;
    S.account = nextDef.account;
    if (blank) {
      if ($('calcInitial')) $('calcInitial').value = nextDef.initial;
      if ($('calcMonthly')) $('calcMonthly').value = nextDef.monthly;
    }
    updateUI();
    render();
    trackRun();
  }

  function setAccount(key) {
    if (!ACCTS[key]) return;
    S.account = key;
    updateUI();
    render();
    trackRun();
  }

  function applyPreset(btn) {
    if (!btn) return;
    var ret = btn.getAttribute('data-ret'), div = btn.getAttribute('data-div'), fee = btn.getAttribute('data-fee');
    if ($('calcRet')) $('calcRet').value = ret;
    if ($('calcDiv')) $('calcDiv').value = div;
    if ($('calcFee')) $('calcFee').value = fee;
    var all = document.querySelectorAll('.preset');
    for (var i = 0; i < all.length; i++) all[i].classList.toggle('on', all[i] === btn);
    S.preset = btn.getAttribute('data-preset');
    render();
    toast(t('preset_applied', {
      ticker: btn.getAttribute('data-ticker'),
      r: String(parseFloat(ret)),
      d: String(parseFloat(div)),
      f: fmtFee(fee)
    }));
    try { if (window.gtag) window.gtag('event', 'calculator_preset', { preset: S.preset }); } catch (e) {}
  }

  function clearPreset() {
    S.preset = null;
    var all = document.querySelectorAll('.preset');
    for (var i = 0; i < all.length; i++) all[i].classList.remove('on');
  }

  var toastTimer = null;
  function toast(msg) {
    var el = $('calcToast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'calcToast';
      el.className = 'toast';
      document.body.appendChild(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2600);
  }

  var trackTimer = null;
  function trackRun() {
    if (trackTimer) clearTimeout(trackTimer);
    trackTimer = setTimeout(function () {
      try {
        if (window.gtag) {
          var p = readParams();
          window.gtag('event', 'calculator_run', { account: p.acc, years: p.years, family: p.family });
        }
      } catch (e) {}
    }, 1400);
  }

  /* ================= init ================= */
  function initCalc() {
    if (!$('calcForm')) return;
    // family buttons
    var famBtns = document.querySelectorAll('[data-family]');
    for (var i = 0; i < famBtns.length; i++) {
      (function (b) { b.addEventListener('click', function () { setFamily(b.getAttribute('data-family')); }); })(famBtns[i]);
    }
    // account buttons (delegated)
    var grid = $('accGrid');
    if (grid) grid.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.acc-btn') : null;
      if (b) setAccount(b.getAttribute('data-acc'));
    });
    // presets (delegated)
    var pre = $('calcPresets');
    if (pre) pre.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.preset') : null;
      if (b) applyPreset(b);
    });
    // inputs
    var form = $('calcForm');
    if (form) form.addEventListener('input', function (ev) {
      var id = ev.target && ev.target.id;
      if (id === 'calcYearsRange' && $('calcYears')) $('calcYears').value = ev.target.value;
      if (id === 'calcYears' && $('calcYearsRange')) {
        var y = clamp(numVal('calcYears', 20), 1, 40);
        $('calcYearsRange').value = Math.round(y);
      }
      if (id !== 'calcYearsRange' && id !== 'calcYears') clearPreset();
      render();
      trackRun();
    });
    // guide tabs
    var tabs = $('guideTabs');
    if (tabs) tabs.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.g-tab') : null;
      if (!b) return;
      var c = b.getAttribute('data-country');
      var all = tabs.querySelectorAll('.g-tab');
      for (var k = 0; k < all.length; k++) {
        var on = all[k] === b;
        all[k].classList.toggle('on', on);
        all[k].setAttribute('aria-selected', on ? 'true' : 'false');
      }
      var panels = document.querySelectorAll('.g-panel');
      for (var p = 0; p < panels.length; p++) panels[p].hidden = panels[p].getAttribute('data-panel') !== c;
    });
    // language change from etf.js
    document.addEventListener('etf-lang', function () { updateUI(); render(); });
    document.addEventListener('stg-theme', function () { render(); });
    updateUI();
    render();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initCalc);
  else initCalc();
})();
