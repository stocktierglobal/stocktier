(function () {
  'use strict';

  var G = null;
  try { G = JSON.parse(document.getElementById('st-data').textContent); } catch (e) { G = null; }
  if (!G || !G.markets) {
    document.body.innerHTML = '<p style="padding:24px;font-family:sans-serif">데이터를 불러오지 못했어요. 페이지를 새로고침해 주세요.</p>';
    return;
  }
  var META = G.meta, MKTS = G.markets || {};
  var ORDER = (META.market_order && META.market_order.length) ? META.market_order : Object.keys(MKTS);
  /* 웹 빌드(lazy): 초기 시장(US)만 인라인 + meta 전체, 나머지 시장은 전환 시 data/{market}_latest.json 지연 로드.
     미니앱 빌드(lazy 없음): 전체 시장 인라인 유지 — 오프라인에서 fetch 없이 동작. */
  var LAZY = !!G.lazy;
  var DATA_BASE = G.data_base || 'data/';
  var BY = {};
  function indexMarket(k) {
    BY[k] = {};
    ((MKTS[k] && MKTS[k].stocks) || []).forEach(function (s) { BY[k][s.ticker] = s; });
  }
  function marketLoaded(k) { return !!(MKTS[k] && Object.prototype.toString.call(MKTS[k].stocks) === '[object Array]'); }
  ORDER.forEach(function (k) { if (marketLoaded(k)) indexMarket(k); });
  var marketPromises = {};
  function ensureMarket(k) {
    if (marketLoaded(k)) return Promise.resolve(true);
    if (!LAZY) return Promise.resolve(false);
    if (marketPromises[k]) return marketPromises[k];
    marketPromises[k] = fetchT(DATA_BASE + String(k).toLowerCase() + '_latest.json', { cache: 'no-cache' }, 15000).then(function (x) {
      var d = x && x.body;
      if (!(x && x.status === 200 && d && Object.prototype.toString.call(d.stocks) === '[object Array]')) throw new Error('market_load_failed');
      MKTS[k] = { indices: d.indices || [], stocks: d.stocks, tier_movers: d.tier_movers || [] };
      indexMarket(k);
      return true;
    }).catch(function (e) { delete marketPromises[k]; throw e; });
    return marketPromises[k];
  }

  /* ================= storage ================= */
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
    getJSON: function (k, d) { var v = this.get(k); if (v == null) return d; try { return JSON.parse(v); } catch (e) { return d; } },
    setJSON: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    sget: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    sset: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  };

  /* ================= theme (shared localStorage stg_theme with the ETF site) ================= */
  var THEME_KEY = 'stg_theme';
  function curTheme() { return document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark'; }
  function syncThemeUi() {
    var t0 = curTheme();
    var ico = t0 === 'dark' ? '☀️' : '🌙';
    var lab = state && state.lang === 'ko' ? (t0 === 'dark' ? '라이트 테마로 전환' : '다크 테마로 전환') : (t0 === 'dark' ? 'Switch to light theme' : 'Switch to dark theme');
    var bs = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < bs.length; i++) {
      bs[i].innerHTML = '<span class="tt-ico" aria-hidden="true">' + ico + '</span>';
      bs[i].setAttribute('aria-label', lab); bs[i].setAttribute('title', lab);
    }
    try { var mc = document.querySelector('meta[name="theme-color"]'); if (mc) mc.setAttribute('content', t0 === 'light' ? '#F5F2EB' : '#090A0D'); } catch (e) {}
  }
  function applyTheme(th, persist) {
    th = th === 'light' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', th);
    if (persist) store.set(THEME_KEY, th);
    syncThemeUi();
    try { window.dispatchEvent(new CustomEvent('stg-theme', { detail: th })); } catch (e) {}
  }
  function toggleTheme() {
    var next = curTheme() === 'dark' ? 'light' : 'dark';
    applyTheme(next, true);
    try { if (typeof window.gtag === 'function') window.gtag('event', 'theme_toggle', { theme: next }); } catch (e) {}
  }

  /* ================= official circular logo for the PNG scorecard (/logo.png, vector fallback) ================= */
  var SC_LOGO = new Image();
  var SC_LOGO_OK = false;
  SC_LOGO.onload = function () { SC_LOGO_OK = true; };
  SC_LOGO.src = '/logo.png';
  function logoReady() { return SC_LOGO_OK && SC_LOGO.naturalWidth > 0; }
  function ensureLogo(cb) {
    if (logoReady() || SC_LOGO.complete) { cb(); return; }
    var done = false;
    function fin() { if (done) return; done = true; cb(); }
    try { SC_LOGO.addEventListener('load', fin); SC_LOGO.addEventListener('error', fin); } catch (e) {}
    setTimeout(fin, 1500);
  }
  function drawLogoMark(ctx, x, y, size) {
    if (logoReady()) {
      ctx.save();
      ctx.beginPath(); ctx.arc(x + size / 2, y + size / 2, size / 2, 0, Math.PI * 2); ctx.closePath(); ctx.clip();
      ctx.drawImage(SC_LOGO, x, y, size, size);
      ctx.restore();
      return true;
    }
    return false;
  }

  /* ================= today's new track-record entries (data/tr_new.json) ================= */
  var TR_NEW = null;
  function loadTrNew() {
    if (TR_NEW) return Promise.resolve(TR_NEW);
    return fetch('data/tr_new.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); })
      .then(function (j) { var ks = {}; ((j && j.keys) || []).forEach(function (k) { ks[k] = 1; }); TR_NEW = { date: (j && j.date) || '', n: (j && j.n) || 0, keys: ks }; return TR_NEW; })
      .catch(function () { TR_NEW = { n: 0, keys: {} }; return TR_NEW; });
  }
  function isTrNew(mk, tk) { return !!(TR_NEW && TR_NEW.keys && TR_NEW.keys[String(mk).toLowerCase() + ':' + tk]); }
  function renderTrShortcut() {
    var el = document.getElementById('trShortcut'); if (!el) return;
    if (!TR_NEW) { el.hidden = true; return; }
    var n = Number(TR_NEW.n || 0);
    el.hidden = false;
    el.innerHTML = '<span class="trs-dot" aria-hidden="true"></span><span class="trs-txt">' + esc(t('tr_short', { n: n })) + '</span><span class="trs-go">' + esc(t('tr_short_go')) + ' ›</span>';
  }

  /* ================= i18n ================= */
  var I18N = {
    ko: {
      tagline: '글로벌 정량 티어보드',
      tagline_note: '이 등급은 기업 가치가 아니라 오늘의 추세·수급 상태를 나타내는 정량 참고치입니다.',
      dist_label: '오늘의 등급 분포',
      tr_short: '오늘 전 시장 지지 참고대 관찰 {n}종목', tr_short_go: '검증 기록 보기', tr_new_badge: '오늘 검증 기록 신규 관찰', tr_badge: '추적중', delay_badge: '휴장·지연 {n}일', delay_tip: '최근 거래일({d})보다 {n}일 이전 기준일입니다 — 시장 휴장·데이터 지연', detail_fullpage: '전체 페이지 열기',
      all: '전체',
      search_ph: '종목명 또는 티커 검색',
      search_clear: '검색어 지우기',
      movers_title: '등급 변동', movers_sub: '전일 종가(T-1) 대비 등급이 바뀐 종목', movers_short: 'T-1 대비', movers_empty: '전일 대비 등급이 바뀐 종목이 없습니다.',
      movers_up: '상향', movers_down: '하향',
      result_all: '전체 {n}종목', result_shown: '{n}종목 표시', sort: '시가총액 높은 순',
      no_result: '검색 결과가 없어요. 종목명이나 티커를 확인해 주세요.',
      tier_S_desc: '추세·거래량 상위 · 매수 신호 아님',
      tier_A_desc: '주요 추세 유지 중',
      tier_B_desc: '방향 탐색 중',
      tier_C_desc: '주요 이평선 아래',
      tier_S_empty: '오늘은 S등급 종목이 없어요. S등급은 v8 95:5 통합 점수가 이 시장의 고정 경계(한국 77.33점 · 그 외 72.42점) 이상이어야 합니다. 상위 등급에서 후보를 확인해 보세요.',
      tier_empty: '조건에 맞는 {g}등급 종목이 없어요.',
      cnt_names: '종목', score_pts: '점', idx_trend_grade: '추세 등급',
      rules_title: '어떻게 계산했나',
      visitors_today: '오늘 방문자', visitors_total: '누적 방문자', visitors_local: '이 기기에서 집계', visitors_live: '실시간 집계',
      detail_back: '티어보드', detail_save: '스코어카드 PNG 저장', motion_btn: '모션 카드', loading_market: '시장 데이터를 불러오는 중…', toast_motion_saved: '모션 카드를 저장했어요', motion_unsupported: '이 브라우저는 동영상 저장을 지원하지 않아요', save_hint: '스코어카드 PNG 또는 7초 모션 카드 영상(1080×1350)으로 저장해 공유할 수 있어요',
      detail_share: 'X에 공유', detail_copy: '링크 복사', range_sep: '~', share_text: '{name}({ticker}) {grade}등급 {score}점 · 지지 {sup} · 저항 {res} · 이탈 {exit}', toast_copied: '링크를 복사했어요', x_follow: 'X에서 StockTier Global 팔로우', ext_tv: 'TradingView 차트', ext_yh: 'Yahoo Finance 시세', ext_aria: '외부 차트·시세 보기', detail_compare: '동종 비교 ⇄',
      lv_support: '지지 참고대', lv_resistance: '상단 저항 참고선', lv_exit: '하방 이탈 참고선',
      lv_avg: '평균 {v}', lv_note: '현재가 대비 거리 · 지지 참고대 평균 {avg} 대비 저항 {res}·이탈 {exit} · 기준가 대비 ±10% 참조 구간 ({basis}) · 지지 참고대 하단이 그보다 아래면 하방 이탈은 지지 참고대 하단 기준',
      rb_title: '참고 구간', rb_kicker: 'REFERENCE RANGE', rb_range: '하방 이탈 — 상단 저항', rb_exit: '하방 이탈', rb_support: '지지 참고대', rb_now: '현재가', rb_resistance: '상단 저항', rb_base: '기준',
      rb_aria: '참고 구간: 하방 이탈 {exit} · 지지 참고대 {sup} 평균 {avg} · 현재가 {now} · 상단 저항 {res}',
      sec_axes5: 'TrendFlow 6대 지표 점수', sec_axes4: 'TrendFlow 6대 지표 점수', sec_points: '핵심 투자 포인트',
      sec_unified: '5대 통합 점수',
      u_trend: '장기 추세 위치', u_trend_sub: '200일선 · 250일 위치 · 50>200',
      u_flow: '거래량·대금 흐름', u_flow_sub: '5/20일 거래량 · 거래대금 추세 · 당일 거래량',
      u_rs: '상대강도 (지수 대비)', u_rs_sub: '지수 대비 {v} · 10일 {a} · 20일 {b}',
      u_mom: '모멘텀 (RSI·추세)', u_mom_sub: 'RSI(14) {rsi} · 20일 수익률 {r}',
      u_val: '밸류에이션 (가치)', u_val_sub: '업종 평균 대비 {rel}배 · PER {per} · PBR {pbr}',
      u_val_etf_sub: 'ETF — PER/PBR 미적용 (중립 50)', u_na: '—',
      card_prev: '전일', card_new: '신규 상장 · {n}거래일', card_lev: '레버리지 3X', card_inv: '인버스 3X',
      tier_word: 'TIER', as_of: '기준일',
      verdict_title: 'v8 TrendFlow 95:5 통합 판정', verdict_title4: 'v8 TrendFlow 95:5 통합 판정',
      basis_btn: '5대 통합 판정 · 산출 근거 보기', basis_btn4: '5대 통합 판정 · 산출 근거 보기',
      basis_title: '5대 통합 판정 · 산출 근거 지표', basis_title4: '5대 통합 판정 · 산출 근거 지표',
      basis_weights: '가중치 (95:5) — TrendFlow 6피처 95% (장기 추세 위치 47.5% · 거래량·대금 흐름 47.5%) + 보조 3축 5% (상대강도 1.67% · 모멘텀 1.67% · 밸류에이션 1.66%)',
      basis_judge: '5대 통합 지표별 판정', basis_metrics: '산출 근거 지표', basis_notes: '적용된 보정', basis_notices: '주의·안내',
      m_price: '현재가', m_mcap: '시가총액', m_tval: '거래대금(당일)', m_sector: '업종·섹터', m_peer_per: '비교 평균 PER', m_peer_pbr: '비교 평균 PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '거래량 비율', m_vol_sub: '20일 평균 대비', m_highvol: '고변동성(≥6%)', m_dailyvol: '일간 변동성',
      m_ma5: '5일선', m_ma20: '20일선', m_ma60: '60일선', m_ma120: '120일선', m_na: '미산출(상장 초기)',
      m_bb: '볼린저(20,2)', m_bb_mid: '중심', m_high60: '60일 고점', m_high60_sub: '고점 대비 {v}', m_low20: '20일 최저', m_high20: '20일 고점',
      m_valuation: 'PER / PBR', m_div: '배당수익률', m_flow: '수급 (5거래일)', m_flow_us: '거래대금 추세', m_flow_vol: '거래대금 비율',
      m_rs: '지수 대비 수익률', m_rs_20: '{b} 대비 20일', m_rr: '±10% 참조 구간', m_rr_sub: '기준가(종가) 대비 연구 기준 상단·하단',
      m_res_basis: '저항 기준', m_sup_basis: '지지 기준', m_hist: '상장 이후 거래일', m_prev: '전일(T-1) 점수·등급',
      m_dist: '현재가 대비 거리', m_dist_sub: '지지평균 대비 · 저항 {res} · 이탈 {exit}', m_rr_close: '현재가 기준 저항 {res} · 이탈 {exit}', lv_res_short: '저항', lv_exit_short: '이탈',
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
      login_title: '간편로그인', login_lead: 'X · Google(또는 카카오·네이버)을 고르고 닉네임만 입력하면 바로 참여할 수 있어요.',
      login_nick: '닉네임', login_nick_ph: '닉네임 (1~20자)',
      prov_x: 'X (트위터)', prov_google: '구글', prov_kakao: '카카오', prov_naver: '네이버', prov_apple: 'Apple',
      cons_all: '만 14세 이상이며 <b>개인정보 수집·이용</b>과 <b>이용약관</b>에 모두 동의합니다 <b>(필수)</b>',
      cons_privacy_detail: '수집 항목: 닉네임, 간편로그인 제공자, 투표·댓글 참여 기록 · 수집 목적: 커뮤니티 투표·댓글 기능 제공 및 부정 참여 방지 · 보유 기간: 서비스 운영 기간 내(탈퇴 요청 시 즉시 파기) · 동의를 거부할 수 있으며, 거부 시 투표·댓글 참여가 제한됩니다.',
      cons_terms_detail: '커뮤니티에서는 매매 추천·투자 자문·시세 조종·욕설·광고성 글을 금지합니다. 작성된 댓글은 서비스 운영 목적으로 열람·보관될 수 있고, 위반 시 사전 통지 없이 삭제될 수 있습니다. 투표와 댓글은 개인의 의견이며 투자 판단의 근거가 될 수 없습니다.',
      login_submit: '동의하고 시작하기',
      login_note: '간편로그인은 StockTier Global 커뮤니티 계정입니다. 닉네임과 참여 기록은 서버(Cloudflare D1)에 저장되어 모든 방문자에게 표시됩니다. 실제 X·구글·카카오·네이버 계정의 비밀번호를 요청하거나 계정에 로그인하지 않습니다.',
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
      prov_label_kakao: '카카오', prov_label_naver: '네이버', prov_label_google: '구글', prov_label_x: 'X (트위터)', prov_label_apple: 'Apple',
      card_disclaimer: '본 카드는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.',
      foot_extra: '등급 변동은 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산한 결과입니다.',
      foot_nav_title: 'STOCKTIER 안내',
      nav_board: '티어보드', nav_etf: 'ETF 티어', nav_track_record: '검증 기록', nav_guides: '가이드', nav_methodology: '산출 방법론', nav_glossary: '지표 용어사전', nav_about: '소개', nav_contact: '문의', nav_privacy: '개인정보처리방침', nav_terms: '이용약관', nav_disclaimer: '투자 유의·면책',
      nav_more: '더보기', nav_charttier: '🎮 ChartTier', nav_compare: '비교', nav_vs: '주식 vs 주식', nav_pulse: '📡 시황', movers_show_all: '전체 {n}개 변동 보기 ▾', movers_show_less: '변동 접기 ▴', seo_index_title: '전체 종목 색인 보기',
      info_lead: '{name} 페이지는 StockTier Global 웹사이트(stocktierglobal.com)에서 확인하실 수 있어요. 티어보드 앱에서는 요약만 제공합니다.',
      info_open: '{name} 웹사이트에서 열기',
      info_note: '새 창으로 웹사이트의 같은 페이지가 열립니다. 지금 보던 앱 화면은 그대로 유지됩니다.',
      close_word: '종가', exch_time: '거래소 시간대: ', boll_word: '볼린저', verdict_word: '판정: ', peer_word: '업종', vs_peer_word: '대비', div_yield_word: '배당수익률', industry_word: '업종', rsi_ob: '과열 경계', rsi_os: '과매도', rsi_neutral: '중립권', sessions_word: '거래일', flow_both_days: '동반', flow_single_days: '단독', flow_foreign_streak: '외국인 연속 순매수 ', png_prev_close: '전일 종가 ', png_unified: '5대 통합 점수', png_points: '핵심 투자 포인트',
      x_country: '국가·시장', x_lang: '언어', x_indices: '시장 지수', x_grade_filter: '티어 필터', x_rules: '산정 기준', x_foot_nav: '사이트 안내', x_detail: '종목 상세', x_back: '티어보드로 돌아가기', x_card: '퀀트 스코어카드', x_basis: '산출 근거', x_providers: '로그인 제공자', x_close: '닫기'
    },
    en: {
      tagline: 'Global quantitative tier board',
      tagline_note: 'These tiers reflect today’s trend and volume & flow setup, not company value — a quantitative reference.',
      dist_label: 'Today’s tier mix',
      tr_short: "Today's Support Zone entries · all markets: {n}", tr_short_go: 'View Track Record', tr_new_badge: "New in today's track record", tr_badge: 'TRACKING', delay_badge: 'Holiday · {n}d behind', delay_tip: 'As of an earlier close than the latest session ({d}) — market holiday or delayed data', detail_fullpage: 'Open full page',
      all: 'All',
      search_ph: 'Search name or ticker',
      search_clear: 'Clear search',
      movers_title: 'Tier Movers', movers_sub: 'Grade changes vs previous close (T-1)', movers_short: 'vs T-1', movers_empty: 'No grade changes vs the previous session.',
      movers_up: 'Upgrades', movers_down: 'Downgrades',
      result_all: 'All {n} instruments', result_shown: 'Showing {n}', sort: 'Sorted by market cap',
      no_result: 'No matches. Check the name or ticker.',
      tier_S_desc: 'Trend & volume leaders · not a buy signal',
      tier_A_desc: 'Holding key trend lines',
      tier_B_desc: 'Sideways or shifting',
      tier_C_desc: 'Below key averages',
      tier_S_empty: 'No S-tier names today. S requires a v8 95:5 unified score at or above this market\'s fixed floor (Korea 77.33, other markets 72.42). Check the top tiers below.',
      tier_empty: 'No {g}-tier instruments match the filter.',
      cnt_names: 'names', score_pts: 'pts', idx_trend_grade: 'Trend grade',
      rules_title: 'How it is calculated',
      visitors_today: 'Visitors today', visitors_total: 'Total visitors', visitors_local: 'counted on this device', visitors_live: 'live count',
      detail_back: 'Tier board', detail_save: 'Save scorecard PNG', motion_btn: 'Motion card', loading_market: 'Loading market data…', toast_motion_saved: 'Motion card saved', motion_unsupported: 'This browser cannot record video.', save_hint: 'Download the scorecard PNG or a 7-second motion card video (1080×1350)',
      detail_share: 'Share on X', detail_copy: 'Copy link', range_sep: '–', share_text: '{name} ({ticker}) · {grade} tier, {score} pts · Support {sup} · Resistance {res} · Downside ref {exit}', toast_copied: 'Link copied', x_follow: 'Follow StockTier Global on X', ext_tv: 'TradingView chart', ext_yh: 'Yahoo Finance quote', ext_aria: 'Open external chart & quote', detail_compare: 'Compare with peer ⇄',
      lv_support: 'Support zone', lv_resistance: 'Resistance line', lv_exit: 'Downside reference line',
      lv_avg: 'Avg {v}', lv_note: 'Distance vs current price · vs support average {avg}: resistance {res}, downside ref {exit} · ±10% reference band from close ({basis}) · if the support zone sits below the downside reference line, the downside reference is measured from the support-zone low',
      rb_title: 'Reference range', rb_kicker: 'PRICE LEVELS', rb_range: 'Downside ref — Resistance', rb_exit: 'Downside ref', rb_support: 'Support', rb_now: 'Now', rb_resistance: 'Resistance', rb_base: 'Base',
      rb_aria: 'Reference range: downside ref {exit} · support {sup}, avg {avg} · now {now} · resistance {res}',
      sec_axes5: '6 TRENDFLOW FEATURE SCORES', sec_axes4: '6 TRENDFLOW FEATURE SCORES', sec_points: 'KEY POINTS',
      sec_unified: '5 UNIFIED SCORES',
      u_trend: 'Long-term trend position', u_trend_sub: '200D MA · 250D range position · 50>200',
      u_flow: 'Volume & value flow', u_flow_sub: '5d/20d volume · turnover trend · today\'s volume',
      u_rs: 'Relative strength (vs index)', u_rs_sub: '{v} vs index · 10d {a} · 20d {b}',
      u_mom: 'Momentum (RSI · trend)', u_mom_sub: 'RSI(14) {rsi} · 20-day return {r}',
      u_val: 'Valuation (value)', u_val_sub: '{rel}x vs industry avg · P/E {per} · P/B {pbr}',
      u_val_etf_sub: 'ETF — P/E / P/B not applied (neutral 50)', u_na: '—',
      card_prev: 'Prev', card_new: 'NEW LISTING · {n}D', card_lev: 'LEVERAGED 3X', card_inv: 'INVERSE 3X',
      tier_word: 'TIER', as_of: 'As of',
      verdict_title: 'v8 TrendFlow 95:5 Unified Verdict', verdict_title4: 'v8 TrendFlow 95:5 Unified Verdict',
      basis_btn: 'View 5 unified scores & calculation metrics', basis_btn4: 'View 5 unified scores & calculation metrics',
      basis_title: '5 Unified Verdict & Calculation Metrics', basis_title4: '5 Unified Verdict & Calculation Metrics',
      basis_weights: 'Weights (95:5) — TrendFlow 6 features 95% (Long-term trend position 47.5% · Volume & value flow 47.5%) + 3 auxiliary axes 5% (Relative strength 1.67% · Momentum 1.67% · Valuation 1.66%)',
      basis_judge: '5 unified score verdicts', basis_metrics: 'Calculation metrics', basis_notes: 'Adjustments applied', basis_notices: 'Notices',
      m_price: 'Price', m_mcap: 'Market cap', m_tval: 'Turnover (today)', m_sector: 'Sector', m_peer_per: 'Peer average P/E', m_peer_pbr: 'Peer average P/B',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: 'Volume ratio', m_vol_sub: 'vs 20-day average', m_highvol: 'high volatility (≥6%)', m_dailyvol: 'daily volatility',
      m_ma5: '5-day MA', m_ma20: '20-day MA', m_ma60: '60-day MA', m_ma120: '120-day MA', m_na: 'Not available (new listing)',
      m_bb: 'Bollinger (20,2)', m_bb_mid: 'mid', m_high60: '60-day high', m_high60_sub: '{v} vs high', m_low20: '20-day low', m_high20: '20-day high',
      m_valuation: 'P/E / P/B', m_div: 'Dividend yield', m_flow: 'Investor flow (5 sessions)', m_flow_us: 'Turnover trend', m_flow_vol: 'Turnover ratio',
      m_rs: 'Excess return vs index', m_rs_20: '20-day vs {b}', m_rr: '±10% reference band', m_rr_sub: 'study upper & lower bound vs close',
      m_res_basis: 'Resistance basis', m_sup_basis: 'Support basis', m_hist: 'Trading days since listing', m_prev: 'Previous (T-1) score / tier',
      m_dist: 'Distance vs current price', m_dist_sub: 'vs support average · resistance {res} · downside ref {exit}', m_rr_close: 'from close: resistance {res} · downside ref {exit}', lv_res_short: 'Resistance', lv_exit_short: 'Downside',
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
      login_title: 'Quick sign-in', login_lead: 'Pick X or Google (or Apple), enter a nickname — that is all it takes to join.',
      login_nick: 'Nickname', login_nick_ph: 'Nickname (1–20 chars)',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver', prov_apple: 'Apple',
      cons_all: 'I am 14 or older and agree to the <b>Privacy Policy</b> and <b>Terms of Service</b> <b>(required)</b>',
      cons_privacy_detail: 'Collected: nickname, sign-in provider, vote/comment activity · Purpose: community voting and comments, abuse prevention · Retention: while the service operates (deleted on request) · You may refuse, but voting and comments will be unavailable.',
      cons_terms_detail: 'The community prohibits trading recommendations, investment advice, market manipulation, abuse and spam. Comments may be stored for moderation and removed without notice for violations. Votes and comments are personal opinions, not investment advice.',
      login_submit: 'Agree and continue',
      login_note: 'Quick sign-in creates a StockTier Global community account: your nickname and activity are stored on the server (Cloudflare D1) and shown to all visitors. It never asks for, or signs in with, real X, Google or Apple credentials.',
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
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X', prov_label_apple: 'Apple',
      card_disclaimer: 'Quantitative reference from public market data, not investment advice or a recommendation. Final decisions rest with the investor.',
      foot_extra: 'Tier Movers compares the latest close (T) with the previous session (T-1) using the same engine.',
      foot_nav_title: 'STOCKTIER GUIDES',
      nav_board: 'Tier Board', nav_etf: 'ETF Tiers', nav_track_record: 'Track Record', nav_guides: 'Guides', nav_methodology: 'Methodology', nav_glossary: 'Glossary', nav_about: 'About', nav_contact: 'Contact', nav_privacy: 'Privacy', nav_terms: 'Terms', nav_disclaimer: 'Disclaimer',
      nav_more: 'More', nav_charttier: '🎮 ChartTier', nav_compare: 'Compare', nav_vs: 'Stock vs Stock', nav_pulse: '📡 Market', movers_show_all: 'Show all {n} movers ▾', movers_show_less: 'Show fewer ▴', seo_index_title: 'Browse all stocks (index)',
      info_lead: 'The {name} page is available on the StockTier Global website (stocktierglobal.com). The tier-board app shows only the summary.',
      info_open: 'Open {name} on the website',
      info_note: 'Opens the same page of the website in a new window. Your current app screen stays as it is.',
      close_word: 'close', exch_time: 'Exchange time: ', boll_word: 'Bollinger', verdict_word: 'Verdict: ', peer_word: 'peer', vs_peer_word: 'vs', div_yield_word: 'Dividend yield', industry_word: 'industry', rsi_ob: 'overbought watch', rsi_os: 'oversold', rsi_neutral: 'neutral zone', sessions_word: 'sessions', flow_both_days: 'both', flow_single_days: 'single', flow_foreign_streak: 'foreign streak ', png_prev_close: 'Prev close ', png_unified: '5 UNIFIED SCORES', png_points: 'KEY POINTS',
      x_country: 'Country / Market', x_lang: 'Language', x_indices: 'Market indices', x_grade_filter: 'Tier filter', x_rules: 'Scoring rules', x_foot_nav: 'Site guides', x_detail: 'Stock detail', x_back: 'Back to tier board', x_card: 'Quant scorecard', x_basis: 'Calculation basis', x_providers: 'Sign-in provider', x_close: 'Close'
    },
    ja: {
      tagline: 'グローバル定量ティアボード',
      tagline_note: 'この評価は企業価値ではなく、本日のトレンド・需給の状態を示す定量的な参考値です。',
      dist_label: '本日の評価分布',
      tr_short: '本日 全市場サポートゾーン新規 {n}銘柄', tr_short_go: '実績を見る', tr_new_badge: '本日の実績に新規登場', tr_badge: '追跡中', delay_badge: '休場・遅延 {n}日', delay_tip: '直近の取引日（{d}）より {n}日古い基準日です — 休場・データ遅延', detail_fullpage: 'フルページを開く',
      all: 'すべて',
      search_ph: '銘柄名またはティッカーで検索',
      search_clear: '検索語をクリア',
      movers_title: '格付変動', movers_sub: '前日終値(T-1)比で格付が変わった銘柄', movers_short: 'T-1比', movers_empty: '前日比で格付が変わった銘柄はありません。',
      movers_up: '格上げ', movers_down: '格下げ',
      result_all: '全{n}銘柄', result_shown: '{n}銘柄を表示', sort: '時価総額順',
      no_result: '検索結果がありません。銘柄名またはティッカーを確認してください。',
      tier_S_desc: 'トレンド・出来高上位 · 買いサインではない',
      tier_A_desc: '主要トレンドラインを維持中',
      tier_B_desc: '横ばい・方向転換中',
      tier_C_desc: '主要移動平均線の下',
      tier_S_empty: '本日はS評価の銘柄がありません。S評価は v8 95:5 統合スコアが市場別の固定境界（韓国 77.33・その他 72.42）以上である必要があります。上位の評価から候補を確認してください。',
      tier_empty: '条件に合う{g}評価の銘柄がありません。',
      cnt_names: '銘柄', score_pts: '点', idx_trend_grade: 'トレンド評価',
      rules_title: '算出方法',
      visitors_today: '本日の訪問者', visitors_total: '累計訪問者', visitors_local: 'この端末で集計', visitors_live: 'リアルタイム集計',
      detail_back: 'ティアボード', detail_save: 'スコアカードPNG保存', motion_btn: 'モーションカード', loading_market: '市場データを読み込み中…', toast_motion_saved: 'モーションカードを保存しました', motion_unsupported: 'このブラウザは動画保存に対応していません。', save_hint: 'スコアカードPNGまたは7秒モーションカード動画（1080×1350）として保存して共有できます',
      detail_share: 'Xでシェア', detail_copy: 'リンクをコピー', range_sep: '〜', share_text: '{name}（{ticker}）{grade}評価 {score}点 · サポート {sup} · レジスタンス {res} · 下値参考 {exit}', toast_copied: 'リンクをコピーしました', x_follow: 'XでStockTier Globalをフォロー', ext_tv: 'TradingView チャート', ext_yh: 'Yahoo Finance 相場', ext_aria: '外部チャート・相場を見る', detail_compare: '同種銘柄と比較 ⇄',
      lv_support: 'サポート参考帯', lv_resistance: '上値抵抗参考線', lv_exit: '下値参考線',
      lv_avg: '平均 {v}', lv_note: '現在値比の距離 · サポート参考帯平均 {avg} 比：レジスタンス {res}・下値参考 {exit} · 終値比 ±10% 参考レンジ（{basis}） · サポート参考帯が下値参考線より下にある場合、下値参考はサポート参考帯の下限基準',
      rb_title: '参考レンジ', rb_kicker: 'PRICE LEVELS', rb_range: '下値参考 — 上値抵抗', rb_exit: '下値参考', rb_support: 'サポート参考帯', rb_now: '現在値', rb_resistance: '上値抵抗', rb_base: '基準',
      rb_aria: '参考レンジ：下値参考 {exit}・サポート参考帯 {sup} 平均 {avg}・現在値 {now}・上値抵抗 {res}',
      sec_axes5: 'TrendFlow 6ファクタースコア', sec_axes4: 'TrendFlow 6ファクタースコア', sec_points: '主要ポイント',
      sec_unified: '5大統合スコア',
      u_trend: '長期トレンド位置', u_trend_sub: '200日線・250日位置・50>200',
      u_flow: '出来高・売買代金の流れ', u_flow_sub: '5/20日出来高・売買代金トレンド・当日出来高',
      u_rs: '相対強度（指数比）', u_rs_sub: '指数比 {v} · 10日 {a} · 20日 {b}',
      u_mom: 'モメンタム（RSI・トレンド）', u_mom_sub: 'RSI(14) {rsi} · 20日リターン {r}',
      u_val: 'バリュエーション（割安度）', u_val_sub: '業種平均比 {rel}倍 · PER {per} · PBR {pbr}',
      u_val_etf_sub: 'ETF — PER/PBR 非適用（中立 50）', u_na: '—',
      card_prev: '前日', card_new: '新規上場 · {n}営業日', card_lev: 'レバレッジ 3X', card_inv: 'インバース 3X',
      tier_word: 'TIER', as_of: '基準日',
      verdict_title: 'v8 TrendFlow 95:5 統合判定', verdict_title4: 'v8 TrendFlow 95:5 統合判定',
      basis_btn: '5大統合判定・算出根拠を見る', basis_btn4: '5大統合判定・算出根拠を見る',
      basis_title: '5大統合判定・算出根拠指標', basis_title4: '5大統合判定・算出根拠指標',
      basis_weights: '加重（95:5）— TrendFlow 6ファクター 95%（長期トレンド位置 47.5%・出来高・売買代金の流れ 47.5%）+ 補助3軸 5%（相対強度 1.67%・モメンタム 1.67%・バリュエーション 1.66%）',
      basis_judge: '5大統合指標別の判定', basis_metrics: '算出根拠指標', basis_notes: '適用された補正', basis_notices: '注意・ご案内',
      m_price: '現在値', m_mcap: '時価総額', m_tval: '売買代金（当日）', m_sector: '業種・セクター', m_peer_per: '比較平均PER', m_peer_pbr: '比較平均PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '出来高比率', m_vol_sub: '20日平均比', m_highvol: '高ボラティリティ（≥6%）', m_dailyvol: '日次ボラティリティ',
      m_ma5: '5日線', m_ma20: '20日線', m_ma60: '60日線', m_ma120: '120日線', m_na: '未算出（上場初期）',
      m_bb: 'ボリンジャー(20,2)', m_bb_mid: '中心', m_high60: '60日高値', m_high60_sub: '高値比 {v}', m_low20: '20日最安値', m_high20: '20日高値',
      m_valuation: 'PER / PBR', m_div: '配当利回り', m_flow: '需給（5営業日）', m_flow_us: '売買代金トレンド', m_flow_vol: '売買代金比率',
      m_rs: '指数比リターン', m_rs_20: '{b} 比 20日', m_rr: '±10% 参考レンジ', m_rr_sub: '終値比 研究基準上限・下限',
      m_res_basis: 'レジスタンス基準', m_sup_basis: 'サポート基準', m_hist: '上場後の営業日数', m_prev: '前日(T-1)スコア・評価',
      m_dist: '現在値比の距離', m_dist_sub: 'サポート平均比 · レジスタンス {res}・下値参考 {exit}', m_rr_close: '現在値基準 レジスタンス {res}・下値参考 {exit}', lv_res_short: 'レジスタンス', lv_exit_short: '下値参考',
      hist_new: '新規上場 — 60・120日線など一部の長期指標が制限', hist_ok: '正常算出',
      val_loss: '赤字・未算出',
      community_title: 'コミュニティの意見',
      vote_q: 'この銘柄の{tier}評価に同意しますか？',
      vote_agree: '同意', vote_disagree: '不同意', vote_total: '{n}人参加', vote_mine: '自分の選択：{v}', vote_none: 'まだ投票はありません',
      vote_login_hint: '投票・コメントは簡単ログイン後に参加できます',
      cmt_title: 'コメント', cmt_ph: 'この銘柄への意見を書いてください（最大500文字）', cmt_submit: 'コメント投稿',
      cmt_empty: 'まだコメントはありません。最初の意見を書いてみましょう。', cmt_login_btn: '簡単ログインして参加する',
      cmt_loading: '読み込み中…',
      cmt_edit: '編集', cmt_delete: '削除', cmt_save: '保存', cmt_cancel: 'キャンセル', cmt_confirm: '確認',
      cmt_delete_q: 'このコメントを削除しますか？', cmt_edited: '（編集済み）', cmt_edit_ph: 'コメント編集（最大500文字）',
      login_title: '簡単ログイン', login_lead: 'X・Google（またはApple）を選び、ニックネームを入力するだけですぐ参加できます。',
      login_nick: 'ニックネーム', login_nick_ph: 'ニックネーム（1〜20文字）',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver', prov_apple: 'Apple',
      cons_all: '14歳以上で、<b>個人情報の収集・利用</b>および<b>利用規約</b>に同意します <b>（必須）</b>',
      cons_privacy_detail: '収集項目：ニックネーム、簡単ログイン提供元、投票・コメント参加記録 · 収集目的：コミュニティの投票・コメント機能の提供、不正参加の防止 · 保有期間：サービス運営期間内（退会申請時は即時破棄） · 同意を拒否できますが、拒否すると投票・コメントへの参加が制限されます。',
      cons_terms_detail: 'コミュニティでは売買推奨・投資助言・相場操縦・暴言・広告目的の投稿を禁止します。書かれたコメントはサービス運営目的で閲覧・保管されることがあり、違反時は事前の通知なく削除されることがあります。投票とコメントは個人の意見であり、投資判断の根拠にはなりません。',
      login_submit: '同意して始める',
      login_note: '簡単ログインはStockTier Globalのコミュニティアカウントです。ニックネームと参加記録はサーバー（Cloudflare D1）に保存され、すべての訪問者に表示されます。実際のX・Google・Appleアカウントのパスワードを求めたり、それらのアカウントでログインしたりすることはありません。',
      login_err: 'ログインに失敗しました。しばらくしてからもう一度お試しください。',
      login_err_nick: 'ニックネームを1〜20文字で入力してください。',
      login_err_provider: 'ログイン提供元を選択してください。',
      login_err_consent: '必須の同意項目をすべて確認してください。',
      user_chip: '{nick}さん 参加中',
      err_network: 'ネットワークエラーが発生しました。しばらくしてからもう一度お試しください。',
      err_empty_comment: 'コメント内容を入力してください。',
      err_long_comment: 'コメントは最大500文字まで入力できます。',
      toast_saved: 'スコアカード画像を保存しました',
      toast_voted: '投票が反映されました',
      toast_commented: 'コメントを投稿しました',
      toast_edited: 'コメントを編集しました', toast_deleted: 'コメントを削除しました',
      err_cmt_forbidden: 'ご本人のコメントのみ編集・削除できます。',
      err_cmt_missing: 'コメントが見つかりません。更新してもう一度お試しください。',
      toast_login: '{nick}さん、ようこそ',
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X', prov_label_apple: 'Apple',
      card_disclaimer: '本カードは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。',
      foot_extra: '格付変動(Tier Movers)は最新終値日(T)と前営業日(T-1)を同じエンジンで計算した結果です。',
      foot_nav_title: 'STOCKTIER 案内',
      nav_board: 'ティアボード', nav_etf: 'ETFティア', nav_track_record: '実績', nav_guides: 'ガイド', nav_methodology: '算出方法', nav_glossary: '指標用語集', nav_about: '紹介', nav_contact: 'お問い合わせ', nav_privacy: 'プライバシーポリシー', nav_terms: '利用規約', nav_disclaimer: '投資上の注意・免責',
      nav_more: 'その他', nav_charttier: '🎮 ChartTier', nav_compare: '比較', nav_vs: '株式 vs 株式', nav_pulse: '📡 市況', movers_show_all: '全{n}件の変動を見る ▾', movers_show_less: '変動を閉じる ▴', seo_index_title: '全銘柄インデックスを見る',
      info_lead: '{name} ページは StockTier Global ウェブサイト(stocktierglobal.com)でご覧いただけます。ティアボードアプリでは要約のみを提供します。',
      info_open: '{name} をウェブサイトで開く',
      info_note: '新しいウィンドウでウェブサイトの同じページが開きます。ご覧中のアプリ画面はそのまま保持されます。',
      close_word: '終値', exch_time: '取引所時間帯：', boll_word: 'ボリンジャー', verdict_word: '判定：', peer_word: '平均', vs_peer_word: '比', div_yield_word: '配当利回り', industry_word: '業種', rsi_ob: '過熱警戒', rsi_os: '売られ過ぎ', rsi_neutral: '中立圏', sessions_word: '営業日', flow_both_days: '同時', flow_single_days: '単独', flow_foreign_streak: '外国人連続純買い ', png_prev_close: '前日終値 ', png_unified: '5大統合スコア', png_points: '主要ポイント',
      x_country: '国・市場', x_lang: '言語', x_indices: '市場指数', x_grade_filter: '評価フィルター', x_rules: '算出基準', x_foot_nav: 'サイト案内', x_detail: '銘柄詳細', x_back: 'ティアボードに戻る', x_card: 'クオントスコアカード', x_basis: '算出根拠', x_providers: 'ログイン提供元', x_close: '閉じる'
    },
    zh: {
      tagline: '全球量化分级看板',
      tagline_note: '该等级反映的是今日的趋势与资金状态，而非企业价值，仅供量化参考。',
      dist_label: '今日等级分布',
      tr_short: '今日全市场支撑区新进 {n}只', tr_short_go: '查看战绩', tr_new_badge: '今日战绩新进', tr_badge: '追踪中', delay_badge: '休市 · 延迟 {n} 天', delay_tip: '基准日比最近交易日（{d}）早 {n} 天 — 市场休市或数据延迟', detail_fullpage: '打开完整页面',
      all: '全部',
      search_ph: '搜索名称或代码',
      search_clear: '清除搜索词',
      movers_title: '等级变动', movers_sub: '较前收盘(T-1)等级发生变化的标的', movers_short: '较T-1', movers_empty: '较前一交易日没有等级发生变化的标的。',
      movers_up: '上调', movers_down: '下调',
      result_all: '共{n}只标的', result_shown: '显示 {n} 只', sort: '按总市值排序',
      no_result: '没有搜索结果。请检查名称或代码。',
      tier_S_desc: '趋势与成交量领先 · 非买入信号',
      tier_A_desc: '守住关键趋势线',
      tier_B_desc: '横盘或转向中',
      tier_C_desc: '位于主要均线下方',
      tier_S_empty: '今日没有S级标的。S级需要 v8 95:5 综合评分达到该市场的固定门槛（韩国 77.33 · 其他 72.42）以上。请查看上位等级中的候选。',
      tier_empty: '没有符合筛选条件的{g}级标的。',
      cnt_names: '只', score_pts: '分', idx_trend_grade: '趋势等级',
      rules_title: '如何计算',
      visitors_today: '今日访客', visitors_total: '累计访客', visitors_local: '本设备统计', visitors_live: '实时统计',
      detail_back: '分级看板', detail_save: '保存评分卡PNG', motion_btn: '动态卡片', loading_market: '正在加载市场数据…', toast_motion_saved: '已保存动态卡片', motion_unsupported: '此浏览器不支持录制视频。', save_hint: '可将评分卡保存为图片或 7 秒动态卡片视频（1080×1350）并分享',
      detail_share: '分享到 X', detail_copy: '复制链接', range_sep: '~', share_text: '{name}（{ticker}）{grade}级 {score}分 · 支撑 {sup} · 阻力 {res} · 下行参考 {exit}', toast_copied: '已复制链接', x_follow: '在 X 关注 StockTier Global', ext_tv: 'TradingView 图表', ext_yh: 'Yahoo Finance 行情', ext_aria: '查看外部图表与行情', detail_compare: '同行对比 ⇄',
      lv_support: '支撑参考区', lv_resistance: '上方阻力参考线', lv_exit: '下行参考线',
      lv_avg: '均值 {v}', lv_note: '相对现价的距离 · 较支撑参考区均值 {avg}：阻力 {res}·下行参考 {exit} · 较收盘价 ±10% 参考区间（{basis}） · 若支撑参考区位于下行参考线下方，下行参考以支撑参考区下沿为基准',
      rb_title: '参考区间', rb_kicker: 'PRICE LEVELS', rb_range: '下行参考 — 上方阻力', rb_exit: '下行参考', rb_support: '支撑参考区', rb_now: '现价', rb_resistance: '上方阻力', rb_base: '基准',
      rb_aria: '参考区间：下行参考 {exit} · 支撑参考区 {sup} 均值 {avg} · 现价 {now} · 上方阻力 {res}',
      sec_axes5: 'TrendFlow 6因子评分', sec_axes4: 'TrendFlow 6因子评分', sec_points: '核心看点',
      sec_unified: '5 大综合评分',
      u_trend: '长期趋势位置', u_trend_sub: '200日均线 · 250日位置 · 50>200',
      u_flow: '成交量·成交额流向', u_flow_sub: '5/20日成交量 · 成交额趋势 · 当日成交量',
      u_rs: '相对强度（vs 指数）', u_rs_sub: '较指数 {v} · 10日 {a} · 20日 {b}',
      u_mom: '动量（RSI·趋势）', u_mom_sub: 'RSI(14) {rsi} · 20日涨幅 {r}',
      u_val: '估值（价值）', u_val_sub: '较行业均值 {rel}倍 · PER {per} · PBR {pbr}',
      u_val_etf_sub: 'ETF — 不适用 PER/PBR（中性 50）', u_na: '—',
      card_prev: '昨日', card_new: '新上市 · {n}个交易日', card_lev: '杠杆 3X', card_inv: '反向 3X',
      tier_word: 'TIER', as_of: '基准日',
      verdict_title: 'v8 TrendFlow 95:5 综合判定', verdict_title4: 'v8 TrendFlow 95:5 综合判定',
      basis_btn: '查看 5 大综合判定与计算依据', basis_btn4: '查看 5 大综合判定与计算依据',
      basis_title: '5 大综合判定与计算依据指标', basis_title4: '5 大综合判定与计算依据指标',
      basis_weights: '权重（95:5）— TrendFlow 6 因子 95%（长期趋势位置 47.5%·成交量·成交额流向 47.5%）+ 辅助三轴 5%（相对强度 1.67%·动量 1.67%·估值 1.66%）',
      basis_judge: '5 大综合指标判定', basis_metrics: '计算依据指标', basis_notes: '已适用的修正', basis_notices: '提示与注意',
      m_price: '现价', m_mcap: '总市值', m_tval: '成交额（当日）', m_sector: '行业·板块', m_peer_per: '对比平均PER', m_peer_pbr: '对比平均PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '成交量比率', m_vol_sub: '较20日均值', m_highvol: '高波动（≥6%）', m_dailyvol: '日波动',
      m_ma5: '5日均线', m_ma20: '20日均线', m_ma60: '60日均线', m_ma120: '120日均线', m_na: '未计算（上市初期）',
      m_bb: '布林带(20,2)', m_bb_mid: '中轨', m_high60: '60日高点', m_high60_sub: '较高点 {v}', m_low20: '20日最低', m_high20: '20日最高',
      m_valuation: 'PER / PBR', m_div: '股息率', m_flow: '资金流向（5个交易日）', m_flow_us: '成交额趋势', m_flow_vol: '成交额比率',
      m_rs: '相对指数超额收益', m_rs_20: '较 {b} 20日', m_rr: '±10% 参考区间', m_rr_sub: '较收盘价 研究基准上·下限',
      m_res_basis: '阻力基准', m_sup_basis: '支撑基准', m_hist: '上市以来交易日', m_prev: '昨日(T-1)分数·等级',
      m_dist: '相对现价的距离', m_dist_sub: '较支撑均值 · 阻力 {res}·下行参考 {exit}', m_rr_close: '按现价 阻力 {res}·下行参考 {exit}', lv_res_short: '阻力', lv_exit_short: '下行参考',
      hist_new: '新上市 — 60/120日均线等部分长期指标受限', hist_ok: '正常计算',
      val_loss: '亏损·未计算',
      community_title: '社区观点',
      vote_q: '是否认同该标的的{tier}级判定？',
      vote_agree: '认同', vote_disagree: '不认同', vote_total: '{n}人参与', vote_mine: '我的选择：{v}', vote_none: '暂无投票',
      vote_login_hint: '投票与评论需简单登录后参与',
      cmt_title: '评论', cmt_ph: '写下您对该标的的看法（最多500字）', cmt_submit: '发表评论',
      cmt_empty: '暂无评论，来写下第一条看法吧。', cmt_login_btn: '简单登录后参与',
      cmt_loading: '加载中…',
      cmt_edit: '编辑', cmt_delete: '删除', cmt_save: '保存', cmt_cancel: '取消', cmt_confirm: '确认',
      cmt_delete_q: '要删除这条评论吗？', cmt_edited: '（已编辑）', cmt_edit_ph: '编辑评论（最多500字）',
      login_title: '简单登录', login_lead: '选择 X 或 Google（或 Apple），输入昵称即可立即参与。',
      login_nick: '昵称', login_nick_ph: '昵称（1~20字）',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver', prov_apple: 'Apple',
      cons_all: '我已满14周岁，并同意<b>个人信息收集与使用</b>及<b>服务条款</b> <b>（必填）</b>',
      cons_privacy_detail: '收集项目：昵称、简单登录提供方、投票·评论参与记录 · 收集目的：提供社区投票·评论功能及防止不当参与 · 保存期限：服务运营期间内（申请退出时立即销毁） · 您可以拒绝同意，但拒绝后将无法参与投票·评论。',
      cons_terms_detail: '社区禁止买卖推荐、投资建议、操纵行情、辱骂及广告内容。发表的评论可能为服务运营目的被查阅和保存，违规时可能不经通知予以删除。投票与评论仅为个人观点，不能作为投资判断依据。',
      login_submit: '同意并开始',
      login_note: '简单登录即创建 StockTier Global 社区账号：昵称与参与记录会保存在服务器（Cloudflare D1）并向所有访客展示。不会要求真实的 X、Google、Apple 账号密码，也不会登录这些账号。',
      login_err: '登录失败，请稍后重试。',
      login_err_nick: '请输入1~20个字符的昵称。',
      login_err_provider: '请选择登录提供方。',
      login_err_consent: '请勾选全部必填同意项。',
      user_chip: '{nick} 正在参与',
      err_network: '发生网络错误，请稍后重试。',
      err_empty_comment: '请输入评论内容。',
      err_long_comment: '评论最多可输入500字。',
      toast_saved: '评分卡图片已保存',
      toast_voted: '投票已记录',
      toast_commented: '评论已发表',
      toast_edited: '评论已修改', toast_deleted: '评论已删除',
      err_cmt_forbidden: '只能修改或删除本人的评论。',
      err_cmt_missing: '找不到该评论。请刷新后重试。',
      toast_login: '{nick}，欢迎您',
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X', prov_label_apple: 'Apple',
      card_disclaimer: '本卡片为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。',
      foot_extra: '等级变动(Tier Movers)为最新收盘日(T)与上一交易日(T-1)用同一引擎计算的结果。',
      foot_nav_title: 'STOCKTIER 指南',
      nav_board: '分级看板', nav_etf: 'ETF分级', nav_track_record: '战绩', nav_guides: '研究指南', nav_methodology: '计算方法', nav_glossary: '指标词典', nav_about: '关于', nav_contact: '联系我们', nav_privacy: '隐私政策', nav_terms: '服务条款', nav_disclaimer: '投资提示·免责声明',
      nav_more: '更多', nav_charttier: '🎮 ChartTier', nav_compare: '对比', nav_vs: '股票 vs 股票', nav_pulse: '📡 大盤', movers_show_all: '查看全部 {n} 个变动 ▾', movers_show_less: '收起变动 ▴', seo_index_title: '查看全部标的索引',
      info_lead: '{name} 页面可在 StockTier Global 网站(stocktierglobal.com)查看。分级看板应用仅提供摘要。',
      info_open: '在网站打开 {name}',
      info_note: '将在新窗口打开网站的同一页面，当前应用画面保持不变。',
      close_word: '收盘', exch_time: '交易所时区：', boll_word: '布林带', verdict_word: '判定：', peer_word: '平均', vs_peer_word: '较', div_yield_word: '股息率', industry_word: '行业', rsi_ob: '超买警戒', rsi_os: '超卖', rsi_neutral: '中性区间', sessions_word: '个交易日', flow_both_days: '同步', flow_single_days: '单边', flow_foreign_streak: '外资连续净买入 ', png_prev_close: '前收盘 ', png_unified: '5 大综合评分', png_points: '核心看点',
      x_country: '国家·市场', x_lang: '语言', x_indices: '市场指数', x_grade_filter: '等级筛选', x_rules: '计算规则', x_foot_nav: '网站指南', x_detail: '标的详情', x_back: '返回分级看板', x_card: '量化评分卡', x_basis: '计算依据', x_providers: '登录提供方', x_close: '关闭'
    },
    id: {
      tagline: 'Papan tier kuantitatif global',
      tagline_note: 'Tier ini mencerminkan kondisi tren dan arus volume hari ini, bukan nilai perusahaan — referensi kuantitatif.',
      dist_label: 'Komposisi tier hari ini',
      tr_short: 'Entri Support Zone hari ini · semua pasar: {n}', tr_short_go: 'Lihat Rekam Jejak', tr_new_badge: 'Baru di track record hari ini', tr_badge: 'Melacak', delay_badge: 'Libur · tertunda {n} hari', delay_tip: 'Tanggal dasar {n} hari lebih lama dari sesi terbaru ({d}) — libur pasar atau data tertunda', detail_fullpage: 'Buka halaman lengkap',
      all: 'Semua',
      search_ph: 'Cari nama atau ticker',
      search_clear: 'Hapus pencarian',
      movers_title: 'Pergeseran Tier', movers_sub: 'Perubahan peringkat vs penutupan sebelumnya (T-1)', movers_short: 'vs T-1', movers_empty: 'Tidak ada perubahan peringkat vs sesi sebelumnya.',
      movers_up: 'Naik', movers_down: 'Turun',
      result_all: 'Semua {n} instrumen', result_shown: 'Menampilkan {n}', sort: 'Urut kap. pasar tertinggi',
      no_result: 'Tidak ada hasil. Periksa nama atau ticker.',
      tier_S_desc: 'Tren & volume unggul · bukan sinyal beli',
      tier_A_desc: 'Menjaga garis tren utama',
      tier_B_desc: 'Menyamping atau bergeser',
      tier_C_desc: 'Di bawah rata-rata utama',
      tier_S_empty: 'Tidak ada saham tier S hari ini. Tier S memerlukan skor terpadu v8 95:5 ≥ batas tetap pasar ini (Korea 77.33, pasar lain 72.42). Lihat tier di bawah.',
      tier_empty: 'Tidak ada instrumen tier {g} yang cocok dengan filter.',
      cnt_names: 'saham', score_pts: 'poin', idx_trend_grade: 'Peringkat tren',
      rules_title: 'Cara perhitungan',
      visitors_today: 'Pengunjung hari ini', visitors_total: 'Total pengunjung', visitors_local: 'dihitung di perangkat ini', visitors_live: 'hitungan langsung',
      detail_back: 'Papan tier', detail_save: 'Simpan PNG skor', motion_btn: 'Kartu gerak', loading_market: 'Memuat data pasar…', toast_motion_saved: 'Kartu gerak disimpan', motion_unsupported: 'Browser ini tidak dapat merekam video.', save_hint: 'Unduh kartu skor PNG atau video kartu gerak 7 detik (1080×1350)',
      detail_share: 'Bagikan di X', detail_copy: 'Salin tautan', range_sep: '–', share_text: '{name} ({ticker}) · tier {grade}, {score} poin · Support {sup} · Resistance {res} · Referensi bawah {exit}', toast_copied: 'Tautan disalin', x_follow: 'Ikuti StockTier Global di X', ext_tv: 'Grafik TradingView', ext_yh: 'Kutipan Yahoo Finance', ext_aria: 'Buka grafik & kuotasi eksternal', detail_compare: 'Bandingkan dengan peer ⇄',
      lv_support: 'Zona support', lv_resistance: 'Garis resistance', lv_exit: 'Garis referensi bawah',
      lv_avg: 'Rata-rata {v}', lv_note: 'Jarak vs harga saat ini · vs rata-rata support {avg}: resistance {res}, referensi bawah {exit} · rentang referensi ±10% dari penutupan ({basis}) · jika zona support berada di bawah garis referensi bawah, referensi bawah dihitung dari batas bawah zona support',
      rb_title: 'Rentang referensi', rb_kicker: 'PRICE LEVELS', rb_range: 'Referensi bawah — Resistance', rb_exit: 'Referensi bawah', rb_support: 'Support', rb_now: 'Harga', rb_resistance: 'Resistance', rb_base: 'Dasar',
      rb_aria: 'Rentang referensi: referensi bawah {exit} · support {sup}, rata-rata {avg} · harga {now} · resistance {res}',
      sec_axes5: 'SKOR 6 FITUR TRENDFLOW', sec_axes4: 'SKOR 6 FITUR TRENDFLOW', sec_points: 'POIN KUNCI',
      sec_unified: '5 SKOR TERPADU',
      u_trend: 'Posisi tren jangka panjang', u_trend_sub: 'MA 200 · posisi rentang 250h · 50>200',
      u_flow: 'Volume & arus nilai transaksi', u_flow_sub: 'Volume 5h/20h · tren nilai transaksi · volume hari ini',
      u_rs: 'Kekuatan relatif (vs indeks)', u_rs_sub: '{v} vs indeks · 10h {a} · 20h {b}',
      u_mom: 'Momentum (RSI · tren)', u_mom_sub: 'RSI(14) {rsi} · imbal 20 hari {r}',
      u_val: 'Valuasi (nilai)', u_val_sub: '{rel}x vs rata-rata industri · PER {per} · PBR {pbr}',
      u_val_etf_sub: 'ETF — PER/PBR tidak berlaku (netral 50)', u_na: '—',
      card_prev: 'Sblm', card_new: 'IPO BARU · {n}H', card_lev: 'LEVERAGED 3X', card_inv: 'INVERSE 3X',
      tier_word: 'TIER', as_of: 'Per',
      verdict_title: 'Putusan Terpadu v8 TrendFlow 95:5', verdict_title4: 'Putusan Terpadu v8 TrendFlow 95:5',
      basis_btn: 'Lihat 5 skor terpadu & metrik perhitungan', basis_btn4: 'Lihat 5 skor terpadu & metrik perhitungan',
      basis_title: '5 Putusan Terpadu & Metrik Perhitungan', basis_title4: '5 Putusan Terpadu & Metrik Perhitungan',
      basis_weights: 'Bobot (95:5) — 6 fitur TrendFlow 95% (Posisi tren jangka panjang 47.5% · Volume & arus nilai transaksi 47.5%) + 3 sumbu tambahan 5% (Kekuatan relatif 1.67% · Momentum 1.67% · Valuasi 1.66%)',
      basis_judge: 'Putusan 5 indikator terpadu', basis_metrics: 'Metrik perhitungan', basis_notes: 'Penyesuaian yang diterapkan', basis_notices: 'Pemberitahuan',
      m_price: 'Harga', m_mcap: 'Kapitalisasi pasar', m_tval: 'Nilai transaksi (hari ini)', m_sector: 'Sektor', m_peer_per: 'PER rata-rata sebanding', m_peer_pbr: 'PBR rata-rata sebanding',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: 'Rasio volume', m_vol_sub: 'vs rata-rata 20 hari', m_highvol: 'volatilitas tinggi (≥6%)', m_dailyvol: 'volatilitas harian',
      m_ma5: 'MA 5 hari', m_ma20: 'MA 20 hari', m_ma60: 'MA 60 hari', m_ma120: 'MA 120 hari', m_na: 'Tidak tersedia (IPO baru)',
      m_bb: 'Bollinger (20,2)', m_bb_mid: 'tengah', m_high60: 'Tertinggi 60 hari', m_high60_sub: '{v} vs puncak', m_low20: 'Terendah 20 hari', m_high20: 'Tertinggi 20 hari',
      m_valuation: 'PER / PBR', m_div: 'Imbal hasil dividen', m_flow: 'Arus investor (5 sesi)', m_flow_us: 'Tren nilai transaksi', m_flow_vol: 'Rasio nilai transaksi',
      m_rs: 'Imbal hasil lebih vs indeks', m_rs_20: '20 hari vs {b}', m_rr: 'Rentang referensi ±10%', m_rr_sub: 'batas atas & bawah studi vs penutupan',
      m_res_basis: 'Basis resistance', m_sup_basis: 'Basis support', m_hist: 'Hari perdagangan sejak IPO', m_prev: 'Skor / tier sebelumnya (T-1)',
      m_dist: 'Jarak vs harga saat ini', m_dist_sub: 'vs rata-rata support · resistance {res} · referensi bawah {exit}', m_rr_close: 'dari penutupan: resistance {res} · referensi bawah {exit}', lv_res_short: 'Resistance', lv_exit_short: 'Bawah',
      hist_new: 'IPO baru — sebagian indikator jangka panjang terbatas', hist_ok: 'Riwayat lengkap',
      val_loss: 'Merugi / n/a',
      community_title: 'Komunitas',
      vote_q: 'Apakah Anda setuju dengan tier {tier} ini?',
      vote_agree: 'Setuju', vote_disagree: 'Tidak setuju', vote_total: '{n} suara', vote_mine: 'Suara Anda: {v}', vote_none: 'Belum ada suara',
      vote_login_hint: 'Masuk untuk memberi suara dan komentar',
      cmt_title: 'Komentar', cmt_ph: 'Bagikan pandangan Anda tentang saham ini (maks. 500 karakter)', cmt_submit: 'Kirim komentar',
      cmt_empty: 'Belum ada komentar. Jadilah yang pertama.', cmt_login_btn: 'Masuk untuk ikut',
      cmt_loading: 'Memuat…',
      cmt_edit: 'Ubah', cmt_delete: 'Hapus', cmt_save: 'Simpan', cmt_cancel: 'Batal', cmt_confirm: 'Konfirmasi',
      cmt_delete_q: 'Hapus komentar ini?', cmt_edited: '(diedit)', cmt_edit_ph: 'Ubah komentar (maks. 500 karakter)',
      login_title: 'Masuk cepat', login_lead: 'Pilih X atau Google (atau Apple), masukkan nama panggilan — selesai untuk bergabung.',
      login_nick: 'Nama panggilan', login_nick_ph: 'Nama panggilan (1–20 karakter)',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver', prov_apple: 'Apple',
      cons_all: 'Saya berusia 14 tahun ke atas dan menyetujui <b>Kebijakan Privasi</b> serta <b>Syarat Layanan</b> <b>(wajib)</b>',
      cons_privacy_detail: 'Data yang dikumpulkan: nama panggilan, penyedia masuk, aktivitas suara/komentar · Tujuan: voting dan komentar komunitas, pencegahan penyalahgunaan · Retensi: selama layanan beroperasi (dihapus atas permintaan) · Anda dapat menolak, tetapi voting dan komentar tidak tersedia.',
      cons_terms_detail: 'Komunitas melarang rekomendasi transaksi, nasihat investasi, manipulasi pasar, pelecehan, dan spam. Komentar dapat disimpan untuk moderasi dan dihapus tanpa pemberitahuan bila melanggar. Suara dan komentar adalah opini pribadi, bukan nasihat investasi.',
      login_submit: 'Setuju dan lanjutkan',
      login_note: 'Masuk cepat membuat akun komunitas StockTier Global: nama panggilan dan aktivitas Anda disimpan di server (Cloudflare D1) dan terlihat oleh semua pengunjung. Layanan ini tidak pernah meminta atau memakai kredensial X, Google, Kakao, atau Naver asli.',
      login_err: 'Gagal masuk. Silakan coba lagi.',
      login_err_nick: 'Masukkan nama panggilan 1–20 karakter.',
      login_err_provider: 'Pilih penyedia masuk.',
      login_err_consent: 'Centang semua persetujuan wajib.',
      user_chip: 'Masuk sebagai {nick}',
      err_network: 'Kesalahan jaringan. Silakan coba lagi.',
      err_empty_comment: 'Masukkan komentar.',
      err_long_comment: 'Komentar maksimal 500 karakter.',
      toast_saved: 'Gambar kartu skor disimpan',
      toast_voted: 'Suara Anda tercatat',
      toast_commented: 'Komentar dikirim',
      toast_edited: 'Komentar diperbarui', toast_deleted: 'Komentar dihapus',
      err_cmt_forbidden: 'Anda hanya dapat mengubah atau menghapus komentar sendiri.',
      err_cmt_missing: 'Komentar tidak ditemukan. Muat ulang lalu coba lagi.',
      toast_login: 'Selamat datang, {nick}',
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X', prov_label_apple: 'Apple',
      card_disclaimer: 'Referensi kuantitatif dari data pasar publik, bukan nasihat investasi atau rekomendasi. Keputusan akhir ada pada investor.',
      foot_extra: 'Pergeseran Tier membandingkan penutupan terbaru (T) dengan sesi sebelumnya (T-1) memakai mesin yang sama.',
      foot_nav_title: 'PANDUAN STOCKTIER',
      nav_board: 'Papan Tier', nav_etf: 'Tier ETF', nav_track_record: 'Rekam Jejak', nav_guides: 'Panduan', nav_methodology: 'Metodologi', nav_glossary: 'Glosarium', nav_about: 'Tentang', nav_contact: 'Kontak', nav_privacy: 'Privasi', nav_terms: 'Ketentuan', nav_disclaimer: 'Penafian',
      nav_more: 'Lainnya', nav_charttier: '🎮 ChartTier', nav_compare: 'Bandingkan', nav_vs: 'Saham vs Saham', nav_pulse: '📡 Pasar', movers_show_all: 'Lihat semua {n} perubahan ▾', movers_show_less: 'Tutup perubahan ▴', seo_index_title: 'Lihat indeks saham lengkap',
      info_lead: 'Halaman {name} tersedia di situs StockTier Global (stocktierglobal.com). Aplikasi papan tier hanya menampilkan ringkasan.',
      info_open: 'Buka {name} di situs web',
      info_note: 'Membuka halaman yang sama di situs web pada jendela baru. Layar aplikasi Anda tetap seperti saat ini.',
      close_word: 'tutup', exch_time: 'Waktu bursa: ', boll_word: 'Bollinger', verdict_word: 'Putusan: ', peer_word: 'sebanding', vs_peer_word: 'vs', div_yield_word: 'Imbal hasil dividen', industry_word: 'industri', rsi_ob: 'waspada overbought', rsi_os: 'oversold', rsi_neutral: 'zona netral', sessions_word: 'sesi', flow_both_days: 'gabungan', flow_single_days: 'tunggal', flow_foreign_streak: 'asing beli bersih ', png_prev_close: 'Penutupan sblm ', png_unified: '5 SKOR TERPADU', png_points: 'POIN KUNCI',
      x_country: 'Negara / Pasar', x_lang: 'Bahasa', x_indices: 'Indeks pasar', x_grade_filter: 'Filter tier', x_rules: 'Aturan penilaian', x_foot_nav: 'Panduan situs', x_detail: 'Detail saham', x_back: 'Kembali ke papan tier', x_card: 'Kartu skor kuantitatif', x_basis: 'Dasar perhitungan', x_providers: 'Penyedia masuk', x_close: 'Tutup'
    }
  };

  /* 중국어 간체 → 번체(繁體) 간이 변환표 (홍콩/중국 시장용 繁체 옵션 — stocktier/src/zh_hant.py 와 같은 표) */
  var HANT_S = '万与丑专业丛东丝丢两严丧个丰临为丽举么义乌乐乔习乡书买乱争于亏云亘亚产亩亲亵亸亿仅仆从仑仓仪们价众优伙会伛伞伟传伡伣伤伥伦伧伪伫体余佣佥侠侣侥侦侧侨侩侪侬侭俣俦俨俩俪俫俭债倾偬偻偾偿傤傥傧储傩儿兑兖党兰关兴兹养兽冁内冈册写军农冯冲决况冻净凄准凉减凑凛几凤凫凭凯凶击凿刍划刘则刚创删别刬刭刹刽刾刿剀剂剐剑剥剧劝办务劢动励劲劳势勋勚匀匦匮区医华协单卖占卢卤卧卫却卺厂厅历厉压厌厍厐厕厘厢厣厦厨厩厮县叁参叆叇双发变叙叠台叶号叹叽吁吃后吓吕吗吣吨听启吴呐呒呓呕呖呗员呙呛呜咏咙咛咝咤咨咸响哑哒哓哔哕哗哙哜哝哟唇唛唝唠唡唢唤啧啬啭啮啯啰啴啸喂喷喽喾嗫嗳嘘嘤嘱噜嚣团园囱围囵国图圆圣圹场坏块坚坛坜坝坞坟坠垄垅垆垒垦垩垫垭垯垱垲垴埘埙埚堑堕塆墙壮声壳壶壸处备复够头夸夹夺奁奂奋奖奥妆妇妈妩妪妫姗姹娄娅娆娇娈娱娲娴婳婴婵婶媪媭嫒嫔嫱嬷孙学孪宁宝实宠审宪宫宽宾寝对寻导寿将尔尘尝尧尴尸尽层屃屉届属屡屦屿岁岂岖岗岘岚岛岩岭岳岽岿峃峄峡峣峤峥峦峰崂崃崄崭嵘嵚嵝巅巩巯币帅师帏帐帘帜带帧帮帱帻帼幂干并广庄庆床庐庑库应庙庞废庼廪开异弃弑张弥弪弯弹强归当录彟彦彨彻征径徕忆忏忧忾怀态怂怃怄怅怆怜总怼怿恋恒恳恶恸恹恺恻恼恽悦悫悬悭悮悯惊惧惨惩惫惬惭惮惯愠愤愦愿慑慭懑懒懔戆戋戏戗战戬戯户扑托执扩扪扫扬扰抚抛抟抠抡抢护报担拟拢拣拥拦拧拨择挂挚挛挜挝挞挟挠挡挢挣挤挥挦捝捞损捡换捣据掳掴掷掸掺掼揽揾揿搀搁搂搄搅携摄摅摆摇摈摊撄撑撵撷撸撺擜擞攒敌敚敛敩数斋斓斗斩断无旧时旷旸昙昵昼昽显晋晒晓晔晕晖暂暧术朴机杀杂权杠条来杨杩杰极构枞枢枣枥枧枨枪枫枭柜柠柽栀栅标栈栉栊栋栌栎栏树栖栗样栾桠桡桢档桤桥桦桧桨桩桪梦梼梾梿检棁棂椁椝椟椠椢椤椫椭椮楼榄榅榇榈榉榝槚槛槟槠横樯樱橥橱橹橼檩欢欤欧歼殁殇残殒殓殚殡殴毁毂毕毙毡毵氇气氢氩氲汇汉汤汹沟没沣沤沥沦沧沨沩沪泞泪泶泷泸泺泻泼泽泾洁洒洼浃浅浆浇浈浉浊测浍济浏浐浑浒浓浔浕涂涌涚涛涝涞涟涠涡涢涣涤润涧涨涩淀渊渌渍渎渐渑渔渖渗温游湾湿溁溃溅溆溇滗滚滞滟滠满滢滤滥滦滨滩滪漤潆潇潋潍潜潴澛澜濑濒灏灭灯灵灶灾灿炀炉炖炜炝点炼炽烁烂烃烛烟烦烧烨烩烫烬热焕焖焘煴熏爱爷牍牦牵牺犊状犷犸犹狈狝狞独狭狮狯狰狱狲猃猎猕猡猪猫猬献獭玑玙玚玛玮环现玱玺珐珑珰珲琎琏琐琼瑶瑷瑸璎瓒瓮瓯电画畅畴疖疗疟疠疡疬疭疮疯疱疴痈痉痒痖痨痪痫痳痴瘅瘆瘗瘘瘪瘫瘾瘿癞癣癫皂皑皱皲盏盐监盖盗盘眍眦眬睁睐睑瞆瞒瞩矫矶矾矿砀码砖砗砚砜砺砻砾础硁硕硖硗硙硚确硵硷碍碛碜碱礼祃祎祢祯祷祸禀禄禅离秃秆种秘积称秽秾稆税稣稳穑穞穷窃窍窎窑窜窝窥窦窭竖竞笃笋笔笕笺笼笾筑筚筛筜筝筹筼签筿简箓箦箧箨箩箪箫篑篓篮篯篱簖籁籴类籼粜粝粤粪粮粽糁糇糍紧絷緼縆纟纠纡红纣纤纥约级纨纩纪纫纬纭纮纯纰纱纲纳纴纵纶纷纸纹纺纻纼纽纾线绀绁绂练组绅细织终绉绊绋绌绍绎经绐绑绒结绔绕绖绗绘给绚绛络绝绞统绠绡绢绣绤绥绦继绨绩绪绫绬续绮绯绰绱绲绳维绵绶绷绸绹绺绻综绽绾绿缀缁缂缃缄缅缆缇缈缉缊缋缌缍缎缏缐缑缒缓缔缕编缗缘缙缚缛缜缝缞缟缠缡缢缣缤缥缦缧缨缩缪缫缬缭缮缯缰缱缲缳缴缵罂网罗罚罢罴羁羟羡群翘翙翚耢耧耸耻聂聋职聍联聩聪肃肠肤肮肴肾肿胀胁胆胜胧胨胪胫胶脉脍脏脐脑脓脔脚脱脶脸腊腌腘腭腻腼腽腾膑膻臜舆舣舰舱舻艰艳艺节芈芗芜芦苁苇苈苋苌苍苎苏苧苹范茎茏茑茔茕茧荆荐荙荚荛荜荝荞荟荠荡荣荤荥荦荧荨荩荪荫荬荭荮药莅莱莲莳莴莶获莸莹莺莼萚萝萤营萦萧萨葱蒀蒇蒉蒋蒌蒏蓝蓟蓠蓣蓥蓦蔂蔷蔹蔺蔼蕰蕲蕴薮藓藴蘖虏虑虚虫虬虮虱虽虾虿蚀蚁蚂蚃蚕蚝蚬蛊蛎蛏蛮蛰蛱蛲蛳蛴蜕蜗蜡蝇蝈蝉蝎蝼蝾螀螨蟏衅衔补衬衮袄袅袆袜袭袯装裆裈裢裣裤裥褛褴襕见观觃规觅视觇览觉觊觋觌觍觎觏觐觑觞触觯訚詟誉誊讠计订讣认讥讦讧讨让讪讫讬训议讯记讱讲讳讴讵讶讷许讹论讻讼讽设访诀证诂诃评诅识诇诈诉诊诋诌词诎诏诐译诒诓诔试诖诗诘诙诚诛诜话诞诟诠诡询诣诤该详诧诨诩诪诫诬语诮误诰诱诲诳说诵诶请诸诹诺读诼诽课诿谀谁谂调谄谅谆谇谈谉谊谋谌谍谎谏谐谑谒谓谔谕谖谗谘谙谚谛谜谝谞谟谠谡谢谣谤谥谦谧谨谩谪谫谬谭谮谯谰谱谲谳谴谵谶豮贝贞负贠贡财责贤败账货质贩贪贫贬购贮贯贰贱贲贳贴贵贶贷贸费贺贻贼贽贾贿赀赁赂赃资赅赆赇赈赉赊赋赌赍赎赏赐赑赒赓赔赕赖赗赘赙赚赛赜赝赞赟赠赡赢赣赪赵赶趋趱趸跃跄跖跞践跶跷跸跹跻踊踌踪踬踯蹑蹒蹰蹿躏躜躯輼车轧轨轩轪轫转轭轮软轰轱轲轳轴轵轶轷轸轹轺轻轼载轾轿辀辁辂较辄辅辆辇辈辉辊辋辌辍辎辏辐辑辒输辔辕辖辗辘辙辚辞辟辩辫边辽达迁过迈运还这进远违连迟迩迳迹适选逊递逦逻遗遥邓邝邬邮邹邺邻郁郏郐郑郓郦郧郸酂酝酦酱酽酾酿醖采释里鉴銮錾钅钆钇针钉钊钋钌钍钎钏钐钑钒钓钔钕钖钗钘钙钚钛钜钝钞钟钠钡钢钣钤钥钦钧钨钩钪钫钬钭钮钯钰钱钲钳钴钵钶钷钸钹钺钻钼钽钾钿铀铁铂铃铄铅铆铇铈铉铊铋铌铍铎铏铐铑铒铓铔铕铖铗铘铙铚铛铜铝铞铟铠铡铢铣铤铥铦铧铨铩铪铫铬铭铮铯铰铱铲铳铴铵银铷铸铹铺铻铼铽链铿销锁锂锃锄锅锆锇锈锉锊锋锌锍锎锏锐锑锒锓锔锕锖锗锘错锚锛锜锝锞锟锠锡锢锣锤锥锦锧锨锩锪锫锬锭键锯锰锱锲锳锴锵锶锷锸锹锺锻锼锽锾锿镀镁镂镃镄镅镆镇镈镉镊镋镌镍镎镏镐镑镒镓镔镕镖镗镘镙镚镛镜镝镞镟镠镡镢镣镤镥镦镧镨镩镪镫镬镭镮镯镰镱镲镳镴镵镶长门闩闪闫闬闭问闯闰闱闲闳间闵闶闷闸闹闺闻闼闽闾闿阀阁阂阃阄阅阆阇阈阉阊阋阌阍阎阏阐阑阒阓阔阕阖阗阘阙阚阛队阳阴阵阶际陆陇陈陉陕陦陧陨险随隐隶隽难雇雏雠雳雾霁霉霡霭靓靔静靥鞑鞒鞯鞲韦韧韨韩韪韫韬韵页顶顷顸项顺须顼顽顾顿颀颁颂颃预颅领颇颈颉颊颋颌颍颎颏颐频颒颓颔颕颖颗题颙颚颛颜额颞颟颠颡颢颣颤颥颦颧风飏飐飑飒飓飔飕飖飗飘飙飚飞飨餍饣饤饥饦饧饨饩饪饫饬饭饮饯饰饱饲饳饴饵饶饷饸饹饺饻饼饽饾饿馀馁馂馃馄馅馆馇馈馉馊馋馌馍馎馏馐馑馒馓馔馕马驭驮驯驰驱驲驳驴驵驶驷驸驹驺驻驼驽驾驿骀骁骂骃骄骅骆骇骈骉骊骋验骍骎骏骐骑骒骓骔骕骖骗骘骙骚骛骜骝骞骟骠骡骢骣骤骥骦骧髅髋髌鬓鬶魇魉鱼鱽鱾鱿鲀鲁鲂鲃鲄鲅鲆鲇鲈鲉鲊鲋鲌鲍鲎鲏鲐鲑鲒鲓鲔鲕鲖鲗鲘鲙鲚鲛鲜鲝鲞鲟鲠鲡鲢鲣鲤鲥鲦鲧鲨鲩鲪鲫鲬鲭鲮鲯鲰鲱鲲鲳鲴鲵鲶鲷鲸鲹鲺鲻鲼鲽鲾鲿鳀鳁鳂鳃鳄鳅鳆鳇鳈鳉鳊鳋鳌鳍鳎鳏鳐鳑鳒鳓鳔鳕鳖鳗鳘鳙鳚鳛鳜鳝鳞鳟鳠鳡鳢鳣鳤鸟鸠鸡鸢鸣鸤鸥鸦鸧鸨鸩鸪鸫鸬鸭鸮鸯鸰鸱鸲鸳鸴鸵鸶鸷鸸鸹鸺鸻鸼鸽鸾鸿鹀鹁鹂鹃鹄鹅鹆鹇鹈鹉鹊鹋鹌鹍鹎鹏鹐鹑鹒鹓鹔鹕鹖鹗鹘鹙鹚鹛鹜鹝鹞鹟鹠鹡鹢鹣鹤鹥鹦鹧鹨鹩鹪鹫鹬鹭鹮鹯鹰鹱鹲鹳鹴鹾麦麸麹麺麽黄黉黡黩黪黾鼋鼌鼍鼗鼹齐齑齿龀龁龂龃龄龅龆龇龈龉龊龋龌龙龚龛龟鿎鿏鿒鿔鿭';
  var HANT_T = '萬與醜專業叢東絲丟兩嚴喪個豐臨爲麗舉麼義烏樂喬習鄉書買亂爭於虧雲亙亞產畝親褻嚲億僅僕從侖倉儀們價衆優夥會傴傘偉傳俥俔傷倀倫傖僞佇體餘傭僉俠侶僥偵側僑儈儕儂儘俁儔儼倆儷倈儉債傾傯僂僨償儎儻儐儲儺兒兌兗黨蘭關興茲養獸囅內岡冊寫軍農馮衝決況凍淨悽準涼減湊凜幾鳳鳧憑凱兇擊鑿芻劃劉則剛創刪別剗剄剎劊㓨劌剴劑剮劍剝劇勸辦務勱動勵勁勞勢勳勩勻匭匱區醫華協單賣佔盧滷臥衛卻巹廠廳歷厲壓厭厙龎廁釐廂厴廈廚廄廝縣叄參靉靆雙發變敘疊臺葉號嘆嘰籲喫後嚇呂嗎唚噸聽啓吳吶嘸囈嘔嚦唄員咼嗆嗚詠嚨嚀噝吒諮鹹響啞噠嘵嗶噦譁噲嚌噥喲脣嘜嗊嘮啢嗩喚嘖嗇囀齧嘓囉嘽嘯餵噴嘍嚳囁噯噓嚶囑嚕囂團園囪圍圇國圖圓聖壙場壞塊堅壇壢壩塢墳墜壟壠壚壘墾堊墊埡墶壋塏堖塒壎堝塹墮壪牆壯聲殼壺壼處備復夠頭誇夾奪奩奐奮獎奧妝婦媽嫵嫗嬀姍奼婁婭嬈嬌孌娛媧嫺嫿嬰嬋嬸媼嬃嬡嬪嬙嬤孫學孿寧寶實寵審憲宮寬賓寢對尋導壽將爾塵嘗堯尷屍盡層屓屜屆屬屢屨嶼歲豈嶇崗峴嵐島巖嶺嶽崬巋嶨嶧峽嶢嶠崢巒峯嶗崍嶮嶄嶸嶔嶁巔鞏巰幣帥師幃帳簾幟帶幀幫幬幘幗冪幹並廣莊慶牀廬廡庫應廟龐廢廎廩開異棄弒張彌弳彎彈強歸當錄彠彥彲徹徵徑徠憶懺憂愾懷態慫憮慪悵愴憐總懟懌戀恆懇惡慟懨愷惻惱惲悅愨懸慳悞憫驚懼慘懲憊愜慚憚慣慍憤憒願懾憖懣懶懍戇戔戲戧戰戩戱戶撲託執擴捫掃揚擾撫拋摶摳掄搶護報擔擬攏揀擁攔擰撥擇掛摯攣掗撾撻挾撓擋撟掙擠揮撏挩撈損撿換搗據擄摑擲撣摻摜攬搵撳攙擱摟揯攪攜攝攄擺搖擯攤攖撐攆擷擼攛㩵擻攢敵敓斂斆數齋斕鬥斬斷無舊時曠暘曇暱晝曨顯晉曬曉曄暈暉暫曖術樸機殺雜權槓條來楊榪傑極構樅樞棗櫪梘棖槍楓梟櫃檸檉梔柵標棧櫛櫳棟櫨櫟欄樹棲慄樣欒椏橈楨檔榿橋樺檜槳樁樳夢檮棶槤檢梲欞槨槼櫝槧槶欏樿橢槮樓欖榲櫬櫚櫸樧檟檻檳櫧橫檣櫻櫫櫥櫓櫞檁歡歟歐殲歿殤殘殞殮殫殯毆毀轂畢斃氈毿氌氣氫氬氳匯漢湯洶溝沒灃漚瀝淪滄渢潙滬濘淚澩瀧瀘濼瀉潑澤涇潔灑窪浹淺漿澆湞溮濁測澮濟瀏滻渾滸濃潯濜塗湧涗濤澇淶漣潿渦溳渙滌潤澗漲澀澱淵淥漬瀆漸澠漁瀋滲溫遊灣溼濚潰濺漵漊潷滾滯灩灄滿瀅濾濫灤濱灘澦灠瀠瀟瀲濰潛瀦瀂瀾瀨瀕灝滅燈靈竈災燦煬爐燉煒熗點煉熾爍爛烴燭煙煩燒燁燴燙燼熱煥燜燾熅燻愛爺牘犛牽犧犢狀獷獁猶狽獮獰獨狹獅獪猙獄猻獫獵獼玀豬貓蝟獻獺璣璵瑒瑪瑋環現瑲璽琺瓏璫琿璡璉瑣瓊瑤璦璸瓔瓚甕甌電畫暢疇癤療瘧癘瘍癧瘲瘡瘋皰痾癰痙癢瘂癆瘓癇痲癡癉瘮瘞瘻癟癱癮癭癩癬癲皁皚皺皸盞鹽監蓋盜盤瞘眥矓睜睞瞼瞶瞞矚矯磯礬礦碭碼磚硨硯碸礪礱礫礎硜碩硤磽磑礄確磠礆礙磧磣鹼禮禡禕禰禎禱禍稟祿禪離禿稈種祕積稱穢穠穭稅穌穩穡穭窮竊竅窵窯竄窩窺竇窶豎競篤筍筆筧箋籠籩築篳篩簹箏籌篔籤篠簡籙簀篋籜籮簞簫簣簍籃籛籬籪籟糴類秈糶糲粵糞糧糉糝餱餈緊縶縕緪糹糾紆紅紂纖紇約級紈纊紀紉緯紜紘純紕紗綱納紝縱綸紛紙紋紡紵紖紐紓線紺紲紱練組紳細織終縐絆紼絀紹繹經紿綁絨結絝繞絰絎繪給絢絳絡絕絞統綆綃絹繡綌綏絛繼綈績緒綾緓續綺緋綽鞝緄繩維綿綬繃綢綯綹綣綜綻綰綠綴緇緙緗緘緬纜緹緲緝縕繢緦綞緞緶線緱縋緩締縷編緡緣縉縛縟縝縫縗縞纏縭縊縑繽縹縵縲纓縮繆繅纈繚繕繒繮繾繰繯繳纘罌網羅罰罷羆羈羥羨羣翹翽翬耮耬聳恥聶聾職聹聯聵聰肅腸膚骯餚腎腫脹脅膽勝朧腖臚脛膠脈膾髒臍腦膿臠腳脫腡臉臘醃膕齶膩靦膃騰臏羶臢輿艤艦艙艫艱豔藝節羋薌蕪蘆蓯葦藶莧萇蒼薴蘇薴蘋範莖蘢蔦塋煢繭荊薦薘莢蕘蓽萴蕎薈薺蕩榮葷滎犖熒蕁藎蓀蔭蕒葒葤藥蒞萊蓮蒔萵薟獲蕕瑩鶯蓴蘀蘿螢營縈蕭薩蔥蒕蕆蕢蔣蔞醟藍薊蘺蕷鎣驀虆薔蘞藺藹薀蘄蘊藪蘚蘊櫱虜慮虛蟲虯蟣蝨雖蝦蠆蝕蟻螞蠁蠶蠔蜆蠱蠣蟶蠻蟄蛺蟯螄蠐蛻蝸蠟蠅蟈蟬蠍螻蠑螿蟎蠨釁銜補襯袞襖嫋褘襪襲襏裝襠褌褳襝褲襉褸襤襴見觀覎規覓視覘覽覺覬覡覿覥覦覯覲覷觴觸觶誾讋譽謄訁計訂訃認譏訐訌討讓訕訖託訓議訊記訒講諱謳詎訝訥許訛論訩訟諷設訪訣證詁訶評詛識詗詐訴診詆謅詞詘詔詖譯詒誆誄試詿詩詰詼誠誅詵話誕詬詮詭詢詣諍該詳詫諢詡譸誡誣語誚誤誥誘誨誑說誦誒請諸諏諾讀諑誹課諉諛誰諗調諂諒諄誶談讅誼謀諶諜謊諫諧謔謁謂諤諭諼讒諮諳諺諦謎諞諝謨讜謖謝謠謗諡謙謐謹謾謫譾謬譚譖譙讕譜譎讞譴譫讖豶貝貞負貟貢財責賢敗賬貨質販貪貧貶購貯貫貳賤賁貰貼貴貺貸貿費賀貽賊贄賈賄貲賃賂贓資賅贐賕賑賚賒賦賭齎贖賞賜贔賙賡賠賧賴賵贅賻賺賽賾贗贊贇贈贍贏贛赬趙趕趨趲躉躍蹌蹠躒踐躂蹺蹕躚躋踴躊蹤躓躑躡蹣躕躥躪躦軀轀車軋軌軒軑軔轉軛輪軟轟軲軻轤軸軹軼軤軫轢軺輕軾載輊轎輈輇輅較輒輔輛輦輩輝輥輞輬輟輜輳輻輯轀輸轡轅轄輾轆轍轔辭闢辯辮邊遼達遷過邁運還這進遠違連遲邇逕跡適選遜遞邐邏遺遙鄧鄺鄔郵鄒鄴鄰鬱郟鄶鄭鄆酈鄖鄲酇醞醱醬釅釃釀醞採釋裏鑑鑾鏨釒釓釔針釘釗釙釕釷釺釧釤鈒釩釣鍆釹鍚釵鈃鈣鈈鈦鉅鈍鈔鍾鈉鋇鋼鈑鈐鑰欽鈞鎢鉤鈧鈁鈥鈄鈕鈀鈺錢鉦鉗鈷鉢鈳鉕鈽鈸鉞鑽鉬鉭鉀鈿鈾鐵鉑鈴鑠鉛鉚鉋鈰鉉鉈鉍鈮鈹鐸鉶銬銠鉺鋩錏銪鋮鋏鋣鐃銍鐺銅鋁銱銦鎧鍘銖銑鋌銩銛鏵銓鎩鉿銚鉻銘錚銫鉸銥鏟銃鐋銨銀銣鑄鐒鋪鋙錸鋱鏈鏗銷鎖鋰鋥鋤鍋鋯鋨鏽銼鋝鋒鋅鋶鐦鐧銳銻鋃鋟鋦錒錆鍺鍩錯錨錛錡鍀錁錕錩錫錮鑼錘錐錦鑕鍁錈鍃錇錟錠鍵鋸錳錙鍥鍈鍇鏘鍶鍔鍤鍬鍾鍛鎪鍠鍰鎄鍍鎂鏤鎡鐨鎇鏌鎮鎛鎘鑷钂鐫鎳鎿鎦鎬鎊鎰鎵鑌鎔鏢鏜鏝鏍鏰鏞鏡鏑鏃鏇鏐鐔钁鐐鏷鑥鐓鑭鐠鑹鏹鐙鑊鐳鐶鐲鐮鐿鑔鑣鑞鑱鑲長門閂閃閆閈閉問闖閏闈閒閎間閔閌悶閘鬧閨聞闥閩閭闓閥閣閡閫鬮閱閬闍閾閹閶鬩閿閽閻閼闡闌闃闠闊闋闔闐闒闕闞闤隊陽陰陣階際陸隴陳陘陝隯隉隕險隨隱隸雋難僱雛讎靂霧霽黴霢靄靚靝靜靨韃鞽韉韝韋韌韍韓韙韞韜韻頁頂頃頇項順須頊頑顧頓頎頒頌頏預顱領頗頸頡頰頲頜潁熲頦頤頻頮頹頷頴穎顆題顒顎顓顏額顳顢顛顙顥纇顫顬顰顴風颺颭颮颯颶颸颼颻飀飄飆飈飛饗饜飠飣飢飥餳飩餼飪飫飭飯飲餞飾飽飼飿飴餌饒餉餄餎餃餏餅餑餖餓餘餒餕餜餛餡館餷饋餶餿饞饁饃餺餾饈饉饅饊饌饢馬馭馱馴馳驅馹駁驢駔駛駟駙駒騶駐駝駑駕驛駘驍罵駰驕驊駱駭駢驫驪騁驗騂駸駿騏騎騍騅騌驌驂騙騭騤騷騖驁騮騫騸驃騾驄驏驟驥驦驤髏髖髕鬢鬹魘魎魚魛魢魷魨魯魴䰾魺鮁鮃鮎鱸鮋鮓鮒鮊鮑鱟鮍鮐鮭鮚鮳鮪鮞鮦鰂鮜鱠鱭鮫鮮鮺鯗鱘鯁鱺鰱鰹鯉鰣鰷鯀鯊鯇鮶鯽鯒鯖鯪鯕鯫鯡鯤鯧鯝鯢鯰鯛鯨鰺鯴鯔鱝鰈鰏鱨鯷鰮鰃鰓鱷鰍鰒鰉鰁鱂鯿鰠鰲鰭鰨鰥鰩鰟鰜鰳鰾鱈鱉鰻鰵鱅䲁鰼鱖鱔鱗鱒鱯鱤鱧鱣䲘鳥鳩雞鳶鳴鳲鷗鴉鶬鴇鴆鴣鶇鸕鴨鴞鴦鴒鴟鴝鴛鷽鴕鷥鷙鴯鴰鵂鴴鵃鴿鸞鴻鵐鵓鸝鵑鵠鵝鵒鷳鵜鵡鵲鶓鵪鵾鵯鵬鵮鶉鶊鵷鷫鶘鶡鶚鶻鶖鷀鶥鶩鷊鷂鶲鶹鶺鷁鶼鶴鷖鸚鷓鷚鷯鷦鷲鷸鷺䴉鸇鷹鸌鸏鸛鸘鹺麥麩麴麪麼黃黌黶黷黲黽黿鼂鼉鞀鼴齊齏齒齔齕齗齟齡齙齠齜齦齬齪齲齷龍龔龕龜䃮䥑鿓鎶鉨';
  var HANT_MAP = {};
  for (var hi = 0; hi < HANT_S.length; hi++) HANT_MAP[HANT_S.charAt(hi)] = HANT_T.charAt(hi);
  function toHant(text) {
    if (!text) return text;
    var str = String(text), out = '';
    for (var i = 0; i < str.length; i++) { var c = str.charAt(i); out += HANT_MAP[c] || c; }
    return out;
  }
  /* 繁體 옵션: 저장된 선택이 있으면 그 값, 없으면 브라우저가 대만·홍콩·마카오 중국어(zh-Hant)일 때(자동 감지, 저장 안 함)
     또는 중국어(zh) 화면에서 홍콩/중국(HK) 시장일 때 기본 켜짐 */
  var autoHant = false;
  function useHant() {
    var p = store.get('stg_hant');
    if (p === '1') return true;
    if (p === '0') return false;
    if (autoHant && state.lang === 'zh') return true;
    return state.lang === 'zh' && state.country === 'HK';
  }
  function hant(text) { return (state.lang === 'zh' && useHant() && text != null) ? toHant(text) : text; }

  function t(k, vars) {
    var s = I18N[state.lang][k];
    if (s == null) s = I18N.ko[k] || k;
    return hant(String(s).replace(/\{(\w+)\}/g, function (m, key) { return (vars && vars[key] != null) ? vars[key] : ''; }));
  }
  /* 가치 제안 · C등급 안내 · 다음 갱신 · 정렬 · 관심종목 · 통합검색 문구 (5개 언어). 기존 키는 덮어쓴다. */
  var I18N_EXT = {
    ko: {
      vp: '추세 강도·지지/저항·위험을 몇 초 만에 비교 — S 강함 · A 양호 · B 보통 · C 약함',
      asof_close: '{d} 종가 기준',
      nl_eyebrow: 'StockTier Daily',
      nl_home_title: '매일 등급이 바뀐 종목을 메일로 받아보세요.',
      nl_home_desc: '시장이 열린 날마다 한 통. 어떤 종목이 왜 바뀌었는지까지 정리해 드립니다. 무료, 언제든 해지 가능.',
      nl_home_btn: '데일리 무버 받기',
      nl_ph: '이메일 주소',
      nl_note: '구독하면 StockTier Daily 데일리 메일을 받습니다. Buttondown이 발송을 처리하며, 메일 하단에서 언제든 구독을 해지할 수 있습니다.',
      vol_low: '저변동성', vol_med: '중변동성', vol_high: '고변동성 주의',
      vp_disc: '공개 시세 기반 정량 참고치이며 투자 자문·매매 추천이 아닙니다.',
      c_note: 'C등급이 많은 것은 정상입니다 — 등급은 시장별 고정 점수 경계로 정해지며, 경계를 넘는 종목만 A·S가 됩니다.',
      next_update: '다음 갱신', your_time: '내 시간',
      sort_score: '점수', sort_chg: '등락률', sort_cap: '시가총액', x_sort: '정렬',
      watch: '관심종목', watch_add: '관심종목에 추가', watch_remove: '관심종목에서 제거',
      watch_added: '관심종목에 추가했어요', watch_removed: '관심종목에서 뺐어요',
      watch_empty: '아직 관심종목이 없어요. 종목 카드의 ☆를 누르면 여기에 모여요 — 이 기기에만 저장되고 가입은 필요 없어요.',
      watch_count: '관심종목 {n}종목',
      search_ph: '내 종목 확인하기 (예: 삼성전자, NVDA)',
      search_result: '{m}개 시장에서 {n}종목',
      search_loading: '10개 시장에서 검색 중…',
      m_hist: '분석에 사용한 거래일'
    },
    en: {
      vp: 'Compare trend strength, support/resistance levels and risk in seconds — S Strong · A Solid · B Neutral · C Weak',
      asof_close: '{d} close',
      nl_eyebrow: 'StockTier Daily',
      nl_home_title: 'Daily tier movers, in your inbox.',
      nl_home_desc: 'One email every market day: which stocks changed tier, and why it matters. Free. No spam, unsubscribe anytime.',
      nl_home_btn: 'Get the daily movers',
      nl_ph: 'you@example.com',
      nl_note: 'By subscribing you get the StockTier Daily email. Buttondown handles delivery; you can unsubscribe anytime from the link at the bottom of each email.',
      vol_low: 'Low Volatility', vol_med: 'Medium Volatility', vol_high: 'High Volatility',
      vp_disc: 'Quantitative reference from public market data — not investment advice or a recommendation.',
      c_note: 'Many C grades are normal — tiers use fixed score cut-offs per market, so only names above the cut-off reach A or S.',
      next_update: 'Next update', your_time: 'your time',
      sort_score: 'Score', sort_chg: 'Change %', sort_cap: 'Market cap', x_sort: 'Sort',
      watch: 'Watchlist', watch_add: 'Add to watchlist', watch_remove: 'Remove from watchlist',
      watch_added: 'Added to watchlist', watch_removed: 'Removed from watchlist',
      watch_empty: 'No stocks in your watchlist yet. Tap ☆ on any stock card to keep it here — saved on this device only, no sign-up.',
      watch_count: 'Watchlist · {n} stocks', watch_count1: 'Watchlist · {n} stock',
      search_ph: 'Search ticker or company',
      search_result: '{n} matches in {m} markets', search_result1: '{n} match in {m} market',
      search_loading: 'Searching 10 markets…',
      m_hist: 'Trading days analyzed'
    },
    ja: {
      vp: 'トレンド強度・支持/抵抗・リスクを数秒で比較 — S 強い · A 良好 · B 普通 · C 弱い',
      asof_close: '{d} 大引け基準',
      nl_eyebrow: 'StockTier Daily',
      nl_home_title: '毎日、ティアが変わった銘柄をメールで。',
      nl_home_desc: '市場が開いた日は毎日1通。どの銘柄がなぜ変わったかをまとめてお届けします。無料・いつでも配信停止可能。',
      nl_home_btn: 'デイリームーバーを受け取る',
      nl_ph: 'メールアドレス',
      nl_note: '登録すると StockTier Daily のメールが届きます。配信は Buttondown が行い、メール下部のリンクからいつでも配信停止できます。',
      vol_low: '低ボラティリティ', vol_med: '中ボラティリティ', vol_high: '高ボラティリティ注意',
      vp_disc: '公開相場に基づく定量参考値であり、投資助言・売買推奨ではありません。',
      c_note: 'C評価が多いのは正常です — 評価は市場別の固定スコア境界で決まり、境界を超えた銘柄だけがA・Sになります。',
      next_update: '次回更新', your_time: '端末の時間',
      sort_score: 'スコア', sort_chg: '騰落率', sort_cap: '時価総額', x_sort: '並び替え',
      watch: 'ウォッチリスト', watch_add: 'ウォッチリストに追加', watch_remove: 'ウォッチリストから削除',
      watch_added: 'ウォッチリストに追加しました', watch_removed: 'ウォッチリストから削除しました',
      watch_empty: 'ウォッチリストはまだ空です。銘柄カードの☆を押すとここに集まります — この端末にのみ保存、登録不要。',
      watch_count: 'ウォッチリスト {n}銘柄',
      search_ph: '10市場を検索：銘柄名・ティッカー',
      search_result: '{m}市場で{n}銘柄',
      search_loading: '10市場を検索中…',
      m_hist: '分析に使用した営業日'
    },
    zh: {
      vp: '几秒对比趋势强度、支撑阻力与风险 — S 强 · A 良好 · B 中性 · C 弱',
      asof_close: '截至 {d} 收盘',
      nl_eyebrow: 'StockTier Daily',
      nl_home_title: '每天把等级变动的标的发到你的邮箱。',
      nl_home_desc: '每个交易日一封：哪些标的变了等级、为什么。免费，随时可退订。',
      nl_home_btn: '获取每日异动',
      nl_ph: '邮箱地址',
      nl_note: '订阅后将收到 StockTier Daily 邮件，由 Buttondown 负责发送；可随时通过邮件底部的链接退订。',
      vol_low: '低波动', vol_med: '中等波动', vol_high: '高波动注意',
      vp_disc: '基于公开行情的量化参考值，不构成投资建议或买卖推荐。',
      c_note: 'C 级偏多属于正常 — 等级按各市场固定分数门槛划分，只有超过门槛的标的才进入 A/S。',
      next_update: '下次更新', your_time: '你的时间',
      sort_score: '分数', sort_chg: '涨跌幅', sort_cap: '总市值', x_sort: '排序',
      watch: '自选', watch_add: '加入自选', watch_remove: '移出自选',
      watch_added: '已加入自选', watch_removed: '已移出自选',
      watch_empty: '自选列表还是空的。点击任意标的卡片上的 ☆ 就会收集到这里 — 仅保存在本设备，无需注册。',
      watch_count: '自选 {n} 只',
      search_ph: '搜索10个市场：名称或代码',
      search_result: '{m}个市场共 {n} 只',
      search_loading: '正在搜索10个市场…',
      m_hist: '分析所用交易日'
    },
    id: {
      vp: 'Bandingkan kekuatan tren, support/resistance, dan risiko dalam hitungan detik — S Kuat · A Baik · B Netral · C Lemah',
      asof_close: 'Penutupan {d}',
      nl_eyebrow: 'StockTier Daily',
      nl_home_title: 'Penggerak tier harian, di inbox Anda.',
      nl_home_desc: 'Satu email setiap hari pasar: saham mana yang berubah tier dan mengapa. Gratis, tanpa spam, bisa berhenti kapan saja.',
      nl_home_btn: 'Dapatkan penggerak harian',
      nl_ph: 'alamat email',
      nl_note: 'Dengan mendaftar Anda menerima email StockTier Daily. Pengiriman ditangani Buttondown; Anda bisa berhenti kapan saja lewat tautan di bagian bawah email.',
      vol_low: 'Volatilitas Rendah', vol_med: 'Volatilitas Sedang', vol_high: 'Volatilitas Tinggi',
      vp_disc: 'Referensi kuantitatif dari data pasar publik — bukan nasihat investasi.',
      c_note: 'Banyak tier C itu normal — tier memakai batas skor tetap per pasar, hanya saham di atas batas yang mencapai A atau S.',
      next_update: 'Pembaruan berikutnya', your_time: 'waktu Anda',
      sort_score: 'Skor', sort_chg: '% Ubah', sort_cap: 'Kap. pasar', x_sort: 'Urutkan',
      watch: 'Daftar pantau', watch_add: 'Tambah ke daftar pantau', watch_remove: 'Hapus dari daftar pantau',
      watch_added: 'Ditambahkan ke daftar pantau', watch_removed: 'Dihapus dari daftar pantau',
      watch_empty: 'Daftar pantau masih kosong. Ketuk ☆ pada kartu saham untuk menyimpannya di sini — tersimpan hanya di perangkat ini, tanpa daftar.',
      watch_count: 'Daftar pantau · {n} saham',
      search_ph: 'Cari di 10 pasar: nama atau ticker',
      search_result: '{n} hasil di {m} pasar',
      search_loading: 'Mencari di 10 pasar…',
      m_hist: 'Hari perdagangan yang dianalisis'
    }
  };
  Object.keys(I18N_EXT).forEach(function (lg) { if (!I18N[lg]) return; for (var k in I18N_EXT[lg]) I18N[lg][k] = I18N_EXT[lg][k]; });
  /* 대만(TW) 종목 현지 중국어명 — TWSE 공식 종목 약칭(2026-12-26 기준). 검색·중국어 화면 표시에 사용. */
  var TW_ZH = { '2382.TW':'廣達', '6669.TW':'緯穎', '2379.TW':'瑞昱', '2395.TW':'研華', '2207.TW':'和泰車', '2317.TW':'鴻海', '2618.TW':'長榮航', '2412.TW':'中華電', '2609.TW':'陽明', '2615.TW':'萬海', '2354.TW':'鴻準', '2357.TW':'華碩', '2377.TW':'微星', '2324.TW':'仁寶', '3443.TW':'創意', '3661.TW':'世芯-KY', '2881.TW':'富邦金', '2603.TW':'長榮', '6505.TW':'台塑化', '3045.TW':'台灣大', '2880.TW':'華南金', '2330.TW':'台積電', '2886.TW':'兆豐金', '1301.TW':'台塑', '1326.TW':'台化', '1101.TW':'台泥', '2408.TW':'南亞科', '4904.TW':'遠傳', '1303.TW':'南亞', '3034.TW':'聯詠', '5871.TW':'中租-KY', '2356.TW':'英業達', '2887.TW':'台新新光金', '2883.TW':'凱基金', '3711.TW':'日月光投控', '2882.TW':'國泰金', '2891.TW':'中信金', '2884.TW':'玉山金', '1216.TW':'統一', '2912.TW':'統一超', '2345.TW':'智邦', '3008.TW':'大立光', '3231.TW':'緯創', '2308.TW':'台達電', '2002.TW':'中鋼', '2303.TW':'聯電', '6239.TW':'力成', '2890.TW':'永豐金', '3017.TW':'奇鋐', '2801.TW':'彰銀', '2454.TW':'聯發科', '2383.TW':'台光電', '2885.TW':'元大金', '2892.TW':'第一金', '5880.TW':'合庫金' };
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var LANG_NAME = { ko: '한국어', en: 'English', ja: '日本語', zh: '简体中文', id: 'Bahasa Indonesia' };
  function L() { return state.lang === 'en'; }
  /* EN mode uses the US convention (gain green / loss red); other languages keep gain red / loss blue. */
  function chgColors() { return state.lang === 'en' ? { up: '#22C55E', down: '#EF4444', flat: '#94A3B8' } : { up: '#F6465D', down: '#4DA3FF', flat: '#94A3B8' }; }
  /* 한국어 페이지 업종·섹터 표기 — 영문 라벨(Technology · Semiconductors 등) 한국어 변환 */
  var KO_SECTOR = {"Technology":"기술","Communication Services":"커뮤니케이션 서비스","Consumer Cyclical":"경기소비재","Consumer Defensive":"필수소비재","Financial Services":"금융","Healthcare":"헬스케어","Industrials":"산업재","Energy":"에너지","Basic Materials":"소재","Real Estate":"부동산","Utilities":"유틸리티","Leveraged ETF":"레버리지 ETF","Inverse ETF":"인버스 ETF","Index / Dividend / Sector ETF":"지수·배당·섹터 ETF","US Stock":"미국 주식","US equity":"미국 주식"};
  var KO_INDUSTRY = {"Advertising Agencies":"광고대행","Aerospace & Defense":"항공우주·방산","Agricultural Inputs":"농업 투입재","Air Freight & Logistics":"항공화물·물류","Airlines":"항공사","Airports & Air Services":"공항·항공 서비스","Aluminum":"알루미늄","Apparel Retail":"의류 소매","Asset Management":"자산운용","Auto & Truck Dealerships":"자동차·트럭 딜러","Auto Manufacturers":"자동차 제조","Auto Parts":"자동차 부품","Automobiles":"자동차","Banks":"은행","Banks - Diversified":"종합 은행","Banks - Regional":"지방 은행","Beverages - Brewers":"주류(맥주)","Beverages - Non-Alcoholic":"무알코올 음료","Biotechnology":"바이오테크","Broadcasting":"방송","Building Materials":"건축자재","Building Products & Equipment":"건축 제품·설비","Capital Markets":"자본시장","Chemicals":"화학","Coking Coal":"원료탄","Commercial Services & Supplies":"상업 서비스·소모품","Communication Equipment":"통신 장비","Communications Equipment":"통신 장비","Computer Hardware":"컴퓨터 하드웨어","Conglomerates":"복합기업","Construction & Engineering":"건설·엔지니어링","Consumer Electronics":"소비자 전자제품","Cosmetics":"화장품","Credit Services":"신용 서비스","Department Stores":"백화점","Diagnostics & Research":"진단·연구","Discount Stores":"할인점","Diversified Telecommunication Services":"종합 통신 서비스","Drug Manufacturers - General":"제약 (종합)","Drug Manufacturers - Specialty & Generic":"제약 (전문·제네릭)","Electrical Equipment":"전기 장비","Electrical Equipment & Parts":"전기 장비·부품","Electrical Products":"전기 제품","Electronic Components":"전자 부품","Electronic Equipment & Instruments":"전자 장비·계측기","Electronic Gaming & Multimedia":"전자 게임·멀티미디어","Electronics & Computer Distribution":"전자·컴퓨터 유통","Engineering & Construction":"엔지니어링·건설","Entertainment":"엔터테인먼트","Farm & Heavy Construction Machinery":"농기계·중장비","Farm Products":"농산물","Financial Conglomerates":"금융 복합기업","Financial Data & Stock Exchanges":"금융 데이터·거래소","Food Products":"식품","Footwear & Accessories":"신발·액세서리","Furnishings, Fixtures & Appliances":"가구·비품·가전","Gambling":"카지노·도박","Gold":"금","Grocery Stores":"식료품점","Health Care Technology":"헬스케어 기술","Health Information Services":"의료 정보 서비스","Healthcare Plans":"건강보험","Home Improvement Retail":"홈인테리어 소매","Household & Personal Products":"생활용품·개인용품","IT Services":"IT 서비스","Industrial Distribution":"산업재 유통","Industrials Conglomerates":"산업재 복합기업","Information Technology Services":"정보기술 서비스","Infrastructure Operations":"인프라 운영","Insurance - Diversified":"종합 보험","Insurance - Life":"생명보험","Insurance - Property & Casualty":"손해보험","Insurance - Reinsurance":"재보험","Interactive Media & Services":"인터랙티브 미디어·서비스","Internet Content & Information":"인터넷 콘텐츠·정보","Internet Retail":"인터넷 소매","Leisure":"레저","Life Insurance":"생명보험","Life Sciences Tools & Services":"생명과학 도구·서비스","Luxury Goods":"명품","Machinery":"기계","Marine Shipping":"해운","Medical Care Facilities":"의료기관","Medical Devices":"의료기기","Medical Instruments & Supplies":"의료 기기·용품","Nonferrous Metals":"비철금속","Oil & Gas E&P":"석유·가스 탐사·생산","Oil & Gas Integrated":"석유·가스 통합","Oil & Gas Midstream":"석유·가스 미드스트림","Oil & Gas Refining & Marketing":"석유·가스 정제·판매","Oil, Gas & Consumable Fuels":"석유·가스·연료","Other Industrial Metals & Mining":"기타 산업용 금속·광업","Other Precious Metals & Mining":"기타 귀금속·광업","Packaged Foods":"포장식품","Pharmaceutical Retailers":"제약 소매","Pharmaceuticals":"제약","Property & Casualty Insurance":"손해보험","REIT - Diversified":"REIT (복합)","REIT - Retail":"REIT (리테일)","Railroads":"철도","Real Estate - Development":"부동산 개발","Real Estate - Diversified":"부동산 (복합)","Real Estate Services":"부동산 서비스","Restaurants":"레스토랑","Scientific & Technical Instruments":"과학·기술 계측기","Semiconductor Equipment & Materials":"반도체 장비·소재","Semiconductors":"반도체","Semiconductors & Semiconductor Equipment":"반도체·반도체 장비","Shipbuilding":"조선","Software":"소프트웨어","Software - Application":"소프트웨어 (애플리케이션)","Software - Infrastructure":"소프트웨어 (인프라)","Specialty Business Services":"전문 비즈니스 서비스","Specialty Chemicals":"특수 화학","Specialty Industrial Machinery":"특수 산업기계","Specialty Retail":"전문 소매","Steel":"철강","Telecom Services":"통신 서비스","Thermal Coal":"발전용 유연탄","Tobacco":"담배","Travel Services":"여행 서비스","Uranium":"우라늄","Utilities - Diversified":"종합 유틸리티","Utilities - Independent Power Producers":"민자 발전","Utilities - Regulated Electric":"규제 전력","Utilities - Renewable":"재생에너지","Venture Capital":"벤처캐피털","Waste Management":"폐기물 관리","Wireless Telecommunication Services":"무선 통신 서비스"};
  function koTrTerm(key, v) {
    var t = String(v == null ? '' : v); if (!t) return t;
    if (key.indexOf('sector') === 0) return KO_SECTOR[t] || t;
    if (key.indexOf('industry') === 0) return KO_INDUSTRY[t] || KO_SECTOR[t] || t;
    return t;
  }
  function langField(o, key) {
    if (!o) return '';
    if (state.lang === 'ko') return hant(koTrTerm(key, o[key]));
    var v = o[key + '_' + state.lang];
    if (v != null && v !== '') return hant(v);
    return hant(o[key + '_en'] || o[key] || '');
  }
  /* 저항 기준 문구를 정량 연구 톤으로 바꿔 표시 (데이터 원문 '종가 +10% 목표' 등 -> '연구 기준 상단 (종가 +10%)') */
  function cleanBasis(txt) {
    var v = String(txt == null ? '' : txt);
    v = v.replace('종가 +10% 목표', '종가 +10% 기준 상단');
    v = v.replace('+10% target from close', '+10% upper reference from close');
    v = v.replace('終値比 +10% 目標', '終値比 +10% 上値参考');
    v = v.replace('较收盘价 +10% 目标', '较收盘价 +10% 上方参考');
    v = v.replace('Target +10% dari harga penutupan', 'Batas atas referensi +10% dari penutupan');
    /* 고정 ±10% 브래킷을 '손익비 1.00'으로 소개하던 옛 문구 → 기준가 대비 ±10% 참조 구간으로 정직 표기 */
    v = v.replace(/\(손익비 [\d.]+\)/, '(기준가 대비 ±10% 참조 구간)');
    v = v.replace(/（リスクリワード [\d.]+）/, '（終値比 ±10% 参考レンジ）');
    v = v.replace(/（盈亏比 [\d.]+）/, '（较收盘价 ±10% 参考区间）');
    v = v.replace(/ \(R\/R [\d.]+\)/, state.lang === 'id' ? ' (rentang referensi ±10% dari penutupan)' : ' (±10% reference band from close)');
    return v;
  }
  function langList(s, key) {
    var v = s[key + '_' + state.lang];
    var arr;
    if (v && Object.prototype.toString.call(v) === '[object Array]') arr = v;
    else if (state.lang === 'ko') arr = s[key] || [];
    else arr = s[key + '_en'] || s[key] || [];
    return (state.lang === 'zh' && useHant()) ? arr.map(function (x) { return toHant(x); }) : arr;
  }
  function nmOf(x) {
    if (!x) return '';
    if (state.lang === 'ko') return x.name_ko || x.name || x.name_en || '';
    if (state.lang === 'en') return x.name_en || x.name || '';
    if (state.lang === 'zh' && TW_ZH[x.ticker] && (x.market_key === 'TW' || String(x.ticker).slice(-3) === '.TW')) return hant(TW_ZH[x.ticker]);
    return hant(x['name_' + state.lang] || x.name_en || x.name || '');
  }

  /* ================= state ================= */
  /* Default first screen: market + language.
     Market priority: 1) ?market= URL query (init) 2) user's saved market (localStorage 'stg_market', legacy 'stg_country')
     3) Cloudflare GeoIP country (<meta name="cf-country"> injected by worker.js on /) 4) browser navigator.languages
     5) device timezone 6) US fallback. 자동 감지는 저장하지 않는다 — 시장 탭을 직접 누른 선택만 저장한다.
     Language priority: 1) ?lang= URL query 2) saved localStorage 'stg_lang' 3) browser navigator.languages 4) EN fallback.
     브라우저 언어 자동 감지도 localStorage('stg_lang')에 쓰지 않는다 — 언어 버튼을 직접 누른 선택(setLang)만 저장한다. */
  var DEFAULT_LOCALE = { country: 'US', lang: 'en' };
  var MARKET_BY_CC = { US: 'US', KR: 'KR', JP: 'JP', HK: 'HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', ID: 'ID' };
  var EU_CC = ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU','MT','NL','PL','PT','RO','SK','SI','ES','SE','GB','CH','NO'];
  function marketForCountry(cc) {
    var c = String(cc || '').toUpperCase();
    if (!/^[A-Z]{2}$/.test(c)) return '';
    if (MARKET_BY_CC[c]) return MARKET_BY_CC[c];
    if (EU_CC.indexOf(c) >= 0) return 'EU';
    return '';
  }
  function detectGeoMarket() {
    var cc = '';
    try {
      var meta = document.querySelector('meta[name="cf-country"]');
      if (meta) cc = meta.getAttribute('content') || '';
      if (!cc) { var ck = /(?:^|;\s*)st_cc=([A-Za-z]{2})/.exec(document.cookie || ''); if (ck) cc = ck[1]; }
    } catch (e) {}
    return marketForCountry(cc);
  }
  var EU_LANGS = { de:1, fr:1, nl:1, da:1, sv:1, it:1, es:1, pt:1, pl:1, cs:1, sk:1, hu:1, ro:1, bg:1, hr:1, sl:1, lt:1, lv:1, et:1, fi:1, el:1, ga:1, mt:1, lb:1, no:1, is:1 };
  var IN_LANGS = { hi:1, ta:1, te:1, mr:1, bn:1, gu:1, kn:1, ml:1, pa:1, ur:1 };
  function marketForLocale(raw) {
    var tag = String(raw || '').toLowerCase().replace(/_/g, '-');
    if (!tag) return '';
    var parts = tag.split('-'), pri = parts[0], reg = parts[1] || '';
    if (pri === 'ko') return 'KR';
    if (pri === 'ja') return 'JP';
    if (pri === 'id' || pri === 'in') return 'ID';
    if (pri === 'zh') {
      if (reg === 'tw' || reg === 'hant') return 'TW';
      return 'HK';   /* zh-HK / zh-MO / zh-CN / zh-SG / zh-Hans → CN/HK 시장 */
    }
    if (pri === 'fr' && reg === 'ca') return 'CA';
    if (IN_LANGS[pri]) return 'IN';
    /* 스페인어·포르투갈어권 미주 국가는 EU 로 단정하지 않고 불명확 처리(시간대·기본값으로 폴백) */
    if (pri === 'es' && /^(mx|ar|co|cl|pe|ve|ec|gt|cu|bo|do|hn|py|sv|ni|cr|pa|uy|pr)$/.test(reg)) return '';
    if (pri === 'pt' && reg === 'br') return '';
    if (pri === 'en') {
      if (reg === 'au') return 'AU';
      if (reg === 'ca') return 'CA';
      if (reg === 'in') return 'IN';
      if (reg === 'gb' || reg === 'ie') return 'EU';
      if (reg === 'hk') return 'HK';
      if (reg === 'sg') return '';
      return 'US';
    }
    if (EU_LANGS[pri]) return 'EU';
    return '';
  }
  function detectBrowserMarket() {
    var list = [];
    try {
      if (navigator.languages && navigator.languages.length) list = Array.prototype.slice.call(navigator.languages);
      else if (navigator.language) list = [navigator.language];
    } catch (e) {}
    for (var i = 0; i < list.length; i++) {
      var mk = marketForLocale(list[i]);
      if (mk) return mk;
    }
    return '';
  }
  function detectTimezoneMarket() {
    var tz = '';
    try { tz = (typeof Intl !== 'undefined' && Intl.DateTimeFormat) ? (Intl.DateTimeFormat().resolvedOptions().timeZone || '') : ''; } catch (e) {}
    if (!tz) return '';
    if (/^Australia\//.test(tz)) return 'AU';
    if (tz === 'Asia/Seoul') return 'KR';
    if (tz === 'Asia/Tokyo') return 'JP';
    if (/^Asia\/(Hong_Kong|Macau)$/.test(tz)) return 'HK';
    if (tz === 'Asia/Taipei') return 'TW';
    if (/^Asia\/(Kolkata|Calcutta)$/.test(tz)) return 'IN';
    if (/^Asia\/(Jakarta|Pontianak|Makassar|Jayapura)$/.test(tz)) return 'ID';
    if (/^(Europe\/|Atlantic\/(Canary|Faroe|Madeira|Reykjavik)|Africa\/Ceuta)/.test(tz)) return 'EU';
    if (/^America\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Moncton|Blanc-Sablon|Goose_Bay|Iqaluit|Coral_Harbour|Atikokan|Thunder_Bay|Nipigon|Rainy_River|Resolute|Rankin_Inlet|Cambridge_Bay|Yellowknife|Inuvik|Dawson_Creek|Creston|Fort_Nelson|Whitehorse)/.test(tz)) return 'CA';
    if (/^(America\/|Pacific\/|US\/)/.test(tz)) return 'US';
    return '';
  }
  function detectBrowserLocale() {
    var list = [];
    try {
      if (navigator.languages && navigator.languages.length) list = Array.prototype.slice.call(navigator.languages);
      else if (navigator.language) list = [navigator.language];
    } catch (e) {}
    for (var i = 0; i < list.length; i++) {
      var tag = String(list[i] || '').toLowerCase().replace(/_/g, '-');
      if (!tag) continue;
      var pri = tag.split('-')[0];
      if (pri === 'ko') return { lang: 'ko', hant: false };
      if (pri === 'ja') return { lang: 'ja', hant: false };
      if (pri === 'id' || pri === 'in') return { lang: 'id', hant: false };   /* 구형 Android WebView 는 인도네시아어를 in 으로 보고 */
      if (pri === 'zh') return { lang: 'zh', hant: /^zh-(hant|tw|hk|mo)(-|$)/.test(tag) };
      if (pri === 'en') return { lang: 'en', hant: false };
    }
    return { lang: DEFAULT_LOCALE.lang, hant: false };
  }
  var sMarket = String(store.get('stg_market') || store.get('stg_country') || '').toUpperCase();
  var sLang = store.get('stg_lang');
  var browserLoc = detectBrowserLocale();
  var hasSavedLang = LANGS.indexOf(sLang) >= 0;
  var autoMarket = detectGeoMarket() || detectBrowserMarket() || detectTimezoneMarket() || DEFAULT_LOCALE.country;
  if (ORDER.indexOf(autoMarket) < 0) autoMarket = ORDER.indexOf(DEFAULT_LOCALE.country) >= 0 ? DEFAULT_LOCALE.country : ORDER[0];
  var initCountry = (sMarket && ORDER.indexOf(sMarket) >= 0) ? sMarket : autoMarket;
  var initLang = hasSavedLang ? sLang : DEFAULT_LOCALE.lang;
  autoHant = !!browserLoc.hant;
  var state = {
    country: initCountry,
    lang: initLang,
    grade: 'ALL', q: '',
    sort: (store.get('stg_sort') === 'chg' || store.get('stg_sort') === 'score') ? store.get('stg_sort') : 'cap',
    watchOnly: false, viewList: null, viewLoading: false,
    open: { S: true, A: true, B: false, C: false },
    emptyOpen: {},
    detail: null
  };
  /* 관심종목 — localStorage("stg_watch")에 "MK:TICKER" 목록으로 저장 (가입 없음, 기기에만) */
  var WATCH = {};
  (function () { var arr = store.getJSON('stg_watch', []); if (Object.prototype.toString.call(arr) === '[object Array]') arr.forEach(function (k) { WATCH[k] = 1; }); })();
  function saveWatch() { store.setJSON('stg_watch', Object.keys(WATCH)); }
  function wkey(mk, tk) { return mk + ':' + tk; }
  function isWatched(mk, tk) { return !!WATCH[wkey(mk, tk)]; }
  function watchCount() { return Object.keys(WATCH).length; }
  if (ORDER.indexOf(state.country) < 0) state.country = ORDER[0];
  if (LANGS.indexOf(state.lang) < 0) state.lang = 'en';
  try {
    var sv = JSON.parse(store.sget('stg_view') || 'null');
    if (sv) { if (sv.grade) state.grade = sv.grade; if (sv.open) { for (var k in sv.open) state.open[k] = !!sv.open[k]; } }
  } catch (e) {}
  function saveView() { store.sset('stg_view', JSON.stringify({ grade: state.grade, open: state.open })); }

  /* ================= helpers ================= */
  function $(id) { return document.getElementById(id); }
  function esc(s) { var out = String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); return (state.lang === 'zh' && useHant()) ? toHant(out) : out; }
  function group3(n) { var v = Math.round(Number(n)); return String(Math.abs(v)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  /* EN 화면 — 미국식 날짜 표기(Dec 29, 2026)와 미국 동부시간(ET) */
  var US_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function usDate(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(iso || ''));
    if (!m) return String(iso || '');
    return US_MONTHS[Number(m[2]) - 1] + ' ' + Number(m[3]) + ', ' + m[1];
  }
  function fmtDate(iso) { return state.lang === 'en' ? usDate(iso) : String(iso || ''); }
  function fmtTimeInTZ(d, tz) {
    try {
      var parts = new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(d);
      var hh = '', mm = '';
      for (var i = 0; i < parts.length; i++) { if (parts[i].type === 'hour') hh = parts[i].value; if (parts[i].type === 'minute') mm = parts[i].value; }
      return hh + ':' + mm;
    } catch (e) {
      var u = new Date(d.getTime() - 5 * 3600 * 1000);
      return (u.getUTCHours() < 10 ? '0' : '') + u.getUTCHours() + ':' + (u.getUTCMinutes() < 10 ? '0' : '') + u.getUTCMinutes();
    }
  }
  /* EN 화면 — 미국식 12시간제 시각 (예: 5:30 PM) */
  function fmtTime12InTZ(d, tz) {
    try {
      var s = new Intl.DateTimeFormat('en-US', { timeZone: tz, hour: 'numeric', minute: '2-digit', hour12: true }).format(d);
      return s.replace(/[\u00a0\u202f]/g, ' ').toUpperCase();
    } catch (e) {
      var u = new Date(d.getTime() - 5 * 3600 * 1000);
      var h = u.getUTCHours(), ap = h >= 12 ? 'PM' : 'AM', h12 = h % 12; if (h12 === 0) h12 = 12;
      return h12 + ':' + (u.getUTCMinutes() < 10 ? '0' : '') + u.getUTCMinutes() + ' ' + ap;
    }
  }
  function latestMarketDate() {
    var mx = '';
    ORDER.forEach(function (k) { var d = (META.markets[k] || {}).base_date; if (d && d > mx) mx = d; });
    return mx;
  }
  function dayDiff(a, b) {
    try { return Math.round((Date.parse(a + 'T00:00:00Z') - Date.parse(b + 'T00:00:00Z')) / 86400000); } catch (e) { return 0; }
  }
  /* 직전 거래일 대비 2일 이상 지연(휴장 등)된 시장 — 기준일 옆 짧은 배지 */
  function renderDelayBadge(m) {
    var el = $('asOfDelay'); if (!el) return;
    var b = m && m.base_date, latest = latestMarketDate();
    var n = (b && latest) ? dayDiff(latest, b) : 0;
    if (n < 2) { el.hidden = true; el.textContent = ''; return; }
    el.hidden = false;
    el.textContent = t('delay_badge', { n: n });
    el.title = t('delay_tip', { n: n, d: fmtDate(latest) });
  }
  function dec(n, d) { var v = Number(n); if (!isFinite(v)) return '-'; return v.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  /* 통화별 표시 — 신규 6개국(TWD·INR·CAD·AUD·IDR) + 유럽 종목별 통화(EUR·GBP·CHF·DKK·SEK·NOK) */
  var CUR = {
    USD: { sym: '$', d: 2 }, HKD: { sym: 'HK$', d: 2 }, JPY: { sym: '¥', d: 0 },
    TWD: { sym: 'NT$', d: 2 }, INR: { sym: '₹', d: 2 }, CAD: { sym: 'C$', d: 2 }, AUD: { sym: 'A$', d: 2 },
    IDR: { sym: 'Rp', d: 0, sp: 1 }, EUR: { sym: '€', d: 2 }, GBP: { sym: '£', d: 2 },
    CHF: { sym: 'CHF', d: 2, sp: 1 }, DKK: { sym: 'kr', d: 2, sp: 1 }, SEK: { sym: 'kr', d: 2, sp: 1 }, NOK: { sym: 'kr', d: 2, sp: 1 }
  };
  function symPre(cur) { var m = CUR[cur]; return m ? (m.sp ? m.sym + ' ' : m.sym) : '$'; }
  function price(v, cur, decs) {
    if (v == null) return '-';
    if (cur === 'KRW' || !cur) {
      var dk = (decs != null) ? decs : 0;
      if (state.lang !== 'ko') return '₩' + (dk ? dec(v, dk) : group3(v));
      return (dk ? dec(v, dk) : group3(v)) + '원';
    }
    var cm = CUR[cur];
    if (!cm) return '$' + dec(v, 2);
    var d = (decs != null) ? decs : cm.d;
    return symPre(cur) + (d ? dec(v, d) : group3(v));
  }
  function signedMoney(v, cur) {
    if (v == null) return '-';
    var sgn = v > 0 ? '+' : (v < 0 ? '-' : '');
    if (cur === 'KRW' || !cur) return sgn + (state.lang !== 'ko' ? '₩' : '') + group3(Math.abs(v)) + (state.lang !== 'ko' ? '' : '원');
    var cm = CUR[cur];
    if (!cm) return sgn + '$' + dec(Math.abs(v), 2);
    return sgn + symPre(cur) + (cm.d ? dec(Math.abs(v), cm.d) : group3(Math.abs(v)));
  }
  function shortPrice(v, cur) {
    if (v == null) return '-';
    v = Number(v);
    if (cur !== 'KRW' && CUR[cur]) {
      var cm = CUR[cur];
      if (v >= 1e12) return symPre(cur) + (v / 1e12).toFixed(1).replace(/\.0$/, '') + 'T';
      if (v >= 1e9) return symPre(cur) + (v / 1e9).toFixed(1).replace(/\.0$/, '') + 'B';
      if (v >= 1e6) return symPre(cur) + (v / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
      return price(v, cur);
    }
    if (cur === 'JPY') {
      if (state.lang === 'en') return v >= 1e6 ? '¥' + (v / 1e6).toFixed(1).replace(/\.0$/, '') + 'M' : (v >= 1000 ? '¥' + (v / 1000).toFixed(1).replace(/\.0$/, '') + 'K' : '¥' + group3(v));
      return v >= 10000 ? '¥' + (v / 10000).toFixed(1).replace(/\.0$/, '') + '万' : '¥' + group3(v);
    }
    /* KRW — KO: 만원·억원 / EN: ₩170K·₩1.2B / JA·ZH: ₩+숫자 */
    if (state.lang === 'ko') {
      if (v >= 1e8) return (v / 1e8).toFixed(1).replace(/\.0$/, '') + '억원';
      if (v >= 1e4) return (v / 1e4).toFixed(1).replace(/\.0$/, '') + '만원';
      return group3(v) + '원';
    }
    if (state.lang === 'en') {
      if (v >= 1e12) return '₩' + (v / 1e12).toFixed(1).replace(/\.0$/, '') + 'T';
      if (v >= 1e9) return '₩' + (v / 1e9).toFixed(1).replace(/\.0$/, '') + 'B';
      if (v >= 1e6) return '₩' + (v / 1e6).toFixed(1).replace(/\.0$/, '') + 'M';
      if (v >= 1e3) return '₩' + (v / 1e3).toFixed(1).replace(/\.0$/, '') + 'K';
      return '₩' + group3(v);
    }
    if (v >= 1e8) return '₩' + (v / 1e8).toFixed(1).replace(/\.0$/, '') + (state.lang === 'zh' ? '亿' : '億');
    if (v >= 1e4) return '₩' + (v / 1e4).toFixed(1).replace(/\.0$/, '') + '万';
    return '₩' + group3(v);
  }
  function isSingleSupport(lv) { return Math.round(Number(lv.support_min)) === Math.round(Number(lv.support_max)); }
  /* 지지 참고대 — 상단 저항·하방 이탈과 동일한 풀 통화 표기. 구간이면 [하단, ~상단] 2줄 */
  function supportLines(lv, cur) {
    if (isSingleSupport(lv)) return [price(lv.support_min, cur)];
    return [price(lv.support_min, cur), '~' + price(lv.support_max, cur)];
  }
  function pct1(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(1) + '%'; }
  function pctClose(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(Math.abs(n) < 0.1 ? 2 : 1) + '%'; }
  function signedPct(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(2) + '%'; }
  function bigMoney(v, cur) {
    if (v == null) return '-';
    v = Number(v);
    if (cur !== 'KRW' && CUR[cur]) {
      var pre = symPre(cur), cd = CUR[cur].d;
      if (v >= 1e12) return pre + (v / 1e12).toFixed(2) + 'T';
      if (v >= 1e9) return pre + (v / 1e9).toFixed(1) + 'B';
      if (v >= 1e6) return pre + (v / 1e6).toFixed(1) + 'M';
      return pre + (cd ? dec(v, cd) : group3(v));
    }
    var eok = v / 1e8;
    if (state.lang === 'en') {
      if (v >= 1e12) return '₩' + (v / 1e12).toFixed(2) + 'T';
      if (v >= 1e9) return '₩' + (v / 1e9).toFixed(1) + 'B';
      if (v >= 1e6) return '₩' + (v / 1e6).toFixed(1) + 'M';
      return '₩' + group3(v);
    }
    if (eok >= 10000) return (eok / 10000).toFixed(1).replace(/\.0$/, '') + (state.lang === 'ko' ? '조' : (state.lang === 'zh' ? '万亿' : '兆'));
    return group3(Math.round(eok)) + (state.lang === 'ko' ? '억' : (state.lang === 'zh' ? '亿' : '億'));
  }
  function pct(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(2) + '%'; }
  function fnum(v, d) { if (v == null || !isFinite(Number(v))) return '-'; var n = Number(v); return (n > 0 && d >= 0 ? '' : '') + n.toFixed(d == null ? 2 : d); }
  function fmtPp(v) { var n = Number(v); return (n > 0 ? '+' : '') + n.toFixed(1) + '%p'; }
  function cls(v) { return v > 0 ? 'up' : (v < 0 ? 'down' : 'flat'); }
  function arrow(v) { return v > 0 ? '▲' : (v < 0 ? '▼' : ''); }
  function gRank(g) { return ({ S: 3, A: 2, B: 1, C: 0 })[g] || 0; }
  function nm(s) { return nmOf(s); }
  function secNm(s) {
    if (state.lang === 'ko') return koTrTerm('sector', s.sector || '') || koTrTerm('industry', s.industry || '');
    return langField(s, 'sector') || langField(s, 'industry') || '';
  }
  function th(s) { return langField(s, 'theme') || s.theme || ''; }
  function st(o, key) { return langField(o, key); }
  function fmtScore(v) { return (Math.round(v * 10) / 10).toString(); }
  var toastTimer = null;
  function toast(msg) { var el = $('toast'); el.textContent = msg; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200); }
  function curMeta() { return META.markets[state.country]; }
  function curStocks() { return (MKTS[state.country] || {}).stocks || []; }
  function curMovers() { return (MKTS[state.country] || {}).tier_movers || []; }

  function gradeTheme(g) { var arr = (META.markets[state.country].grade_scale || []).filter(function (x) { return x.grade === g; }); return arr.length ? (langField(arr[0], 'theme') || arr[0].theme) : ''; }
  function tvShort(f) { var x = st(f, 'tv_state'); var parts = String(x).split('— '); return parts.length > 1 ? parts[parts.length - 1] : x; }
  var AXIS_L = {
    ko: { trend: '추세·위치', rs: '상대강도', flow_kr: '수급·거래량', flow_vol: '거래대금·자금유입', momentum: '모멘텀', value: '가치', s_trend: '추세', s_rs: '상대강도', s_flow: '수급', s_momentum: '모멘텀', s_value: '가치' },
    en: { trend: 'Trend & position', rs: 'Relative strength', flow_kr: 'Volume & Flow', flow_vol: 'Volume & Flow', momentum: 'Momentum', value: 'Valuation', s_trend: 'Trend', s_rs: 'RS', s_flow: 'Volume & Flow', s_momentum: 'Mom.', s_value: 'Valuation' },
    ja: { trend: 'トレンド・位置', rs: '相対強度', flow_kr: '需給・出来高', flow_vol: '売買代金・資金流入', momentum: 'モメンタム', value: 'バリュエーション', s_trend: 'トレンド', s_rs: '相対強度', s_flow: '需給', s_momentum: 'モメンタム', s_value: 'バリュエーション' },
    zh: { trend: '趋势·位置', rs: '相对强度', flow_kr: '资金·成交量', flow_vol: '成交额·资金流向', momentum: '动量', value: '估值', s_trend: '趋势', s_rs: '相对强度', s_flow: '资金', s_momentum: '动量', s_value: '估值' },
    id: { trend: 'Tren & posisi', rs: 'Kekuatan relatif', flow_kr: 'Arus & volume', flow_vol: 'Volume & Arus', momentum: 'Momentum', value: 'Valuasi', s_trend: 'Tren', s_rs: 'RS', s_flow: 'Arus', s_momentum: 'Mom.', s_value: 'Valuasi' }
  };
  var V8_AXIS_L = {
    ko: { abv200: '200일선 위', pos250: '250일 범위 위치', a50: '50일선 > 200일선', vr5: '5/20일 거래량 비율', tvt: '5/20일 거래대금 추세', dayvol: '당일 거래량 비율',
      s_abv200: '200일선', s_pos250: '250일 위치', s_a50: '50>200', s_vr5: '거래량', s_tvt: '거래대금', s_dayvol: '당일 거래량' },
    en: { abv200: 'Above 200-day MA', pos250: '250-day range position', a50: '50-day MA > 200-day MA', vr5: '5d/20d volume ratio', tvt: '5d/20d turnover trend', dayvol: "Today's volume ratio",
      s_abv200: '200D MA', s_pos250: '250D pos', s_a50: '50>200', s_vr5: 'Volume', s_tvt: 'Turnover', s_dayvol: 'Today vol' },
    ja: { abv200: '200日線の上', pos250: '250日レンジ内位置', a50: '50日線 > 200日線', vr5: '5/20日出来高比', tvt: '5/20日売買代金トレンド', dayvol: '当日出来高比',
      s_abv200: '200日線', s_pos250: '250日位置', s_a50: '50>200', s_vr5: '出来高', s_tvt: '売買代金', s_dayvol: '当日出来高' },
    zh: { abv200: '200日均线上方', pos250: '250日区间内位置', a50: '50日均线 > 200日均线', vr5: '5/20日成交量比', tvt: '5/20日成交额趋势', dayvol: '当日成交量比',
      s_abv200: '200日均线', s_pos250: '250日位置', s_a50: '50>200', s_vr5: '成交量', s_tvt: '成交额', s_dayvol: '当日成交量' },
    id: { abv200: 'Di atas MA 200 hari', pos250: 'Posisi rentang 250 hari', a50: 'MA 50 > MA 200 hari', vr5: 'Rasio volume 5h/20h', tvt: 'Tren nilai transaksi 5h/20h', dayvol: 'Rasio volume hari ini',
      s_abv200: 'MA 200', s_pos250: 'Posisi 250h', s_a50: '50>200', s_vr5: 'Volume', s_tvt: 'Nilai transaksi', s_dayvol: 'Vol hari ini' }
  };
  var V8_KEYS = ['abv200', 'pos250', 'a50', 'vr5', 'tvt', 'dayvol'];
  function isV8(s) { return s && (s.model === 'v8' || (s.breakdown && s.breakdown.abv200 !== undefined)); }
  function axisName(k, s) {
    if (isV8(s) && V8_AXIS_L[state.lang] && V8_AXIS_L[state.lang][k]) return V8_AXIS_L[state.lang][k];
    var d = AXIS_L[state.lang] || AXIS_L.en;
    if (k === 'trend') return d.trend;
    if (k === 'rs') return d.rs;
    if (k === 'flow') return (s.flow && s.flow.model === 'kr_supply') ? d.flow_kr : d.flow_vol;
    if (k === 'momentum') return d.momentum;
    return d.value;
  }
  function axisShort(k) {
    var v8d = V8_AXIS_L[state.lang] || V8_AXIS_L.en;
    if (v8d['s_' + k]) return v8d['s_' + k];
    var d = AXIS_L[state.lang] || AXIS_L.en;
    if (k === 'trend') return d.s_trend;
    if (k === 'rs') return d.s_rs;
    if (k === 'flow') return d.s_flow;
    if (k === 'momentum') return d.s_momentum;
    return d.s_value;
  }
  function axisKeys(s) {
    if (isV8(s)) return V8_KEYS;
    return s.model === 'etf4' ? ['trend', 'rs', 'flow', 'momentum'] : ['trend', 'rs', 'flow', 'momentum', 'value'];
  }
  function judgeTextV8(s, k) {
    var lg = state.lang, v = s.v8 || {}, f = v.features || {}, z = v.z || {};
    function n(x, nd) { return x == null ? '–' : Number(x).toFixed(nd); }
    function zt(x) { return x == null ? '' : ' (z ' + (x > 0 ? '+' : '') + Number(x).toFixed(2) + ')'; }
    var abv = f.abv200 === 1, a50 = f.a50 === 1;
    var maTxt = f.ma200 != null ? price(f.ma200, s.currency) : null;
    var pos = f.pos250, rng = (f.low250 != null && f.high250 != null) ? (price(f.low250, s.currency) + '–' + price(f.high250, s.currency)) : null;
    if (k === 'abv200') {
      if (lg === 'ko') return (abv ? '종가 > 200일선' : '종가 ≤ 200일선') + (maTxt ? ' (' + maTxt + ')' : ' (200일선 미산출)') + zt(z.abv200);
      if (lg === 'ja') return (abv ? '終値 > 200日線' : '終値 ≤ 200日線') + (maTxt ? '（' + maTxt + '）' : '（200日線未算出）') + zt(z.abv200);
      if (lg === 'zh') return (abv ? '收盘 > 200日均线' : '收盘 ≤ 200日均线') + (maTxt ? '（' + maTxt + '）' : '（200日均线未计算）') + zt(z.abv200);
      if (lg === 'id') return (abv ? 'Harga > MA 200 hari' : 'Harga ≤ MA 200 hari') + (maTxt ? ' (' + maTxt + ')' : ' (MA 200 belum tersedia)') + zt(z.abv200);
      return (abv ? 'Close > 200-day MA' : 'Close ≤ 200-day MA') + (maTxt ? ' (' + maTxt + ')' : ' (200-day MA unavailable)') + zt(z.abv200);
    }
    if (k === 'pos250') {
      if (pos == null) {
        if (lg === 'ko') return '250일 범위 미산출(상장 초기)';
        if (lg === 'ja') return '250日レンジ未算出（上場初期）';
        if (lg === 'zh') return '250日区间未计算（上市初期）';
        if (lg === 'id') return 'Rentang 250 hari tidak tersedia (riwayat singkat)';
        return '250-day range unavailable (short history)';
      }
      if (lg === 'ko') return '250일 고저 범위 ' + (rng ? rng + ' ' : '') + '내 위치 ' + n(pos, 0) + '%' + zt(z.pos250);
      if (lg === 'ja') return '250日高安レンジ ' + (rng ? rng + ' ' : '') + '内の位置 ' + n(pos, 0) + '%' + zt(z.pos250);
      if (lg === 'zh') return '250日高低区间 ' + (rng ? rng + ' ' : '') + '内位置 ' + n(pos, 0) + '%' + zt(z.pos250);
      if (lg === 'id') return 'Posisi ' + n(pos, 0) + '% dalam rentang 250 hari' + (rng ? ' ' + rng : '') + zt(z.pos250);
      return 'Position ' + n(pos, 0) + '% in the 250-day range' + (rng ? ' ' + rng : '') + zt(z.pos250);
    }
    if (k === 'a50') {
      if (lg === 'ko') return (a50 ? '50일선 > 200일선' : '50일선 ≤ 200일선') + (f.ma50 != null ? ' (50일선 ' + price(f.ma50, s.currency) + ')' : '') + zt(z.a50);
      if (lg === 'ja') return (a50 ? '50日線 > 200日線' : '50日線 ≤ 200日線') + zt(z.a50);
      if (lg === 'zh') return (a50 ? '50日均线 > 200日均线' : '50日均线 ≤ 200日均线') + zt(z.a50);
      if (lg === 'id') return (a50 ? 'MA 50 > MA 200 hari' : 'MA 50 ≤ MA 200 hari') + zt(z.a50);
      return (a50 ? '50-day MA > 200-day MA' : '50-day MA ≤ 200-day MA') + (f.ma50 != null ? ' (50D ' + price(f.ma50, s.currency) + ')' : '') + zt(z.a50);
    }
    if (k === 'vr5') {
      if (lg === 'ko') return '5일 평균 거래량 ÷ 20일 평균 거래량 = ' + n(f.vr5, 2) + zt(z.vr5);
      if (lg === 'ja') return '5日平均出来高 ÷ 20日平均出来高 = ' + n(f.vr5, 2) + zt(z.vr5);
      if (lg === 'zh') return '5日平均成交量 ÷ 20日平均成交量 = ' + n(f.vr5, 2) + zt(z.vr5);
      if (lg === 'id') return 'Rata-rata volume 5 hari ÷ 20 hari = ' + n(f.vr5, 2) + zt(z.vr5);
      return '5-day avg volume ÷ 20-day avg volume = ' + n(f.vr5, 2) + zt(z.vr5);
    }
    if (k === 'tvt') {
      if (lg === 'ko') return '5일 평균 거래대금 ÷ 직전 20일 평균 = ' + n(f.tvt, 2) + zt(z.tvt);
      if (lg === 'ja') return '5日平均売買代金 ÷ 直前20日平均 = ' + n(f.tvt, 2) + zt(z.tvt);
      if (lg === 'zh') return '5日平均成交额 ÷ 前20日平均 = ' + n(f.tvt, 2) + zt(z.tvt);
      if (lg === 'id') return 'Rata-rata nilai transaksi 5 hari ÷ 20 hari sebelumnya = ' + n(f.tvt, 2) + zt(z.tvt);
      return '5-day avg turnover ÷ prior 20-day avg = ' + n(f.tvt, 2) + zt(z.tvt);
    }
    if (lg === 'ko') return '당일 거래량 ÷ 직전 20일 평균 거래량 = ' + n(f.dayvol, 2) + zt(z.dayvol);
    if (lg === 'ja') return '当日出来高 ÷ 直前20日平均出来高 = ' + n(f.dayvol, 2) + zt(z.dayvol);
    if (lg === 'zh') return '当日成交量 ÷ 前20日平均成交量 = ' + n(f.dayvol, 2) + zt(z.dayvol);
    if (lg === 'id') return 'Volume hari ini ÷ rata-rata 20 hari sebelumnya = ' + n(f.dayvol, 2) + zt(z.dayvol);
    return "Today's volume ÷ prior 20-day avg volume = " + n(f.dayvol, 2) + zt(z.dayvol);
  }

  /* ================= defense-gate badges (강등·상한 사유) ================= */
  var GATE_L = {
    ko: { s: 'S게이트 상한', rs: '상대강도 상한', bear: '역배열 상한', bb: '볼린저 하한 상한', lev: '레버리지 상한',
      capmax: ' (최대 {g})', capshort: '상한{g}', captitle: '방어 게이트 — 최대 {g}등급 상한',
      surge_short: '급등', surge_detail: '⚠ 당일 급등', surge_title: '당일 +7% 이상 급등 — 지지 상단을 5일선으로 보수 적용',
      rr_short: '손익비↓', rr_detail: '⚠ 손익비 강등 ({a}→{b})', rr_title: '1차 손익비 1.5 미만 — 1단계 강등 ({a}→{b})' },
    en: { s: 'S Gate Cap', rs: 'RS Cap', bear: 'Bear Align Cap', bb: 'Lower Band Cap', lev: 'Leverage Cap',
      capmax: ' (max {g})', capshort: 'Cap {g}', captitle: 'Defense gate — grade capped at {g}',
      surge_short: 'Surge', surge_detail: '⚠ Daily surge', surge_title: 'Traded +7% or more today — support zone tightened to the 5-day MA',
      rr_short: 'R/R↓', rr_detail: '⚠ R/R Gate ({a}→{b})', rr_title: 'Initial risk/reward below 1.5 — downgraded one step ({a}→{b})' },
    ja: { s: 'Sゲート上限', rs: '相対強度上限', bear: '逆配列上限', bb: '下バンド上限', lev: 'レバレッジ上限',
      capmax: '（最大 {g}）', capshort: '上限{g}', captitle: 'ディフェンスゲート — 最大{g}評価が上限',
      surge_short: '急騰', surge_detail: '⚠ 本日急騰', surge_title: '本日+7%以上の急騰 — サポート上限を5日線に保守適用',
      rr_short: 'R/R↓', rr_detail: '⚠ リスクリワード格下げ（{a}→{b}）', rr_title: '一次リスクリワードが1.5未満 — 1段階格下げ（{a}→{b}）' },
    zh: { s: 'S级门槛上限', rs: '相对强度上限', bear: '空头排列上限', bb: '布林下轨上限', lev: '杠杆上限',
      capmax: '（最高 {g}）', capshort: '上限{g}', captitle: '防守门槛 — 最高{g}级',
      surge_short: '大涨', surge_detail: '⚠ 当日大涨', surge_title: '当日大涨+7%以上 — 支撑上沿保守收紧至5日均线',
      rr_short: '盈亏比↓', rr_detail: '⚠ 盈亏比降档（{a}→{b}）', rr_title: '初次盈亏比低于1.5 — 降一档（{a}→{b}）' },
    id: { s: 'Batas Gerbang S', rs: 'Batas RS', bear: 'Batas Susunan Bearish', bb: 'Batas Pita Bawah', lev: 'Batas Leverage',
      capmax: ' (maks {g})', capshort: 'Maks {g}', captitle: 'Gerbang pertahanan — peringkat dibatasi {g}',
      surge_short: 'Lonjak', surge_detail: '⚠ Lonjakan harian', surge_title: 'Naik +7% atau lebih hari ini — zona support diperketat ke MA 5 hari',
      rr_short: 'R/R↓', rr_detail: '⚠ Gerbang R/R ({a}→{b})', rr_title: 'Risk/reward awal di bawah 1.5 — diturunkan satu tingkat ({a}→{b})' }
  };
  function gateTxt(k, vars) {
    var d = GATE_L[state.lang] || GATE_L.en;
    var sv = d[k] != null ? d[k] : (GATE_L.en[k] != null ? GATE_L.en[k] : k);
    return String(sv).replace(/\{(\w+)\}/g, function (m, key) { return (vars && vars[key] != null) ? vars[key] : ''; });
  }
  function capBadge(kind, g) {
    return {
      key: 'cap:' + kind, tone: 'cap',
      short: gateTxt('capshort', { g: g }),
      detail: '⚠ ' + gateTxt(kind) + gateTxt('capmax', { g: g }),
      title: gateTxt('captitle', { g: g })
    };
  }
  function surgeBadge() {
    return {
      key: 'surge', tone: 'surge',
      short: gateTxt('surge_short'),
      detail: gateTxt('surge_detail'),
      title: gateTxt('surge_title')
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
          short: gateTxt('rr_short'),
          detail: gateTxt('rr_detail', { a: m[1], b: m[2] }),
          title: gateTxt('rr_title', { a: m[1], b: m[2] })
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
    state.lang = lang; store.set('stg_lang', lang);
    renderAll();
    if (state.detail) renderDetail(BY[state.detail.mk][state.detail.ticker]);
    if (!$('basisModal').hidden && state.detail) { var sb = BY[state.detail.mk][state.detail.ticker]; $('basisTitle').textContent = sb.model === 'etf4' ? t('basis_title4') : t('basis_title'); $('basisBody').innerHTML = basisHTML(sb); }
    if (!$('loginModal').hidden) { renderLoginTexts(); updateLoginBtn(); }
  }
  function applyHantChange() {
    renderAll();
    if (state.detail) renderDetail(BY[state.detail.mk][state.detail.ticker]);
    if (!$('basisModal').hidden && state.detail) { var sb = BY[state.detail.mk][state.detail.ticker]; $('basisBody').innerHTML = basisHTML(sb); }
    if (!$('loginModal').hidden) renderLoginTexts();
  }
  function toggleHant() {
    store.set('stg_hant', useHant() ? '0' : '1');
    applyHantChange();
  }
  /* 시장 선택 10개 전부 노출: 첫 번째는 US, 나머지는 화면 표시 라벨 알파벳순(AU · CA · CN/HK · EU · ID · IN · JP · KR · TW) */
  var COUNTRY_ORDER = ['US', 'AU', 'CA', 'HK', 'EU', 'ID', 'IN', 'JP', 'KR', 'TW'];
  /* 시장 국기 아이콘 — Windows PC Chrome/Edge 의 Segoe UI Emoji 는 국가 국기 이모지(지역 표시 문자 2글자)를 'US' 두 글자로
     깨뜨려 표시하므로 OS 폰트에 기대지 않는 24×16 인라인 SVG 로 그린다. */
  var FLAG_SVG = {
    US: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#b31942"/><rect y="1.23" width="24" height="1.23" fill="#fff"/><rect y="3.69" width="24" height="1.23" fill="#fff"/><rect y="6.15" width="24" height="1.23" fill="#fff"/><rect y="8.62" width="24" height="1.23" fill="#fff"/><rect y="11.08" width="24" height="1.23" fill="#fff"/><rect y="13.54" width="24" height="1.23" fill="#fff"/><rect width="9.6" height="8.62" fill="#0a3161"/><g fill="#fff"><circle cx="0.95" cy="1.05" r=".42"/><circle cx="2.37" cy="1.05" r=".42"/><circle cx="3.79" cy="1.05" r=".42"/><circle cx="5.21" cy="1.05" r=".42"/><circle cx="6.63" cy="1.05" r=".42"/><circle cx="8.05" cy="1.05" r=".42"/><circle cx="1.66" cy="2.35" r=".42"/><circle cx="3.08" cy="2.35" r=".42"/><circle cx="4.50" cy="2.35" r=".42"/><circle cx="5.92" cy="2.35" r=".42"/><circle cx="7.34" cy="2.35" r=".42"/><circle cx="0.95" cy="3.65" r=".42"/><circle cx="2.37" cy="3.65" r=".42"/><circle cx="3.79" cy="3.65" r=".42"/><circle cx="5.21" cy="3.65" r=".42"/><circle cx="6.63" cy="3.65" r=".42"/><circle cx="8.05" cy="3.65" r=".42"/><circle cx="1.66" cy="4.95" r=".42"/><circle cx="3.08" cy="4.95" r=".42"/><circle cx="4.50" cy="4.95" r=".42"/><circle cx="5.92" cy="4.95" r=".42"/><circle cx="7.34" cy="4.95" r=".42"/><circle cx="0.95" cy="6.25" r=".42"/><circle cx="2.37" cy="6.25" r=".42"/><circle cx="3.79" cy="6.25" r=".42"/><circle cx="5.21" cy="6.25" r=".42"/><circle cx="6.63" cy="6.25" r=".42"/><circle cx="8.05" cy="6.25" r=".42"/></g></svg>',
    KR: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><g transform="translate(12 8) scale(.16667)"><path fill="#fff" d="M-72-48v96H72v-96z"/><g stroke="#000" stroke-width="4"><path transform="rotate(33.69006752598)" d="M-50-12v24m6 0v-24m6 0v24m76 0V1m0-2v-11m6 0v11m0 2v11m6 0V1m0-2v-11"/><path transform="rotate(-33.69006752598)" d="M-50-12v24m6 0V1m0-2v-11m6 0v24m76 0V1m0-2v-11m6 0v24m6 0V1m0-2v-11"/></g><g transform="rotate(33.69006752598)"><path fill="#cd2e3a" d="M12 0a18 18 0 11-36 0 24 24 0 1148 0"/><path fill="#0047a0" d="M-24 0a24 24 0 1048 0A12 12 0 100 0a12 12 0 11-24 0"/></g></g></svg>',
    JP: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#fff"/><circle cx="12" cy="8" r="4.8" fill="#bc002d"/></svg>',
    HK: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#ee1c25"/><g transform="scale(.026667)" fill="#fff"><path transform="rotate(0 450 300)" d="M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173"/><path transform="rotate(0 450 300)" d="M452 181l-28 12 29 6-20-23 3 30"/><path transform="rotate(72 450 300)" d="M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173"/><path transform="rotate(72 450 300)" d="M452 181l-28 12 29 6-20-23 3 30"/><path transform="rotate(144 450 300)" d="M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173"/><path transform="rotate(144 450 300)" d="M452 181l-28 12 29 6-20-23 3 30"/><path transform="rotate(216 450 300)" d="M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173"/><path transform="rotate(216 450 300)" d="M452 181l-28 12 29 6-20-23 3 30"/><path transform="rotate(288 450 300)" d="M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173"/><path transform="rotate(288 450 300)" d="M452 181l-28 12 29 6-20-23 3 30"/></g></svg>',
    TW: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><g transform="scale(.2)"><rect width="120" height="80" fill="#fe0000"/><rect width="60" height="40" fill="#000094"/><g fill="#fff"><path d="M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z"/><path transform="rotate(30 30 20)" d="M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z"/><path transform="rotate(60 30 20)" d="M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z"/></g><circle cx="30" cy="20" r="8" fill="#fff" stroke="#000094"/></g></svg>',
    IN: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#fff"/><rect width="24" height="5.33" fill="#ff6820"/><rect y="10.67" width="24" height="5.33" fill="#046a38"/><circle cx="12" cy="8" r="2.45" fill="#07038d"/><circle cx="12" cy="8" r="2.12" fill="#fff"/><g stroke="#07038d" stroke-width=".2"><line x1="12.45" y1="8.00" x2="14.05" y2="8.00"/><line x1="12.43" y1="8.12" x2="13.98" y2="8.53"/><line x1="12.39" y1="8.22" x2="13.78" y2="9.03"/><line x1="12.32" y1="8.32" x2="13.45" y2="9.45"/><line x1="12.22" y1="8.39" x2="13.03" y2="9.78"/><line x1="12.12" y1="8.43" x2="12.53" y2="9.98"/><line x1="12.00" y1="8.45" x2="12.00" y2="10.05"/><line x1="11.88" y1="8.43" x2="11.47" y2="9.98"/><line x1="11.78" y1="8.39" x2="10.98" y2="9.78"/><line x1="11.68" y1="8.32" x2="10.55" y2="9.45"/><line x1="11.61" y1="8.22" x2="10.22" y2="9.03"/><line x1="11.57" y1="8.12" x2="10.02" y2="8.53"/><line x1="11.55" y1="8.00" x2="9.95" y2="8.00"/><line x1="11.57" y1="7.88" x2="10.02" y2="7.47"/><line x1="11.61" y1="7.78" x2="10.22" y2="6.97"/><line x1="11.68" y1="7.68" x2="10.55" y2="6.55"/><line x1="11.78" y1="7.61" x2="10.97" y2="6.22"/><line x1="11.88" y1="7.57" x2="11.47" y2="6.02"/><line x1="12.00" y1="7.55" x2="12.00" y2="5.95"/><line x1="12.12" y1="7.57" x2="12.53" y2="6.02"/><line x1="12.22" y1="7.61" x2="13.03" y2="6.22"/><line x1="12.32" y1="7.68" x2="13.45" y2="6.55"/><line x1="12.39" y1="7.77" x2="13.78" y2="6.97"/><line x1="12.43" y1="7.88" x2="13.98" y2="7.47"/></g><circle cx="12" cy="8" r=".42" fill="#07038d"/></svg>',
    CA: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#d52b1e"/><g transform="scale(.0025)"><path fill="#fff" d="m2400 0h4800v4800h-4800zm2490 4430-45-863a95 95 0 0 1 111-98l859 151-116-320a65 65 0 0 1 20-73l941-762-212-99a65 65 0 0 1-34-79l186-572-542 115a65 65 0 0 1-73-38l-105-247-423 454a65 65 0 0 1-111-57l204-1052-327 189a65 65 0 0 1-91-27l-332-652-332 652a65 65 0 0 1-91 27l-327-189 204 1052a65 65 0 0 1-111 57l-423-454-105 247a65 65 0 0 1-73 38l-542-115 186 572a65 65 0 0 1-34 79l-212 99 941 762a65 65 0 0 1 20 73l-116 320 859-151a95 95 0 0 1 111 98l-45 863z"/></g></svg>',
    AU: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#00008b"/><svg x="0" y="0" width="12" height="8" viewBox="0 0 12 8"><rect width="12" height="8" fill="#00008b"/><path d="M0 0L12 8M12 0L0 8" stroke="#fff" stroke-width="1.7"/><path d="M0 0L12 8M12 0L0 8" stroke="#cf142b" stroke-width=".8"/><path d="M6 0V8M0 4H12" stroke="#fff" stroke-width="2.6"/><path d="M6 0V8M0 4H12" stroke="#cf142b" stroke-width="1.4"/></svg><g fill="#fff"><path d="M6.00 10.25L6.36 11.36L7.45 10.95L6.80 11.92L7.80 12.51L6.64 12.61L6.80 13.77L6.00 12.92L5.20 13.77L5.36 12.61L4.20 12.51L5.20 11.92L4.55 10.95L5.64 11.36Z"/><path d="M18.00 12.34L18.16 12.86L18.67 12.66L18.37 13.12L18.84 13.39L18.30 13.44L18.37 13.97L18.00 13.58L17.63 13.97L17.70 13.44L17.16 13.39L17.63 13.12L17.33 12.66L17.84 12.86Z"/><path d="M15.00 6.14L15.16 6.66L15.67 6.46L15.37 6.92L15.84 7.19L15.30 7.24L15.37 7.77L15.00 7.38L14.63 7.77L14.70 7.24L14.16 7.19L14.63 6.92L14.33 6.46L14.84 6.66Z"/><path d="M18.00 1.84L18.16 2.36L18.67 2.16L18.37 2.62L18.84 2.89L18.30 2.94L18.37 3.47L18.00 3.08L17.63 3.47L17.70 2.94L17.16 2.89L17.63 2.62L17.33 2.16L17.84 2.36Z"/><path d="M20.65 5.04L20.81 5.56L21.32 5.36L21.02 5.82L21.49 6.09L20.95 6.14L21.02 6.67L20.65 6.28L20.28 6.67L20.35 6.14L19.81 6.09L20.28 5.82L19.98 5.36L20.49 5.56Z"/><path d="M19.20 8.13L19.34 8.46L19.69 8.49L19.42 8.72L19.51 9.07L19.20 8.88L18.89 9.07L18.98 8.72L18.71 8.49L19.06 8.46Z"/></g></svg>',
    EU: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#003399"/><g fill="#ffcc00"><path transform="rotate(0 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(30 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(60 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(90 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(120 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(150 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(180 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(210 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(240 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(270 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(300 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/><path transform="rotate(330 12 8)" d="M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z"/></g></svg>',
    ID: '<svg class="flag-ic" viewBox="0 0 24 16" aria-hidden="true" focusable="false"><rect width="24" height="16" fill="#fff"/><rect width="24" height="8" fill="#e70011"/></svg>'
  };
  var COUNTRY_TAG = { US: 'US', KR: 'KR', JP: 'JP', HK: 'CN/HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', EU: 'EU', ID: 'ID' };
  /* 시장 선택기 v3 — 언어별 노출: EN 은 US 전용처럼(앞줄 US만, 나머지 9개국은 Global Markets ▾),
     KO 는 KR · US 앞줄 + 나머지 8개국은 해외 기타 시장 ▾. JA·ZH·ID 는 해당 언어 시장 + US 를 앞줄에 둔다. */
  var COUNTRY_PINNED_BY_LANG = { en: ['US'], ko: ['KR', 'US'], ja: ['JP', 'US'], zh: ['HK', 'US'], id: ['ID', 'US'] };
  function countryPinnedFor(lg) { return COUNTRY_PINNED_BY_LANG[lg] || COUNTRY_PINNED_BY_LANG.en; }
  var COUNTRY_MORE_WORD = { en: 'Global Markets', ko: '해외 기타 시장', ja: '海外のその他市場', zh: '海外其他市场', id: 'Pasar Global' };
  var COUNTRY_MORE_ARIA = { en: 'Global markets', ko: '해외 기타 시장', ja: '海外のその他市場', zh: '海外其他市场', id: 'Pasar global' };
  /* 시장 탭을 직접 누른 선택만 저장한다(자동 감지는 저장하지 않음). 기존 키 stg_country 와 새 키 stg_market 을 함께 유지. */
  function saveMarket(k) { store.set('stg_market', k); store.set('stg_country', k); }
  function clearSavedMarket() { try { localStorage.removeItem('stg_market'); localStorage.removeItem('stg_country'); } catch (e) {} }
  function selectCountry(k) {
    if (state.country === k) { saveMarket(k); return; }
    var prev = state.country;
    var prevSaved = store.get('stg_market') || store.get('stg_country') || '';
    state.country = k; state.q = '';
    state.watchOnly = false; state.viewList = null; state.viewLoading = false;
    $('search').value = ''; $('searchClear').classList.remove('show');
    saveMarket(k);
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('event', 'switch_market', { market: k });
      }
    } catch (eG) {}
    if (marketLoaded(k)) { renderAll(); return; }
    /* lazy 빌드: 헤더·등급 분포는 바로 전환하고, 보드는 시장 JSON을 받아올 때까지 로딩 안내 */
    renderHeader(); renderChips(); renderLoading();
    ensureMarket(k).then(function () {
      if (state.country !== k) return;
      renderAll();
    }).catch(function () {
      if (state.country !== k) return;
      state.country = prev;
      if (prevSaved) saveMarket(prevSaved); else clearSavedMarket();
      renderAll(); toast(t('err_network'));
    });
  }
  function renderLoading() {
    /* 보드를 로딩 안내로 갈아끼우기 전에 정적 프리렌더(SEO 색인)를 접힘 색인으로 피신 —
       초기 시장이 US가 아니면 이 경로를 먼저 타는데, 그때 색인이 통째로 사라지지 않도록. */
    stashPrerender();
    var sec = $('moversSection'); if (sec) sec.innerHTML = '';
    var rl = $('resultLine'); if (rl) rl.textContent = '';
    var b = $('board'); if (b) b.innerHTML = '<div class="no-result ld-box" role="status"><img class="ld-logo" src="/logo.png" alt="" width="60" height="60" decoding="async"><span>' + esc(t('loading_market')) + '</span></div>';
  }
  /* EN·기타 언어 + US 일 때는 본문 상단 시장 선택 바를 숨기고(모바일), 드로어 Global Markets 로 비-US 시장에 왔을 때만
     작은 [← Back to US] + 현재 시장 칩을 보여 준다. KO 는 항상 기존 바를 그대로 둔다. */
  var MKT_BACK_TXT = { en: '← Back to US', ko: '← US로', ja: '← USに戻る', zh: '← 返回US', id: '← Kembali ke US' };
  function renderMarketBar() {
    var cs = $('countrySwitch'); if (!cs || !cs.parentNode) return;
    var row2 = cs.parentNode;
    var lg = state.lang || 'en', mk = state.country || 'US';
    var clean = (lg !== 'ko' && mk === 'US');
    var compact = (lg !== 'ko' && mk !== 'US');
    row2.classList.toggle('mkt-clean', clean);
    row2.classList.toggle('mkt-compact', compact);
    var bar = $('mktCompactBar');
    if (!bar) {
      bar = document.createElement('div'); bar.id = 'mktCompactBar'; bar.className = 'mkt-compact-bar';
      var back = document.createElement('button'); back.type = 'button'; back.id = 'mktBackBtn'; back.className = 'mkt-back-btn';
      back.addEventListener('click', function () { selectCountry('US'); });
      var chip = document.createElement('span'); chip.id = 'mktCurChip'; chip.className = 'mkt-cur-chip';
      bar.appendChild(back); bar.appendChild(chip);
      row2.insertBefore(bar, cs);
    }
    $('mktBackBtn').textContent = MKT_BACK_TXT[lg] || MKT_BACK_TXT.en;
    var m = (META.markets || {})[mk] || {};
    var nm = langField(m, 'name') || mk;
    $('mktCurChip').innerHTML = '<span class="flag" aria-hidden="true">' + (FLAG_SVG[mk] || '') + '</span><span class="mkt-cur-code">' + esc(COUNTRY_TAG[mk] || mk) + '</span><span class="mkt-cur-name">' + esc(nm) + '</span>';
    bar.hidden = !compact;
  }
  function renderHeader() {
    document.documentElement.lang = state.lang;
    try { document.documentElement.setAttribute('data-st-market', state.country); } catch (e) {}
    try { syncThemeUi(); } catch (e) {}
    var cs = $('countrySwitch'); cs.innerHTML = '';
    var order = COUNTRY_ORDER.filter(function (k) { return ORDER.indexOf(k) >= 0; });
    // 정의되지 않은 새 시장이 데이터에 생기면 뒤에 붙여서라도 노출한다
    ORDER.forEach(function (k) { if (order.indexOf(k) < 0) order.push(k); });
    var direct = countryPinnedFor(state.lang).filter(function (k) { return order.indexOf(k) >= 0; });
    var rest = order.filter(function (k) { return direct.indexOf(k) < 0; });
    direct.forEach(function (k) {
      var m = META.markets[k] || {};
      var b = document.createElement('button'); b.type = 'button';
      b.setAttribute('data-market', k);
      b.setAttribute('aria-pressed', state.country === k ? 'true' : 'false');
      b.setAttribute('aria-label', langField(m, 'name') || k);
      b.title = langField(m, 'name') || k;
      b.innerHTML = '<span class="flag" aria-hidden="true">' + (FLAG_SVG[k] || '') + '</span>' + esc(COUNTRY_TAG[k] || k);
      b.addEventListener('click', function () { selectCountry(k); });
      cs.appendChild(b);
    });
    if (rest.length) {
      var curHidden = rest.indexOf(state.country) >= 0;
      var moreTxt = COUNTRY_MORE_ARIA[state.lang] || COUNTRY_MORE_ARIA.en;
      var cmore = document.createElement('details'); cmore.className = 'country-more';
      if (curHidden) cmore.classList.add('active');
      var csm = document.createElement('summary'); csm.className = 'country-more-btn'; csm.setAttribute('aria-haspopup', 'true');
      csm.setAttribute('aria-label', moreTxt); csm.title = moreTxt;
      csm.innerHTML = '<span class="cm-main" aria-hidden="true">' +
        (COUNTRY_MORE_WORD[state.lang] ? '<span class="cm-word">' + esc(COUNTRY_MORE_WORD[state.lang]) + '</span>' : '<span class="cm-plus">+' + rest.length + '</span>') + '</span>' +
        '<span class="cm-cur" aria-hidden="true"><span class="flag">' + (FLAG_SVG[state.country] || '') + '</span><span class="cm-code">' + esc(COUNTRY_TAG[state.country] || state.country) + '</span></span>' +
        '<span class="cm-caret" aria-hidden="true">▾</span>';
      cmore.appendChild(csm);
      var cmenu = document.createElement('div'); cmenu.className = 'country-more-menu'; cmenu.setAttribute('role', 'group'); cmenu.setAttribute('aria-label', moreTxt);
      rest.forEach(function (k) {
        var m = META.markets[k] || {};
        var nm = langField(m, 'name') || k;
        var b = document.createElement('button'); b.type = 'button';
        b.setAttribute('data-market', k);
        b.setAttribute('aria-pressed', state.country === k ? 'true' : 'false');
        b.setAttribute('aria-label', nm);
        b.title = nm;
        b.innerHTML = '<span class="cm-flag" aria-hidden="true">' + (FLAG_SVG[k] || '') + '</span><span class="cm-code">' + esc(COUNTRY_TAG[k] || k) + '</span><span class="cm-name">' + esc(nm) + '</span>';
        b.addEventListener('click', function () { cmore.removeAttribute('open'); selectCountry(k); });
        cmenu.appendChild(b);
      });
      cmore.appendChild(cmenu);
      cs.appendChild(cmore);
    }
    var ls = $('langSwitch'); ls.innerHTML = '';
    /* EN · KO 직접 노출 + 나머지 언어(JA · ZH · 繁 · ID)는 ▾ 드롭다운 안으로 접는다 */
    ['en', 'ko'].forEach(function (lg) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = lg.toUpperCase();
      b.setAttribute('data-set-lang', lg);
      b.setAttribute('aria-pressed', state.lang === lg ? 'true' : 'false');
      b.setAttribute('aria-label', LANG_NAME[lg] || lg);
      b.title = LANG_NAME[lg] || lg;
      b.addEventListener('click', function () { setLang(lg); });
      ls.appendChild(b);
    });
    var more = document.createElement('details'); more.className = 'lang-more';
    var moreActive = state.lang !== 'en' && state.lang !== 'ko';
    if (moreActive) more.classList.add('active');
    var sm = document.createElement('summary'); sm.className = 'lang-more-btn'; sm.setAttribute('aria-haspopup', 'true');
    sm.setAttribute('aria-label', 'More languages'); sm.title = 'More languages';
    sm.innerHTML = '<span class="lm-code" aria-hidden="true">' + (moreActive ? state.lang.toUpperCase() : 'JA') + '</span><span class="lm-caret" aria-hidden="true">▾</span>';
    more.appendChild(sm);
    var lmenu = document.createElement('div'); lmenu.className = 'lang-more-menu'; lmenu.setAttribute('role', 'group'); lmenu.setAttribute('aria-label', 'More languages');
    ['ja', 'zh', 'id'].forEach(function (lg) {
      var b = document.createElement('button'); b.type = 'button';
      b.innerHTML = '<span class="lm-abbr">' + lg.toUpperCase() + '</span><span class="lm-name">' + esc(LANG_NAME[lg] || lg) + '</span>';
      b.setAttribute('data-set-lang', lg);
      b.setAttribute('aria-pressed', state.lang === lg ? 'true' : 'false');
      b.setAttribute('aria-label', LANG_NAME[lg] || lg);
      b.title = LANG_NAME[lg] || lg;
      b.addEventListener('click', function () { more.removeAttribute('open'); setLang(lg); });
      lmenu.appendChild(b);
    });
    if (state.lang === 'zh') {
      var hb = document.createElement('button');
      hb.type = 'button'; hb.className = 'hant-btn';
      hb.innerHTML = '<span class="lm-abbr">繁</span><span class="lm-name">繁體中文</span>';
      hb.setAttribute('data-set-hant', '1');
      hb.setAttribute('aria-pressed', useHant() ? 'true' : 'false');
      hb.setAttribute('aria-label', '繁體中文'); hb.title = '繁體中文';
      hb.addEventListener('click', function () { more.removeAttribute('open'); toggleHant(); });
      lmenu.appendChild(hb);
    }
    more.appendChild(lmenu);
    ls.appendChild(more);
    renderMarketBar();
    var m = curMeta(); var ix = (MKTS[state.country] || {}).indices || [];
    var sub = $('brandSub');
    if (sub && m.base_date) sub.textContent = 'stocktierglobal.com · ' + (state.lang === 'en' ? (US_MONTHS[Number(String(m.base_date).slice(5, 7)) - 1] + ' ' + Number(String(m.base_date).slice(8, 10))) : String(m.base_date).slice(5)) + ' ' + t('close_word');
    var bar = $('indexBar'); bar.className = 'index-bar' + (ix.length === 1 ? ' n1' : (ix.length === 2 ? ' n2' : ''));
    bar.innerHTML = ix.map(function (i) {
      var n = langField(i, 'name') || i.name;
      var g = (i.grade === 'S' || i.grade === 'A' || i.grade === 'B' || i.grade === 'C') ? i.grade : null;
      var gb = '';
      if (g) {
        var tip = (i.score != null ? dec(i.score, 1) + t('score_pts') : '') + (i.score != null ? ' · ' : '') + t('idx_trend_grade');
        gb = '<span class="ix-grade ' + g + '" title="' + esc(tip) + '" aria-label="' + esc(tip) + '">' + g + '</span>';
      }
      return '<div class="index-box"><span class="ix-name-row"><span class="ix-name">' + esc(n) + '</span>' + gb + '</span>' +
        '<span class="ix-close mono">' + dec(i.close, 2) + '</span>' +
        '<span class="ix-chg ' + cls(i.change_pct) + '">' + arrow(i.change_pct) + ' <span class="ix-abs">' + dec(i.change, Math.abs(i.change) >= 100 ? 0 : 2) + '</span><span class="ix-pct"><span class="ix-par"> (</span>' + pct(i.change_pct) + '<span class="ix-par">)</span></span></span></div>';
    }).join('');
    $('asOf').textContent = t('asof_close', { d: fmtDate(m.base_date || '') });
    renderDelayBadge(m);
    var nu = $('nextUpdate'); if (nu) nu.textContent = nextUpdateText(state.country, m);
    var vp = $('valueProp'); if (vp) vp.textContent = t('vp');
    var ph = $('search'); ph.placeholder = t('search_ph'); ph.setAttribute('aria-label', t('search_ph'));
    applyAria();
    renderDist(m);
  }
  /* 시장별 자동 갱신 cron (UTC, 월~금) — .github/workflows/update-stocktier.yml 과 동일 */
  var SCHED_UTC = { TW: [6, 0], AU: [6, 10], JP: [7, 10], ID: [8, 0], HK: [8, 40], IN: [9, 0], KR: [9, 10], US: [22, 30], CA: [23, 10], EU: [23, 20] };
  var LOC_TAG = { ko: 'ko-KR', en: 'en-US', ja: 'ja-JP', zh: 'zh-CN', id: 'id-ID' };
  var TZ_LABEL = { 'Asia/Seoul': 'KST (UTC+9)', 'America/New_York': 'ET (UTC−5/−4)', 'America/Toronto': 'ET (UTC−5/−4)', 'Asia/Tokyo': 'JST (UTC+9)', 'Asia/Hong_Kong': 'HKT (UTC+8)', 'Asia/Taipei': 'TST (UTC+8)', 'Asia/Kolkata': 'IST (UTC+5:30)', 'Australia/Sydney': 'AEST/AEDT (UTC+10/+11)', 'Europe/Berlin': 'CET/CEST (UTC+1/+2)', 'Asia/Jakarta': 'WIB (UTC+7)' };
  function totalStockCount() {
    var n = 0; ORDER.forEach(function (k) { n += Number(((META.markets || {})[k] || {}).count || 0); });
    if (!n) ORDER.forEach(function (k) { n += ((MKTS[k] || {}).stocks || []).length; });
    return n;
  }
  function nextRunUTC(mk, nowMs) {
    var sch = SCHED_UTC[mk]; if (!sch) return null;
    var d0 = new Date(nowMs);
    for (var add = 0; add < 12; add++) {
      var iso = new Date(d0.getUTCFullYear(), d0.getUTCMonth(), d0.getUTCDate() + add);
      var t = Date.UTC(iso.getUTCFullYear(), iso.getUTCMonth(), iso.getUTCDate(), sch[0], sch[1], 0);
      var wd = new Date(t).getUTCDay(); if (wd === 0 || wd === 6) continue;
      if (t > nowMs) return new Date(t);
    }
    return null;
  }
  function fmtNext(d, tz) {
    var loc = (state.lang === 'zh' && useHant()) ? 'zh-TW' : (LOC_TAG[state.lang] || 'en-US');
    try {
      var o = { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false, timeZoneName: 'short' };
      if (tz) o.timeZone = tz;
      return new Intl.DateTimeFormat(loc, o).format(d);
    } catch (e) {
      var p = function (x) { return (x < 10 ? '0' : '') + x; };
      var hh = tz ? d.getUTCHours() : d.getHours(), mm = tz ? d.getUTCMinutes() : d.getMinutes();
      return (tz ? 'UTC ' : '') + p(hh) + ':' + p(mm);
    }
  }
  /* 다음 갱신 시각 — 기기 로컬 시간대의 HH:MM(+짧은 시간대 이름) 하나만 표시 */
  var TZ_ABBR = { 'Asia/Seoul': 'KST', 'Asia/Tokyo': 'JST', 'Asia/Hong_Kong': 'HKT', 'Asia/Shanghai': 'CST', 'Asia/Taipei': 'CST',
    'Asia/Kolkata': 'IST', 'Asia/Jakarta': 'WIB', 'Asia/Singapore': 'SGT', 'Australia/Sydney': 'AEST', 'Europe/London': 'GMT',
    'America/New_York': 'ET', 'America/Toronto': 'ET', 'America/Chicago': 'CT', 'America/Los_Angeles': 'PT', 'UTC': 'UTC' };
  function localTzShort(d) {
    try {
      var tz = (Intl.DateTimeFormat().resolvedOptions() || {}).timeZone || '';
      if (TZ_ABBR[tz]) return TZ_ABBR[tz];
      var loc = (state.lang === 'zh' && useHant()) ? 'zh-TW' : (LOC_TAG[state.lang] || 'en-US');
      var parts = new Intl.DateTimeFormat(loc, { timeZoneName: 'short' }).formatToParts(d);
      for (var i = 0; i < parts.length; i++) { if (parts[i].type === 'timeZoneName') return parts[i].value; }
    } catch (e) {}
    return '';
  }
  function nextUpdateText(mk, m) {
    var d = nextRunUTC(mk, Date.now()); if (!d) return '';
    function p(x) { return (x < 10 ? '0' : '') + x; }
    /* EN 화면: 기기 시간대(KST 등) 대신 미국 동부시간(ET)으로 표시 */
    if (state.lang === 'en') return t('next_update') + ' ' + fmtTime12InTZ(d, 'America/New_York') + ' ET';
    var tz = localTzShort(d);
    return t('next_update') + ' ' + p(d.getHours()) + ':' + p(d.getMinutes()) + (tz ? ' ' + tz : '');
  }
  function applyAria() {
    function set(id, key) { var el = $(id); if (el) el.setAttribute('aria-label', t(key)); }
    set('countrySwitch', 'x_country'); set('langSwitch', 'x_lang'); set('indexBar', 'x_indices');
    set('searchClear', 'search_clear'); set('gradeChips', 'x_grade_filter'); set('sortSwitch', 'x_sort');
    set('detailStar', 'watch');
    set('moversSection', 'movers_title'); set('rules', 'x_rules'); set('footNav', 'x_foot_nav');
    set('detail', 'x_detail'); set('backBtn', 'x_back'); set('card', 'x_card'); set('verdict', 'verdict_title');
    set('community', 'community_title'); set('basisModal', 'x_basis'); set('infoModal', 'x_foot_nav');
    set('loginModal', 'login_title'); set('providers', 'x_providers'); set('detailLang', 'x_lang');
    var cb = document.querySelectorAll('[data-close]');
    for (var i = 0; i < cb.length; i++) cb[i].setAttribute('aria-label', t('x_close'));
  }
  /* 오늘의 등급 분포 스트립 (등급 변동 바로 위) */
  function renderDist(m) {
    var db = $('distBar');
    if (!db) return;
    var d = m.distribution || {};
    var total = 0; ['S', 'A', 'B', 'C'].forEach(function (g) { total += Number(d[g] || 0); });
    var bar = '';
    ['S', 'A', 'B', 'C'].forEach(function (g) {
      var n = Number(d[g] || 0);
      if (total && n) bar += '<i class="dg-' + g + '" style="width:' + (n / total * 100).toFixed(2) + '%"></i>';
    });
    var cnts = ['S', 'A', 'B', 'C'].map(function (g) {
      var n = Number(d[g] || 0);
      return '<span class="dg-' + g + '"><b>' + g + '</b> ' + group3(n) + (total ? ' <em>' + Math.round(n / total * 100) + '%</em>' : '') + '</span>';
    }).join('');
    db.innerHTML = '<span class="dist-lab">' + esc(t('dist_label')) + '</span><span class="dist-bar" aria-hidden="true">' + bar + '</span><span class="dist-cnts">' + cnts + '</span>';
  }

  /* ================= cross-market index (통합검색 · 관심종목) ================= */
  var IDX = null, IDX_PROMISE = null, IDX_HAY = null, IDX_TK = null;
  function indexEntryFromRow(r) {
    return { market_key: r[0], ticker: r[1], name_en: r[2], name_ko: r[3], name_ja: r[4], name_zh: r[5], name_id: r[6],
      grade: r[7], score: r[8], change_pct: r[9], close: r[10], currency: r[11], decimals: r[12], market_cap: r[13], market: r[14] };
  }
  function buildIndexInline() {
    var out = [];
    ORDER.forEach(function (mk) { ((MKTS[mk] || {}).stocks || []).forEach(function (s) { out.push(s); }); });
    return out;
  }
  function hayOf(e) {
    var parts = [e.name_en, e.name_ko, e.name_ja, e.name_zh, e.name_id, e.name || ''];
    var tz = TW_ZH[e.ticker]; if (tz) parts.push(tz);
    if (e.name_zh) parts.push(toHant(e.name_zh));
    if (tz) parts.push(toHant(tz));
    return parts.join(' ').toLowerCase();
  }
  function indexReady() {
    IDX_HAY = IDX.map(hayOf);
    IDX_TK = IDX.map(function (e) { return String(e.ticker || '').toLowerCase(); });
  }
  function ensureIndex() {
    if (IDX) return Promise.resolve(IDX);
    if (!LAZY) { IDX = buildIndexInline(); indexReady(); return Promise.resolve(IDX); }
    if (IDX_PROMISE) return IDX_PROMISE;
    IDX_PROMISE = fetchT(DATA_BASE + 'search_index.json', { cache: 'no-cache' }, 15000).then(function (x) {
      if (!(x && x.status === 200 && x.body && Object.prototype.toString.call(x.body.items) === '[object Array]')) throw new Error('index_load_failed');
      IDX = x.body.items.map(indexEntryFromRow);
      indexReady();
      return IDX;
    }).catch(function (e) { IDX_PROMISE = null; throw e; });
    return IDX_PROMISE;
  }
  /* 티커는 앞글자 일치(2330 → 2330.TW), 이름·현지명은 부분 일치(삼성전자 · トヨタ · 台積電) */
  function filterIndex(q) {
    var out = [];
    if (!IDX || !q) return out;
    for (var i = 0; i < IDX.length; i++) { if (IDX_TK[i].indexOf(q) === 0 || IDX_HAY[i].indexOf(q) >= 0) out.push(IDX[i]); }
    return out;
  }
  function watchItems() {
    if (!IDX) return [];
    return IDX.filter(function (e) { return !!WATCH[wkey(e.market_key, e.ticker)]; });
  }

  /* ================= sort switcher (Market cap / Score / Change %) ================= */
  function numOr(v, d) { var n = Number(v); return isFinite(n) ? n : d; }
  function sortItems(list) {
    var k = state.sort || 'cap';
    return list.slice().sort(function (a, b) {
      if (k === 'chg') return (numOr(b.change_pct, -1e9) - numOr(a.change_pct, -1e9)) || (numOr(b.score, 0) - numOr(a.score, 0)) || ((b.market_cap || 0) - (a.market_cap || 0));
      if (k === 'cap') return ((b.market_cap || 0) - (a.market_cap || 0)) || (numOr(b.score, 0) - numOr(a.score, 0)) || (a.ticker < b.ticker ? -1 : 1);
      return (numOr(b.score, 0) - numOr(a.score, 0)) || ((b.market_cap || 0) - (a.market_cap || 0)) || (a.ticker < b.ticker ? -1 : 1);
    });
  }
  function renderSortSwitch() {
    var el = $('sortSwitch'); if (!el) return;
    el.innerHTML = '';
    el.setAttribute('aria-label', t('x_sort'));
    [{ k: 'cap', key: 'sort_cap' }, { k: 'score', key: 'sort_score' }, { k: 'chg', key: 'sort_chg' }].forEach(function (o) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'sort-btn';
      b.setAttribute('data-sort', o.k);
      b.setAttribute('aria-pressed', state.sort === o.k ? 'true' : 'false');
      b.textContent = t(o.key);
      b.addEventListener('click', function () {
        if (state.sort === o.k) return;
        state.sort = o.k; store.set('stg_sort', o.k);
        renderSortSwitch(); renderBoard();
      });
      el.appendChild(b);
    });
  }

  /* ================= view mode: 시장 보드 / 전 시장 통합검색 / 관심종목 ================= */
  function isListMode() { return state.watchOnly || !!state.q.trim(); }
  function syncViewMode() { document.body.classList.toggle('list-mode', isListMode()); }
  function activeList() {
    if (isListMode()) return state.viewList || [];
    return curStocks();
  }
  function scrollTopNow() { try { if ((window.pageYOffset || document.documentElement.scrollTop || 0) > 0) window.scrollTo({ top: 0, behavior: 'instant' }); } catch (e) { window.scrollTo(0, 0); } }
  function enterSearch() {
    var q = state.q.trim().toLowerCase();
    if (!q) { state.viewList = null; state.viewLoading = false; renderChips(); renderBoard(); syncViewMode(); return; }
    scrollTopNow();
    if (IDX) { state.viewList = filterIndex(q); state.viewLoading = false; renderChips(); renderBoard(); syncViewMode(); return; }
    state.viewLoading = true; state.viewList = null; renderChips(); renderBoard(); syncViewMode();
    ensureIndex().then(function () {
      if (state.q.trim().toLowerCase() !== q || state.watchOnly) return;
      state.viewList = filterIndex(q); state.viewLoading = false; renderChips(); renderBoard(); syncViewMode();
    }).catch(function () {
      if (state.q.trim().toLowerCase() !== q) return;
      state.viewLoading = false; state.viewList = []; renderChips(); renderBoard(); toast(t('err_network'));
    });
  }
  function enterWatch() {
    if (IDX) { state.viewList = watchItems(); state.viewLoading = false; renderChips(); renderBoard(); syncViewMode(); return; }
    state.viewLoading = true; state.viewList = null; renderChips(); renderBoard(); syncViewMode();
    ensureIndex().then(function () {
      if (!state.watchOnly) return;
      state.viewList = watchItems(); state.viewLoading = false; renderChips(); renderBoard(); syncViewMode();
    }).catch(function () {
      if (!state.watchOnly) return;
      state.viewLoading = false; state.viewList = []; renderChips(); renderBoard(); toast(t('err_network'));
    });
  }
  function toggleWatchMode() {
    if (state.watchOnly) {
      state.watchOnly = false; state.viewList = null; state.viewLoading = false;
      renderChips(); renderBoard(); syncViewMode(); return;
    }
    state.watchOnly = true;
    if (state.q) { state.q = ''; $('search').value = ''; $('searchClear').classList.remove('show'); }
    scrollTopNow();
    enterWatch();
  }
  function toggleWatch(mk, tk) {
    if (!mk || !tk) return;
    var k = wkey(mk, tk), on = !WATCH[k];
    if (on) WATCH[k] = 1; else delete WATCH[k];
    saveWatch();
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('event', 'toggle_watchlist', {
          ticker: tk,
          market: (BY[mk] && BY[mk][tk] && BY[mk][tk].market_key) || mk,
          action: on ? 'add' : 'remove'
        });
      }
    } catch (eG) {}
    refreshWatchUI(mk, tk);
    toast(on ? t('watch_added') : t('watch_removed'));
  }
  function refreshWatchUI(mk, tk) {
    var k = wkey(mk, tk), on = !!WATCH[k];
    var els = document.querySelectorAll('[data-wk="' + k + '"]');
    for (var i = 0; i < els.length; i++) {
      els[i].classList.toggle('on', on);
      els[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      els[i].textContent = on ? '★' : '☆';
    }
    var ds = $('detailStar');
    if (ds && state.detail && state.detail.mk === mk && state.detail.ticker === tk) {
      ds.setAttribute('aria-pressed', on ? 'true' : 'false');
      ds.textContent = on ? '★' : '☆';
    }
    if (state.watchOnly) { state.viewList = watchItems(); renderChips(); renderBoard(); }
    else renderChips();
  }
  /* 등급(S/A/B/C) 필터 + 관심종목 탭. 검색·관심종목 모드에서는 그 목록 기준으로 집계. */
  function renderChips() {
    var list = activeList();
    var counts = { ALL: list.length, S: 0, A: 0, B: 0, C: 0 };
    list.forEach(function (s) { if (counts[s.grade] != null) counts[s.grade]++; });
    var wrap = $('gradeChips'); wrap.innerHTML = '';
    var wc = document.createElement('button'); wc.type = 'button'; wc.className = 'chip watch';
    wc.setAttribute('aria-pressed', state.watchOnly ? 'true' : 'false');
    wc.setAttribute('aria-label', t('watch') + ' (' + watchCount() + ')');
    wc.innerHTML = '<span class="star" aria-hidden="true">' + (state.watchOnly ? '★' : '☆') + '</span>' + esc(t('watch')) + ' <span class="n">' + watchCount() + '</span>';
    wc.addEventListener('click', function () { toggleWatchMode(); });
    wrap.appendChild(wc);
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
  /* 정렬 규칙 (종합카드 render_tier_changes_card.py 와 100% 동일):
     1) 상승(▲) 전부 → 하락(▼) 전부
     2) 상승 그룹: 도달 등급 S→A→B, 같은 도달 등급이면 상승 폭 큰 그룹 먼저 (C→A → B→A)
        하락 그룹: 이탈 등급 S→A→B, 같은 이탈 등급이면 덜 내려간 그룹 먼저 (A→B → A→C)
     3) 각 그룹 안 종목은 시가총액 내림차순 (시총 없으면 맨 뒤 → 점수 내림차순 → 티커) */
  function moverCap(m) {
    if (m.market_cap != null) return Number(m.market_cap) || 0;
    var idx = BY[m.market_key] || BY[state.country] || {};
    var s = idx[m.ticker];
    return (s && Number(s.market_cap)) || 0;
  }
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
    groups.forEach(function (g) {
      g.items.sort(function (a, b) {
        var ca = moverCap(a), cb = moverCap(b);
        if (cb !== ca) return cb - ca;
        var sa = numOr(a.score, 0), sb = numOr(b.score, 0);
        if (sb !== sa) return sb - sa;
        return a.ticker < b.ticker ? -1 : (a.ticker > b.ticker ? 1 : 0);
      });
    });
    groups.sort(function (a, b) {
      if (a.direction !== b.direction) return a.direction === 'up' ? -1 : 1;
      if (a.direction === 'up') {
        if (gRank(b.to) !== gRank(a.to)) return gRank(b.to) - gRank(a.to);
        return gRank(a.from) - gRank(b.from);
      }
      if (gRank(b.from) !== gRank(a.from)) return gRank(b.from) - gRank(a.from);
      return gRank(b.to) - gRank(a.to);
    });
    return groups;
  }
  function moverName(m) { return nmOf(m); }
  function moverChipHTML(m) {
    var label = moverName(m);
    return '<button class="mchip" type="button" data-mk="' + esc(m.market_key) + '" data-ticker="' + esc(m.ticker) + '" title="' + esc(label + ' · ' + m.prev_tier + '→' + m.tier) + '" aria-label="' + esc(label + ' ' + m.prev_tier + '→' + m.tier) + '">' + esc(label) + '</button>';
  }
  function renderMovers() {
    var sec = $('moversSection');
    var list = curMovers();
    var up = list.filter(function (m) { return m.direction === 'up'; }).length;
    var down = list.length - up;
    var head = '<div class="section-head" title="' + esc(t('movers_sub')) + '"><h2>' + esc(t('movers_title')) + '</h2><span class="sub">' + esc(t('movers_short')) + '</span>' +
      '<span class="cnt">' + (list.length ? '▲ ' + esc(t('movers_up')) + ' <b>' + up + '</b> · ▼ ' + esc(t('movers_down')) + ' <i>' + down + '</i>' : '') + '</span></div>';
    if (!list.length) { sec.innerHTML = head + '<div class="movers-empty">' + esc(t('movers_empty')) + '</div>'; return; }
    if (state.moversOpen == null) state.moversOpen = false;
    var groups = moverGroups(list);
    /* 첫 화면 압축 — 대표 1~2줄( S·A 주요 변동 최대 8개 칩 )만 보이고 나머지는 '전체 N개 변동 보기 ▾' 로 접어 둔다 */
    var MAXF = 8, fidx = 0, featured = {};
    groups.forEach(function (g) {
      var sa = g.from === 'S' || g.from === 'A' || g.to === 'S' || g.to === 'A';
      if (!sa) return;
      var take = [];
      g.items.forEach(function (m) { if (fidx < MAXF) { take.push(m); fidx++; } });
      if (take.length) featured[g.key] = take;
    });
    if (!fidx) {
      groups.forEach(function (g) {
        var take = [];
        g.items.forEach(function (m) { if (fidx < MAXF) { take.push(m); fidx++; } });
        if (take.length) featured[g.key] = take;
      });
    }
    var restN = list.length - fidx;
    var open = !!state.moversOpen;
    var rows = groups.map(function (g) {
      var u = g.direction === 'up';
      var f = featured[g.key] || [];
      var r = g.items.slice(f.length);
      var lab = '<span class="mrow-lab"><i class="ar" aria-hidden="true">' + (u ? '▲' : '▼') + '</i><b class="gt ' + g.from + '">' + g.from + '</b><span class="to" aria-hidden="true">→</span><b class="gt ' + g.to + '">' + g.to + '</b></span>';
      if (!f.length) {
        var chipsAll = r.map(moverChipHTML).join('');
        return '<div class="mrow mrow-rest ' + g.direction + '"' + (open ? '' : ' hidden') + '>' + lab + '<span class="mrow-chips">' + chipsAll + '</span></div>';
      }
      var fchips = f.map(moverChipHTML).join('');
      var rchips = r.length ? '<span class="mrow-more"' + (open ? '' : ' hidden') + '>' + r.map(moverChipHTML).join('') + '</span>' : '';
      return '<div class="mrow ' + g.direction + '">' + lab + '<span class="mrow-chips">' + fchips + rchips + '</span></div>';
    }).join('');
    var toggle = restN ? '<button class="movers-toggle" id="moversToggle" type="button" aria-expanded="' + (open ? 'true' : 'false') + ' aria-controls="moversBox">' +
      esc(t(open ? 'movers_show_less' : 'movers_show_all', { n: list.length })) + '</button>' : '';
    sec.innerHTML = head + '<div class="movers" id="moversBox">' + rows + '</div>' + toggle;
    var tg = $('moversToggle');
    if (tg) tg.addEventListener('click', function () {
      state.moversOpen = !state.moversOpen;
      var on = !!state.moversOpen;
      var box = $('moversBox');
      if (box) {
        var more = box.querySelectorAll('.mrow-more, .mrow-rest');
        for (var i = 0; i < more.length; i++) more[i].hidden = !on;
      }
      tg.setAttribute('aria-expanded', on ? 'true' : 'false');
      tg.textContent = t(on ? 'movers_show_less' : 'movers_show_all', { n: list.length });
    });
  }

  /* ================= board ================= */
  function tileHTML(s) {
    var moved = s.grade_changed && s.prev;
    var mvCls = moved ? (gRank(s.grade) > gRank(s.prev.grade) ? 'up' : 'down') : '';
    var gb = gateBadges(s)[0];
    var gateHTML = gb ? '<span class="tile-gate ' + gb.tone + '" title="' + esc(gb.title) + '">' + esc(gb.short) + '</span>' : '';
    var mvHTML = moved ? '<span class="tile-mv ' + mvCls + '">' + (mvCls === 'up' ? '▲' : '▼') + ' ' + esc(s.prev.grade) + '</span>' : '';
    var mk = s.market_key, on = isWatched(mk, s.ticker), wk = wkey(mk, s.ticker);
    return '<a class="tile ' + s.grade + (moved ? ' moved' : '') + '" href="/' + esc(String(mk).toLowerCase()) + '/' + encodeURIComponent(s.ticker) + '/" role="button" tabindex="0" data-mk="' + esc(mk) + '" data-ticker="' + esc(s.ticker) + '" aria-label="' + esc(nm(s)) + ' ' + s.grade + ' ' + s.score + (gb ? ' · ' + esc(gb.title) : '') + '">' +
      '<button class="tile-star' + (on ? ' on' : '') + '" type="button" data-wk="' + esc(wk) + '" data-mk="' + esc(mk) + '" data-ticker="' + esc(s.ticker) + '" aria-pressed="' + (on ? 'true' : 'false') + '" aria-label="' + esc(t('watch') + ' — ' + nm(s)) + '" title="' + esc(t('watch')) + '">' + (on ? '★' : '☆') + '</button>' +
      '<span class="tile-top"><span class="tile-name">' + esc(nm(s)) + '</span>' + gateHTML + '<span class="tile-score">' + fmtScore(s.score) + '</span></span>' +
      '<span class="tile-sub"><span class="tk">' + esc(s.ticker) + '</span><span class="mk">' + esc(s.market) + '</span>' + (isTrNew(mk, s.ticker) ? '<span class="tile-new" title="' + esc(t('tr_new_badge')) + '">🎯</span>' : '') + mvHTML + '</span>' +
      '<span class="tile-bot"><span class="tile-price mono">' + price(s.close, s.currency) + '</span><span class="tile-end"><span class="tile-chg ' + cls(s.change_pct) + '">' + pct(s.change_pct) + '</span><span class="tile-arrow" aria-hidden="true">›</span></span></span>' +
      '</a>';
  }
  /* 전 시장 통합검색 · 관심종목 결과 행 (시장 국기·배지·등급·점수·등락률·상세 열기) */
  function rowHTML(s) {
    var mk = s.market_key, on = isWatched(mk, s.ticker), wk = wkey(mk, s.ticker);
    return '<div class="srow" role="listitem" tabindex="0" data-mk="' + esc(mk) + '" data-ticker="' + esc(s.ticker) + '" aria-label="' + esc(nm(s) + ' ' + s.grade + ' ' + fmtScore(s.score)) + '">' +
      '<span class="srow-flag" aria-hidden="true">' + (FLAG_SVG[mk] || '') + '</span>' +
      '<span class="srow-main"><span class="srow-name">' + esc(nm(s)) + '</span>' +
      '<span class="srow-meta"><span class="mk">' + esc(COUNTRY_TAG[mk] || mk) + '</span><span class="tk">' + esc(s.ticker) + '</span><span class="srow-px mono">' + price(s.close, s.currency) + '</span></span></span>' +
      '<span class="srow-grade ' + s.grade + '">' + s.grade + '</span>' +
      '<span class="srow-num"><b>' + fmtScore(s.score) + '</b><small class="' + cls(s.change_pct) + '">' + pct(s.change_pct) + '</small></span>' +
      '<button class="srow-star' + (on ? ' on' : '') + '" type="button" data-wk="' + esc(wk) + '" data-mk="' + esc(mk) + '" data-ticker="' + esc(s.ticker) + '" aria-pressed="' + (on ? 'true' : 'false') + '" aria-label="' + esc(t('watch') + ' — ' + nm(s)) + '" title="' + esc(t('watch')) + '">' + (on ? '★' : '☆') + '</button>' +
      '</div>';
  }
  function renderListBoard(board) {
    var inWatch = state.watchOnly;
    if (state.viewLoading && !state.viewList) {
      var msg = inWatch ? t('loading_market') : t('search_loading');
      $('resultLine').textContent = msg;
      board.innerHTML = '<div class="no-result" role="status">' + esc(msg) + '</div>';
      return;
    }
    var all = state.viewList || [];
    var items = sortItems(all.filter(function (s) { return state.grade === 'ALL' || s.grade === state.grade; }));
    if (inWatch) {
      $('resultLine').textContent = t((items.length === 1 && I18N[state.lang].watch_count1) ? 'watch_count1' : 'watch_count', { n: items.length });
      if (!all.length) { board.innerHTML = '<div class="no-result">' + esc(t('watch_empty')) + '</div>'; return; }
    } else {
      var mks = {}; items.forEach(function (s) { mks[s.market_key] = 1; });
      $('resultLine').textContent = t((items.length === 1 && I18N[state.lang].search_result1) ? 'search_result1' : 'search_result', { n: items.length, m: Object.keys(mks).length });
    }
    if (!items.length) {
      var em = state.grade === 'ALL' ? t('no_result') : t('tier_empty', { g: state.grade });
      board.innerHTML = '<div class="no-result">' + esc(em) + '</div>'; return;
    }
    board.innerHTML = '<div class="stock-list" role="list">' + items.map(rowHTML).join('') + '</div>';
  }
  /* 정적 프리렌더(.prerender)는 JS 하이드레이션 뒤에도 DOM 에 남겨 둔다 —
     B·C 접힘이 섹션 링크·정적 요약을 지워 SEO 가 빠지지 않도록, 처음 한 번만 <details> 색인으로 옮긴다.
     색인은 계산식(#rules) 아래·푸터 바로 위의 조용한 텍스트 바로 두고, 요약문은 렌더마다 현재 언어로 다시 쓴다
     (언어를 바꿔도 이전 언어 문구가 남지 않도록). */
  function stashPrerender() {
    var host = document.getElementById('seoIndex');
    var sum = host ? host.querySelector('summary') : null;
    if (!host) {
      host = document.createElement('details');
      host.id = 'seoIndex';
      host.className = 'seo-index';
      sum = document.createElement('summary');
      host.appendChild(sum);
      var rulesEl = document.getElementById('rules');
      if (rulesEl && rulesEl.parentNode) rulesEl.parentNode.insertBefore(host, rulesEl.nextSibling);
      else {
        var main = document.querySelector('main');
        if (!main) return;
        main.appendChild(host);
      }
    }
    if (sum) sum.textContent = t('seo_index_title');
    var pr = document.getElementById('prerender');
    if (pr && pr.parentNode !== host) host.appendChild(pr);
  }
  function renderBoard() {
    stashPrerender();
    var board = $('board'); board.innerHTML = '';
    if (isListMode()) { renderListBoard(board); return; }
    var allStocks = curStocks();
    $('resultLine').textContent = t('result_all', { n: allStocks.length });
    if (!allStocks.length) { board.innerHTML = '<div class="no-result">' + esc(t('no_result')) + '</div>'; return; }
    ['S', 'A', 'B', 'C'].forEach(function (g) {
      if (state.grade !== 'ALL' && state.grade !== g) return;
      var items = sortItems(allStocks.filter(function (s) { return s.grade === g; }));
      var isZero = !items.length;
      /* 0종목 등급 섹션은 항상 기본 접힘으로 시작하고, 헤더를 누를 때만 빈 안내문을 펼친다 */
      var isOpen = function () { return isZero ? !!state.emptyOpen[g] : !!state.open[g]; };
      var sec = document.createElement('section'); sec.className = 'tier' + (isZero ? ' is-zero' : ''); sec.setAttribute('data-grade', g);
      var head = document.createElement('button'); head.className = 'tier-head'; head.type = 'button';
      head.setAttribute('aria-expanded', isOpen() ? 'true' : 'false');
      head.innerHTML = '<span class="grade-badge ' + g + '">' + g + '</span>' +
        '<span class="tier-title"><b>' + esc(gradeTheme(g)) + '</b><small>' + esc(t('tier_' + g + '_desc')) + '</small></span>' +
        '<span class="tier-count"><b>' + items.length + '</b> ' + t('cnt_names') + '</span>' +
        '<span class="chev" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span>';
      var body = document.createElement('div'); body.className = 'tier-body'; body.hidden = !isOpen();
      head.addEventListener('click', function () {
        if (isZero) state.emptyOpen[g] = !state.emptyOpen[g];
        else { state.open[g] = !state.open[g]; saveView(); }
        head.setAttribute('aria-expanded', isOpen() ? 'true' : 'false'); body.hidden = !isOpen();
      });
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
  var V8_RULES = {
    ko: [
      ['<b>v8-trendflow-1.2 · v8 TrendFlow 95:5 통합 100점</b> — <b>TrendFlow 95%</b>(거래량 3지표(vr5·tvt·dayvol)는 당일 시장 중앙값으로 나눈 상대값 기준, 6대 핵심 지표: ① 200일선 위 ② 250일 고저 범위 내 위치 ③ 50일선 &gt; 200일선 ④ 5일/20일 거래량 비율 ⑤ 5일/20일 거래대금 추세 ⑥ 당일 거래량 비율의 z-표준화 평균을 100 × sigmoid(2.2 × z_bar)로 변환, 200일선 아래 + 250일 범위 30~60% 구간에 −8점 페널티) + <b>보조 5%</b>(상대강도 RS·모멘텀 RSI·가치 PER/PBR 3축 평균 0~100). 카드의 5대 통합 가로 막대는 장기 추세 위치 47.5% · 거래량·대금 흐름 47.5% · 상대강도 1.67% · 모멘텀 1.67% · 밸류에이션 1.66%입니다.'],
      ['<b>등급</b> — 한국 S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73, 그 외 9개 시장 S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87, 그 미만 C. 경계는 학습 구간 분위수 15/35/65%로 고정해 Out-of-Sample 검증(한국 5년 2022~2026 · 미국 10년 2017~2026)했습니다.'],
      ['<b>연구 기준 상단 · 하단 · 관찰</b> — 연구 기준 상단(Reference Study Range) = 종가 × 1.10 (+10%) · 연구 기준 하한 = 종가 × 0.90 (−10%) · 최대 관찰 60일 — 기준가 대비 ±10% 참조 구간입니다. 지지 참고대는 5일·20일선 기반 밴드로 참고 표시하며, 종가가 밴드 안에 들어오면 공개 정량 참고 연구(Support-Zone Study)의 관찰 건으로 기록합니다. 매매 권유나 신호가 아닌 공개 검증용 참고 기록입니다.'],
      ['<b>ETF · 신규 상장</b> — ETF·레버리지도 같은 6개 지표로 계산하며, 레버리지·인버스 ETF는 최대 B등급·변동성 감쇠 경고를 적용합니다. 상장 120거래일 미만 종목은 결측 지표를 중립(0)으로 처리하고 “상장 초기” 안내를 표시합니다.'],
      ['<b>등급 변동(Tier Movers) · 5대 통합 점수</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 v8 95:5 엔진으로 계산해 등급이 바뀐 종목을 기록합니다. 카드의 5대 통합 가로 막대(장기 추세 위치·거래량·대금 흐름·상대강도·모멘텀·밸류에이션)가 모두 100% 총점에 반영되며, 지지 참고대만 점수에 포함되지 않는 참고 정보입니다.']
    ],
    en: [
      ['<b>v8-trendflow-1.2 · v8 TrendFlow 95:5 unified 100 points</b> — <b>TrendFlow 95%</b> (the three volume features vr5·tvt·dayvol are divided by that day\'s market median; six core features: ① above 200-day MA ② position in the 250-day high–low range ③ 50-day MA &gt; 200-day MA ④ 5d/20d volume ratio ⑤ 5d/20d turnover trend ⑥ today\'s volume ratio; z-score mean mapped to 100 × sigmoid(2.2 × z_bar), −8 penalty below the 200-day MA in the 30–60% zone of the 250-day range) + <b>5% auxiliary</b> (average of relative strength RS, momentum RSI and valuation P/E / P/B, 0–100). The five unified bars are Long-term trend position 47.5% · Volume &amp; value flow 47.5% · Relative strength 1.67% · Momentum 1.67% · Valuation 1.66%.'],
      ['<b>Grades</b> — Korea S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73; other nine markets S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87; below that C. Cut-offs are the training 15/35/65th percentiles, frozen and verified out-of-sample (Korea 5y 2022–2026, US 10y 2017–2026).'],
      ['<b>Reference study range · observation</b> — study upper bound = close × 1.10 (+10%) · study lower bound = close × 0.90 (−10%) · max observation 60 days — a ±10% reference band from the close. The support zone is a 5-day/20-day MA band shown for reference; a close inside the band is recorded as a public Support-Zone Study observation (a quantitative reference record, not a trading signal or recommendation).'],
      ['<b>ETFs · new listings</b> — ETFs and leveraged products use the same six features; leveraged/inverse ETFs are capped at grade B with a volatility-decay warning. Stocks listed under 120 sessions have missing features treated as neutral (0) and show a “new listing” notice.'],
      ['<b>Tier Movers · 5 unified scores</b> — latest close (T) and prior session (T-1) scored by the same v8 95:5 engine. All five unified bars (long-term trend position, volume &amp; value flow, relative strength, momentum, valuation) enter the 100-point total; only the support zone stays reference information outside the score.']
    ],
    ja: [
      ['<b>v8-trendflow-1.2 · v8 TrendFlow 95:5 統合 100点</b> — <b>TrendFlow 95%</b>（出来高3項目 vr5・tvt・dayvol は当日の市場中央値で割った相対値ベース、6つの主要ファクター：① 200日線の上 ② 250日高安レンジ内の位置 ③ 50日線 &gt; 200日線 ④ 5日/20日出来高比 ⑤ 5日/20日売買代金トレンド ⑥ 当日出来高比。z標準化平均を 100 × sigmoid(2.2 × z_bar) に変換し、200日線の下＋250日レンジ30〜60%の位置に −8点ペナルティ）＋ <b>補助 5%</b>（相対強度 RS・モメンタム RSI・バリュエーション PER/PBR の3軸平均 0〜100）。カードの5大統合バーは長期トレンド位置 47.5%・出来高・売買代金の流れ 47.5%・相対強度 1.67%・モメンタム 1.67%・バリュエーション 1.66% です。'],
      ['<b>評価</b> — 韓国 S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73、その他9市場 S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87、それ未満 C。境界は学習区間の分位15/35/65%で固定し、アウト・オブ・サンプルで検証（韓国5年 2022〜2026・米国10年 2017〜2026）。'],
      ['<b>研究基準上限・下限・観察</b> — 研究基準上限＝終値×1.10（+10%）・研究基準下限＝終値×0.90（−10%）・最大観察60日 — 終値比 ±10% 参考レンジです。サポート参考帯は5日・20日線ベースの帯として参考表示し、終値が帯内に入ると公開クオンツ研究（Support-Zone Study）の観察記録として残します（売買シグナル・推奨ではありません）。'],
      ['<b>ETF・新規上場</b> — ETF・レバレッジも同じ6ファクターで採点し、レバレッジ・インバースETFは最大B評価・ボラティリティ減衰警告を適用。上場120営業日未満は欠損ファクターを中立（0）とし「上場初期」の案内を表示します。'],
      ['<b>格付変動(Tier Movers)・5大統合スコア</b> — 最新終値日(T)と前営業日(T-1)を同じv8 95:5エンジンで計算。カードの5大統合バー（長期トレンド位置・出来高・売買代金の流れ・相対強度・モメンタム・バリュエーション）はすべて100点の総合点に反映され、サポート参考帯のみスコア対象外の参考情報です。']
    ],
    zh: [
      ['<b>v8-trendflow-1.2 · v8 TrendFlow 95:5 综合 100 分</b> — <b>TrendFlow 95%</b>（成交量 3 因子 vr5·tvt·dayvol 以当日市场中枢值归一后的相对值为准；6 大核心因子：① 200 日均线上方 ② 250 日高低区间内位置 ③ 50 日均线 &gt; 200 日均线 ④ 5日/20日成交量比 ⑤ 5日/20日成交额趋势 ⑥ 当日成交量比；z 标准化均值经 100 × sigmoid(2.2 × z_bar) 映射，在“200 日均线下方且 250 日位置 30~60%”时扣 −8 分）＋ <b>辅助 5%</b>（相对强度 RS·动量 RSI·估值 PER/PBR 三轴均值 0~100）。卡片的 5 大统一条形为长期趋势位置 47.5%·成交量·成交额流向 47.5%·相对强度 1.67%·动量 1.67%·估值 1.66%。'],
      ['<b>等级</b> — 韩国 S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73；其余 9 个市场 S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87；其下为 C。门槛为训练区间 15/35/65 分位，固定后在样本外验证（韩国 5 年 2022~2026 · 美国 10 年 2017~2026）。'],
      ['<b>研究基准上限·下限·观察</b> — 研究基准上限 = 收盘 × 1.10（+10%）· 研究基准下限 = 收盘 × 0.90（−10%）· 最长观察 60 天 — 较收盘价 ±10% 参考区间。支撑参考区为 5 日/20 日均线区间供参考，收盘落入区间内即记为公开量化研究（Support-Zone Study）的观察记录，并非交易信号或推荐。'],
      ['<b>ETF·新上市</b> — ETF·杠杆产品同样以 6 个因子评分；杠杆/反向 ETF 最高 B 级并附波动损耗警示。上市不足 120 个交易日时缺失因子按中性（0）处理并显示“上市初期”提示。'],
      ['<b>等级变动(Tier Movers)·5 大综合评分</b> — 最新收盘日(T)与上一交易日(T-1)用同一 v8 95:5 引擎计算。卡片的 5 大统一条形（长期趋势位置·成交量·成交额流向·相对强度·动量·估值）全部计入 100 分总分，仅支撑参考区为不计分的参考信息。']
    ],
    id: [
      ['<b>v8-trendflow-1.2 · v8 TrendFlow 95:5 terpadu 100 poin</b> — <b>TrendFlow 95%</b> (tiga fitur volume vr5·tvt·dayvol dinormalkan dengan median pasar hari itu; 6 fitur inti: ① di atas MA 200 hari ② posisi dalam rentang 250 hari ③ MA 50 &gt; MA 200 ④ rasio volume 5/20 hari ⑤ tren nilai transaksi 5/20 hari ⑥ rasio volume hari ini; rata-rata z dipetakan ke 100 × sigmoid(2.2 × z_bar), penalti −8 saat harga di bawah MA 200 dan di zona 30–60% rentang 250 hari) + <b>5% tambahan</b> (rata-rata kekuatan relatif RS, momentum RSI, valuasi PER/PBR 0–100). Lima batang terpadu: posisi tren jangka panjang 47.5% · volume &amp; arus nilai transaksi 47.5% · kekuatan relatif 1.67% · momentum 1.67% · valuasi 1.66%.'],
      ['<b>Peringkat</b> — Korea S ≥ 77.33 / A ≥ 50.57 / B ≥ 31.73; sembilan pasar lain S ≥ 72.42 / A ≥ 64.42 / B ≥ 33.87; di bawahnya C. Batas adalah persentil 15/35/65 periode latih yang dibekukan lalu diuji out-of-sample (Korea 5 tahun 2022–2026, AS 10 tahun 2017–2026).'],
      ['<b>Batas atas/bawah studi · observasi</b> — batas atas studi = penutupan × 1.10 (+10%) · batas bawah studi = penutupan × 0.90 (−10%) · observasi maksimal 60 hari — rentang referensi ±10% dari penutupan. Zona support adalah pita MA 5/20 hari untuk referensi; penutupan di dalam pita dicatat sebagai observasi studi kuantitatif publik (Support-Zone Study), bukan sinyal trading atau rekomendasi.'],
      ['<b>ETF · IPO baru</b> — ETF dan produk leverage memakai 6 fitur yang sama; ETF leverage/inverse dibatasi peringkat B dengan peringatan peluruhan volatilitas. IPO < 120 sesi: fitur hilang dianggap netral (0) dan menampilkan info “IPO baru”.'],
      ['<b>Tier Movers · 5 skor terpadu</b> — penutupan terbaru (T) dan sesi sebelumnya (T-1) dihitung dengan mesin v8 95:5 yang sama. Kelima batang terpadu (posisi tren jangka panjang · volume &amp; arus nilai transaksi · kekuatan relatif · momentum · valuasi) masuk ke total 100 poin; hanya zona support yang tetap referensi di luar skor.']
    ]
  };
  function rulesList() {
    return V8_RULES[state.lang] || V8_RULES.en;
  }
  var FOOT_LINKS = [['track-record', 'nav_track_record'], ['guides', 'nav_guides'], ['methodology', 'nav_methodology'], ['glossary', 'nav_glossary'], ['about', 'nav_about'], ['contact', 'nav_contact'],
    ['privacy', 'nav_privacy'], ['terms', 'nav_terms'], ['disclaimer', 'nav_disclaimer']];
  var SITE_ORIGIN = 'https://stocktierglobal.com/';
  function isMiniHost() {
    var m = document.querySelector ? document.querySelector('meta[name="st-runtime"]') : null;
    if (m && m.getAttribute('content') === 'mini') return true;
    return /\/mini-apps\//.test(location.pathname || '');
  }
  function renderTopNav() {
    var el = $('mainNav'); if (!el) return;
    var mini = isMiniHost();
    var q = '?lang=' + state.lang + (useHant() ? '&hant=1' : '');
    var bs = $('brandPulse');
    if (bs) {
      var bt = $('brandPulseTxt'); if (bt) bt.textContent = t('nav_pulse');
      bs.setAttribute('href', (mini ? SITE_ORIGIN + 'pulse/' : 'pulse/') + q);
      bs.setAttribute('aria-label', 'StockTier Market Pulse — ' + t('nav_pulse'));
    }
    /* 상단 메뉴 v2 — 핵심 4개(📊 Tier Board · 🔁 ETF Tiers ↗ · 🏆 Track Record · ⚔️ Stock vs Stock)만 노출,
       🎮 ChartTier · Guides · Methodology · Glossary · About · Contact 는 작은 More ▾ 드롭다운(DOM 에는 일반 <a href> 로 그대로 존재) */
    function navLink(href, labelHtml, o) {
      o = o || {};
      return '<a href="' + esc(href) + '"' + (o.cur ? ' aria-current="page"' : '') + (o.foot ? ' data-foot="' + o.foot + '"' : '') +
        (o.cls ? ' class="' + o.cls + '"' : '') + '>' + labelHtml +
        (o.live ? '<span class="tr-live-badge" aria-hidden="true"><i></i>' + esc(t('tr_badge')) + '</span>' : '') + '</a>';
    }
    var html = '';
    html += navLink(mini ? '#' : 'index.html', '<span class="ni" aria-hidden="true">📊</span>' + esc(t('nav_board')), { cur: true });
    html += navLink((mini ? SITE_ORIGIN + 'etf/' : 'etf/') + q, '<span class="ni" aria-hidden="true">🔁</span>' + esc(t('nav_etf')) + '<span class="nm-ar" aria-hidden="true">↗</span>', { foot: 'etf' });
    html += navLink('track-record/' + q, '<span class="ni" aria-hidden="true">🏆</span>' + esc(t('nav_track_record')), { foot: 'track-record', cls: 'tr-live', live: true });
    html += navLink((mini ? SITE_ORIGIN + 'compare/' : 'compare/') + q, '<span class="ni" aria-hidden="true">⚔️</span>' + esc(t('nav_vs')), { foot: 'compare' });
    var moreItems = [
      { key: 'nav_guides', href: 'guides/' + q, foot: 'guides' },
      { key: 'nav_methodology', href: 'methodology/' + q, foot: 'methodology' },
      { key: 'nav_glossary', href: 'glossary/' + q, foot: 'glossary' },
      { key: 'nav_about', href: 'about/' + q, foot: 'about' },
      { key: 'nav_contact', href: 'contact/' + q, foot: 'contact' },
      { key: 'nav_charttier', href: (mini ? SITE_ORIGIN + 'charttier/' : 'charttier/') + q, foot: 'charttier' }
    ];
    html += '<details class="nav-more"><summary class="nav-more-btn" aria-haspopup="true">' + esc(t('nav_more')) +
      ' <span class="nm-caret" aria-hidden="true">▾</span></summary><div class="nav-more-menu">';
    for (var i = 0; i < moreItems.length; i++) {
      html += navLink(moreItems[i].href, esc(t(moreItems[i].key)), { foot: moreItems[i].foot });
    }
    html += '</div></details>';
    el.innerHTML = html;
  }
  function renderFootNav() {
    var el = $('footNav'); if (!el) return;
    var mini = isMiniHost();
    var html = '<span class="fn-title">' + esc(t('foot_nav_title')) + '</span>';
    FOOT_LINKS.forEach(function (l, i) {
      if (i) html += '<span class="fn-dot" aria-hidden="true">·</span>';
      html += '<a href="' + l[0] + '/?lang=' + state.lang + (useHant() ? '&hant=1' : '') + '" data-foot="' + l[0] + '">' + esc(t(l[1])) + '</a>';
    });
    html += '<span class="fn-dot" aria-hidden="true">·</span><a class="fn-charttier" href="' + SITE_ORIGIN + 'charttier/?lang=' + state.lang + (useHant() ? '&hant=1' : '') + '">🎮 ChartTier</a>';
    html += '<span class="fn-dot" aria-hidden="true">·</span><a class="fn-compare" href="' + (mini ? SITE_ORIGIN + 'compare/' : 'compare/') + '?lang=' + state.lang + (useHant() ? '&hant=1' : '') + '" data-foot="compare">' + esc(t('nav_compare')) + ' ⇄</a>';
    html += '<span class="fn-dot" aria-hidden="true">·</span><a class="fn-x" href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer" aria-label="' + esc(t('x_follow')) + '"><span aria-hidden="true">𝕏</span> @Stocktierglobal</a>';
    el.innerHTML = html;
  }
  function openSiteInfo(slug, label) {
    $('infoTitle').textContent = label;
    $('infoBody').innerHTML = '<p class="info-lead">' + esc(t('info_lead', { name: label })) + '</p>' +
      '<a class="info-link" href="' + SITE_ORIGIN + slug + '/?lang=' + state.lang + (useHant() ? '&hant=1' : '') + '" target="_blank" rel="noopener noreferrer">' + esc(t('info_open', { name: label })) + ' ↗</a>' +
      '<p class="info-note">' + esc(t('info_note')) + '</p>';
    showModal('infoModal');
  }
  function renderRules() {
    var m = curMeta();
    var items = rulesList().map(function (r) { return '<li>' + ((state.lang === 'zh' && useHant()) ? toHant(r[0]) : r[0]) + '</li>'; }).join('');
    var extra = m.leverage_warning ? langField(m, 'leverage_warning') : '';
    /* 계산식 본문은 SEO·본문 유지 위해 DOM 에 그대로 두되, 홈에서는 <details> 기본 접힘으로 두고
       요약줄(<summary>)에만 언어별 제목을 보인다. 다시 그릴 때(언어 전환 등) 펼침 상태는 유지. */
    var prevFold = document.getElementById('rulesFold');
    var wasOpen = !!(prevFold && prevFold.open);
    $('rules').innerHTML = '<details class="rules-fold" id="rulesFold"><summary><h2>' + esc(t('rules_title')) + '</h2></summary>' +
      '<div class="rules-body"><ul>' + items + '</ul>' +
      '<p style="margin:8px 0 0">' + esc(langField(m, 'data_note')) + '</p>' +
      (extra ? '<p style="margin:6px 0 0">' + esc(extra) + '</p>' : '') + '</div></details>';
    if (wasOpen) $('rulesFold').open = true;
    $('footDisclaimer').textContent = langField(META, 'disclaimer') + ' · ' + t('foot_extra') + ' · StockTier Global · stocktierglobal.com';
    renderTopNav();
    renderFootNav();
  }

  /* ================= visitors ================= */
  function todayKST() { return new Date(Date.now() + 9 * 3600 * 1000).toISOString().slice(0, 10); }
  var visCache = null;
  function renderVisitors(today, total, local) {
    visCache = { today: today, total: total, local: local };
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
      var pv = { x: t('prov_label_x'), google: t('prov_label_google'), kakao: t('prov_label_kakao'), naver: t('prov_label_naver'), apple: t('prov_label_apple') }[c.provider] || c.provider;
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

  /* ================= 심플 한줄평 (one-liner) =================
     문구·라벨·변주 수 표는 src/oneliner.py 가 단일 원천(build_template.py 가 아래 자리에 주입).
     분류 규칙·임계값은 oneliner.py(_state_stock / _state_etf / TH_STOCK / TH_ETF) 과 동일하게 유지한다.
     상태 분기 후 티커 해시(sum(charCode)) % 변주 수 로 최종 키("상태__index")를 고른다. */
  /* __ONELINER_JS__ */
  var OL_STOCK_TH = { S: { flow_hi: 70, atr_lo: 1.9 }, A: { flow_hi: 60, rs_hi: 80, val_hi: 65 }, B: { rs_hi: 70, val_hi: 65, atr_lo: 2.0 }, C: { flow_hi: 60, flow_lo: 40, rs_lo: 25, atr_hi: 6.0 } };
  var OL_ETF_TH = { S: { flow_hi: 90, atr_lo: 0.9 }, A: { flow_hi: 65, rs_hi: 65, val_hi: 68 }, B: { rs_hi: 65, val_hi: 65, atr_lo: 1.0 }, C: { flow_hi: 60, flow_lo: 30, rs_lo: 40, atr_hi: 3.5 } };
  function olNum(v) { var n = parseFloat(v); return isFinite(n) ? n : null; }
  function olRank(g) { var r = ({ S: 3, A: 2, B: 1, C: 0 })[String(g || '').toUpperCase()]; return r == null ? -1 : r; }
  function olUni(s, key) {
    var rows = (s && s.unified) || [];
    for (var i = 0; i < rows.length; i++) { if (rows[i] && rows[i].key === key) return olNum(rows[i].score); }
    return null;
  }
  function olGe(v, T, k) { return v != null && T[k] != null && v >= T[k]; }
  function olLe(v, T, k) { return v != null && T[k] != null && v <= T[k]; }
  function olExtended(s) {
    var lv = s.levels || {}, ind = s.indicators || {}, feat = ((s.v8 || {}).features) || {};
    var close = olNum(s.close), supAvg = olNum(lv.support_avg), rsi = olNum(ind.rsi), pos = olNum(feat.pos250), hi = olNum(ind.high250);
    if (close == null) return false;
    if (pos != null && pos >= 80) return true;
    if (rsi != null && rsi >= 70) return true;
    if (hi != null && hi > 0 && close >= hi * 0.98) return true;
    if (supAvg != null && supAvg > 0 && close >= supAvg * 1.07) return true;
    return false;
  }
  function olNearSup(s) {
    var lv = s.levels || {}, close = olNum(s.close), sm = olNum(lv.support_max);
    return close != null && sm != null && close <= sm * 1.005;
  }
  function olBaseStock(s) {
    var g = String(s.grade || '').toUpperCase(), prev = s.prev || {}, pg = String(prev.grade || '').toUpperCase();
    var changed = !!s.grade_changed, lv = s.levels || {}, ind = s.indicators || {}, feat = ((s.v8 || {}).features) || {}, flags = s.flags || {};
    if (flags.new_listing) return 'new_listing';
    if (changed && g === 'S' && (pg === 'B' || pg === 'C')) return 's_jump';
    if (changed && g === 'A' && (pg === 'B' || pg === 'C')) return 'a_jump';
    if (changed && pg && g && olRank(pg) > olRank(g)) return ({ A: 'a_down', B: 'b_down', C: 'c_down' })[g] || 'c_down';
    var atr = olNum(ind.atr_pct), abv = olNum(feat.abv200);
    var ext = olExtended(s), ns = olNearSup(s), T = OL_STOCK_TH[g] || {};
    var flow = olUni(s, 'flow'), rs = olUni(s, 'rs'), val = olUni(s, 'val');
    if (g === 'S') {
      if (ext) { if (olGe(flow, T, 'flow_hi')) return 's_ext_flow'; if (olLe(atr, T, 'atr_lo')) return 's_ext_calm'; return 's_ext'; }
      if (ns) return 's_sup';
      if (olGe(flow, T, 'flow_hi')) return 's_flow';
      return 's_core';
    }
    if (g === 'A') {
      if (ext) return 'a_ext';
      if (ns) return 'a_sup';
      if (olGe(flow, T, 'flow_hi')) return 'a_flow';
      if (olGe(rs, T, 'rs_hi')) return 'a_rs';
      if (olGe(val, T, 'val_hi')) return 'a_val';
      return 'a_core';
    }
    if (g === 'B') {
      if (ext) return 'b_ext';
      if (ns) return 'b_sup';
      if (abv != null && abv === 0) return 'b_below';
      if (olGe(rs, T, 'rs_hi')) return 'b_rs';
      if (olGe(val, T, 'val_hi')) return 'b_val';
      if (olLe(atr, T, 'atr_lo')) return 'b_calm';
      return 'b_core';
    }
    if (ext) { if (olGe(flow, T, 'flow_hi')) return 'c_ext_flow'; return 'c_ext'; }
    if (ns) { if (olLe(flow, T, 'flow_lo')) return 'c_sup_dry'; return 'c_sup'; }
    if (abv != null && abv === 0) {
      if (olGe(atr, T, 'atr_hi')) return 'c_below_wild';
      if (olLe(flow, T, 'flow_lo')) return 'c_below_dry';
      if (olLe(rs, T, 'rs_lo')) return 'c_below_lag';
      return 'c_below';
    }
    return 'c_weak';
  }
  function olBaseEtf(s) {
    var g = String(s.grade || '').toUpperCase(), prev = s.prev || {}, pg = String(prev.grade || '').toUpperCase();
    var changed = !!s.grade_changed, flags = s.flags || {}, grp = String(s.group || ''), cat = String(s.cat || ''), ind = s.indicators || {}, feat = ((s.v8 || {}).features) || {};
    if (flags.new_listing) return 'new_listing';
    if (changed && g === 'S' && (pg === 'B' || pg === 'C')) return 's_jump';
    if (changed && g === 'A' && (pg === 'B' || pg === 'C')) return 'a_jump';
    if (changed && pg && g && olRank(pg) > olRank(g)) return ({ A: 'a_down', B: 'b_down', C: 'c_down' })[g] || 'c_down';
    if (flags.leveraged || cat === 'inverse') return 'etf_leverage';
    if (cat === 'cash') return 'etf_cash';
    if (flags.commodity || grp.indexOf('commodity') >= 0 || cat === 'commodity') return 'etf_commodity';
    if (flags.bond || grp.indexOf('bond') >= 0 || cat.indexOf('bond') >= 0) return g === 'S' || g === 'A' ? 'etf_bond_sa' : 'etf_bond_weak';
    var atr = olNum(ind.atr_pct), abv = olNum(feat.abv200);
    var ext = olExtended(s), ns = olNearSup(s), T = OL_ETF_TH[g] || {};
    var flow = olUni(s, 'flow'), rs = olUni(s, 'rs'), val = olUni(s, 'val');
    if (g === 'S') {
      if (ext) { if (olGe(flow, T, 'flow_hi')) return 's_ext_flow'; if (olLe(atr, T, 'atr_lo')) return 's_ext_calm'; return 's_ext'; }
      if (ns) return 's_sup';
      if (cat === 'dividend') return 'etf_dividend_sa';
      if (olGe(flow, T, 'flow_hi')) return 's_flow';
      return 's_core';
    }
    if (g === 'A') {
      if (ext) return 'a_ext';
      if (ns) return 'a_sup';
      if (cat === 'dividend') return 'etf_dividend_sa';
      if (olGe(flow, T, 'flow_hi')) return 'a_flow';
      if (olGe(rs, T, 'rs_hi')) return 'a_rs';
      if (olGe(val, T, 'val_hi')) return 'a_val';
      return 'a_core';
    }
    if (g === 'B') {
      if (ext) return 'b_ext';
      if (ns) return 'b_sup';
      if (abv != null && abv === 0) return 'b_below';
      if (olGe(rs, T, 'rs_hi')) return 'b_rs';
      if (olGe(val, T, 'val_hi')) return 'b_val';
      if (olLe(atr, T, 'atr_lo')) return 'b_calm';
      return 'b_core';
    }
    if (ext) { if (olGe(flow, T, 'flow_hi')) return 'c_ext_flow'; return 'c_ext'; }
    if (ns) { if (olLe(flow, T, 'flow_lo')) return 'c_sup_dry'; return 'c_sup'; }
    if (abv != null && abv === 0) {
      if (olGe(atr, T, 'atr_hi')) return 'c_below_wild';
      if (olLe(flow, T, 'flow_lo')) return 'c_below_dry';
      if (olLe(rs, T, 'rs_lo')) return 'c_below_lag';
      return 'c_below';
    }
    return 'c_weak';
  }
  function olHash(t) { var str = String(t == null ? '' : t), n = 0; for (var i = 0; i < str.length; i++) n += str.charCodeAt(i); return n; }
  function olKeyFrom(base, s) {
    var cnt = (OL_DATA.counts && OL_DATA.counts[base]) || 1;
    var tk = (s && s.ticker != null) ? s.ticker : '';
    return base + '__' + (olHash(tk) % cnt);
  }
  function olKey(s) { return olKeyFrom(olBaseStock(s), s); }
  function olKeyEtf(s) { return olKeyFrom(olBaseEtf(s), s); }
  window.__stOneLiner = function (s) { var k = olKey(s); return { key: k, text: olText(k) }; };
  window.__stOneLinerEtf = function (s) { var k = olKeyEtf(s); return { key: k, text: olText(k) }; };
  window.__stOneLinerText = function (k, lang) { var row = OL_DATA.texts[k] || OL_DATA.texts[OL_DATA.fallback]; return row ? (row[lang] || row.en || '') : ''; };
  window.__stOneLinerKeys = function () { return Object.keys(OL_DATA.texts || {}); };

  /* ================= detail: card + verdict + basis ================= */
  function lvVal(txt, extraCls) {
    var len = String(txt).length;
    var fs = len <= 8 ? 15 : (len <= 11 ? 13.5 : (len <= 14 ? 12 : (len <= 17 ? 11 : 10.5)));
    var html = esc(txt);
    return '<b class="lv-val' + (extraCls ? ' ' + extraCls : '') + '" style="font-size:' + fs + 'px">' + html + '</b>';
  }
  function lvAvgFs(txt) {
    var len = String(txt).length;
    return len <= 9 ? 11.5 : (len <= 12 ? 11 : (len <= 15 ? 10.25 : (len <= 19 ? 9.5 : 8.8)));
  }
  /* ================= 5대 통합 점수 (95:5) =================
     v8 TrendFlow 95% + 보조 3축(상대강도·모멘텀·가치) 5% = 100% 통합 점수.
     카드·스코어카드 PNG에서는 5개의 같은 양식 가로 막대로만 보여 준다. */
  function unifiedRows(s) {
    var rows = (s && s.unified) || [];
    if (!rows.length) return [];
    var rs = s.rs || {}, val = s.valuation || {}, ind = s.indicators || {}, mom = (s.signals && s.signals.momentum) || {};
    var isEtf = val.basis === 'etf' || (s.kind && s.kind !== 'stock');
    return rows.map(function (u) {
      var r = { key: u.key, score: Number(u.score) || 0, weight: u.weight, label: '', sub: '' };
      if (u.key === 'trend') { r.label = t('u_trend'); r.sub = t('u_trend_sub'); }
      else if (u.key === 'flow') { r.label = t('u_flow'); r.sub = t('u_flow_sub'); }
      else if (u.key === 'rs') {
        r.label = t('u_rs');
        r.sub = rs.excess_avg_pp == null ? t('u_na') : t('u_rs_sub', { v: fmtPp(rs.excess_avg_pp), a: fmtPp(rs.excess10_pp), b: fmtPp(rs.excess20_pp) });
      } else if (u.key === 'mom') {
        r.label = t('u_mom');
        var rsi = (mom.rsi != null && isFinite(Number(mom.rsi))) ? Number(mom.rsi) : ((ind.rsi != null && isFinite(Number(ind.rsi))) ? Number(ind.rsi) : null);
        r.sub = rsi == null ? t('u_na') : t('u_mom_sub', { rsi: rsi.toFixed(1), r: rs.ret20_pct != null ? signedPct(rs.ret20_pct) : t('u_na') });
      } else if (u.key === 'val') {
        r.label = t('u_val');
        if (isEtf) r.sub = t('u_val_etf_sub');
        else if (val.rel != null) r.sub = t('u_val_sub', { rel: Number(val.rel).toFixed(2), per: (val.per != null && Number(val.per) > 0) ? Number(val.per).toFixed(2) + 'x' : '—', pbr: (val.pbr != null && Number(val.pbr) > 0) ? Number(val.pbr).toFixed(2) + 'x' : '—' });
        else r.sub = st(val, 'value_state') || t('u_na');
      }
      return r;
    });
  }
  function unifiedRowHTML(u) {
    var w = Math.max(3, Math.min(100, Math.round(u.score)));
    return '<div class="ubar" data-key="' + esc(u.key) + '">' +
      '<div class="ubar-top"><span class="ubar-lab">' + esc(u.label) + '</span>' +
      '<span class="ubar-num">' + fmtScore(u.score) + '</span></div>' +
      '<div class="ubar-track" role="img" aria-label="' + esc(u.label + ' ' + fmtScore(u.score) + ' / 100') + '"><span class="ubar-fill" style="width:' + w + '%"></span></div>' +
      '<div class="ubar-sub">' + esc(u.sub) + '</div>' +
    '</div>';
  }
  function unifiedJudgeText(s, u) {
    if (u.key === 'trend') return [judgeTextV8(s, 'abv200'), judgeTextV8(s, 'pos250'), judgeTextV8(s, 'a50')].join(' · ');
    if (u.key === 'flow') return [judgeTextV8(s, 'vr5'), judgeTextV8(s, 'tvt'), judgeTextV8(s, 'dayvol')].join(' · ');
    if (u.key === 'rs') return judgeText(s, 'rs');
    if (u.key === 'mom') return judgeText(s, 'momentum');
    return judgeText(s, 'value');
  }
  function unifiedJudgeRowHTML(s, u) {
    return '<div class="judge-row"><span class="j-label">' + esc(u.label) + '</span><span class="j-desc">' + esc(unifiedJudgeText(s, u)) + '</span><span class="j-score">' + fmtScore(u.score) + '/100</span></div>';
  }
  function volInfo(s) {
    var ind = (s && s.indicators) || {};
    var a = (ind.atr_pct != null && isFinite(Number(ind.atr_pct))) ? Number(ind.atr_pct) : null;
    if (a == null) return null;
    var lvl = a >= 6 ? 'high' : (a >= 3 ? 'medium' : 'low');
    return { level: lvl, atr: a, label: t('vol_' + (lvl === 'medium' ? 'med' : lvl)) };
  }
  /* ================= Reference range bar (glass + neon glow) — replaces the 3-box levels ================= */
  function rangeBarGeom(s) {
    var lv = s.levels;
    var exitV = Number(lv.exit), resV = Number(lv.resistance), closeV = Number(s.close);
    var supMin = Number(lv.support_min), supMax = Number(lv.support_max), supAvg = Number(lv.support_avg);
    /* 트랙 범위 = min(이탈, 지지 하단, 현재) ~ max(저항, 지지 상단, 현재) + 4% 여유
       — 지지 참고대가 하방 이탈보다 아래인 저변동성 종목에서도 파란 점·밴드가 왼쪽, 빨간 이탈 점이 그 오른쪽에 분리된다. */
    var lo = Math.min(exitV, supMin, closeV), hi = Math.max(resV, supMax, closeV);
    var pad = (hi - lo) * 0.04 || 1; lo -= pad; hi += pad;
    var dom = hi - lo;
    if (!isFinite(dom) || Math.abs(dom) < 1e-9) dom = 1;
    function pos(v) { var p = (Number(v) - lo) / dom; return isFinite(p) ? Math.max(0, Math.min(1, p)) : 0; }
    var pExit = pos(exitV), pRes = pos(resV);
    return { exitV: exitV, resV: resV, closeV: closeV, supMin: supMin, supMax: supMax, supAvg: supAvg,
      pLo: pos(supMin), pAvg: pos(supAvg), pHi: pos(supMax), pNow: pos(closeV), pExit: pExit, pRes: pRes,
      exitAlign: pExit <= 0.07 ? 'left' : 'center', resAlign: pRes >= 0.93 ? 'right' : 'center' };
  }
  function rangeBarHTML(s) {
    var lv = s.levels, cur = s.currency, g = rangeBarGeom(s);
    function pc(v) { return (Math.max(0, Math.min(1, v)) * 100).toFixed(2) + '%'; }
    /* gradient stops follow the real price positions: support blue · exit red · now pin · resistance green */
    var marks = [[g.pLo, '#60A5FA'], [g.pHi, '#60A5FA'], [g.pExit, '#FF5C6C'], [g.pRes, '#22C55E'], [g.pNow, 'var(--rb-now)']];
    marks.sort(function (a, b) { return a[0] - b[0]; });
    var gstops = [[marks[0][1], 0]].concat(marks).concat([[marks[marks.length - 1][1], 1]]);
    var grad = 'linear-gradient(90deg,' + gstops.map(function (x) { return x[1] + ' ' + pc(x[0]); }).join(',') + ')';
    var singleSup = isSingleSupport(lv);
    var supTxt = singleSup ? price(g.supMin, cur) : (price(g.supMin, cur) + '~' + price(g.supMax, cur));
    var supSub = singleSup ? pctClose((g.supMin / g.closeV - 1) * 100) : t('lv_avg', { v: price(g.supAvg, cur) });
    var aria = t('rb_aria', { exit: price(lv.exit, cur), sup: supTxt, avg: price(lv.support_avg, cur), now: price(s.close, cur), res: price(lv.resistance, cur) });
    return '<div class="rangebar" role="img" data-rb="1" aria-label="' + esc(aria) + '" style="--rb-now-x:' + (g.pNow * 100).toFixed(2) + '%">' +
      '<div class="rb-head">' +
        '<span class="rb-title"><i class="rb-ey"></i>' + esc(t('rb_title')) + '<em>' + esc(t('rb_kicker')) + '</em></span>' +
        '<span class="rb-range">' + esc(t('rb_range')) + '</span>' +
      '</div>' +
      '<div class="rb-stage">' +
        '<div class="rb-nowcap" data-anchor="' + g.pNow.toFixed(4) + '" style="left:' + (g.pNow * 100).toFixed(2) + '%"><span class="rb-nowcap-lab">' + esc(t('rb_now')) + '</span><span class="rb-nowcap-px">' + esc(price(s.close, cur)) + '</span></div>' +
        '<div class="rb-glow" style="background:' + grad + '"></div>' +
        '<div class="rb-track" style="background:' + grad + '"></div>' +
        '<div class="rb-band" style="left:' + (g.pLo * 100).toFixed(2) + '%;width:' + ((g.pHi - g.pLo) * 100).toFixed(2) + '%"></div>' +
        '<span class="rb-pt rb-exit" style="left:' + (g.pExit * 100).toFixed(2) + '%"></span>' +
        '<span class="rb-pt rb-sup" style="left:' + (g.pAvg * 100).toFixed(2) + '%"></span>' +
        '<span class="rb-pt rb-res" style="left:' + (g.pRes * 100).toFixed(2) + '%"></span>' +
        '<span class="rb-pt rb-now" style="left:' + (g.pNow * 100).toFixed(2) + '%"><span class="rb-halo"></span><span class="rb-core"></span></span>' +
      '</div>' +
      '<div class="rb-labels">' +
        '<div class="rb-lab rb-exit" data-role="exit" data-anchor="' + g.pExit.toFixed(4) + '" data-align="' + g.exitAlign + '">' +
          '<span class="rb-chip"><i></i>' + esc(t('rb_exit')) + '</span>' +
          '<span class="rb-price">' + esc(price(lv.exit, cur)) + '</span>' +
          '<span class="rb-sub rb-neg">' + esc(pctClose(lv.pct_to_exit_from_close)) + '</span>' +
        '</div>' +
        '<div class="rb-lab rb-sup" data-role="sup" data-anchor="' + g.pAvg.toFixed(4) + '" data-align="center">' +
          '<span class="rb-chip"><i></i>' + esc(t('rb_support')) + '</span>' +
          '<span class="rb-price' + (singleSup ? '' : ' rb-sm') + '">' + esc(supTxt) + '</span>' +
          '<span class="rb-sub">' + esc(supSub) + '</span>' +
        '</div>' +
        '<div class="rb-lab rb-res" data-role="res" data-anchor="' + g.pRes.toFixed(4) + '" data-align="' + g.resAlign + '">' +
          '<span class="rb-chip"><i></i>' + esc(t('rb_resistance')) + '</span>' +
          '<span class="rb-price">' + esc(price(lv.resistance, cur)) + '</span>' +
          '<span class="rb-sub ' + (lv.pct_to_resistance_from_close >= 0 ? 'rb-pos' : 'rb-neg') + '">' + esc(pctClose(lv.pct_to_resistance_from_close)) + '</span>' +
        '</div>' +
      '</div>' +
    '</div>';
  }
  /* 라벨 4개를 실제 가격 위치(anchor) 순서로 좌→우 배치한다. 현재가가 지지 참고대보다 낮은 종목에서도
     핀과 라벨 순서가 어긋나지 않고, 좁은 모바일 폭에서는 글자 크기를 줄여 절대 겹치지 않게 한다. */
  function placeRangeLabels(order, W, gap) {
    var n = order.length, i, out = [], want = [];
    for (i = 0; i < n; i++) {
      var it = order[i];
      if (it.al === 'left') want[i] = 0;
      else if (it.al === 'right') want[i] = W - it.w;
      else want[i] = it.a * W - it.w / 2;
      want[i] = Math.max(0, Math.min(W - it.w, want[i]));
    }
    /* 왼쪽 → 오른쪽: 왼쪽 이웃과 부딪히면 오른쪽으로 민다 (왼쪽 고정 라벨은 0에 고정) */
    for (i = 0; i < n; i++) {
      if (order[i].al === 'left') out[i] = 0;
      else out[i] = (i === 0) ? want[i] : Math.max(want[i], out[i - 1] + order[i - 1].w + gap);
    }
    /* 오른쪽 → 왼쪽: 오른쪽 이웃과 부딪히면 왼쪽으로 당긴다 (오른쪽 고정 라벨은 오른쪽 끝에 고정) */
    for (i = n - 1; i >= 0; i--) {
      if (order[i].al === 'right') out[i] = W - order[i].w;
      else if (i < n - 1) out[i] = Math.min(out[i], out[i + 1] - order[i].w - gap);
    }
    /* 가장 왼쪽 라벨이 화면 밖이면 전체를 오른쪽으로, 오른쪽 라벨이 넘치면 왼쪽으로 민다 (가운데 정렬 라벨 포함) */
    if (out[0] < 0) {
      var sh0 = -out[0];
      for (i = 0; i < n; i++) out[i] += sh0;
    }
    if (out[n - 1] + order[n - 1].w > W) {
      var sh1 = out[n - 1] + order[n - 1].w - W;
      for (i = 0; i < n; i++) out[i] -= sh1;
    }
    /* now 라벨이 핀보다 오른쪽으로 밀렸으면 왼쪽 이웃 라벨들과 함께 최대한 왼쪽으로 당겨 핀 위로 되돌린다 */
    var iNow = -1;
    for (i = 0; i < n; i++) if (order[i].role === 'now') { iNow = i; break; }
    if (iNow > 0) {
      var need = out[iNow] - want[iNow];
      if (need > 0.3) {
        var lo = iNow - 1;
        while (lo >= 0 && order[lo].al !== 'left') lo--;
        lo += 1;
        if (lo < iNow) {
          var leftEdge = lo === 0 ? 0 : (out[lo - 1] + order[lo - 1].w + gap);
          var slack = out[lo] - leftEdge;
          var shift = Math.min(need, Math.max(0, slack));
          if (shift > 0.3) for (var q = lo; q <= iNow; q++) out[q] -= shift;
        }
      }
    }
    return out;
  }
  function layoutRangeBar(bar) {
    if (!bar || !bar.classList) return true;
    var wrap = bar.querySelector('.rb-labels');
    if (!wrap) return true;
    var W = wrap.clientWidth;
    if (!W) return false;
    var els = Array.prototype.slice.call(wrap.querySelectorAll('.rb-lab'));
    if (els.length < 2) return true;
    var cs = window.getComputedStyle ? window.getComputedStyle(bar) : null;
    var u = cs ? (parseFloat(cs.getPropertyValue('--u')) || 1) : 1;
    var gap = Math.max(3, 5 * u);
    function measure() {
      return els.map(function (e, i) {
        var r = e.getBoundingClientRect();
        return { el: e, role: e.getAttribute('data-role') || '', a: parseFloat(e.getAttribute('data-anchor')) || 0,
          al: e.getAttribute('data-align') || 'center', w: r.width, i: i };
      });
    }
    if (bar.getAttribute('data-rb-fit')) { bar.removeAttribute('data-rb-fit'); bar.style.setProperty('--rb-f', '1'); }
    var fit = 1, items, order, out, ok = false;
    for (var round = 0; round < 8; round++) {
      items = measure();
      var sumW = 0;
      for (var s = 0; s < items.length; s++) sumW += items[s].w;
      var usable = W - gap * (items.length - 1) - 2 * (items.length - 1);
      if (sumW > usable + 0.5 && fit > 0.5) {
        fit = Math.max(0.5, fit * (usable / sumW) * 0.985);
        bar.style.setProperty('--rb-f', fit.toFixed(3));
        bar.setAttribute('data-rb-fit', fit.toFixed(3));
        continue;
      }
      order = items.slice().sort(function (x, y) { return x.a - y.a || x.i - y.i; });
      out = placeRangeLabels(order, W, gap);
      ok = true;
      for (var v = 0; v < order.length; v++) {
        if (out[v] < -0.5 || out[v] + order[v].w > W + 0.5) ok = false;
        if (v > 0 && out[v] < out[v - 1] + order[v - 1].w + gap - 0.5) ok = false;
      }
      if (ok) break;
      if (fit <= 0.5) break;
      fit = Math.max(0.5, fit * 0.96);
      bar.style.setProperty('--rb-f', fit.toFixed(3));
      bar.setAttribute('data-rb-fit', fit.toFixed(3));
    }
    for (var n = 0; n < order.length; n++) order[n].el.style.left = out[n].toFixed(1) + 'px';
    /* 트랙 위 현재가 알약 — 알약 왼쪽 20% 지점이 NOW 핀 바로 위에 오도록(왼쪽에서 18u) 놓고,
       좌우로 넘칠 때만 클램프한다 (오른쪽 끝은 W - cw, 왼쪽 끝은 0). */
    var cap = bar.querySelector('.rb-nowcap');
    if (cap) {
      var cw = cap.getBoundingClientRect().width;
      var ca = parseFloat(cap.getAttribute('data-anchor')) || 0;
      var stg = bar.querySelector('.rb-stage');
      var sw = stg && stg.clientWidth ? stg.clientWidth : W;
      var cx = ca * sw - 18 * u;
      cx = Math.max(0, Math.min(sw - cw, cx));
      cap.style.left = cx.toFixed(1) + 'px';
      cap.style.transform = 'none';
    }
    bar.classList.add('rb-ready');
    return true;
  }
  function layoutRangeBars(root) {
    var list = (root || document).querySelectorAll('.rangebar[data-rb]');
    for (var i = 0; i < list.length; i++) {
      if (!layoutRangeBar(list[i])) scheduleRangeBarLayout(list[i]);
    }
  }
  function scheduleRangeBarLayout(bar) {
    if (bar.getAttribute('data-rb-q') === '1') return;
    var tries = parseInt(bar.getAttribute('data-rb-wait') || '0', 10) || 0;
    if (tries >= 10) return;
    bar.setAttribute('data-rb-q', '1');
    bar.setAttribute('data-rb-wait', String(tries + 1));
    requestAnimationFrame(function () {
      bar.removeAttribute('data-rb-q');
      if (!layoutRangeBar(bar)) scheduleRangeBarLayout(bar);
    });
  }
  /* ================= external chart links (same symbol rules as build_seo.py) ================= */
  var TV_EXCHANGE = {
    'NASDAQ': 'NASDAQ', 'NYSE': 'NYSE', 'NYSE Arca': 'AMEX', 'NYSE American': 'AMEX', 'Cboe': 'CBOE',
    'KOSPI': 'KRX', 'KOSDAQ': 'KRX', 'TSE': 'TSE', 'HKEX': 'HKEX', 'TWSE': 'TWSE', 'NSE': 'NSE',
    'TSX': 'TSX', 'ASX': 'ASX', 'Euronext Paris': 'EURONEXT', 'Euronext Amsterdam': 'EURONEXT',
    'XETRA': 'XETR', 'SIX Swiss': 'SIX', 'LSE': 'LSE', 'Borsa Italiana': 'MIL', 'BME Madrid': 'BME',
    'Nasdaq Copenhagen': 'OMXCOP', 'IDX': 'IDX'
  };
  function tvSymbol(s, mk) {
    var tk = String((s && s.ticker) || '').trim();
    var mkt = String((s && s.market) || '').trim();
    var ex = TV_EXCHANGE[mkt] || (mk === 'US' ? mk : mkt.toUpperCase());
    var sym = tk;
    if (mk !== 'KR' && mk !== 'US') {
      var base = tk.indexOf('.') >= 0 ? tk.split('.')[0] : tk;
      if (mk === 'HK') sym = base.replace(/^0+/, '') || '0';
      else if (mkt === 'Nasdaq Copenhagen') sym = base.replace(/-/g, '_');
      else if (mkt === 'LSE' && base === 'RR') sym = 'RR.';
      else sym = base;
    }
    return ex + ':' + sym;
  }
  function tvSymbolUrl(s, mk) { return 'https://www.tradingview.com/symbols/' + encodeURIComponent(tvSymbol(s, mk).replace(':', '-')); }
  function yahooSymbol(s, mk) {
    var tk = String((s && s.ticker) || '').trim();
    if (mk === 'KR') return tk + (String((s && s.market) || '') === 'KOSDAQ' ? '.KQ' : '.KS');
    return tk;
  }
  function yahooSymbolUrl(s, mk) { return 'https://finance.yahoo.com/quote/' + encodeURIComponent(yahooSymbol(s, mk)) + '/'; }
  function compareHref(s) {
    var mk = String((s && s.market_key) || '').toUpperCase();
    var tk = String((s && s.ticker) || '').trim();
    if (!mk || !tk) return '';
    var mini = isMiniHost();
    return (mini ? SITE_ORIGIN + 'compare/' : 'compare/') + '?a=' + mk + ':' + encodeURIComponent(tk) + '&lang=' + state.lang + (useHant() ? '&hant=1' : '');
  }
  function extLinksHTML(s) {
    var mk = String((s && s.market_key) || '').toUpperCase();
    if (!mk) return '';
    var tv = tvSymbolUrl(s, mk), yh = yahooSymbolUrl(s, mk);
    var cmp = compareHref(s);
    return '<div class="ext-links" role="group" aria-label="' + esc(t('ext_aria')) + '">' +
      '<a class="ext-pill" href="' + esc(tv) + '" target="_blank" rel="noopener">' + esc(t('ext_tv')) + '<span class="ext-arrow" aria-hidden="true">↗</span></a>' +
      '<a class="ext-pill" href="' + esc(yh) + '" target="_blank" rel="noopener">' + esc(t('ext_yh')) + '<span class="ext-arrow" aria-hidden="true">↗</span></a>' +
      (cmp ? '<a class="ext-pill cmp-pill" href="' + esc(cmp) + '">' + esc(t('detail_compare')) + '</a>' : '') +
    '</div>';
  }
  function cardHTML(s) {
    var lv = s.levels, cur = s.currency;
    var isEtf = s.model === 'etf4';
    var uniRows = unifiedRows(s);
    var uniHTML = uniRows.length
      ? '<div class="card-sec-title">' + esc(t('sec_unified')) + '</div><div class="ubars">' + uniRows.map(unifiedRowHTML).join('') + '</div>'
      : (function () {
          var keys = axisKeys(s);
          var axes = keys.map(function (k) {
            var val = s.breakdown[k], max = s.breakdown_max[k];
            var w = max ? Math.max(3, Math.min(100, Math.round(val / max * 100))) : 0;
            return '<div class="axis"><span class="ax-label">' + esc(axisShort(k)) + '</span><span class="ax-track"><span class="ax-fill" style="width:' + w + '%"></span></span><span class="ax-num">' + fmtScore(val) + '/' + max + '</span></div>';
          }).join('');
          return '<div class="card-sec-title">' + esc(isEtf ? t('sec_axes4') : t('sec_axes5')) + '</div><div class="axes">' + axes + '</div>';
        })();
    var pts = ['trend', 'flow', 'value', 'indicators'].map(function (k) {
      var p = (s.phrases[state.lang] || s.phrases.ko)[k];
      return '<div class="point"><span class="pt-tag">' + esc(p.tag) + '</span><span class="pt-text">' + esc(cleanBasis(p.text)) + '</span></div>';
    }).join('');
    var notices = langList(s, 'notices');
    var warnHTML = notices.length ? '<div class="card-notices">' + notices.map(function (n) {
      return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>';
    }).join('') + '</div>' : '';
    var badges = '';
    if (secNm(s)) badges += '<span class="badge">' + esc(secNm(s)) + '</span>';
    badges += '<span class="badge theme">' + esc(th(s)) + '</span>';
    gateBadges(s).forEach(function (b) {
      badges += '<span class="badge gate ' + b.tone + '" title="' + esc(b.title) + '">' + esc(b.detail) + '</span>';
    });
    var vi = volInfo(s);
    if (vi) badges += '<span class="badge vol ' + vi.level + '" title="ATR(14) ' + vi.atr.toFixed(1) + '%">' + esc(vi.label) + ' · ATR ' + vi.atr.toFixed(1) + '%</span>';
    if (s.flags.leveraged) badges += '<span class="badge lev">' + esc(s.kind === 'inv' ? t('card_inv') : t('card_lev')) + '</span>';
    if (s.flags.new_listing) badges += '<span class="badge new">' + esc(t('card_new', { n: s.history_days })) + '</span>';
    if (s.prev && s.prev.grade !== s.grade) badges += '<span class="badge move ' + (gRank(s.grade) > gRank(s.prev.grade) ? 'up' : 'down') + '">' + esc(t('card_prev') + ' ' + s.prev.grade + ' → ' + s.grade) + '</span>';

    var supAvgTxt = t('lv_avg', { v: price(lv.support_avg, cur) });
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
        '<div class="card-asof mono">' + esc(t('as_of')) + ' ' + esc(fmtDate(s.base_date)) + '</div>' +
      '</div>' +
    '</div>' +
    rangeBarHTML(s) +
    '<div class="lv-note">' + esc(t('lv_note', { avg: price(lv.support_avg, cur), res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support), rr: lv.risk_reward.toFixed(2), basis: cleanBasis(langField(lv, 'resistance_basis')) })) + '</div>' +
    warnHTML +
    uniHTML +
    '<div class="card-sec-title">' + esc(t('sec_points')) + '</div><div class="points">' + pts + '</div>' +
    extLinksHTML(s) +
    '<div class="card-foot">' + esc(t('card_disclaimer')) + '</div>' +
    '<div class="card-brand"><span>STOCKTIER GLOBAL · stocktierglobal.com</span><span>' + esc(t('as_of')) + ' ' + esc(fmtDate(s.base_date)) + '</span></div>';
  }

  function judgeText(s, k) {
    if (isV8(s) && V8_KEYS.indexOf(k) >= 0) return judgeTextV8(s, k);
    var lg = state.lang, f = s.flow || {}, rs = s.rs || {}, sig = s.signals || {};
    if (k === 'trend') {
      var tr = sig.trend || {};
      return st(tr, 'structure_state') + ' (+' + (tr.structure || 0) + ') · ' + t('boll_word') + ' ' + st(tr, 'bollinger_state') + ' (+' + (tr.bollinger || 0) + ')';
    }
    if (k === 'rs') {
      var base = st(rs, 'state') + (st(rs, 'note') ? ' · ' + st(rs, 'note') : '');
      if (rs.excess10_pp == null) return base;
      var bench = langField(rs, 'benchmark_label') || (lg === 'ko' ? '지수' : 'index');
      var a = fmtPp(rs.excess10_pp), b = fmtPp(rs.excess20_pp), r10 = signedPct(rs.ret10_pct).replace('%', ''), r20 = signedPct(rs.ret20_pct).replace('%', '');
      if (lg === 'ko') return base + ' — 10일 ' + a + ' · 20일 ' + b + ' (' + bench + ' 대비; 종목 10일 ' + r10 + '%, 20일 ' + r20 + '%)';
      if (lg === 'ja') return base + ' — 10日 ' + a + ' · 20日 ' + b + '（' + bench + ' 比；銘柄 10日 ' + r10 + '%、20日 ' + r20 + '%）';
      if (lg === 'zh') return base + ' — 10日 ' + a + ' · 20日 ' + b + '（较' + bench + '；个股10日 ' + r10 + '%、20日 ' + r20 + '%）';
      if (lg === 'id') return base + ' — 10 hari ' + a + ' · 20 hari ' + b + ' vs ' + bench + ' (saham 10 hari ' + r10 + '%, 20 hari ' + r20 + '%)';
      return base + ' — 10-day ' + a + ' · 20-day ' + b + ' vs ' + bench + ' (stock 10-day ' + r10 + '%, 20-day ' + r20 + '%)';
    }
    if (k === 'flow') {
      if (f.model === 'kr_supply') {
        if (lg === 'ko') return '최근 5거래일 외인·기관 동반 순매수 ' + f.both_buy_days + '일·단독 ' + f.single_buy_days + '일 (외국인 연속 순매수 ' + f.foreign_consec_buy + '일) · 거래량 20일 평균 대비 ' + f.volume_ratio_pct + '% (' + st(f, 'volume_state') + ')';
        if (lg === 'ja') return '直近5営業日の外国人・機関純買い：同時 ' + f.both_buy_days + '日・単独 ' + f.single_buy_days + '日（外国人連続純買い ' + f.foreign_consec_buy + '日）· 出来高は20日平均比 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
        if (lg === 'zh') return '近5个交易日外资与机构净买入：同步 ' + f.both_buy_days + '日·单边 ' + f.single_buy_days + '日（外资连续净买入 ' + f.foreign_consec_buy + '日）· 成交量为20日平均的 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
        if (lg === 'id') return 'Beli bersih asing & institusi 5 sesi terakhir: gabungan ' + f.both_buy_days + 'h · tunggal ' + f.single_buy_days + 'h (asing beruntun ' + f.foreign_consec_buy + 'h) · Volume ' + f.volume_ratio_pct + '% rata-rata 20 hari (' + st(f, 'volume_state') + ')';
        return 'Last 5 sessions — institutional & foreign flows: both ' + f.both_buy_days + 'd · single ' + f.single_buy_days + 'd (foreign streak ' + f.foreign_consec_buy + 'd) · Volume ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')';
      }
      var s1;
      if (lg === 'ko') s1 = '거래대금 20일 평균 대비 ' + f.volume_ratio_pct + '% (' + st(f, 'volume_state') + ')';
      else if (lg === 'ja') s1 = '売買代金は20日平均比 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
      else if (lg === 'zh') s1 = '成交额为20日平均的 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
      else if (lg === 'id') s1 = 'Nilai transaksi ' + f.volume_ratio_pct + '% dari rata-rata 20 hari (' + st(f, 'volume_state') + ')';
      else s1 = 'Turnover ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')';
      var s2;
      if (f.tv_trend_ratio_pct != null) {
        if (lg === 'ko') s2 = ' · 5일 거래대금 추세 ' + f.tv_trend_ratio_pct + '% (' + tvShort(f) + ')';
        else if (lg === 'ja') s2 = ' · 5日売買代金トレンド ' + f.tv_trend_ratio_pct + '%（' + tvShort(f) + '）';
        else if (lg === 'zh') s2 = ' · 5日成交额趋势 ' + f.tv_trend_ratio_pct + '%（' + tvShort(f) + '）';
        else if (lg === 'id') s2 = ' · tren arus 5 hari ' + f.tv_trend_ratio_pct + '% (' + tvShort(f) + ')';
        else s2 = ' · 5-day flow trend ' + f.tv_trend_ratio_pct + '% (' + tvShort(f) + ')';
      } else { s2 = ' · ' + tvShort(f); }
      return s1 + s2;
    }
    if (k === 'momentum') {
      var m = sig.momentum || {};
      return 'RSI(14) ' + (m.rsi != null ? m.rsi : '-') + ' — ' + st(m, 'state') + (st(m, 'note') ? ' · ' + st(m, 'note') : '');
    }
    var v = s.valuation || {};
    if (s.model === 'etf4') return st(v, 'value_state');
    var parts = [t('verdict_word') + st(v, 'value_state')];
    if (v.per != null) {
      var perTxt = (lg === 'en' ? 'P/E ' : 'PER ') + v.per.toFixed(2) + 'x';
      if (v.industry_per && v.industry_per > 0) {
        var pctv = Math.round((v.per / v.industry_per - 1) * 100);
        var sv = (pctv > 0 ? '+' : '') + pctv + '%';
        if (lg === 'ko') perTxt += ' (업종 평균 ' + v.industry_per.toFixed(2) + '배 대비 ' + sv + (pctv > 0 ? ' 높음' : (pctv < 0 ? ' 낮음' : ' 동일')) + ')';
        else if (lg === 'ja') perTxt += '（平均 ' + v.industry_per.toFixed(2) + '倍より ' + Math.abs(pctv) + '%' + (pctv > 0 ? '高い' : (pctv < 0 ? '低い' : '同水準')) + '）';
        else if (lg === 'zh') perTxt += '（较平均 ' + v.industry_per.toFixed(2) + '倍 ' + (pctv > 0 ? '高 ' + pctv + '%' : (pctv < 0 ? '低 ' + Math.abs(pctv) + '%' : '持平')) + '）';
        else if (lg === 'id') perTxt += ' (rata-rata ' + v.industry_per.toFixed(2) + 'x, ' + sv + ' vs rata-rata)';
        else perTxt += ' (peer ' + v.industry_per.toFixed(2) + 'x, ' + sv + ' vs peer)';
      }
      parts.push(perTxt);
    }
    if (v.pbr != null) {
      var pbrTxt = (lg === 'en' ? 'P/B ' : 'PBR ') + v.pbr.toFixed(2) + 'x';
      if (v.industry_pbr && v.industry_pbr > 0) {
        if (lg === 'ko') pbrTxt += ' (업종 평균 ' + v.industry_pbr.toFixed(2) + '배)';
        else if (lg === 'ja') pbrTxt += '（平均 ' + v.industry_pbr.toFixed(2) + '倍）';
        else if (lg === 'zh') pbrTxt += '（平均 ' + v.industry_pbr.toFixed(2) + '倍）';
        else if (lg === 'id') pbrTxt += ' (rata-rata ' + v.industry_pbr.toFixed(2) + 'x)';
        else pbrTxt += ' (peer ' + v.industry_pbr.toFixed(2) + 'x)';
      }
      parts.push(pbrTxt);
    }
    if (v.div_yield != null && v.div_yield > 0) parts.push(t('div_yield_word') + ' ' + v.div_yield.toFixed(2) + '%');
    if (v.peer_label) {
      if (lg === 'ko') parts.push(v.peer_label + ' 기준');
      else if (lg === 'ja') parts.push(langField(v, 'peer_label') + '基準');
      else if (lg === 'zh') parts.push('较' + langField(v, 'peer_label'));
      else if (lg === 'id') parts.push('vs ' + langField(v, 'peer_label'));
      else parts.push('vs ' + (v.peer_label_en || 'peer group'));
    }
    return parts.join(' · ');
  }
  function judgeRowsHTML(s) {
    var uni = unifiedRows(s);
    if (uni.length) return uni.map(function (u) { return unifiedJudgeRowHTML(s, u); }).join('');
    return axisKeys(s).map(function (k) {
      return '<div class="judge-row"><span class="j-label">' + esc(axisName(k, s)) + '</span><span class="j-desc">' + esc(judgeText(s, k)) + '</span><span class="j-score">' + fmtScore(s.breakdown[k]) + '/' + s.breakdown_max[k] + '</span></div>';
    }).join('');
  }
  function verdictHTML(s) {
    var rows = judgeRowsHTML(s);
    var notes = langList(s, 'notes');
    var notices = langList(s, 'notices');
    return '<h3>' + esc(s.model === 'etf4' ? t('verdict_title4') : t('verdict_title')) + '<span class="pill">' + esc(s.grade + ' · ' + fmtScore(s.score) + ' / 100') + '</span></h3>' +
      '<div class="judge">' + rows + '</div>' +
      (notes.length ? '<ul class="note-list">' + notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') +
      (notices.length ? '<div class="notice-list">' + notices.map(function (n) { return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>'; }).join('') + '</div>' : '');
  }
  function basisBtnText(s) { return s.model === 'etf4' ? t('basis_btn4') : t('basis_btn'); }

  function basisHTML(s) {
    var cur = s.currency, ind = s.indicators, v = s.valuation, f = s.flow, rs = s.rs, lv = s.levels;
    var en = state.lang === 'en', lg = state.lang;
    function cell(label, val, sub) { return '<div class="cell"><label>' + label + '</label><b>' + val + '</b>' + (sub ? '<small>' + sub + '</small>' : '') + '</div>'; }
    function ma(vv) { return vv != null ? price(vv, cur) : esc(t('m_na')); }
    var rows = judgeRowsHTML(s);
    var flowVal = lg === 'ko' ? ('동반 ' + f.both_buy_days + '일 · 단독 ' + f.single_buy_days + '일')
      : (lg === 'en' ? ('both ' + f.both_buy_days + 'd · single ' + f.single_buy_days + 'd')
        : (lg === 'ja' ? ('同時 ' + f.both_buy_days + '日 · 単独 ' + f.single_buy_days + '日')
          : (lg === 'id' ? ('gabungan ' + f.both_buy_days + 'h · tunggal ' + f.single_buy_days + 'h') : ('同步 ' + f.both_buy_days + '日 · 单边 ' + f.single_buy_days + ' 日'))));
    var streakVal = t('flow_foreign_streak') + ' ' + f.foreign_consec_buy + (lg === 'ko' || lg === 'ja' || lg === 'zh' ? (lg === 'ja' ? '日' : (lg === 'zh' ? '日' : '일')) : (lg === 'id' ? 'h' : 'd'));
    var flowCell = f.model === 'kr_supply'
      ? cell(t('m_flow'), flowVal, streakVal)
      : cell(t('m_flow_us'), f.tv_trend_ratio_pct != null ? f.tv_trend_ratio_pct + '%' : '-', esc(tvShort(f)));
    var cells =
      cell(t('m_price'), price(s.close, cur), '<span class="' + cls(s.change_pct) + '">' + arrow(s.change_pct) + ' ' + pct(s.change_pct) + '</span> · ' + signedMoney(s.change, cur)) +
      cell(t('m_mcap'), s.market_cap != null ? bigMoney(s.market_cap, cur) : '-', t('m_tval') + ' ' + bigMoney(s.trading_value, cur)) +
      cell(t('m_sector'), esc(secNm(s) || '-'), esc(t('industry_word') + ' ') + esc(langField(s, 'industry') || '-')) +
      cell('RSI(14)', ind.rsi != null ? ind.rsi : '-', ind.rsi >= 70 ? t('rsi_ob') : (ind.rsi <= 30 ? t('rsi_os') : t('rsi_neutral'))) +
      cell(t('m_atr'), ind.atr_pct != null ? ind.atr_pct + '%' : '-', ind.atr_pct >= 6 ? t('m_highvol') : t('m_dailyvol')) +
      cell(t('m_vol'), (ind.vol_ratio != null ? Math.round(ind.vol_ratio * 100) + '%' : '-'), t('m_vol_sub')) +
      cell(t('m_ma5'), ma(ind.ma5), t('m_ma20') + ' ' + ma(ind.ma20)) +
      cell(t('m_ma60'), ma(ind.ma60), t('m_ma120') + ' ' + ma(ind.ma120)) +
      cell(t('m_bb'), (ind.bb_lower != null ? price(ind.bb_lower, cur) + '~' + price(ind.bb_upper, cur) : '-'), t('m_bb_mid') + ' ' + (ind.bb_mid != null ? price(ind.bb_mid, cur) : '-')) +
      cell(t('m_high60'), ind.high60 != null ? price(ind.high60, cur) : '-', ind.drawdown_60_pct != null ? esc(t('m_high60_sub', { v: (ind.drawdown_60_pct > 0 ? '+' : '') + ind.drawdown_60_pct + '%' })) : '-') +
      cell(t('m_low20'), ind.low20 != null ? price(ind.low20, cur) : '-', t('m_high20') + ' ' + (ind.high20 != null ? price(ind.high20, cur) : '-')) +
      cell(t('m_valuation'), (v.per != null ? v.per.toFixed(2) + 'x' : t('val_loss')) + ' / ' + (v.pbr != null ? v.pbr.toFixed(2) + 'x' : '-'), (v.div_yield != null ? t('m_div') + ' ' + v.div_yield.toFixed(2) + '%' : '')) +
      cell(t('m_peer_per'), v.industry_per != null ? v.industry_per.toFixed(2) + 'x' : '-', t('m_peer_pbr') + ' ' + (v.industry_pbr != null ? v.industry_pbr.toFixed(2) + 'x' : '-') + (v.peer_label ? ' · ' + esc(langField(v, 'peer_label')) : '')) +
      flowCell +
      (f.model === 'kr_supply' ? '' : cell(t('m_flow_vol'), ind.vol_ratio != null ? Math.round(ind.vol_ratio * 100) + '%' : '-', t('m_vol_sub'))) +
      cell(t('m_rs'), rs.excess20_pp != null ? fmtPp(rs.excess20_pp) : '-', esc(t('m_rs_20', { b: langField(rs, 'benchmark_label') || (en ? 'index' : '지수') })) + ' · ' + (rs.excess10_pp != null ? fmtPp(rs.excess10_pp) : '-')) +
      cell(t('m_dist'), esc(t('lv_res_short')) + ' ' + pctClose(lv.pct_to_resistance_from_close) + ' · ' + esc(t('lv_exit_short')) + ' ' + pctClose(lv.pct_to_exit_from_close), esc(t('m_dist_sub', { res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support) }))) +
      cell(t('m_rr'), '+10% / −10%', esc(t('m_rr_sub')) + ' · ' + esc(t('m_rr_close', { res: pctClose(lv.pct_to_resistance_from_close), exit: pctClose(lv.pct_to_exit_from_close) }))) +
      cell(t('m_res_basis'), esc(cleanBasis(langField(lv, 'resistance_basis'))), esc(t('m_sup_basis') + ' ' + langField(lv, 'support_basis'))) +
      cell(t('m_hist'), s.history_days + ' ' + t('sessions_word'), esc(s.flags.new_listing ? t('hist_new') : t('hist_ok'))) +
      cell(t('m_prev'), s.prev ? (s.prev.grade + ' · ' + fmtScore(s.prev.score)) : '-', s.prev ? (esc(s.prev.date) + ' · ' + (s.prev.delta > 0 ? '+' : '') + s.prev.delta + t('score_pts')) : '');
    var notes = langList(s, 'notes');
    var notices = langList(s, 'notices');
    return '<div class="basis-h">' + esc(t('basis_judge')) + '</div><div class="judge">' + rows + '</div>' +
      (s.model === 'etf4' ? '' : '<div class="basis-wt">' + esc(t('basis_weights')) + '</div>') +
      (notes.length ? '<ul class="note-list">' + notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') +
      (notices.length ? '<div class="basis-h">' + esc(t('basis_notices')) + '</div><div class="notice-list">' + notices.map(function (n) { return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>'; }).join('') + '</div>' : '') +
      '<div class="basis-h">' + esc(t('basis_metrics')) + '</div><div class="kv">' + cells + '</div>';
  }

  /* X 공유 루프 — 인터랙티브 티어보드에서 해당 종목이 열리는 쿼리 URL + 종목명·등급·점수·지지/저항/이탈 프리필
     (정적 SEO 페이지 /{market}/{ticker}/ 는 검색 크롤러용으로 그대로 두고, 공유·복사 링크만 티어보드 주소를 쓴다.
      hant=1 은 중국어(zh) 繁體 모드가 켜져 있을 때만 붙인다.) */
  function shareInfo(s) {
    var mk = (state.detail ? state.detail.mk : state.country).toLowerCase();
    var url = SITE_ORIGIN + '?market=' + mk + '&stock=' + encodeURIComponent(s.ticker) + '&lang=' + state.lang + ((state.lang === 'zh' && useHant()) ? '&hant=1' : '');
    var lv = s.levels, cur = s.currency;
    var sup = supportLines(lv, cur).map(function (x) { return String(x).replace(/^~/, ''); }).join(t('range_sep'));
    var text = t('share_text', {
      name: nm(s), ticker: s.ticker, grade: s.grade, score: fmtScore(s.score),
      sup: sup, res: price(lv.resistance, cur), exit: price(lv.exit, cur)
    });
    var intent = 'https://x.com/intent/post?text=' + encodeURIComponent(text) + '&url=' + encodeURIComponent(url);
    return { url: url, text: text, intent: intent };
  }
  function legacyCopy(txt) {
    try {
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }
  function copyShareLink() {
    var d = state.detail; if (!d) return;
    var s = BY[d.mk] && BY[d.mk][d.ticker]; if (!s) return;
    var url = shareInfo(s).url;
    function done() {
      try {
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'share_link', {
            ticker: s && s.ticker ? s.ticker : '',
            market: s && s.market_key ? s.market_key : (d.mk || ''),
            method: 'copy'
          });
        }
      } catch (eG) {}
      toast(t('toast_copied'));
    }
    function fallback() { if (legacyCopy(url)) done(); else toast(t('err_network')); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done).catch(fallback);
    } else fallback();
  }
  function renderDetail(s) {
    var card = $('card'); card.className = 'card ' + s.grade; card.innerHTML = cardHTML(s);
    layoutRangeBars(card);
    /* 모달 최상단(점수·레인지바 위) 심플 한줄평 */
    var ot = $('detailOnetake');
    if (ot) {
      var olk = olKey(s);
      ot.setAttribute('data-state', olk);
      ot.innerHTML = '<span class="ot-lab">' + esc(olLabel()) + '</span><p class="ot-text">' + esc(olText(olk)) + '</p>';
      ot.hidden = false;
    }
    var vd = $('verdict'); if (vd) { vd.innerHTML = ''; vd.hidden = true; }
    $('basisBtnLabel').textContent = basisBtnText(s);
    $('backLabel').textContent = t('detail_back');
    $('saveLabel').textContent = t('detail_save');
    $('saveHint').textContent = t('save_hint');
    if ($('motionLabel') && !motionRec) $('motionLabel').textContent = t('motion_btn');
    var mf = $('motionFile'); if (mf) { mf.hidden = true; }
    $('shareXLabel').textContent = t('detail_share');
    $('copyLinkLabel').textContent = t('detail_copy');
    var fp = $('fullPageLink');
    if (fp) {
      var fpmk = String((s.market_key || (state.detail && state.detail.mk) || state.country) || '').toLowerCase();
      var fpurl = SITE_ORIGIN + fpmk + '/' + encodeURIComponent(s.ticker) + '/?lang=' + state.lang + ((state.lang === 'zh' && useHant()) ? '&hant=1' : '');
      fp.setAttribute('href', fpurl);
      fp.setAttribute('aria-label', t('detail_fullpage') + ' — ' + nm(s));
      fp.title = t('detail_fullpage');
    }
    var fpl = $('fullPageLabel'); if (fpl) fpl.textContent = t('detail_fullpage');
    var sx = $('shareXBtn');
    if (sx) { var sh = shareInfo(s); sx.href = sh.intent; sx.setAttribute('aria-label', t('detail_share') + ' — ' + nm(s)); }
    var dl = $('detailLang'); if (dl) { var dlv = (state.lang === 'zh' && useHant()) ? 'zh-hant' : state.lang; if (dl.tagName === 'SELECT') dl.value = dlv; else dl.textContent = LANG_NAME[state.lang] || state.lang; }
    var dstar = $('detailStar');
    if (dstar) { var won = isWatched(s.market_key, s.ticker); dstar.setAttribute('aria-pressed', won ? 'true' : 'false'); dstar.textContent = won ? '★' : '☆'; dstar.setAttribute('aria-label', t('watch') + ' — ' + nm(s)); dstar.title = t('watch'); }
    renderCommunity();
  }
  function parseHash() {
    var m = /stock=(KR|US|JP|HK|TW|IN|CA|AU|EU|ID):([0-9A-Za-z.\-]+)/.exec(location.hash || '');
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
      if (mk && ORDER.indexOf(mk) >= 0) res.mk = mk;
      if (lg && LANGS.indexOf(lg) >= 0) res.lang = lg;
      var ht = sp.get('hant');
      if (ht === '1' || ht === '0') res.hant = ht;
      if (res.mk && tkRaw) { var tk = resolveTicker(res.mk, tkRaw); if (tk) res.ticker = tk; else res.tickerRaw = tkRaw; }
      var qText = String(sp.get('q') || '').trim();
      if (qText) res.q = qText.slice(0, 60);
      var gr = String(sp.get('grade') || '').toUpperCase();
      if (gr === 'S' || gr === 'A' || gr === 'B' || gr === 'C') res.grade = gr;
      var wt = sp.get('watch');
      if (wt === '1') res.watch = true;
      if (!res.mk && !res.lang && !res.hant && !res.ticker && !res.tickerRaw && !res.q && !res.watch && !res.grade) res = null;
    } catch (e) { res = null; }
    return res;
  }
  function openDetail(mk, ticker, initial) {
    if (!marketLoaded(mk)) {
      ensureMarket(mk).then(function () { openDetail(mk, ticker, initial); }).catch(function () { toast(t('err_network')); });
      return;
    }
    ticker = resolveTicker(mk, ticker) || ticker;
    var s = BY[mk] && BY[mk][ticker]; if (!s) return;
    state.detail = { mk: mk, ticker: ticker };
    try {
      if (typeof window.gtag === 'function') {
        window.gtag('event', 'view_stock', {
          ticker: s && s.ticker ? s.ticker : ticker,
          market: s && s.market_key ? s.market_key : mk,
          grade: s && s.grade ? s.grade : ''
        });
      }
    } catch (eG) {}
    comm.data = null; comm.pending = null; comm.key = mk + ':' + ticker;
    renderDetail(s);
    var dEl = $('detail'); dEl.hidden = false; dEl.scrollTop = 0;
    layoutRangeBars($('card'));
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
    $('consAll').innerHTML = t('cons_all');
    $('consentDetail').textContent = t('cons_privacy_detail') + ' ' + t('cons_terms_detail');
    $('loginSubmit').textContent = t('login_submit');
    $('loginNote').textContent = t('login_note');
    /* 간편로그인 제공자 분기: 한국어 화면은 X·Google·Kakao·Naver 4개, 해외 언어(EN·JA·ZH·ID)는 X·Google·Apple 3개 */
    var icons = { x: '𝕏 ', google: 'G ', kakao: '💬 ', naver: 'N ', apple: '🍎 ' };
    var koProv = state.lang === 'ko';
    var pv = document.querySelectorAll('#providers .prov');
    for (var i = 0; i < pv.length; i++) {
      var p = pv[i].getAttribute('data-provider');
      var show = koProv ? (p !== 'apple') : (p !== 'kakao' && p !== 'naver');
      pv[i].hidden = !show;
      pv[i].textContent = (icons[p] || '') + t('prov_label_' + p);
      if (!show) pv[i].setAttribute('aria-pressed', 'false');
    }
    var pvWrap = $('providers');
    if (pvWrap) pvWrap.classList.toggle('three', !koProv);
    if (loginState.provider) {
      var cur = document.querySelector('#providers .prov[data-provider="' + loginState.provider + '"]');
      if (!cur || cur.hidden) loginState.provider = null;
    }
    /* 선택된 제공자가 숨겨진 경우(언어 전환 등) 선택 해제 */
  }
  function updateLoginBtn() {
    var nick = $('loginNick').value.trim();
    var ok = !!loginState.provider && nick.length >= 1 && nick.length <= 20 && $('chkConsent').checked;
    $('loginSubmit').disabled = !ok;
  }
  function openLogin() {
    loginState.provider = null;
    $('loginNick').value = (user && user.nickname) || '';
    $('chkConsent').checked = false;
    var pv = document.querySelectorAll('#providers .prov');
    for (var i = 0; i < pv.length; i++) pv[i].setAttribute('aria-pressed', 'false');
    $('loginErr').textContent = '';
    renderLoginTexts();
    updateLoginBtn();
    showModal('loginModal');
    setTimeout(function () { try { $('loginNick').focus(); } catch (e) {} }, 60);
  }

  /* ================= Canvas 1080x1350 PNG ================= */
  var FONT = 'Pretendard, "Noto Sans KR", "Noto Sans CJK KR", "Noto Sans CJK JP", "Noto Sans CJK SC", "Noto Sans JP", "Noto Sans SC", "Apple SD Gothic Neo", "Hiragino Sans", "Microsoft YaHei", system-ui, sans-serif';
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
  function drawPill(ctx, x, y, text, fg, bg, bd, fs, h, pad) {
    fs = fs || 19; h = h || 36; pad = pad || 13;
    ctx.font = '800 ' + fs + 'px ' + FONT; var tw = ctx.measureText(text).width; var w = tw + pad * 2;
    rr(ctx, x, y, w, h, h / 2); ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = bd; ctx.lineWidth = 1.4; ctx.stroke();
    ctx.fillStyle = fg; ctx.textAlign = 'left'; ctx.fillText(text, x + pad, y + Math.round(h * 0.66));
    return w;
  }
  /* 한 줄에 맞춰 글자 크기를 줄이고(최소 10px), 그래도 넘치면 말줄임(…) 처리 */
  function fitEllipsis(ctx, text, weight, size, family, maxWidth) {
    var s = size;
    ctx.font = weight + ' ' + s + 'px ' + family;
    while (s > 10 && ctx.measureText(String(text)).width > maxWidth) { s -= 0.5; ctx.font = weight + ' ' + s + 'px ' + family; }
    var str = String(text);
    if (ctx.measureText(str).width <= maxWidth) return { text: str, fs: s };
    while (str.length > 1 && ctx.measureText(str + '…').width > maxWidth) str = str.slice(0, -1);
    return { text: str.replace(/\s+$/, '') + '…', fs: s };
  }
  /* 두 줄로 나눌 때 앞·뒤 줄 너비가 가장 고르게 나뉘는 단어 경계를 찾는다 */
  function wrapBalanced2(ctx, text, maxWidth) {
    var words = String(text).split(' ');
    var best = null;
    for (var i = 1; i < words.length; i++) {
      var a = words.slice(0, i).join(' '), b = words.slice(i).join(' ');
      var wa = ctx.measureText(a).width, wb = ctx.measureText(b).width;
      if (wa <= maxWidth && wb <= maxWidth) {
        var mm = Math.max(wa, wb);
        if (!best || mm < best.mm) best = { mm: mm, lines: [a, b] };
      }
    }
    return best ? best.lines : null;
  }
  /* 참고지표 부가 설명용 2줄 분할 — 'vs …', '（…）', 마지막 '· …' 같은 자연스러운 경계에서만 나눈다 */
  function wrapNatural2(ctx, text, maxWidth) {
    var s = String(text), cuts = [];
    var m = s.match(/\svs\s/i);
    if (m) cuts.push(m.index + 1);
    var p = s.search(/[（(]/);
    if (p > 0) cuts.push(p);
    var dur = s.split(' · ');
    if (dur.length >= 3) {
      var upto = s.lastIndexOf(' · ');
      if (upto > 0) cuts.push(upto + 1);
    }
    var best = null;
    for (var i = 0; i < cuts.length; i++) {
      var a = s.slice(0, cuts[i]).trim(), b = s.slice(cuts[i]).trim();
      if (!a || !b) continue;
      var wa = ctx.measureText(a).width, wb = ctx.measureText(b).width;
      if (wa <= maxWidth && wb <= maxWidth) {
        var mm = Math.max(wa, wb);
        if (!best || mm < best.mm) best = { mm: mm, lines: [a, b] };
      }
    }
    return best ? best.lines : null;
  }
  /* 5대 통합 점수 가로 막대 (스코어카드 PNG · 모션 카드 공용) */
  function drawUnifiedSection(ctx, m, plan, unis, g, W, PAD, innerW, rv) {
    var headA = (rv && rv.headA != null) ? rv.headA : 1;
    if (headA > 0) {
      ctx.save(); ctx.globalAlpha = headA;
      ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO;
      spaced(ctx, t('png_unified'), PAD, plan.uniHeadY, 2);
      ctx.restore();
    }
    unis.forEach(function (u, i) {
      var r = rv ? rv(i) : { a: 1, p: 1 };
      if (!r || r.a <= 0) return;
      var ry = plan.uniTop + i * m.uniRowH;
      var labY = ry + Math.round(m.uniLabelFs * 0.86);
      ctx.save();
      ctx.globalAlpha = r.a;
      var scoreTxt = fmtScore(u.score);
      ctx.font = '800 ' + m.uniScoreFs + 'px ' + MONO;
      var sw = ctx.measureText(scoreTxt).width;
      ctx.textAlign = 'right'; ctx.fillStyle = '#F8FAFC'; ctx.font = '800 ' + m.uniScoreFs + 'px ' + MONO;
      var shown = (r.p >= 1) ? scoreTxt : String(Math.round(u.score * r.p));
      ctx.fillText(shown, W - PAD, labY);
      var labFit = fitEllipsis(ctx, u.label, '800', m.uniLabelFs, FONT, Math.max(120, W - PAD - sw - 20 - PAD));
      ctx.textAlign = 'left'; ctx.fillStyle = '#E2E8F0'; ctx.font = '800 ' + labFit.fs + 'px ' + FONT;
      ctx.fillText(labFit.text, PAD, labY);
      var barY = ry + Math.round(m.uniLabelFs * 1.2) + 2, bh = m.uniBarH, tw = innerW;
      rr(ctx, PAD, barY, tw, bh, bh / 2); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.fill();
      var frac = Math.max(0, Math.min(1, u.score / 100)) * r.p;
      if (frac > 0.001) {
        var fw = Math.max(bh, tw * frac);
        var fg = ctx.createLinearGradient(PAD, 0, PAD + fw, 0); fg.addColorStop(0, g.c); fg.addColorStop(1, '#ffffff');
        rr(ctx, PAD, barY, fw, bh, bh / 2); ctx.fillStyle = fg; ctx.fill();
      }
      if (m.uniSubFs > 0) {
        var subFit = fitEllipsis(ctx, u.sub, '600', m.uniSubFs, FONT, innerW);
        ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + subFit.fs + 'px ' + FONT;
        ctx.fillText(subFit.text, PAD, barY + bh + Math.round(subFit.fs * 1.35));
      }
      ctx.restore();
    });
  }
  /* ---- Reference range bar (canvas 1080×1350 scorecard) ---- */
  function rbHexA(hex, a) {
    if (!hex || hex.charAt(0) !== '#') return hex;
    var h = hex.replace('#', '');
    if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    var n = parseInt(h, 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  function drawRangeBar(ctx, s, lv, cur, g, plan, m, W, PAD, innerW) {
    var boxX = PAD, boxY = plan.boxY, boxW = innerW, boxH = m.boxH;
    var k = boxH / 232;
    function FS(v) { return Math.max(10, Math.round(v * k)); }
    var exitV = Number(lv.exit), resV = Number(lv.resistance), closeV = Number(s.close);
    var supMin = Number(lv.support_min), supMax = Number(lv.support_max), supAvg = Number(lv.support_avg);
    /* 트랙 범위 = min(이탈, 지지 하단, 현재) ~ max(저항, 지지 상단, 현재) + 4% 여유 (지지대<이탈 분리) */
    var domLo = Math.min(exitV, supMin, closeV), domHi = Math.max(resV, supMax, closeV);
    var pad = (domHi - domLo) * 0.04 || 1; domLo -= pad; domHi += pad;
    var dom = domHi - domLo;
    if (!isFinite(dom) || Math.abs(dom) < 1e-9) dom = 1;
    function pos(v) { var p = (Number(v) - domLo) / dom; return isFinite(p) ? Math.max(0, Math.min(1, p)) : 0; }
    var pLo = pos(supMin), pAvg = pos(supAvg), pHi = pos(supMax), pNow = pos(closeV), pExit = pos(exitV), pRes = pos(resV);

    var headBase = boxY + Math.round(boxH * 0.166);
    var cy = boxY + Math.round(boxH * 0.455);
    var chipCy = cy + Math.round(boxH * 0.200);
    var priceBase = cy + Math.round(boxH * 0.360);
    var subBase = cy + Math.round(boxH * 0.460);
    var trackH = Math.max(10, Math.round(14 * k));
    var inset = Math.round(46 * (boxW / 996));
    var railL = boxX + inset, railR = boxX + boxW - inset;
    var railW = railR - railL;
    var nowX = railL + railW * pNow;
    var exitC = '#FB7185', supC = '#60A5FA', resC = '#4ADE80', nowC = g.c;

    /* glass box */
    ctx.save();
    ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = Math.round(34 * k); ctx.shadowOffsetY = Math.round(14 * k);
    rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.fillStyle = 'rgba(16,18,25,.62)'; ctx.fill();
    ctx.restore();
    var bgG = ctx.createLinearGradient(0, boxY, 0, boxY + boxH);
    bgG.addColorStop(0, 'rgba(255,255,255,.060)'); bgG.addColorStop(1, 'rgba(255,255,255,.020)');
    rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.fillStyle = bgG; ctx.fill();
    ctx.save(); rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.clip();
    var shG = ctx.createLinearGradient(0, boxY, 0, boxY + boxH * 0.5);
    shG.addColorStop(0, 'rgba(255,255,255,.05)'); shG.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = shG; ctx.fillRect(boxX, boxY, boxW, boxH * 0.5);
    var hg0 = ctx.createRadialGradient(nowX, cy, 6, nowX, cy, Math.round(300 * k));
    hg0.addColorStop(0, g.glow); hg0.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalAlpha = 0.62; ctx.fillStyle = hg0; ctx.fillRect(boxX, boxY, boxW, boxH);
    ctx.restore();
    rr(ctx, boxX + 0.5, boxY + 0.5, boxW - 1, boxH - 1, Math.round(28 * k));
    ctx.strokeStyle = 'rgba(255,255,255,.11)'; ctx.lineWidth = 1.6; ctx.stroke();

    /* header */
    var hPad = Math.round(30 * (boxW / 996));
    var x0 = boxX + hPad, x1 = boxX + boxW - hPad;
    ctx.save(); ctx.shadowColor = g.c; ctx.shadowBlur = 10;
    ctx.beginPath(); ctx.arc(x0 + 4, headBase - Math.round(6 * k), Math.max(3, Math.round(4 * k)), 0, Math.PI * 2);
    ctx.fillStyle = g.c; ctx.fill(); ctx.restore();
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    var titleTxt = t('rb_title'), kickerTxt = t('rb_kicker'), rangeTxt = t('rb_range');
    ctx.fillStyle = '#E2E8F0'; ctx.font = '900 ' + FS(20) + 'px ' + FONT;
    ctx.fillText(titleTxt, x0 + 16, headBase);
    var tw = ctx.measureText(titleTxt).width;
    ctx.fillStyle = '#64748B'; ctx.font = '800 ' + FS(12.5) + 'px ' + MONO;
    spaced(ctx, kickerTxt, x0 + 16 + tw + 14, headBase - 1, 2.2 * k);
    ctx.textAlign = 'right'; ctx.fillStyle = '#64748B'; ctx.font = '700 ' + FS(15.5) + 'px ' + FONT;
    ctx.fillText(rangeTxt, x1, headBase);

    /* gradient stops follow the real price positions: support blue · exit red · now pin · resistance green */
    var grad = ctx.createLinearGradient(railL, 0, railR, 0);
    var gmarks = [[pLo, '#60A5FA'], [pHi, '#60A5FA'], [pExit, '#FF5C6C'], [pRes, '#22C55E'], [pNow, nowC]];
    gmarks.sort(function (a, b) { return a[0] - b[0]; });
    grad.addColorStop(0, gmarks[0][1]);
    gmarks.forEach(function (mk) { grad.addColorStop(Math.max(0, Math.min(1, mk[0])), mk[1]); });
    grad.addColorStop(1, gmarks[gmarks.length - 1][1]);

    /* track glow */
    ctx.save();
    ctx.filter = 'blur(' + Math.max(8, Math.round(14 * k)) + 'px)';
    ctx.globalAlpha = 0.62;
    rr(ctx, railL, cy - trackH, railW, trackH * 2, trackH); ctx.fillStyle = grad; ctx.fill();
    ctx.restore();

    /* support band */
    var bx0 = railL + railW * pLo, bx1 = railL + railW * pHi;
    var bandH = Math.max(24, Math.round(34 * k)), bandY = cy - bandH / 2;
    ctx.save(); ctx.shadowColor = 'rgba(96,165,250,.45)'; ctx.shadowBlur = Math.round(18 * k);
    rr(ctx, bx0, bandY, bx1 - bx0, bandH, bandH / 2);
    var bandG = ctx.createLinearGradient(0, bandY, 0, bandY + bandH);
    bandG.addColorStop(0, 'rgba(96,165,250,.22)'); bandG.addColorStop(1, 'rgba(96,165,250,.07)');
    ctx.fillStyle = bandG; ctx.fill(); ctx.restore();
    rr(ctx, bx0, bandY, bx1 - bx0, bandH, bandH / 2);
    ctx.strokeStyle = 'rgba(96,165,250,.52)'; ctx.lineWidth = 1.7; ctx.stroke();

    /* track */
    rr(ctx, railL, cy - trackH / 2, railW, trackH, trackH / 2); ctx.fillStyle = grad; ctx.fill();
    ctx.save(); rr(ctx, railL, cy - trackH / 2, railW, trackH, trackH / 2); ctx.clip();
    var hl = ctx.createLinearGradient(0, cy - trackH / 2, 0, cy + trackH / 2);
    hl.addColorStop(0, 'rgba(255,255,255,.42)'); hl.addColorStop(.45, 'rgba(255,255,255,.05)'); hl.addColorStop(1, 'rgba(0,0,0,.30)');
    ctx.fillStyle = hl; ctx.fillRect(railL, cy - trackH / 2, railW, trackH); ctx.restore();

    /* dots */
    function rbDot(cx, r, color, glowCol) {
      ctx.beginPath(); ctx.arc(cx, cy, r + 3.2, 0, Math.PI * 2); ctx.fillStyle = '#0C0E13'; ctx.fill();
      ctx.save(); ctx.shadowColor = glowCol; ctx.shadowBlur = Math.round(18 * k);
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); ctx.restore();
    }
    rbDot(railL + railW * pExit, 7.5 * k, exitC, 'rgba(251,113,133,.9)');
    rbDot(railL + railW * pAvg, 8.5 * k, supC, 'rgba(96,165,250,.9)');
    rbDot(railL + railW * pRes, 7.5 * k, resC, 'rgba(74,222,128,.9)');

    /* NOW pin: halo ring + core */
    var haloR = Math.round(27 * k);
    ctx.save();
    var hg = ctx.createRadialGradient(nowX, cy, 4, nowX, cy, haloR);
    hg.addColorStop(0, 'rgba(255,255,255,.18)'); hg.addColorStop(.55, g.glow); hg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.beginPath(); ctx.arc(nowX, cy, haloR, 0, Math.PI * 2); ctx.fillStyle = hg; ctx.fill();
    ctx.shadowColor = g.glow; ctx.shadowBlur = Math.round(18 * k);
    ctx.beginPath(); ctx.arc(nowX, cy, Math.round(haloR * 0.78), 0, Math.PI * 2);
    ctx.globalAlpha = .88; ctx.strokeStyle = g.c; ctx.lineWidth = 2.2; ctx.stroke();
    ctx.restore();
    ctx.beginPath(); ctx.arc(nowX, cy, 15 * k, 0, Math.PI * 2); ctx.fillStyle = '#0C0E13'; ctx.fill();
    ctx.save(); ctx.shadowColor = g.c; ctx.shadowBlur = Math.round(22 * k);
    var cg = ctx.createLinearGradient(0, cy - 11 * k, 0, cy + 11 * k);
    cg.addColorStop(0, '#ffffff'); cg.addColorStop(.36, g.b); cg.addColorStop(1, g.c);
    ctx.beginPath(); ctx.arc(nowX, cy, 11 * k, 0, Math.PI * 2); ctx.fillStyle = cg; ctx.fill(); ctx.restore();

    /* 현재가 알약 — 트랙 위 NOW 핀 위치 위에 '현재가 110,945원' 만 (NOW 중복 없음) */
    var capLab = t('rb_now'), capPx = price(closeV, cur);
    var capFsLab = FS(15), capFsPx = FS(22), capH = Math.round(28 * k), capPad = Math.round(14 * k), capGap = Math.round(8 * k);
    ctx.font = '800 ' + capFsLab + 'px ' + FONT; var capLabW = ctx.measureText(capLab).width;
    ctx.font = '900 ' + capFsPx + 'px ' + MONO; var capPxW = ctx.measureText(capPx).width;
    var capW = capPad * 2 + capLabW + capGap + capPxW;
    /* 알약 왼쪽 20% 지점이 NOW 핀 위 — 왼쪽 부분이 핀에 붙고 가격 숫자는 오른쪽으로 뻗는다 */
    var capX = Math.max(boxX + 12, Math.min(boxX + boxW - capW - 12, nowX - capW * 0.20));
    var capY = cy - Math.round(26 * k) - capH;
    ctx.save(); ctx.shadowColor = g.glow; ctx.shadowBlur = Math.round(16 * k);
    rr(ctx, capX, capY, capW, capH, capH / 2); ctx.fillStyle = '#FFFFFF'; ctx.fill(); ctx.restore();
    rr(ctx, capX, capY, capW, capH, capH / 2);
    var nbg = ctx.createLinearGradient(0, capY, 0, capY + capH);
    nbg.addColorStop(0, 'rgba(255,255,255,0)'); nbg.addColorStop(1, rbHexA(g.c, 0.18));
    ctx.fillStyle = nbg; ctx.fill();
    rr(ctx, capX + 0.8, capY + 0.8, capW - 1.6, capH - 1.6, capH / 2 - 0.8);
    ctx.strokeStyle = g.c; ctx.lineWidth = 1.8; ctx.stroke();
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    var capMidY = capY + capH / 2 + Math.round(1 * k);
    ctx.fillStyle = '#475569'; ctx.font = '800 ' + capFsLab + 'px ' + FONT; ctx.fillText(capLab, capX + capPad, capMidY);
    ctx.fillStyle = '#0F172A'; ctx.font = '900 ' + capFsPx + 'px ' + MONO; ctx.fillText(capPx, capX + capPad + capLabW + capGap, capMidY);
    ctx.textBaseline = 'alphabetic';

    /* labels — 트랙 아래 3개(하방 이탈 · 지지 참고대 · 상단 저항)만 */
    var singleSup = Math.round(supMin) === Math.round(supMax);
    var supPrice = singleSup ? price(supMin, cur) : (price(supMin, cur) + '~' + price(supMax, cur));
    var supSub = singleSup ? pctClose((supMin / closeV - 1) * 100) : t('lv_avg', { v: price(supAvg, cur) });
    var items = [
      { idx: 0, role: 'exit', align: pExit <= 0.07 ? 'left' : 'center', anchor: railL + railW * pExit, color: exitC, label: t('rb_exit'), price: price(exitV, cur), sub: pctClose(lv.pct_to_exit_from_close), subColor: exitC, range: false },
      { idx: 1, role: 'sup', align: 'center', anchor: railL + railW * pAvg, color: supC, label: t('rb_support'), price: supPrice, sub: supSub, subColor: '#94A3B8', range: !singleSup },
      { idx: 3, role: 'res', align: pRes >= 0.93 ? 'right' : 'center', anchor: railL + railW * pRes, color: resC, label: t('rb_resistance'), price: price(resV, cur), sub: pctClose(lv.pct_to_resistance_from_close), subColor: resC, range: false }
    ];
    var chipH = Math.round(21 * k), chipPad = Math.round(8 * k), dotR = Math.max(2, 2.3 * k), dotGap = Math.round(5 * k);
    var chipFs = FS(14), priceFs = FS(24), rangeFs = FS(19.5), subFs = FS(16);
    var gap = Math.round(14 * k);
    function measureRbItems() {
      items.forEach(function (it) {
        ctx.font = '800 ' + chipFs + 'px ' + FONT; var cwText = ctx.measureText(it.label).width;
        it.chipW = chipPad * 2 + dotR * 2 + dotGap + cwText;
        ctx.font = '900 ' + (it.range ? rangeFs : priceFs) + 'px ' + FONT; it.priceW = ctx.measureText(it.price).width;
        ctx.font = '700 ' + subFs + 'px ' + FONT; it.subW = ctx.measureText(it.sub).width;
        it.w = Math.max(it.chipW, it.priceW, it.subW);
      });
    }
    measureRbItems();
    var totalRbW = 0;
    items.forEach(function (it) { totalRbW += it.w; });
    totalRbW += gap * (items.length - 1);
    if (totalRbW > railW) {
      /* 긴 원화·대만달러 가격 등으로 한 줄이 넘치면 라벨 글자만 살짝 줄여 레일 안에 넣는다 */
      var rbSc = Math.max(0.72, (railW / totalRbW) * 0.98);
      chipFs = Math.max(9, Math.round(chipFs * rbSc)); priceFs = Math.max(10, Math.round(priceFs * rbSc));
      rangeFs = Math.max(9, Math.round(rangeFs * rbSc)); subFs = Math.max(9, Math.round(subFs * rbSc));
      gap = Math.max(8, Math.round(gap * rbSc));
      measureRbItems();
    }
    /* left → right in real price order — when close < support the NOW label sits left of the support label */
    var order = items.slice().sort(function (a, b) { return a.anchor - b.anchor || a.idx - b.idx; });
    var wantX = order.map(function (it) {
      var wx;
      if (it.align === 'left') wx = it.anchor;
      else if (it.align === 'right') wx = it.anchor - it.w;
      else wx = it.anchor - it.w / 2;
      return Math.max(boxX + 4, Math.min(boxX + boxW - it.w - 4, wx));
    });
    for (var ii = 0; ii < order.length; ii++) {
      if (order[ii].align === 'left') order[ii].x = order[ii].anchor;
      else order[ii].x = ii === 0 ? wantX[ii] : Math.max(wantX[ii], order[ii - 1].x + order[ii - 1].w + gap);
    }
    for (var jj = order.length - 1; jj >= 0; jj--) {
      if (order[jj].align === 'right') order[jj].x = order[jj].anchor - order[jj].w;
      else if (jj < order.length - 1) order[jj].x = Math.min(order[jj].x, order[jj + 1].x - order[jj].w - gap);
    }
    if (order[0].x < boxX + 4) { var sh0 = boxX + 4 - order[0].x; for (var q0 = 0; q0 < order.length; q0++) order[q0].x += sh0; }
    if (order[order.length - 1].x + order[order.length - 1].w > boxX + boxW - 4) {
      var sh1 = order[order.length - 1].x + order[order.length - 1].w - (boxX + boxW - 4);
      for (var q1 = 0; q1 < order.length; q1++) order[q1].x -= sh1;
    }
    /* pull the NOW label (with its centre-aligned neighbours) back toward its pin when it was pushed right */
    var iNow = 0;
    for (var q = 0; q < order.length; q++) if (order[q].role === 'now') { iNow = q; break; }
    if (iNow > 0) {
      var need = order[iNow].x - wantX[iNow];
      if (need > 0.3) {
        var lo = iNow - 1;
        while (lo >= 0 && order[lo].align !== 'left') lo--;
        lo += 1;
        if (lo < iNow) {
          var leftEdge = lo === 0 ? boxX : (order[lo - 1].x + order[lo - 1].w + gap);
          var slackPx = order[lo].x - leftEdge;
          var shift = Math.min(need, Math.max(0, slackPx));
          if (shift > 0.3) { for (var q2 = lo; q2 <= iNow; q2++) order[q2].x -= shift; }
        }
      }
    }
    order.forEach(function (it) {
      var cx = it.x + it.w / 2;
      var chipX = it.align === 'left' ? it.x : (it.align === 'right' ? it.x + it.w - it.chipW : cx - it.chipW / 2);
      rr(ctx, chipX, chipCy - chipH / 2, it.chipW, chipH, chipH / 2);
      ctx.fillStyle = rbHexA(it.color, .13); ctx.fill();
      ctx.strokeStyle = rbHexA(it.color, .42); ctx.lineWidth = 1.2; ctx.stroke();
      ctx.save(); ctx.shadowColor = it.color; ctx.shadowBlur = 6;
      ctx.beginPath(); ctx.arc(chipX + chipPad + dotR, chipCy, dotR, 0, Math.PI * 2); ctx.fillStyle = it.color; ctx.fill(); ctx.restore();
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = it.color; ctx.font = '800 ' + chipFs + 'px ' + FONT;
      ctx.fillText(it.label, chipX + chipPad + dotR * 2 + dotGap, chipCy + 1);
      ctx.textBaseline = 'alphabetic';
      var pfs = it.range ? rangeFs : priceFs;
      ctx.font = '900 ' + pfs + 'px ' + FONT; ctx.fillStyle = '#F8FAFC';
      var px = it.align === 'left' ? it.x : (it.align === 'right' ? it.x + it.w : cx);
      ctx.textAlign = it.align === 'left' ? 'left' : (it.align === 'right' ? 'right' : 'center');
      ctx.fillText(it.price, px, priceBase);
      ctx.font = '700 ' + subFs + 'px ' + FONT; ctx.fillStyle = it.subColor;
      ctx.fillText(it.sub, px, subBase);
    });
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  }
  function drawScorecard(s) {
    var W = 1080, H = 1350, PAD = 42;
    var c = $('pngCanvas'); c.width = W; c.height = H;
    var ctx = c.getContext('2d');
    var g = GC[s.grade], lv = s.levels, ind = s.indicators, cur = s.currency, en = L(), lg = state.lang;
    var innerW = W - PAD * 2;
    var footTop = H - 104;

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

    /* ---- content strings ---- */
    var nameTxt = nm(s);
    var pills = [];
    if (secNm(s)) pills.push([secNm(s), '#c9dbec', 'rgba(255,255,255,.08)', 'rgba(255,255,255,.22)']);
    pills.push([th(s), g.c, 'rgba(255,255,255,.06)', g.c]);
    gateBadges(s).forEach(function (b) {
      pills.push([b.detail, '#FFD08A', 'rgba(255,140,30,.22)', 'rgba(255,175,70,.8)']);
    });
    if (s.flags.leveraged) pills.push([s.kind === 'inv' ? t('card_inv') : t('card_lev'), '#ffd08a', 'rgba(255,170,60,.16)', 'rgba(255,190,100,.6)']);
    if (s.flags.new_listing) pills.push([t('card_new', { n: s.history_days }), '#b9d8ff', 'rgba(96,165,250,.15)', 'rgba(120,180,255,.6)']);
    if (s.prev && s.prev.grade !== s.grade) pills.push([t('card_prev') + ' ' + s.prev.grade + ' → ' + s.grade, gRank(s.grade) > gRank(s.prev.grade) ? (L() ? '#86EFAC' : '#ff9aa3') : (L() ? '#FCA5A5' : '#9cc2ff'), 'rgba(255,255,255,.07)', 'rgba(255,255,255,.25)']);

    var singleSup = isSingleSupport(lv);
    var boxes = [
      { label: t('lv_support'), lines: supportLines(lv, cur), sub: singleSup ? '' : t('lv_avg', { v: price(lv.support_avg, cur) }), color: '#b9cbe0' },
      { label: t('lv_resistance'), lines: [price(lv.resistance, cur)], sub: pctClose(lv.pct_to_resistance_from_close), color: '#4fe0ab' },
      { label: t('lv_exit'), lines: [price(lv.exit, cur)], sub: pctClose(lv.pct_to_exit_from_close), color: '#ff8b98' }
    ];
    var noteTxt = t('lv_note', { avg: price(lv.support_avg, cur), res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support), rr: lv.risk_reward.toFixed(2), basis: cleanBasis(langField(lv, 'resistance_basis')) });
    var notices = langList(s, 'notices').slice(0, 3);
    var unis = unifiedRows(s);
    var phraseSet = (function () { var src = s.phrases[state.lang] || s.phrases.ko || {}, o = {}; for (var k in src) { if (Object.prototype.hasOwnProperty.call(src, k)) o[k] = { tag: src[k].tag, text: cleanBasis(src[k].text) }; } return o; })();
    var pointDefs = [];
    ['trend', 'flow', 'value', 'indicators'].forEach(function (pk) { if (phraseSet[pk]) pointDefs.push(phraseSet[pk]); });

    /* ---- metrics: t = 0 generous (fills 1350 canvas) .. 1 compact (worst-case fallback) ---- */
    function metrics(t, ex) {
      ex = ex || {};
      function I(a, b) { return Math.round(a + (b - a) * t); }
      function F(a, b) { return a + (b - a) * t; }
      return {
        bs: I(156, 148), by: 104, bRad: I(32, 30), gradeFs: I(112, 104), tierFs: I(15, 14), tierGap: 5,
        GR: I(74, 66), ring: I(16, 14), scoreFs: I(48, 42), capFs: I(18, 16), asOfFs: I(23, 20), asOfPad: I(32, 28),
        railGap: I(24, 20),
        nameFs: I(64, 58), pillFs: I(20, 19), pillH: I(38, 36), pillStep: I(44, 42), pillY: I(194, 192),
        priceFs: I(58, 52), chgFs: I(27, 25), prevFs: I(21, 20), priceGap: I(50, 46), prevGap: I(28, 28), topPad: I(54, 46),
        boxH: I(232, 200), boxGap: I(18, 16), boxRad: 18,
        lvLabelFs: I(20, 19), lvValueFs: I(33, 30), lvSubFs: I(20, 19),
        noteFs: I(20, 19),
        noticeFs: F(19, 17.5), noticeLh: I(24, 22), noticePad: I(16, 8), noticeGap: I(6, 5) + (ex.gN || 0),
        axisHeadFs: I(18, 17),
        uniLabelFs: I(25, 21), uniScoreFs: I(26, 22), uniBarH: I(15, 12), uniSubFs: 0, uniRowH: I(64, 50),
        pointFs: F(22, 20), pointLh: F(28, 25), pointTagGap: 12,
        g1: I(22, 8) + (ex.g1 || 0),
        g2: I(20, 10) + (ex.g2 || 0),
        gNN: I(10, 3) + (ex.gNN || 0),
        g3: I(44, 12) + (ex.g3 || 0),
        g3b: I(14, 6) + (ex.g3b || 0),
        g4: I(28, 14) + (ex.g4 || 0),
        g4b: I(10, 4) + (ex.g4b || 0),
        gItem: I(11, 3) + (ex.gItem || 0)
      };
    }

    /* ---- layout pass: measure every block and return positions ---- */
    function layout(m, clampToFoot) {
      var p = { m: m };
      /* top rail: badge + arc gauge share one right-aligned block */
      p.gaugeOuter = m.GR + m.ring / 2;
      p.cx = W - PAD - p.gaugeOuter;
      p.rx = p.cx - p.gaugeOuter - m.railGap - m.bs;
      p.lw = p.rx - PAD - 28;
      p.asOfY = m.by + m.bs + m.asOfPad;

      p.nameSize = fitFont(ctx, nameTxt, '900', m.nameFs, FONT, p.lw);

      ctx.font = '800 ' + m.pillFs + 'px ' + FONT;
      p.pillPad = Math.max(12, Math.round(m.pillFs * 0.65));
      var px = PAD, py = m.pillY, rowsN = 1, pillPos = [];
      pills.forEach(function (pl) {
        var w = ctx.measureText(pl[0]).width + p.pillPad * 2;
        if (px + w > PAD + p.lw && px > PAD) { px = PAD; py += m.pillStep; rowsN += 1; }
        pillPos.push({ x: px, y: py, w: w, p: pl });
        px += w + 8;
      });
      p.pillPos = pillPos; p.pillRows = rowsN;
      p.pillsBottom = m.pillY + (rowsN - 1) * m.pillStep + m.pillH;
      p.priceY = Math.round(p.pillsBottom + m.priceGap);
      p.prevY = Math.round(p.priceY + m.prevGap);
      p.topEnd = Math.round(Math.max(p.priceY + m.topPad, p.asOfY + 14));

      /* levels */
      p.boxY = p.topEnd + Math.round(m.g1);
      p.boxBottom = p.boxY + m.boxH;
      p.boxW = (innerW - m.boxGap * 2) / 3;
      p.lvGeom = boxes.map(function (b) {
        var labelY = p.boxY + Math.round(m.boxH * 0.25);
        if (b.lines.length > 1) return { labelY: labelY, valueYs: [p.boxY + Math.round(m.boxH * 0.47), p.boxY + Math.round(m.boxH * 0.675)], subY: p.boxY + Math.round(m.boxH * 0.86) };
        return { labelY: labelY, valueYs: [p.boxY + Math.round(m.boxH * 0.555)], subY: p.boxY + Math.round(m.boxH * 0.79) };
      });
      p.lvValueSizes = boxes.map(function (b) { return b.lines.map(function (ln) { return fitFont(ctx, ln, '900', m.lvValueFs, FONT, p.boxW - 24); }); });

      /* distance note */
      p.noteY = p.boxBottom + Math.round(m.g2);
      var nFs = m.noteFs, nLines = [noteTxt];
      while (nFs >= 10) { ctx.font = '600 ' + nFs + 'px ' + FONT; nLines = wrapLines(ctx, noteTxt, innerW); if (nLines.length <= 2) break; nFs -= 1; }
      p.noteSize = nFs; p.noteLines = nLines.slice(0, 3); p.noteLineH = Math.round(nFs * 1.34);
      var yc = p.noteY + Math.round(nFs * 0.34) + (p.noteLines.length - 1) * p.noteLineH;

      /* notices */
      p.noticesBlk = [];
      if (notices.length) {
        yc += Math.round(m.gNN);
        ctx.font = '600 ' + m.noticeFs + 'px ' + FONT;
        notices.forEach(function (n, ni) {
          var lines = wrapLines(ctx, n, innerW - 40);
          var h = Math.round(lines.length * m.noticeLh + m.noticePad);
          p.noticesBlk.push({ y: yc, h: h, lines: lines });
          yc += h + (ni < notices.length - 1 ? m.noticeGap : 0);
        });
      }

      /* 5 unified score bars (95:5) */
      p.uniHeadY = Math.round(yc + m.g3);
      p.uniTop = Math.round(p.uniHeadY + m.g3b);
      p.uniBottom = p.uniTop + unis.length * m.uniRowH;

      /* key points */
      p.pointsHeadY = Math.round(p.uniBottom + m.g4);
      var y = Math.round(p.pointsHeadY + m.g4b);
      p.pointsTop = y;
      p.points = [];
      for (var i = 0; i < pointDefs.length; i++) {
        var ph = pointDefs[i];
        ctx.font = '900 ' + m.pointFs + 'px ' + FONT;
        var tagW = ctx.measureText(ph.tag).width + m.pointTagGap;
        ctx.font = '500 ' + m.pointFs + 'px ' + FONT;
        var lines = wrapLines(ctx, ph.text, innerW - tagW);
        if (lines.length > 5) { lines = lines.slice(0, 5); lines[4] = lines[4].replace(/\s*\S$/, '') + '…'; }
        if (clampToFoot) {
          var room = Math.floor((footTop - 8 - (y + m.pointFs)) / m.pointLh) + 1;
          if (room < 1) break;
          if (lines.length > room) { lines = lines.slice(0, room); lines[room - 1] = lines[room - 1].replace(/\s*\S$/, '') + '…'; }
        }
        p.points.push({ tag: ph.tag, tagW: tagW, lines: lines, y: y });
        y = Math.round(y + lines.length * m.pointLh + m.gItem);
      }
      var lastPt = p.points[p.points.length - 1];
      if (lastPt) {
        p.bottom = Math.round(lastPt.y + (lastPt.lines.length - 1) * m.pointLh + m.pointFs * 1.22);
      } else {
        p.bottom = Math.round(p.pointsHeadY + m.axisHeadFs);
      }
      return p;
    }

    /* ---- slack allocation: spread spare height into section gaps ---- */
    function spreadExtras(slack) {
      var nN = notices.length, nI = pointDefs.length;
      var capMap = {
        g1: 22, g2: 8,
        gNN: nN > 0 ? 12 : 0,
        gN: nN > 1 ? 5 * (nN - 1) : 0,
        g3: 32, g3b: 10, g4: 30, g4b: 10,
        gItem: nI > 1 ? 12 * (nI - 1) : 0
      };
      var ex = {}, rem = slack, open = Object.keys(capMap).filter(function (k) { return capMap[k] > 0; });
      for (var it = 0; it < 5 && rem > 0.5 && open.length; it++) {
        var capSum = 0;
        open.forEach(function (k) { capSum += capMap[k] - (ex[k] || 0); });
        if (capSum <= 0.5) break;
        var add = Math.min(rem, capSum), ratio = add / capSum;
        open.forEach(function (k) { ex[k] = (ex[k] || 0) + (capMap[k] - (ex[k] || 0)) * ratio; });
        rem -= add;
        open = open.filter(function (k) { return (ex[k] || 0) < capMap[k] - 0.5; });
      }
      return {
        g1: ex.g1 || 0, g2: ex.g2 || 0, gNN: ex.gNN || 0,
        gN: (nN > 1 && ex.gN) ? ex.gN / (nN - 1) : 0,
        g3: ex.g3 || 0, g3b: ex.g3b || 0, g4: ex.g4 || 0, g4b: ex.g4b || 0,
        gItem: (nI > 1 && ex.gItem) ? ex.gItem / (nI - 1) : 0
      };
    }

    var TARGET_END = 44, MIN_END = 30;
    var plan = layout(metrics(0, null));
    if (plan.bottom <= footTop - TARGET_END) {
      var slack = (footTop - TARGET_END) - plan.bottom;
      if (slack > 1) plan = layout(metrics(0, spreadExtras(slack)));
    } else if (plan.bottom > footTop - MIN_END) {
      for (var tt = 0.02; tt <= 1.0001; tt += 0.02) {
        var pt = layout(metrics(tt, null));
        plan = pt;
        if (pt.bottom <= footTop - MIN_END) break;
      }
    }
    /* absolute safety net: never draw key points across the footer line */
    if (plan.bottom > footTop - 6) plan = layout(plan.m, true);

    var m = plan.m;

    /* ---- header (official circular logo /logo.png · vector fallback on load failure) ---- */
    var logoSize = 38, logoX = PAD, logoY = 33;
    var logoDrawn = drawLogoMark(ctx, logoX, logoY, logoSize);
    if (!logoDrawn) {
      rr(ctx, PAD, 36, 34, 34, 9); ctx.fillStyle = '#FACC15'; ctx.fill();
      ctx.fillStyle = '#0B0C10';
      rr(ctx, PAD + 5, 55, 5, 10, 1.5); ctx.fill(); rr(ctx, PAD + 14.5, 48, 5, 17, 1.5); ctx.fill(); rr(ctx, PAD + 24, 41, 5, 24, 1.5); ctx.fill();
    }
    var brandX = PAD + logoSize + 10;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.font = '900 25px ' + FONT;
    ctx.fillText('STOCKTIER', brandX, 63);
    var wStock = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#FACC15'; ctx.font = '900 17px ' + MONO;
    spaced(ctx, 'GLOBAL', brandX + wStock + 12, 62, 2.5);
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 22px ' + MONO;
    ctx.fillText((s.exchange || '').toUpperCase() + ' · ' + s.ticker, W - PAD, 63);
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, 88); ctx.lineTo(W - PAD, 88); ctx.stroke();

    /* ---- right rail: grade badge + arc gauge ---- */
    var bs = m.bs, bx = plan.rx, by = m.by;
    ctx.save(); ctx.shadowColor = g.glow; ctx.shadowBlur = 40; rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = '#12141A'; ctx.fill(); ctx.restore();
    var bgr = ctx.createLinearGradient(bx, by, bx + bs, by + bs);
    bgr.addColorStop(0, '#2A2E3A'); bgr.addColorStop(.55, '#1B1E28'); bgr.addColorStop(1, '#12141A');
    rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = bgr; ctx.fill();
    var hgr = ctx.createRadialGradient(bx + bs * 0.3, by + bs * 0.02, 4, bx + bs * 0.3, by + bs * 0.02, bs * 0.95);
    hgr.addColorStop(0, 'rgba(255,255,255,.18)'); hgr.addColorStop(.42, 'rgba(255,255,255,.03)'); hgr.addColorStop(1, 'rgba(0,0,0,0)');
    rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = hgr; ctx.fill();
    rr(ctx, bx + 2, by + 2, bs - 4, bs - 4, m.bRad - 2); ctx.strokeStyle = g.c; ctx.lineWidth = 3.2; ctx.stroke();
    var lg = ctx.createLinearGradient(0, by + 16, 0, by + bs - 18);
    lg.addColorStop(0, '#ffffff'); lg.addColorStop(.36, g.b); lg.addColorStop(.72, g.c); lg.addColorStop(1, g.d);
    ctx.save(); ctx.textAlign = 'center'; ctx.font = '900 ' + m.gradeFs + 'px ' + FONT; ctx.shadowColor = g.glow; ctx.shadowBlur = 28; ctx.fillStyle = lg;
    ctx.fillText(s.grade, bx + bs / 2, by + bs - Math.round(bs * 0.21)); ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = g.c; ctx.font = '800 ' + m.tierFs + 'px ' + MONO;
    spaced(ctx, 'TIER', bx + bs / 2 - Math.round(m.tierFs * 1.35), by + bs - Math.round(bs * 0.08), m.tierGap);

    var cx = plan.cx, cy = by + bs / 2, GR = m.GR;
    ctx.lineWidth = m.ring; ctx.lineCap = 'butt'; ctx.strokeStyle = 'rgba(255,255,255,.12)';
    ctx.beginPath(); ctx.arc(cx, cy, GR, 0, Math.PI * 2); ctx.stroke();
    var frac = Math.max(0, Math.min(100, s.score)) / 100;
    ctx.save(); ctx.shadowColor = g.glow; ctx.shadowBlur = 16; ctx.strokeStyle = g.c; ctx.lineCap = 'round'; ctx.lineWidth = m.ring;
    if (frac > 0) { ctx.beginPath(); ctx.arc(cx, cy, GR, -Math.PI / 2, -Math.PI / 2 + frac * Math.PI * 2); ctx.stroke(); }
    ctx.restore();
    var scoreY = cy + Math.round(m.scoreFs * 0.21);
    ctx.textAlign = 'center'; ctx.fillStyle = '#ffffff'; ctx.font = '800 ' + m.scoreFs + 'px ' + MONO; ctx.fillText(fmtScore(s.score), cx, scoreY);
    ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.capFs + 'px ' + MONO; ctx.fillText('/ 100', cx, scoreY + Math.round(m.capFs * 1.3));
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.asOfFs + 'px ' + MONO;
    ctx.fillText(t('as_of') + ' ' + fmtDate(s.base_date), W - PAD, plan.asOfY);

    /* ---- left column ---- */
    var lx = PAD;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC';
    ctx.font = '900 ' + plan.nameSize + 'px ' + FONT; ctx.fillText(nameTxt, lx, 172);
    plan.pillPos.forEach(function (q) { drawPill(ctx, q.x, q.y, q.p[0], q.p[1], q.p[2], q.p[3], m.pillFs, m.pillH, plan.pillPad); });
    ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
    var priceTxt = price(s.close, cur);
    ctx.font = '900 ' + m.priceFs + 'px ' + MONO; ctx.fillText(priceTxt, lx, plan.priceY);
    var pw = ctx.measureText(priceTxt).width;
    ctx.font = '800 ' + m.chgFs + 'px ' + FONT; ctx.fillStyle = s.change_pct > 0 ? chgColors().up : (s.change_pct < 0 ? chgColors().down : chgColors().flat);
    ctx.fillText(arrow(s.change_pct) + ' ' + pct(s.change_pct), lx + pw + 14, plan.priceY - Math.round(m.priceFs * 0.06));
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + m.prevFs + 'px ' + FONT;
    ctx.fillText(t('png_prev_close') + price(s.prev_close, cur) + ' (' + signedMoney(s.change, cur) + ')', lx, plan.prevY);

    var topEnd = plan.topEnd;
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, topEnd); ctx.lineTo(W - PAD, topEnd); ctx.stroke();

    /* ---- levels: Reference range bar ---- */
    drawRangeBar(ctx, s, lv, cur, g, plan, m, W, PAD, innerW);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + plan.noteSize + 'px ' + FONT;
    (plan.noteLines || [noteTxt]).forEach(function (ln, li) { ctx.fillText(ln, PAD, plan.noteY + li * plan.noteLineH); });

    /* ---- notices ---- */
    plan.noticesBlk.forEach(function (nb) {
      rr(ctx, PAD, nb.y, innerW, nb.h, 12);
      ctx.fillStyle = s.flags.leveraged ? 'rgba(255,170,60,.14)' : 'rgba(96,165,250,.12)'; ctx.fill();
      ctx.strokeStyle = s.flags.leveraged ? 'rgba(255,190,100,.4)' : 'rgba(120,180,255,.32)'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.fillStyle = s.flags.leveraged ? '#ffd79a' : '#bcd9ff'; ctx.font = '600 ' + m.noticeFs + 'px ' + FONT;
      for (var li = 0; li < nb.lines.length; li++) ctx.fillText(nb.lines[li], PAD + 20, nb.y + m.noticeLh + li * m.noticeLh);
    });

    /* ---- 5 unified score bars (95:5) ---- */
    drawUnifiedSection(ctx, m, plan, unis, g, W, PAD, innerW, null);

    /* ---- key points ---- */
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO; spaced(ctx, t('png_points'), PAD, plan.pointsHeadY, 2);
    plan.points.forEach(function (pt) {
      ctx.textAlign = 'left';
      ctx.font = '900 ' + m.pointFs + 'px ' + FONT; ctx.fillStyle = g.c;
      ctx.fillText(pt.tag, PAD, pt.y + m.pointFs);
      ctx.fillStyle = '#E2E8F0'; ctx.font = '500 ' + m.pointFs + 'px ' + FONT;
      for (var li = 0; li < pt.lines.length; li++) ctx.fillText(pt.lines[li], PAD + pt.tagW, pt.y + m.pointFs + li * m.pointLh);
    });
    ctx.textAlign = 'left';

    /* ---- footer ---- */
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(PAD, footTop + 2); ctx.lineTo(W - PAD, footTop + 2); ctx.stroke();
    ctx.fillStyle = '#94A3B8'; ctx.font = '500 17px ' + FONT;
    var disc = wrapLines(ctx, t('card_disclaimer'), innerW);
    disc.slice(0, 2).forEach(function (ln, i) { ctx.fillText(ln, PAD, footTop + 28 + i * 22); });
    ctx.font = '800 16px ' + MONO;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.fillText('STOCKTIER', PAD, H - 24);
    var wb = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#FACC15'; ctx.fillText('GLOBAL', PAD + wb + 8, H - 24);
    var wg = ctx.measureText('GLOBAL').width;
    ctx.fillStyle = '#64748B'; ctx.fillText(' · stocktierglobal.com · X @Stocktierglobal', PAD + wb + wg + 8, H - 24);
    ctx.fillStyle = '#64748B'; ctx.textAlign = 'right'; ctx.fillText(t('as_of') + ' ' + fmtDate(s.base_date), W - PAD, H - 24);
    ctx.textAlign = 'left';
  }
  /* ================= Motion tier card (Canvas 1080×1350, 30fps, MediaRecorder) =================
     타임라인 (SNS 무한 루프 대응, 약 7.45초):
       0.00–0.30s  커버 프레임 (완성 카드)
       0.30–0.45s  암전 (0.15s, #090A0D 페이드)
       0.45–2.95s  모션 (2.5s) — 둥근 티어색 테두리 + 빛 확산 + 배지 임팩트 + 게이지 + 지지/저항/이탈 + 5축 + 핵심 요약
       2.95–7.45s  완성 카드 홀드 (4.5s, 잔광·불티만 천천히 유지)
     모션 구간의 안무 시간 tv는 v4 모션 카드의 3.5s 타임라인을 2.5s에 맞춰 1.4배 압축해 사용한다. */
  var MOTION = { coverEnd: 0.30, fadeEnd: 0.45, animEnd: 2.95, total: 7.45, vScale: 1.4, coverTv: 2.8, holdRate: 0.6 };
  var MOTION_FX = null;
  var motionRec = null;
  var motionFileUrl = null;

  function mClamp(x, a, b) { if (a == null) a = 0; if (b == null) b = 1; return Math.max(a, Math.min(b, x)); }
  function mLerp(a, b, p) { return a + (b - a) * p; }
  function mEaseOutCubic(p) { p = mClamp(p); return 1 - Math.pow(1 - p, 3); }
  function mEaseInOut(p) { p = mClamp(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; }
  function mEaseOutExpo(p) { p = mClamp(p); return p >= 1 ? 1 : 1 - Math.pow(2, -10 * p); }
  function mRnd(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  function motionTheme(grade) {
    var T = {
      S: { p: '250,204,21', l: '253,224,71', xl: '254,240,138', pale: '254,249,195', d: '245,158,11', deep: '217,119,6', deep2: '180,83,9', ray0: '255,250,220', ray1: '254,240,138', bloom0: '255,253,235', core1: '255,250,220' },
      A: { p: '52,211,153', l: '110,231,183', xl: '167,243,208', pale: '217,252,236', d: '16,185,129', deep: '14,159,110', deep2: '5,150,105', ray0: '210,255,238', ray1: '190,250,225', bloom0: '235,255,246', core1: '225,255,242' },
      B: { p: '96,165,250', l: '147,197,253', xl: '191,219,254', pale: '219,234,254', d: '59,130,246', deep: '37,99,235', deep2: '29,78,216', ray0: '219,234,254', ray1: '191,219,254', bloom0: '239,246,255', core1: '225,240,255' },
      C: { p: '251,113,133', l: '254,205,211', xl: '254,228,230', pale: '255,241,242', d: '244,63,94', deep: '225,29,72', deep2: '190,18,60', ray0: '255,228,230', ray1: '254,205,211', bloom0: '255,241,242', core1: '255,228,230' }
    };
    return T[grade] || T.A;
  }

  function motionFXData() {
    if (MOTION_FX) return MOTION_FX;
    var rnd = mRnd(20261227), i;
    var rays = [], minors = [], sparks = [], embers = [];
    for (i = 0; i < 15; i++) rays.push({ a: (i / 15) * Math.PI * 2 + (rnd() - .5) * 0.22, w: 0.020 + rnd() * 0.034, al: 0.42 + rnd() * 0.52, len: 0.70 + rnd() * 0.30, col: rnd() < 0.44 ? 'gold' : (rnd() < 0.26 ? 'white' : 'tier') });
    for (i = 0; i < 44; i++) minors.push({ a: rnd() * Math.PI * 2, w: 0.0035 + rnd() * 0.0075, al: 0.18 + rnd() * 0.35, len: 0.42 + rnd() * 0.52, col: rnd() < 0.44 ? 'gold' : 'tier' });
    for (i = 0; i < 36; i++) sparks.push({ a: rnd() * Math.PI * 2, sp: 150 + rnd() * 330, sz: 1.8 + rnd() * 3.8, delay: 0.25 + rnd() * 0.20, life: 0.50 + rnd() * 0.55, ck: rnd() < 0.38 ? 0 : (rnd() < 0.3 ? 1 : 2) });
    for (i = 0; i < 20; i++) embers.push({ a: rnd() * Math.PI * 2, r: 110 + rnd() * 360, sz: 1.2 + rnd() * 2.4, rise: 6 + rnd() * 16, ph: rnd() * Math.PI * 2, sp: 1.1 + rnd() * 1.7, dir: rnd() < .5 ? 1 : -1, al: 0.35 + rnd() * 0.5, ck: rnd() < .4 ? 0 : (rnd() < .5 ? 1 : 2) });
    MOTION_FX = { rays: rays, minors: minors, sparks: sparks, embers: embers };
    return MOTION_FX;
  }

  function mRadial(ctx, cx, cy, r, stops) {
    var g = ctx.createRadialGradient(cx, cy, 0, cx, cy, Math.max(1, r));
    for (var i = 0; i < stops.length; i++) g.addColorStop(stops[i][0], stops[i][1]);
    return g;
  }

  function drawMotionBurst(ctx, t, th, CX, CY) {
    if (t < 0.02) return;
    var fx = motionFXData();
    ctx.save();
    ctx.globalCompositeOperation = 'lighter';
    var out = mEaseOutExpo(mClamp((t - 0.03) / 0.50));
    var fin = mClamp((t - 0.03) / 0.10);
    var base = t < 0.55 ? 1 : (t < 1.10 ? mLerp(1, 0.56, mEaseInOut((t - 0.55) / 0.55)) : mLerp(0.56, 0.46, mClamp((t - 1.10) / 0.8)));
    var breathe = t > 1.10 ? 1 + 0.11 * Math.sin((t - 1.10) * 2.2) : 1;
    var alpha = fin * base * breathe;
    var rot = 0.24 * mEaseOutCubic(mClamp(t / 0.85)) + 0.05 * t;
    var rOut = 70 + 700 * out;
    var GRAD = {
      tier: [[0, 'rgba(' + th.ray0 + ',0)'], [0.055, 'rgba(' + th.ray1 + ',.88)'], [0.17, 'rgba(' + th.p + ',.60)'], [0.44, 'rgba(' + th.d + ',.22)'], [0.76, 'rgba(' + th.deep2 + ',.055)'], [1, 'rgba(' + th.deep2 + ',0)']],
      gold: [[0, 'rgba(255,250,220,0)'], [0.055, 'rgba(254,240,138,.92)'], [0.17, 'rgba(250,204,21,.66)'], [0.46, 'rgba(245,158,11,.25)'], [0.80, 'rgba(245,158,11,.055)'], [1, 'rgba(245,158,11,0)']],
      white: [[0, 'rgba(255,255,255,0)'], [0.07, 'rgba(255,255,255,.92)'], [0.20, 'rgba(' + th.ray0 + ',.42)'], [0.56, 'rgba(' + th.xl + ',.09)'], [1, 'rgba(' + th.xl + ',0)']]
    };
    var grads = { tier: mRadial(ctx, CX, CY, rOut, GRAD.tier), gold: mRadial(ctx, CX, CY, rOut, GRAD.gold), white: mRadial(ctx, CX, CY, rOut, GRAD.white) };
    var i, r;
    ctx.save(); ctx.translate(CX, CY); ctx.rotate(-rot * 0.55 + 0.55); ctx.translate(-CX, -CY);
    for (i = 0; i < fx.minors.length; i++) {
      r = fx.minors[i]; ctx.globalAlpha = mClamp(alpha * r.al); ctx.fillStyle = grads[r.col];
      ctx.beginPath(); ctx.moveTo(CX, CY); ctx.arc(CX, CY, rOut * r.len, r.a - r.w, r.a + r.w); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
    ctx.save(); ctx.translate(CX, CY); ctx.rotate(rot); ctx.translate(-CX, -CY);
    for (i = 0; i < fx.rays.length; i++) {
      r = fx.rays[i]; ctx.globalAlpha = mClamp(alpha * r.al); ctx.fillStyle = grads[r.col];
      ctx.beginPath(); ctx.moveTo(CX, CY); ctx.arc(CX, CY, rOut * r.len, r.a - r.w, r.a + r.w); ctx.closePath(); ctx.fill();
    }
    ctx.restore();
    ctx.globalAlpha = 1;
    /* gold halo + tier bloom */
    var blR = 430 * (0.22 + 0.95 * out);
    ctx.globalAlpha = mClamp(alpha * 0.80);
    ctx.fillStyle = mRadial(ctx, CX - 80, CY + 50, blR * 1.35, [[0, 'rgba(250,204,21,.50)'], [0.35, 'rgba(245,158,11,.20)'], [0.72, 'rgba(217,119,6,.05)'], [1, 'rgba(217,119,6,0)']]);
    ctx.beginPath(); ctx.arc(CX - 80, CY + 50, blR * 1.35, 0, Math.PI * 2); ctx.fill();
    ctx.globalAlpha = mClamp(alpha * 0.95);
    ctx.fillStyle = mRadial(ctx, CX, CY, blR, [[0, 'rgba(' + th.bloom0 + ',.95)'], [0.16, 'rgba(' + th.xl + ',.62)'], [0.40, 'rgba(' + th.p + ',.34)'], [0.72, 'rgba(' + th.d + ',.08)'], [1, 'rgba(' + th.d + ',0)']]);
    ctx.beginPath(); ctx.arc(CX, CY, blR, 0, Math.PI * 2); ctx.fill();
    /* white core flash */
    var coreA = mClamp((t - 0.24) / 0.07) * (t < 0.42 ? 1 : 1 - mEaseInOut(mClamp((t - 0.42) / 0.55)));
    if (coreA > 0) {
      var cr = 150 * (0.35 + 0.85 * out);
      ctx.globalAlpha = mClamp(coreA * 0.9);
      ctx.fillStyle = mRadial(ctx, CX, CY, cr, [[0, 'rgba(255,255,255,.98)'], [0.35, 'rgba(' + th.core1 + ',.62)'], [1, 'rgba(' + th.xl + ',0)']]);
      ctx.beginPath(); ctx.arc(CX, CY, cr, 0, Math.PI * 2); ctx.fill();
    }
    /* anamorphic flares */
    var fp = mClamp((t - 0.22) / 0.70);
    if (fp > 0 && fp < 1) {
      var fa = Math.sin(Math.PI * fp);
      var fLen = (0.25 + 0.75 * mEaseOutExpo(mClamp((t - 0.22) / 0.30))) * 560;
      ctx.save(); ctx.translate(CX, CY); ctx.scale(1, 0.055);
      ctx.globalAlpha = mClamp(fa * 0.95);
      ctx.fillStyle = mRadial(ctx, 0, 0, fLen, [[0, 'rgba(255,255,255,.95)'], [0.22, 'rgba(' + th.ray1 + ',.60)'], [0.55, 'rgba(' + th.p + ',.18)'], [1, 'rgba(' + th.p + ',0)']]);
      ctx.beginPath(); ctx.arc(0, 0, fLen, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
      ctx.save(); ctx.translate(CX, CY); ctx.scale(0.036, 1);
      ctx.globalAlpha = mClamp(fa * 0.72);
      ctx.fillStyle = mRadial(ctx, 0, 0, 330, [[0, 'rgba(255,255,255,.92)'], [0.28, 'rgba(254,240,138,.50)'], [0.65, 'rgba(250,204,21,.12)'], [1, 'rgba(250,204,21,0)']]);
      ctx.beginPath(); ctx.arc(0, 0, 330, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    ctx.globalAlpha = 1;
    /* impact rings */
    function ring(t0, dur, r0, r1, col, lw, op) {
      var p = mClamp((t - t0) / dur);
      if (p <= 0 || p >= 1) return;
      var rr0 = mLerp(r0, r1, mEaseOutCubic(p));
      ctx.globalAlpha = Math.pow(1 - p, 2) * op;
      ctx.strokeStyle = col; ctx.lineWidth = lw * (1 - p) + 1.2;
      ctx.beginPath(); ctx.arc(CX, CY, rr0, 0, Math.PI * 2); ctx.stroke();
    }
    ring(0.26, 0.58, 96, 400, 'rgba(' + th.ray1 + ',1)', 6, 0.95);
    ring(0.34, 0.62, 80, 450, 'rgba(250,204,21,1)', 4, 0.60);
    ring(0.26, 0.34, 70, 210, 'rgba(255,255,255,1)', 10, 0.75);
    ctx.globalAlpha = 1;
    /* sparks */
    for (i = 0; i < fx.sparks.length; i++) {
      var sk = fx.sparks[i];
      var sp = (t - sk.delay) / sk.life;
      if (sp <= 0 || sp >= 1) continue;
      var d = 34 + sk.sp * mEaseOutCubic(sp);
      var sx = CX + Math.cos(sk.a) * d, sy = CY + Math.sin(sk.a) * d * 0.86;
      var scol = sk.ck === 0 ? 'rgba(253,224,71,' : (sk.ck === 1 ? 'rgba(255,255,255,' : 'rgba(' + th.l + ',');
      var ska = Math.pow(1 - sp, 1.6) * 0.95;
      var skr = sk.sz * (1 - 0.4 * sp);
      ctx.globalAlpha = ska * 0.28; ctx.fillStyle = scol + '0.9)';
      ctx.beginPath(); ctx.arc(sx, sy, skr * 2.8, 0, Math.PI * 2); ctx.fill();
      ctx.globalAlpha = ska; ctx.fillStyle = scol + '0.95)';
      ctx.beginPath(); ctx.arc(sx, sy, skr, 0, Math.PI * 2); ctx.fill();
    }
    ctx.globalAlpha = 1;
    /* slow embers during hold */
    var eA = mClamp((t - 0.95) / 0.75);
    if (eA > 0) {
      for (i = 0; i < fx.embers.length; i++) {
        var em = fx.embers[i];
        var ang = em.a + 0.06 * t * em.dir;
        var rad = em.r + 14 * Math.sin(t * 0.6 + em.ph);
        var ex = CX + Math.cos(ang) * rad;
        var ey = CY + Math.sin(ang) * rad * 0.9 - (t - 0.95) * em.rise;
        if (ey < -10 || ey > 1360) continue;
        var tw = 0.30 + 0.70 * Math.pow(0.5 + 0.5 * Math.sin(t * em.sp + em.ph), 2);
        var ecol = em.ck === 0 ? 'rgba(253,224,71,' : (em.ck === 1 ? 'rgba(255,255,255,' : 'rgba(' + th.l + ',');
        var ema = mClamp(eA * em.al * tw * 0.85);
        ctx.globalAlpha = ema * 0.25; ctx.fillStyle = ecol + '0.85)';
        ctx.beginPath(); ctx.arc(ex, ey, em.sz * 2.6, 0, Math.PI * 2); ctx.fill();
        ctx.globalAlpha = ema; ctx.fillStyle = ecol + '0.95)';
        ctx.beginPath(); ctx.arc(ex, ey, em.sz, 0, Math.PI * 2); ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    ctx.restore();
  }

  /* 안무 시간(tv) 계산: 커버 → 암전 → 모션(2.5s) → 완성 홀드(4.5s) */
  function motionClock(t) {
    t = Math.max(0, Math.min(MOTION.total, t));
    if (t < MOTION.coverEnd) return { tv: MOTION.coverTv, veil: 0 };
    if (t < MOTION.fadeEnd) {
      var p = mClamp((t - MOTION.coverEnd) / (MOTION.fadeEnd - MOTION.coverEnd));
      return { tv: MOTION.coverTv, veil: p * p * (3 - 2 * p) };
    }
    if (t < MOTION.animEnd) return { tv: (t - MOTION.fadeEnd) * MOTION.vScale, veil: 0 };
    return { tv: 3.5 + (t - MOTION.animEnd) * MOTION.holdRate, veil: 0 };
  }

  /* 한 프레임 그리기 — s: 종목 데이터, nowT: 0..7.45초 (i18n 함수 t() 와 이름 충돌을 피해 nowT 로 둔다) */
  function drawMotionFrame(ctx, s, nowT) {
    var W = 1080, H = 1350, PAD = 56;
    var clk = motionClock(nowT), tv = clk.tv, veil = clk.veil;
    var g = GC[s.grade], th = motionTheme(s.grade), lv = s.levels, ind = s.indicators, cur = s.currency;
    var lg = state.lang;
    var innerW = W - PAD * 2;
    var footTop = H - 104;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.shadowBlur = 0; ctx.shadowColor = 'transparent';
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#090A0D'; ctx.fillRect(0, 0, W, H);

    /* ---------- content strings (drawScorecard 와 동일 규칙) ---------- */
    var nameTxt = nm(s);
    var themeTxt = langField(s, 'theme') || s.theme || '';
    var pills = [];
    if (secNm(s)) pills.push([secNm(s), '#c9dbec', 'rgba(255,255,255,.08)', 'rgba(255,255,255,.22)']);
    pills.push([themeTxt, g.c, 'rgba(255,255,255,.06)', g.c]);
    gateBadges(s).forEach(function (b) { pills.push([b.detail, '#FFD08A', 'rgba(255,140,30,.22)', 'rgba(255,175,70,.8)']); });
    if (s.flags.leveraged) pills.push([s.kind === 'inv' ? t('card_inv') : t('card_lev'), '#ffd08a', 'rgba(255,170,60,.16)', 'rgba(255,190,100,.6)']);
    if (s.flags.new_listing) pills.push([t('card_new', { n: s.history_days }), '#b9d8ff', 'rgba(96,165,250,.15)', 'rgba(120,180,255,.6)']);
    if (s.prev && s.prev.grade !== s.grade) pills.push([t('card_prev') + ' ' + s.prev.grade + ' → ' + s.grade, gRank(s.grade) > gRank(s.prev.grade) ? (L() ? '#86EFAC' : '#ff9aa3') : (L() ? '#FCA5A5' : '#9cc2ff'), 'rgba(255,255,255,.07)', 'rgba(255,255,255,.25)']);

    var singleSup = isSingleSupport(lv);
    var boxes = [
      { label: t('lv_support'), lines: supportLines(lv, cur), sub: singleSup ? '' : t('lv_avg', { v: price(lv.support_avg, cur) }), color: '#b9cbe0' },
      { label: t('lv_resistance'), lines: [price(lv.resistance, cur)], sub: pctClose(lv.pct_to_resistance_from_close), color: '#4fe0ab' },
      { label: t('lv_exit'), lines: [price(lv.exit, cur)], sub: pctClose(lv.pct_to_exit_from_close), color: '#ff8b98' }
    ];
    var noteTxt = t('lv_note', { avg: price(lv.support_avg, cur), res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support), rr: lv.risk_reward.toFixed(2), basis: cleanBasis(langField(lv, 'resistance_basis')) });
    var notices = langList(s, 'notices').slice(0, 3);
    var unis = unifiedRows(s);
    var phraseSet = (function () { var src = s.phrases[state.lang] || s.phrases.ko || {}, o = {}; for (var k in src) { if (Object.prototype.hasOwnProperty.call(src, k)) o[k] = { tag: src[k].tag, text: cleanBasis(src[k].text) }; } return o; })();
    var pointDefs = [];
    ['trend', 'flow', 'value', 'indicators'].forEach(function (pk) { if (phraseSet[pk]) pointDefs.push(phraseSet[pk]); });

    function metrics(mt, ex) {
      ex = ex || {};
      function I(a, b) { return Math.round(a + (b - a) * mt); }
      function F(a, b) { return a + (b - a) * mt; }
      return {
        bs: I(164, 152), by: 104, bRad: I(32, 30), gradeFs: I(116, 108), tierFs: I(15, 14), tierGap: 5,
        GR: I(78, 68), ring: I(17, 15), scoreFs: I(52, 44), capFs: I(18, 16), asOfFs: I(23, 20), asOfPad: I(34, 30),
        railGap: I(24, 20),
        nameFs: I(64, 58), pillFs: I(20, 19), pillH: I(38, 36), pillStep: I(44, 42), pillY: I(194, 192),
        priceFs: I(58, 52), chgFs: I(27, 25), prevFs: I(21, 20), priceGap: I(58, 54), prevGap: I(32, 30), topPad: I(64, 58),
        boxH: I(152, 138), boxGap: I(18, 16), boxRad: 18,
        lvLabelFs: I(20, 19), lvValueFs: I(33, 30), lvSubFs: I(20, 19),
        noteFs: I(20, 19),
        noticeFs: F(19, 17.5), noticeLh: I(24, 22), noticePad: 16, noticeGap: I(6, 5) + (ex.gN || 0),
        axisHeadFs: I(18, 17),
        uniLabelFs: I(26, 21), uniScoreFs: I(27, 22), uniBarH: I(16, 13), uniSubFs: 0, uniRowH: I(70, 50),
        pointFs: F(23, 20.5), pointLh: F(31, 27.5), pointTagGap: 12,
        g1: I(26, 14) + (ex.g1 || 0), g2: I(26, 20) + (ex.g2 || 0), gNN: I(10, 6) + (ex.gNN || 0),
        g3: I(34, 16) + (ex.g3 || 0), g3b: I(12, 8) + (ex.g3b || 0),
        g4: I(30, 14) + (ex.g4 || 0), g4b: I(12, 8) + (ex.g4b || 0), gItem: I(14, 6) + (ex.gItem || 0)
      };
    }
    function layout(m, clampToFoot) {
      var p = { m: m };
      p.gaugeOuter = m.GR + m.ring / 2;
      p.cx = W - PAD - p.gaugeOuter;
      p.rx = p.cx - p.gaugeOuter - m.railGap - m.bs;
      p.lw = p.rx - PAD - 28;
      p.asOfY = m.by + m.bs + m.asOfPad;
      p.nameSize = fitFont(ctx, nameTxt, '900', m.nameFs, FONT, p.lw);
      ctx.font = '800 ' + m.pillFs + 'px ' + FONT;
      p.pillPad = Math.max(12, Math.round(m.pillFs * 0.65));
      var px = PAD, py = m.pillY, rowsN = 1, pillPos = [];
      pills.forEach(function (pl) {
        var w = ctx.measureText(pl[0]).width + p.pillPad * 2;
        if (px + w > PAD + p.lw && px > PAD) { px = PAD; py += m.pillStep; rowsN += 1; }
        pillPos.push({ x: px, y: py, w: w, p: pl });
        px += w + 8;
      });
      p.pillPos = pillPos; p.pillRows = rowsN;
      p.pillsBottom = m.pillY + (rowsN - 1) * m.pillStep + m.pillH;
      p.priceY = Math.round(p.pillsBottom + m.priceGap);
      p.prevY = Math.round(p.priceY + m.prevGap);
      p.topEnd = Math.round(Math.max(p.priceY + m.topPad, p.asOfY + 14));
      p.boxY = p.topEnd + Math.round(m.g1);
      p.boxBottom = p.boxY + m.boxH;
      p.boxW = (innerW - m.boxGap * 2) / 3;
      p.lvGeom = boxes.map(function (b) {
        var labelY = p.boxY + Math.round(m.boxH * 0.25);
        if (b.lines.length > 1) return { labelY: labelY, valueYs: [p.boxY + Math.round(m.boxH * 0.47), p.boxY + Math.round(m.boxH * 0.675)], subY: p.boxY + Math.round(m.boxH * 0.86) };
        return { labelY: labelY, valueYs: [p.boxY + Math.round(m.boxH * 0.555)], subY: p.boxY + Math.round(m.boxH * 0.79) };
      });
      p.lvValueSizes = boxes.map(function (b) { return b.lines.map(function (ln) { return fitFont(ctx, ln, '900', m.lvValueFs, FONT, p.boxW - 24); }); });
      p.noteY = p.boxBottom + Math.round(m.g2);
      var nFs = m.noteFs, nLines = [noteTxt];
      while (nFs >= 10) { ctx.font = '600 ' + nFs + 'px ' + FONT; nLines = wrapLines(ctx, noteTxt, innerW); if (nLines.length <= 2) break; nFs -= 1; }
      p.noteSize = nFs; p.noteLines = nLines.slice(0, 3); p.noteLineH = Math.round(nFs * 1.34);
      var yc = p.noteY + Math.round(nFs * 0.34) + (p.noteLines.length - 1) * p.noteLineH;
      p.noticesBlk = [];
      if (notices.length) {
        yc += Math.round(m.gNN);
        ctx.font = '600 ' + m.noticeFs + 'px ' + FONT;
        notices.forEach(function (n, ni) {
          var lines = wrapLines(ctx, n, innerW - 40);
          var h = Math.round(lines.length * m.noticeLh + m.noticePad);
          p.noticesBlk.push({ y: yc, h: h, lines: lines });
          yc += h + (ni < notices.length - 1 ? m.noticeGap : 0);
        });
      }
      p.uniHeadY = Math.round(yc + m.g3);
      p.uniTop = Math.round(p.uniHeadY + m.g3b);
      p.uniBottom = p.uniTop + unis.length * m.uniRowH;
      p.pointsHeadY = Math.round(p.uniBottom + m.g4);
      var y = Math.round(p.pointsHeadY + m.g4b);
      p.pointsTop = y;
      p.points = [];
      for (var i = 0; i < pointDefs.length; i++) {
        var ph = pointDefs[i];
        ctx.font = '900 ' + m.pointFs + 'px ' + FONT;
        var tagW = ctx.measureText(ph.tag).width + m.pointTagGap;
        ctx.font = '500 ' + m.pointFs + 'px ' + FONT;
        var lines = wrapLines(ctx, ph.text, innerW - tagW);
        if (lines.length > 5) { lines = lines.slice(0, 5); lines[4] = lines[4].replace(/\s*\S$/, '') + '…'; }
        if (clampToFoot) {
          var room = Math.floor((footTop - 8 - (y + m.pointFs)) / m.pointLh) + 1;
          if (room < 1) break;
          if (lines.length > room) { lines = lines.slice(0, room); lines[room - 1] = lines[room - 1].replace(/\s*\S$/, '') + '…'; }
        }
        p.points.push({ tag: ph.tag, tagW: tagW, lines: lines, y: y });
        y = Math.round(y + lines.length * m.pointLh + m.gItem);
      }
      var lastPt = p.points[p.points.length - 1];
      if (lastPt) p.bottom = Math.round(lastPt.y + (lastPt.lines.length - 1) * m.pointLh + m.pointFs * 1.22);
      else p.bottom = Math.round(p.pointsHeadY + m.axisHeadFs);
      return p;
    }
    function spreadExtras(slack) {
      var nN = notices.length, nI = pointDefs.length;
      var capMap = { g1: 22, g2: 8, gNN: nN > 0 ? 12 : 0, gN: nN > 1 ? 5 * (nN - 1) : 0, g3: 28, g3b: 8, g4: 28, g4b: 10, gItem: nI > 1 ? 10 * (nI - 1) : 0 };
      var ex = {}, rem = slack, open = Object.keys(capMap).filter(function (k) { return capMap[k] > 0; });
      for (var it = 0; it < 5 && rem > 0.5 && open.length; it++) {
        var capSum = 0;
        open.forEach(function (k) { capSum += capMap[k] - (ex[k] || 0); });
        if (capSum <= 0.5) break;
        var add = Math.min(rem, capSum), ratio = add / capSum;
        open.forEach(function (k) { ex[k] = (ex[k] || 0) + (capMap[k] - (ex[k] || 0)) * ratio; });
        rem -= add;
        open = open.filter(function (k) { return (ex[k] || 0) < capMap[k] - 0.5; });
      }
      return { g1: ex.g1 || 0, g2: ex.g2 || 0, gNN: ex.gNN || 0, gN: (nN > 1 && ex.gN) ? ex.gN / (nN - 1) : 0, g3: ex.g3 || 0, g3b: ex.g3b || 0, g4: ex.g4 || 0, g4b: ex.g4b || 0, gItem: (nI > 1 && ex.gItem) ? ex.gItem / (nI - 1) : 0 };
    }

    var TARGET_END = 44, MIN_END = 30;
    var plan = layout(metrics(0, null));
    if (plan.bottom <= footTop - TARGET_END) {
      var slack = (footTop - TARGET_END) - plan.bottom;
      if (slack > 1) plan = layout(metrics(0, spreadExtras(slack)));
    } else if (plan.bottom > footTop - MIN_END) {
      for (var tt = 0.02; tt <= 1.0001; tt += 0.02) {
        var ptl = layout(metrics(tt, null));
        plan = ptl;
        if (ptl.bottom <= footTop - MIN_END) break;
      }
    }
    if (plan.bottom > footTop - 6) plan = layout(plan.m, true);
    var m = plan.m;

    /* ---------- silhouette clip ---------- */
    ctx.save();
    rr(ctx, 0, 0, W, H, 36); ctx.clip();

    /* ---------- 1) background (lifts in first 0.16s of motion) ---------- */
    var bgA = mEaseOutCubic(mClamp(tv / 0.16));
    if (bgA > 0) {
      ctx.save(); ctx.globalAlpha = bgA;
      var bg = ctx.createLinearGradient(0, 0, W, H);
      bg.addColorStop(0, '#171A22'); bg.addColorStop(.5, '#0F1116'); bg.addColorStop(1, '#090A0D');
      ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
      var rg = ctx.createRadialGradient(W * 0.83, H * 0.13, 20, W * 0.83, H * 0.13, 640);
      rg.addColorStop(0, g.glow); rg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }
    var gridA = mClamp(tv / 0.35);
    if (gridA > 0) {
      ctx.save(); ctx.globalAlpha = gridA;
      ctx.strokeStyle = 'rgba(255,255,255,.025)'; ctx.lineWidth = 1;
      for (var gx = PAD; gx < W; gx += 64) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
      for (var gy = 0; gy < H; gy += 64) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }
      ctx.restore();
    }
    ctx.textBaseline = 'alphabetic';

    /* ---------- 2) light burst behind the badge ---------- */
    var CX = plan.rx + m.bs / 2, CY = m.by + m.bs / 2;
    drawMotionBurst(ctx, tv, th, CX, CY);
    var flP = mClamp((tv - 0.25) / 0.42);
    if (flP > 0 && flP < 1) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      ctx.globalAlpha = 0.20 * Math.sin(Math.PI * flP);
      ctx.fillStyle = 'rgb(' + th.xl + ')'; ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }

    /* ---------- 3) header ---------- */
    var hdrE = mEaseOutCubic(mClamp((tv - 0.02) / 0.30));
    if (hdrE > 0) {
      ctx.save(); ctx.globalAlpha = hdrE; ctx.translate(0, -12 * (1 - hdrE));
      rr(ctx, PAD, 36, 34, 34, 9); ctx.fillStyle = '#FACC15'; ctx.fill();
      ctx.fillStyle = '#0B0C10';
      rr(ctx, PAD + 5, 55, 5, 10, 1.5); ctx.fill(); rr(ctx, PAD + 14.5, 48, 5, 17, 1.5); ctx.fill(); rr(ctx, PAD + 24, 41, 5, 24, 1.5); ctx.fill();
      ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.font = '900 25px ' + FONT;
      ctx.fillText('STOCKTIER', PAD + 46, 63);
      var wStock = ctx.measureText('STOCKTIER').width;
      ctx.fillStyle = '#FACC15'; ctx.font = '900 17px ' + MONO;
      spaced(ctx, 'GLOBAL', PAD + 46 + wStock + 12, 62, 2.5);
      ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 22px ' + MONO;
      ctx.fillText((s.exchange || '').toUpperCase() + ' · ' + s.ticker, W - PAD, 63);
      ctx.restore();
    }
    var lineE = mEaseOutCubic(mClamp((tv - 0.10) / 0.45));
    if (lineE > 0) {
      ctx.save(); ctx.globalAlpha = lineE;
      ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2;
      var midX = W / 2, hw = (innerW / 2) * lineE;
      ctx.beginPath(); ctx.moveTo(midX - hw, 88); ctx.lineTo(midX + hw, 88); ctx.stroke();
      ctx.restore();
    }

    /* ---------- 4) right rail: grade badge ---------- */
    var BT0 = 0.24;
    var badgeOp = mClamp((tv - BT0) / 0.055);
    if (badgeOp > 0) {
      var bs = m.bs, bx = plan.rx, by = m.by;
      var e0 = mEaseOutExpo(mClamp((tv - BT0) / 0.32));
      var bScale = mLerp(2.7, 1, e0);
      var bRot = mLerp(-9, 0, e0);
      var wob = mClamp((tv - (BT0 + 0.32)) / 0.30);
      if (wob > 0 && wob < 1) bScale += 0.022 * Math.sin(Math.PI * wob);
      var gl = 0;
      if (tv >= BT0) {
        var up = mEaseOutCubic(mClamp((tv - BT0) / 0.12));
        var dn = 1 - 0.52 * mEaseInOut(mClamp((tv - (BT0 + 0.32)) / 0.60));
        gl = up * dn + 0.09 * Math.sin((tv - 1.10) * 2.2) * mClamp((tv - 1.10) / 0.6);
      }
      var bcx = bx + bs / 2, bcy = by + bs / 2;
      ctx.save();
      ctx.globalAlpha = badgeOp;
      ctx.translate(bcx, bcy); ctx.rotate(bRot * Math.PI / 180); ctx.scale(bScale, bScale); ctx.translate(-bcx, -bcy);
      var haloR = bs * (0.96 + 0.30 * gl);
      var haloG = ctx.createRadialGradient(bcx, bcy, bs * 0.30, bcx, bcy, haloR);
      haloG.addColorStop(0, 'rgba(' + th.p + ',' + (0.30 + 0.38 * gl).toFixed(3) + ')');
      haloG.addColorStop(0.62, 'rgba(' + th.p + ',' + (0.12 + 0.22 * gl).toFixed(3) + ')');
      haloG.addColorStop(1, 'rgba(' + th.p + ',0)');
      ctx.fillStyle = haloG; ctx.beginPath(); ctx.arc(bcx, bcy, haloR, 0, Math.PI * 2); ctx.fill();
      rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = '#12141A'; ctx.fill();
      var bgr = ctx.createLinearGradient(bx, by, bx + bs, by + bs);
      bgr.addColorStop(0, '#2A2E3A'); bgr.addColorStop(.55, '#1B1E28'); bgr.addColorStop(1, '#12141A');
      rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = bgr; ctx.fill();
      var hgr = ctx.createRadialGradient(bx + bs * 0.3, by + bs * 0.02, 4, bx + bs * 0.3, by + bs * 0.02, bs * 0.95);
      hgr.addColorStop(0, 'rgba(255,255,255,.18)'); hgr.addColorStop(.42, 'rgba(255,255,255,.03)'); hgr.addColorStop(1, 'rgba(0,0,0,0)');
      rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = hgr; ctx.fill();
      rr(ctx, bx + 2, by + 2, bs - 4, bs - 4, m.bRad - 2); ctx.strokeStyle = g.c; ctx.lineWidth = 3.2; ctx.stroke();
      var lgrad = ctx.createLinearGradient(0, by + 16, 0, by + bs - 18);
      lgrad.addColorStop(0, '#ffffff'); lgrad.addColorStop(.36, g.b); lgrad.addColorStop(.72, g.c); lgrad.addColorStop(1, g.d);
      var lSc = mLerp(1.35, 1, mEaseOutExpo(mClamp((tv - (BT0 + 0.02)) / 0.36)));
      ctx.save(); ctx.textAlign = 'center'; ctx.font = '900 ' + m.gradeFs + 'px ' + FONT;
      ctx.fillStyle = 'rgba(' + th.p + ',' + (0.22 + 0.22 * gl).toFixed(3) + ')';
      ctx.translate(bx + bs / 2, by + bs - Math.round(bs * 0.21)); ctx.scale(lSc, lSc);
      ctx.fillText(s.grade, -3, 3); ctx.fillText(s.grade, 3, -2); ctx.fillText(s.grade, 0, -4);
      ctx.fillStyle = lgrad; ctx.fillText(s.grade, 0, 0); ctx.restore();
      ctx.textAlign = 'center'; ctx.fillStyle = g.c; ctx.font = '800 ' + m.tierFs + 'px ' + MONO;
      spaced(ctx, 'TIER', bx + bs / 2 - Math.round(m.tierFs * 1.35), by + bs - Math.round(bs * 0.08), m.tierGap);
      /* metallic diagonal shimmer (0.50–0.86 + faint echo 2.38–2.80) */
      var shx = null, sho = 0;
      var sp1 = mClamp((tv - 0.50) / 0.36);
      if (sp1 > 0 && sp1 < 1) { shx = mLerp(-170, 300, mEaseInOut(sp1)); sho = 1; }
      var sp2 = mClamp((tv - 2.38) / 0.42);
      if (sp2 > 0 && sp2 < 1) { shx = mLerp(-170, 300, mEaseInOut(sp2)); sho = 0.34; }
      if (shx !== null) {
        ctx.save(); rr(ctx, bx + 2, by + 2, bs - 4, bs - 4, m.bRad - 2); ctx.clip();
        ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = sho;
        var sx0 = bx + shx;
        var shg = ctx.createLinearGradient(sx0 - 46, by, sx0 + 46, by + bs);
        shg.addColorStop(0, 'rgba(255,255,255,0)'); shg.addColorStop(.5, 'rgba(255,255,255,.85)'); shg.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.fillStyle = shg;
        ctx.beginPath(); ctx.moveTo(sx0 - 46, by); ctx.lineTo(sx0 + 14, by); ctx.lineTo(sx0 - 30, by + bs); ctx.lineTo(sx0 - 90, by + bs); ctx.closePath(); ctx.fill();
        ctx.restore();
      }
      ctx.restore();
    }

    /* ---------- 5) gauge ---------- */
    var ga = mEaseOutCubic(mClamp((tv - 0.52) / 0.34));
    if (ga > 0) {
      var cxg = plan.cx, cyg = m.by + m.bs / 2, GR = m.GR;
      var gp = mEaseOutCubic(mClamp((tv - 0.92) / 0.90));
      var frac = Math.max(0, Math.min(100, s.score)) / 100 * gp;
      var pp = mClamp((tv - 1.82) / 0.40);
      var gPulse = (pp > 0 && pp < 1) ? Math.sin(Math.PI * pp) : 0;
      ctx.save(); ctx.globalAlpha = ga;
      ctx.translate(cxg, cyg); ctx.scale(0.86 + 0.14 * ga, 0.86 + 0.14 * ga); ctx.translate(-cxg, -cyg);
      ctx.lineWidth = m.ring; ctx.lineCap = 'butt'; ctx.strokeStyle = 'rgba(255,255,255,.12)';
      ctx.beginPath(); ctx.arc(cxg, cyg, GR, 0, Math.PI * 2); ctx.stroke();
      if (frac > 0) {
        ctx.save(); ctx.lineCap = 'round';
        ctx.globalAlpha = ga * (0.16 + 0.28 * gPulse); ctx.strokeStyle = 'rgb(' + th.p + ')'; ctx.lineWidth = m.ring + 14 + 10 * gPulse;
        ctx.beginPath(); ctx.arc(cxg, cyg, GR, -Math.PI / 2, -Math.PI / 2 + frac * Math.PI * 2); ctx.stroke();
        ctx.globalAlpha = ga; ctx.strokeStyle = g.c; ctx.lineWidth = m.ring;
        ctx.beginPath(); ctx.arc(cxg, cyg, GR, -Math.PI / 2, -Math.PI / 2 + frac * Math.PI * 2); ctx.stroke();
        ctx.restore();
        var ang = -Math.PI / 2 + frac * Math.PI * 2;
        ctx.save(); ctx.globalAlpha = ga * Math.min(1, gp * 8);
        ctx.fillStyle = g.b; ctx.beginPath(); ctx.arc(cxg + GR * Math.cos(ang), cyg + GR * Math.sin(ang), 6.5, 0, Math.PI * 2); ctx.fill();
        ctx.restore();
      }
      var scoreY = cyg + Math.round(m.scoreFs * 0.21);
      var shownTxt = gp >= 1 ? fmtScore(s.score) : String(Math.round(s.score * gp));
      ctx.textAlign = 'center'; ctx.font = '800 ' + m.scoreFs + 'px ' + MONO;
      if (gPulse > 0) { ctx.fillStyle = 'rgba(' + th.xl + ',' + (0.55 * gPulse).toFixed(3) + ')'; ctx.fillText(shownTxt, cxg - 2, scoreY + 2); ctx.fillText(shownTxt, cxg + 2, scoreY - 2); }
      ctx.fillStyle = '#ffffff';
      ctx.fillText(shownTxt, cxg, scoreY);
      ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.capFs + 'px ' + MONO; ctx.fillText('/ 100', cxg, scoreY + Math.round(m.capFs * 1.3));
      ctx.restore();
    }
    var asOfE = mEaseOutCubic(mClamp((tv - 0.80) / 0.30));
    if (asOfE > 0) {
      ctx.save(); ctx.globalAlpha = asOfE; ctx.translate(0, 8 * (1 - asOfE));
      ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.asOfFs + 'px ' + MONO;
      ctx.fillText(t('as_of') + ' ' + fmtDate(s.base_date), W - PAD, plan.asOfY);
      ctx.restore();
    }

    /* ---------- 6) left column: name / pills / price ---------- */
    var nameE = mEaseOutCubic(mClamp((tv - 0.05) / 0.36));
    if (nameE > 0) {
      ctx.save(); ctx.globalAlpha = nameE; ctx.translate(0, 26 * (1 - nameE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC';
      ctx.font = '900 ' + plan.nameSize + 'px ' + FONT; ctx.fillText(nameTxt, PAD, 172);
      ctx.restore();
    }
    var pillE = mEaseOutCubic(mClamp((tv - 0.19) / 0.32));
    if (pillE > 0) {
      ctx.save(); ctx.globalAlpha = pillE; ctx.translate(0, 14 * (1 - pillE));
      plan.pillPos.forEach(function (q) { drawPill(ctx, q.x, q.y, q.p[0], q.p[1], q.p[2], q.p[3], m.pillFs, m.pillH, plan.pillPad); });
      ctx.restore();
    }
    var priceE = mEaseOutCubic(mClamp((tv - 0.30) / 0.34));
    if (priceE > 0) {
      ctx.save(); ctx.globalAlpha = priceE; ctx.translate(0, 20 * (1 - priceE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
      var priceTxt = price(s.close, cur);
      ctx.font = '900 ' + m.priceFs + 'px ' + MONO; ctx.fillText(priceTxt, PAD, plan.priceY);
      var pw = ctx.measureText(priceTxt).width;
      ctx.font = '800 ' + m.chgFs + 'px ' + FONT; ctx.fillStyle = s.change_pct > 0 ? chgColors().up : (s.change_pct < 0 ? chgColors().down : chgColors().flat);
      ctx.fillText(arrow(s.change_pct) + ' ' + pct(s.change_pct), PAD + pw + 14, plan.priceY - Math.round(m.priceFs * 0.06));
      ctx.restore();
    }
    var prevE = mEaseOutCubic(mClamp((tv - 0.37) / 0.30));
    if (prevE > 0) {
      ctx.save(); ctx.globalAlpha = prevE; ctx.translate(0, 12 * (1 - prevE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + m.prevFs + 'px ' + FONT;
      ctx.fillText(t('png_prev_close') + price(s.prev_close, cur) + ' (' + signedMoney(s.change, cur) + ')', PAD, plan.prevY);
      ctx.restore();
    }
    var heroE = mEaseOutCubic(mClamp((tv - 0.48) / 0.50));
    if (heroE > 0) {
      ctx.save(); ctx.globalAlpha = heroE;
      ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2;
      var hmid = W / 2, hhw = (innerW / 2) * heroE;
      ctx.beginPath(); ctx.moveTo(hmid - hhw, plan.topEnd); ctx.lineTo(hmid + hhw, plan.topEnd); ctx.stroke();
      ctx.restore();
    }

    /* ---------- 7) levels (지지·저항·이탈) ---------- */
    boxes.forEach(function (b, i) {
      var t0 = 1.08 + i * 0.11;
      var e = mEaseOutCubic(mClamp((tv - t0) / 0.36));
      if (e <= 0) return;
      var x = PAD + i * (plan.boxW + m.boxGap);
      ctx.save(); ctx.globalAlpha = e;
      var cxb = x + plan.boxW / 2, cyb = plan.boxY + m.boxH / 2;
      ctx.translate(cxb, cyb); ctx.scale(0.95 + 0.05 * e, 0.95 + 0.05 * e); ctx.translate(0, (1 - e) * 28); ctx.translate(-cxb, -cyb);
      rr(ctx, x, plan.boxY, plan.boxW, m.boxH, m.boxRad); ctx.fillStyle = 'rgba(255,255,255,.04)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.09)'; ctx.lineWidth = 1.6; ctx.stroke();
      ctx.textAlign = 'center';
      var geo = plan.lvGeom[i];
      ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.lvLabelFs + 'px ' + FONT; ctx.fillText(b.label, cxb, geo.labelY);
      var vp = mEaseOutCubic(mClamp((tv - (t0 + 0.08)) / 0.30));
      var vsp = mClamp((tv - (t0 + 0.38)) / 0.30);
      ctx.save(); ctx.globalAlpha = e * mClamp(vp * 1.6);
      b.lines.forEach(function (ln, li) {
        ctx.font = '900 ' + plan.lvValueSizes[i][li] + 'px ' + FONT;
        if (vsp > 0 && vsp < 1) { ctx.fillStyle = 'rgba(' + th.xl + ',' + (0.55 * Math.sin(Math.PI * vsp)).toFixed(3) + ')'; ctx.fillText(ln, cxb, geo.valueYs[li] + (1 - vp) * 10); }
        ctx.fillStyle = '#ffffff';
        ctx.fillText(ln, cxb, geo.valueYs[li] + (1 - vp) * 10);
      });
      ctx.restore();
      if (b.sub) { ctx.globalAlpha = e * mClamp(vp * 1.4); ctx.fillStyle = b.color; ctx.font = '800 ' + m.lvSubFs + 'px ' + FONT; ctx.fillText(b.sub, cxb, geo.subY); }
      ctx.restore();
    });
    var noteE = mEaseOutCubic(mClamp((tv - 1.30) / 0.30));
    if (noteE > 0) {
      ctx.save(); ctx.globalAlpha = noteE; ctx.translate(0, 8 * (1 - noteE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + plan.noteSize + 'px ' + FONT;
      (plan.noteLines || [noteTxt]).forEach(function (ln, li) { ctx.fillText(ln, PAD, plan.noteY + li * plan.noteLineH); });
      ctx.restore();
    }

    /* ---------- 8) notices ---------- */
    plan.noticesBlk.forEach(function (nb, ni) {
      var ne = mEaseOutCubic(mClamp((tv - (1.36 + ni * 0.05)) / 0.28));
      if (ne <= 0) return;
      ctx.save(); ctx.globalAlpha = ne; ctx.translate(0, 8 * (1 - ne));
      rr(ctx, PAD, nb.y, innerW, nb.h, 12);
      ctx.fillStyle = s.flags.leveraged ? 'rgba(255,170,60,.14)' : 'rgba(96,165,250,.12)'; ctx.fill();
      ctx.strokeStyle = s.flags.leveraged ? 'rgba(255,190,100,.4)' : 'rgba(120,180,255,.32)'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.textAlign = 'left';
      ctx.fillStyle = s.flags.leveraged ? '#ffd79a' : '#bcd9ff'; ctx.font = '600 ' + m.noticeFs + 'px ' + FONT;
      for (var li = 0; li < nb.lines.length; li++) ctx.fillText(nb.lines[li], PAD + 20, nb.y + m.noticeLh + li * m.noticeLh);
      ctx.restore();
    });

    /* ---------- 9) 5 unified score bars (95:5) ---------- */
    var ahE = mEaseOutCubic(mClamp((tv - 1.42) / 0.22));
    var uniRv = function (i) {
      var rt0 = 1.46 + i * 0.05;
      var bt0 = 1.52 + i * 0.095;
      return { a: mEaseOutCubic(mClamp((tv - rt0) / 0.22)), p: mEaseOutCubic(mClamp((tv - bt0) / 0.32)) };
    };
    uniRv.headA = ahE;
    if (ahE > 0) drawUnifiedSection(ctx, m, plan, unis, g, W, PAD, innerW, uniRv);

    /* ---------- 10) key points ---------- */
    var phE = mEaseOutCubic(mClamp((tv - 1.76) / 0.22));
    if (phE > 0) {
      ctx.save(); ctx.globalAlpha = phE; ctx.translate(0, 8 * (1 - phE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO;
      spaced(ctx, t('png_points'), PAD, plan.pointsHeadY, 2);
      ctx.restore();
    }
    plan.points.forEach(function (pt, i) {
      var pe = mEaseOutCubic(mClamp((tv - (1.84 + i * 0.05)) / 0.22));
      if (pe <= 0) return;
      ctx.save(); ctx.globalAlpha = pe; ctx.translate((1 - pe) * -14, 0);
      ctx.textAlign = 'left';
      ctx.font = '900 ' + m.pointFs + 'px ' + FONT; ctx.fillStyle = g.c;
      ctx.fillText(pt.tag, PAD, pt.y + m.pointFs);
      ctx.fillStyle = '#E2E8F0'; ctx.font = '500 ' + m.pointFs + 'px ' + FONT;
      for (var li = 0; li < pt.lines.length; li++) ctx.fillText(pt.lines[li], PAD + pt.tagW, pt.y + m.pointFs + li * m.pointLh);
      ctx.restore();
    });

    /* ---------- 11) footer ---------- */
    var flE = mEaseOutCubic(mClamp((tv - 1.96) / 0.24));
    if (flE > 0) {
      ctx.save(); ctx.globalAlpha = flE;
      ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 1.6;
      var fmid = W / 2, fhw = (innerW / 2) * flE;
      ctx.beginPath(); ctx.moveTo(fmid - fhw, footTop + 2); ctx.lineTo(fmid + fhw, footTop + 2); ctx.stroke();
      ctx.restore();
    }
    var fE = mEaseOutCubic(mClamp((tv - 2.02) / 0.28));
    if (fE > 0) {
      ctx.save(); ctx.globalAlpha = fE; ctx.translate(0, 10 * (1 - fE));
      ctx.textAlign = 'left'; ctx.fillStyle = '#94A3B8'; ctx.font = '500 17px ' + FONT;
      var disc = wrapLines(ctx, t('card_disclaimer'), innerW);
      disc.slice(0, 2).forEach(function (ln, i) { ctx.fillText(ln, PAD, footTop + 28 + i * 22); });
      ctx.font = '800 16px ' + MONO;
      ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC'; ctx.fillText('STOCKTIER', PAD, H - 24);
      var wb = ctx.measureText('STOCKTIER').width;
      ctx.fillStyle = '#FACC15'; ctx.fillText('GLOBAL', PAD + wb + 8, H - 24);
      var wg = ctx.measureText('GLOBAL').width;
      ctx.fillStyle = '#64748B'; ctx.fillText(' · stocktierglobal.com · X @Stocktierglobal', PAD + wb + wg + 8, H - 24);
      ctx.fillStyle = '#64748B'; ctx.textAlign = 'right'; ctx.fillText(t('as_of') + ' ' + fmtDate(s.base_date), W - PAD, H - 24);
      ctx.textAlign = 'left';
      ctx.restore();
    }

    /* ---------- 12) tier-colour rounded frame (12px rim, radius 36) ---------- */
    var tfIn = mEaseOutCubic(mClamp((tv - 0.01) / 0.21));
    if (tfIn > 0) {
      var tfSc = 1 + 0.032 * (1 - mEaseOutCubic(mClamp((tv - 0.01) / 0.26)));
      var tfHit = 0;
      if (tv >= 0.24) tfHit = mClamp((tv - 0.24) / 0.05) * Math.exp(-(tv - 0.24) * 3.4);
      var tfEchoP = mClamp((tv - 1.82) / 0.40);
      var tfEcho = (tfEchoP > 0 && tfEchoP < 1) ? Math.sin(Math.PI * tfEchoP) : 0;
      var tfBr = (0.5 + 0.5 * Math.sin((tv - 1.10) * 2.2)) * mClamp((tv - 1.10) / 0.7);
      var bloomA = mClamp(0.26 + 0.58 * tfHit + 0.20 * tfEcho + 0.07 * tfBr) * tfIn;
      var sheenA = mClamp(0.95 * tfHit + 0.30 * tfEcho) * tfIn;
      var rimA = mClamp(0.30 + 0.60 * tfHit + 0.26 * tfEcho + 0.09 * tfBr) * tfIn;
      ctx.save();
      var tfGrad = ctx.createLinearGradient(0, 0, W, H);
      tfGrad.addColorStop(0, 'rgb(' + th.xl + ')'); tfGrad.addColorStop(0.10, 'rgb(' + th.p + ')');
      tfGrad.addColorStop(0.25, 'rgb(' + th.l + ')'); tfGrad.addColorStop(0.45, 'rgb(' + th.p + ')');
      tfGrad.addColorStop(0.58, 'rgb(' + th.xl + ')'); tfGrad.addColorStop(0.74, 'rgb(' + th.p + ')');
      tfGrad.addColorStop(0.90, 'rgb(' + th.d + ')'); tfGrad.addColorStop(1, 'rgb(' + th.xl + ')');
      ctx.translate(W / 2, H / 2); ctx.scale(tfSc, tfSc); ctx.translate(-W / 2, -H / 2);
      /* bloom (soft glow around the rim — layered strokes, no shadowBlur for smooth 30fps) */
      ctx.save(); ctx.strokeStyle = 'rgb(' + th.p + ')';
      var bl1 = [[44, 0.09], [30, 0.15], [20, 0.22]];
      for (var bi = 0; bi < bl1.length; bi++) {
        ctx.globalAlpha = mClamp(bloomA * bl1[bi][1] * 2.4);
        rr(ctx, 6, 6, W - 12, H - 12, 30); ctx.lineWidth = bl1[bi][0]; ctx.stroke();
      }
      ctx.restore();
      /* rim */
      ctx.save(); ctx.globalAlpha = rimA;
      rr(ctx, 6, 6, W - 12, H - 12, 30); ctx.strokeStyle = tfGrad; ctx.lineWidth = 12; ctx.stroke();
      ctx.restore();
      /* sheen sweep */
      if (sheenA > 0.01) {
        ctx.save(); ctx.globalAlpha = sheenA;
        var sg = ctx.createLinearGradient(0, 0, W, H);
        sg.addColorStop(0, 'rgba(255,255,255,.85)'); sg.addColorStop(0.22, 'rgba(255,255,255,.18)');
        sg.addColorStop(0.48, 'rgba(255,255,255,0)'); sg.addColorStop(0.74, 'rgba(255,255,255,.16)'); sg.addColorStop(1, 'rgba(255,255,255,.75)');
        rr(ctx, 6, 6, W - 12, H - 12, 30); ctx.strokeStyle = sg; ctx.lineWidth = 12; ctx.stroke();
        ctx.restore();
      }
      /* inner hairlines + outer bevel */
      ctx.save(); ctx.globalAlpha = rimA * 0.85;
      rr(ctx, 12.75, 12.75, W - 25.5, H - 25.5, 23.25); ctx.strokeStyle = 'rgba(0,0,0,.6)'; ctx.lineWidth = 1.5; ctx.stroke();
      rr(ctx, 17, 17, W - 34, H - 34, 20); ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 1.2; ctx.stroke();
      ctx.restore();
      ctx.save(); ctx.globalAlpha = rimA * 0.55;
      var bv = ctx.createLinearGradient(0, 0, 0, H);
      bv.addColorStop(0, 'rgba(255,255,255,.70)'); bv.addColorStop(0.5, 'rgba(255,255,255,.10)'); bv.addColorStop(1, 'rgba(255,255,255,.42)');
      rr(ctx, 0.75, 0.75, W - 1.5, H - 1.5, 35.25); ctx.strokeStyle = bv; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.restore();
      ctx.restore();
    }

    /* ---------- 13) blackout veil (0.30–0.45s) ---------- */
    if (veil > 0) {
      ctx.save(); ctx.globalAlpha = 1; ctx.fillStyle = 'rgba(9,10,13,' + veil.toFixed(4) + ')';
      ctx.fillRect(0, 0, W, H); ctx.restore();
    }
    ctx.restore(); /* end silhouette clip */
  }

  /* 테스트·검증용 훅 (읽기 전용) */
  window.__stMotionFrame = drawMotionFrame;
  window.__stMotionClock = motionClock;

  /* Web Audio 레전더리 팡파레 (배지 임팩트 시점에 맞춰 짧게) — 실패하면 조용히 무음 폴백 */
  function scheduleFanfare(ac, dest, delay) {
    var t0 = ac.currentTime + delay;
    var master = ac.createGain();
    master.gain.value = 0.0;
    master.connect(dest);
    master.gain.setValueAtTime(0.0001, t0);
    master.gain.exponentialRampToValueAtTime(0.22, t0 + 0.03);
    master.gain.exponentialRampToValueAtTime(0.16, t0 + 0.55);
    master.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.5);
    /* soft sub boom */
    var boom = ac.createOscillator(); boom.type = 'sine';
    boom.frequency.setValueAtTime(110, t0); boom.frequency.exponentialRampToValueAtTime(42, t0 + 0.45);
    var bg = ac.createGain(); bg.gain.setValueAtTime(0.0001, t0); bg.gain.exponentialRampToValueAtTime(0.7, t0 + 0.02); bg.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.6);
    boom.connect(bg); bg.connect(master); boom.start(t0); boom.stop(t0 + 0.65);
    /* shimmering fanfare notes (E major arpeggio + top chord) */
    var notes = [659.25, 830.61, 987.77, 1318.51, 1661.22];
    notes.forEach(function (f, i) {
      var st = t0 + 0.04 + i * 0.085;
      var o1 = ac.createOscillator(); o1.type = 'triangle'; o1.frequency.setValueAtTime(f, st);
      var o2 = ac.createOscillator(); o2.type = 'sine'; o2.frequency.setValueAtTime(f * 2, st);
      var ng = ac.createGain();
      ng.gain.setValueAtTime(0.0001, st);
      ng.gain.exponentialRampToValueAtTime(0.42 / (1 + i * 0.25), st + 0.015);
      ng.gain.exponentialRampToValueAtTime(0.0001, st + 0.9 + i * 0.08);
      o1.connect(ng); o2.connect(ng); ng.connect(master);
      o1.start(st); o1.stop(st + 1.1); o2.start(st); o2.stop(st + 1.1);
    });
    /* sparkle noise tail */
    try {
      var len = Math.floor(ac.sampleRate * 0.5);
      var buf = ac.createBuffer(1, len, ac.sampleRate);
      var ch = buf.getChannelData(0);
      for (var i = 0; i < len; i++) ch[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3);
      var src = ac.createBufferSource(); src.buffer = buf;
      var bp = ac.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 5200; bp.Q.value = 0.8;
      var ng2 = ac.createGain(); ng2.gain.value = 0.10;
      src.connect(bp); bp.connect(ng2); ng2.connect(master);
      src.start(t0 + 0.18);
    } catch (e) {}
  }

  function pickMotionMime() {
    if (!window.MediaRecorder || !MediaRecorder.isTypeSupported) return '';
    var list = [
      'video/mp4;codecs=avc1.640028,mp4a.40.2', 'video/mp4;codecs=avc1.42E01E,mp4a.40.2',
      'video/mp4;codecs=avc1,mp4a.40.2', 'video/mp4',
      'video/webm;codecs=vp9,opus', 'video/webm;codecs=vp8,opus', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'
    ];
    for (var i = 0; i < list.length; i++) { try { if (MediaRecorder.isTypeSupported(list[i])) return list[i]; } catch (e) {} }
    return '';
  }

  function motionBtnReset() {
    var b = $('motionBtn'), l = $('motionLabel');
    if (b) { b.disabled = false; }
    if (l) l.textContent = t('motion_btn');
  }
  function showMotionFile(url, filename) {
    var a = $('motionFile'); if (!a) return;
    if (motionFileUrl && motionFileUrl !== url) { try { URL.revokeObjectURL(motionFileUrl); } catch (e) {} }
    motionFileUrl = url;
    a.href = url; a.download = filename;
    a.textContent = '⬇ ' + t('toast_motion_saved');
    a.hidden = false;
  }

  /* Android Chrome 의 MP4 MediaRecorder 는 moov 의 mvhd/tkhd/mdhd duration 을 0 이나 녹화 초반 값(예: 2.855s)으로
     기록해, 삼성 갤러리 등 시스템 갤러리가 7.45초 영상을 00:02 로 표시한다. 실제 미디어 조각(moof/mdat)에는 전체 길이가
     들어 있으므로 moov 헤더의 duration 필드만 실제 길이로 채운다. 구조가 예상과 다르면 patch 를 건너뛰고 원본을 그대로 쓴다. */
  function patchMp4Duration(buf, durationSec) {
    var dv = new DataView(buf);
    function u32(o) { return dv.getUint32(o, false); }
    function u64(o) { return u32(o) * 4294967296 + u32(o + 4); }
    function btype(o) {
      return String.fromCharCode(dv.getUint8(o), dv.getUint8(o + 1), dv.getUint8(o + 2), dv.getUint8(o + 3));
    }
    function walk(start, end, fn) {
      var o = start;
      while (o + 8 <= end) {
        var size = u32(o), t = btype(o + 4), hdr = 8;
        if (size === 1) { if (o + 16 > end) return; size = u64(o + 8); hdr = 16; }
        else if (size === 0) size = end - o;
        if (size < hdr || o + size > end) return;
        fn(t, o + hdr, o + size);
        o += size;
      }
    }
    function putDur(pos, ts, v1) {
      var cur = v1 ? u64(pos) : u32(pos);
      var exp = Math.round(durationSec * ts);
      if (!(ts > 0) || !(exp > 0)) return;
      if (cur < exp * 0.8) {
        if (v1) {
          dv.setUint32(pos, Math.floor(exp / 4294967296), false);
          dv.setUint32(pos + 4, exp % 4294967296, false);
        } else {
          dv.setUint32(pos, Math.min(exp, 4294967295), false);
        }
      }
    }
    var moov = null;
    walk(0, dv.byteLength, function (t, p, e) { if (t === 'moov' && !moov) moov = [p, e]; });
    if (!moov) return;
    var movieTs = 0;
    walk(moov[0], moov[1], function (t, p, e) {
      if (t === 'mvhd' && e - p >= 20) {
        var v = dv.getUint8(p);
        if (v === 1) {
          if (e - p < 32) return;
          movieTs = u32(p + 20);
          putDur(p + 24, movieTs, true);
        } else {
          movieTs = u32(p + 12);
          putDur(p + 16, movieTs, false);
        }
      }
    });
    if (!(movieTs > 0)) movieTs = 1000;
    walk(moov[0], moov[1], function (t, p, e) {
      if (t === 'mvex') {
        /* mehd(fragment_duration)가 있으면 함께 채운다 */
        walk(p, e, function (t2, p2, e2) {
          if (t2 !== 'mehd' || e2 - p2 < 8) return;
          if (dv.getUint8(p2) === 1) { if (e2 - p2 >= 12) putDur(p2 + 4, movieTs, true); }
          else putDur(p2 + 4, movieTs, false);
        });
        return;
      }
      if (t !== 'trak') return;
      walk(p, e, function (t2, p2, e2) {
        if (t2 === 'tkhd' && e2 - p2 >= 24) {
          if (dv.getUint8(p2) === 1) { if (e2 - p2 >= 36) putDur(p2 + 28, movieTs, true); }
          else putDur(p2 + 20, movieTs, false);
        } else if (t2 === 'mdia') {
          walk(p2, e2, function (t3, p3, e3) {
            if (t3 !== 'mdhd' || e3 - p3 < 20) return;
            if (dv.getUint8(p3) === 1) { if (e3 - p3 >= 32) putDur(p3 + 24, u32(p3 + 20), true); }
            else putDur(p3 + 16, u32(p3 + 12), false);
          });
        }
      });
    });
  }

  function exportMotionCard() {
    var d = state.detail; if (!d) return;
    var s = BY[d.mk] && BY[d.mk][d.ticker]; if (!s) return;
    if (motionRec) return;
    var btn = $('motionBtn'), lab = $('motionLabel');
    if (!window.MediaRecorder || !HTMLCanvasElement.prototype.captureStream) { toast(t('motion_unsupported')); return; }
    var mime = pickMotionMime();
    if (!mime) { toast(t('motion_unsupported')); return; }

    var canvas = document.createElement('canvas');
    canvas.width = 1080; canvas.height = 1350;
    canvas.style.cssText = 'position:fixed;left:-2000px;top:0;width:1080px;height:1350px;opacity:0;pointer-events:none';
    document.body.appendChild(canvas);
    var ctx = canvas.getContext('2d');
    drawMotionFrame(ctx, s, 0);

    /* 수동 프레임 캡처(requestFrame)를 지원하면 captureStream(0) + 우리 타이머(30fps)로 프레임을 정확히 보낸다.
       (일부 환경에서 requestAnimationFrame 이 인코더 부하로 느려지는 것을 피하고 30fps 를 유지) */
    var stream = null, vtrack = null, manualFrames = false;
    try {
      var s1 = canvas.captureStream(30);
      var t1 = s1.getVideoTracks()[0];
      if (t1 && typeof t1.requestFrame === 'function') {
        try { t1.stop(); } catch (e0) {}
        stream = canvas.captureStream(0); vtrack = stream.getVideoTracks()[0]; manualFrames = true;
      } else { stream = s1; vtrack = t1; }
    } catch (eS) {
      try { stream = canvas.captureStream(30); } catch (eS2) {
        try { if (canvas.parentNode) canvas.parentNode.removeChild(canvas); } catch (eS3) {}
        toast(t('motion_unsupported')); return;
      }
    }
    var audioCtx = null, audioTracks = [];
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (AC) {
        audioCtx = new AC();
        if (audioCtx.state === 'suspended' && audioCtx.resume) { try { audioCtx.resume(); } catch (e2) {} }
        var dest = audioCtx.createMediaStreamDestination();
        scheduleFanfare(audioCtx, dest, MOTION.fadeEnd + 0.24 * (1 / MOTION.vScale));
        /* 오디오 트랙 무음 공백 방지: 팡파레가 끝난 뒤(2.95~7.45s 유지 구간)에도 목적지가 활성 상태를 유지하도록
           비가청 저주파(25Hz, 0.006 = 약 -44dB) 연속 오실레이터를 전체 길이+0.5s 동안 연결해 둔다.
           (Android Chrome 하드웨어 AAC 인코더는 -80dB(0.0001) 같은 극저음량을 무음으로 보고 ~3.48s에서 오디오를 끊음) */
        try {
          var keepGain = audioCtx.createGain();
          keepGain.gain.value = 0.006;
          var keepOsc = audioCtx.createOscillator();
          keepOsc.type = 'sine';
          keepOsc.frequency.value = 25;
          keepOsc.connect(keepGain); keepGain.connect(dest);
          var keepT0 = audioCtx.currentTime;
          keepOsc.start(keepT0);
          keepOsc.stop(keepT0 + MOTION.total + 0.5);
        } catch (eKeep) {}
        audioTracks = dest.stream.getAudioTracks();
        for (var ai = 0; ai < audioTracks.length; ai++) stream.addTrack(audioTracks[ai]);
      }
    } catch (e) { audioCtx = null; }

    var chunks = [];
    var rec;
    try {
      rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 6000000, audioBitsPerSecond: 128000 });
    } catch (e3) {
      try { rec = new MediaRecorder(stream); mime = rec.mimeType || 'video/webm'; } catch (e4) {
        cleanup(); toast(t('motion_unsupported')); return;
      }
    }
    motionRec = rec;
    if (btn) btn.disabled = true;
    function cleanup() {
      motionRec = null;
      try { if (audioCtx && audioCtx.close) audioCtx.close(); } catch (e) {}
      try { for (var i = 0; i < stream.getTracks().length; i++) stream.getTracks()[i].stop(); } catch (e) {}
      try { if (canvas.parentNode) canvas.parentNode.removeChild(canvas); } catch (e) {}
    }
    rec.ondataavailable = function (ev) { if (ev.data && ev.data.size) chunks.push(ev.data); };
    rec.onerror = function () { cleanup(); motionBtnReset(); toast(t('motion_unsupported')); };
    rec.onstop = function () {
      var type = (rec.mimeType || mime || 'video/webm').split(';')[0];
      var ext = type.indexOf('mp4') >= 0 ? 'mp4' : 'webm';
      var blob = new Blob(chunks, { type: type });
      var filename = 'StockTierGlobal_motion_' + s.ticker + '_' + s.base_date + '.' + ext;
      function deliver(out) {
        if (!out || !out.size) { toast(t('err_network')); return; }
        var url = URL.createObjectURL(out);
        var a = $('downloadLink');
        a.href = url; a.download = filename;
        try {
          if (typeof window.gtag === 'function') {
            window.gtag('event', 'download_scorecard', {
              ticker: s && s.ticker ? s.ticker : '',
              market: s && s.market_key ? s.market_key : (d.mk || ''),
              kind: 'motion'
            });
          }
        } catch (eG) {}
        a.click();
        showMotionFile(url, filename);
        toast(t('toast_motion_saved'));
      }
      if (!blob.size) { cleanup(); motionBtnReset(); toast(t('err_network')); return; }
      if (ext === 'mp4' && blob.arrayBuffer) {
        try {
          blob.arrayBuffer().then(function (ab) {
            var out = blob;
            try {
              patchMp4Duration(ab, MOTION.total);
              out = new Blob([new Uint8Array(ab)], { type: type });
            } catch (eP) { out = blob; }
            try { deliver(out); } catch (eD) { toast(t('err_network')); }
            cleanup();
            motionBtnReset();
          }, function () {
            try { deliver(blob); } catch (eD2) { toast(t('err_network')); }
            cleanup();
            motionBtnReset();
          });
          return;
        } catch (eA) {}
      }
      try { deliver(blob); } catch (e5) { toast(t('err_network')); }
      cleanup();
      motionBtnReset();
    };

    /* timeslice 를 넘기지 않으면 MediaRecorder 가 전체 데이터를 모아 stop 시 완전한 mp4 헤더를 쓴다.
       (250ms timeslice 는 Android Chrome 에서 duration 이 잘린 moov 또는 조각난 mp4 를 만들었다) */
    rec.start();
    function nowMs() { return (window.performance && performance.now) ? performance.now() : Date.now(); }
    var t0 = nowMs();
    var frame = 0, FPS = 30, INTERVAL = 1000 / FPS, TOTAL_MS = MOTION.total * 1000;
    /* 1x1 픽셀 깜빡임: 정지 구간(2.95~7.45s)에도 매 프레임이 이전 프레임과 달라지게 해
       Android 하드웨어 avc1 인코더/captureStream 이 동일 프레임을 건너뛰거나 녹화를 줄이지 않게 한다. */
    function markFrameDistinct() {
      try {
        ctx.fillStyle = (frame & 1) ? 'rgba(0,0,0,0.015)' : 'rgba(255,255,255,0.015)';
        ctx.fillRect(0, 0, 1, 1);
      } catch (ePx) {}
    }
    function tick() {
      if (motionRec !== rec) return;
      var elapsed = nowMs() - t0;
      var tt = Math.min(elapsed / 1000, MOTION.total);
      try { drawMotionFrame(ctx, s, tt); } catch (e6) {}
      markFrameDistinct();
      if (manualFrames && vtrack) { try { vtrack.requestFrame(); } catch (e9) {} }
      var pct = Math.min(100, Math.floor(elapsed / TOTAL_MS * 100));
      if (lab) lab.textContent = t('motion_btn') + ' ' + pct + '%';
      if (elapsed < TOTAL_MS) {
        frame++;
        /* 프레임을 놓치거나(탭 스로틀) 그리기가 조금 느려도 다음 슬롯(30fps 경계)에 맞춰 이어간다.
           wait 는 항상 [1, INTERVAL] 범위로 제한해 타이머가 0/음수로 폭주하거나 멈추지 않게 한다. */
        var nextAt = (Math.floor(elapsed / INTERVAL) + 1) * INTERVAL;
        var wait = nextAt - (nowMs() - t0);
        if (!(wait >= 1)) wait = 1;
        else if (wait > INTERVAL) wait = INTERVAL;
        setTimeout(tick, wait);
      } else {
        try { drawMotionFrame(ctx, s, MOTION.total); } catch (e7) {}
        markFrameDistinct();
        if (manualFrames && vtrack) { try { vtrack.requestFrame(); } catch (e9b) {} }
        if (lab) lab.textContent = t('motion_btn') + ' 100%';
        setTimeout(function () {
          try { if (rec.state !== 'inactive') rec.stop(); else cleanup(); } catch (e8) { cleanup(); motionBtnReset(); }
        }, 80);
      }
    }
    tick();
  }

  function exportPNG() {
    var d = state.detail; if (!d) return;
    var s = BY[d.mk][d.ticker]; if (!s) return;
    ensureLogo(function () {
      try {
        drawScorecard(s);
        var url = $('pngCanvas').toDataURL('image/png');
        var a = $('downloadLink');
        a.href = url;
        a.download = 'StockTierGlobal_' + s.ticker + '_' + s.base_date + '.png';
        try {
          if (typeof window.gtag === 'function') {
            window.gtag('event', 'download_scorecard', {
              ticker: s && s.ticker ? s.ticker : '',
              market: s && s.market_key ? s.market_key : (d.mk || ''),
              kind: 'png'
            });
          }
        } catch (eG) {}
        a.click();
        toast(t('toast_saved'));
      } catch (e) { toast(t('err_network')); }
    });
  }

  /* ================= events / init ================= */
  /* 모바일 스크롤 시 툴바 1줄 컴팩트 모드 — 내리면 접힘, 맨 위·위로 스크롤·검색 포커스 시 펼침 */
  function initToolbarCompact() {
    var tb = document.querySelector('.toolbar'); if (!tb) return;
    var lastY = window.pageYOffset || document.documentElement.scrollTop || 0;
    var ticking = false, lockUntil = 0;
    function update() {
      ticking = false;
      var y = window.pageYOffset || document.documentElement.scrollTop || 0;
      if (state.detail) { tb.classList.remove('compact'); lastY = y; return; }
      var now = Date.now();
      /* 툴바 높이가 바뀌면 브라우저 스크롤 앵커링이 scrollY를 보정하며 scroll 이벤트를 다시 보낸다 —
         그 이벤트로 바로 되돌리지 않도록 잠시 잠그어 접힘/펼침 깜박임(무한 토글)을 막는다. */
      if (now < lockUntil) { lastY = y; return; }
      if (y > 120 && y > lastY + 2) { if (!tb.classList.contains('compact')) lockUntil = now + 280; tb.classList.add('compact'); }
      else if (y < 80 || y < lastY - 6) { if (tb.classList.contains('compact')) lockUntil = now + 280; tb.classList.remove('compact'); }
      lastY = y;
    }
    window.addEventListener('scroll', function () { if (ticking) return; ticking = true; requestAnimationFrame(update); }, { passive: true });
    var sb = $('search');
    if (sb) sb.addEventListener('focus', function () { tb.classList.remove('compact'); });
  }
  function renderAll() { renderHeader(); renderSortSwitch(); renderChips(); renderMovers(); renderBoard(); renderRules(); renderNewsletter(); syncViewMode(); try { renderTrShortcut(); } catch (e) {} if (visCache) renderVisitors(visCache.today, visCache.total, visCache.local); }
  /* StockTier Daily 뉴스레터 구독 폼 (Buttondown stocktierdaily · 홈 보드 하단 + 상세 뷰 하단) */
  function nlFormHTML(prefix) {
    return '<form class="nl-form" action="https://buttondown.com/api/emails/embed-subscribe/stocktierdaily" method="post" target="popupwindow">' +
      '<input type="email" name="email" id="' + prefix + 'Email" required placeholder="' + esc(t('nl_ph')) + '" aria-label="' + esc(t('nl_ph')) + '" autocomplete="email">' +
      '<input type="hidden" value="1" name="embed">' +
      '<button type="submit">' + esc(t('nl_home_btn')) + '</button></form>';
  }
  function nlCardHTML(prefix) {
    return '<span class="nl-eyebrow">✉ ' + esc(t('nl_eyebrow')) + '</span>' +
      '<h3 class="nl-title">' + esc(t('nl_home_title')) + '</h3>' +
      '<p class="nl-desc">' + esc(t('nl_home_desc')) + '</p>' +
      nlFormHTML(prefix) +
      '<p class="nl-note">' + esc(t('nl_note')) + '</p>';
  }
  function renderNewsletter() {
    var a = $('newsletter'), b = $('newsletterDetail');
    if (a) a.innerHTML = nlCardHTML('nlHome');
    if (b) b.innerHTML = nlCardHTML('nlDetail');
  }
  /* PWA: manifest 링크는 HTML에 있고, 여기서는 서비스 워커만 등록한다(사이트 호스팅에서만, 미니앱 제외). */
  function initPWA() {
    try {
      if (isMiniHost()) return;
      if (!('serviceWorker' in navigator)) return;
      var secure = location.protocol === 'https:' || location.hostname === 'localhost' || location.hostname === '127.0.0.1';
      if (!secure) return;
      var reg = function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); };
      if (document.readyState === 'complete') reg(); else window.addEventListener('load', reg);
    } catch (e) {}
  }
  function bindStatic() {
    $('search').addEventListener('input', function (e) {
      state.q = e.target.value || '';
      $('searchClear').classList.toggle('show', !!state.q);
      if (state.q.trim()) { if (state.watchOnly) state.watchOnly = false; enterSearch(); }
      else { state.viewList = null; state.viewLoading = false; renderChips(); renderBoard(); syncViewMode(); }
    });
    $('searchClear').addEventListener('click', function () { state.q = ''; $('search').value = ''; $('searchClear').classList.remove('show'); state.viewList = null; state.viewLoading = false; renderChips(); renderBoard(); syncViewMode(); $('search').focus(); });
    var dstar0 = $('detailStar');
    if (dstar0) dstar0.addEventListener('click', function () { if (state.detail) toggleWatch(state.detail.mk, state.detail.ticker); });
    $('backBtn').addEventListener('click', function () { closeDetail(false); });
    $('saveBtn').addEventListener('click', exportPNG);
    window.addEventListener('resize', function () { if (state.detail) layoutRangeBars($('card')); });
    if (document.fonts && document.fonts.ready && document.fonts.ready.then) document.fonts.ready.then(function () { if (state.detail) layoutRangeBars($('card')); });
    $('motionBtn').addEventListener('click', exportMotionCard);
    initToolbarCompact();
    var copyBtn = $('copyLinkBtn');
    if (copyBtn) copyBtn.addEventListener('click', copyShareLink);
    var shareXBtn = $('shareXBtn');
    if (shareXBtn) shareXBtn.addEventListener('click', function () {
      var d = state.detail; if (!d) return;
      var s = BY[d.mk] && BY[d.mk][d.ticker];
      try {
        if (typeof window.gtag === 'function') {
          window.gtag('event', 'share_link', {
            ticker: s && s.ticker ? s.ticker : (d.ticker || ''),
            market: s && s.market_key ? s.market_key : (d.mk || ''),
            method: 'x'
          });
        }
      } catch (eG) {}
    });
    $('detailLang').addEventListener('change', function (e) {
      var v = e.target.value;
      if (v === 'zh-hant') { store.set('stg_hant', '1'); if (state.lang === 'zh') applyHantChange(); else setLang('zh'); }
      else if (v === 'zh') { store.set('stg_hant', '0'); if (state.lang === 'zh') applyHantChange(); else setLang('zh'); }
      else setLang(v);
    });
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
    var tnEl = $('mainNav');
    if (tnEl) tnEl.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('a[data-foot]') : null;
      if (!a) return;
      if (!isMiniHost()) return;
      e.preventDefault();
      var slug = a.getAttribute('data-foot');
      openSiteInfo(slug, t('nav_' + slug));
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
      /* More ▾ · 언어 ▾ · 시장 ▾ 드롭다운 — 바깥 클릭 시 닫기 */
      var nmOpen = document.querySelectorAll('.nav-more[open], .lang-more[open], .country-more[open]');
      if (nmOpen.length && !(e.target.closest && e.target.closest('.nav-more, .lang-more, .country-more'))) {
        for (var nm = 0; nm < nmOpen.length; nm++) nmOpen[nm].removeAttribute('open');
      }
      var btn = e.target.closest ? e.target.closest('[data-close]') : null;
      if (btn) { hideModal(btn.getAttribute('data-close')); if (btn.getAttribute('data-close') === 'loginModal') comm.pending = null; return; }
      /* ☆/★ 토글 — 타일/행 열기로 번지지 않게 먼저 가로챈다 */
      var star = e.target.closest ? e.target.closest('.tile-star, .srow-star') : null;
      if (star) { e.preventDefault(); e.stopPropagation(); toggleWatch(star.getAttribute('data-mk'), star.getAttribute('data-ticker')); return; }
      var mv = e.target.closest ? e.target.closest('.mchip, .mover, .tile, .srow') : null;
      if (mv) {
        /* 타일은 <a href="/{market}/{ticker}/"> — Ctrl/Cmd/Shift/휠클릭·새 탭은 브라우저 기본 동작으로 정적 페이지를 연다 */
        if (mv.tagName === 'A') {
          if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0) return;
          e.preventDefault();
        }
        openDetail(mv.getAttribute('data-mk'), mv.getAttribute('data-ticker'), false); return;
      }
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
    ['loginNick', 'chkConsent'].forEach(function (id) {
      $(id).addEventListener('input', updateLoginBtn);
      $(id).addEventListener('change', updateLoginBtn);
    });
    $('loginSubmit').addEventListener('click', function () {
      if ($('loginSubmit').disabled) return;
      var nick = $('loginNick').value.trim();
      if (!loginState.provider) { $('loginErr').textContent = t('login_err_provider'); return; }
      if (nick.length < 1 || nick.length > 20) { $('loginErr').textContent = t('login_err_nick'); return; }
      if (!$('chkConsent').checked) { $('loginErr').textContent = t('login_err_consent'); return; }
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
      if (e.key === 'Enter' || e.key === ' ') {
        var card = e.target && e.target.closest ? e.target.closest('.tile, .srow') : null;
        if (card && !(e.target.closest && e.target.closest('.tile-star, .srow-star'))) { e.preventDefault(); openDetail(card.getAttribute('data-mk'), card.getAttribute('data-ticker'), false); return; }
      }
      if (e.key !== 'Escape') return;
      var cmOpen = document.querySelectorAll('.country-more[open]');
      if (cmOpen.length) {
        for (var cmi = 0; cmi < cmOpen.length; cmi++) {
          cmOpen[cmi].removeAttribute('open');
          var cms = cmOpen[cmi].querySelector('summary');
          if (cms) { try { cms.focus(); } catch (eC) {} }
        }
        return;
      }
      var lmOpen = document.querySelectorAll('.lang-more[open]');
      if (lmOpen.length) {
        for (var lmi = 0; lmi < lmOpen.length; lmi++) {
          lmOpen[lmi].removeAttribute('open');
          var lms = lmOpen[lmi].querySelector('summary');
          if (lms) { try { lms.focus(); } catch (eF) {} }
        }
        return;
      }
      if (!$('infoModal').hidden) { hideModal('infoModal'); return; }
      if (!$('loginModal').hidden) { hideModal('loginModal'); comm.pending = null; return; }
      if (!$('basisModal').hidden) { hideModal('basisModal'); return; }
      if (state.detail) closeDetail(false);
    });
    bindCommunityEvents();
  }
  function init() {
    syncThemeUi();
    var tBtn = document.getElementById('themeToggle');
    if (tBtn) tBtn.addEventListener('click', toggleTheme);
    bindStatic();
    initPWA();
    var q = parseQuery();
    function ready(cb) {
      function run() { cb(); loadTrNew().then(function () { try { renderTrShortcut(); renderBoard(); } catch (e) {} }); }
      if (marketLoaded(state.country)) { run(); return; }
      renderHeader(); renderChips(); renderLoading();
      ensureMarket(state.country).then(run).catch(function () {
        state.country = ORDER.indexOf('US') >= 0 ? 'US' : ORDER[0];
        if (marketLoaded(state.country)) run();
        else { renderHeader(); renderChips(); renderLoading(); toast(t('err_network')); }
      });
    }
    if (q) {
      /* ?lang= 는 이 페이지에만 적용하고 저장하지 않는다 — 저장은 언어 버튼을 직접 눌렀을 때(setLang)만 */
      if (q.lang) state.lang = q.lang;
      if (q.hant) store.set('stg_hant', q.hant);
      /* ?market= 는 이 페이지에만 적용하고 저장하지 않는다 — 저장은 시장 탭을 직접 눌렀을 때(selectCountry)만 */
      if (q.mk) { state.country = q.mk; state.q = ''; }
      if (q.grade) { state.grade = q.grade; state.open[q.grade] = true; }
      ready(function () {
        renderAll();
        initStats();
        if (q.mk && (q.ticker || q.tickerRaw)) openDetail(q.mk, q.ticker || q.tickerRaw, true);
        else if (q.watch) { if (!state.watchOnly) toggleWatchMode(); }
        else if (q.q) { state.q = q.q; $('search').value = q.q; $('searchClear').classList.add('show'); enterSearch(); }
      });
      return;
    }
    ready(function () {
      renderAll();
      initStats();
      var hp = /stock=(KR|US|JP|HK|TW|IN|CA|AU|EU|ID):([0-9A-Za-z.\-]+)/.exec(location.hash || '');
      if (hp) openDetail(hp[1], hp[2], true);
    });
  }
  init();
})();
