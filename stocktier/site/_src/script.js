(function () {
  'use strict';

  var G = null;
  try { G = JSON.parse(document.getElementById('st-data').textContent); } catch (e) { G = null; }
  if (!G || !G.markets) {
    document.body.innerHTML = '<p style="padding:24px;font-family:sans-serif">데이터를 불러오지 못했어요. 페이지를 새로고침해 주세요.</p>';
    return;
  }
  var META = G.meta, MKTS = G.markets;
  var ORDER = (META.market_order && META.market_order.length) ? META.market_order : Object.keys(MKTS);
  var BY = {};
  ORDER.forEach(function (k) { BY[k] = {}; (MKTS[k].stocks || []).forEach(function (s) { BY[k][s.ticker] = s; }); });

  /* ================= storage ================= */
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
    getJSON: function (k, d) { var v = this.get(k); if (v == null) return d; try { return JSON.parse(v); } catch (e) { return d; } },
    setJSON: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    sget: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    sset: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  };

  /* ================= i18n ================= */
  var I18N = {
    ko: {
      tagline: '글로벌 정량 티어보드',
      all: '전체',
      search_ph: '종목명 또는 티커 검색',
      search_clear: '검색어 지우기',
      movers_title: '등급 변동', movers_sub: '전일 종가(T-1) 대비 등급이 바뀐 종목', movers_short: 'T-1 대비', movers_empty: '전일 대비 등급이 바뀐 종목이 없습니다.',
      movers_up: '상향', movers_down: '하향',
      result_all: '전체 {n}종목', result_shown: '{n}종목 표시', sort: '점수 높은 순',
      no_result: '검색 결과가 없어요. 종목명이나 티커를 확인해 주세요.',
      tier_S_desc: '추세·수급·상대강도가 모두 정렬된 지표 최상위 구간',
      tier_A_desc: '중기 흐름과 탄력이 양호한 구간 (눌림 확인 포함)',
      tier_B_desc: '방향 확인이 필요한 중립 구간',
      tier_C_desc: '역배열·상대 약세·수급 이탈이 겹친 약세 구간',
      tier_S_empty: '오늘은 S등급 종목이 없어요. S는 총점 88점 이상이면서 상대강도·추세 게이트와 정배열까지 모두 충족해야 올라갑니다. 상위 등급에서 후보를 확인해 보세요.',
      tier_empty: '조건에 맞는 {g}등급 종목이 없어요.',
      cnt_names: '종목', score_pts: '점',
      rules_title: '어떻게 계산했나',
      visitors_today: '오늘 방문자', visitors_total: '누적 방문자', visitors_local: '이 기기에서 집계', visitors_live: '실시간 집계',
      detail_back: '티어보드', detail_save: '스코어카드 PNG 저장', save_hint: '스코어카드를 이미지로 저장해 공유할 수 있어요 (1080×1440)',
      lv_support: '지지 참고대', lv_resistance: '상단 저항 참고선', lv_exit: '하방 이탈 참고선',
      lv_avg: '평균 {v}', lv_note: '지지 참고대 평균 {avg} 기준 대비 거리 · 손익비 {rr} ({basis})',
      sec_axes5: '5대 축 점수', sec_axes4: '4대 축 점수', sec_points: '핵심 투자 포인트',
      card_prev: '전일', card_new: '신규 상장 · {n}거래일', card_lev: '레버리지 3X', card_inv: '인버스 3X',
      tier_word: 'TIER', as_of: '기준일',
      verdict_title: '5대 축 판정', verdict_title4: '4대 축 판정',
      basis_btn: '5대 축 판정 · 산출 근거 지표 보기', basis_btn4: '4대 축 판정 · 산출 근거 지표 보기',
      basis_title: '5대 축 판정 · 산출 근거 지표', basis_title4: '4대 축 판정 · 산출 근거 지표',
      basis_judge: '축별 판정', basis_metrics: '산출 근거 지표', basis_notes: '적용된 게이트·보정', basis_notices: '주의·안내',
      m_price: '현재가', m_mcap: '시가총액', m_tval: '거래대금(당일)', m_sector: '업종·섹터', m_peer_per: '비교 평균 PER', m_peer_pbr: '비교 평균 PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '거래량 비율', m_vol_sub: '20일 평균 대비', m_highvol: '고변동성(≥6%)', m_dailyvol: '일간 변동성',
      m_ma5: '5일선', m_ma20: '20일선', m_ma60: '60일선', m_ma120: '120일선', m_na: '미산출(상장 초기)',
      m_bb: '볼린저(20,2)', m_bb_mid: '중심', m_high60: '60일 고점', m_high60_sub: '고점 대비 {v}', m_low20: '20일 최저', m_high20: '20일 고점',
      m_valuation: 'PER / PBR', m_div: '배당수익률', m_flow: '수급 (5거래일)', m_flow_us: '거래대금 추세', m_flow_vol: '거래대금 비율',
      m_rs: '지수 대비 수익률', m_rs_20: '{b} 대비 20일', m_rr: '손익비', m_rr_sub: '지지 평균 · 저항 · 이탈 기준',
      m_res_basis: '저항 기준', m_sup_basis: '지지 기준', m_hist: '상장 이후 거래일', m_prev: '전일(T-1) 점수·등급',
      hist_new: '신규 상장 — 60·120일선 등 일부 장기 지표 제한', hist_ok: '정상 산출',
      val_loss: '적자·미산출',
      community_title: '커뮤니티 의견',
      vote_q: '이 종목의 {tier}등급 판정에 동의하시나요?',
      vote_agree: '동의', vote_disagree: '비동의', vote_total: '{n}명 참여', vote_mine: '내 선택: {v}', vote_none: '아직 투표가 없습니다',
      vote_login_hint: '투표·댓글은 간편로그인 후 참여할 수 있어요',
      cmt_title: '댓글', cmt_ph: '이 종목에 대한 의견을 남겨 주세요 (최대 500자)', cmt_submit: '댓글 등록',
      cmt_empty: '아직 댓글이 없습니다. 첫 의견을 남겨 보세요.', cmt_login_btn: '간편로그인하고 참여하기',
      cmt_loading: '불러오는 중…',
      cmt_edit: '수정', cmt_delete: '삭제', cmt_save: '저장', cmt_cancel: '취소', cmt_confirm: '확인',
      cmt_delete_q: '이 댓글을 삭제할까요?', cmt_edited: '(수정됨)', cmt_edit_ph: '댓글 수정 (최대 500자)',
      login_title: '간편로그인', login_lead: '카카오 · 네이버 · 구글 중 하나를 선택하고 닉네임으로 간편하게 참여하세요.',
      login_nick: '닉네임', login_nick_ph: '닉네임 (1~20자)',
      prov_kakao: '카카오', prov_naver: '네이버', prov_google: '구글',
      cons_age: '만 14세 이상입니다 <b>(필수)</b>',
      cons_privacy: '개인정보 수집 및 이용에 동의합니다 <b>(필수)</b>',
      cons_privacy_detail: '수집 항목: 닉네임, 간편로그인 제공자, 투표·댓글 참여 기록 · 수집 목적: 커뮤니티 투표·댓글 기능 제공 및 부정 참여 방지 · 보유 기간: 서비스 운영 기간 내(탈퇴 요청 시 즉시 파기) · 동의를 거부할 수 있으며, 거부 시 투표·댓글 참여가 제한됩니다.',
      cons_terms: '이용약관에 동의합니다 <b>(필수)</b>',
      cons_terms_detail: '커뮤니티에서는 매매 추천·투자 자문·시세 조종·욕설·광고성 글을 금지합니다. 작성된 댓글은 서비스 운영 목적으로 열람·보관될 수 있고, 위반 시 사전 통지 없이 삭제될 수 있습니다. 투표와 댓글은 개인의 의견이며 투자 판단의 근거가 될 수 없습니다.',
      login_submit: '동의하고 시작하기',
      login_note: '간편로그인은 닉네임 기반 체험용 로그인이며 실제 카카오·네이버·구글 계정과 연동되지 않습니다. 입력한 닉네임과 활동 기록은 이 서비스의 투표·댓글 기능에만 사용됩니다.',
      login_err: '로그인에 실패했어요. 잠시 후 다시 시도해 주세요.',
      login_err_nick: '닉네임을 1~20자로 입력해 주세요.',
      login_err_provider: '로그인 제공자를 선택해 주세요.',
      login_err_consent: '필수 동의 항목을 모두 확인해 주세요.',
      user_chip: '{nick}님 참여 중',
      err_network: '네트워크 오류가 발생했어요. 잠시 후 다시 시도해 주세요.',
      err_empty_comment: '댓글 내용을 입력해 주세요.',
      err_long_comment: '댓글은 최대 500자까지 입력할 수 있어요.',
      toast_saved: '스코어카드 이미지를 저장했어요',
      toast_voted: '투표가 반영되었어요',
      toast_commented: '댓글이 등록되었어요',
      toast_edited: '댓글을 수정했어요', toast_deleted: '댓글을 삭제했어요',
      err_cmt_forbidden: '본인 댓글만 수정·삭제할 수 있어요.',
      err_cmt_missing: '댓글을 찾을 수 없어요. 새로고침 후 다시 시도해 주세요.',
      toast_login: '{nick}님, 환영합니다',
      prov_label_kakao: '카카오', prov_label_naver: '네이버', prov_label_google: '구글',
      card_disclaimer: '본 카드는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.',
      foot_extra: '등급 변동(Tier Movers)은 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산한 결과입니다.',
      foot_nav_title: 'STOCKTIER 안내',
      nav_methodology: '산출 방법론', nav_glossary: '지표 용어사전', nav_about: '소개', nav_privacy: '개인정보처리방침', nav_terms: '이용약관', nav_disclaimer: '투자 유의·면책',
      info_lead: '{name} 페이지는 Stocktier Global 웹사이트(stocktierglobal.com)에서 확인하실 수 있어요. 티어보드 앱에서는 요약만 제공합니다.',
      info_open: '{name} 웹사이트에서 열기',
      info_note: '새 창으로 웹사이트의 같은 페이지가 열립니다. 지금 보던 앱 화면은 그대로 유지됩니다.'
    },
    en: {
      tagline: 'Global quantitative tier board',
      all: 'All',
      search_ph: 'Search name or ticker',
      search_clear: 'Clear search',
      movers_title: 'Tier Movers', movers_sub: 'Grade changes vs previous close (T-1)', movers_short: 'vs T-1', movers_empty: 'No grade changes vs the previous session.',
      movers_up: 'Upgrades', movers_down: 'Downgrades',
      result_all: 'All {n} instruments', result_shown: 'Showing {n}', sort: 'Sorted by score',
      no_result: 'No matches. Check the name or ticker.',
      tier_S_desc: 'Top-tier setup with trend, flow and relative strength aligned',
      tier_A_desc: 'Favorable mid-term trend and momentum (pullback confirmed)',
      tier_B_desc: 'Neutral setup — direction needs confirmation',
      tier_C_desc: 'Weak setup with bearish alignment, relative weakness or outflows',
      tier_S_empty: 'No S-tier names today. S requires a score of 88+, the RS/trend gates and bullish alignment. Check the top tiers below.',
      tier_empty: 'No {g}-tier instruments match the filter.',
      cnt_names: 'names', score_pts: 'pts',
      rules_title: 'How it is calculated',
      visitors_today: 'Visitors today', visitors_total: 'Total visitors', visitors_local: 'counted on this device', visitors_live: 'live count',
      detail_back: 'Tier board', detail_save: 'Save scorecard PNG', save_hint: 'Download the scorecard as an image (1080×1440)',
      lv_support: 'Support zone', lv_resistance: 'Resistance line', lv_exit: 'Downside exit line',
      lv_avg: 'avg {v}', lv_note: 'Distance vs support average {avg} · Risk/reward {rr} ({basis})',
      sec_axes5: '5-AXIS SCORES', sec_axes4: '4-AXIS SCORES', sec_points: 'KEY POINTS',
      card_prev: 'Prev', card_new: 'NEW LISTING · {n}D', card_lev: 'LEVERAGED 3X', card_inv: 'INVERSE 3X',
      tier_word: 'TIER', as_of: 'As of',
      verdict_title: '5-Axis Verdict', verdict_title4: '4-Axis Verdict',
      basis_btn: 'View 5-axis verdict & calculation metrics', basis_btn4: 'View 4-axis verdict & calculation metrics',
      basis_title: '5-Axis Verdict & Calculation Metrics', basis_title4: '4-Axis Verdict & Calculation Metrics',
      basis_judge: 'Axis verdicts', basis_metrics: 'Calculation metrics', basis_notes: 'Gates & adjustments applied', basis_notices: 'Notices',
      m_price: 'Price', m_mcap: 'Market cap', m_tval: 'Trading value (today)', m_sector: 'Sector', m_peer_per: 'Peer average PER', m_peer_pbr: 'Peer average PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: 'Volume ratio', m_vol_sub: 'vs 20-day average', m_highvol: 'high volatility (≥6%)', m_dailyvol: 'daily volatility',
      m_ma5: '5-day MA', m_ma20: '20-day MA', m_ma60: '60-day MA', m_ma120: '120-day MA', m_na: 'Not available (new listing)',
      m_bb: 'Bollinger (20,2)', m_bb_mid: 'mid', m_high60: '60-day high', m_high60_sub: '{v} vs high', m_low20: '20-day low', m_high20: '20-day high',
      m_valuation: 'PER / PBR', m_div: 'Dividend yield', m_flow: 'Investor flow (5 sessions)', m_flow_us: 'Trading-value trend', m_flow_vol: 'Trading-value ratio',
      m_rs: 'Excess return vs index', m_rs_20: '20-day vs {b}', m_rr: 'Risk / reward', m_rr_sub: 'support avg · resistance · exit',
      m_res_basis: 'Resistance basis', m_sup_basis: 'Support basis', m_hist: 'Trading days since listing', m_prev: 'Previous (T-1) score / tier',
      hist_new: 'New listing — some long-term indicators limited', hist_ok: 'Full history',
      val_loss: 'Loss-making / n/a',
      community_title: 'Community',
      vote_q: 'Do you agree with this {tier} tier call?',
      vote_agree: 'Agree', vote_disagree: 'Disagree', vote_total: '{n} votes', vote_mine: 'Your vote: {v}', vote_none: 'No votes yet',
      vote_login_hint: 'Sign in to vote and comment',
      cmt_title: 'Comments', cmt_ph: 'Share your view on this stock (max 500 characters)', cmt_submit: 'Post comment',
      cmt_empty: 'No comments yet. Be the first to share.', cmt_login_btn: 'Sign in to join',
      cmt_loading: 'Loading…',
      cmt_edit: 'Edit', cmt_delete: 'Delete', cmt_save: 'Save', cmt_cancel: 'Cancel', cmt_confirm: 'Confirm',
      cmt_delete_q: 'Delete this comment?', cmt_edited: '(edited)', cmt_edit_ph: 'Edit comment (max 500 characters)',
      login_title: 'Quick sign-in', login_lead: 'Pick Kakao, Naver or Google and join with a nickname.',
      login_nick: 'Nickname', login_nick_ph: 'Nickname (1–20 chars)',
      prov_kakao: 'Kakao', prov_naver: 'Naver', prov_google: 'Google',
      cons_age: 'I am 14 years or older <b>(required)</b>',
      cons_privacy: 'I agree to the collection and use of personal information <b>(required)</b>',
      cons_privacy_detail: 'Collected: nickname, sign-in provider, vote/comment activity · Purpose: community voting and comments, abuse prevention · Retention: while the service operates (deleted on request) · You may refuse, but voting and comments will be unavailable.',
      cons_terms: 'I agree to the Terms of Service <b>(required)</b>',
      cons_terms_detail: 'The community prohibits trading recommendations, investment advice, market manipulation, abuse and spam. Comments may be stored for moderation and removed without notice for violations. Votes and comments are personal opinions, not investment advice.',
      login_submit: 'Agree and continue',
      login_note: 'Quick sign-in is a nickname-based demo and is not connected to real Kakao, Naver or Google accounts. Your nickname and activity are used only for the vote and comment features.',
      login_err: 'Sign-in failed. Please try again.',
      login_err_nick: 'Enter a nickname of 1–20 characters.',
      login_err_provider: 'Choose a sign-in provider.',
      login_err_consent: 'Please check all required consents.',
      user_chip: 'Joined as {nick}',
      err_network: 'Network error. Please try again.',
      err_empty_comment: 'Please enter a comment.',
      err_long_comment: 'Comments can be up to 500 characters.',
      toast_saved: 'Scorecard image saved',
      toast_voted: 'Your vote was recorded',
      toast_commented: 'Comment posted',
      toast_edited: 'Comment updated', toast_deleted: 'Comment deleted',
      err_cmt_forbidden: 'You can only edit or delete your own comments.',
      err_cmt_missing: 'Comment not found. Please refresh and try again.',
      toast_login: 'Welcome, {nick}',
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google',
      card_disclaimer: 'Quantitative reference from public market data, not investment advice or a recommendation. Final decisions rest with the investor.',
      foot_extra: 'Tier Movers compares the latest close (T) with the previous session (T-1) using the same engine.',
      foot_nav_title: 'STOCKTIER GUIDES',
      nav_methodology: 'Methodology', nav_glossary: 'Glossary', nav_about: 'About', nav_privacy: 'Privacy', nav_terms: 'Terms', nav_disclaimer: 'Disclaimer',
      info_lead: 'The {name} page is available on the Stocktier Global website (stocktierglobal.com). The tier-board app shows only the summary.',
      info_open: 'Open {name} on the website',
      info_note: 'Opens the same page of the website in a new window. Your current app screen stays as it is.'
    }
  };

  function t(k, vars) {
    var s = I18N[state.lang][k];
    if (s == null) s = I18N.ko[k] || k;
    return String(s).replace(/\{(\w+)\}/g, function (m, key) { return (vars && vars[key] != null) ? vars[key] : ''; });
  }
  function L() { return state.lang === 'en'; }

  /* ================= state ================= */
  /* Auto region / language defaults: Korea (ko language or Asia/Seoul timezone) → KR+ko, else US+en.
     A direct header click is remembered for the session (sessionStorage) and wins over auto-detection. */
  function detectLocale() {
    var nav = '';
    try { nav = String((navigator.languages && navigator.languages[0]) || navigator.language || ''); } catch (e) {}
    var tz = '';
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
    var isKo = /^ko(?:[-_]|$)/i.test(nav) || tz === 'Asia/Seoul';
    return isKo ? { country: 'KR', lang: 'ko' } : { country: 'US', lang: 'en' };
  }
  var AUTO = detectLocale();
  var sCountry = store.sget('stg_country');
  var sLang = store.sget('stg_lang');
  var initCountry = (sCountry && ORDER.indexOf(sCountry) >= 0) ? sCountry : (ORDER.indexOf(AUTO.country) >= 0 ? AUTO.country : ORDER[0]);
  var initLang = (sLang === 'ko' || sLang === 'en') ? sLang : AUTO.lang;
  var state = {
    country: initCountry,
    lang: initLang,
    group: 'ALL', grade: 'ALL', q: '',
    open: { S: true, A: true, B: false, C: false },
    detail: null
  };
  if (ORDER.indexOf(state.country) < 0) state.country = ORDER[0];
  if (state.lang !== 'en') state.lang = 'ko';
  try {
    var sv = JSON.parse(store.sget('stg_view') || 'null');
    if (sv) { if (sv.grade) state.grade = sv.grade; if (sv.open) { for (var k in sv.open) state.open[k] = !!sv.open[k]; } }
  } catch (e) {}
  function saveView() { store.sset('stg_view', JSON.stringify({ grade: state.grade, open: state.open })); }

  /* ================= helpers ================= */
  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function group3(n) { var v = Math.round(Number(n)); return String(Math.abs(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function dec(n, d) { var v = Number(n); if (!isFinite(v)) return '-'; return v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  function price(v, cur, decs) {
    if (v == null) return '-';
    if (cur === 'USD') return '$' + dec(v, 2);
    var d = (decs != null) ? decs : 0;
    if (L()) return '₩' + (d ? dec(v, d) : group3(v));
    return (d ? dec(v, d) : group3(v)) + '원';
  }
  function signedMoney(v, cur) {
    if (v == null) return '-';
    var sgn = v > 0 ? '+' : (v < 0 ? '-' : '');
    if (cur === 'USD') return sgn + '$' + dec(Math.abs(v), 2);
    return sgn + (L() ? '₩' : '') + group3(Math.abs(v)) + (L() ? '' : '원');
  }
  function shortPrice(v, cur) {
    if (v == null) return '-';
    v = Number(v);
    if (cur === 'USD') { return v >= 1000 ? '$' + group3(v) : '$' + dec(v, 2); }
    var pre = L() ? '₩' : '';
    if (v >= 1e8) return pre + (v / 1e8).toFixed(1).replace(/\.0$/, '') + (L() ? 'B' : '억');
    if (v >= 1e4) return pre + (v / 1e4).toFixed(1).replace(/\.0$/, '') + (L() ? '만' : '만');
    return pre + group3(v);
  }
  function supportRange(lv, cur, mode) {
    var f = mode === 'short' ? function (v) { return shortPrice(v, cur); } : function (v) { return price(v, cur); };
    if (Math.round(lv.support_min) === Math.round(lv.support_max)) return f(lv.support_min);
    return f(lv.support_min) + '~' + f(lv.support_max);
  }
  function bigMoney(v, cur) {
    if (v == null) return '-';
    v = Number(v);
    if (cur === 'USD') {
      if (v >= 1e12) return '$' + (v / 1e12).toFixed(2) + 'T';
      if (v >= 1e9) return '$' + (v / 1e9).toFixed(1) + 'B';
      if (v >= 1e6) return '$' + (v / 1e6).toFixed(1) + 'M';
      return '$' + group3(v);
    }
    var eok = v / 1e8;
    if (eok >= 10000) return (eok / 10000).toFixed(1).replace(/\.0$/, '') + '조';
    return group3(Math.round(eok)) + '억';
  }
  function pct(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(2) + '%'; }
  function fnum(v, d) { if (v == null || !isFinite(Number(v))) return '-'; var n = Number(v); return (n > 0 && d >= 0 ? '' : '') + n.toFixed(d == null ? 2 : d); }
  function fmtPp(v) { var n = Number(v); return (n > 0 ? '+' : '') + n.toFixed(1) + '%p'; }
  function cls(v) { return v > 0 ? 'up' : (v < 0 ? 'down' : 'flat'); }
  function arrow(v) { return v > 0 ? '▲' : (v < 0 ? '▼' : ''); }
  function gRank(g) { return ({ S: 3, A: 2, B: 1, C: 0 })[g] || 0; }
  function nm(s) { return L() ? (s.name_en || s.name) : (s.name_ko || s.name); }
  function secNm(s) { return L() ? (s.sector_en || s.sector || s.industry) : (s.sector || s.industry || ''); }
  function th(s) { return L() ? s.theme_en : s.theme; }
  function st(o, key) { if (!o) return ''; return L() ? (o[key + '_en'] || o[key] || '') : (o[key] || ''); }
  function fmtScore(v) { return (Math.round(v * 10) / 10).toString(); }
  var toastTimer = null;
  function toast(msg) { var el = $('toast'); el.textContent = msg; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200); }
  function curMeta() { return META.markets[state.country]; }
  function curStocks() { return MKTS[state.country].stocks || []; }
  function curMovers() { return MKTS[state.country].tier_movers || []; }

  function gradeTheme(g) { var arr = (META.markets[state.country].grade_scale || []).filter(function (x) { return x.grade === g; }); return arr.length ? (L() ? arr[0].theme_en : arr[0].theme) : ''; }
  function tvShort(f) { var x = st(f, 'tv_state'); var parts = String(x).split('— '); return parts.length > 1 ? parts[parts.length - 1] : x; }
  function axisName(k, s) {
    var en = L();
    if (k === 'trend') return en ? 'Trend & position' : '추세·위치';
    if (k === 'rs') return en ? 'Relative strength' : '상대강도';
    if (k === 'flow') {
      if (s.flow && s.flow.model === 'kr_supply') return en ? 'Flow & volume' : '수급·거래량';
      return en ? 'Trading value & flow' : '거래대금·자금유입';
    }
    if (k === 'momentum') return en ? 'Momentum' : '모멘텀';
    return en ? 'Valuation' : '가치';
  }
  function axisShort(k) {
    var en = L();
    if (k === 'trend') return en ? 'Trend' : '추세';
    if (k === 'rs') return en ? 'RS' : '상대강도';
    if (k === 'flow') return en ? 'Flow' : '수급';
    if (k === 'momentum') return en ? 'Mom.' : '모멘텀';
    return en ? 'Value' : '가치';
  }
  function axisKeys(s) { return s.model === 'etf4' ? ['trend', 'rs', 'flow', 'momentum'] : ['trend', 'rs', 'flow', 'momentum', 'value']; }

  /* ================= defense-gate badges (강등·상한 사유) ================= */
  function capBadge(kind, g) {
    var en = L();
    var meta = {
      s: { ko: 'S게이트 상한', en: 'S Gate Cap' },
      rs: { ko: '상대강도 상한', en: 'RS Cap' },
      bear: { ko: '역배열 상한', en: 'Bear Align Cap' },
      bb: { ko: '볼린저 하한 상한', en: 'Lower Band Cap' },
      lev: { ko: '레버리지 상한', en: 'Leverage Cap' }
    }[kind];
    return {
      key: 'cap:' + kind, tone: 'cap',
      short: en ? ('Cap ' + g) : ('상한' + g),
      detail: '⚠ ' + (en ? (meta.en + ' (max ' + g + ')') : (meta.ko + ' (최대 ' + g + ')')),
      title: en ? ('Defense gate — grade capped at ' + g) : ('방어 게이트 — 최대 ' + g + '등급 상한')
    };
  }
  function surgeBadge() {
    var en = L();
    return {
      key: 'surge', tone: 'surge',
      short: en ? 'Surge' : '급등',
      detail: en ? '⚠ Daily surge' : '⚠ 당일 급등',
      title: en ? 'Traded +7% or more today — support zone tightened to the 5-day MA' : '당일 +7% 이상 급등 — 지지 상단을 5일선으로 보수 적용'
    };
  }
  function gateBadges(s) {
    var out = [], seen = {};
    var notesKo = s.notes || [], notesEn = s.notes_en || [];
    var n = Math.max(notesKo.length, notesEn.length);
    function add(b) { if (b && !seen[b.key]) { seen[b.key] = 1; out.push(b); } }
    for (var i = 0; i < n; i++) {
      var ko = String(notesKo[i] || ''), en = String(notesEn[i] || ''), m;
      m = ko.match(/손익비.+?강등\s*\(\s*([SABC])\s*→\s*([SABC])\s*\)/) || en.match(/risk\/reward.+?downgraded.+?\(\s*([SABC])\s*(?:→|->)\s*([SABC])\s*\)/i);
      if (m) {
        add({
          key: 'rr', tone: 'rr',
          short: L() ? 'R/R↓' : '손익비↓',
          detail: L() ? ('⚠ R/R Gate (' + m[1] + '→' + m[2] + ')') : ('⚠ 손익비 강등 (' + m[1] + '→' + m[2] + ')'),
          title: L() ? ('Initial risk/reward below 1.5 — downgraded one step (' + m[1] + '→' + m[2] + ')') : ('1차 손익비 1.5 미만 — 1단계 강등 (' + m[1] + '→' + m[2] + ')')
        });
        continue;
      }
      if (/^S\s*게이트 미충족/.test(ko) || /^S gate not met/i.test(en)) { add(capBadge('s', 'A')); continue; }
      m = ko.match(/^상대강도.+?최대\s*([SABC])/) || en.match(/^Relative strength.+?capped at\s*([SABC])/i);
      if (m) { add(capBadge('rs', m[1])); continue; }
      m = ko.match(/역배열.*최대\s*([SABC])/) || en.match(/Bearish alignment.*capped at\s*([SABC])/i);
      if (m) { add(capBadge('bear', m[1])); continue; }
      m = ko.match(/볼린저 하단 터치.*최대\s*([SABC])/) || en.match(/lower Bollinger band.*capped at\s*([SABC])/i);
      if (m) { add(capBadge('bb', m[1])); continue; }
      m = ko.match(/레버리지·인버스.*최대\s*([SABC])/) || en.match(/Leveraged\/inverse.*capped at grade\s*([SABC])/i);
      if (m) { add(capBadge('lev', m[1])); continue; }
      if (/급등|과열/.test(ko) || /surge|overheat/i.test(en)) { add(surgeBadge()); continue; }
    }
    if (s.flags && s.flags.surge) add(surgeBadge());
    return out;
  }

  /* ================= header / toolbar ================= */
  function setLang(lang) {
    if (state.lang === lang) return;
    state.lang = lang; store.sset('stg_lang', lang);
    renderAll();
    if (state.detail) renderDetail(BY[state.detail.mk][state.detail.ticker]);
    if (!$('basisModal').hidden && state.detail) { var sb = BY[state.detail.mk][state.detail.ticker]; $('basisTitle').textContent = sb.model === 'etf4' ? t('basis_title4') : t('basis_title'); $('basisBody').innerHTML = basisHTML(sb); }
    if (!$('loginModal').hidden) { renderLoginTexts(); updateLoginBtn(); }
  }
  function renderHeader() {
    document.documentElement.lang = state.lang;
    var cs = $('countrySwitch'); cs.innerHTML = '';
    ORDER.forEach(function (k) {
      var m = META.markets[k];
      var b = document.createElement('button'); b.type = 'button';
      b.setAttribute('aria-pressed', state.country === k ? 'true' : 'false');
      b.setAttribute('aria-label', k === 'KR' ? '한국 시장 (KR)' : 'US market (US)');
      b.title = L() ? (m.name_en || m.name) : (m.name || m.name_en);
      b.innerHTML = '<span class="flag" aria-hidden="true">' + (k === 'KR' ? '🇰🇷' : '🇺🇸') + '</span>' + k;
      b.addEventListener('click', function () {
        if (state.country === k) return;
        state.country = k; state.group = 'ALL'; state.q = '';
        $('search').value = ''; $('searchClear').classList.remove('show');
        store.sset('stg_country', k);
        renderAll();
      });
      cs.appendChild(b);
    });
    var ls = $('langSwitch'); ls.innerHTML = '';
    [['ko', 'KO'], ['en', 'EN']].forEach(function (x) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = x[1];
      b.setAttribute('aria-pressed', state.lang === x[0] ? 'true' : 'false');
      b.setAttribute('aria-label', x[0] === 'ko' ? '한국어' : 'English');
      b.addEventListener('click', function () { setLang(x[0]); });
      ls.appendChild(b);
    });
    var m = curMeta(); var ix = MKTS[state.country].indices || [];
    var sub = $('brandSub');
    if (sub && m.base_date) sub.textContent = 'stocktierglobal.com · ' + String(m.base_date).slice(5) + ' ' + (L() ? 'close' : '종가');
    var bar = $('indexBar'); bar.className = 'index-bar' + (ix.length === 2 ? ' n2' : '');
    bar.innerHTML = ix.map(function (i) {
      var n = L() ? (i.name_en || i.name) : (i.name_ko || i.name);
      return '<div class="index-box"><span class="ix-name">' + esc(n) + '</span>' +
        '<span class="ix-close mono">' + dec(i.close, 2) + '</span>' +
        '<span class="ix-chg ' + cls(i.change_pct) + '">' + arrow(i.change_pct) + ' ' + dec(i.change, Math.abs(i.change) >= 100 ? 0 : 2) + ' (' + pct(i.change_pct) + ')</span></div>';
    }).join('');
    $('asOf').textContent = L() ? (m.base_label_en || m.base_label) : m.base_label;
    $('asOfNote').textContent = (L() ? 'Exchange time: ' : '거래소 시간대: ') + (m.timezone || '');
    var ph = $('search'); ph.placeholder = t('search_ph'); ph.setAttribute('aria-label', t('search_ph'));
    $('sortLine').textContent = t('sort');
  }

  function groupDefs() {
    var m = curMeta();
    var list = [{ key: 'ALL', label: t('all') }];
    if (state.country === 'KR') {
      (m.groups || []).forEach(function (g) { list.push({ key: g.key, label: L() ? (g.name_en || g.name) : g.name }); });
    } else {
      (m.groups || []).forEach(function (g) { list.push({ key: g.key, label: L() ? (g.name_en || g.name) : g.name }); });
    }
    return list;
  }
  function groupKey(s) { return state.country === 'KR' ? s.market : s.group; }
  function searchList() {
    var q = state.q.trim().toLowerCase();
    return curStocks().filter(function (s) {
      if (state.group !== 'ALL' && groupKey(s) !== state.group) return false;
      if (q && (String(nm(s)).toLowerCase().indexOf(q) < 0) && String(s.name || '').toLowerCase().indexOf(q) < 0 && String(s.ticker).toLowerCase().indexOf(q) < 0) return false;
      return true;
    });
  }
  function renderTabs() {
    var wrap = $('groupTabs'); wrap.innerHTML = '';
    var all = curStocks();
    groupDefs().forEach(function (d) {
      var n = d.key === 'ALL' ? all.length : all.filter(function (s) { return groupKey(s) === d.key; }).length;
      var b = document.createElement('button'); b.type = 'button';
      b.setAttribute('aria-pressed', state.group === d.key ? 'true' : 'false');
      b.innerHTML = esc(d.label) + ' <span class="n">' + n + '</span>';
      b.addEventListener('click', function () { state.group = d.key; renderTabs(); renderChips(); renderBoard(); });
      wrap.appendChild(b);
    });
  }
  function renderChips() {
    var list = searchList();
    var counts = { ALL: list.length, S: 0, A: 0, B: 0, C: 0 };
    list.forEach(function (s) { counts[s.grade]++; });
    var wrap = $('gradeChips'); wrap.innerHTML = '';
    var defs = [{ key: 'ALL', label: t('all') }].concat(['S', 'A', 'B', 'C'].map(function (g) { return { key: g, label: g }; }));
    defs.forEach(function (d) {
      var b = document.createElement('button'); b.type = 'button';
      b.className = 'chip' + (d.key !== 'ALL' ? ' g-' + d.key : '');
      b.setAttribute('aria-pressed', state.grade === d.key ? 'true' : 'false');
      b.innerHTML = (d.key !== 'ALL' ? '<span class="dot"></span>' : '') + esc(d.key === 'ALL' ? d.label : d.label + ' ' + t('cnt_names')) + ' <span class="n">' + counts[d.key] + '</span>';
      b.addEventListener('click', function () { state.grade = d.key; saveView(); renderChips(); renderBoard(); });
      wrap.appendChild(b);
    });
  }

  /* ================= movers (ultra-compact) ================= */
  function moverGroups(list) {
    var groups = [], map = {};
    list.forEach(function (m) {
      var key = m.direction + ':' + m.prev_tier + '>' + m.tier;
      if (!map[key]) {
        map[key] = { key: key, direction: m.direction, from: m.prev_tier, to: m.tier,
          jump: Math.abs(gRank(m.tier) - gRank(m.prev_tier)), items: [] };
        groups.push(map[key]);
      }
      map[key].items.push(m);
    });
    groups.sort(function (a, b) {
      if (a.direction !== b.direction) return a.direction === 'up' ? -1 : 1;
      if (b.jump !== a.jump) return b.jump - a.jump;
      return gRank(b.from) - gRank(a.from);
    });
    return groups;
  }
  function moverName(m) { return L() ? (m.name_en || m.name) : (m.name || m.name_en); }
  function renderMovers() {
    var sec = $('moversSection');
    var list = curMovers();
    var up = list.filter(function (m) { return m.direction === 'up'; }).length;
    var down = list.length - up;
    var head = '<div class="section-head" title="' + esc(t('movers_sub')) + '"><h2>' + esc(t('movers_title')) + '</h2><span class="sub">' + esc(t('movers_short')) + '</span>' +
      '<span class="cnt">' + (list.length ? '▲ ' + esc(t('movers_up')) + ' <b>' + up + '</b> · ▼ ' + esc(t('movers_down')) + ' <i>' + down + '</i>' : '') + '</span></div>';
    if (!list.length) { sec.innerHTML = head + '<div class="movers-empty">' + esc(t('movers_empty')) + '</div>'; return; }
    var groups = moverGroups(list);
    var rows = groups.map(function (g) {
      var u = g.direction === 'up';
      var chips = g.items.map(function (m) {
        var label = moverName(m);
        return '<button class="mchip" type="button" data-mk="' + esc(m.market_key) + '" data-ticker="' + esc(m.ticker) + '" title="' + esc(label + ' · ' + m.prev_tier + '→' + m.tier) + '" aria-label="' + esc(label + ' ' + m.prev_tier + '→' + m.tier) + '">' + esc(label) + '</button>';
      }).join('');
      return '<div class="mrow ' + g.direction + '">' +
        '<span class="mrow-lab"><i class="ar" aria-hidden="true">' + (u ? '▲' : '▼') + '</i><b class="gt ' + g.from + '">' + g.from + '</b><span class="to" aria-hidden="true">→</span><b class="gt ' + g.to + '">' + g.to + '</b></span>' +
        '<span class="mrow-chips">' + chips + '</span></div>';
    }).join('');
    sec.innerHTML = head + '<div class="movers">' + rows + '</div>';
  }

  /* ================= board ================= */
  function tileHTML(s) {
    var moved = s.grade_changed && s.prev;
    var mvCls = moved ? (gRank(s.grade) > gRank(s.prev.grade) ? 'up' : 'down') : '';
    var gb = gateBadges(s)[0];
    var gateHTML = gb ? '<span class="tile-gate ' + gb.tone + '" title="' + esc(gb.title) + '">' + esc(gb.short) + '</span>' : '';
    /* 등급 변동 타일은 우상단 변동 배지가 이름 자리를 차지하므로 게이트 배지를 종목코드 줄에 둔다 */
    var topGate = moved ? '' : gateHTML, subGate = moved ? gateHTML : '';
    return '<button class="tile ' + s.grade + (moved ? ' moved' : '') + '" type="button" data-mk="' + esc(s.market_key) + '" data-ticker="' + esc(s.ticker) + '" aria-label="' + esc(nm(s)) + ' ' + s.grade + ' ' + s.score + (gb ? ' · ' + gb.title : '') + '">' +
      (moved ? '<span class="tile-mv ' + mvCls + '">' + (mvCls === 'up' ? '▲' : '▼') + ' ' + s.prev.grade + '</span>' : '') +
      '<span class="tile-top"><span class="tile-name">' + esc(nm(s)) + '</span>' + topGate + '<span class="tile-score">' + fmtScore(s.score) + '</span></span>' +
      '<span class="tile-sub"><span class="tk">' + esc(s.ticker) + '</span><span class="mk">' + esc(s.market) + '</span>' + subGate + '</span>' +
      '<span class="tile-bot"><span class="tile-price mono">' + price(s.close, s.currency) + '</span><span class="tile-chg ' + cls(s.change_pct) + '">' + pct(s.change_pct) + '</span></span>' +
      '</button>';
  }
  function renderBoard() {
    var list = searchList();
    var board = $('board'); board.innerHTML = '';
    $('resultLine').textContent = list.length === curStocks().length ? t('result_all', { n: curStocks().length }) : t('result_shown', { n: list.length });
    if (!list.length) { board.innerHTML = '<div class="no-result">' + esc(t('no_result')) + '</div>'; return; }
    ['S', 'A', 'B', 'C'].forEach(function (g) {
      if (state.grade !== 'ALL' && state.grade !== g) return;
      var items = list.filter(function (s) { return s.grade === g; });
      items.sort(function (a, b) { return b.score - a.score || (b.market_cap || 0) - (a.market_cap || 0) || (a.ticker < b.ticker ? -1 : 1); });
      var sec = document.createElement('section'); sec.className = 'tier'; sec.setAttribute('data-grade', g);
      var head = document.createElement('button'); head.className = 'tier-head'; head.type = 'button';
      head.setAttribute('aria-expanded', state.open[g] ? 'true' : 'false');
      head.innerHTML = '<span class="grade-badge ' + g + '">' + g + '</span>' +
        '<span class="tier-title"><b>' + esc(gradeTheme(g)) + '</b><small>' + esc(t('tier_' + g + '_desc')) + '</small></span>' +
        '<span class="tier-count"><b>' + items.length + '</b> ' + t('cnt_names') + '</span>' +
        '<span class="chev" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span>';
      var body = document.createElement('div'); body.className = 'tier-body'; body.hidden = !state.open[g];
      head.addEventListener('click', function () { state.open[g] = !state.open[g]; saveView(); head.setAttribute('aria-expanded', state.open[g] ? 'true' : 'false'); body.hidden = !state.open[g]; });
      sec.appendChild(head);
      if (items.length) {
        var grid = document.createElement('div'); grid.className = 'tiles';
        grid.innerHTML = items.map(tileHTML).join('');
        body.appendChild(grid);
      } else if (g === 'S') {
        var em = document.createElement('div'); em.className = 'tier-empty'; em.textContent = t('tier_S_empty');
        body.appendChild(em);
      } else {
        var em2 = document.createElement('div'); em2.className = 'tier-empty'; em2.textContent = t('tier_empty', { g: g });
        body.appendChild(em2);
      }
      sec.appendChild(body);
      board.appendChild(sec);
    });
  }

  /* ================= rules / footer ================= */
  function rulesList() {
    var en = L();
    if (state.country === 'KR') {
      if (en) return [
        ['<b>Universe</b> — KOSPI top 50 by trading value from the top-200 market-cap pool (preferred shares, SPACs, managed/halted names excluded) + KOSDAQ top 30 by trading value (listed ≥120 sessions). 80 names in total.'],
        ['<b>5-axis 100 points</b> — Trend & position 25 + Relative strength vs index 25 + Flow & volume 25 + Momentum 15 + Valuation 10.'],
        ['<b>Grades</b> — S ≥88 (total 88+, RS 20+, trend 20+, bullish alignment) / A 72–87 / B 55–71 / C &lt;55. RS ≤10 → max A, RS 0 → max B; falling 60/120-day bear alignment → max A; lower-band touch without bullish reversal → max B; risk/reward &lt;1.5 → one-step downgrade.'],
        ['<b>Reference levels</b> — 120 sessions of daily OHLCV (20/60/120-day MAs, Bollinger 20,2, RSI 14, ATR 14). Percentages are measured against the support-zone average.'],
        ['<b>Flow / valuation</b> — Foreign & institutional net buying over the last 5 KRX sessions; PER·PBR compared with the industry average (top-15 by market cap, cap-weighted harmonic mean); loss-making or missing → neutral 5 pts.'],
        ['<b>Tier Movers</b> — Latest close (T) and the previous session (T-1) are scored by the same engine. T-1 flow uses the 4 prior sessions of the latest 5-day snapshot; valuation uses the same latest fundamentals.']
      ];
      return [
        ['<b>유니버스</b> — 코스피 시가총액 상위 200 풀에서 거래대금 상위 50종목(우선주·스팩·관리종목·거래정지 제외) + 코스닥 거래대금 상위 30종목(상장 이력 120거래일 미만 제외). 총 80종목.'],
        ['<b>5대 영역 100점</b> — 추세·위치 25 + 지수 대비 상대강도 25 + 수급·거래량 25 + 모멘텀 15 + 가치 10.'],
        ['<b>등급</b> — S 88+ (총점 88+·상대강도 20+·추세 20+·정배열 모두 충족) / A 72~87 / B 55~71 / C 55 미만. 상대강도 10점 이하 최대 A, 0점 최대 B, 60·120일선 하락 역배열 최대 A, 볼린저 하단 터치 후 양봉 전환 없으면 최대 B, 손익비 1.5 미만 1단계 강등.'],
        ['<b>가격대</b> — 최근 120거래일 일봉(20/60/120일선, 볼린저밴드(20,2), RSI(14), ATR(14))으로 산출. 표시 %는 지지 참고대 평균 대비 거리.'],
        ['<b>수급·가치</b> — 최근 5거래일(KRX 정규장) 외국인·기관 순매수 일수. PER·PBR은 업종 평균(시총 상위 15종목 시총 가중 조화평균)과 비교, 적자·미산출은 5점 중립.'],
        ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산해 등급이 바뀐 종목. T-1 수급은 최근 5거래일 스냅샷에서 당일을 제외한 4거래일, 밸류에이션은 최신 펀더멘털을 동일 적용.']
      ];
    }
    if (en) return [
      ['<b>Universe</b> — v6 US 181 names: index/dividend/sector/bond/covered-call ETFs 23 + leveraged/inverse ETFs 6 + AI/semis/memory/foundry/software 41 + Big Tech/platform/high-volatility growth 61 + balanced sector leaders 50.'],
      ['<b>5-axis 100 points (stocks)</b> — Trend 25 + Relative strength vs index 25 + Trading value &amp; fund flow 25 + Momentum 15 + Valuation 10. US investor-level flow is limited, so trading-value surge (15) and 5-day trading-value trend (10) are used instead.'],
      ['<b>ETF 4-axis 100 points</b> — Trend/averages 30 + Relative strength vs underlying index 30 + Trading value &amp; flow 25 + RSI/volatility momentum 15 (ATR ≥6% caps momentum at 8). Company PER/PBR and investor flow are not applied.'],
      ['<b>Leveraged / inverse ETFs</b> — capped at grade B; exit-distance cap (downside exit limited to −8% below the support average); daily-reset volatility-decay warning. Inverse products are measured against the inverted underlying index.'],
      ['<b>New listings</b> — under 120 sessions (ANT 25, SKHY 118): 60/120-day MAs are left out without error and replaced by available short-term measures or neutral (50%); the card shows a notice.'],
      ['<b>Tier Movers</b> — latest close (T) and previous session (T-1) scored by the same engine. Early-close sessions (e.g. 3.5 trading hours) have volume normalised to a 6.5-hour session.'],
      ['<b>Data</b> — Yahoo Finance chart (daily OHLCV) and quoteSummary (PER, PBR, market cap, sector). Sector averages are cap-weighted harmonic means; single-stock sectors fall back to the US universe average.']
    ];
    return [
      ['<b>유니버스</b> — v6 5장 미국 181종목/ETF: 지수·배당·섹터·채권·커버드콜 ETF 23 + 레버리지·인버스 ETF 6 + AI·반도체·메모리·파운드리·소프트웨어 41 + 빅테크·플랫폼·고변동 성장주 61 + 균형형 섹터 주도주 50.'],
      ['<b>5대 영역 100점(개별주)</b> — 추세 25 + 지수 대비 상대강도 25 + 거래대금·자금유입 25 + 모멘텀 15 + 가치 10. 미국 주식은 일별 투자자별 수급 데이터가 제한되어 거래대금 급증도(15)+5일 거래대금 추세(10)로 대체.'],
      ['<b>ETF 4축 100점</b> — 추세·이평선 30 + 기초지수 대비 상대강도 30 + 거래대금·자금유입 25 + RSI/변동성 모멘텀 15 (ATR 6% 이상 고변동성은 모멘텀 상한 8). 개별주 PER/PBR·수급 미적용.'],
      ['<b>레버리지·인버스 ETF</b> — 최대 B등급 상한, 하방 이탈 참고선 이탈폭 상한(지지 평균 대비 −8%), 일간 수익률 감쇠 경고 표시. 인버스는 기초지수 역방향 기준.'],
      ['<b>신규 상장</b> — 상장 이력 120거래일 미만(ANT 25일, SKHY 118일)은 60·120일선 등 장기 지표를 누락 처리하고 가용 단기 지표로 환산하거나 중립(50% 수준) 처리, 카드에 안내 문구 표시.'],
      ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산. 조기 폐장일(정규장 3.5시간 등)은 거래량을 6.5시간 기준으로 환산해 보정.'],
      ['<b>데이터</b> — Yahoo Finance chart(일봉 OHLCV)·quoteSummary(PER·PBR·시총·섹터). 섹터 평균은 시총 가중 조화평균(구성 2종목 미만 섹터는 미국 전체 평균으로 대체).']
    ];
  }
  var FOOT_LINKS = [['methodology', 'nav_methodology'], ['glossary', 'nav_glossary'], ['about', 'nav_about'],
    ['privacy', 'nav_privacy'], ['terms', 'nav_terms'], ['disclaimer', 'nav_disclaimer']];
  var SITE_ORIGIN = 'https://stocktierglobal.com/';
  function isMiniHost() {
    var m = document.querySelector ? document.querySelector('meta[name="st-runtime"]') : null;
    if (m && m.getAttribute('content') === 'mini') return true;
    return /\/mini-apps\//.test(location.pathname || '');
  }
  function renderFootNav() {
    var el = $('footNav'); if (!el) return;
    var html = '<span class="fn-title">' + esc(t('foot_nav_title')) + '</span>';
    FOOT_LINKS.forEach(function (l, i) {
      if (i) html += '<span class="fn-dot" aria-hidden="true">·</span>';
      html += '<a href="' + l[0] + '/" data-foot="' + l[0] + '">' + esc(t(l[1])) + '</a>';
    });
    el.innerHTML = html;
  }
  function openSiteInfo(slug, label) {
    $('infoTitle').textContent = label;
    $('infoBody').innerHTML = '<p class="info-lead">' + esc(t('info_lead', { name: label })) + '</p>' +
      '<a class="info-link" href="' + SITE_ORIGIN + slug + '/" target="_blank" rel="noopener noreferrer">' + esc(t('info_open', { name: label })) + ' ↗</a>' +
      '<p class="info-note">' + esc(t('info_note')) + '</p>';
    showModal('infoModal');
  }
  function renderRules() {
    var m = curMeta();
    var items = rulesList().map(function (r) { return '<li>' + r[0] + '</li>'; }).join('');
    var extra = m.leverage_warning ? (L() ? m.leverage_warning_en : m.leverage_warning) : '';
    $('rules').innerHTML = '<h2>' + esc(t('rules_title')) + '</h2><ul>' + items + '</ul>' +
      '<p style="margin:8px 0 0">' + esc(L() ? m.data_note_en : m.data_note) + '</p>' +
      (extra ? '<p style="margin:6px 0 0">' + esc(extra) + '</p>' : '');
    $('footDisclaimer').textContent = (L() ? META.disclaimer_en : META.disclaimer) + ' · ' + t('foot_extra') + ' · Stocktier Global · stocktierglobal.com';
    renderFootNav();
  }

  /* ================= visitors ================= */
  function todayKST() { return new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10); }
  function renderVisitors(today, total, local) {
    $('visitors').innerHTML = '<span class="vstat"><span>' + esc(t('visitors_today')) + '</span><b>' + group3(today) + '</b></span>' +
      '<span class="vstat"><span>' + esc(t('visitors_total')) + '</span><b>' + group3(total) + '</b></span>' +
      '<span class="vnote">' + esc(local ? t('visitors_local') : t('visitors_live')) + '</span>';
  }
  var backendPromise = null;
  function fallbackStats() {
    backend = false;
    var v = store.getJSON('st_visits', null) || { total: 0, day: '', dayCount: 0 };
    var today = todayKST();
    if (v.day !== today) { v.day = today; v.dayCount = 0; }
    v.dayCount += 1; v.total += 1;
    store.setJSON('st_visits', v);
    renderVisitors(v.dayCount, v.total, true);
    return false;
  }
  function detectBackend() {
    if (backendPromise) return backendPromise;
    if (location.protocol === 'file:') { backendPromise = Promise.resolve(fallbackStats()); return backendPromise; }
    backendPromise = fetchT('api/stats', { method: 'GET', cache: 'no-store' }, 3000).then(function (x) {
      if (x && x.body && x.body.ok) { backend = true; renderVisitors(x.body.today, x.body.total, false); return true; }
      throw new Error('bad');
    }).catch(function () { return fallbackStats(); });
    return backendPromise;
  }
  function initStats() { detectBackend(); }

  /* ================= networking / community ================= */
  var backend = null;
  var user = store.getJSON('st_user', null);
  var comm = { key: null, data: null, pending: null, editing: null, deleting: null };
  var loginState = { provider: null };

  function fetchT(url, opts, ms) {
    return new Promise(function (resolve, reject) {
      var done = false;
      var timer = setTimeout(function () { if (!done) { done = true; reject(new Error('timeout')); } }, ms || 4000);
      try {
        fetch(url, opts).then(function (r) {
          return r.text().then(function (txt) { var j = null; try { j = JSON.parse(txt); } catch (e) {} return { status: r.status, body: j }; });
        }).then(function (x) { if (!done) { done = true; clearTimeout(timer); resolve(x); } }, function (e) { if (!done) { done = true; clearTimeout(timer); reject(e); } });
      } catch (e) { if (!done) { done = true; clearTimeout(timer); reject(e); } }
    });
  }
  function postJSON(url, payload) {
    return fetchT(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) }, 8000);
  }
  function localKey(mk, ticker) { return 'st_vote_' + mk + '_' + ticker; }
  function localCommunity(mk, ticker) {
    var v = store.getJSON(localKey(mk, ticker), null) || { agree: 0, disagree: 0, mine: null };
    var c = store.getJSON('st_cmt_' + mk + '_' + ticker, []) || [];
    var a = v.agree || 0, d = v.disagree || 0;
    return { ok: true, votes: { agree: a, disagree: d, total: a + d }, mine: v.mine || null, user: user || null, comments: c };
  }
  function loadCommunity(mk, ticker) {
    comm.key = mk + ':' + ticker;
    comm.editing = null; comm.deleting = null;
    detectBackend().then(function (ok) {
      if (comm.key !== mk + ':' + ticker) return;
      if (ok) {
        fetchT('api/community?market=' + encodeURIComponent(mk.toLowerCase()) + '&ticker=' + encodeURIComponent(ticker), { cache: 'no-store' }, 6000)
          .then(function (x) {
            if (comm.key !== mk + ':' + ticker) return;
            if (x.body && x.body.ok) { comm.data = x.body; user = x.body.user || null; store.setJSON('st_user', user); }
            else comm.data = localCommunity(mk, ticker);
            renderCommunity();
          }).catch(function () { if (comm.key === mk + ':' + ticker) { comm.data = localCommunity(mk, ticker); renderCommunity(); } });
      } else {
        comm.data = localCommunity(mk, ticker);
        renderCommunity();
      }
    });
  }
  function nowStamp() {
    var d = new Date(Date.now() + 9 * 3600 * 1000);
    return d.toISOString().slice(0, 16).replace('T', ' ');
  }
  function cmtOwnerKey() { return user ? ((user.provider || '') + ':' + (user.nickname || '')) : ''; }
  function isMineCmt(c) {
    if (!user || !c) return false;
    if (c.mine === true) return true;
    if (c.mine === false) return false;
    if (c.owner) return c.owner === cmtOwnerKey();
    return c.author === user.nickname && c.provider === user.provider;
  }
  function findCmt(id) {
    var cmts = (comm.data && comm.data.comments) || [];
    for (var i = 0; i < cmts.length; i++) if (String(cmts[i].id) === String(id)) return cmts[i];
    return null;
  }
  function doVote(vote) {
    var d = state.detail; if (!d) return;
    if (!user) { comm.pending = { type: 'vote', vote: vote }; openLogin(); return; }
    if (backend) {
      postJSON('api/vote', { market: d.mk.toLowerCase(), ticker: d.ticker, vote: vote }).then(function (x) {
        if (x.status === 401) { user = null; store.setJSON('st_user', null); comm.pending = { type: 'vote', vote: vote }; openLogin(); return; }
        if (x.body && x.body.ok && x.body.community) { comm.data = x.body.community; if (x.body.community.user) { user = x.body.community.user; store.setJSON('st_user', user); } renderCommunity(); toast(t('toast_voted')); }
        else toast(t('err_network'));
      }).catch(function () { toast(t('err_network')); });
    } else {
      var v = store.getJSON(localKey(d.mk, d.ticker), null) || { agree: 0, disagree: 0, mine: null };
      if (v.mine !== vote) {
        if (v.mine) v[v.mine] = Math.max(0, (v[v.mine] || 0) - 1);
        v[vote] = (v[vote] || 0) + 1; v.mine = vote;
        store.setJSON(localKey(d.mk, d.ticker), v);
      }
      comm.data = localCommunity(d.mk, d.ticker); renderCommunity(); toast(t('toast_voted'));
    }
  }
  function doComment() {
    var d = state.detail; if (!d) return;
    var ta = $('cmtInput'); if (!ta) return;
    var body = (ta.value || '').trim();
    if (!body) { toast(t('err_empty_comment')); return; }
    if (body.length > 500) { toast(t('err_long_comment')); return; }
    if (!user) { comm.pending = { type: 'comment', body: body }; openLogin(); return; }
    if (backend) {
      postJSON('api/comment', { market: d.mk.toLowerCase(), ticker: d.ticker, body: body }).then(function (x) {
        if (x.status === 401) { user = null; store.setJSON('st_user', null); comm.pending = { type: 'comment', body: body }; openLogin(); return; }
        if (x.body && x.body.ok && x.body.community) { comm.data = x.body.community; comm.clearInput = true; renderCommunity(); toast(t('toast_commented')); }
        else if (x.body && x.body.error === 'too_long') toast(t('err_long_comment'));
        else toast(t('err_network'));
      }).catch(function () { toast(t('err_network')); });
    } else {
      var arr = store.getJSON('st_cmt_' + d.mk + '_' + d.ticker, []) || [];
      arr.unshift({ id: Date.now(), author: user.nickname, provider: user.provider, body: body, created_at: nowStamp(), owner: cmtOwnerKey() });
      store.setJSON('st_cmt_' + d.mk + '_' + d.ticker, arr);
      comm.data = localCommunity(d.mk, d.ticker); comm.clearInput = true; renderCommunity(); toast(t('toast_commented'));
    }
  }
  function startEditCmt(id) {
    var c = findCmt(id); if (!c || !isMineCmt(c)) { toast(t('err_cmt_forbidden')); return; }
    comm.deleting = null;
    comm.editing = { id: c.id, text: c.body || '' };
    renderCommunity();
  }
  function startDeleteCmt(id) {
    var c = findCmt(id); if (!c || !isMineCmt(c)) { toast(t('err_cmt_forbidden')); return; }
    comm.editing = null;
    comm.deleting = c.id;
    renderCommunity();
  }
  function cancelCmtAction() { comm.editing = null; comm.deleting = null; renderCommunity(); }
  function doEditComment(id) {
    var d = state.detail; if (!d) return;
    var ed = comm.editing; if (!ed || String(ed.id) !== String(id)) return;
    var body = (ed.text || '').trim();
    if (!body) { toast(t('err_empty_comment')); return; }
    if (body.length > 500) { toast(t('err_long_comment')); return; }
    if (backend) {
      postJSON('api/comment/edit', { market: d.mk.toLowerCase(), ticker: d.ticker, id: id, body: body }).then(function (x) {
        if (x.status === 401) { user = null; store.setJSON('st_user', null); openLogin(); return; }
        if (x.body && x.body.ok && x.body.community) { comm.data = x.body.community; comm.editing = null; renderCommunity(); toast(t('toast_edited')); return; }
        if (x.body && x.body.error === 'too_long') { toast(t('err_long_comment')); return; }
        if (x.status === 403) { toast(t('err_cmt_forbidden')); return; }
        if (x.status === 404) { toast(t('err_cmt_missing')); comm.editing = null; loadCommunity(d.mk, d.ticker); return; }
        toast(t('err_network'));
      }).catch(function () { toast(t('err_network')); });
    } else {
      var arr = store.getJSON('st_cmt_' + d.mk + '_' + d.ticker, []) || [];
      var found = false;
      for (var i = 0; i < arr.length; i++) {
        if (String(arr[i].id) === String(id)) {
          if (!isMineCmt(arr[i])) { toast(t('err_cmt_forbidden')); return; }
          arr[i].body = body; arr[i].edited = true; arr[i].edited_at = nowStamp(); found = true; break;
        }
      }
      if (!found) { toast(t('err_cmt_missing')); comm.editing = null; renderCommunity(); return; }
      store.setJSON('st_cmt_' + d.mk + '_' + d.ticker, arr);
      comm.data = localCommunity(d.mk, d.ticker); comm.editing = null; renderCommunity(); toast(t('toast_edited'));
    }
  }
  function doDeleteComment(id) {
    var d = state.detail; if (!d) return;
    if (backend) {
      postJSON('api/comment/delete', { market: d.mk.toLowerCase(), ticker: d.ticker, id: id }).then(function (x) {
        if (x.status === 401) { user = null; store.setJSON('st_user', null); openLogin(); return; }
        if (x.body && x.body.ok && x.body.community) { comm.data = x.body.community; comm.deleting = null; renderCommunity(); toast(t('toast_deleted')); return; }
        if (x.status === 403) { toast(t('err_cmt_forbidden')); return; }
        if (x.status === 404) { toast(t('err_cmt_missing')); comm.deleting = null; loadCommunity(d.mk, d.ticker); return; }
        toast(t('err_network'));
      }).catch(function () { toast(t('err_network')); });
    } else {
      var arr = store.getJSON('st_cmt_' + d.mk + '_' + d.ticker, []) || [];
      var next = [];
      for (var i = 0; i < arr.length; i++) {
        if (String(arr[i].id) === String(id)) {
          if (!isMineCmt(arr[i])) { toast(t('err_cmt_forbidden')); return; }
          continue;
        }
        next.push(arr[i]);
      }
      if (next.length === arr.length) { toast(t('err_cmt_missing')); comm.deleting = null; renderCommunity(); return; }
      store.setJSON('st_cmt_' + d.mk + '_' + d.ticker, next);
      comm.data = localCommunity(d.mk, d.ticker); comm.deleting = null; renderCommunity(); toast(t('toast_deleted'));
    }
  }
  function submitAuth(provider, nickname) {
    var payload = { provider: provider, nickname: nickname, agree_age: true, agree_privacy: true, agree_terms: true };
    if (backend) {
      return postJSON('api/auth', payload).then(function (x) {
        if (x.body && x.body.ok && x.body.user) { user = x.body.user; store.setJSON('st_user', user); return user; }
        throw new Error((x.body && x.body.message) || t('login_err'));
      });
    }
    user = { nickname: nickname, provider: provider };
    store.setJSON('st_user', user);
    return Promise.resolve(user);
  }
  function runPending() {
    var p = comm.pending; comm.pending = null; if (!p) return;
    if (p.type === 'vote') doVote(p.vote);
    else if (p.type === 'comment') {
      var ta = $('cmtInput');
      if (ta) { ta.value = p.body; var cc = $('cmtCount'); if (cc) cc.textContent = p.body.length + ' / 500'; }
      doComment();
    }
  }

  /* ================= community UI ================= */
  function communityHTML() {
    var d = comm.data;
    var u = user;
    var head = '<h3>' + esc(t('community_title')) + (u ? '<span class="user-chip">' + esc(t('user_chip', { nick: u.nickname })) + '</span>' : '') + '</h3>';
    if (!d) {
      return head + '<div class="cmt-empty">' + esc(t('cmt_loading')) + '</div>';
    }
    var v = d.votes || { agree: 0, disagree: 0, total: 0 };
    var total = v.total || 0;
    var agP = total ? Math.round(v.agree / total * 100) : 0, dgP = total ? 100 - agP : 0;
    var s = state.detail ? BY[state.detail.mk][state.detail.ticker] : null;
    var voteHTML = '<p class="vote-q">' + esc(t('vote_q', { tier: s ? s.grade : '' })) + '</p>' +
      '<div class="vote-btns">' +
      '<button class="vote-btn agree" type="button" data-vote="agree" aria-pressed="' + (d.mine === 'agree' ? 'true' : 'false') + '"><span class="vi" aria-hidden="true">👍</span><span>' + esc(t('vote_agree')) + '</span><b>' + group3(v.agree || 0) + '</b></button>' +
      '<button class="vote-btn disagree" type="button" data-vote="disagree" aria-pressed="' + (d.mine === 'disagree' ? 'true' : 'false') + '"><span class="vi" aria-hidden="true">👎</span><span>' + esc(t('vote_disagree')) + '</span><b>' + group3(v.disagree || 0) + '</b></button>' +
      '</div>' +
      '<div class="ratio-wrap">' +
      '<div class="ratio' + (total ? '' : ' empty') + '" aria-hidden="true"><span class="agree" style="width:' + (total ? agP : 50) + '%"></span><span class="disagree" style="width:' + (total ? dgP : 50) + '%"></span></div>' +
      '<div class="ratio-legend"><span class="agree">' + esc(t('vote_agree')) + ' <b>' + (total ? agP + '%' : '—') + '</b></span><span class="disagree">' + esc(t('vote_disagree')) + ' <b>' + (total ? dgP + '%' : '—') + '</b></span></div>' +
      '<div class="vote-meta"><span>' + (total ? esc(t('vote_total', { n: group3(total) })) : esc(t('vote_none'))) + '</span>' +
      (d.mine ? '<span>' + esc(t('vote_mine', { v: d.mine === 'agree' ? t('vote_agree') : t('vote_disagree') })) + '</span>' : (u ? '' : '<span>' + esc(t('vote_login_hint')) + '</span>')) + '</div>' +
      '</div>';

    var cmts = d.comments || [];
    var listHTML = cmts.length ? '<ul class="cmt-list">' + cmts.map(function (c) {
      var pv = { kakao: t('prov_label_kakao'), naver: t('prov_label_naver'), google: t('prov_label_google') }[c.provider] || c.provider;
      var mine = isMineCmt(c);
      var editing = comm.editing && String(comm.editing.id) === String(c.id);
      var deleting = comm.deleting != null && String(comm.deleting) === String(c.id);
      var head = '<div class="cmt-head"><span class="cmt-author">' + esc(c.author) + '</span><span class="cmt-prov ' + esc(c.provider) + '">' + esc(pv) + '</span>' +
        (c.edited ? '<span class="cmt-edited">' + esc(t('cmt_edited')) + '</span>' : '') +
        '<span class="cmt-time">' + esc(String(c.created_at || '').replace('T', ' ').slice(0, 16)) + '</span></div>';
      if (editing) {
        var etxt = comm.editing.text != null ? comm.editing.text : (c.body || '');
        return '<li class="cmt editing" data-cid="' + esc(c.id) + '">' + head +
          '<textarea class="cmt-edit-input" id="cmtEdit_' + esc(c.id) + '" maxlength="500" aria-label="' + esc(t('cmt_edit_ph')) + '">' + esc(etxt) + '</textarea>' +
          '<div class="cmt-edit-row"><span class="cmt-count" id="cmtEditCount">' + etxt.length + ' / 500</span>' +
          '<div class="cmt-actions"><button type="button" class="cmt-btn save" data-cmt-save="' + esc(c.id) + '">' + esc(t('cmt_save')) + '</button>' +
          '<button type="button" class="cmt-btn" data-cmt-cancel="1">' + esc(t('cmt_cancel')) + '</button></div></div></li>';
      }
      var act = '';
      if (mine) {
        act = deleting
          ? '<div class="cmt-actions"><span class="cmt-confirm-q">' + esc(t('cmt_delete_q')) + '</span>' +
            '<button type="button" class="cmt-btn danger" data-cmt-del-ok="' + esc(c.id) + '">' + esc(t('cmt_confirm')) + '</button>' +
            '<button type="button" class="cmt-btn" data-cmt-cancel="1">' + esc(t('cmt_cancel')) + '</button></div>'
          : '<div class="cmt-actions"><button type="button" class="cmt-btn" data-cmt-edit="' + esc(c.id) + '">' + esc(t('cmt_edit')) + '</button>' +
            '<button type="button" class="cmt-btn danger-ghost" data-cmt-del="' + esc(c.id) + '">' + esc(t('cmt_delete')) + '</button></div>';
      }
      return '<li class="cmt' + (deleting ? ' confirming' : '') + '" data-cid="' + esc(c.id) + '">' + head + '<p class="cmt-body">' + esc(c.body) + '</p>' + act + '</li>';
    }).join('') + '</ul>' : '<p class="cmt-empty">' + esc(t('cmt_empty')) + '</p>';

    var formHTML = '<div class="cmt-form">' +
      '<textarea id="cmtInput" maxlength="500" placeholder="' + esc(t('cmt_ph')) + '" aria-label="' + esc(t('cmt_ph')) + '"></textarea>' +
      '<div class="cmt-form-row"><span class="cmt-count" id="cmtCount">0 / 500</span>' +
      '<button class="primary" id="cmtSubmit" type="button">' + esc(u ? t('cmt_submit') : t('cmt_login_btn')) + '</button></div></div>';

    return head + voteHTML + formHTML + '<div class="section-head" style="margin:14px 2px 0"><h2 style="font-size:14px">' + esc(t('cmt_title')) + ' ' + cmts.length + '</h2></div>' + listHTML;
  }
  function renderCommunity() {
    var w = $('community'); if (!w) return;
    var prevVal = '';
    var oldTa = $('cmtInput'); if (oldTa) prevVal = oldTa.value;
    if (comm.clearInput) { prevVal = ''; comm.clearInput = false; }
    w.innerHTML = communityHTML();
    var ta = $('cmtInput');
    if (ta) {
      if (prevVal) { ta.value = prevVal; }
      var cc = $('cmtCount'); if (cc) cc.textContent = (ta.value || '').length + ' / 500';
      ta.addEventListener('input', function () { var c2 = $('cmtCount'); if (c2) c2.textContent = (ta.value || '').length + ' / 500'; });
    }
    if (comm.editing) {
      var et = $('cmtEdit_' + comm.editing.id);
      if (et) { try { et.focus(); et.setSelectionRange(et.value.length, et.value.length); } catch (e2) {} }
    }
  }
  function bindCommunityEvents() {
    $('community').addEventListener('click', function (e) {
      var vb = e.target.closest ? e.target.closest('[data-vote]') : null;
      if (vb) { doVote(vb.getAttribute('data-vote')); return; }
      var sb = e.target.closest ? e.target.closest('#cmtSubmit') : null;
      if (sb) {
        if (!user) { var d = state.detail; var ta = $('cmtInput'); var body = ta ? (ta.value || '').trim() : ''; if (d && body) { comm.pending = { type: 'comment', body: body }; } openLogin(); return; }
        doComment(); return;
      }
      var eb = e.target.closest ? e.target.closest('[data-cmt-edit]') : null;
      if (eb) { startEditCmt(eb.getAttribute('data-cmt-edit')); return; }
      var db = e.target.closest ? e.target.closest('[data-cmt-del]') : null;
      if (db) { startDeleteCmt(db.getAttribute('data-cmt-del')); return; }
      var dk = e.target.closest ? e.target.closest('[data-cmt-del-ok]') : null;
      if (dk) { doDeleteComment(dk.getAttribute('data-cmt-del-ok')); return; }
      var sv = e.target.closest ? e.target.closest('[data-cmt-save]') : null;
      if (sv) { doEditComment(sv.getAttribute('data-cmt-save')); return; }
      var cn = e.target.closest ? e.target.closest('[data-cmt-cancel]') : null;
      if (cn) { cancelCmtAction(); return; }
    });
    $('community').addEventListener('input', function (e) {
      var tgt = e.target;
      if (!tgt || !tgt.id || String(tgt.id).indexOf('cmtEdit_') !== 0) return;
      if (comm.editing) comm.editing.text = tgt.value;
      var cc2 = $('cmtEditCount'); if (cc2) cc2.textContent = (tgt.value || '').length + ' / 500';
    });
  }

  /* ================= detail: card + verdict + basis ================= */
  function cardHTML(s) {
    var lv = s.levels, cur = s.currency;
    var isEtf = s.model === 'etf4';
    var keys = axisKeys(s);
    var axes = keys.map(function (k) {
      var val = s.breakdown[k], max = s.breakdown_max[k];
      var w = max ? Math.max(3, Math.min(100, Math.round(val / max * 100))) : 0;
      return '<div class="axis"><span class="ax-label">' + esc(axisShort(k)) + '</span><span class="ax-track"><span class="ax-fill" style="width:' + w + '%"></span></span><span class="ax-num">' + fmtScore(val) + '/' + max + '</span></div>';
    }).join('');
    var pts = ['trend', 'flow', 'value', 'indicators'].map(function (k) {
      var p = (s.phrases[state.lang] || s.phrases.ko)[k];
      return '<div class="point"><span class="pt-tag">' + esc(p.tag) + '</span><span class="pt-text">' + esc(p.text) + '</span></div>';
    }).join('');
    var notices = (L() ? s.notices_en : s.notices) || [];
    var warnHTML = notices.length ? '<div class="card-notices">' + notices.map(function (n) {
      return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>';
    }).join('') + '</div>' : '';
    var badges = '';
    if (secNm(s)) badges += '<span class="badge">' + esc(secNm(s)) + '</span>';
    badges += '<span class="badge theme">' + esc(th(s)) + '</span>';
    gateBadges(s).forEach(function (b) {
      badges += '<span class="badge gate ' + b.tone + '" title="' + esc(b.title) + '">' + esc(b.detail) + '</span>';
    });
    if (s.flags.leveraged) badges += '<span class="badge lev">' + esc(s.kind === 'inv' ? t('card_inv') : t('card_lev')) + '</span>';
    if (s.flags.new_listing) badges += '<span class="badge new">' + esc(t('card_new', { n: s.history_days })) + '</span>';
    if (s.prev && s.prev.grade !== s.grade) badges += '<span class="badge move ' + (gRank(s.grade) > gRank(s.prev.grade) ? 'up' : 'down') + '">' + esc(t('card_prev') + ' ' + s.prev.grade + ' → ' + s.grade) + '</span>';

    var rr = 2 * Math.PI * 44, off = rr * (1 - Math.max(0, Math.min(100, s.score)) / 100);
    var gauge = '<div class="gauge-wrap" role="img" aria-label="score ' + s.score + ' / 100">' +
      '<svg class="gauge-svg" viewBox="0 0 112 112" aria-hidden="true"><circle class="g-track" cx="56" cy="56" r="44"></circle>' +
      '<circle class="g-val" cx="56" cy="56" r="44" stroke-dasharray="' + rr.toFixed(1) + '" stroke-dashoffset="' + off.toFixed(1) + '"></circle></svg>' +
      '<div class="gauge-center"><b>' + fmtScore(s.score) + '</b><span>/ 100</span></div></div>';

    return '<div class="card-head">' +
      '<div class="card-left">' +
        '<div class="card-eyebrow"><span class="brandline">STOCKTIER GLOBAL</span><span class="sep"></span><span class="exch mono">' + esc(s.exchange) + ' · ' + esc(s.ticker) + '</span></div>' +
        '<h2 class="card-name">' + esc(nm(s)) + '</h2>' +
        '<div class="card-badges">' + badges + '</div>' +
        '<div class="card-price-row"><span class="card-price mono">' + price(s.close, cur) + '</span><span class="card-chg ' + cls(s.change_pct) + '">' + arrow(s.change_pct) + ' ' + pct(s.change_pct) + '</span></div>' +
        '<div class="card-sub">' + esc(t('card_prev') + ' ' + price(s.prev_close, cur) + ' · ' + signedMoney(s.change, cur)) + '</div>' +
      '</div>' +
      '<div class="card-rail">' +
        '<div class="grade-badge-lg" aria-label="grade ' + s.grade + '"><span class="gb-letter">' + s.grade + '</span><span class="gb-label">' + esc(t('tier_word')) + '</span></div>' +
        gauge +
        '<div class="card-asof mono">' + esc(t('as_of')) + ' ' + esc(s.base_date) + '</div>' +
      '</div>' +
    '</div>' +
    '<div class="card-levels">' +
      '<div class="lv"><label>' + esc(t('lv_support')) + '</label><b><span class="lvl-full">' + supportRange(lv, cur, 'full') + '</span><span class="lvl-short">' + supportRange(lv, cur, 'short') + '</span></b><small>' + esc(t('lv_avg', { v: shortPrice(lv.support_avg, cur) })) + '</small></div>' +
      '<div class="lv"><label>' + esc(t('lv_resistance')) + '</label><b>' + price(lv.resistance, cur) + '</b><small class="pct-pos">' + (lv.pct_to_resistance_from_support > 0 ? '+' : '') + lv.pct_to_resistance_from_support.toFixed(1) + '%</small></div>' +
      '<div class="lv"><label>' + esc(t('lv_exit')) + '</label><b>' + price(lv.exit, cur) + '</b><small class="pct-neg">' + lv.pct_to_exit_from_support.toFixed(1) + '%</small></div>' +
    '</div>' +
    '<div class="lv-note">' + esc(t('lv_note', { avg: shortPrice(lv.support_avg, cur), rr: lv.risk_reward.toFixed(2), basis: L() ? lv.resistance_basis_en : lv.resistance_basis })) + '</div>' +
    warnHTML +
    '<div class="card-sec-title">' + esc(isEtf ? t('sec_axes4') : t('sec_axes5')) + '</div><div class="axes">' + axes + '</div>' +
    '<div class="card-sec-title">' + esc(t('sec_points')) + '</div><div class="points">' + pts + '</div>' +
    '<div class="card-foot">' + esc(t('card_disclaimer')) + '</div>' +
    '<div class="card-brand"><span>STOCKTIER GLOBAL · stocktierglobal.com</span><span>' + esc(t('as_of')) + ' ' + esc(s.base_date) + '</span></div>';
  }

  function judgeText(s, k) {
    var en = L(), f = s.flow || {}, rs = s.rs || {}, sig = s.signals || {};
    if (k === 'trend') {
      var tr = sig.trend || {};
      return st(tr, 'structure_state') + ' (+' + (tr.structure || 0) + ') · ' + (en ? 'Bollinger ' : '볼린저 ') + st(tr, 'bollinger_state') + ' (+' + (tr.bollinger || 0) + ')';
    }
    if (k === 'rs') {
      var base = st(rs, 'state') + (st(rs, 'note') ? ' · ' + st(rs, 'note') : '');
      if (rs.excess10_pp == null) return base;
      var bench = en ? (rs.benchmark_label_en || 'index') : (rs.benchmark_label || '지수');
      if (en) return base + ' — 10-day ' + fmtPp(rs.excess10_pp) + ' · 20-day ' + fmtPp(rs.excess20_pp) + ' vs ' + bench + ' (stock 10-day ' + fnum(rs.ret10_pct) + '%, 20-day ' + fnum(rs.ret20_pct) + '%)';
      return base + ' — 10일 ' + fmtPp(rs.excess10_pp) + ' · 20일 ' + fmtPp(rs.excess20_pp) + ' (' + bench + ' 대비; 종목 10일 ' + fnum(rs.ret10_pct) + '%, 20일 ' + fnum(rs.ret20_pct) + '%)';
    }
    if (k === 'flow') {
      if (f.model === 'kr_supply') {
        if (en) return 'Last 5 sessions foreign & institutional net buying: both ' + f.both_buy_days + 'd · single ' + f.single_buy_days + 'd (foreign streak ' + f.foreign_consec_buy + 'd) · Volume ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')';
        return '최근 5거래일 외인·기관 동반 순매수 ' + f.both_buy_days + '일·단독 ' + f.single_buy_days + '일 (외국인 연속 순매수 ' + f.foreign_consec_buy + '일) · 거래량 20일 평균 대비 ' + f.volume_ratio_pct + '% (' + st(f, 'volume_state') + ')';
      }
      var s1 = en ? ('Trading value ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')') : ('거래대금 20일 평균 대비 ' + f.volume_ratio_pct + '% (' + st(f, 'volume_state') + ')');
      var s2 = f.tv_trend_ratio_pct != null ? ' · ' + (en ? '5-day flow trend ' : '5일 거래대금 추세 ') + f.tv_trend_ratio_pct + '% (' + tvShort(f) + ')' : (' · ' + tvShort(f));
      return s1 + s2;
    }
    if (k === 'momentum') {
      var m = sig.momentum || {};
      return 'RSI(14) ' + (m.rsi != null ? m.rsi : '-') + ' — ' + st(m, 'state') + (st(m, 'note') ? ' · ' + st(m, 'note') : '');
    }
    var v = s.valuation || {};
    if (s.model === 'etf4') return st(v, 'value_state');
    var parts = [(en ? 'Verdict: ' : '판정: ') + st(v, 'value_state')];
    if (v.per != null) parts.push('PER ' + v.per.toFixed(2) + 'x' + (v.industry_per && v.industry_per > 0 ? (en ? ' (peer ' + v.industry_per.toFixed(2) + 'x, ' + Math.round((v.per / v.industry_per - 1) * 100) + '% vs peer)' : ' (업종 평균 ' + v.industry_per.toFixed(2) + '배 대비 ' + Math.round((v.per / v.industry_per - 1) * 100) + '%)') : ''));
    if (v.pbr != null) parts.push('PBR ' + v.pbr.toFixed(2) + 'x' + (v.industry_pbr && v.industry_pbr > 0 ? (en ? ' (peer ' + v.industry_pbr.toFixed(2) + 'x)' : ' (업종 평균 ' + v.industry_pbr.toFixed(2) + '배)') : ''));
    if (v.div_yield != null && v.div_yield > 0) parts.push((en ? 'Dividend yield ' : '배당수익률 ') + v.div_yield.toFixed(2) + '%');
    if (v.peer_label) parts.push(en ? 'vs ' + (v.peer_label_en || 'peer group') : v.peer_label + ' 기준');
    return parts.join(' · ');
  }
  function verdictHTML(s) {
    var rows = axisKeys(s).map(function (k) {
      return '<div class="judge-row"><span class="j-label">' + esc(axisName(k, s)) + '</span><span class="j-desc">' + esc(judgeText(s, k)) + '</span><span class="j-score">' + fmtScore(s.breakdown[k]) + '/' + s.breakdown_max[k] + '</span></div>';
    }).join('');
    var notes = (L() ? s.notes_en : s.notes) || [];
    var notices = (L() ? s.notices_en : s.notices) || [];
    return '<h3>' + esc(s.model === 'etf4' ? t('verdict_title4') : t('verdict_title')) + '<span class="pill">' + esc(s.grade + ' · ' + fmtScore(s.score) + ' / 100') + '</span></h3>' +
      '<div class="judge">' + rows + '</div>' +
      (notes.length ? '<ul class="note-list">' + notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') +
      (notices.length ? '<div class="notice-list">' + notices.map(function (n) { return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>'; }).join('') + '</div>' : '');
  }
  function basisBtnText(s) { return s.model === 'etf4' ? t('basis_btn4') : t('basis_btn'); }

  function basisHTML(s) {
    var cur = s.currency, ind = s.indicators, v = s.valuation, f = s.flow, rs = s.rs, lv = s.levels;
    var en = L();
    function cell(label, val, sub) { return '<div class="cell"><label>' + label + '</label><b>' + val + '</b>' + (sub ? '<small>' + sub + '</small>' : '') + '</div>'; }
    function ma(vv) { return vv != null ? price(vv, cur) : esc(t('m_na')); }
    var rows = axisKeys(s).map(function (k) {
      return '<div class="judge-row"><span class="j-label">' + esc(axisName(k, s)) + '</span><span class="j-desc">' + esc(judgeText(s, k)) + '</span><span class="j-score">' + fmtScore(s.breakdown[k]) + '/' + s.breakdown_max[k] + '</span></div>';
    }).join('');
    var flowCell = f.model === 'kr_supply'
      ? cell(t('m_flow'), (en ? 'both ' + f.both_buy_days + 'd · single ' + f.single_buy_days + 'd' : '동반 ' + f.both_buy_days + '일 · 단독 ' + f.single_buy_days + '일'), (en ? 'foreign streak ' : '외국인 연속 순매수 ') + f.foreign_consec_buy + (en ? 'd' : '일'))
      : cell(t('m_flow_us'), f.tv_trend_ratio_pct != null ? f.tv_trend_ratio_pct + '%' : '-', esc(tvShort(f)));
    var cells =
      cell(t('m_price'), price(s.close, cur), '<span class="' + cls(s.change_pct) + '">' + arrow(s.change_pct) + ' ' + pct(s.change_pct) + '</span> · ' + signedMoney(s.change, cur)) +
      cell(t('m_mcap'), s.market_cap != null ? bigMoney(s.market_cap, cur) : '-', t('m_tval') + ' ' + bigMoney(s.trading_value, cur)) +
      cell(t('m_sector'), esc(secNm(s) || '-'), (en ? 'industry ' : '업종 ') + esc((en ? s.industry_en : s.industry) || '-')) +
      cell('RSI(14)', ind.rsi != null ? ind.rsi : '-', ind.rsi >= 70 ? (en ? 'overbought watch' : '과열 경계') : (ind.rsi <= 30 ? (en ? 'oversold' : '과매도') : (en ? 'neutral zone' : '중립권'))) +
      cell(t('m_atr'), ind.atr_pct != null ? ind.atr_pct + '%' : '-', ind.atr_pct >= 6 ? t('m_highvol') : t('m_dailyvol')) +
      cell(t('m_vol'), (ind.vol_ratio != null ? Math.round(ind.vol_ratio * 100) + '%' : '-'), t('m_vol_sub')) +
      cell(t('m_ma5'), ma(ind.ma5), t('m_ma20') + ' ' + ma(ind.ma20)) +
      cell(t('m_ma60'), ma(ind.ma60), t('m_ma120') + ' ' + ma(ind.ma120)) +
      cell(t('m_bb'), (ind.bb_lower != null ? price(ind.bb_lower, cur) + '~' + price(ind.bb_upper, cur) : '-'), t('m_bb_mid') + ' ' + (ind.bb_mid != null ? price(ind.bb_mid, cur) : '-')) +
      cell(t('m_high60'), ind.high60 != null ? price(ind.high60, cur) : '-', ind.drawdown_60_pct != null ? esc(t('m_high60_sub', { v: (ind.drawdown_60_pct > 0 ? '+' : '') + ind.drawdown_60_pct + '%' })) : '-') +
      cell(t('m_low20'), ind.low20 != null ? price(ind.low20, cur) : '-', t('m_high20') + ' ' + (ind.high20 != null ? price(ind.high20, cur) : '-')) +
      cell(t('m_valuation'), (v.per != null ? v.per.toFixed(2) + 'x' : t('val_loss')) + ' / ' + (v.pbr != null ? v.pbr.toFixed(2) + 'x' : '-'), (v.div_yield != null ? t('m_div') + ' ' + v.div_yield.toFixed(2) + '%' : '')) +
      cell(t('m_peer_per'), v.industry_per != null ? v.industry_per.toFixed(2) + 'x' : '-', t('m_peer_pbr') + ' ' + (v.industry_pbr != null ? v.industry_pbr.toFixed(2) + 'x' : '-') + (v.peer_label ? ' · ' + esc(en ? (v.peer_label_en || '') : v.peer_label) : '')) +
      flowCell +
      (f.model === 'kr_supply' ? '' : cell(t('m_flow_vol'), ind.vol_ratio != null ? Math.round(ind.vol_ratio * 100) + '%' : '-', t('m_vol_sub'))) +
      cell(t('m_rs'), rs.excess20_pp != null ? fmtPp(rs.excess20_pp) : '-', esc(t('m_rs_20', { b: en ? (rs.benchmark_label_en || 'index') : (rs.benchmark_label || '지수') })) + ' · ' + (rs.excess10_pp != null ? fmtPp(rs.excess10_pp) : '-')) +
      cell(t('m_rr'), lv.risk_reward.toFixed(2), t('m_rr_sub')) +
      cell(t('m_res_basis'), esc(en ? lv.resistance_basis_en : lv.resistance_basis), esc(t('m_sup_basis') + ' ' + (en ? lv.support_basis_en : lv.support_basis))) +
      cell(t('m_hist'), s.history_days + (en ? ' sessions' : '거래일'), esc(s.flags.new_listing ? t('hist_new') : t('hist_ok'))) +
      cell(t('m_prev'), s.prev ? (s.prev.grade + ' · ' + fmtScore(s.prev.score)) : '-', s.prev ? (esc(s.prev.date) + ' · ' + (s.prev.delta > 0 ? '+' : '') + s.prev.delta + t('score_pts')) : '');
    var notes = (L() ? s.notes_en : s.notes) || [];
    var notices = (L() ? s.notices_en : s.notices) || [];
    return '<div class="basis-h">' + esc(t('basis_judge')) + '</div><div class="judge">' + rows + '</div>' +
      (notes.length ? '<ul class="note-list">' + notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') +
      (notices.length ? '<div class="basis-h">' + esc(t('basis_notices')) + '</div><div class="notice-list">' + notices.map(function (n) { return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>'; }).join('') + '</div>' : '') +
      '<div class="basis-h">' + esc(t('basis_metrics')) + '</div><div class="kv">' + cells + '</div>';
  }

  function renderDetail(s) {
    var card = $('card'); card.className = 'card ' + s.grade; card.innerHTML = cardHTML(s);
    $('verdict').innerHTML = verdictHTML(s);
    $('basisBtnLabel').textContent = basisBtnText(s);
    $('backLabel').textContent = t('detail_back');
    $('saveLabel').textContent = t('detail_save');
    $('saveHint').textContent = t('save_hint');
    $('detailLang').textContent = state.lang === 'en' ? '한국어' : 'EN';
    renderCommunity();
  }
  function parseHash() {
    var m = /stock=(KR|US):([0-9A-Za-z.\-]+)/.exec(location.hash || '');
    if (m && BY[m[1]] && BY[m[1]][m[2]]) return { mk: m[1], ticker: m[2] };
    return null;
  }
  function resolveTicker(mk, raw) {
    if (!raw || !BY[mk]) return null;
    if (BY[mk][raw]) return raw;
    var up = String(raw).toUpperCase(), keys = Object.keys(BY[mk]);
    for (var i = 0; i < keys.length; i++) { if (keys[i].toUpperCase() === up) return keys[i]; }
    return null;
  }
  /* Query-string entry used by SEO stock pages: /?market=kr&stock=005930 (also market=kr&lang=en) */
  function parseQuery() {
    var res = null;
    try {
      var sp = new URLSearchParams(location.search || '');
      var mk = String(sp.get('market') || '').toUpperCase();
      var tkRaw = sp.get('stock') || '';
      var lg = String(sp.get('lang') || '').toLowerCase();
      res = {};
      if (mk === 'KR' || mk === 'US') res.mk = mk;
      if (lg === 'ko' || lg === 'en') res.lang = lg;
      if (res.mk && tkRaw) { var tk = resolveTicker(res.mk, tkRaw); if (tk) res.ticker = tk; }
      if (!res.mk && !res.lang && !res.ticker) res = null;
    } catch (e) { res = null; }
    return res;
  }
  function openDetail(mk, ticker, initial) {
    var s = BY[mk] && BY[mk][ticker]; if (!s) return;
    state.detail = { mk: mk, ticker: ticker };
    comm.data = null; comm.pending = null; comm.key = mk + ':' + ticker;
    renderDetail(s);
    var dEl = $('detail'); dEl.hidden = false; dEl.scrollTop = 0;
    document.documentElement.classList.add('locked'); document.body.classList.add('locked');
    if (!initial) { try { history.pushState({ stock: mk + ':' + ticker }, '', '#stock=' + mk + ':' + ticker); } catch (e) {} }
    loadCommunity(mk, ticker);
  }
  function closeDetail(fromPop) {
    state.detail = null;
    $('detail').hidden = true;
    document.documentElement.classList.remove('locked'); document.body.classList.remove('locked');
    hideModal('basisModal'); hideModal('loginModal'); hideModal('infoModal');
    if (!fromPop) {
      if (history.state && history.state.stock) history.back();
      else { try { history.replaceState(null, '', location.pathname); } catch (e) {} }
    }
  }

  /* ================= modals / login ================= */
  function showModal(id) { $(id).hidden = false; }
  function hideModal(id) { $(id).hidden = true; }
  function renderLoginTexts() {
    $('loginTitle').textContent = t('login_title');
    $('loginLead').textContent = t('login_lead');
    $('nickLabel').textContent = t('login_nick');
    $('loginNick').placeholder = t('login_nick_ph');
    $('consAge').innerHTML = t('cons_age');
    $('consPrivacy').innerHTML = t('cons_privacy');
    $('consentDetail').textContent = t('cons_privacy_detail');
    $('consTerms').innerHTML = t('cons_terms');
    $('consentTermsDetail').textContent = t('cons_terms_detail');
    $('loginSubmit').textContent = t('login_submit');
    $('loginNote').textContent = t('login_note');
    var pv = document.querySelectorAll('#providers .prov');
    for (var i = 0; i < pv.length; i++) {
      var p = pv[i].getAttribute('data-provider');
      pv[i].textContent = (p === 'kakao' ? '💬 ' : (p === 'naver' ? 'N ' : 'G ')) + t('prov_label_' + p);
    }
  }
  function updateLoginBtn() {
    var nick = $('loginNick').value.trim();
    var ok = !!loginState.provider && nick.length >= 1 && nick.length <= 20 && $('chkAge').checked && $('chkPrivacy').checked && $('chkTerms').checked;
    $('loginSubmit').disabled = !ok;
  }
  function openLogin() {
    loginState.provider = null;
    $('loginNick').value = (user && user.nickname) || '';
    $('chkAge').checked = false; $('chkPrivacy').checked = false; $('chkTerms').checked = false;
    var pv = document.querySelectorAll('#providers .prov');
    for (var i = 0; i < pv.length; i++) pv[i].setAttribute('aria-pressed', 'false');
    $('loginErr').textContent = '';
    renderLoginTexts();
    updateLoginBtn();
    showModal('loginModal');
    setTimeout(function () { try { $('loginNick').focus(); } catch (e) {} }, 60);
  }

  /* ================= Canvas 1080x1440 PNG ================= */
  var FONT = 'Pretendard, "Noto Sans KR", "Noto Sans CJK KR", "Apple SD Gothic Neo", system-ui, sans-serif';
  var MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  var GC = {
    S: { c: '#FACC15', b: '#FEF08A', d: '#7a5a05', glow: 'rgba(250,204,21,.46)' },
    A: { c: '#34D399', b: '#A7F3D0', d: '#065F46', glow: 'rgba(52,211,153,.42)' },
    B: { c: '#60A5FA', b: '#BFDBFE', d: '#16307A', glow: 'rgba(96,165,250,.42)' },
    C: { c: '#FB7185', b: '#FECDD3', d: '#7B1230', glow: 'rgba(251,113,133,.40)' }
  };
  function rr(ctx, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function wrapLines(ctx, text, maxWidth) {
    var words = String(text).split(' '); var lines = [], cur = '';
    function pushLong(word) { var part = ''; for (var k = 0; k < word.length; k++) { var ch = word[k]; if (ctx.measureText(part + ch).width > maxWidth && part) { lines.push(part); part = ch; } else part += ch; } return part; }
    for (var i = 0; i < words.length; i++) {
      var w = words[i]; var test = cur ? cur + ' ' + w : w;
      if (ctx.measureText(test).width <= maxWidth) { cur = test; continue; }
      if (cur) lines.push(cur);
      if (ctx.measureText(w).width <= maxWidth) cur = w; else cur = pushLong(w);
    }
    if (cur) lines.push(cur);
    return lines.length ? lines : [''];
  }
  function fitFont(ctx, text, weight, size, family, maxWidth) { var s = size; while (s > 10) { ctx.font = weight + ' ' + s + 'px ' + family; if (ctx.measureText(String(text)).width <= maxWidth) break; s -= 1; } return s; }
  function spaced(ctx, text, x, y, gap) {
    if (ctx.letterSpacing !== undefined) { ctx.letterSpacing = gap + 'px'; ctx.fillText(text, x, y); ctx.letterSpacing = '0px'; return; }
    var cx = x; for (var i = 0; i < text.length; i++) { ctx.fillText(text[i], cx, y); cx += ctx.measureText(text[i]).width + gap; }
  }
  function drawPill(ctx, x, y, text, fg, bg, bd) {
    ctx.font = '800 21px ' + FONT; var tw = ctx.measureText(text).width; var w = tw + 30, h = 40;
    rr(ctx, x, y, w, h, 20); ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = bd; ctx.lineWidth = 1.6; ctx.stroke();
    ctx.fillStyle = fg; ctx.textAlign = 'left'; ctx.fillText(text, x + 15, y + 27);
    return w;
  }
  function drawScorecard(s) {
    var W = 1080, H = 1440, PAD = 56;
    var c = $('pngCanvas'); c.width = W; c.height = H;
    var ctx = c.getContext('2d');
    var g = GC[s.grade], lv = s.levels, ind = s.indicators, cur = s.currency, en = L();
    var innerW = W - PAD * 2;

    var bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, '#171A22'); bg.addColorStop(.5, '#0F1116'); bg.addColorStop(1, '#090A0D');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    var rg = ctx.createRadialGradient(W * 0.83, H * 0.13, 20, W * 0.83, H * 0.13, 640);
    rg.addColorStop(0, g.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(255,255,255,.025)'; ctx.lineWidth = 1;
    for (var gx = PAD; gx < W; gx += 64) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
    for (var gy = 0; gy < H; gy += 64) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }

    ctx.textBaseline = 'alphabetic';
    /* yellow tier-ladder mark + STOCKTIER WHITE + GLOBAL YELLOW */
    rr(ctx, PAD, 46, 34, 34, 9); ctx.fillStyle = '#FACC15'; ctx.fill();
    ctx.fillStyle = '#0B0C10';
    rr(ctx, PAD + 5, 65, 5, 10, 1.5); ctx.fill(); rr(ctx, PAD + 14.5, 58, 5, 17, 1.5); ctx.fill(); rr(ctx, PAD + 24, 51, 5, 24, 1.5); ctx.fill();
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.font = '900 25px ' + FONT;
    ctx.fillText('STOCKTIER', PAD + 46, 73);
    var wStock = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#FACC15'; ctx.font = '900 17px ' + MONO;
    spaced(ctx, 'GLOBAL', PAD + 46 + wStock + 12, 72, 2.5);
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 22px ' + MONO;
    ctx.fillText((s.exchange || '').toUpperCase() + ' · ' + s.ticker, W - PAD, 73);
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, 100); ctx.lineTo(W - PAD, 100); ctx.stroke();

    /* right rail: grade badge + arc gauge */
    var rx = W - PAD - 356;
    var bx = rx, by = 126, bs = 168;
    ctx.save(); ctx.shadowColor = g.glow; ctx.shadowBlur = 46; rr(ctx, bx, by, bs, bs, 34); ctx.fillStyle = '#12141A'; ctx.fill(); ctx.restore();
    var bgr = ctx.createLinearGradient(bx, by, bx + bs, by + bs);
    bgr.addColorStop(0, '#2A2E3A'); bgr.addColorStop(.55, '#1B1E28'); bgr.addColorStop(1, '#12141A');
    rr(ctx, bx, by, bs, bs, 34); ctx.fillStyle = bgr; ctx.fill();
    var hgr = ctx.createRadialGradient(bx + bs * 0.3, by + bs * 0.02, 4, bx + bs * 0.3, by + bs * 0.02, bs * 0.95);
    hgr.addColorStop(0, 'rgba(255,255,255,.18)'); hgr.addColorStop(.42, 'rgba(255,255,255,.03)'); hgr.addColorStop(1, 'rgba(0,0,0,0)');
    rr(ctx, bx, by, bs, bs, 34); ctx.fillStyle = hgr; ctx.fill();
    rr(ctx, bx + 2, by + 2, bs - 4, bs - 4, 32); ctx.strokeStyle = g.c; ctx.lineWidth = 3.5; ctx.stroke();
    var lg = ctx.createLinearGradient(0, by + 18, 0, by + bs - 20);
    lg.addColorStop(0, '#ffffff'); lg.addColorStop(.36, g.b); lg.addColorStop(.72, g.c); lg.addColorStop(1, g.d);
    ctx.save(); ctx.textAlign = 'center'; ctx.font = '900 118px ' + FONT; ctx.shadowColor = g.glow; ctx.shadowBlur = 32; ctx.fillStyle = lg;
    ctx.fillText(s.grade, bx + bs / 2, by + bs - 40); ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = g.c; ctx.font = '800 15px ' + MONO;
    spaced(ctx, 'TIER', bx + bs / 2 - 20, by + bs - 16, 5);

    var cx = rx + bs + 22 + 78, cy = by + 84, GR = 68;
    ctx.lineWidth = 15; ctx.lineCap = 'butt'; ctx.strokeStyle = 'rgba(255,255,255,.12)';
    ctx.beginPath(); ctx.arc(cx, cy, GR, 0, Math.PI * 2); ctx.stroke();
    var frac = Math.max(0, Math.min(100, s.score)) / 100;
    ctx.save(); ctx.shadowColor = g.glow; ctx.shadowBlur = 18; ctx.strokeStyle = g.c; ctx.lineCap = 'round'; ctx.lineWidth = 15;
    if (frac > 0) { ctx.beginPath(); ctx.arc(cx, cy, GR, -Math.PI / 2, -Math.PI / 2 + frac * Math.PI * 2); ctx.stroke(); }
    ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; ctx.font = '800 46px ' + MONO; ctx.fillText(fmtScore(s.score), cx, cy + 10);
    ctx.fillStyle = '#94A3B8'; ctx.font = '700 17px ' + MONO; ctx.fillText('/ 100', cx, cy + 32);
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 20px ' + MONO;
    ctx.fillText((en ? 'AS OF ' : '기준일 ') + s.base_date, W - PAD, by + bs + 32);

    /* left column */
    var lx = PAD, lw = rx - PAD - 28;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC';
    var nameSize = fitFont(ctx, nm(s), '900', 64, FONT, lw);
    ctx.font = '900 ' + nameSize + 'px ' + FONT; ctx.fillText(nm(s), lx, 188);
    var pills = [];
    if (secNm(s)) pills.push([secNm(s), '#c9dbec', 'rgba(255,255,255,.08)', 'rgba(255,255,255,.22)']);
    pills.push([th(s), g.c, 'rgba(255,255,255,.06)', g.c]);
    gateBadges(s).forEach(function (b) {
      pills.push([b.detail, '#FFD08A', 'rgba(255,140,30,.22)', 'rgba(255,175,70,.8)']);
    });
    if (s.flags.leveraged) pills.push([en ? (s.kind === 'inv' ? 'INVERSE 3X' : 'LEVERAGED 3X') : (s.kind === 'inv' ? '인버스 3X' : '레버리지 3X'), '#ffd08a', 'rgba(255,170,60,.16)', 'rgba(255,190,100,.6)']);
    if (s.flags.new_listing) pills.push([(en ? 'NEW LISTING · ' : '신규 상장 · ') + s.history_days + (en ? 'D' : '일'), '#b9d8ff', 'rgba(96,165,250,.15)', 'rgba(120,180,255,.6)']);
    if (s.prev && s.prev.grade !== s.grade) pills.push([(en ? 'PREV ' : '전일 ') + s.prev.grade + ' → ' + s.grade, gRank(s.grade) > gRank(s.prev.grade) ? '#ff9aa3' : '#9cc2ff', 'rgba(255,255,255,.07)', 'rgba(255,255,255,.25)']);
    ctx.font = '800 21px ' + FONT;
    var px = lx, py = 214, rows = 1;
    pills.forEach(function (p) {
      var w = ctx.measureText(p[0]).width + 30;
      if (px + w > lx + lw && px > lx) { px = lx; py += 48; rows += 1; }
      drawPill(ctx, px, py, p[0], p[1], p[2], p[3]);
      px += w + 8;
    });
    var priceY = py + 48 + 64;
    ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
    var priceTxt = price(s.close, cur);
    ctx.font = '900 52px ' + MONO; ctx.fillText(priceTxt, lx, priceY);
    var pw = ctx.measureText(priceTxt).width;
    ctx.font = '800 27px ' + FONT; ctx.fillStyle = s.change_pct > 0 ? '#F6465D' : (s.change_pct < 0 ? '#4DA3FF' : '#94A3B8');
    ctx.fillText(arrow(s.change_pct) + ' ' + pct(s.change_pct), lx + pw + 14, priceY - 3);
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 21px ' + FONT;
    ctx.fillText((en ? 'Prev close ' : '전일 종가 ') + price(s.prev_close, cur) + ' (' + signedMoney(s.change, cur) + ')', lx, priceY + 34);

    var topEnd = Math.max(priceY + 66, by + bs + 58);
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, topEnd); ctx.lineTo(W - PAD, topEnd); ctx.stroke();

    /* levels */
    var boxY = topEnd + 26, boxH = 160, gap = 16, boxW = (innerW - gap * 2) / 3;
    var boxes = [
      { label: t('lv_support'), value: (cur !== 'USD' && Math.round(lv.support_min) === Math.round(lv.support_max)) ? price(lv.support_min, cur) : supportRange(lv, cur, 'short').replace('~', '–'), sub: t('lv_avg', { v: shortPrice(lv.support_avg, cur) }), color: '#b9cbe0' },
      { label: t('lv_resistance'), value: price(lv.resistance, cur), sub: (lv.pct_to_resistance_from_support > 0 ? '+' : '') + lv.pct_to_resistance_from_support.toFixed(1) + '%', color: '#4fe0ab' },
      { label: t('lv_exit'), value: price(lv.exit, cur), sub: lv.pct_to_exit_from_support.toFixed(1) + '%', color: '#ff8b98' }
    ];
    boxes.forEach(function (b, i) {
      var x = PAD + i * (boxW + gap);
      rr(ctx, x, boxY, boxW, boxH, 20); ctx.fillStyle = 'rgba(255,255,255,.04)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.09)'; ctx.lineWidth = 1.6; ctx.stroke();
      ctx.textAlign = 'center';
      ctx.fillStyle = '#94A3B8'; ctx.font = '700 21px ' + FONT; ctx.fillText(b.label, x + boxW / 2, boxY + 42);
      ctx.fillStyle = '#ffffff'; var vs = fitFont(ctx, b.value, '900', 32, FONT, boxW - 26);
      ctx.font = '900 ' + vs + 'px ' + FONT; ctx.fillText(b.value, x + boxW / 2, boxY + 88);
      ctx.fillStyle = b.color; ctx.font = '800 21px ' + FONT; ctx.fillText(b.sub, x + boxW / 2, boxY + 122);
    });
    ctx.textAlign = 'left';
    var y = boxY + boxH + 30;
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 20px ' + FONT;
    var noteTxt = t('lv_note', { avg: price(lv.support_avg, cur), rr: lv.risk_reward.toFixed(2), basis: en ? lv.resistance_basis_en : lv.resistance_basis });
    ctx.font = '600 ' + fitFont(ctx, noteTxt, '600', 20, FONT, innerW) + 'px ' + FONT;
    ctx.fillText(noteTxt, PAD, y);
    y += 18;

    /* warnings / notices */
    var notices = (en ? s.notices_en : s.notices) || [];
    if (notices.length) {
      y += 8;
      notices.slice(0, 3).forEach(function (n) {
        ctx.font = '600 20px ' + FONT;
        var lines = wrapLines(ctx, n, innerW - 44);
        var h = lines.length * 27 + 20;
        rr(ctx, PAD, y, innerW, h, 12);
        ctx.fillStyle = s.flags.leveraged ? 'rgba(255,170,60,.14)' : 'rgba(96,165,250,.12)'; ctx.fill();
        ctx.strokeStyle = s.flags.leveraged ? 'rgba(255,190,100,.4)' : 'rgba(120,180,255,.32)'; ctx.lineWidth = 1.4; ctx.stroke();
        ctx.fillStyle = s.flags.leveraged ? '#ffd79a' : '#bcd9ff';
        for (var li = 0; li < lines.length; li++) ctx.fillText(lines[li], PAD + 22, y + 31 + li * 27);
        y += h + 8;
      });
    }

    /* axes */
    var keys = axisKeys(s);
    y += 18;
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 19px ' + MONO; spaced(ctx, en ? 'AXIS SCORES' : '축별 점수', PAD, y + 18, 2);
    y += 16;
    var rowH = 50;
    keys.forEach(function (k) {
      var val = s.breakdown[k], max = s.breakdown_max[k];
      ctx.textAlign = 'left'; ctx.fillStyle = '#CBD5E1'; ctx.font = '700 23px ' + FONT;
      ctx.fillText(axisName(k, s), PAD, y + 34);
      var tx = PAD + 236, tw = innerW - 236 - 104;
      rr(ctx, tx, y + 19, tw, 16, 8); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.fill();
      var fw = Math.max(8, tw * Math.min(1, val / max));
      var fg = ctx.createLinearGradient(tx, 0, tx + fw, 0); fg.addColorStop(0, g.c); fg.addColorStop(1, '#ffffff');
      rr(ctx, tx, y + 19, fw, 16, 8); ctx.fillStyle = fg; ctx.fill();
      ctx.textAlign = 'right'; ctx.fillStyle = '#CBD5E1'; ctx.font = '700 21px ' + MONO;
      ctx.fillText(fmtScore(val) + '/' + max, W - PAD, y + 34);
      ctx.textAlign = 'left';
      y += rowH;
    });

    /* points */
    y += 14;
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 19px ' + MONO; spaced(ctx, en ? 'KEY POINTS' : '핵심 투자 포인트', PAD, y + 18, 2);
    y += 30;
    var footTop = H - 122;
    var PT = 24, LH = 34;
    for (var pi = 0; pi < 4; pi++) {
      var pk = ['trend', 'flow', 'value', 'indicators'][pi];
      var ph = (s.phrases[state.lang] || s.phrases.ko)[pk];
      ctx.font = '900 ' + PT + 'px ' + FONT; var tagW = ctx.measureText(ph.tag).width + 12;
      ctx.fillStyle = g.c; ctx.fillText(ph.tag, PAD, y + PT);
      ctx.fillStyle = '#E2E8F0'; ctx.font = '500 ' + PT + 'px ' + FONT;
      var lines2 = wrapLines(ctx, ph.text, innerW - tagW);
      var room = Math.floor((footTop - y) / LH);
      if (room < 1) break;
      if (lines2.length > 3) { lines2 = lines2.slice(0, 3); lines2[2] = lines2[2].slice(0, -1) + '…'; }
      if (lines2.length > room) lines2 = lines2.slice(0, room);
      for (var li2 = 0; li2 < lines2.length; li2++) ctx.fillText(lines2[li2], PAD + tagW, y + PT + li2 * LH);
      y += lines2.length * LH + 12;
      if (y > footTop - 10) break;
    }

    /* footer */
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(PAD, footTop + 2); ctx.lineTo(W - PAD, footTop + 2); ctx.stroke();
    ctx.fillStyle = '#94A3B8'; ctx.font = '500 18px ' + FONT;
    var disc = wrapLines(ctx, t('card_disclaimer'), innerW);
    disc.slice(0, 2).forEach(function (ln, i) { ctx.fillText(ln, PAD, footTop + 32 + i * 24); });
    ctx.font = '800 17px ' + MONO;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.fillText('STOCKTIER', PAD, H - 28);
    var wb = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#FACC15'; ctx.fillText('GLOBAL', PAD + wb + 8, H - 28);
    var wg = ctx.measureText('GLOBAL').width;
    ctx.fillStyle = '#64748B'; ctx.fillText(' · stocktierglobal.com', PAD + wb + wg + 8, H - 28);
    ctx.fillStyle = '#64748B'; ctx.textAlign = 'right'; ctx.fillText((en ? 'AS OF ' : '기준일 ') + s.base_date, W - PAD, H - 28);
    ctx.textAlign = 'left';
  }
  function exportPNG() {
    var d = state.detail; if (!d) return;
    var s = BY[d.mk][d.ticker]; if (!s) return;
    try {
      drawScorecard(s);
      var url = $('pngCanvas').toDataURL('image/png');
      var a = $('downloadLink');
      a.href = url;
      a.download = 'StocktierGlobal_' + s.ticker + '_' + s.base_date + '.png';
      a.click();
      toast(t('toast_saved'));
    } catch (e) { toast(t('err_network')); }
  }

  /* ================= events / init ================= */
  function renderAll() { renderHeader(); renderTabs(); renderChips(); renderMovers(); renderBoard(); renderRules(); }
  function bindStatic() {
    $('search').addEventListener('input', function (e) { state.q = e.target.value || ''; $('searchClear').classList.toggle('show', !!state.q); renderChips(); renderBoard(); });
    $('searchClear').addEventListener('click', function () { state.q = ''; $('search').value = ''; $('searchClear').classList.remove('show'); renderChips(); renderBoard(); $('search').focus(); });
    $('backBtn').addEventListener('click', function () { closeDetail(false); });
    $('saveBtn').addEventListener('click', exportPNG);
    $('detailLang').addEventListener('click', function () { setLang(state.lang === 'en' ? 'ko' : 'en'); });
    var fnEl = $('footNav');
    if (fnEl) fnEl.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('a[data-foot]') : null;
      if (!a) return;
      if (!isMiniHost()) return;
      e.preventDefault();
      var slug = a.getAttribute('data-foot');
      var key = 'nav_' + slug;
      openSiteInfo(slug, t(key));
    });
    $('basisBtn').addEventListener('click', function () {
      if (!state.detail) return;
      var s = BY[state.detail.mk][state.detail.ticker];
      $('basisTitle').textContent = s.model === 'etf4' ? t('basis_title4') : t('basis_title');
      $('basisBody').innerHTML = basisHTML(s);
      showModal('basisModal');
      $('basisModal').querySelector('.sheet').scrollTop = 0;
    });
    document.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('[data-close]') : null;
      if (btn) { hideModal(btn.getAttribute('data-close')); if (btn.getAttribute('data-close') === 'loginModal') comm.pending = null; return; }
      var mv = e.target.closest ? e.target.closest('.mchip, .mover, .tile') : null;
      if (mv) { openDetail(mv.getAttribute('data-mk'), mv.getAttribute('data-ticker'), false); return; }
      if (e.target.classList && e.target.classList.contains('modal')) {
        hideModal(e.target.id);
        if (e.target.id === 'loginModal') comm.pending = null;
      }
    });
    // login modal controls
    document.getElementById('providers').addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('.prov') : null; if (!b) return;
      loginState.provider = b.getAttribute('data-provider');
      var pv = document.querySelectorAll('#providers .prov');
      for (var i = 0; i < pv.length; i++) pv[i].setAttribute('aria-pressed', pv[i] === b ? 'true' : 'false');
      updateLoginBtn();
    });
    ['loginNick', 'chkAge', 'chkPrivacy', 'chkTerms'].forEach(function (id) {
      $(id).addEventListener('input', updateLoginBtn);
      $(id).addEventListener('change', updateLoginBtn);
    });
    $('loginSubmit').addEventListener('click', function () {
      if ($('loginSubmit').disabled) return;
      var nick = $('loginNick').value.trim();
      if (!loginState.provider) { $('loginErr').textContent = t('login_err_provider'); return; }
      if (nick.length < 1 || nick.length > 20) { $('loginErr').textContent = t('login_err_nick'); return; }
      if (!($('chkAge').checked && $('chkPrivacy').checked && $('chkTerms').checked)) { $('loginErr').textContent = t('login_err_consent'); return; }
      $('loginErr').textContent = '';
      $('loginSubmit').disabled = true;
      submitAuth(loginState.provider, nick).then(function (u) {
        hideModal('loginModal');
        toast(t('toast_login', { nick: u.nickname }));
        if (comm.data) comm.data.user = user;
        renderCommunity();
        runPending();
      }).catch(function (e) {
        $('loginErr').textContent = (e && e.message && e.message !== 'auth_failed') ? e.message : t('login_err');
        updateLoginBtn();
      });
    });
    window.addEventListener('popstate', function () {
      var h = parseHash();
      if (h) { if (!state.detail || state.detail.mk !== h.mk || state.detail.ticker !== h.ticker) openDetail(h.mk, h.ticker, true); }
      else if (state.detail) closeDetail(true);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (!$('infoModal').hidden) { hideModal('infoModal'); return; }
      if (!$('loginModal').hidden) { hideModal('loginModal'); comm.pending = null; return; }
      if (!$('basisModal').hidden) { hideModal('basisModal'); return; }
      if (state.detail) closeDetail(false);
    });
    bindCommunityEvents();
  }
  function init() {
    bindStatic();
    var q = parseQuery();
    if (q) {
      if (q.lang) { state.lang = q.lang; store.sset('stg_lang', q.lang); }
      if (q.mk) { state.country = q.mk; state.group = 'ALL'; state.q = ''; store.sset('stg_country', q.mk); if (q.lang && q.mk === 'US') state.lang = q.lang; }
      renderAll();
      initStats();
      if (q.mk && q.ticker) openDetail(q.mk, q.ticker, true);
      return;
    }
    renderAll();
    initStats();
    var h = parseHash();
    if (h) openDetail(h.mk, h.ticker, true);
  }
  init();
})();
