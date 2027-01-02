/* StockTier ETF — light theme front-end (home · detail · track record · scorecard PNG) */
(function () {
  'use strict';
  var G = null;
  function cfg() {
    if (!G) {
      var el = document.getElementById('etf-boot');
      G = el ? JSON.parse(el.textContent) : {};
    }
    return G;
  }
  var LANGS = ['ko', 'en', 'ja', 'zh', 'id'];
  var GRADE_COLOR = { S: '#C99A2E', A: '#159577', B: '#3E6BDE', C: '#C94054' };
  var GRADE_BG = { S: '#FCF3D9', A: '#DBF3EA', B: '#E2EBFF', C: '#FCE4E7' };

  /* ================= theme (shared 'stg_theme' with the main site) ================= */
  var THEME_KEY = 'stg_theme';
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
  function curTheme() { return document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light'; }
  function syncThemeUi() {
    var t0 = curTheme();
    var ico = t0 === 'dark' ? '☀️' : '🌙';
    var lab = t0 === 'dark' ? t('theme_to_light') : t('theme_to_dark');
    var bs = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < bs.length; i++) {
      bs[i].innerHTML = '<span class="tt-ico" aria-hidden="true">' + ico + '</span>';
      bs[i].setAttribute('aria-label', lab); bs[i].setAttribute('title', lab);
    }
    try { var mc = document.querySelector('meta[name="theme-color"]'); if (mc) mc.setAttribute('content', t0 === 'dark' ? '#090A0D' : '#F5F2EB'); } catch (e) {}
  }
  function applyTheme(th, persist) {
    th = th === 'dark' ? 'dark' : 'light';
    document.documentElement.setAttribute('data-theme', th);
    if (persist) { try { localStorage.setItem(THEME_KEY, th); } catch (e) {} }
    syncThemeUi();
    try { document.dispatchEvent(new CustomEvent('stg-theme', { detail: th })); } catch (e) {}
  }
  function toggleTheme() {
    var next = curTheme() === 'dark' ? 'light' : 'dark';
    applyTheme(next, true);
    gtagEvent('theme_toggle', { theme: next });
  }
  function wireTheme() {
    var bs = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < bs.length; i++) {
      if (bs[i]._wt) continue; bs[i]._wt = 1;
      bs[i].addEventListener('click', toggleTheme);
    }
    syncThemeUi();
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

  /* ================= i18n ================= */
  var I18N = {
    ko: {
      nav_board: 'ETF 티어', nav_track: '검증 기록', nav_calc: '계산기·절세', nav_main: '본 사이트 ↗',
      hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
      hero_title: '글로벌 ETF 정량 티어보드',
      hero_lead: '9개국 535개 ETF(US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60)를 자산군별로 같은 v8 TrendFlow 변형 A(95:5) 기준으로 채점해 매일 S·A·B·C 등급으로 정리합니다. 등급은 절대 수익률이 아니라 같은 자산군 안에서의 상대 위치입니다.',
      asof: '기준일 {d} · 갱신 {t}',
      pill_universe: 'US 120 · KR 60', pill_model: 'v8 TrendFlow 변형 A · 95:5', pill_rel: '자산군 내 상대 등급', pill_horizon: '검증 기록 120일 보유 · 레버리지 60일',
      tab_soon: '준비 중', more_markets: '해외 기타 시장', more_word: '해외 기타 시장',
      idx_title: '시장 지수 추세 등급',
      grp_all: '전체 자산군',
      search_ph: '티커·ETF 이름 검색',
      grade_all: '전체',
      sort_score: '점수 높은 순', sort_aum: '순자산 큰 순', sort_change: '등락률 높은 순', sort_name: '티커순',
      sp_aum: '순자산', sp_score: '점수', sp_change: '등락률', x_sort: '정렬',
      bs_bond_relative: '채권형 상대', bs_commodity_risk: '원자재 주의', bs_leverage_risk: '레버리지 주의', bs_leverage_cap: '레버리지 · 최대 B', bs_captured: 'B상한',
      dist_title: '오늘의 등급 분포', dist_note: '자산군 내 상대 등급',
      breadth_note: '시장 폭 메모 — S티어 {s}개 · {n}개 중 {c}개({pct}%)가 C티어입니다. 등급 경계는 자산군별로 고정한 절대 점수 컷오프라, 추세와 거래량이 전반적으로 약한 시장에서는 S 기준을 넘는 ETF가 거의 없고 대부분이 C에 머뭅니다. 규칙대로 계산된 결과이며 데이터 오류가 아닙니다.',
      movers_title: '등급 변동', movers_sub: '전일(T-1) 대비 등급이 바뀐 ETF', movers_empty: '전일 대비 등급이 바뀐 ETF가 없습니다.',
      result_all: '전체 {n}종목', result_shown: '{n}종목 표시', no_result: '검색 결과가 없어요. 티커나 ETF 이름을 확인해 주세요.',
      loading: 'ETF 데이터를 불러오는 중…', load_err: '데이터를 불러오지 못했어요. 새로고침해 주세요.',
      bond_relative: '채권형 내 상대 등급', commodity_risk: '원자재 변동성 · 꼬리손실 주의', leverage_risk: '고위험 레버리지 · 감쇠 주의', leverage_cap: '최대 B등급 상한',
      captured: 'B상한 적용', pts: '점',
      back: 'ETF 티어보드',
      sec_unified: '5대 통합 점수', sec_unified_note: 'TrendFlow 95% + 보조 3축 5%',
      u_trend: '장기 추세 위치', u_trend_sub: '200일선 · 250일 위치 · 50>200',
      u_flow: '거래량·대금 흐름', u_flow_sub: '5/20일 거래량 · 거래대금 추세 · 당일 거래량',
      u_rs: '상대강도 (지수 대비)', u_rs_sub: '지수 대비 10일 {a}%p · 20일 {b}%p', u_rs_self_tag: '기준지수',
      u_mom: '모멘텀 (RSI·추세)', u_mom_sub: 'RSI(14) {rsi}',
      u_val: '가치 (보수율·배당률)', u_val_sub: '보수율 {fee} · 배당률 {dy}',
      sec_points: '핵심 포인트', sec_metrics: '주요 지표', sec_related: '같은 자산군 상위 ETF', sec_basis: '산출 근거',
      m_fee: '보수율', m_div: '배당률', m_aum: '순자산', m_pos250: '250일 범위 위치', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
      m_volratio: '거래량 비율', m_ma200: '200일선', m_close: '현재가', m_change: '등락률', m_band: '레인지 밴드', m_pos: '250일 위치',
      m_above: '위', m_below: '아래', m_of20: '20일 평균 대비',
      rb_title: '참고 구간', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 표시용', rb_exit: '하방 이탈', rb_sup: '지지 참고대', rb_now: '현재가', rb_res: '상단 저항', rb_base: '기준', rb_avg: '평균 {v}',
      rb_info: '하방 이탈·상단 저항 = 종가 ±clip(2×ATR(14)%, 2%, 12%) · 지지 참고대 하단이 이 기준선보다 아래면 하방 이탈은 지지 참고대 하단 × (1 − 같은 폭) · 지지 참고대 = 20일 최저 ~ 볼린저 하단. 레인지 바는 표시용 참고선이며 검증 기록 정산에는 쓰지 않습니다.',
      save_png: '스코어카드 PNG 저장', share_x: 'X에 공유', copy_link: '링크 복사', copied: '링크를 복사했어요', saved_png: '스코어카드를 저장했어요', save_fail: '저장에 실패했어요', share_text: '{name} ({ticker}) · {grade}티어 {score}점 · 보수율 {fee} · 배당률 {dy}',
      save_hint: '스코어카드 PNG(1080×1350)로 저장해 공유할 수 있어요', rb_range: '하방 이탈 — 상단 저항', tier_word: 'TIER', as_of: '기준일', prev_close: '전일', card_prev: '전일', watch: '관심종목', watch_on: '관심종목에 추가했어요', watch_off: '관심종목에서 뺐어요', watch_empty: '아직 저장한 ETF가 없어요 — ETF 카드의 ☆를 누르면 여기에 저장돼요.', watch_no_result: '현재 필터에 맞는 관심종목 ETF가 없어요.', watch_count: '관심종목 · ETF {n}개',
      vol_high: '고변동성 주의', vol_med: '중변동성', vol_low: '저변동성', card_disc: '모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다.',
      movers_short: 'T-1 대비', movers_up: '상향', movers_down: '하향', idx_grade: '지수 추세 등급', search_clear: '검색어 지우기',
      movers_show_all: '전체 {n}개 변동 보기 ▾', movers_show_less: '변동 접기 ▴', seo_index_title: '전체 ETF 색인 보기',
      basis_text: 'v8 TrendFlow 변형 A(95:5): 장기 추세 3지표(200일선 위 · 250일 고저 위치 · 50>200)와 거래량·대금 3지표(5/20일 거래량 비 · 거래대금 추세 · 당일 거래량 비)의 z점수 평균을 100·sigmoid(2.2·z̄)로 점수화하고(200일선 아래 & 250일 위치 30~60%면 −8), 보조 3축(지수 대비 상대강도 · RSI 모멘텀 · 보수율·배당률 가치)을 5% 섞습니다. 등급 경계는 자산군별 Train 분위수로 고정했고, 레버리지·인버스는 최대 B등급입니다.',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: '매일 아침 ETF 티어를 메일로', nl_desc: 'S등급 상향·하향과 자산군별 상위 ETF 요약을 무료로 보내드립니다.', nl_btn: '무료 구독', nl_ph: '이메일 주소', nl_note: 'Buttondown으로 발송하며 언제든 구독을 해지할 수 있습니다.',
      disclaimer: '모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다. ETF 등급은 자산군 내 상대 위치이고 과거 성과가 미래 수익을 보장하지 않습니다. 레버리지·인버스 ETF는 변동성 감쇠로 장기 보유 시 손실이 커질 수 있습니다.',
      foot_data: '데이터: Yahoo Finance 일봉 · Yahoo info (US 보수율·배당률) · Naver 통합 API (KR totalFee·dividendYieldTtm)',
      tr_kicker: 'TRACK RECORD', tr_title: 'ETF 검증 기록', tr_lead: '등급 스냅샷을 매 거래일 기록하고, 일반 ETF는 120거래일·레버리지·인버스는 60거래일 단순 보유(만료 정산)로 검증합니다. 수익률은 배당 재투자 조정 종가 기준입니다.',
      tr_update: '갱신 {t}', tr_since: '시드 {d}부터', tr_rules_title: '트래킹 규칙',
      tr_rule_1: '기록: 매 거래일 종가 기준 전 종목 등급 스냅샷(관찰 시작가 = 해당 종가).',
      tr_rule_2: '정산: 일반 ETF는 관찰 시작 후 120거래일, 레버리지·인버스는 60거래일째 조정 종가로 단순 보유 만료 정산.',
      tr_rule_3: '수익률 = (만기 조정 종가 ÷ 관찰 시작 조정 종가 − 1) × 100 · 승률 = 수익률 > 0 비중.',
      tr_rule_4: '레버리지·인버스는 최대 B등급 상한 · 중첩 관측(매일 스냅샷)이라 통계적 독립성은 없습니다.',
      tr_kpi_total: '누적 관측', tr_kpi_closed: '만기 정산', tr_kpi_open: '진행 중', tr_kpi_avg: '만기 평균 수익률', tr_kpi_win: '만기 승률',
      tr_tab_grades: '등급별 성과', tr_tab_group: '자산군별 성과', tr_tab_open: '진행 중(OPEN)', tr_tab_closed: '만기 완료',
      tr_col_grade: '등급', tr_col_group: '자산군', tr_col_market: '시장', tr_col_n: '관측', tr_col_avg: '평균 수익률', tr_col_win: '승률', tr_col_tail: '하위 10% 평균',
      tr_col_date: '기록일', tr_col_ticker: '티커', tr_col_name: '이름', tr_col_entry: '관찰 시작가', tr_col_due: '만기 기준일', tr_col_exit: '정산가', tr_col_ret: '수익률', tr_col_status: '상태', tr_col_left: '남은 거래일',
      tr_status_open: '진행 중', tr_status_closed: '만기', tr_no_rows: '기록이 없습니다.', tr_show: '{n}건 표시', tr_prev: '이전', tr_next: '다음',
      tr_note: '진행 중 수익률은 최신 종가 기준 평가손익(참고)입니다. 등급표의 관측은 매일 스냅샷이 겹쳐 있어 서로 독립이 아닙니다. 레버리지·인버스는 60거래일 기준만 집계합니다.',
      tr_both: '전체 시장', tr_mkt_us: '미국', tr_mkt_kr: '한국',
      theme_to_light: '라이트 테마로 전환', theme_to_dark: '다크 테마로 전환',
      tr_st_new: '신규', tr_st_win: 'WIN', tr_st_loss: 'LOSS', tr_st_expired: '만료', tr_st_col: '상태',
      tr_short: '오늘 전 시장 지지 참고대 관찰 {n}종목', tr_short_go: '검증 기록 보기', tr_new_badge: '오늘 검증 기록 신규 관찰', delay_badge: '휴장·지연 {n}일', delay_tip: '최근 거래일({d})보다 {n}일 이전 기준일입니다 — 시장 휴장·데이터 지연',
      tr_chart_group: '자산군별', tr_chart_grade: '등급별', tr_chart_market: '시장별',
      tr_mode_settled: '만기 정산 (120일 / 60일)', tr_mode_open: '진행 중 평가',
      tr_search_ph: '티커·ETF 이름 검색', tr_sort_label: '정렬',
      tr_sort_ret_desc: '수익률 높은 순', tr_sort_ret_asc: '수익률 낮은 순', tr_sort_date_desc: '최신순', tr_sort_score_desc: '점수 높은 순', tr_sort_ticker: '티커 알파벳순',
      tr_all: '전체', tr_filter_grade: '등급', tr_filter_market: '시장', tr_reset: '필터 초기화',
      tr_more: '더 보기', tr_count: '{shown} / {total}건 표시', tr_days_left: '{n}일 남음', tr_horizon: '{n}거래일 보유', tr_col_open_avg: '진행 평가', tr_kpi_open_avg: '진행 중 평균 수익률',
      tier_S_title: '가장 강한 추세', tier_A_title: '양호한 상승 추세', tier_B_title: '보통 · 중립 구간', tier_C_title: '약한 추세 구간',
      tier_S_desc: '추세·거래량 상위 · 매수 신호 아님', tier_A_desc: '주요 추세 유지 중',
      tier_B_desc: '방향 탐색 중', tier_C_desc: '주요 이평선 아래',
      tier_S_empty: '오늘은 S등급 ETF가 없습니다. S등급은 자산군별 고정 경계를 넘어야 합니다. 상위 등급에서 ETF를 확인해 보세요.',
      tier_empty: '조건에 맞는 {g}등급 ETF가 없습니다.', cnt_names: '종목',
    },
    en: {
      nav_board: 'ETF Tiers', nav_track: 'Track Record', nav_calc: 'Calculator · Tax', nav_main: 'Main site ↗',
      hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
      hero_title: 'Global ETF Quantitative Tier Board',
      hero_lead: '535 ETFs across nine markets (US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60) scored every day with the same v8 TrendFlow variant A (95:5) engine within each asset class. A tier is a relative position inside its own asset class, not an absolute return forecast.',
      asof: 'As of {d} · updated {t}',
      pill_universe: 'US 120 · KR 60', pill_model: 'v8 TrendFlow variant A · 95:5', pill_rel: 'Asset-class relative', pill_horizon: 'Track record: 120-day hold · leverage 60-day',
      tab_soon: 'soon', more_markets: 'Global markets', more_word: 'Global Markets',
      idx_title: 'Market index trend tiers',
      grp_all: 'All asset classes',
      search_ph: 'Search ticker or ETF name',
      grade_all: 'All',
      sort_score: 'Highest score', sort_aum: 'Largest AUM', sort_change: 'Top gainers', sort_name: 'Ticker',
      sp_aum: 'AUM', sp_score: 'Score', sp_change: 'Change', x_sort: 'Sort',
      bs_bond_relative: 'Bond-relative', bs_commodity_risk: 'Commodity risk', bs_leverage_risk: 'Leverage risk', bs_leverage_cap: 'Leveraged · B cap', bs_captured: 'B cap',
      dist_title: 'Today\'s tier distribution', dist_note: 'asset-class relative',
      breadth_note: 'Market breadth note — {s} S-tier · {c} of {n} ETFs in C ({pct}%). Tier cut-offs are fixed absolute score bands per asset class, so when trend and volume are broadly weak across a market, few ETFs clear the S floor and most sit in C. That is the rule working as designed, not a data error.',
      movers_title: 'Tier movers', movers_sub: 'ETFs whose tier changed vs the previous close (T-1)', movers_empty: 'No tier changes versus the previous close.',
      result_all: 'All {n} ETFs', result_shown: '{n} shown', no_result: 'No results. Check the ticker or ETF name.',
      loading: 'Loading ETF data…', load_err: 'Could not load the data. Please refresh.',
      bond_relative: 'Asset-class relative', commodity_risk: 'Commodity volatility · tail-loss caution', leverage_risk: 'High-risk leverage · decay warning', leverage_cap: 'Capped at tier B',
      captured: 'B cap applied', pts: 'pts',
      back: 'ETF tier board',
      sec_unified: 'Five unified scores', sec_unified_note: 'TrendFlow 95% + 3 auxiliary axes 5%',
      u_trend: 'Long-term trend position', u_trend_sub: '200D MA · 250D range · 50>200',
      u_flow: 'Volume & turnover flow', u_flow_sub: '5d/20d volume · turnover trend · today\'s volume',
      u_rs: 'Relative strength (vs index)', u_rs_sub: 'vs index 10d {a}%p · 20d {b}%p', u_rs_self_tag: 'Benchmark',
      u_mom: 'Momentum (RSI·trend)', u_mom_sub: 'RSI(14) {rsi}',
      u_val: 'Value (fee · dividend)', u_val_sub: 'Expense ratio {fee} · dividend yield {dy}',
      sec_points: 'Key points', sec_metrics: 'Key metrics', sec_related: 'Top ETFs in the same asset class', sec_basis: 'How it is calculated',
      m_fee: 'Expense ratio', m_div: 'Dividend yield', m_aum: 'Net assets', m_pos250: '250D range position', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
      m_volratio: 'Volume ratio', m_ma200: '200D MA', m_close: 'Close', m_change: 'Change', m_band: 'Range band', m_pos: '250D position',
      m_above: 'above', m_below: 'below', m_of20: 'vs 20D average',
      rb_title: 'Reference range', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · visual only', rb_exit: 'Downside ref', rb_sup: 'Support zone', rb_now: 'Now', rb_res: 'Resistance', rb_base: 'Base', rb_avg: 'Avg {v}',
      rb_info: 'Downside ref / resistance = close ± clip(2×ATR(14)%, 2%, 12%); if the support zone\'s lower bound sits below that line, the downside ref = support-zone low × (1 − same band) · support zone = 20-day low to lower Bollinger band. The range bar is a visual reference only and is not used to settle the track record.',
      save_png: 'Save scorecard PNG', share_x: 'Share on X', copy_link: 'Copy link', copied: 'Link copied', saved_png: 'Scorecard saved', save_fail: 'Could not save', share_text: '{name} ({ticker}) · {grade} tier {score} pts · fee {fee} · yield {dy}',
      save_hint: 'Save the scorecard as a 1080×1350 PNG to share it', rb_range: 'Downside ref — Resistance', tier_word: 'TIER', as_of: 'As of', prev_close: 'Prev close', card_prev: 'Prev', watch: 'Watchlist', watch_on: 'Added to watchlist', watch_off: 'Removed from watchlist', watch_empty: 'No saved ETFs yet — tap ☆ on any ETF to save it here.', watch_no_result: 'No saved ETFs match the current filters.', watch_count: 'Watchlist · {n} ETFs', watch_count1: 'Watchlist · {n} ETF',
      vol_high: 'High volatility', vol_med: 'Medium volatility', vol_low: 'Low volatility', card_disc: 'All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice.',
      movers_short: 'vs T-1', movers_up: 'up', movers_down: 'down', idx_grade: 'index trend grade', search_clear: 'Clear search',
      movers_show_all: 'Show all {n} movers ▾', movers_show_less: 'Show fewer ▴', seo_index_title: 'Full ETF index',
      basis_text: 'v8 TrendFlow variant A (95:5): the mean z-score of three long-term trend features (above 200D MA · position in the 250D range · 50>200) and three volume/turnover features (5d/20d volume ratio · turnover trend · today\'s volume ratio) is mapped by 100·sigmoid(2.2·z̄), −8 below the 200D MA in the 30–60% zone, plus 5% auxiliary (relative strength vs index, RSI momentum, fee/dividend value). Tier cut-offs are frozen per asset class from the training period; leveraged and inverse ETFs are capped at tier B.',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'ETF tiers in your inbox every morning', nl_desc: 'Free daily digest of tier upgrades, downgrades and top ETFs by asset class.', nl_btn: 'Subscribe free', nl_ph: 'Email address', nl_note: 'Delivered via Buttondown. Unsubscribe at any time.',
      disclaimer: 'All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice. ETF tiers are relative positions inside an asset class and past results do not guarantee future returns. Leveraged and inverse ETFs can suffer large losses from volatility decay.',
      foot_data: 'Data: Yahoo Finance daily bars · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)',
      tr_kicker: 'TRACK RECORD', tr_title: 'ETF Track Record', tr_lead: 'Tier snapshots are recorded every trading day and settled as a simple hold: 120 trading days for standard ETFs and 60 trading days for leveraged/inverse ETFs. Returns use dividend-reinvested adjusted closes.',
      tr_update: 'Updated {t}', tr_since: 'Seed from {d}', tr_rules_title: 'Tracking rules',
      tr_rule_1: 'Record: every trading day\'s close, a tier snapshot for every ETF (study start = that close).',
      tr_rule_2: 'Settlement: simple hold to the adjusted close 120 trading days after the study start (60 for leveraged/inverse).',
      tr_rule_3: 'Return = (settlement adjusted close ÷ start adjusted close − 1) × 100 · win rate = share of observations with return > 0.',
      tr_rule_4: 'Leveraged/inverse ETFs are capped at tier B · overlapping daily snapshots are not statistically independent.',
      tr_kpi_total: 'Observations', tr_kpi_closed: 'Settled', tr_kpi_open: 'Open', tr_kpi_avg: 'Avg settled return', tr_kpi_win: 'Settled win rate',
      tr_tab_grades: 'By tier', tr_tab_group: 'By asset class', tr_tab_open: 'Open', tr_tab_closed: 'Settled',
      tr_col_grade: 'Tier', tr_col_group: 'Asset class', tr_col_market: 'Market', tr_col_n: 'Obs.', tr_col_avg: 'Avg return', tr_col_win: 'Win rate', tr_col_tail: 'Bottom 10% avg',
      tr_col_date: 'Record date', tr_col_ticker: 'Ticker', tr_col_name: 'Name', tr_col_entry: 'Study start', tr_col_due: 'Due date', tr_col_exit: 'Settled', tr_col_ret: 'Return', tr_col_status: 'Status', tr_col_left: 'Days left',
      tr_status_open: 'Open', tr_status_closed: 'Settled', tr_no_rows: 'No records yet.', tr_show: '{n} shown', tr_prev: 'Prev', tr_next: 'Next',
      tr_note: 'Open returns are mark-to-market against the latest close (reference only). Daily snapshots overlap and are not independent. Leveraged/inverse ETFs are counted on the 60-day rule only.',
      tr_both: 'All markets', tr_mkt_us: 'US', tr_mkt_kr: 'KR',
      theme_to_light: 'Switch to light theme', theme_to_dark: 'Switch to dark theme',
      tr_st_new: 'New', tr_st_win: 'WIN', tr_st_loss: 'LOSS', tr_st_expired: 'Expired', tr_st_col: 'Status',
      tr_short: "Today's Support Zone entries · all markets: {n}", tr_short_go: 'View Track Record', tr_new_badge: "New in today's track record", delay_badge: 'Holiday · {n}d behind', delay_tip: 'As of an earlier close than the latest session ({d}) — market holiday or delayed data',
      tr_chart_group: 'By asset class', tr_chart_grade: 'By tier', tr_chart_market: 'By market',
      tr_mode_settled: 'Settled (120D / 60D)', tr_mode_open: 'Open (mark-to-market)',
      tr_search_ph: 'Search ticker or ETF name', tr_sort_label: 'Sort',
      tr_sort_ret_desc: 'Return: high to low', tr_sort_ret_asc: 'Return: low to high', tr_sort_date_desc: 'Newest first', tr_sort_score_desc: 'Score: high to low', tr_sort_ticker: 'Ticker A–Z',
      tr_all: 'All', tr_filter_grade: 'Tier', tr_filter_market: 'Market', tr_reset: 'Reset filters',
      tr_more: 'Show more', tr_count: '{shown} of {total} shown', tr_days_left: '{n} days left', tr_horizon: '{n}D hold', tr_col_open_avg: 'Open avg', tr_kpi_open_avg: 'Open avg return',
      tier_S_title: 'Strongest trend', tier_A_title: 'Solid uptrend', tier_B_title: 'Neutral / mixed', tier_C_title: 'Weak trend',
      tier_S_desc: 'Trend & volume leaders · not a buy signal', tier_A_desc: 'Holding key trend lines',
      tier_B_desc: 'Sideways or shifting', tier_C_desc: 'Below key averages',
      tier_S_empty: 'No S-tier ETFs today. S requires crossing this asset class\'s fixed threshold. Check the top tiers below.',
      tier_empty: 'No {g}-tier ETFs match the filter.', cnt_names: 'ETFs',
    }
  };
  I18N.ja = {
    nav_board: 'ETFティア', nav_track: '実績', nav_calc: '計算機・節税', nav_main: '本サイト ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: 'グローバルETF定量ティアボード',
    hero_lead: '9か国535本のETF（米国120・韓国60・豪州50・カナダ50・香港30・欧州60・インド45・日本60・台湾60）を資産クラスごとに同じ v8 TrendFlow 変形A(95:5) で採点し、毎日 S・A・B・C に整理します。ティアは絶対リターンではなく同じ資産クラス内の相対位置です。',
    asof: '基準日 {d} · 更新 {t}',
    pill_universe: 'US 120 · KR 60', pill_model: 'v8 TrendFlow 変形A · 95:5', pill_rel: '資産クラス内相対評価', pill_horizon: '実績 120日保有 · レバレッジ60日',
    tab_soon: '準備中', more_markets: '海外のその他市場', more_word: '海外のその他市場',
    idx_title: '市場指数のトレンド評価',
    grp_all: '全資産クラス',
    search_ph: 'ティッカー・ETF名で検索',
    grade_all: 'すべて',
    sort_score: 'スコア順', sort_aum: '純資産順', sort_change: '上昇率順', sort_name: 'ティッカー順',
    sp_aum: '純資産', sp_score: 'スコア', sp_change: '騰落率', x_sort: '並び替え',
    bs_bond_relative: '債券内相対', bs_commodity_risk: 'コモディティ注意', bs_leverage_risk: 'レバレッジ注意', bs_leverage_cap: 'レバレッジ · 上限B', bs_captured: 'B上限',
    dist_title: '本日のティア分布', dist_note: '資産クラス内相対評価',
    breadth_note: '市場の広がりメモ — S ティア {s} 本 · {n} 本中 {c} 本（{pct}%）が C ティアです。境界は資産クラスごとの固定スコア基準のため、トレンドと出来高が全体に弱い市場では S の基準を超える ETF が少なく、多くが C に留まります。ルール通りの結果で、データ異常ではありません。',
    movers_title: 'ティア変動', movers_sub: '前日(T-1)終値からティアが変わったETF', movers_empty: '前日比でティアが変わったETFはありません。',
    result_all: '全{n}銘柄', result_shown: '{n}銘柄表示', no_result: '検索結果がありません。ティッカーやETF名を確認してください。',
    loading: 'ETFデータを読み込み中…', load_err: 'データを読み込めませんでした。再読み込みしてください。',
    bond_relative: '債券内の相対評価', commodity_risk: 'コモディティ変動性・テールリスク注意', leverage_risk: '高リスク・レバレッジ減価注意', leverage_cap: '上限B評価',
    captured: 'B上限適用', pts: '点',
    back: 'ETFティアボード',
    sec_unified: '5大統合スコア', sec_unified_note: 'TrendFlow 95% + 補助3軸 5%',
    u_trend: '長期トレンド位置', u_trend_sub: '200日線 · 250日位置 · 50>200',
    u_flow: '出来高・売買代金の流れ', u_flow_sub: '5/20日出来高 · 売買代金トレンド · 当日出来高',
    u_rs: '相対強度（指数比）', u_rs_sub: '指数比 10日 {a}%p · 20日 {b}%p', u_rs_self_tag: '基準指数',
    u_mom: 'モメンタム（RSI・トレンド）', u_mom_sub: 'RSI(14) {rsi}',
    u_val: 'バリュー（信託報酬・配当）', u_val_sub: '信託報酬 {fee} · 配当利回り {dy}',
    sec_points: '主なポイント', sec_metrics: '主要指標', sec_related: '同じ資産クラスの上位ETF', sec_basis: '算出根拠',
    m_fee: '信託報酬', m_div: '配当利回り', m_aum: '純資産', m_pos250: '250日レンジ内位置', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: '出来高比率', m_ma200: '200日線', m_close: '現在値', m_change: '前日比', m_band: 'レンジ幅', m_pos: '250日位置',
    m_above: '上', m_below: '下', m_of20: '20日平均比',
    rb_title: '参考レンジ', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 表示用', rb_exit: '下値参考', rb_sup: 'サポート参考帯', rb_now: '現在値', rb_res: '上値抵抗', rb_base: '基準', rb_avg: '平均 {v}',
    rb_info: '下値参考・上値抵抗 = 終値 ±clip(2×ATR(14)%, 2%, 12%) · サポート参考帯の下限がその線より下にある場合、下値参考はサポート参考帯の下限 × (1 − 同じ幅) · サポート参考帯 = 20日安値〜ボリンジャー下限。レンジバーは表示用の参考線で、実績の精算には使いません。',
    save_png: 'スコアカードPNG保存', share_x: 'Xでシェア', copy_link: 'リンクをコピー', copied: 'リンクをコピーしました', saved_png: 'スコアカードを保存しました', save_fail: '保存に失敗しました', share_text: '{name} ({ticker}) · {grade}ティア {score}点 · 信託報酬 {fee} · 配当 {dy}',
    save_hint: 'スコアカードPNG（1080×1350）で保存して共有できます', rb_range: '下値参考 — 上値抵抗', tier_word: 'TIER', as_of: '基準日', prev_close: '前日終値', card_prev: '前日', watch: 'ウォッチ', watch_on: 'ウォッチリストに追加しました', watch_off: 'ウォッチリストから外しました', watch_empty: '保存したETFはまだありません — ETFカードの☆を押すとここに保存されます。', watch_no_result: '現在のフィルターに合うウォッチリストのETFはありません。', watch_count: 'ウォッチリスト · {n}本',
    vol_high: '高ボラティリティ注意', vol_med: '中ボラティリティ', vol_low: '低ボラティリティ', card_disc: 'すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。',
    movers_short: 'T-1比', movers_up: '上昇', movers_down: '降格', idx_grade: '指数トレンド評価', search_clear: '検索語をクリア',
    movers_show_all: '全{n}件の変動を見る ▾', movers_show_less: '変動を閉じる ▴', seo_index_title: '全ETFインデックスを見る',
    basis_text: 'v8 TrendFlow 変形A(95:5)：長期トレンド3指標（200日線上・250日高安位置・50>200）と出来高・売買代金3指標（5/20日出来高比・売買代金トレンド・当日出来高比）のzスコア平均を 100·sigmoid(2.2·z̄) で採点し（200日線下かつ250日位置30〜60%は−8）、補助3軸（指数比相対強度・RSIモメンタム・信託報酬・配当のバリュー）を5%混ぜます。ティア境界は資産クラス別の訓練分位で固定、レバレッジ・インバースは上限Bです。',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: '毎朝、ETFティアをメールで', nl_desc: 'Sティアの昇格・降格と資産クラス別トップETFを無料でお届けします。', nl_btn: '無料購読', nl_ph: 'メールアドレス', nl_note: 'Buttondownで配信します。いつでも解除できます。',
    disclaimer: 'すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。ETFティアは資産クラス内の相対位置であり、過去の成果は将来の利益を保証しません。レバレッジ・インバースETFは変動性減価により長期保有で損失が拡大することがあります。',
    foot_data: 'データ: Yahoo Finance 日足 · Yahoo info (US netExpenseRatio・dividendYield) · Naver統合API (KR totalFee・dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'ETF実績', tr_lead: '毎取引日にティアのスナップショットを記録し、一般ETFは120取引日・レバレッジ/インバースは60取引日の単純保有（満了精算）で検証します。リターンは配当再投資の調整終値基準です。',
    tr_update: '更新 {t}', tr_since: 'シード {d}から', tr_rules_title: 'トラッキングルール',
    tr_rule_1: '記録：毎取引日の終値で全銘柄のティアをスナップショット（観察開始＝その終値）。',
    tr_rule_2: '精算：一般ETFは観察開始から120取引日後、レバレッジ・インバースは60取引日後の調整終値で単純保有として満了精算。',
    tr_rule_3: 'リターン =（満了調整終値 ÷ 観察開始調整終値 − 1）× 100 · 勝率 = リターン > 0 の割合。',
    tr_rule_4: 'レバレッジ・インバースは上限B · 毎日のスナップショットは重複しており統計的に独立ではありません。',
    tr_kpi_total: '累積観測', tr_kpi_closed: '満了精算', tr_kpi_open: '進行中', tr_kpi_avg: '満了平均リターン', tr_kpi_win: '満了勝率',
    tr_tab_grades: 'ティア別成果', tr_tab_group: '資産クラス別成果', tr_tab_open: '進行中(OPEN)', tr_tab_closed: '満了完了',
    tr_col_grade: 'ティア', tr_col_group: '資産クラス', tr_col_market: '市場', tr_col_n: '観測', tr_col_avg: '平均リターン', tr_col_win: '勝率', tr_col_tail: '下位10%平均',
    tr_col_date: '記録日', tr_col_ticker: 'ティッカー', tr_col_name: '名称', tr_col_entry: '観察開始', tr_col_due: '満了基準日', tr_col_exit: '決済価格', tr_col_ret: 'リターン', tr_col_status: '状態', tr_col_left: '残り取引日',
    tr_status_open: '進行中', tr_status_closed: '満了', tr_no_rows: '記録がありません。', tr_show: '{n}件表示', tr_prev: '前へ', tr_next: '次へ',
    tr_note: '進行中のリターンは最新終値基準の評価損益（参考）です。ティア表の観測は毎日のスナップショットが重複しており独立ではありません。レバレッジ・インバースは60取引日基準のみ集計します。',
    tr_both: '全市場', tr_mkt_us: '米国', tr_mkt_kr: '韓国',
    theme_to_light: 'ライトテーマに切替', theme_to_dark: 'ダークテーマに切替',
    tr_st_new: '新規', tr_st_win: 'WIN', tr_st_loss: 'LOSS', tr_st_expired: '満了', tr_st_col: '状態',
    tr_short: '本日 全市場サポートゾーン新規 {n}銘柄', tr_short_go: '実績を見る', tr_new_badge: '本日の実績に新規登場', delay_badge: '休場・遅延 {n}日', delay_tip: '直近の取引日（{d}）より {n}日古い基準日です — 休場・データ遅延',
    tr_chart_group: '資産クラス別', tr_chart_grade: 'ティア別', tr_chart_market: '市場別',
    tr_mode_settled: '満了精算（120日/60日）', tr_mode_open: '進行中（評価損益）',
    tr_search_ph: 'ティッカー・ETF名を検索', tr_sort_label: '並び替え',
    tr_sort_ret_desc: 'リターン高い順', tr_sort_ret_asc: 'リターン低い順', tr_sort_date_desc: '新しい順', tr_sort_score_desc: 'スコア高い順', tr_sort_ticker: 'ティッカー順',
    tr_all: 'すべて', tr_filter_grade: 'ティア', tr_filter_market: '市場', tr_reset: 'フィルターをリセット',
    tr_more: 'もっと見る', tr_count: '{shown} / {total}件を表示', tr_days_left: '残り{n}日', tr_horizon: '{n}取引日保有', tr_col_open_avg: '進行評価', tr_kpi_open_avg: '進行中平均リターン',
    tier_S_title: '最も強いトレンド', tier_A_title: '堅調な上昇トレンド', tier_B_title: '中立・もみ合い', tier_C_title: '弱いトレンド',
    tier_S_desc: 'トレンド・出来高上位 · 買いサインではない', tier_A_desc: '主要トレンドラインを維持中',
    tier_B_desc: '横ばい・方向転換中', tier_C_desc: '主要移動平均線の下',
    tier_S_empty: '本日はS評価のETFがありません。S評価は資産クラス別の固定境界以上である必要があります。',
    tier_empty: '条件に合う{g}評価のETFがありません。', cnt_names: '銘柄',
  };
  I18N.zh = {
    nav_board: 'ETF分级', nav_track: '战绩', nav_calc: '计算器·节税', nav_main: '主站 ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: '全球ETF量化分级看板',
    hero_lead: '对九国535只ETF（美国120、韩国60、澳大利亚50、加拿大50、香港30、欧洲60、印度45、日本60、台湾60），在每个资产类别内用同一套 v8 TrendFlow 变体A(95:5) 每日打分，给出 S·A·B·C 分级。分级是同一资产类别内的相对位置，不是绝对收益预测。',
    asof: '基准日 {d} · 更新 {t}',
    pill_universe: 'US 120 · KR 60', pill_model: 'v8 TrendFlow 变体A · 95:5', pill_rel: '资产类别内相对评级', pill_horizon: '战绩 120日持有 · 杠杆60日',
    tab_soon: '即将上线', more_markets: '海外其他市场', more_word: '海外其他市场',
    idx_title: '市场指数趋势评级',
    grp_all: '全部资产类别',
    search_ph: '搜索代码或ETF名称',
    grade_all: '全部',
    sort_score: '按分数', sort_aum: '按规模', sort_change: '按涨幅', sort_name: '按代码',
    sp_aum: '净资产', sp_score: '分数', sp_change: '涨跌幅', x_sort: '排序',
    bs_bond_relative: '债券内相对', bs_commodity_risk: '商品注意', bs_leverage_risk: '杠杆注意', bs_leverage_cap: '杠杆 · 最高B', bs_captured: 'B上限',
    dist_title: '今日分级分布', dist_note: '资产类别内相对评级',
    breadth_note: '市场广度提示 — S 级 {s} 只 · {n} 只中有 {c} 只（{pct}%）为 C 级。分级门槛是按资产类别固定的绝对分数，因此当某市场趋势与成交量普遍偏弱时，很少有 ETF 达到 S 门槛，多数落在 C 级。这是规则正常计算的结果，并非数据错误。',
    movers_title: '分级变动', movers_sub: '较前一交易日(T-1)分级发生变化的ETF', movers_empty: '前一日没有分级变化的ETF。',
    result_all: '全部 {n}只', result_shown: '显示 {n}只', no_result: '没有搜索结果，请检查代码或ETF名称。',
    loading: '正在加载ETF数据…', load_err: '数据加载失败，请刷新重试。',
    bond_relative: '债券内相对评级', commodity_risk: '商品波动·尾部损失注意', leverage_risk: '高风险杠杆·损耗注意', leverage_cap: '最高B级上限',
    captured: '应用B上限', pts: '分',
    back: 'ETF分级看板',
    sec_unified: '五大综合评分', sec_unified_note: 'TrendFlow 95% + 辅助3轴 5%',
    u_trend: '长期趋势位置', u_trend_sub: '200日线 · 250日区间位置 · 50>200',
    u_flow: '成交量·成交额流向', u_flow_sub: '5/20日成交量 · 成交额趋势 · 当日成交量',
    u_rs: '相对强度（对比指数）', u_rs_sub: '对比指数 10日 {a}%p · 20日 {b}%p', u_rs_self_tag: '基准指数',
    u_mom: '动量（RSI·趋势）', u_mom_sub: 'RSI(14) {rsi}',
    u_val: '估值（费率·股息率）', u_val_sub: '费率 {fee} · 股息率 {dy}',
    sec_points: '核心要点', sec_metrics: '主要指标', sec_related: '同资产类别领先ETF', sec_basis: '计算依据',
    m_fee: '费率', m_div: '股息率', m_aum: '净资产', m_pos250: '250日区间位置', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: '成交量比', m_ma200: '200日线', m_close: '现价', m_change: '涨跌幅', m_band: '区间幅度', m_pos: '250日位置',
    m_above: '上方', m_below: '下方', m_of20: '相对20日均量',
    rb_title: '参考区间', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 仅作参考', rb_exit: '下行参考', rb_sup: '支撑参考区', rb_now: '现价', rb_res: '上方阻力', rb_base: '基准', rb_avg: '均值 {v}',
    rb_info: '下行参考·上方阻力 = 收盘价 ±clip(2×ATR(14)%, 2%, 12%) · 若支撑参考区下沿位于该线下方，下行参考 = 支撑参考区下沿 × (1 − 相同幅度) · 支撑参考区 = 20日最低价至布林带下轨。区间条仅为展示参考，不用于战绩结算。',
    save_png: '保存记分卡PNG', share_x: '分享到X', copy_link: '复制链接', copied: '已复制链接', saved_png: '记分卡已保存', save_fail: '保存失败', share_text: '{name} ({ticker}) · {grade}级 {score}分 · 费率 {fee} · 股息 {dy}',
    save_hint: '可保存为1080×1350记分卡PNG后分享', rb_range: '下行参考 — 上方阻力', tier_word: 'TIER', as_of: '基准日', prev_close: '前收盘', card_prev: '前日', watch: '自选', watch_on: '已加入自选', watch_off: '已移出自选', watch_empty: '还没有保存的ETF — 点击任意ETF卡片上的 ☆ 即可保存到这里。', watch_no_result: '当前筛选条件下没有已保存的ETF。', watch_count: '自选 · {n} 只ETF',
    vol_high: '高波动警戒', vol_med: '中等波动', vol_low: '低波动', card_disc: '本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。',
    movers_short: '较T-1', movers_up: '上调', movers_down: '下调', idx_grade: '指数趋势分级', search_clear: '清除搜索',
    movers_show_all: '查看全部 {n} 个变动 ▾', movers_show_less: '收起变动 ▴', seo_index_title: '查看全部 ETF 索引',
    basis_text: 'v8 TrendFlow 变体A(95:5)：三大长期趋势指标（200日线上方·250日高低位置·50>200）与三大成交量·成交额指标（5/20日量比·成交额趋势·当日量比）的z分均值经 100·sigmoid(2.2·z̄) 映射（200日线下方且250日位置30~60%扣−8），再混入5%辅助三轴（相对指数强度·RSI动量·费率与股息估值）。分级边界按资产类别训练期分位数固定，杠杆与反向ETF最高B级。',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: '每天早上把ETF分级发到邮箱', nl_desc: '免费发送S级升降级与各资产类别领先ETF摘要。', nl_btn: '免费订阅', nl_ph: '邮箱地址', nl_note: '通过Buttondown发送，可随时退订。',
    disclaimer: '本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。ETF分级是资产类别内的相对位置，过往表现不代表未来收益。杠杆及反向ETF可能因波动损耗在长期持有时扩大损失。',
    foot_data: '数据: Yahoo Finance 日线 · Yahoo info (US netExpenseRatio·dividendYield) · Naver 综合API (KR totalFee·dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'ETF战绩', tr_lead: '每个交易日记录分级快照，普通ETF按120个交易日、杠杆/反向按60个交易日简单持有（到期结算）检验。收益按股息再投资调整收盘价计算。',
    tr_update: '更新 {t}', tr_since: '种子自 {d}', tr_rules_title: '追踪规则',
    tr_rule_1: '记录：每个交易日收盘，全部ETF的分级快照（观察起点价=该收盘价）。',
    tr_rule_2: '结算：普通ETF为观察起点后第120个交易日、杠杆/反向为第60个交易日的调整收盘价，简单持有到期结算。',
    tr_rule_3: '收益 =（到期调整收盘价 ÷ 观察起点调整收盘价 − 1）× 100 · 胜率 = 收益 > 0 的占比。',
    tr_rule_4: '杠杆·反向最高B级 · 每日快照相互重叠，不具统计独立性。',
    tr_kpi_total: '累计观测', tr_kpi_closed: '到期结算', tr_kpi_open: '进行中', tr_kpi_avg: '到期平均收益', tr_kpi_win: '到期胜率',
    tr_tab_grades: '按分级', tr_tab_group: '按资产类别', tr_tab_open: '进行中(OPEN)', tr_tab_closed: '到期完成',
    tr_col_grade: '分级', tr_col_group: '资产类别', tr_col_market: '市场', tr_col_n: '观测', tr_col_avg: '平均收益', tr_col_win: '胜率', tr_col_tail: '后10%均值',
    tr_col_date: '记录日', tr_col_ticker: '代码', tr_col_name: '名称', tr_col_entry: '观察起点价', tr_col_due: '到期基准日', tr_col_exit: '结算价', tr_col_ret: '收益', tr_col_status: '状态', tr_col_left: '剩余交易日',
    tr_status_open: '进行中', tr_status_closed: '到期', tr_no_rows: '暂无记录。', tr_show: '显示 {n}条', tr_prev: '上一页', tr_next: '下一页',
    tr_note: '进行中收益为按最新收盘价计算的浮动盈亏（参考）。分级表观测为每日重叠快照，不独立。杠杆·反向仅按60交易日口径统计。',
    tr_both: '全部市场', tr_mkt_us: '美国', tr_mkt_kr: '韩国',
    theme_to_light: '切换到浅色主题', theme_to_dark: '切换到深色主题',
    tr_st_new: '新入', tr_st_win: 'WIN', tr_st_loss: 'LOSS', tr_st_expired: '到期', tr_st_col: '状态',
    tr_short: '今日全市场支撑区新进 {n}只', tr_short_go: '查看战绩', tr_new_badge: '今日战绩新进', delay_badge: '休市 · 延迟 {n} 天', delay_tip: '基准日比最近交易日（{d}）早 {n} 天 — 市场休市或数据延迟',
    tr_chart_group: '按资产类别', tr_chart_grade: '按分级', tr_chart_market: '按市场',
    tr_mode_settled: '到期结算（120日/60日）', tr_mode_open: '进行中（浮动盈亏）',
    tr_search_ph: '搜索代码或ETF名称', tr_sort_label: '排序',
    tr_sort_ret_desc: '收益高到低', tr_sort_ret_asc: '收益低到高', tr_sort_date_desc: '最新优先', tr_sort_score_desc: '分数高到低', tr_sort_ticker: '代码A–Z',
    tr_all: '全部', tr_filter_grade: '分级', tr_filter_market: '市场', tr_reset: '重置筛选',
    tr_more: '查看更多', tr_count: '显示 {shown} / {total} 条', tr_days_left: '剩余{n}天', tr_horizon: '持有{n}个交易日', tr_col_open_avg: '进行中估值', tr_kpi_open_avg: '进行中平均收益',
    tier_S_title: '最强上升趋势', tier_A_title: '稳健上升趋势', tier_B_title: '中性 / 方向未明', tier_C_title: '弱势趋势',
    tier_S_desc: '趋势与成交量领先 · 非买入信号', tier_A_desc: '守住关键趋势线',
    tier_B_desc: '横盘或转向中', tier_C_desc: '位于主要均线下方',
    tier_S_empty: '今日没有S级ETF。S级需要达到该资产类别的固定门槛。',
    tier_empty: '没有符合筛选条件的{g}级ETF。', cnt_names: '只',
  };
  I18N.id = {
    nav_board: 'Tier ETF', nav_track: 'Rekam Jejak', nav_calc: 'Kalkulator · Pajak', nav_main: 'Situs utama ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: 'Papan Tier ETF Global Kuantitatif',
    hero_lead: '535 ETF di sembilan pasar (AS 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60) dinilai setiap hari dengan mesin v8 TrendFlow varian A (95:5) yang sama di dalam setiap kelas aset. Tier adalah posisi relatif di kelas asetnya, bukan ramalan return absolut.',
    asof: 'Per {d} · diperbarui {t}',
    pill_universe: 'US 120 · KR 60', pill_model: 'v8 TrendFlow varian A · 95:5', pill_rel: 'Relatif kelas aset', pill_horizon: 'Rekam jejak 120 hari · leverage 60 hari',
    tab_soon: 'segera', more_markets: 'Pasar global', more_word: 'Pasar Global',
    idx_title: 'Tier tren indeks pasar',
    grp_all: 'Semua kelas aset',
    search_ph: 'Cari ticker atau nama ETF',
    grade_all: 'Semua',
    sort_score: 'Skor tertinggi', sort_aum: 'AUM terbesar', sort_change: 'Kenaikan teratas', sort_name: 'Ticker',
    sp_aum: 'AUM', sp_score: 'Skor', sp_change: 'Ubah %', x_sort: 'Urutkan',
    bs_bond_relative: 'Relatif obligasi', bs_commodity_risk: 'Risiko komoditas', bs_leverage_risk: 'Risiko leverage', bs_leverage_cap: 'Leverage · maks B', bs_captured: 'Batas B',
    dist_title: 'Distribusi tier hari ini', dist_note: 'relatif kelas aset',
    breadth_note: 'Catatan keluasan pasar — {s} tier S · {c} dari {n} ETF berada di C ({pct}%). Ambang tier adalah batas skor absolut tetap per kelas aset, sehingga saat tren dan volume lemah secara luas di suatu pasar, sedikit ETF yang melewati batas S dan sebagian besar berada di C. Ini aturan yang bekerja sesuai rancangan, bukan kesalahan data.',
    movers_title: 'Perubahan tier', movers_sub: 'ETF yang tiernya berubah dari penutupan sebelumnya (T-1)', movers_empty: 'Tidak ada perubahan tier dibanding penutupan sebelumnya.',
    result_all: 'Semua {n} ETF', result_shown: '{n} ditampilkan', no_result: 'Tidak ada hasil. Periksa ticker atau nama ETF.',
    loading: 'Memuat data ETF…', load_err: 'Gagal memuat data. Muat ulang halaman.',
    bond_relative: 'Peringkat relatif kelas aset', commodity_risk: 'Komoditas volatil · kerugian ekstrem', leverage_risk: 'Leverage risiko tinggi · perhatian peluruhan', leverage_cap: 'Batas tier B',
    captured: 'Batas B', pts: 'poin',
    back: 'Papan tier ETF',
    sec_unified: 'Lima skor terpadu', sec_unified_note: 'TrendFlow 95% + 3 sumbu tambahan 5%',
    u_trend: 'Posisi tren jangka panjang', u_trend_sub: 'MA 200 hari · rentang 250 hari · 50>200',
    u_flow: 'Arus volume & nilai transaksi', u_flow_sub: 'Volume 5/20 hari · tren nilai · volume hari ini',
    u_rs: 'Kekuatan relatif (vs indeks)', u_rs_sub: 'vs indeks 10h {a}%p · 20h {b}%p', u_rs_self_tag: 'Benchmark',
    u_mom: 'Momentum (RSI·tren)', u_mom_sub: 'RSI(14) {rsi}',
    u_val: 'Valuasi (rasio biaya·dividen)', u_val_sub: 'Rasio biaya {fee} · imbal hasil {dy}',
    sec_points: 'Poin utama', sec_metrics: 'Metrik utama', sec_related: 'ETF teratas di kelas aset sama', sec_basis: 'Dasar perhitungan',
    m_fee: 'Rasio biaya', m_div: 'Imbal hasil dividen', m_aum: 'Aset bersih', m_pos250: 'Posisi rentang 250 hari', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: 'Rasio volume', m_ma200: 'MA 200 hari', m_close: 'Penutupan', m_change: 'Perubahan', m_band: 'Pita rentang', m_pos: 'Posisi 250 hari',
    m_above: 'di atas', m_below: 'di bawah', m_of20: 'vs rata-rata 20 hari',
    rb_title: 'Rentang referensi', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · visual saja', rb_exit: 'Referensi bawah', rb_sup: 'Zona support', rb_now: 'Harga', rb_res: 'Resistance', rb_base: 'Dasar', rb_avg: 'Rata-rata {v}',
    rb_info: 'Referensi bawah / resistance = penutupan ± clip(2×ATR(14)%, 2%, 12%) · jika batas bawah zona support berada di bawah garis tersebut, referensi bawah = batas bawah zona support × (1 − rentang yang sama) · zona support = terendah 20 hari hingga lower Bollinger. Bilah rentang hanya referensi visual dan tidak dipakai untuk penyelesaian rekam jejak.',
    save_png: 'Simpan PNG kartu skor', share_x: 'Bagikan di X', copy_link: 'Salin tautan', copied: 'Tautan disalin', saved_png: 'Kartu skor disimpan', save_fail: 'Gagal menyimpan', share_text: '{name} ({ticker}) · tier {grade} {score} poin · biaya {fee} · dividen {dy}',
    save_hint: 'Simpan kartu skor PNG (1080×1350) untuk dibagikan', rb_range: 'Referensi bawah — Resistance', tier_word: 'TIER', as_of: 'Per', prev_close: 'Penutupan sblm', card_prev: 'Sblm', watch: 'Daftar pantau', watch_on: 'Ditambahkan ke daftar pantau', watch_off: 'Dihapus dari daftar pantau', watch_empty: 'Belum ada ETF tersimpan — ketuk ☆ pada kartu ETF untuk menyimpannya di sini.', watch_no_result: 'Tidak ada ETF tersimpan yang cocok dengan filter saat ini.', watch_count: 'Daftar pantau · {n} ETF',
    vol_high: 'Volatilitas tinggi', vol_med: 'Volatilitas sedang', vol_low: 'Volatilitas rendah', card_disc: 'Semua skor, tier, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi.',
    movers_short: 'vs T-1', movers_up: 'naik', movers_down: 'turun', idx_grade: 'tier tren indeks', search_clear: 'Hapus pencarian',
    movers_show_all: 'Lihat semua {n} perubahan ▾', movers_show_less: 'Tutup perubahan ▴', seo_index_title: 'Lihat indeks ETF lengkap',
    basis_text: 'v8 TrendFlow varian A (95:5): rata-rata z dari tiga fitur tren jangka panjang (di atas MA 200 · posisi rentang 250 hari · 50>200) dan tiga fitur volume/nilai (rasio volume 5/20 hari · tren nilai transaksi · rasio volume hari ini) dipetakan dengan 100·sigmoid(2.2·z̄), −8 saat di bawah MA 200 di zona 30–60%, ditambah 5% tambahan (kekuatan relatif, momentum RSI, valuasi biaya/dividen). Batas tier dibekukan per kelas aset dari periode latih; ETF leverage & inverse dibatasi tier B.',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'Tier ETF di email setiap pagi', nl_desc: 'Ringkasan gratis kenaikan/penurunan tier dan ETF teratas per kelas aset.', nl_btn: 'Langganan gratis', nl_ph: 'Alamat email', nl_note: 'Dikirim via Buttondown. Berhenti berlangganan kapan saja.',
    disclaimer: 'Semua skor, tier, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi. Tier ETF adalah posisi relatif dalam kelas aset dan kinerja masa lalu tidak menjamin hasil di masa depan. ETF leverage dan inverse dapat merugi besar akibat peluruhan volatilitas.',
    foot_data: 'Data: Yahoo Finance harian · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'Rekam Jejak ETF', tr_lead: 'Snapshot tier dicatat setiap hari bursa dan diselesaikan sebagai hold sederhana: 120 hari bursa untuk ETF biasa dan 60 hari bursa untuk leverage/inverse. Return memakai penutupan disesuaikan (dividen diinvestasikan ulang).',
    tr_update: 'Diperbarui {t}', tr_since: 'Seed sejak {d}', tr_rules_title: 'Aturan pelacakan',
    tr_rule_1: 'Catatan: setiap penutupan hari bursa, snapshot tier semua ETF (mulai observasi = penutupan itu).',
    tr_rule_2: 'Penyelesaian: hold sederhana ke penutupan disesuaikan 120 hari bursa setelah mulai observasi (60 untuk leverage/inverse).',
    tr_rule_3: 'Return = (penutupan disesuaikan akhir ÷ penutupan disesuaikan awal − 1) × 100 · win rate = porsi return > 0.',
    tr_rule_4: 'ETF leverage/inverse dibatasi tier B · snapshot harian saling tumpang tindih, tidak independen secara statistik.',
    tr_kpi_total: 'Observasi', tr_kpi_closed: 'Selesai', tr_kpi_open: 'Terbuka', tr_kpi_avg: 'Rata-rata return selesai', tr_kpi_win: 'Win rate selesai',
    tr_tab_grades: 'Per tier', tr_tab_group: 'Per kelas aset', tr_tab_open: 'Terbuka (OPEN)', tr_tab_closed: 'Selesai',
    tr_col_grade: 'Tier', tr_col_group: 'Kelas aset', tr_col_market: 'Pasar', tr_col_n: 'Obs.', tr_col_avg: 'Rata-rata return', tr_col_win: 'Win rate', tr_col_tail: 'Rata-rata 10% bawah',
    tr_col_date: 'Tanggal catatan', tr_col_ticker: 'Ticker', tr_col_name: 'Nama', tr_col_entry: 'Mulai observasi', tr_col_due: 'Jatuh tempo', tr_col_exit: 'Selesai', tr_col_ret: 'Return', tr_col_status: 'Status', tr_col_left: 'Sisa hari',
    tr_status_open: 'Terbuka', tr_status_closed: 'Selesai', tr_no_rows: 'Belum ada catatan.', tr_show: '{n} ditampilkan', tr_prev: 'Sebelumnya', tr_next: 'Berikutnya',
    tr_note: 'Return terbuka adalah mark-to-market terhadap penutupan terbaru (referensi). Snapshot harian saling tumpang tindih. ETF leverage/inverse dihitung hanya dengan aturan 60 hari.',
    tr_both: 'Semua pasar', tr_mkt_us: 'AS', tr_mkt_kr: 'Korea',
    theme_to_light: 'Ganti ke tema terang', theme_to_dark: 'Ganti ke tema gelap',
    tr_st_new: 'Baru', tr_st_win: 'WIN', tr_st_loss: 'LOSS', tr_st_expired: 'Kedaluwarsa', tr_st_col: 'Status',
    tr_short: 'Observasi Zona Support hari ini · semua pasar: {n}', tr_short_go: 'Lihat Rekam Jejak', tr_new_badge: 'Baru di track record hari ini', delay_badge: 'Libur · tertunda {n} hari', delay_tip: 'Tanggal dasar {n} hari lebih lama dari sesi terbaru ({d}) — libur pasar atau data tertunda',
    tr_chart_group: 'Per kelas aset', tr_chart_grade: 'Per tier', tr_chart_market: 'Per pasar',
    tr_mode_settled: 'Selesai (120H / 60H)', tr_mode_open: 'Terbuka (mark-to-market)',
    tr_search_ph: 'Cari ticker atau nama ETF', tr_sort_label: 'Urutkan',
    tr_sort_ret_desc: 'Return: tertinggi', tr_sort_ret_asc: 'Return: terendah', tr_sort_date_desc: 'Terbaru dulu', tr_sort_score_desc: 'Skor: tertinggi', tr_sort_ticker: 'Ticker A–Z',
    tr_all: 'Semua', tr_filter_grade: 'Tier', tr_filter_market: 'Pasar', tr_reset: 'Atur ulang filter',
    tr_more: 'Tampilkan lebih banyak', tr_count: '{shown} dari {total} ditampilkan', tr_days_left: '{n} hari lagi', tr_horizon: 'Hold {n}H', tr_col_open_avg: 'Rata-rata terbuka', tr_kpi_open_avg: 'Rata-rata return terbuka',
    tier_S_title: 'Tren terkuat', tier_A_title: 'Tren naik solid', tier_B_title: 'Netral / campuran', tier_C_title: 'Tren lemah',
    tier_S_desc: 'Tren & volume unggul · bukan sinyal beli', tier_A_desc: 'Menjaga garis tren utama',
    tier_B_desc: 'Menyamping atau bergeser', tier_C_desc: 'Di bawah rata-rata utama',
    tier_S_empty: 'Tidak ada ETF tier S hari ini. Tier S perlu melampaui batas tetap kelas asetnya.',
    tier_empty: 'Tidak ada ETF tier {g} yang cocok dengan filter.', cnt_names: 'ETF',
  };

  /* ================= lang ================= */
  function isLang(l) { return LANGS.indexOf(l) >= 0; }
  function detectLang() {
    try {
      var q = new URLSearchParams(location.search).get('lang');
      if (isLang(q)) return q;
    } catch (e) {}
    try { var s = localStorage.getItem('etf_lang'); if (isLang(s)) return s; } catch (e) {}
    /* Global default: English. Browser language (e.g. Korean) never auto-switches the first visit —
       KO is one click away via the KO button or ?lang=ko. */
    return 'en';
  }
  var LANG = detectLang();
  /* ---------- language packs: EN is baked into the HTML; other languages load from the page's JSON pack on switch ---------- */
  var i18nPack = null, i18nLoading = null, i18nOrig = {};
  function i18nSrc() { var m = document.querySelector('meta[name="etf-i18n"]'); return m ? m.getAttribute('content') : null; }
  function applyI18nPack() {
    if (!i18nPack) return;
    var els = document.querySelectorAll('[data-i18n]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i], id = el.getAttribute('data-i18n');
      if (!(id in i18nOrig)) i18nOrig[id] = el.innerHTML;
      var row = i18nPack[id];
      var v = row ? row[LANG] : null;
      el.innerHTML = (v != null) ? v : i18nOrig[id];
      if (el.getAttribute('data-i18n-only') === '1') el.style.display = (v != null) ? (el.classList && el.classList.contains('g-note') ? 'block' : '') : 'none';
    }
    if (i18nPack.__title) {
      var tv = i18nPack.__title[LANG] || i18nPack.__title.en;
      if (tv) {
        document.title = tv + ' | StockTier ETF';
        var ogt = document.querySelector('meta[property="og:title"]'); if (ogt) ogt.setAttribute('content', tv + ' | StockTier ETF');
        var twt = document.querySelector('meta[name="twitter:title"]'); if (twt) twt.setAttribute('content', tv + ' | StockTier ETF');
      }
    }
    if (i18nPack.__desc) {
      var dv = i18nPack.__desc[LANG] || i18nPack.__desc.en;
      var md = document.querySelector('meta[name="description"]'); if (md && dv) md.setAttribute('content', dv);
      var ogd = document.querySelector('meta[property="og:description"]'); if (ogd && dv) ogd.setAttribute('content', dv);
      var twd = document.querySelector('meta[name="twitter:description"]'); if (twd && dv) twd.setAttribute('content', dv);
    }
    try { layoutRangeBars(); } catch (e) {}
  }
  function loadI18nPack() {
    if (i18nPack) { applyI18nPack(); return; }
    var src = i18nSrc();
    if (!src) return;
    if (!i18nLoading) {
      i18nLoading = fetch(src).then(function (r) { return r.ok ? r.json() : {}; }).then(function (d) { i18nPack = d || {}; }).catch(function () { i18nPack = {}; });
    }
    i18nLoading.then(function () { if (i18nPack && Object.keys(i18nPack).length) applyI18nPack(); });
  }
  function applyLang(l) {
    if (!isLang(l)) l = 'en';
    LANG = l;
    document.documentElement.setAttribute('lang', l === 'zh' ? 'zh-CN' : l);
    document.documentElement.setAttribute('data-lang', l);
    try { localStorage.setItem('etf_lang', l); } catch (e) {}
    var bs = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute('aria-pressed', bs[i].getAttribute('data-set-lang') === l ? 'true' : 'false');
    /* 문서(서브페이지) 제목 · 설명 5개국어 전환 — <title data-ko=…> / <meta name=description data-ko=…> */
    try {
      var ttEl = document.querySelector('title[data-ko]');
      if (ttEl) {
        var tv = ttEl.getAttribute('data-' + l) || ttEl.getAttribute('data-en');
        if (tv) document.title = tv + ' | StockTier ETF';
        var ogt = document.querySelector('meta[property="og:title"]');
        if (ogt && tv) ogt.setAttribute('content', tv + ' | StockTier ETF');
        var twt = document.querySelector('meta[name="twitter:title"]');
        if (twt && tv) twt.setAttribute('content', tv + ' | StockTier ETF');
      }
      var mdEl = document.querySelector('meta[name="description"][data-ko]');
      if (mdEl) {
        var dv = mdEl.getAttribute('data-' + l) || mdEl.getAttribute('data-en');
        if (dv) {
          mdEl.setAttribute('content', dv);
          var ogd = document.querySelector('meta[property="og:description"]');
          if (ogd) ogd.setAttribute('content', dv);
          var twd = document.querySelector('meta[name="twitter:description"]');
          if (twd) twd.setAttribute('content', dv);
        }
      }
    } catch (e) {}
    loadI18nPack();
    try { document.dispatchEvent(new CustomEvent('etf-lang', { detail: l })); } catch (e) {}
    try { syncThemeUi(); } catch (e) {}
    try { syncLangMore(l); } catch (e) {}
  }
  /* 언어 ▾ 드롭다운(JA·ZH·ID) — 현재 언어가 안에 있으면 ▾ 버튼에 코드(JA 등)를 표시하고 닫는다 */
  function syncLangMore(l) {
    var mores = document.querySelectorAll('.lang-switch .lang-more');
    for (var i = 0; i < mores.length; i++) {
      var hit = null, bs = mores[i].querySelectorAll('[data-set-lang]');
      for (var j = 0; j < bs.length; j++) { if (bs[j].getAttribute('data-set-lang') === l) hit = l; }
      if (hit) {
        mores[i].classList.add('active');
        var c = mores[i].querySelector('.lm-code');
        if (c) c.textContent = hit.toUpperCase();
      } else { mores[i].classList.remove('active'); }
      mores[i].removeAttribute('open');
    }
  }
  function t(key, vars) {
    var d = I18N[LANG] || I18N.en;
    var s = (d[key] !== undefined ? d[key] : (I18N.en[key] !== undefined ? I18N.en[key] : key));
    if (vars) for (var k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
  }
  /* EN 화면 — 미국식 날짜(Dec 29, 2026)와 미국 동부시간(ET) */
  var US_MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function usDate(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(iso || ''));
    if (!m) return String(iso || '');
    return US_MONTHS[Number(m[2]) - 1] + ' ' + Number(m[3]) + ', ' + m[1];
  }
  function fmtDate(iso) { return LANG === 'en' ? usDate(iso) : String(iso == null ? '' : iso); }
  function enStamp(label) {
    var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec(String(label || ''));
    if (!m) return label;
    var d = new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]), Number(m[4]) - 9, Number(m[5])));
    try {
      var parts = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: '2-digit', hour12: true }).formatToParts(d);
      var o = {};
      for (var i = 0; i < parts.length; i++) o[parts[i].type] = parts[i].value;
      return o.month + ' ' + o.day + ', ' + o.year + ', ' + o.hour + ':' + o.minute + ' ' + o.dayPeriod + ' ET';
    } catch (e) { return label; }
  }
  function etfLatestDate() {
    var bd = (cfg() || {}).baseDates || {}, mx = '';
    for (var k in bd) if (bd[k] && bd[k] > mx) mx = bd[k];
    return mx;
  }
  function etfDelayBadge(mk, meta) {
    var el = document.getElementById('asOfDelay'); if (!el) return;
    var b = meta && meta.base_date, latest = etfLatestDate(), n = 0;
    if (b && latest) { try { n = Math.round((Date.parse(latest + 'T00:00:00Z') - Date.parse(b + 'T00:00:00Z')) / 86400000); } catch (e) { n = 0; } }
    if (n < 2) { el.hidden = true; el.textContent = ''; return; }
    el.hidden = false;
    el.textContent = t('delay_badge', { n: n });
    el.title = t('delay_tip', { n: n, d: fmtDate(latest) });
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function fmtNum(v, dec) {
    if (v == null || isNaN(v)) return '—';
    var n = Number(v);
    try { return n.toLocaleString(LANG === 'en' ? 'en-US' : (LANG === 'ko' ? 'ko-KR' : 'en-US'), { minimumFractionDigits: dec, maximumFractionDigits: dec }); }
    catch (e) { return n.toFixed(dec); }
  }
  /* 통화별 표시 — 미국 기본 + 7개국 (AUD·CAD·HKD·INR·JPY·TWD) + 유럽 거래통화(EUR·GBP·CHF) */
  var CUR = {
    USD: { sym: '$', d: 2 }, KRW: { sym: '₩', d: 0 }, AUD: { sym: 'A$', d: 2 }, CAD: { sym: 'C$', d: 2 },
    HKD: { sym: 'HK$', d: 2 }, INR: { sym: '₹', d: 2 }, JPY: { sym: '¥', d: 2 }, TWD: { sym: 'NT$', d: 2 },
    EUR: { sym: '€', d: 2 }, GBP: { sym: '£', d: 2 }, CHF: { sym: 'CHF ', d: 2 }
  };
  function fmtPrice(v, cur, dec) {
    if (v == null || isNaN(v)) return '—';
    dec = dec == null ? 2 : dec;
    if (cur === 'KRW') {
      var s = fmtNum(v, 0);
      if (LANG === 'ko') return s + '원';
      return '₩' + s;
    }
    var cm = CUR[cur];
    if (!cm) return '$' + fmtNum(v, dec);
    return cm.sym + fmtNum(v, dec);
  }
  function fmtPct(v) {
    if (v == null || isNaN(v)) return '—';
    var n = Number(v);
    return (n > 0 ? '+' : '') + n.toFixed(2) + '%';
  }
  function fmtPctP(v) { /* point diff */
    if (v == null || isNaN(v)) return '—';
    var n = Number(v);
    return (n > 0 ? '+' : '') + n.toFixed(1);
  }
  function fmtFee(v) {
    if (v == null || isNaN(v)) return '—';
    var n = Number(v);
    var d = n < 0.01 ? 4 : (n < 0.1 ? 3 : 2);
    return (Math.round(n * Math.pow(10, d)) / Math.pow(10, d)).toFixed(d).replace(/0+$/, '').replace(/\.$/, '') + '%';
  }
  function fmtAum(v, cur) {
    if (v == null || isNaN(v) || v <= 0) return '—';
    var n = Number(v);
    if (cur === 'KRW' || cur === 'KR') {
      if (LANG === 'ko') {
        if (n >= 1e12) return (n / 1e12).toFixed(1) + '조';
        return Math.round(n / 1e8).toLocaleString() + '억';
      }
      if (n >= 1e12) return '₩' + (n / 1e12).toFixed(1) + 'T';
      return '₩' + (n / 1e8).toFixed(0) + '100M';
    }
    var cm = CUR[cur] || CUR.USD, pre = cm.sym;
    if (n >= 1e12) return pre + (n / 1e12).toFixed(2) + 'T';
    if (n >= 1e9) return pre + (n / 1e9).toFixed(1) + 'B';
    if (n >= 1e6) return pre + (n / 1e6).toFixed(0) + 'M';
    return pre + Math.round(n).toLocaleString();
  }
  function groupLabel(g) { var c = cfg().labels || {}; var x = c.group && c.group[g]; return x ? x[LANG] || x.en : g; }
  function dispName(s) { if (s && s.market === 'KR' && LANG !== 'ko') { var m = (cfg().enNames || {})[s.ticker]; if (m) return m; } return s ? s.name : ''; }
  function catLabel(c) { var l = cfg().labels || {}; var x = l.cat && l.cat[c]; return x ? x[LANG] || x.en : c; }
  function badgeLabel(b) { var l = cfg().labels || {}; var x = l.badge && l.badge[b]; return x ? x[LANG] || x.en : b; }
  function badgeClass(b) {
    return { bond_relative: 'bond_relative', commodity_risk: 'commodity_risk', leverage_risk: 'leverage_risk', leverage_cap: 'leverage_cap', captured: 'captured' }[b] || '';
  }
  /* 레버리지·인버스 배지 3종(레버리지 주의 + 최대 B + B상한) → '레버리지 · 최대 B' 1개로 통합 */
  function compactBadges(arr) {
    var out = [];
    (arr || []).forEach(function (b) {
      var k = (b === 'leverage_risk' || b === 'leverage_cap' || b === 'captured') ? 'leverage_cap' : b;
      if (out.indexOf(k) < 0) out.push(k);
    });
    return out;
  }
  function sameGroupCat(g, c) {
    var l = cfg().labels || {};
    var a = l.group && l.group[g], b = l.cat && l.cat[c];
    if (!a || !b) return g === c;
    return a.ko === b.ko;
  }
  function moverName(x, market) {
    if (market === 'KR' && LANG !== 'ko') { var m = (cfg().enNames || {})[x.ticker]; return m || x.name || x.ticker; }
    return x.name || x.ticker;
  }
  function gradeBadge(g, cls) { return '<span class="gb ' + (cls || '') + ' ' + esc(g) + '">' + esc(g) + '</span>'; }

  /* ================= flags ================= */
  var FLAGS = {"US":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#b31942\"/><rect y=\"1.23\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"3.69\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"6.15\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"8.62\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"11.08\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"13.54\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect width=\"9.6\" height=\"8.62\" fill=\"#0a3161\"/><g fill=\"#fff\"><circle cx=\"0.95\" cy=\"1.05\" r=\".42\"/><circle cx=\"2.37\" cy=\"1.05\" r=\".42\"/><circle cx=\"3.79\" cy=\"1.05\" r=\".42\"/><circle cx=\"5.21\" cy=\"1.05\" r=\".42\"/><circle cx=\"6.63\" cy=\"1.05\" r=\".42\"/><circle cx=\"8.05\" cy=\"1.05\" r=\".42\"/><circle cx=\"1.66\" cy=\"2.35\" r=\".42\"/><circle cx=\"3.08\" cy=\"2.35\" r=\".42\"/><circle cx=\"4.50\" cy=\"2.35\" r=\".42\"/><circle cx=\"5.92\" cy=\"2.35\" r=\".42\"/><circle cx=\"7.34\" cy=\"2.35\" r=\".42\"/><circle cx=\"0.95\" cy=\"3.65\" r=\".42\"/><circle cx=\"2.37\" cy=\"3.65\" r=\".42\"/><circle cx=\"3.79\" cy=\"3.65\" r=\".42\"/><circle cx=\"5.21\" cy=\"3.65\" r=\".42\"/><circle cx=\"6.63\" cy=\"3.65\" r=\".42\"/><circle cx=\"8.05\" cy=\"3.65\" r=\".42\"/><circle cx=\"1.66\" cy=\"4.95\" r=\".42\"/><circle cx=\"3.08\" cy=\"4.95\" r=\".42\"/><circle cx=\"4.50\" cy=\"4.95\" r=\".42\"/><circle cx=\"5.92\" cy=\"4.95\" r=\".42\"/><circle cx=\"7.34\" cy=\"4.95\" r=\".42\"/><circle cx=\"0.95\" cy=\"6.25\" r=\".42\"/><circle cx=\"2.37\" cy=\"6.25\" r=\".42\"/><circle cx=\"3.79\" cy=\"6.25\" r=\".42\"/><circle cx=\"5.21\" cy=\"6.25\" r=\".42\"/><circle cx=\"6.63\" cy=\"6.25\" r=\".42\"/><circle cx=\"8.05\" cy=\"6.25\" r=\".42\"/></g></svg>","KR":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><g transform=\"translate(12 8) scale(.16667)\"><path fill=\"#fff\" d=\"M-72-48v96H72v-96z\"/><g stroke=\"#000\" stroke-width=\"4\"><path transform=\"rotate(33.69006752598)\" d=\"M-50-12v24m6 0v-24m6 0v24m76 0V1m0-2v-11m6 0v11m0 2v11m6 0V1m0-2v-11\"/><path transform=\"rotate(-33.69006752598)\" d=\"M-50-12v24m6 0V1m0-2v-11m6 0v24m76 0V1m0-2v-11m6 0v24m6 0V1m0-2v-11\"/></g><g transform=\"rotate(33.69006752598)\"><path fill=\"#cd2e3a\" d=\"M12 0a18 18 0 11-36 0 24 24 0 1148 0\"/><path fill=\"#0047a0\" d=\"M-24 0a24 24 0 1048 0A12 12 0 100 0a12 12 0 11-24 0\"/></g></g></svg>","JP":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><circle cx=\"12\" cy=\"8\" r=\"4.8\" fill=\"#bc002d\"/></svg>","HK":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#ee1c25\"/><g transform=\"scale(.026667)\" fill=\"#fff\"><path transform=\"rotate(0 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(0 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(72 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(72 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(144 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(144 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(216 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(216 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(288 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(288 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/></g></svg>","TW":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><g transform=\"scale(.2)\"><rect width=\"120\" height=\"80\" fill=\"#fe0000\"/><rect width=\"60\" height=\"40\" fill=\"#000094\"/><g fill=\"#fff\"><path d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/><path transform=\"rotate(30 30 20)\" d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/><path transform=\"rotate(60 30 20)\" d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/></g><circle cx=\"30\" cy=\"20\" r=\"8\" fill=\"#fff\" stroke=\"#000094\"/></g></svg>","IN":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><rect width=\"24\" height=\"5.33\" fill=\"#ff6820\"/><rect y=\"10.67\" width=\"24\" height=\"5.33\" fill=\"#046a38\"/><circle cx=\"12\" cy=\"8\" r=\"2.45\" fill=\"#07038d\"/><circle cx=\"12\" cy=\"8\" r=\"2.12\" fill=\"#fff\"/><g stroke=\"#07038d\" stroke-width=\".2\"><line x1=\"12.45\" y1=\"8.00\" x2=\"14.05\" y2=\"8.00\"/><line x1=\"12.43\" y1=\"8.12\" x2=\"13.98\" y2=\"8.53\"/><line x1=\"12.39\" y1=\"8.22\" x2=\"13.78\" y2=\"9.03\"/><line x1=\"12.32\" y1=\"8.32\" x2=\"13.45\" y2=\"9.45\"/><line x1=\"12.22\" y1=\"8.39\" x2=\"13.03\" y2=\"9.78\"/><line x1=\"12.12\" y1=\"8.43\" x2=\"12.53\" y2=\"9.98\"/><line x1=\"12.00\" y1=\"8.45\" x2=\"12.00\" y2=\"10.05\"/><line x1=\"11.88\" y1=\"8.43\" x2=\"11.47\" y2=\"9.98\"/><line x1=\"11.78\" y1=\"8.39\" x2=\"10.98\" y2=\"9.78\"/><line x1=\"11.68\" y1=\"8.32\" x2=\"10.55\" y2=\"9.45\"/><line x1=\"11.61\" y1=\"8.22\" x2=\"10.22\" y2=\"9.03\"/><line x1=\"11.57\" y1=\"8.12\" x2=\"10.02\" y2=\"8.53\"/><line x1=\"11.55\" y1=\"8.00\" x2=\"9.95\" y2=\"8.00\"/><line x1=\"11.57\" y1=\"7.88\" x2=\"10.02\" y2=\"7.47\"/><line x1=\"11.61\" y1=\"7.78\" x2=\"10.22\" y2=\"6.97\"/><line x1=\"11.68\" y1=\"7.68\" x2=\"10.55\" y2=\"6.55\"/><line x1=\"11.78\" y1=\"7.61\" x2=\"10.97\" y2=\"6.22\"/><line x1=\"11.88\" y1=\"7.57\" x2=\"11.47\" y2=\"6.02\"/><line x1=\"12.00\" y1=\"7.55\" x2=\"12.00\" y2=\"5.95\"/><line x1=\"12.12\" y1=\"7.57\" x2=\"12.53\" y2=\"6.02\"/><line x1=\"12.22\" y1=\"7.61\" x2=\"13.03\" y2=\"6.22\"/><line x1=\"12.32\" y1=\"7.68\" x2=\"13.45\" y2=\"6.55\"/><line x1=\"12.39\" y1=\"7.77\" x2=\"13.78\" y2=\"6.97\"/><line x1=\"12.43\" y1=\"7.88\" x2=\"13.98\" y2=\"7.47\"/></g><circle cx=\"12\" cy=\"8\" r=\".42\" fill=\"#07038d\"/></svg>","CA":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#d52b1e\"/><g transform=\"scale(.0025)\"><path fill=\"#fff\" d=\"m2400 0h4800v4800h-4800zm2490 4430-45-863a95 95 0 0 1 111-98l859 151-116-320a65 65 0 0 1 20-73l941-762-212-99a65 65 0 0 1-34-79l186-572-542 115a65 65 0 0 1-73-38l-105-247-423 454a65 65 0 0 1-111-57l204-1052-327 189a65 65 0 0 1-91-27l-332-652-332 652a65 65 0 0 1-91 27l-327-189 204 1052a65 65 0 0 1-111 57l-423-454-105 247a65 65 0 0 1-73 38l-542-115 186 572a65 65 0 0 1-34 79l-212 99 941 762a65 65 0 0 1 20 73l-116 320 859-151a95 95 0 0 1 111 98l-45 863z\"/></g></svg>","AU":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#00008b\"/><svg x=\"0\" y=\"0\" width=\"12\" height=\"8\" viewBox=\"0 0 12 8\"><rect width=\"12\" height=\"8\" fill=\"#00008b\"/><path d=\"M0 0L12 8M12 0L0 8\" stroke=\"#fff\" stroke-width=\"1.7\"/><path d=\"M0 0L12 8M12 0L0 8\" stroke=\"#cf142b\" stroke-width=\".8\"/><path d=\"M6 0V8M0 4H12\" stroke=\"#fff\" stroke-width=\"2.6\"/><path d=\"M6 0V8M0 4H12\" stroke=\"#cf142b\" stroke-width=\"1.4\"/></svg><g fill=\"#fff\"><path d=\"M6.00 10.25L6.36 11.36L7.45 10.95L6.80 11.92L7.80 12.51L6.64 12.61L6.80 13.77L6.00 12.92L5.20 13.77L5.36 12.61L4.20 12.51L5.20 11.92L4.55 10.95L5.64 11.36Z\"/><path d=\"M18.00 12.34L18.16 12.86L18.67 12.66L18.37 13.12L18.84 13.39L18.30 13.44L18.37 13.97L18.00 13.58L17.63 13.97L17.70 13.44L17.16 13.39L17.63 13.12L17.33 12.66L17.84 12.86Z\"/><path d=\"M15.00 6.14L15.16 6.66L15.67 6.46L15.37 6.92L15.84 7.19L15.30 7.24L15.37 7.77L15.00 7.38L14.63 7.77L14.70 7.24L14.16 7.19L14.63 6.92L14.33 6.46L14.84 6.66Z\"/><path d=\"M18.00 1.84L18.16 2.36L18.67 2.16L18.37 2.62L18.84 2.89L18.30 2.94L18.37 3.47L18.00 3.08L17.63 3.47L17.70 2.94L17.16 2.89L17.63 2.62L17.33 2.16L17.84 2.36Z\"/><path d=\"M20.65 5.04L20.81 5.56L21.32 5.36L21.02 5.82L21.49 6.09L20.95 6.14L21.02 6.67L20.65 6.28L20.28 6.67L20.35 6.14L19.81 6.09L20.28 5.82L19.98 5.36L20.49 5.56Z\"/><path d=\"M19.20 8.13L19.34 8.46L19.69 8.49L19.42 8.72L19.51 9.07L19.20 8.88L18.89 9.07L18.98 8.72L18.71 8.49L19.06 8.46Z\"/></g></svg>","EU":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#003399\"/><g fill=\"#ffcc00\"><path transform=\"rotate(0 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(30 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(60 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(90 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(120 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(150 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(180 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(210 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(240 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(270 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(300 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(330 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/></g></svg>","ID":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><rect width=\"24\" height=\"8\" fill=\"#e70011\"/></svg>"};
  function flagHTML(mk) {
    return FLAGS[mk] || '';
  }

  /* ================= range bar (layout algorithm — same as main site) ================= */
  function placeRangeLabels(order, W, gap) {
    var n = order.length, i, out = [], want = [];
    for (i = 0; i < n; i++) {
      var it = order[i];
      if (it.al === 'left') want[i] = 0;
      else if (it.al === 'right') want[i] = W - it.w;
      else want[i] = it.a * W - it.w / 2;
      want[i] = Math.max(0, Math.min(W - it.w, want[i]));
    }
    for (i = 0; i < n; i++) {
      if (order[i].al === 'left') out[i] = 0;
      else out[i] = (i === 0) ? want[i] : Math.max(want[i], out[i - 1] + order[i - 1].w + gap);
    }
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
  function layoutRangeBars(root) {
    var list = (root || document).querySelectorAll('.rangebar[data-rb]');
    for (var i = 0; i < list.length; i++) {
      if (!layoutRangeBar(list[i])) scheduleRangeBarLayout(list[i]);
    }
  }

  /* ================= canvas scorecard (1080×1350 — main site drawScorecard layout, light theme) ================= */
  var FONT = 'Pretendard, "Noto Sans KR", "Noto Sans CJK KR", "Noto Sans CJK JP", "Noto Sans CJK SC", "Noto Sans JP", "Noto Sans SC", "Apple SD Gothic Neo", "Hiragino Sans", "Microsoft YaHei", system-ui, sans-serif';
  var MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  var GC = {
    S: { c: '#D9A400', b: '#FDE047', d: '#7A5A05', glow: 'rgba(217,164,0,.32)', soft: 'rgba(250,204,21,.16)', l1: '#FFFDEB', l2: '#FEF3C7' },
    A: { c: '#10B981', b: '#6EE7B7', d: '#065F46', glow: 'rgba(16,185,129,.28)', soft: 'rgba(52,211,153,.14)', l1: '#F4FDF9', l2: '#D1FAE5' },
    B: { c: '#3B82F6', b: '#93C5FD', d: '#1E3A8A', glow: 'rgba(59,130,246,.26)', soft: 'rgba(96,165,250,.14)', l1: '#F4F8FF', l2: '#DBEAFE' },
    C: { c: '#F43F5E', b: '#FDA4AF', d: '#881337', glow: 'rgba(244,63,94,.24)', soft: 'rgba(251,113,133,.13)', l1: '#FFF5F6', l2: '#FFE4E6' }
  };
  var PT_TAGS = {
    ko: ['#등급', '#추세', '#거래량', '#상대강도', '#가치', '#레인지', '#채권', '#원자재', '#레버리지'],
    en: ['#Tier', '#Trend', '#Flow', '#RS', '#Value', '#Range', '#Bond', '#Commodity', '#Leverage'],
    ja: ['#ティア', '#トレンド', '#出来高', '#相対強度', '#バリュー', '#レンジ', '#債券', '#コモディティ', '#レバレッジ'],
    zh: ['#分级', '#趋势', '#成交', '#相对强度', '#估值', '#区间', '#债券', '#商品', '#杠杆'],
    id: ['#Tier', '#Tren', '#Arus', '#RS', '#Valuasi', '#Rentang', '#Obligasi', '#Komoditas', '#Leverage']
  };
  function wrapLines(ctx, text, maxW, maxLines) {
    var words = String(text || '').split(/\s+/);
    var lines = [], cur = '';
    for (var i = 0; i < words.length; i++) {
      var test = cur ? cur + ' ' + words[i] : words[i];
      if (ctx.measureText(test).width <= maxW || !cur) { cur = test; }
      else { lines.push(cur); cur = words[i]; }
      if (maxLines && lines.length >= maxLines) break;
    }
    if (cur && (!maxLines || lines.length < maxLines)) lines.push(cur);
    return lines.length ? lines : [''];
  }
  function wrapNote(ctx, text, maxW) {
    /* PNG 안내문 줄바꿈 — 공백 기준으로 접고, 공백 없는 CJK 토큰은 글자 단위로 쪼갠다. */
    var words = String(text || '').split(/\s+/), lines = [], cur = '';
    function splitLong(s) {
      var part = '';
      for (var k = 0; k < s.length; k++) {
        if (part && ctx.measureText(part + s[k]).width > maxW) { lines.push(part); part = ''; }
        part += s[k];
      }
      return part;
    }
    for (var i = 0; i < words.length; i++) {
      var w = words[i], test = cur ? cur + ' ' + w : w;
      if (ctx.measureText(test).width <= maxW) { cur = test; continue; }
      if (cur) { lines.push(cur); cur = ''; }
      cur = ctx.measureText(w).width > maxW ? splitLong(w) : w;
    }
    if (cur) lines.push(cur);
    return lines.length ? lines : [''];
  }
  function rr(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }
  function fitFont(ctx, text, weight, size, family, maxWidth) {
    var s = size;
    while (s > 10) { ctx.font = weight + ' ' + s + 'px ' + family; if (ctx.measureText(String(text)).width <= maxWidth) break; s -= 1; }
    return s;
  }
  function fitEllipsis(ctx, text, weight, size, family, maxWidth) {
    var s = size;
    ctx.font = weight + ' ' + s + 'px ' + family;
    while (s > 10 && ctx.measureText(String(text)).width > maxWidth) { s -= 0.5; ctx.font = weight + ' ' + s + 'px ' + family; }
    var str = String(text);
    if (ctx.measureText(str).width <= maxWidth) return { text: str, fs: s };
    while (str.length > 1 && ctx.measureText(str + '…').width > maxWidth) str = str.slice(0, -1);
    return { text: str.replace(/\s+$/, '') + '…', fs: s };
  }
  function spaced(ctx, text, x, y, gap) {
    if (ctx.letterSpacing !== undefined) { ctx.letterSpacing = gap + 'px'; ctx.fillText(text, x, y); ctx.letterSpacing = '0px'; return; }
    var cx = x;
    for (var i = 0; i < text.length; i++) { ctx.fillText(text[i], cx, y); cx += ctx.measureText(text[i]).width + gap; }
  }
  function drawPill(ctx, x, y, text, fg, bg, bd, fs, h, pad) {
    fs = fs || 19; h = h || 36; pad = pad || 13;
    ctx.font = '800 ' + fs + 'px ' + FONT;
    var tw = ctx.measureText(text).width, w = tw + pad * 2;
    rr(ctx, x, y, w, h, h / 2); ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = bd; ctx.lineWidth = 1.4; ctx.stroke();
    ctx.fillStyle = fg; ctx.textAlign = 'left'; ctx.fillText(text, x + pad, y + Math.round(h * 0.66));
    return w;
  }
  function rbHexA(hex, a) {
    if (!hex || hex.charAt(0) !== '#') return hex;
    var h = hex.replace('#', '');
    if (h.length === 3) h = h.charAt(0) + h.charAt(0) + h.charAt(1) + h.charAt(1) + h.charAt(2) + h.charAt(2);
    var n = parseInt(h, 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  function fmtScoreTxt(v) { var r = Math.round(Number(v) * 10) / 10; return String(r); }
  function pctCloseTxt(v) { var n = Number(v); if (!isFinite(n)) return '-'; return (n > 0 ? '+' : '') + n.toFixed(Math.abs(n) < 0.1 ? 2 : 1) + '%'; }

  /* Reference range bar on the 1080×1350 scorecard — light version of the main site's drawRangeBar */
  function drawRangeBar(ctx, item, gc, plan, m, W, PAD, innerW, tt) {
    var boxX = PAD, boxY = plan.boxY, boxW = innerW, boxH = m.boxH;
    var k = boxH / 232;
    function FS(v) { return Math.max(10, Math.round(v * k)); }
    var rg = item.range;
    var exitV = Number(rg.low), resV = Number(rg.high), closeV = Number(rg.now);
    var supMin = Number(rg.support_low), supMax = Number(rg.support_high), supAvg = Number(rg.support_avg);
    /* 트랙 범위 = min(이탈, 지지 하단, 현재) ~ max(저항, 지지 상단, 현재) + 4% 여유
       — 지지 참고대가 이탈보다 아래인 저변동성 종목에서도 파란 점·밴드가 왼쪽, 빨간 이탈 점이 그 오른쪽에 분리된다. */
    var domLo = Math.min(exitV, supMin, closeV), domHi = Math.max(resV, supMax, closeV);
    var pad = (domHi - domLo) * 0.04 || 1; domLo -= pad; domHi += pad;
    var dom = domHi - domLo;
    if (!isFinite(dom) || Math.abs(dom) < 1e-9) dom = 1;
    function pos(v) { var p = (Number(v) - domLo) / dom; return isFinite(p) ? Math.max(0, Math.min(1, p)) : 0; }
    var pLo = pos(supMin), pAvg = pos(supAvg), pHi = pos(supMax), pNow = pos(closeV), pExit = pos(exitV), pRes = pos(resV);
    function tp(v) { return fmtPrice(v, item.currency, item.decimals); }
    function relPct(v) { return pctCloseTxt((Number(v) / closeV - 1) * 100); }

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
    var exitC = '#E11D48', supC = '#2563EB', resC = '#16A34A', nowC = gc.c;

    /* soft white card */
    ctx.save();
    ctx.shadowColor = 'rgba(72,58,32,.14)'; ctx.shadowBlur = Math.round(26 * k); ctx.shadowOffsetY = Math.round(10 * k);
    rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.fillStyle = '#FFFFFF'; ctx.fill();
    ctx.restore();
    var bgG = ctx.createLinearGradient(0, boxY, 0, boxY + boxH);
    bgG.addColorStop(0, '#FFFFFF'); bgG.addColorStop(1, '#EFECE3');
    rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.fillStyle = bgG; ctx.fill();
    ctx.save(); rr(ctx, boxX, boxY, boxW, boxH, Math.round(28 * k)); ctx.clip();
    var hg0 = ctx.createRadialGradient(nowX, cy, 6, nowX, cy, Math.round(300 * k));
    hg0.addColorStop(0, gc.soft); hg0.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = hg0; ctx.fillRect(boxX, boxY, boxW, boxH);
    ctx.restore();
    rr(ctx, boxX + 0.5, boxY + 0.5, boxW - 1, boxH - 1, Math.round(28 * k));
    ctx.strokeStyle = '#E2DDD2'; ctx.lineWidth = 1.6; ctx.stroke();

    /* header */
    var hPad = Math.round(30 * (boxW / 996));
    var x0 = boxX + hPad, x1 = boxX + boxW - hPad;
    ctx.save(); ctx.shadowColor = gc.c; ctx.shadowBlur = 8;
    ctx.beginPath(); ctx.arc(x0 + 4, headBase - Math.round(6 * k), Math.max(3, Math.round(4 * k)), 0, Math.PI * 2);
    ctx.fillStyle = gc.c; ctx.fill(); ctx.restore();
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    var titleTxt = tt('rb_title'), kickerTxt = tt('rb_kick'), rangeTxt = tt('rb_range');
    ctx.fillStyle = '#1E293B'; ctx.font = '900 ' + FS(20) + 'px ' + FONT;
    ctx.fillText(titleTxt, x0 + 16, headBase);
    var tw = ctx.measureText(titleTxt).width;
    ctx.fillStyle = '#6E7A8A'; ctx.font = '800 ' + FS(12.5) + 'px ' + MONO;
    spaced(ctx, kickerTxt, x0 + 16 + tw + 14, headBase - 1, 2.2 * k);
    ctx.textAlign = 'right'; ctx.fillStyle = '#6E7A8A'; ctx.font = '700 ' + FS(15.5) + 'px ' + FONT;
    ctx.fillText(rangeTxt, x1, headBase);

    /* gradient stops follow the real price position: support blue · exit red · now pin · resistance green */
    var grad = ctx.createLinearGradient(railL, 0, railR, 0);
    var gmarks = [[pLo, '#60A5FA'], [pHi, '#60A5FA'], [pExit, '#FF5C6C'], [pRes, '#22C55E'], [pNow, nowC]];
    gmarks.sort(function (a, b) { return a[0] - b[0]; });
    grad.addColorStop(0, gmarks[0][1]);
    gmarks.forEach(function (mk) { grad.addColorStop(Math.max(0, Math.min(1, mk[0])), mk[1]); });
    grad.addColorStop(1, gmarks[gmarks.length - 1][1]);

    /* track glow */
    ctx.save();
    ctx.filter = 'blur(' + Math.max(8, Math.round(14 * k)) + 'px)';
    ctx.globalAlpha = 0.30;
    rr(ctx, railL, cy - trackH, railW, trackH * 2, trackH); ctx.fillStyle = grad; ctx.fill();
    ctx.restore();

    /* support band */
    var bx0 = railL + railW * pLo, bx1 = railL + railW * pHi;
    var bandH = Math.max(24, Math.round(34 * k)), bandY = cy - bandH / 2;
    rr(ctx, bx0, bandY, bx1 - bx0, bandH, bandH / 2);
    var bandG = ctx.createLinearGradient(0, bandY, 0, bandY + bandH);
    bandG.addColorStop(0, 'rgba(96,165,250,.30)'); bandG.addColorStop(1, 'rgba(96,165,250,.12)');
    ctx.fillStyle = bandG; ctx.fill();
    rr(ctx, bx0, bandY, bx1 - bx0, bandH, bandH / 2);
    ctx.strokeStyle = 'rgba(37,99,235,.50)'; ctx.lineWidth = 1.6; ctx.stroke();

    /* track */
    rr(ctx, railL, cy - trackH / 2, railW, trackH, trackH / 2); ctx.fillStyle = grad; ctx.fill();
    ctx.save(); rr(ctx, railL, cy - trackH / 2, railW, trackH, trackH / 2); ctx.clip();
    var hl = ctx.createLinearGradient(0, cy - trackH / 2, 0, cy + trackH / 2);
    hl.addColorStop(0, 'rgba(255,255,255,.55)'); hl.addColorStop(.45, 'rgba(255,255,255,.06)'); hl.addColorStop(1, 'rgba(72,58,32,.14)');
    ctx.fillStyle = hl; ctx.fillRect(railL, cy - trackH / 2, railW, trackH); ctx.restore();

    /* dots */
    function rbDot(cx, r, color, glowCol) {
      ctx.beginPath(); ctx.arc(cx, cy, r + 3.0, 0, Math.PI * 2); ctx.fillStyle = '#FFFFFF'; ctx.fill();
      ctx.save(); ctx.shadowColor = glowCol; ctx.shadowBlur = Math.round(14 * k);
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fillStyle = color; ctx.fill(); ctx.restore();
    }
    rbDot(railL + railW * pExit, 7.5 * k, exitC, 'rgba(225,29,72,.55)');
    rbDot(railL + railW * pAvg, 8.5 * k, supC, 'rgba(37,99,235,.55)');
    rbDot(railL + railW * pRes, 7.5 * k, resC, 'rgba(22,163,74,.55)');

    /* NOW pin: halo ring + core */
    var haloR = Math.round(27 * k);
    ctx.save();
    var hg = ctx.createRadialGradient(nowX, cy, 4, nowX, cy, haloR);
    hg.addColorStop(0, 'rgba(255,255,255,.65)'); hg.addColorStop(.55, gc.glow); hg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.beginPath(); ctx.arc(nowX, cy, haloR, 0, Math.PI * 2); ctx.fillStyle = hg; ctx.fill();
    ctx.shadowColor = gc.glow; ctx.shadowBlur = Math.round(14 * k);
    ctx.beginPath(); ctx.arc(nowX, cy, Math.round(haloR * 0.78), 0, Math.PI * 2);
    ctx.globalAlpha = .95; ctx.strokeStyle = gc.c; ctx.lineWidth = 2.2; ctx.stroke();
    ctx.restore();
    ctx.beginPath(); ctx.arc(nowX, cy, 15 * k, 0, Math.PI * 2); ctx.fillStyle = '#FFFFFF'; ctx.fill();
    ctx.save(); ctx.shadowColor = gc.c; ctx.shadowBlur = Math.round(18 * k);
    var cg = ctx.createLinearGradient(0, cy - 11 * k, 0, cy + 11 * k);
    cg.addColorStop(0, '#FFFFFF'); cg.addColorStop(.36, gc.b); cg.addColorStop(1, gc.c);
    ctx.beginPath(); ctx.arc(nowX, cy, 11 * k, 0, Math.PI * 2); ctx.fillStyle = cg; ctx.fill(); ctx.restore();

    /* 현재가 알약 — 트랙 위 NOW 핀 위치 위에 '현재가 110,945원' 만 (NOW 중복 없음) */
    var capLab = tt('rb_now'), capPx = tp(closeV);
    var capFsLab = FS(15), capFsPx = FS(22), capH = Math.round(28 * k), capPad = Math.round(14 * k), capGap = Math.round(8 * k);
    ctx.font = '800 ' + capFsLab + 'px ' + FONT; var capLabW = ctx.measureText(capLab).width;
    ctx.font = '900 ' + capFsPx + 'px ' + MONO; var capPxW = ctx.measureText(capPx).width;
    var capW = capPad * 2 + capLabW + capGap + capPxW;
    /* 알약 왼쪽 20% 지점이 NOW 핀 위 — 왼쪽 부분이 핀에 붙고 가격 숫자는 오른쪽으로 뻗는다 */
    var capX = Math.max(boxX + 12, Math.min(boxX + boxW - capW - 12, nowX - capW * 0.20));
    var capY = cy - Math.round(26 * k) - capH;
    ctx.save(); ctx.shadowColor = gc.glow; ctx.shadowBlur = Math.round(14 * k);
    rr(ctx, capX, capY, capW, capH, capH / 2);
    var nbg = ctx.createLinearGradient(0, capY, 0, capY + capH);
    nbg.addColorStop(0, gc.b); nbg.addColorStop(1, gc.c);
    ctx.fillStyle = nbg; ctx.fill(); ctx.restore();
    rr(ctx, capX + 1, capY + 1, capW - 2, capH - 2, capH / 2 - 1);
    ctx.strokeStyle = 'rgba(255,255,255,.65)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#1F1600';
    var capMidY = capY + capH / 2 + Math.round(1 * k);
    ctx.font = '800 ' + capFsLab + 'px ' + FONT; ctx.fillText(capLab, capX + capPad, capMidY);
    ctx.font = '900 ' + capFsPx + 'px ' + MONO; ctx.fillText(capPx, capX + capPad + capLabW + capGap, capMidY);
    ctx.textBaseline = 'alphabetic';

    /* labels — 트랙 아래 3개(하방 이탈 · 지지 참고대 · 상단 저항)만 */
    var singleSup = Math.round(supMin) === Math.round(supMax);
    var supPrice = singleSup ? tp(supMin) : (tp(supMin) + '~' + tp(supMax));
    var supSub = singleSup ? relPct(supMin) : tt('rb_avg', { v: tp(supAvg) });
    var items = [
      { idx: 0, role: 'exit', align: pExit <= 0.07 ? 'left' : 'center', anchor: railL + railW * pExit, color: exitC, label: tt('rb_exit'), price: tp(exitV), sub: relPct(exitV), subColor: exitC, range: false },
      { idx: 1, role: 'sup', align: 'center', anchor: railL + railW * pAvg, color: supC, label: tt('rb_sup'), price: supPrice, sub: supSub, subColor: '#475569', range: !singleSup },
      { idx: 3, role: 'res', align: pRes >= 0.93 ? 'right' : 'center', anchor: railL + railW * pRes, color: resC, label: tt('rb_res'), price: tp(resV), sub: relPct(resV), subColor: resC, range: false }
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
      var rbSc = Math.max(0.72, (railW / totalRbW) * 0.98);
      chipFs = Math.max(9, Math.round(chipFs * rbSc)); priceFs = Math.max(10, Math.round(priceFs * rbSc));
      rangeFs = Math.max(9, Math.round(rangeFs * rbSc)); subFs = Math.max(9, Math.round(subFs * rbSc));
      gap = Math.max(8, Math.round(gap * rbSc));
      measureRbItems();
    }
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
      ctx.fillStyle = rbHexA(it.color, .10); ctx.fill();
      ctx.strokeStyle = rbHexA(it.color, .40); ctx.lineWidth = 1.2; ctx.stroke();
      ctx.save(); ctx.shadowColor = it.color; ctx.shadowBlur = 5;
      ctx.beginPath(); ctx.arc(chipX + chipPad + dotR, chipCy, dotR, 0, Math.PI * 2); ctx.fillStyle = it.color; ctx.fill(); ctx.restore();
      ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = it.color; ctx.font = '800 ' + chipFs + 'px ' + FONT;
      ctx.fillText(it.label, chipX + chipPad + dotR * 2 + dotGap, chipCy + 1);
      ctx.textBaseline = 'alphabetic';
      var pfs = it.range ? rangeFs : priceFs;
      ctx.font = '900 ' + pfs + 'px ' + FONT; ctx.fillStyle = '#1E293B';
      var px = it.align === 'left' ? it.x : (it.align === 'right' ? it.x + it.w : cx);
      ctx.textAlign = it.align === 'left' ? 'left' : (it.align === 'right' ? 'right' : 'center');
      ctx.fillText(it.price, px, priceBase);
      ctx.font = '700 ' + subFs + 'px ' + FONT; ctx.fillStyle = it.subColor;
      ctx.fillText(it.sub, px, subBase);
    });
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  }

  function drawUnifiedSection(ctx, m, plan, unis, gc, W, PAD, innerW, tt) {
    ctx.textAlign = 'left'; ctx.fillStyle = '#6E7A8A'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO;
    spaced(ctx, tt('sec_unified'), PAD, plan.uniHeadY, 2);
    var KEY = { trend: 'u_trend', flow: 'u_flow', rs: 'u_rs', mom: 'u_mom', val: 'u_val' };
    unis.forEach(function (u, i) {
      var ry = plan.uniTop + i * m.uniRowH;
      var labY = ry + Math.round(m.uniLabelFs * 0.86);
      var isSelf = !!u.self;
      var scoreTxt = isSelf ? '—' : fmtScoreTxt(u.score);
      ctx.font = '800 ' + m.uniScoreFs + 'px ' + MONO;
      var sw = ctx.measureText(scoreTxt).width;
      ctx.textAlign = 'right'; ctx.fillStyle = isSelf ? '#6E7A8A' : '#1E293B'; ctx.font = '800 ' + m.uniScoreFs + 'px ' + MONO;
      ctx.fillText(scoreTxt, W - PAD, labY);
      var labTxt = isSelf ? (tt(KEY[u.key] || u.key) + ' (' + tt('u_rs_self_tag') + ')') : tt(KEY[u.key] || u.key);
      var labFit = fitEllipsis(ctx, labTxt, '800', m.uniLabelFs, FONT, Math.max(120, W - PAD - sw - 20 - PAD));
      ctx.textAlign = 'left'; ctx.fillStyle = '#334155'; ctx.font = '800 ' + labFit.fs + 'px ' + FONT;
      ctx.fillText(labFit.text, PAD, labY);
      var barY = ry + Math.round(m.uniLabelFs * 1.2) + 2, bh = m.uniBarH, tw = innerW;
      if (isSelf) { rr(ctx, PAD, barY, tw, 1.5, 0); ctx.fillStyle = '#E2DDD2'; ctx.fill(); return; }
      rr(ctx, PAD, barY, tw, bh, bh / 2); ctx.fillStyle = '#E2DDD2'; ctx.fill();
      var frac = Math.max(0, Math.min(1, u.score / 100));
      if (frac > 0.001) {
        var fw = Math.max(bh, tw * frac);
        var fg = ctx.createLinearGradient(PAD, 0, PAD + fw, 0); fg.addColorStop(0, gc.c); fg.addColorStop(1, gc.b);
        rr(ctx, PAD, barY, fw, bh, bh / 2); ctx.fillStyle = fg; ctx.fill();
      }
    });
  }

  function drawScorecard(item, lang, bullets) {
    var W = 1080, H = 1350, PAD = 42;
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    var tt = function (k, vars) {
      var d = I18N[lang] || I18N.en;
      var s = (d[k] !== undefined ? d[k] : I18N.en[k]);
      if (vars) for (var x in vars) s = s.split('{' + x + '}').join(vars[x]);
      return s;
    };
    var gc = GC[item.grade] || GC.B;
    var innerW = W - PAD * 2;
    var footTop = H - 104;
    var ind = item.indicators || {};
    var v8f = (item.v8 && item.v8.features) || {};
    var cur = item.currency, dec = item.decimals;
    var scoreTxt = fmtScoreTxt(item.score);

    /* ---- background: warm ivory frame + rounded, grade-bordered scorecard ---- */
    var CARD = { x: 14, y: 14, w: W - 28, h: H - 28, r: 46 };
    ctx.fillStyle = '#F5F2EB'; ctx.fillRect(0, 0, W, H);
    rr(ctx, CARD.x, CARD.y, CARD.w, CARD.h, CARD.r); ctx.fillStyle = '#FFFFFF'; ctx.fill();
    var bg = ctx.createLinearGradient(0, CARD.y, W, H);
    bg.addColorStop(0, '#FFFFFF'); bg.addColorStop(.55, '#FFFFFF'); bg.addColorStop(1, '#F6F3EC');
    rr(ctx, CARD.x, CARD.y, CARD.w, CARD.h, CARD.r); ctx.fillStyle = bg; ctx.fill();
    ctx.save(); rr(ctx, CARD.x, CARD.y, CARD.w, CARD.h, CARD.r); ctx.clip();
    var rgd = ctx.createRadialGradient(W * 0.84, H * 0.10, 20, W * 0.84, H * 0.10, 620);
    rgd.addColorStop(0, gc.glow); rgd.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = rgd; ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = 'rgba(72,58,32,.045)'; ctx.lineWidth = 1;
    for (var gx = PAD; gx < W; gx += 64) { ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, H); ctx.stroke(); }
    for (var gy = 0; gy < H; gy += 64) { ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(W, gy); ctx.stroke(); }
    ctx.textBaseline = 'alphabetic';

    /* ---- content strings ---- */
    var isKr = item.market === 'KR';
    var nameTxt = isKr
      ? String((lang === 'ko') ? (item.name || item.ticker) : ((cfg().enNames || {})[item.ticker] || item.name || item.ticker))
      : String(item.ticker);
    var longName = String(item.name || '');
    var codeTxt = String(item.ticker);
    var catTxt = catLabel(item.cat), grpTxt = groupLabel(item.group);
    var pills = [];
    pills.push([grpTxt, '#475569', '#EFECE3', '#E2DDD2']);
    if (catTxt && !sameGroupCat(item.group, item.cat) && catTxt !== grpTxt) pills.push([catTxt, gc.d, gc.l2, rbHexA(gc.c, 0.55)]);
    compactBadges(item.badges).forEach(function (b) {
      if (b === 'bond_relative') pills.push([badgeLabel(b), '#2356C9', '#EAF1FF', '#B9CDFF']);
      else if (b === 'commodity_risk') pills.push([badgeLabel(b), '#B45309', '#FFF4E0', '#FBD7A2']);
      else if (b === 'captured') pills.push([badgeLabel(b), '#A97A0E', '#FEF7DC', '#E8C768']);
      else pills.push([badgeLabel(b), '#BE3243', '#FDE8EB', '#F2B8C0']);
    });
    if (ind.atr_pct != null) {
      var av = Number(ind.atr_pct);
      var vl = av >= 6 ? 'high' : (av >= 3 ? 'medium' : 'low');
      if (vl === 'high') pills.push([tt('vol_high') + ' · ATR ' + av.toFixed(1) + '%', '#BE3243', '#FDE8EB', '#F2B8C0']);
      else if (vl === 'medium') pills.push([tt('vol_med') + ' · ATR ' + av.toFixed(1) + '%', '#A16207', '#FEF7DC', '#E8C768']);
      else pills.push([tt('vol_low') + ' · ATR ' + av.toFixed(1) + '%', '#0C8A67', '#E3F8F0', '#9ADBC5']);
    }
    if (item.prev && item.prev.grade && item.prev.grade !== item.grade) {
      var gR = { S: 3, A: 2, B: 1, C: 0 };
      var mUp = (gR[item.grade] || 0) > (gR[item.prev.grade] || 0);
      pills.push([tt('card_prev') + ' ' + item.prev.grade + ' → ' + item.grade, mUp ? (lang === 'en' ? '#16A34A' : '#E11D48') : (lang === 'en' ? '#DC2626' : '#2563EB'), '#F5F2EB', '#E2DDD2']);
    }

    /* ---- key points ---- */
    var tags = PT_TAGS[lang] || PT_TAGS.en;
    var pointDefs = [];
    (bullets || []).forEach(function (b, i) {
      var txt = b[lang] || b.en || b.ko || '';
      if (txt) pointDefs.push({ tag: tags[i] || ('#' + (i + 1)), text: txt });
    });
    var unis = item.unified || [];

    /* ---- metrics: t = 0 generous .. 1 compact ---- */
    function metrics(t, ex) {
      ex = ex || {};
      function I(a, b) { return Math.round(a + (b - a) * t); }
      function F(a, b) { return a + (b - a) * t; }
      return {
        bs: I(156, 148), by: 104, bRad: I(32, 30), gradeFs: I(112, 104), tierFs: I(15, 14), tierGap: 5,
        GR: I(74, 66), ring: I(16, 14), scoreFs: I(48, 42), capFs: I(18, 16), asOfFs: I(23, 20), asOfPad: I(32, 28),
        railGap: I(24, 20),
        nameFs: I(64, 58), nameY: isKr ? I(160, 154) : 172, codeFs: I(24, 22), codeGap: I(31, 29),
        pillFs: I(20, 19), pillH: I(38, 36), pillStep: I(44, 42), pillY: isKr ? I(214, 208) : I(194, 192),
        priceFs: I(58, 52), chgFs: I(27, 25), prevFs: I(21, 20), priceGap: I(50, 46), prevGap: I(28, 28), topPad: I(54, 46),
        boxH: I(232, 200), boxGap: I(18, 16),
        noteFs: I(20, 19),
        axisHeadFs: I(18, 17),
        uniLabelFs: I(25, 21), uniScoreFs: I(26, 22), uniBarH: I(15, 12), uniRowH: I(64, 50),
        pointFs: F(22, 20), pointLh: F(28, 25), pointTagGap: 12,
        g1: I(22, 8) + (ex.g1 || 0), g2: I(20, 10) + (ex.g2 || 0), g3: I(44, 12) + (ex.g3 || 0), g3b: I(14, 6) + (ex.g3b || 0),
        g4: I(28, 14) + (ex.g4 || 0), g4b: I(10, 4) + (ex.g4b || 0), gItem: I(11, 3) + (ex.gItem || 0)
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

      p.noteY = p.boxBottom + Math.round(m.g2);
      /* PNG 안내문: 최대 2줄로 접히도록 글자 크기를 줄여 레일 밖으로 넘치지 않게 한다 */
      var noteText = tt('rb_info'), noteFs = m.noteFs, noteLines = [noteText];
      while (noteFs >= 10) {
        ctx.font = '600 ' + noteFs + 'px ' + FONT;
        noteLines = wrapNote(ctx, noteText, innerW);
        if (noteLines.length <= 2) break;
        noteFs -= 1;
      }
      p.noteSize = noteFs; p.noteLines = noteLines.slice(0, 3);
      p.noteLineH = Math.round(noteFs * 1.34);
      var yc = p.noteY + Math.round(noteFs * 0.34) + (p.noteLines.length - 1) * p.noteLineH;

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
      var nI = pointDefs.length;
      var capMap = { g1: 22, g2: 8, g3: 32, g3b: 10, g4: 30, g4b: 10, gItem: nI > 1 ? 12 * (nI - 1) : 0 };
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
        g1: ex.g1 || 0, g2: ex.g2 || 0, g3: ex.g3 || 0, g3b: ex.g3b || 0, g4: ex.g4 || 0, g4b: ex.g4b || 0,
        gItem: (nI > 1 && ex.gItem) ? ex.gItem / (nI - 1) : 0
      };
    }

    var TARGET_END = 44, MIN_END = 30;
    var plan = layout(metrics(0, null));
    if (plan.bottom <= footTop - TARGET_END) {
      var slack = (footTop - TARGET_END) - plan.bottom;
      if (slack > 1) plan = layout(metrics(0, spreadExtras(slack)));
    } else if (plan.bottom > footTop - MIN_END) {
      for (var tt2 = 0.02; tt2 <= 1.0001; tt2 += 0.02) {
        var pt = layout(metrics(tt2, null));
        plan = pt;
        if (pt.bottom <= footTop - MIN_END) break;
      }
    }
    if (plan.bottom > footTop - 6) plan = layout(plan.m, true);
    var m = plan.m;

    /* ---- header (official circular logo /logo.png · vector fallback on load failure) ---- */
    var logoSize = 38, logoX = PAD, logoY = 33;
    var logoDrawn = drawLogoMark(ctx, logoX, logoY, logoSize);
    if (!logoDrawn) {
      rr(ctx, PAD, 36, 34, 34, 9); ctx.fillStyle = '#FACC15'; ctx.fill();
      ctx.fillStyle = '#1F1600';
      rr(ctx, PAD + 5, 55, 5, 10, 1.5); ctx.fill(); rr(ctx, PAD + 14.5, 48, 5, 17, 1.5); ctx.fill(); rr(ctx, PAD + 24, 41, 5, 24, 1.5); ctx.fill();
    }
    var brandX = PAD + logoSize + 10;
    ctx.textAlign = 'left'; ctx.fillStyle = '#1E293B'; ctx.font = '900 25px ' + FONT;
    ctx.fillText('STOCKTIER', brandX, 63);
    var wStock = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#A16207'; ctx.font = '900 17px ' + MONO;
    spaced(ctx, 'ETF', brandX + wStock + 12, 62, 2.5);
    ctx.textAlign = 'right'; ctx.fillStyle = '#475569'; ctx.font = '700 22px ' + MONO;
    ctx.fillText((cur === 'KRW' ? 'KR' : 'US') + ' · ' + item.ticker, W - PAD, 63);
    ctx.strokeStyle = '#E2DDD2'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, 88); ctx.lineTo(W - PAD, 88); ctx.stroke();

    /* ---- right rail: 3D grade badge + thick score ring ---- */
    var bs = m.bs, bx = plan.rx, by = m.by;
    ctx.save(); ctx.shadowColor = gc.glow; ctx.shadowBlur = 36; ctx.shadowOffsetY = 10;
    rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = gc.l2; ctx.fill(); ctx.restore();
    var bgr = ctx.createLinearGradient(bx, by, bx + bs, by + bs);
    bgr.addColorStop(0, gc.l1); bgr.addColorStop(.55, gc.l2); bgr.addColorStop(1, rbHexA(gc.c, 0.22));
    rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = bgr; ctx.fill();
    var hgr = ctx.createRadialGradient(bx + bs * 0.3, by + bs * 0.02, 4, bx + bs * 0.3, by + bs * 0.02, bs * 0.95);
    hgr.addColorStop(0, 'rgba(255,255,255,.95)'); hgr.addColorStop(.42, 'rgba(255,255,255,.35)'); hgr.addColorStop(1, 'rgba(255,255,255,0)');
    rr(ctx, bx, by, bs, bs, m.bRad); ctx.fillStyle = hgr; ctx.fill();
    rr(ctx, bx + 2, by + 2, bs - 4, bs - 4, m.bRad - 2); ctx.strokeStyle = gc.c; ctx.lineWidth = 3.2; ctx.stroke();
    var lg = ctx.createLinearGradient(0, by + 16, 0, by + bs - 18);
    lg.addColorStop(0, gc.b); lg.addColorStop(.46, gc.c); lg.addColorStop(1, gc.d);
    ctx.save(); ctx.textAlign = 'center'; ctx.font = '900 ' + m.gradeFs + 'px ' + FONT; ctx.shadowColor = gc.glow; ctx.shadowBlur = 16; ctx.fillStyle = lg;
    ctx.fillText(item.grade, bx + bs / 2, by + bs - Math.round(bs * 0.21)); ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = gc.d; ctx.font = '800 ' + m.tierFs + 'px ' + MONO;
    spaced(ctx, 'TIER', bx + bs / 2 - Math.round(m.tierFs * 1.35), by + bs - Math.round(bs * 0.08), m.tierGap);

    var cx = plan.cx, cy = by + bs / 2, GR = m.GR;
    ctx.lineWidth = m.ring; ctx.lineCap = 'butt'; ctx.strokeStyle = '#E2DDD2';
    ctx.beginPath(); ctx.arc(cx, cy, GR, 0, Math.PI * 2); ctx.stroke();
    var frac = Math.max(0, Math.min(100, item.score)) / 100;
    ctx.save(); ctx.shadowColor = gc.glow; ctx.shadowBlur = 12; ctx.strokeStyle = gc.c; ctx.lineCap = 'round'; ctx.lineWidth = m.ring;
    if (frac > 0) { ctx.beginPath(); ctx.arc(cx, cy, GR, -Math.PI / 2, -Math.PI / 2 + frac * Math.PI * 2); ctx.stroke(); }
    ctx.restore();
    var scoreY = cy + Math.round(m.scoreFs * 0.21);
    ctx.textAlign = 'center'; ctx.fillStyle = '#1E293B'; ctx.font = '800 ' + m.scoreFs + 'px ' + MONO; ctx.fillText(scoreTxt, cx, scoreY);
    ctx.fillStyle = '#6E7A8A'; ctx.font = '700 ' + m.capFs + 'px ' + MONO; ctx.fillText('/ 100', cx, scoreY + Math.round(m.capFs * 1.3));
    ctx.textAlign = 'right'; ctx.fillStyle = '#6E7A8A'; ctx.font = '700 ' + m.asOfFs + 'px ' + MONO;
    ctx.fillText(tt('as_of') + ' ' + fmtDate(item.base_date), W - PAD, plan.asOfY);

    /* ---- left column ---- */
    var lx = PAD;
    ctx.textAlign = 'left'; ctx.fillStyle = '#1E293B';
    ctx.font = '900 ' + plan.nameSize + 'px ' + FONT; ctx.fillText(nameTxt, lx, m.nameY);
    var twName = ctx.measureText(nameTxt).width;
    if (isKr) {
      /* KR ETF: 종목명 크게 진하게 + 6자리 종목코드를 아래에 작고 연하게 */
      ctx.fillStyle = '#6E7A8A'; ctx.font = '700 ' + m.codeFs + 'px ' + MONO;
      ctx.fillText(codeTxt, lx, m.nameY + m.codeGap);
    } else {
      var nameRoom = plan.lw - twName - 18;
      if (nameRoom > 90 && longName) {
        var lnFit = fitEllipsis(ctx, longName, '700', 23, FONT, nameRoom);
        ctx.fillStyle = '#475569'; ctx.font = '700 ' + lnFit.fs + 'px ' + FONT;
        ctx.fillText(lnFit.text, lx + twName + 18, m.nameY - 6);
      }
    }
    plan.pillPos.forEach(function (q) { drawPill(ctx, q.x, q.y, q.p[0], q.p[1], q.p[2], q.p[3], m.pillFs, m.pillH, plan.pillPad); });
    ctx.textAlign = 'left'; ctx.fillStyle = '#1E293B';
    var priceTxt = fmtPrice(item.close, cur, dec);
    ctx.font = '900 ' + m.priceFs + 'px ' + MONO; ctx.fillText(priceTxt, lx, plan.priceY);
    var pw = ctx.measureText(priceTxt).width;
    var chgV = Number(item.change_pct);
    var upCol = (lang === 'en') ? '#16A34A' : '#E11D48';
    var dnCol = (lang === 'en') ? '#DC2626' : '#2563EB';
    ctx.font = '800 ' + m.chgFs + 'px ' + FONT;
    ctx.fillStyle = chgV > 0 ? upCol : (chgV < 0 ? dnCol : '#6E7A8A');
    ctx.fillText((chgV > 0 ? '▲' : (chgV < 0 ? '▼' : '')) + ' ' + fmtPct(chgV), lx + pw + 14, plan.priceY - Math.round(m.priceFs * 0.06));
    ctx.fillStyle = '#475569'; ctx.font = '600 ' + m.prevFs + 'px ' + FONT;
    if (item.prev_close != null) {
      var chgAbs = item.change == null ? null : Number(item.change);
      var chgStr = chgAbs == null ? '' : (' (' + (chgAbs > 0 ? '+' : (chgAbs < 0 ? '-' : '')) + fmtPrice(Math.abs(chgAbs), cur, dec) + ')');
      ctx.fillText(tt('prev_close') + ' ' + fmtPrice(item.prev_close, cur, dec) + chgStr, lx, plan.prevY);
    }

    var topEnd = plan.topEnd;
    ctx.strokeStyle = '#E2DDD2'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, topEnd); ctx.lineTo(W - PAD, topEnd); ctx.stroke();

    /* ---- reference range bar ---- */
    drawRangeBar(ctx, item, gc, plan, m, W, PAD, innerW, tt);
    ctx.textAlign = 'left';
    ctx.fillStyle = '#475569'; ctx.font = '600 ' + plan.noteSize + 'px ' + FONT;
    (plan.noteLines || [tt('rb_info')]).forEach(function (ln, li) { ctx.fillText(ln, PAD, plan.noteY + li * plan.noteLineH); });

    /* ---- 5 unified score bars ---- */
    var unisDraw = (unis || []).map(function (u) { return (item.benchmark_self && u.key === 'rs') ? { key: 'rs', self: true } : u; });
    drawUnifiedSection(ctx, m, plan, unisDraw, gc, W, PAD, innerW, tt);

    /* ---- key points ---- */
    ctx.fillStyle = '#6E7A8A'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO; spaced(ctx, tt('sec_points'), PAD, plan.pointsHeadY, 2);
    plan.points.forEach(function (pt) {
      ctx.textAlign = 'left';
      ctx.font = '900 ' + m.pointFs + 'px ' + FONT; ctx.fillStyle = gc.c;
      ctx.fillText(pt.tag, PAD, pt.y + m.pointFs);
      ctx.fillStyle = '#334155'; ctx.font = '500 ' + m.pointFs + 'px ' + FONT;
      for (var li = 0; li < pt.lines.length; li++) ctx.fillText(pt.lines[li], PAD + pt.tagW, pt.y + m.pointFs + li * m.pointLh);
    });
    ctx.textAlign = 'left';

    /* ---- footer ---- */
    ctx.strokeStyle = '#E2DDD2'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(PAD, footTop + 2); ctx.lineTo(W - PAD, footTop + 2); ctx.stroke();
    ctx.fillStyle = '#6E7A8A'; ctx.font = '500 17px ' + FONT;
    var disc = wrapLines(ctx, tt('card_disc'), innerW);
    disc.slice(0, 2).forEach(function (ln, i) { ctx.fillText(ln, PAD, footTop + 28 + i * 22); });
    ctx.font = '800 16px ' + MONO;
    ctx.textAlign = 'left'; ctx.fillStyle = '#1E293B'; ctx.fillText('STOCKTIER', PAD, H - 36);
    var wb = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#A16207'; ctx.fillText('ETF', PAD + wb + 8, H - 36);
    var wg = ctx.measureText('ETF').width;
    ctx.fillStyle = '#6E7A8A'; ctx.fillText(' · stocktierglobal.com/etf · X @Stocktierglobal', PAD + wb + wg + 8, H - 36);
    ctx.fillStyle = '#6E7A8A'; ctx.textAlign = 'right'; ctx.fillText(tt('as_of') + ' ' + fmtDate(item.base_date), W - PAD, H - 36);
    ctx.textAlign = 'left';
    ctx.restore();
    /* singleBorder: one clean rounded grade-coloured border (no double line, no outer glow) */
    rr(ctx, CARD.x + 3.5, CARD.y + 3.5, CARD.w - 7, CARD.h - 7, CARD.r - 4);
    ctx.lineWidth = 7; ctx.strokeStyle = gc.c; ctx.stroke();
    return cv;
  }

  /* ================= toast / ga ================= */
  var toastTimer = null;
  function toast(msg) {
    var el = document.getElementById('etfToast');
    if (!el) { el = document.createElement('div'); el.id = 'etfToast'; el.className = 'toast'; document.body.appendChild(el); }
    el.textContent = msg; el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200);
  }
  function gtagEvent(name, params) {
    try { if (window.gtag) window.gtag('event', name, params || {}); } catch (e) {}
  }
  function wireLangButtons() {
    var bs = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < bs.length; i++) {
      if (bs[i]._wl) continue; bs[i]._wl = 1;
      bs[i].addEventListener('click', function () { applyLang(this.getAttribute('data-set-lang')); });
    }
  }

  /* ================= watchlist — localStorage 'etf_watch' ("MARKET:TICKER" list, device only, no sign-up) ================= */
  var WATCH_KEY = 'etf_watch';
  function readWatch() {
    try {
      var a = JSON.parse(localStorage.getItem(WATCH_KEY) || '[]');
      return Object.prototype.toString.call(a) === '[object Array]' ? a : [];
    } catch (e) { return []; }
  }
  function saveWatch(a) { try { localStorage.setItem(WATCH_KEY, JSON.stringify(a)); } catch (e) {} }
  function watchKeyOf(s) { return String(s.market || '').toUpperCase() + ':' + s.ticker; }

  /* ================= home app ================= */
  var HOME = null;
  var TAB_LABELS = { US: 'US', KR: 'KR', JP: 'JP', HK: 'HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', EU: 'EU', ID: 'ID' };
  function gRank(g) { return ({ S: 3, A: 2, B: 1, C: 0 })[g] || 0; }
  /* today's new track-record entries (data/tr_new.json) — shown as the thin shortcut banner + 🎯 tile badge */
  var TR_NEW = null;
  function loadTrNew(cb) {
    fetch('data/tr_new.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('http'); return r.json(); })
      .then(function (j) { var ks = {}; ((j && j.keys) || []).forEach(function (k) { ks[k] = 1; }); TR_NEW = { date: (j && j.date) || '', n: (j && j.n) || 0, keys: ks }; cb && cb(); })
      .catch(function () { TR_NEW = { date: '', n: 0, keys: {} }; cb && cb(); });
  }
  function isTrNew(s) {
    if (!TR_NEW || !TR_NEW.keys) return false;
    return !!(s && (TR_NEW.keys[String(s.market).toUpperCase() + ':' + s.ticker]));
  }
  function renderTrShortcut() {
    var el = document.getElementById('trShortcut'); if (!el) return;
    if (!TR_NEW) { el.hidden = true; return; }
    var n = Number(TR_NEW.n || 0);
    el.hidden = false;
    el.innerHTML = '<span class="trs-dot" aria-hidden="true"></span><span class="trs-txt">' + esc(t('tr_short', { n: n })) + '</span><span class="trs-go">' + esc(t('tr_short_go')) + ' ›</span>';
  }
  function initHome() {
    HOME = { data: {}, boot: cfg(), state: { market: 'US', grade: 'all', group: 'all', q: '', sort: 'aum', watchOnly: false, watchLoading: false }, loadToken: 0, watchToken: 0, watch: {} };
    (function () { var a = readWatch(); for (var i = 0; i < a.length; i++) HOME.watch[a[i]] = 1; })();
    try {
      var act = cfg().active || ['US', 'KR'];
      var qm = new URLSearchParams(location.search).get('market');
      var qmu = qm ? String(qm).toUpperCase() : '';
      if (qmu && act.indexOf(qmu) >= 0) HOME.state.market = qmu;
      else { var sm = String(localStorage.getItem('etf_market') || '').toUpperCase(); if (act.indexOf(sm) >= 0) HOME.state.market = sm; }
    } catch (e) {}
    var $ = function (id) { return document.getElementById(id); };
    var qEl = $('etfQ'), sortEl = $('etfSort'), clearBtn = $('searchClear');
    /* 드로어 검색 → /etf/?q=… 진입 시 검색어를 그대로 받아 목록을 필터한다 */
    try {
      var qq = new URLSearchParams(location.search).get('q');
      if (qq) { HOME.state.q = qq; if (qEl) qEl.value = qq; if (clearBtn) clearBtn.classList.add('show'); }
    } catch (e) {}
    if (qEl) qEl.addEventListener('input', function () {
      HOME.state.q = this.value || '';
      if (HOME.state.watchOnly && HOME.state.q.trim()) { HOME.state.watchOnly = false; renderChips(); renderGroupChips(); }
      if (clearBtn) clearBtn.classList.toggle('show', !!HOME.state.q);
      renderList();
    });
    if (clearBtn) clearBtn.addEventListener('click', function () {
      if (qEl) { qEl.value = ''; qEl.focus(); }
      HOME.state.q = ''; clearBtn.classList.remove('show'); renderList();
    });
    if (sortEl) sortEl.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-sort]'); if (!b) return;
      var v = b.getAttribute('data-sort'); if (v === HOME.state.sort) return;
      HOME.state.sort = v; renderSortSwitch(); renderList();
      gtagEvent('sort_change', { sort: v });
    });
    var seg = $('gradeSeg');
    if (seg) seg.addEventListener('click', function (ev) {
      var wb = ev.target.closest ? ev.target.closest('[data-watch]') : null;
      if (wb) { toggleWatchMode(); return; }
      var b = ev.target.closest('[data-grade]'); if (!b) return;
      HOME.state.grade = b.getAttribute('data-grade'); renderChips(); renderList();
    });
    var gridEl = $('grid');
    if (gridEl) gridEl.addEventListener('click', function (ev) {
      var sb = ev.target.closest ? ev.target.closest('.tile-star') : null;
      if (!sb) return;
      ev.preventDefault(); ev.stopPropagation();
      toggleHomeWatch(sb.getAttribute('data-mk'), sb.getAttribute('data-ticker'));
    });
    wireLangButtons();
    document.addEventListener('etf-lang', function () {
      renderHomeChrome();
      if (HOME.data[HOME.state.market]) renderMarket();
    });
    stashEtfPrerender();
    renderHomeChrome();
    loadMarket(HOME.state.market, true);
    loadTrNew(function () { renderTrShortcut(); if (HOME.data[HOME.state.market]) renderList(); });
  }
  /* ---------- watchlist helpers (board: one list across markets, same 'etf_watch' list as the detail star) ---------- */
  function watchCount() { return Object.keys(HOME.watch || {}).length; }
  function homeWatchStocks() {
    var out = [], seen = HOME.watch || {}, mks = Object.keys(HOME.data || {});
    for (var i = 0; i < mks.length; i++) {
      var ss = (HOME.data[mks[i]] || {}).stocks || [];
      for (var j = 0; j < ss.length; j++) if (seen[watchKeyOf(ss[j])]) out.push(ss[j]);
    }
    return out;
  }
  function homeActiveStocks() {
    if (HOME.state.watchOnly) return homeWatchStocks();
    var d = HOME.data[HOME.state.market];
    return (d && d.stocks) || [];
  }
  function watchResultText(n) {
    var k = (n === 1 && (I18N[LANG] || {}).watch_count1) ? 'watch_count1' : 'watch_count';
    return t(k, { n: n });
  }
  function ensureWatchData() {
    var need = {}, arr = readWatch();
    for (var i = 0; i < arr.length; i++) {
      var mk = String(arr[i] || '').split(':')[0];
      if (/^[A-Z]{2}$/.test(mk) && !HOME.data[mk]) need[mk] = 1;
    }
    var mks = Object.keys(need);
    if (!mks.length) { HOME.state.watchLoading = false; return Promise.resolve(); }
    var token = ++HOME.watchToken;
    HOME.state.watchLoading = true;
    return Promise.all(mks.map(function (mk) {
      return fetch('data/' + mk.toLowerCase() + '_latest.json', { cache: 'no-cache' })
        .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
        .then(function (d) { if (token === HOME.watchToken) HOME.data[mk] = d; })
        .catch(function () {});
    })).then(function () { if (token === HOME.watchToken) HOME.state.watchLoading = false; });
  }
  function refreshStarButtons(mk, tk, on) {
    var sel = '.tile-star[data-wk="' + String(mk + ':' + tk).replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '"]';
    var els = document.querySelectorAll(sel);
    for (var i = 0; i < els.length; i++) {
      els[i].classList.toggle('on', on);
      els[i].setAttribute('aria-pressed', on ? 'true' : 'false');
      els[i].textContent = on ? '★' : '☆';
    }
  }
  function toggleHomeWatch(mk, tk) {
    if (!mk || !tk) return;
    var k = mk + ':' + tk, arr = readWatch(), i = arr.indexOf(k), on = i < 0;
    if (on) arr.push(k); else arr.splice(i, 1);
    saveWatch(arr);
    HOME.watch = {};
    for (var j = 0; j < arr.length; j++) HOME.watch[arr[j]] = 1;
    refreshStarButtons(mk, tk, on);
    toast(t(on ? 'watch_on' : 'watch_off'));
    gtagEvent('watch_toggle', { ticker: tk, market: mk, on: on });
    if (HOME.state.watchOnly) { renderChips(); renderGroupChips(); renderList(); }
    else renderChips();
  }
  function toggleWatchMode() {
    var st = HOME.state;
    if (st.watchOnly) {
      st.watchOnly = false; st.watchLoading = false;
      renderChips(); renderGroupChips(); renderList(); return;
    }
    st.watchOnly = true;
    if (st.q) {
      st.q = '';
      var qEl = document.getElementById('etfQ'); if (qEl) qEl.value = '';
      var sc = document.getElementById('searchClear'); if (sc) sc.classList.remove('show');
    }
    renderChips(); renderGroupChips(); renderList();
    gtagEvent('watchlist_open', { n: watchCount() });
    ensureWatchData().then(function () {
      if (!HOME.state.watchOnly) return;
      renderChips(); renderGroupChips(); renderList();
    });
  }
  function renderChips() {
    var seg = document.getElementById('gradeSeg'); if (!seg) return;
    var stocks = homeActiveStocks();
    var counts = { all: stocks.length, S: 0, A: 0, B: 0, C: 0 };
    stocks.forEach(function (s) { if (counts[s.grade] != null) counts[s.grade]++; });
    var gs = ['all', 'S', 'A', 'B', 'C'];
    var wOn = !!HOME.state.watchOnly, wN = watchCount();
    var watchChip = '<button type="button" class="chip watch" data-watch="1" aria-pressed="' + (wOn ? 'true' : 'false') + '" aria-label="' + esc(t('watch') + ' (' + wN + ')')
      + '"><span class="star" aria-hidden="true">' + (wOn ? '★' : '☆') + '</span>' + esc(t('watch')) + ' <span class="n">' + wN + '</span></button>';
    seg.innerHTML = watchChip + gs.map(function (g) {
      var on = HOME.state.grade === g;
      return '<button type="button" class="chip' + (g !== 'all' ? ' g-' + g : '') + '" data-grade="' + g + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
        (g !== 'all' ? '<span class="dot" aria-hidden="true"></span>' : '') + esc(g === 'all' ? t('grade_all') : g) + ' <span class="n">' + counts[g] + '</span></button>';
    }).join('');
  }
  /* asset-class chips — current market counts in board mode; counts of saved ETFs across markets in watchlist mode */
  function renderGroupChips() {
    var gcEl = document.getElementById('grpChips'); if (!gcEl) return;
    var d = HOME.data[HOME.state.market];
    var meta = (d && d.meta) || {};
    var counts = meta.group_counts || {};
    var stocks = homeActiveStocks();
    var cnt = {};
    stocks.forEach(function (s) { cnt[s.group] = (cnt[s.group] || 0) + 1; });
    var groups;
    if (HOME.state.watchOnly) {
      var seenG = {}; groups = [];
      Object.keys(counts).forEach(function (g) { if (cnt[g]) { seenG[g] = 1; groups.push(g); } });
      Object.keys(cnt).forEach(function (g) { if (!seenG[g]) { seenG[g] = 1; groups.push(g); } });
    } else {
      groups = Object.keys(counts);
    }
    if (HOME.state.group !== 'all' && groups.indexOf(HOME.state.group) < 0) HOME.state.group = 'all';
    var html = '<button type="button" class="grp-chip" data-group="all" aria-pressed="' + (HOME.state.group === 'all' ? 'true' : 'false') + '"><span>' + esc(t('grp_all')) + '</span><span class="cnt">' + stocks.length + '</span></button>';
    groups.forEach(function (g) {
      var n = HOME.state.watchOnly ? (cnt[g] || 0) : (counts[g] || 0);
      html += '<button type="button" class="grp-chip" data-group="' + esc(g) + '" aria-pressed="' + (HOME.state.group === g ? 'true' : 'false') + '"><span>' + esc(groupLabel(g)) + '</span><span class="cnt">' + n + '</span></button>';
    });
    gcEl.innerHTML = html;
    var btns = gcEl.querySelectorAll('[data-group]');
    for (var i = 0; i < btns.length; i++) btns[i].addEventListener('click', function () { HOME.state.group = this.getAttribute('data-group'); renderGroupChips(); renderList(); });
  }
  function renderHomeChrome() {
    var $ = function (id) { return document.getElementById(id); };
    document.title = t('hero_title') + ' — StockTier ETF';
    var set = function (id, txt) { var e = $(id); if (e) e.textContent = txt; };
    // as-of line
    var d = HOME.data[HOME.state.market] ? HOME.data[HOME.state.market].meta : null;
    set('asOf', d ? t('asof', { d: fmtDate(d.base_date), t: (LANG === 'en' ? enStamp(d.generated_label || '') : (d.generated_label || '').replace(' KST', '')) }) : '');
    etfDelayBadge(HOME.state.market, d);
    // static labels
    if ($('etfQ')) {
      $('etfQ').placeholder = t('search_ph'); $('etfQ').setAttribute('aria-label', t('search_ph'));
    }
    if ($('searchClear')) $('searchClear').setAttribute('aria-label', t('search_clear'));
    if ($('etfSort')) $('etfSort').setAttribute('aria-label', t('x_sort'));
    // country switch v2 (US · KR 직접 노출 + 나머지 ▾ 드롭다운)
    var tabsEl = $('mkTabs');
    if (tabsEl) {
      var boot = cfg();
      var tabs = boot.tabs || ['US', 'AU', 'CA', 'HK', 'EU', 'ID', 'IN', 'JP', 'KR', 'TW'];
      var active = boot.active || ['US', 'KR'];
      var mnames = boot.marketNames || {};
      var mlabel = function (mk) { var mn = mnames[mk] || {}; return mn[LANG] || mn.en || (TAB_LABELS[mk] || mk); };
      var pickMarket = function (mk) {
        if (mk === HOME.state.market && !HOME.state.watchOnly) return;
        HOME.state.market = mk; HOME.state.grade = 'all'; HOME.state.group = 'all'; HOME.state.q = ''; HOME.state.watchOnly = false; HOME.state.watchLoading = false; if ($('etfQ')) $('etfQ').value = '';
        if ($('searchClear')) $('searchClear').classList.remove('show');
        try { localStorage.setItem('etf_market', mk); history.replaceState(null, '', location.pathname + '?market=' + mk.toLowerCase()); } catch (e) {}
        gtagEvent('switch_market', { market: mk });
        renderHomeChrome();
        loadMarket(mk, false);
      };
      /* 언어별 앞줄 시장: EN = US 전용처럼(US만) · KO = KR·US · JA = JP·US · ZH = HK·US · ID = ID·US */
      var pinMap = { en: ['US'], ko: ['KR', 'US'], ja: ['JP', 'US'], zh: ['HK', 'US'], id: ['ID', 'US'] };
      var pinned = (pinMap[LANG] || pinMap.en).filter(function (k) { return tabs.indexOf(k) >= 0; });
      var rest = tabs.filter(function (k) { return pinned.indexOf(k) < 0; });
      var html = '';
      pinned.forEach(function (mk) {
        if (active.indexOf(mk) >= 0) html += '<button type="button" data-mk="' + mk + '" aria-pressed="' + (HOME.state.market === mk ? 'true' : 'false') + '" title="' + esc(mlabel(mk)) + '" aria-label="' + esc(mlabel(mk)) + '"><span class="flag" aria-hidden="true">' + flagHTML(mk) + '</span>' + esc(TAB_LABELS[mk] || mk) + '</button>';
        else html += '<button type="button" class="off" disabled aria-pressed="false" title="' + esc(t('tab_soon')) + '"><span class="flag" aria-hidden="true">' + flagHTML(mk) + '</span>' + esc(TAB_LABELS[mk] || mk) + '</button>';
      });
      if (rest.length) {
        var activeRest = rest.filter(function (k) { return active.indexOf(k) >= 0; });
        var curHidden = rest.indexOf(HOME.state.market) >= 0;
        var moreTxt = t('more_markets');
        var moreWord = t('more_word');
        html += '<details class="country-more' + (curHidden ? ' active' : '') + '"><summary class="country-more-btn" aria-haspopup="true" aria-label="' + esc(moreTxt) + '" title="' + esc(moreTxt) + '">' +
          '<span class="cm-main" aria-hidden="true">' + (moreWord ? '<span class="cm-word">' + esc(moreWord) + '</span>' : '<span class="cm-plus">+' + activeRest.length + '</span>') + '</span>' +
          '<span class="cm-cur" aria-hidden="true"><span class="flag">' + flagHTML(HOME.state.market) + '</span><span class="cm-code">' + esc(TAB_LABELS[HOME.state.market] || HOME.state.market) + '</span></span>' +
          '<span class="cm-caret" aria-hidden="true">▾</span></summary>' +
          '<div class="country-more-menu" role="group" aria-label="' + esc(moreTxt) + '">';
        rest.forEach(function (mk) {
          if (active.indexOf(mk) >= 0) html += '<button type="button" data-mk="' + mk + '" aria-pressed="' + (HOME.state.market === mk ? 'true' : 'false') + '" title="' + esc(mlabel(mk)) + '" aria-label="' + esc(mlabel(mk)) + '"><span class="cm-flag" aria-hidden="true">' + flagHTML(mk) + '</span><span class="cm-code">' + esc(TAB_LABELS[mk] || mk) + '</span><span class="cm-name">' + esc(mlabel(mk)) + '</span></button>';
          else html += '<button type="button" class="off" disabled aria-pressed="false" title="' + esc(t('tab_soon')) + '"><span class="cm-flag" aria-hidden="true">' + flagHTML(mk) + '</span><span class="cm-code">' + esc(TAB_LABELS[mk] || mk) + '</span><span class="cm-name">' + esc(t('tab_soon')) + '</span></button>';
        });
        html += '</div></details>';
      }
      tabsEl.innerHTML = html;
      var btn = tabsEl.querySelectorAll('[data-mk]');
      for (var j = 0; j < btn.length; j++) btn[j].addEventListener('click', function () {
        var mk = this.getAttribute('data-mk');
        var dd = this.closest ? this.closest('.country-more') : null;
        if (dd) dd.removeAttribute('open');
        pickMarket(mk);
      });
      /* EN·기타 언어 + US → 상단 시장 바 숨김(모바일) / 비-US → 작은 [← Back to US] + 현재 시장 칩만 노출. KO 는 기존 바 유지. */
      var row2 = tabsEl.parentNode;
      if (row2 && row2.classList) {
        var mktClean = (LANG !== 'ko' && HOME.state.market === 'US');
        var mktCompact = (LANG !== 'ko' && HOME.state.market !== 'US');
        row2.classList.toggle('mkt-clean', mktClean);
        row2.classList.toggle('mkt-compact', mktCompact);
        var cbar = document.getElementById('mktCompactBar');
        if (!cbar) {
          cbar = document.createElement('div'); cbar.id = 'mktCompactBar'; cbar.className = 'mkt-compact-bar';
          var back = document.createElement('button'); back.type = 'button'; back.id = 'mktBackBtn'; back.className = 'mkt-back-btn';
          back.addEventListener('click', function () { pickMarket('US'); });
          var chip = document.createElement('span'); chip.id = 'mktCurChip'; chip.className = 'mkt-cur-chip';
          cbar.appendChild(back); cbar.appendChild(chip);
          row2.insertBefore(cbar, tabsEl);
        }
        var BACK_TXT = { en: '← Back to US', ko: '← US로', ja: '← USに戻る', zh: '← 返回US', id: '← Kembali ke US' };
        document.getElementById('mktBackBtn').textContent = BACK_TXT[LANG] || BACK_TXT.en;
        var curMk = HOME.state.market;
        var curNm = (mnames[curMk] || {})[LANG] || (mnames[curMk] || {}).en || mlabel(curMk);
        document.getElementById('mktCurChip').innerHTML = '<span class="flag" aria-hidden="true">' + flagHTML(curMk) + '</span><span class="mkt-cur-code">' + esc(TAB_LABELS[curMk] || curMk) + '</span><span class="mkt-cur-name">' + esc(curNm) + '</span>';
        cbar.hidden = !mktCompact;
      }
    }
    renderSortSwitch();
    renderChips();
    renderTrShortcut();
  }
  function renderSortSwitch() {
    var el = document.getElementById('etfSort'); if (!el) return;
    el.setAttribute('aria-label', t('x_sort'));
    var cur = HOME.state.sort;
    el.innerHTML = [['aum', 'sp_aum'], ['score', 'sp_score'], ['change', 'sp_change']].map(function (o) {
      return '<button type="button" class="sort-btn" data-sort="' + o[0] + '" aria-pressed="' + (cur === o[0] ? 'true' : 'false') + '">' + esc(t(o[1])) + '</button>';
    }).join('');
  }
  function loadMarket(mk, first) {
    if (HOME.data[mk]) { renderMarket(); return; }
    var grid = document.getElementById('grid');
    if (grid) grid.innerHTML = '<div class="loading"><img class="ld-logo" src="/logo.png" alt="" width="60" height="60" decoding="async"><span>' + esc(t('loading')) + '</span></div>';
    var token = ++HOME.loadToken;
    fetch('data/' + mk.toLowerCase() + '_latest.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
      .then(function (d) { HOME.data[mk] = d; if (token !== HOME.loadToken) return; renderHomeChrome(); renderMarket(); })
      .catch(function () { if (grid) grid.innerHTML = '<div class="empty-note">' + esc(t('load_err')) + '</div>'; });
  }
  function renderMarket() {
    var d = HOME.data[HOME.state.market]; if (!d) return;
    var $ = function (id) { return document.getElementById(id); };
    var meta = d.meta || {};
    // as-of
    var asOf = $('asOf');
    if (asOf) asOf.textContent = t('asof', { d: fmtDate(meta.base_date || ''), t: (LANG === 'en' ? enStamp(meta.generated_label || '') : (meta.generated_label || '').replace(' KST', '')) });
    etfDelayBadge(HOME.state.market, meta);
    // index bar (main site .index-bar / .index-box)
    var ix = $('idxGrid');
    if (ix) {
      var idxs = d.indices || [];
      ix.className = 'index-bar' + (idxs.length === 1 ? ' n1' : (idxs.length === 2 ? ' n2' : ''));
      ix.innerHTML = idxs.map(function (x) {
        var g = (x.grade === 'S' || x.grade === 'A' || x.grade === 'B' || x.grade === 'C') ? x.grade : null;
        var tip = (x.score != null ? Number(x.score).toFixed(1) + ' ' + t('pts') + ' · ' : '') + t('idx_grade');
        var gb = g ? '<span class="ix-grade ' + g + '" title="' + esc(tip) + '" aria-label="' + esc(tip) + '">' + g + '</span>' : '';
        var cp = x.change_pct;
        var chg = cp == null ? '' : '<span class="ix-chg ' + (cp > 0 ? 'up' : cp < 0 ? 'down' : 'flat') + '">' + (cp > 0 ? '▲' : cp < 0 ? '▼' : '') + ' ' + fmtPct(cp) + '</span>';
        return '<div class="index-box"><span class="ix-name-row"><span class="ix-name">' + esc(LANG === 'ko' ? (x.name_ko || x.name) : x.name) + '</span>' + gb + '</span>' +
          '<span class="ix-close">' + fmtNum(x.close, 2) + '</span>' + chg + '</div>';
      }).join('');
    }
    // group (asset class) chips
    renderGroupChips();
    // tier distribution strip (main site markup)
    var db = $('distBox');
    if (db) {
      var dd2 = meta.distribution || {};
      var tot = 0; ['S', 'A', 'B', 'C'].forEach(function (g) { tot += Number(dd2[g] || 0); });
      var bar = ['S', 'A', 'B', 'C'].map(function (g) { var n = Number(dd2[g] || 0); return (tot && n) ? '<i class="dg-' + g + '" style="width:' + (n / tot * 100).toFixed(2) + '%"></i>' : ''; }).join('');
      var leg = ['S', 'A', 'B', 'C'].map(function (g) { var n = Number(dd2[g] || 0); return '<span class="dg-' + g + '"><b>' + g + '</b> ' + n + (tot ? ' <em>' + Math.round(n / tot * 100) + '%</em>' : '') + '</span>'; }).join('');
      db.innerHTML = '<span class="dist-lab">' + esc(t('dist_title')) + '</span><span class="dist-bar" aria-hidden="true">' + bar + '</span><span class="dist-cnts">' + leg + '</span>';
    }
    // market breadth note — 0 S-tier or C share >= 70% (explains fixed cut-offs, not a data error)
    var nb = $('breadthNote');
    if (nb) {
      var ddn = meta.distribution || {};
      var nS = Number(ddn.S || 0), nC = Number(ddn.C || 0);
      var totN = nS + Number(ddn.A || 0) + Number(ddn.B || 0) + nC;
      if (totN && (nS === 0 || nC / totN >= 0.7)) {
        nb.textContent = t('breadth_note', { s: nS, c: nC, n: totN, pct: Math.round(nC / totN * 100) });
        nb.hidden = false;
      } else { nb.hidden = true; nb.textContent = ''; }
    }
    // tier movers (main site .movers / .mrow / .mchip)
    var mb = $('moversBox');
    if (mb) {
      var mv = d.tier_movers || [];
      var up = mv.filter(function (x) { return x.direction === 'up'; }).length, down = mv.length - up;
      var head = '<div class="section-head" title="' + esc(t('movers_sub')) + '"><h2>' + esc(t('movers_title')) + '</h2><span class="sub">' + esc(t('movers_short')) + '</span>' +
        '<span class="cnt">' + (mv.length ? '▲ ' + esc(t('movers_up')) + ' <b>' + up + '</b> · ▼ ' + esc(t('movers_down')) + ' <i>' + down + '</i>' : '') + '</span></div>';
      if (!mv.length) mb.innerHTML = head + '<div class="movers-empty">' + esc(t('movers_empty')) + '</div>';
      else {
        var groups2 = [], map = {};
        mv.forEach(function (x) {
          var key = x.direction + ':' + x.prev_tier + '>' + x.tier;
          if (!map[key]) { map[key] = { key: key, direction: x.direction, from: x.prev_tier, to: x.tier, items: [] }; groups2.push(map[key]); }
          map[key].items.push(x);
        });
        groups2.forEach(function (g) { g.items.sort(function (a, b) { return (b.score_delta || 0) - (a.score_delta || 0) || (a.ticker < b.ticker ? -1 : 1); }); });
        groups2.sort(function (a, b) {
          if (a.direction !== b.direction) return a.direction === 'up' ? -1 : 1;
          if (a.direction === 'up') { if (gRank(b.to) !== gRank(a.to)) return gRank(b.to) - gRank(a.to); return gRank(a.from) - gRank(b.from); }
          if (gRank(b.from) !== gRank(a.from)) return gRank(b.from) - gRank(a.from);
          return gRank(b.to) - gRank(a.to);
        });
        /* 첫 화면 압축 — 대표 1~2줄(S·A 주요 변동 최대 8개 칩)만 보이고 나머지는 '전체 N개 변동 보기 ▾' 로 접어 둔다 */
        if (HOME.state.moversOpen == null) HOME.state.moversOpen = false;
        var MAXF = 8, fidx = 0, featured = {};
        groups2.forEach(function (g) {
          var sa = g.from === 'S' || g.from === 'A' || g.to === 'S' || g.to === 'A';
          if (!sa) return;
          var take = [];
          g.items.forEach(function (x) { if (fidx < MAXF) { take.push(x); fidx++; } });
          if (take.length) featured[g.key] = take;
        });
        if (!fidx) {
          groups2.forEach(function (g) {
            var take = [];
            g.items.forEach(function (x) { if (fidx < MAXF) { take.push(x); fidx++; } });
            if (take.length) featured[g.key] = take;
          });
        }
        var restN = mv.length - fidx, movOpen = !!HOME.state.moversOpen;
        var isKrMk = HOME.state.market === 'KR';
        function mchipHtml(x) {
          var href = HOME.state.market.toLowerCase() + '/' + encodeURIComponent(x.ticker) + '/';
          var tip = (isKrMk ? (x.name + ' (' + x.ticker + ')') : (x.ticker + ' · ' + x.name)) + ' · ' + x.prev_tier + '→' + x.tier;
          var lab = isKrMk ? '<b class="mc-name">' + esc(moverName(x, 'KR')) + '</b>' : '<b>' + esc(x.ticker) + '</b>';
          return '<a class="mchip' + (isKrMk ? ' kr' : '') + '" href="' + href + '" title="' + esc(tip) + '">' + lab + '</a>';
        }
        var rows = groups2.map(function (g) {
          var u = g.direction === 'up';
          var f = featured[g.key] || [];
          var r = g.items.slice(f.length);
          var lab = '<span class="mrow-lab"><i class="ar" aria-hidden="true">' + (u ? '▲' : '▼') + '</i><b class="gt ' + g.from + '">' + g.from + '</b><span class="to" aria-hidden="true">→</span><b class="gt ' + g.to + '">' + g.to + '</b></span>';
          if (!f.length) {
            return '<div class="mrow mrow-rest ' + g.direction + '"' + (movOpen ? '' : ' hidden') + '>' + lab + '<span class="mrow-chips">' + r.map(mchipHtml).join('') + '</span></div>';
          }
          var rchips = r.length ? '<span class="mrow-more"' + (movOpen ? '' : ' hidden') + '>' + r.map(mchipHtml).join('') + '</span>' : '';
          return '<div class="mrow ' + g.direction + '">' + lab + '<span class="mrow-chips">' + f.map(mchipHtml).join('') + rchips + '</span></div>';
        }).join('');
        var toggle = restN ? '<button class="movers-toggle" id="moversToggle" type="button" aria-expanded="' + (movOpen ? 'true' : 'false') + '" aria-controls="moversBox">' +
          esc(t(movOpen ? 'movers_show_less' : 'movers_show_all', { n: mv.length })) + '</button>' : '';
        mb.innerHTML = head + '<div class="movers" id="moversBox">' + rows + '</div>' + toggle;
        var tgl = document.getElementById('moversToggle');
        if (tgl) tgl.addEventListener('click', function () {
          HOME.state.moversOpen = !HOME.state.moversOpen;
          var on = !!HOME.state.moversOpen;
          var box = document.getElementById('moversBox');
          if (box) {
            var more = box.querySelectorAll('.mrow-more, .mrow-rest');
            for (var k = 0; k < more.length; k++) more[k].hidden = !on;
          }
          tgl.setAttribute('aria-expanded', on ? 'true' : 'false');
          tgl.textContent = t(on ? 'movers_show_less' : 'movers_show_all', { n: mv.length });
        });
      }
    }
    renderChips();
    renderList();
  }
  function numOr(v, d) { var n = parseFloat(v); return isFinite(n) ? n : d; }
  /* 정렬: [순자산] 기본 = aum 숫자 내림차순(결측은 맨 뒤) · [점수] · [등락률] — 각 티어 섹션 안에서 적용 */
  function sortItems(list) {
    var k = HOME.state.sort || 'aum';
    return list.slice().sort(function (a, b) {
      if (k === 'change') return (numOr(b.change_pct, -1e9) - numOr(a.change_pct, -1e9)) || (numOr(b.score, 0) - numOr(a.score, 0)) || (numOr(b.aum, -1e9) - numOr(a.aum, -1e9)) || (a.ticker < b.ticker ? -1 : 1);
      if (k === 'aum') return (numOr(b.aum, -1e9) - numOr(a.aum, -1e9)) || (numOr(b.score, 0) - numOr(a.score, 0)) || (a.ticker < b.ticker ? -1 : 1);
      return (numOr(b.score, 0) - numOr(a.score, 0)) || (numOr(b.aum, -1e9) - numOr(a.aum, -1e9)) || (a.ticker < b.ticker ? -1 : 1);
    });
  }
  /* 정적 프리렌더(.prerender)는 JS 하이드레이션 뒤에도 DOM 에 남겨 둔다 — B·C 기본 접힘으로 정적 링크가 사라지지 않도록 <details> 색인으로 옮긴다 */
  function stashEtfPrerender() {
    var pr = document.getElementById('etfPrerender');
    if (!pr) return;
    var host = document.getElementById('seoIndex');
    if (!host) {
      host = document.createElement('details');
      host.id = 'seoIndex';
      host.className = 'seo-index';
      var sum = document.createElement('summary');
      sum.textContent = t('seo_index_title');
      host.appendChild(sum);
      var grid = document.getElementById('grid');
      var parent = (grid && grid.parentNode) || document.body;
      parent.insertBefore(host, grid ? grid.nextSibling : null);
    }
    if (pr.parentNode !== host) host.appendChild(pr);
  }
  function renderList() {
    var d = HOME.data[HOME.state.market]; if (!d) return;
    stashEtfPrerender();
    var st = HOME.state;
    document.body.classList.toggle('watch-mode', !!st.watchOnly);
    if (!st.open) st.open = { S: true, A: true, B: false, C: false };  /* 첫 화면 다이어트 — B·C 티어 섹션 기본 접힘 (헤더 클릭 시 즉시 펼침) */
    if (!st.emptyOpen) st.emptyOpen = {};
    var q = (st.q || '').trim().toLowerCase();
    var src = st.watchOnly ? homeWatchStocks() : (d.stocks || []);
    var list = src.filter(function (s) {
      if (st.grade !== 'all' && s.grade !== st.grade) return false;
      if (st.group !== 'all' && s.group !== st.group) return false;
      if (q && (s.ticker.toLowerCase().indexOf(q) < 0 && String(s.name).toLowerCase().indexOf(q) < 0 && String(dispName(s)).toLowerCase().indexOf(q) < 0 && String(catLabel(s.cat)).toLowerCase().indexOf(q) < 0)) return false;
      return true;
    });
    var rl = document.getElementById('resultLine');
    if (rl) {
      if (st.watchOnly) rl.textContent = watchResultText(list.length);
      else rl.textContent = (list.length === (d.stocks || []).length) ? t('result_all', { n: list.length }) : t('result_shown', { n: list.length });
    }
    var grid = document.getElementById('grid');
    if (!grid) return;
    if (!list.length) {
      if (st.watchOnly && st.watchLoading && watchCount() > 0) {
        grid.innerHTML = '<div class="loading"><img class="ld-logo" src="/logo.png" alt="" width="60" height="60" decoding="async"><span>' + esc(t('loading')) + '</span></div>';
        return;
      }
      var emptyKey = st.watchOnly ? (watchCount() === 0 ? 'watch_empty' : 'watch_no_result') : 'no_result';
      grid.innerHTML = '<div class="empty-note">' + esc(t(emptyKey)) + '</div>';
      return;
    }
    /* 본 사이트와 동일: S · A · B · C 등급 섹션 헤더(설명 1줄 + 종목 수 + 접기/펼치기) + 섹션 내 타일 그리드 */
    var chev = '<span class="chev" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span>';
    var html = '';
    ['S', 'A', 'B', 'C'].forEach(function (g) {
      if (st.grade !== 'all' && st.grade !== g) return;
      var items = sortItems(list.filter(function (s) { return s.grade === g; }));
      var zero = !items.length;
      if (st.watchOnly && zero) return;  /* watchlist: omit empty tier sections (main board list-mode pattern) */
      var isOpen = zero ? !!st.emptyOpen[g] : !!st.open[g];
      var body = zero
        ? '<div class="tier-body"' + (isOpen ? '' : ' hidden') + '><div class="tier-empty">' + esc(t(g === 'S' ? 'tier_S_empty' : 'tier_empty', { g: g })) + '</div></div>'
        : '<div class="tier-body"' + (isOpen ? '' : ' hidden') + '><div class="tiles">' + items.map(cardHTML).join('') + '</div></div>';
      html += '<section class="tier' + (zero ? ' is-zero' : '') + '" data-grade="' + g + '">' +
        '<button class="tier-head" type="button" data-tier="' + g + '" aria-expanded="' + (isOpen ? 'true' : 'false') + '">' +
        '<span class="grade-badge ' + g + '">' + g + '</span>' +
        '<span class="tier-title"><b>' + esc(t('tier_' + g + '_title')) + '</b><small>' + esc(t('tier_' + g + '_desc')) + '</small></span>' +
        '<span class="tier-count"><b>' + items.length + '</b> ' + esc(t('cnt_names')) + '</span>' + chev + '</button>' + body + '</section>';
    });
    grid.innerHTML = html;
    var hs = grid.querySelectorAll('.tier-head');
    for (var i = 0; i < hs.length; i++) hs[i].addEventListener('click', function () {
      var g = this.getAttribute('data-tier');
      var zero = this.parentNode.classList.contains('is-zero');
      if (zero) st.emptyOpen[g] = !st.emptyOpen[g]; else st.open[g] = !st.open[g];
      var isOpen = zero ? !!st.emptyOpen[g] : !!st.open[g];
      this.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
      var body = this.parentNode.querySelector('.tier-body');
      if (body) body.hidden = !isOpen;
    });
  }
  function badgeShort(b) {
    var key = 'bs_' + b; var s = t(key);
    return s === key ? badgeLabel(b) : s;
  }
  function cardHTML(s) {
    var href = '/etf/' + String(s.market).toLowerCase() + '/' + encodeURIComponent(s.ticker) + '/';
    var chg = s.change_pct == null ? '' : '<span class="chg ' + (s.change_pct > 0 ? 'up' : s.change_pct < 0 ? 'down' : 'flat') + '">' + fmtPct(s.change_pct) + '</span>';
    /* 자산군 알약 제거 — 주의/상한 배지만 한 줄에 (레버리지는 1개 배지로 통합) */
    var bd = compactBadges(s.badges).map(function (b) { return '<span class="badge ' + badgeClass(b) + '">' + esc(badgeShort(b)) + '</span>'; }).join('');
    var fresh = isTrNew(s) ? '<span class="tk-new" title="' + esc(t('tr_new_badge')) + '">🎯</span>' : '';
    /* 한국(KR) ETF는 종목명을 크게 진하게 + 종목코드를 아래에 작고 연하게 (미국 US는 티커 크게 + 풀네임 작게) */
    var top, sub;
    if (s.market === 'KR') {
      top = '<div class="card-top">' + gradeBadge(s.grade) + '<span class="tk-name">' + esc(dispName(s)) + '</span>' + fresh + '</div>';
      sub = '<div class="card-subrow"><span class="tk-code">' + esc(s.ticker) + '</span><span class="cat">' + esc(catLabel(s.cat)) + '</span></div>';
    } else {
      top = '<div class="card-top">' + gradeBadge(s.grade) + '<span class="tk">' + esc(s.ticker) + '</span><span class="cat">' + esc(catLabel(s.cat)) + '</span>' + fresh + '</div>';
      sub = '<div class="card-name">' + esc(dispName(s)) + '</div>';
    }
    var wk = watchKeyOf(s), won = !!(HOME.watch && HOME.watch[wk]);
    var star = '<button class="tile-star' + (won ? ' on' : '') + '" type="button" data-wk="' + esc(wk) + '" data-mk="' + esc(s.market) + '" data-ticker="' + esc(s.ticker) + '" aria-pressed="' + (won ? 'true' : 'false') + '" aria-label="' + esc(t('watch') + ' — ' + dispName(s) + ' (' + s.ticker + ')') + '" title="' + esc(t('watch')) + '">' + (won ? '★' : '☆') + '</button>';
    return '<a class="tile-card' + (s.market === 'KR' ? ' kr' : '') + ' g-' + esc(s.grade) + '" href="' + href + '" data-ticker="' + esc(s.ticker) + '">' +
      star + top + sub +
      '<div class="card-mid"><div class="px"><span class="price">' + fmtPrice(s.close, s.currency, s.decimals) + '</span>' + chg + '</div>' +
      '<div class="score-wrap"><span class="score">' + Number(s.score).toFixed(1) + '<small>' + esc(t('pts')) + '</small></span><span class="tk-go" aria-hidden="true">›</span></div></div>' +
      (bd ? '<div class="badges">' + bd + '</div>' : '') +
    '</a>';
  }

  /* ================= detail page ================= */
  function initDetail() {
    var el = document.getElementById('etf-item');
    var item = null;
    try { item = JSON.parse(el.textContent); } catch (e) {}
    if (!item) return;
    var ptsEl = document.getElementById('etf-points');
    var bullets = [];
    try { bullets = JSON.parse(ptsEl.textContent); } catch (e) {}
    wireLangButtons();
    var dlang = document.getElementById('detailLang');
    function syncShare() {
      var sx = document.getElementById('shareXBtn'); if (!sx) return;
      var url = location.origin + location.pathname;
      var txt = t('share_text', { name: dispName(item), ticker: item.ticker, grade: item.grade, score: fmtScoreTxt(item.score), fee: fmtFee(item.expense_ratio), dy: (item.dividend_yield == null ? '—' : Number(item.dividend_yield).toFixed(2) + '%') });
      sx.href = 'https://x.com/intent/post?text=' + encodeURIComponent(txt) + '&url=' + encodeURIComponent(url);
    }
    function relayout() { layoutRangeBars(); setTimeout(function () { layoutRangeBars(); }, 40); }
    function syncLangUi() {
      if (dlang) dlang.value = LANG;
      syncShare();
      relayout();
    }
    layoutRangeBars();
    window.addEventListener('resize', relayout);
    document.addEventListener('etf-lang', syncLangUi);
    if (document.fonts && document.fonts.ready && document.fonts.ready.then) document.fonts.ready.then(function () { layoutRangeBars(); });
    if (dlang) dlang.addEventListener('change', function () { applyLang(this.value); });
    // watchlist star
    var star = document.getElementById('detailStar');
    var wk = watchKeyOf(item);
    function syncStar() {
      if (!star) return;
      var on = readWatch().indexOf(wk) >= 0;
      star.textContent = on ? '★' : '☆';
      star.setAttribute('aria-pressed', on ? 'true' : 'false');
      star.title = t('watch');
      star.setAttribute('aria-label', t('watch') + ' — ' + item.ticker);
    }
    if (star) star.addEventListener('click', function () {
      var arr = readWatch(); var i = arr.indexOf(wk); var wasOn = i >= 0;
      if (wasOn) { arr.splice(i, 1); toast(t('watch_off')); } else { arr.push(wk); toast(t('watch_on')); }
      saveWatch(arr); syncStar();
      gtagEvent('watch_toggle', { ticker: item.ticker, market: item.market, on: !wasOn });
    });
    syncStar();
    syncLangUi();
    gtagEvent('view_stock', { market: item.market, ticker: item.ticker, grade: item.grade });
    var saveBtn = document.getElementById('saveBtn');
    if (saveBtn) saveBtn.addEventListener('click', function () {
      ensureLogo(function () {
        try {
          var cv = drawScorecard(item, LANG, bullets);
          cv.toBlob(function (blob) {
            if (!blob) { toast(t('save_fail')); return; }
            var a = document.createElement('a');
            a.href = URL.createObjectURL(blob);
            a.download = 'StockTierETF_' + item.ticker + '_' + item.grade + '_' + item.base_date + '.png';
            document.body.appendChild(a); a.click();
            setTimeout(function () { URL.revokeObjectURL(a.href); if (a.parentNode) a.parentNode.removeChild(a); }, 1500);
            toast(t('saved_png'));
            gtagEvent('download_scorecard', { ticker: item.ticker, market: item.market, grade: item.grade });
          }, 'image/png');
        } catch (e) { toast(t('save_fail')); }
      });
    });
    var shareX = document.getElementById('shareXBtn');
    if (shareX) shareX.addEventListener('click', function () { gtagEvent('share_link', { method: 'x', ticker: item.ticker }); });
    var copyBtn = document.getElementById('copyBtn');
    if (copyBtn) copyBtn.addEventListener('click', function () {
      var url = location.origin + location.pathname;
      var done = function () { toast(t('copied')); gtagEvent('share_link', { method: 'copy', ticker: item.ticker }); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { toast(url); });
      else { toast(url); }
    });
  }

  /* ================= track record page — Support-Zone Study (main /track-record/ 와 동일 구조) ================= */
  var TR = null;
  var SMALL_SAMPLE = 20;
  function initTrack() {
    wireLangButtons();
    var el = document.getElementById('etf-tr');
    if (!el) return;
    try { TR = JSON.parse(el.textContent); } catch (e) { return; }
    var MARKETS = ['us', 'au', 'ca', 'hk', 'eu', 'in', 'jp', 'kr', 'tw'];
    var GRADES = ['S', 'A', 'B', 'C'];
    var STATUSES = ['OPEN', 'WIN', 'LOSS', 'EXPIRED'];
    var GRADE_RANK = { S: 0, A: 1, B: 2, C: 3 };
    var STATUS_RANK = { OPEN: 0, WIN: 1, LOSS: 2, EXPIRED: 3 };
    var S = { market: 'ALL', grade: 'ALL', status: 'ALL' };
    var Q = '', SORT = 'mcap', MODE = 'open', LIMIT = 60;
    var ALL = Array.isArray(TR.signals) ? TR.signals : [];
    var $ = function (id) { return document.getElementById(id); };
    function TT(k, vars) {
      var d = TR.i18n || {};
      var lang = (typeof LANG === 'string' ? LANG : 'en');
      var ld = d[lang] || d.en || {};
      var s = (ld[k] !== undefined) ? ld[k] : ((d.en || {})[k] !== undefined ? d.en[k] : k);
      if (vars) for (var v in vars) s = s.split('{' + v + '}').join(vars[v]);
      return s;
    }
    function pctStr(v) { return (v === null || v === undefined || isNaN(v)) ? '—' : fmtPct(v); }
    function retCls(v) { return (v === null || v === undefined || isNaN(v) || Number(v) === 0) ? 'flat' : (Number(v) > 0 ? 'up' : 'down'); }
    function nfmt(n) { return Number(n || 0).toLocaleString('en-US'); }
    function fmtCap(v) {
      if (v === null || v === undefined || isNaN(v) || Number(v) <= 0) return '—';
      var n = Number(v);
      if (n >= 1e12) return '$' + (n / 1e12).toFixed(2) + 'T';
      if (n >= 1e9) return '$' + (n / 1e9).toFixed(1) + 'B';
      if (n >= 1e6) return '$' + (n / 1e6).toFixed(0) + 'M';
      return '$' + Math.round(n);
    }
    function flagHtml(mk) { return flagHTML(String(mk || '').toUpperCase()); }
    function marketLabel(mk) { var k = String(mk || '').toLowerCase(); return TT('mkt' + k.charAt(0).toUpperCase() + k.slice(1)); }
    function nm(s) { var n = s.names || {}; return n[LANG] || n.en || n.ko || s.ticker; }
    function capOf(s) { var c = s.market_cap_usd; return (c === null || c === undefined || isNaN(c)) ? -1 : Number(c); }
    function haystack(s) {
      var n = s.names || {};
      return [s.ticker, n.ko, n.en, n.ja, n.zh, n.id].filter(function (x) { return x !== null && x !== undefined && x !== ''; }).join(' ').toLowerCase();
    }
    function matchesQuery(s, q) {
      if (!q) return true;
      var toks = String(q).toLowerCase().split(/\s+/).filter(Boolean);
      if (!toks.length) return true;
      var h = haystack(s);
      for (var i = 0; i < toks.length; i++) if (h.indexOf(toks[i]) < 0) return false;
      return true;
    }
    function isNew(s) {
      var md = TR.market_dates || {};
      var d = md[String(s.market || '').toLowerCase()];
      return !!(d && s.entry_date === d) || (s.status === 'OPEN' && Number(s.days_held || 0) === 0);
    }
    function matchDim(s, dim, v) {
      if (v === 'ALL') return true;
      if (dim === 'status' && v === 'NEW') return isNew(s);
      return s[dim] === v;
    }
    function passDim(s, dim) { return matchDim(s, dim, S[dim]); }
    function passes(s) { return passDim(s, 'market') && passDim(s, 'grade') && passDim(s, 'status') && matchesQuery(s, Q); }
    function tie(a, b) { return String(a.market + ':' + a.ticker).localeCompare(String(b.market + ':' + b.ticker)); }
    function cmpSort(a, b) {
      var ca = capOf(a), cb = capOf(b);
      if (SORT === 'ret') {
        var ra = (a.return_pct === null || a.return_pct === undefined) ? -1e9 : Number(a.return_pct);
        var rb = (b.return_pct === null || b.return_pct === undefined) ? -1e9 : Number(b.return_pct);
        if (rb !== ra) return rb - ra;
        return (cb - ca) || tie(a, b);
      }
      if (SORT === 'entry') {
        var ea = String(a.entry_date || ''), eb = String(b.entry_date || '');
        if (ea !== eb) return ea < eb ? 1 : -1;
        return (cb - ca) || tie(a, b);
      }
      if (SORT === 'grade') {
        var ga = GRADE_RANK[a.grade] === undefined ? 9 : GRADE_RANK[a.grade];
        var gb = GRADE_RANK[b.grade] === undefined ? 9 : GRADE_RANK[b.grade];
        if (ga !== gb) return ga - gb;
        return (cb - ca) || tie(a, b);
      }
      if (ca !== cb) return cb - ca;
      var sa = STATUS_RANK[a.status] === undefined ? 9 : STATUS_RANK[a.status];
      var sb = STATUS_RANK[b.status] === undefined ? 9 : STATUS_RANK[b.status];
      if (sa !== sb) return sa - sb;
      var qa = GRADE_RANK[a.grade] === undefined ? 9 : GRADE_RANK[a.grade];
      var qb = GRADE_RANK[b.grade] === undefined ? 9 : GRADE_RANK[b.grade];
      if (qa !== qb) return qa - qb;
      return tie(a, b);
    }

    /* ---------- rendering: static text (5 languages from TR.i18n) ---------- */
    function renderStatic() {
      document.title = TT('heroTitle') + ' | StockTier ETF';
      var set = function (id, txt) { var e = $(id); if (e) e.textContent = txt; };
      set('trEyebrow', TT('eyebrow'));
      set('trHeroTitle', TT('heroTitle'));
      set('trHeroLead', TT('heroLead'));
      set('trChartHeading', TT('chartHeading'));
      set('trChartSub', TT('chartSub'));
      set('trChartByMarket', TT('chartByMarket'));
      set('trChartByGrade', TT('chartByGrade'));
      set('trChartHint', TT('chartHint'));
      set('trDetailsHeading', TT('detailsHeading'));
      set('trRulesHeading', TT('rulesTitle'));
      set('trDiscTitle', TT('discTitle'));
      set('trDiscBody', TT('discBody'));
      set('trSortLabel', TT('sortLabel'));
      var sel = $('trSort');
      if (sel) {
        sel.setAttribute('aria-label', TT('sortLabel'));
        sel.innerHTML = [['mcap', 'sortMcap'], ['ret', 'sortRet'], ['entry', 'sortEntry'], ['grade', 'sortGrade']].map(function (o) {
          return '<option value="' + o[0] + '"' + (SORT === o[0] ? ' selected' : '') + '>' + esc(TT(o[1])) + '</option>';
        }).join('');
      }
      var si = $('trSearch');
      if (si) { si.setAttribute('placeholder', TT('searchPh')); si.setAttribute('aria-label', TT('searchAria')); }
      var sc = $('trSearchClear');
      if (sc) sc.setAttribute('aria-label', TT('searchClear'));
      set('trReset', TT('resetFilters'));
      var mt = $('trModeToggle'); if (mt) mt.setAttribute('aria-label', TT('modeToggleAria'));
      var fc = $('trFilterChips'); if (fc) fc.setAttribute('aria-label', TT('filterChipsAria'));
      var rl = $('trRulesList');
      if (rl) {
        var items = [];
        for (var i = 1; i <= 8; i++) items.push('<li>' + TT('rules' + i) + '</li>');
        rl.innerHTML = items.join('');
      }
    }

    function renderHero() {
      var md = TR.market_dates || {};
      var dates = Object.keys(md).map(function (k) { return md[k]; }).filter(Boolean).sort();
      var range = dates.length ? (dates[0] === dates[dates.length - 1] ? fmtDate(dates[0]) : fmtDate(dates[0]) + ' ~ ' + fmtDate(dates[dates.length - 1])) : '–';
      var whenRaw = TR.generated_label || TR.generated_at || '–';
      if (LANG === 'en') whenRaw = enStamp(whenRaw);
      var bits = [TT('metaUpdated', { when: whenRaw }), TT('metaBasis', { range: range })];
      if (TR.universe && TR.universe.total) bits.push(TT('metaScanned', { n: TR.universe.total }));
      var hm = $('trHeroMeta');
      if (hm) hm.innerHTML = bits.map(function (b) { return '<span class="pill">' + esc(b) + '</span>'; }).join('');
      var bt = $('trBannerText');
      if (bt) bt.textContent = TT('banner', { start: fmtDate(TR.start_date || '–'), expire: TR.expire_days || 120, lev: TR.leverage_expire_days || 60 });
    }

    /* ---------- rendering: KPIs (small-sample guard: 20 closed) ---------- */
    function kpiCard(label, valHtml, sub, cls) {
      return '<div class="tr-kpi"><div class="tk">' + esc(label) + '</div><div class="tv' + (cls || '') + '">' + valHtml + '</div><div class="ts">' + esc(sub) + '</div></div>';
    }
    function renderKpis() {
      var o = (TR.summary || {}).overall || {};
      var bg = (TR.summary || {}).by_grade || {};
      var gsub = GRADES.map(function (g) { return g + ' ' + ((bg[g] || {}).total || 0); }).join(' · ');
      var wl = (o.win || 0) + (o.loss || 0);
      var winRateVal = (o.win_rate === null || o.win_rate === undefined) ? '–' : Number(o.win_rate).toFixed(1) + '%';
      var winSmall = wl < SMALL_SAMPLE;
      var winValHtml = winSmall ? esc(TT('kpiWinRateAccum')) : esc(winRateVal);
      var winSub = wl === 0 ? TT('kpiWinRateNone') : (winSmall ? TT('kpiWinRateAccumSub', { w: o.win || 0, l: o.loss || 0, n: wl }) : TT('kpiWinRateSub', { w: o.win || 0, wl: wl }));
      var avgC = o.avg_return_closed;
      var smallC = (avgC !== null && avgC !== undefined) && wl < SMALL_SAMPLE;
      var avgCTxt = (avgC === null || avgC === undefined) ? '–' : (smallC ? TT('kpiAvgClosedAccum') : pctStr(avgC));
      var avgCCls = (avgC === null || avgC === undefined) ? '' : (smallC ? ' accum' : ' ' + retCls(avgC));
      var avgCSub = (avgC === null || avgC === undefined) ? TT('kpiAvgClosedNone') : (smallC ? TT('kpiAvgClosedAccumSub', { n: wl, v: pctStr(avgC) }) : ((o.avg_win === null || o.avg_win === undefined) ? TT('kpiAvgClosedNone') : TT('kpiAvgClosedSub', { w: pctStr(o.avg_win), l: pctStr(o.avg_loss) })));
      var avgOTxt = o.open ? pctStr(o.avg_return_open) : '–';
      var avgOCls = o.open ? ' ' + retCls(o.avg_return_open) : '';
      var u = TT('uSignals');
      var unit = u ? '<span class="unit">' + esc(u) + '</span>' : '';
      var host = $('trKpis');
      if (host) host.innerHTML =
        kpiCard(TT('kpiTotal'), String(o.total || 0) + unit, gsub, '') +
        kpiCard(TT('kpiOpen'), String(o.open || 0) + unit, o.open ? TT('kpiOpenSub') : TT('kpiOpenNone'), '') +
        kpiCard(TT('kpiClosed'), String(o.closed || 0) + unit, 'WIN ' + (o.win || 0) + ' · LOSS ' + (o.loss || 0) + ' · ' + TT('kpiClosedExpired') + ' ' + (o.expired || 0), '') +
        kpiCard(TT('kpiWinRate'), winValHtml, winSub, winSmall ? ' accum' : '') +
        kpiCard(TT('kpiAvgClosed'), avgCTxt, avgCSub, avgCCls) +
        kpiCard(TT('kpiAvgOpen'), avgOTxt, o.open ? TT('kpiAvgOpenSub', { n: o.open }) : TT('kpiAvgOpenNone'), avgOCls);
    }

    /* ---------- rendering: charts (market cells + tier cells) ---------- */
    function niceAbs(vals) {
      var m = 0;
      for (var i = 0; i < vals.length; i++) { var v = vals[i]; if (v !== null && v !== undefined && !isNaN(v)) m = Math.max(m, Math.abs(Number(v))); }
      if (m <= 0) return 5;
      var step = m > 30 ? 10 : 5;
      return Math.max(step, Math.ceil(m / step) * step);
    }
    function statCells(st, mode) {
      st = st || {};
      if (mode === 'open') return { a: st.open || 0, b: (st.open ? st.avg_return_open : null) };
      return { a: st.win_rate, b: st.avg_return_closed };
    }
    function rateTxt(v) { var has = v !== null && v !== undefined && !isNaN(v); return has ? Number(v).toFixed(1) + '%' : '–'; }
    function marketCellHtml(mk, st, aVal, retVal, maxCount, maxAbs, openMode) {
      var label = marketLabel(mk);
      var countTxt = TT('rowCount', { n: st.total || 0 });
      var countShort = TT('rowCountShort', { n: st.total || 0 });
      var k1 = openMode ? TT('barShortOpen') : TT('barShortWin');
      var k2 = TT('barShortRet');
      var bar1, val1, aria1;
      if (openMode) {
        var n1 = aVal || 0;
        var w1 = maxCount > 0 ? Math.max(0, Math.min(100, n1 / maxCount * 100)) : 0;
        bar1 = '<span class="tr-mtrack"><span class="tr-mfill amber" style="width:' + w1.toFixed(1) + '%"></span></span>';
        val1 = '<span class="tr-mm-v">' + String(n1) + '</span>';
        aria1 = TT('barOpenCount') + ' ' + n1;
      } else {
        var hasA = aVal !== null && aVal !== undefined && !isNaN(aVal);
        var wlCell = (st.win || 0) + (st.loss || 0);
        var smallCell = hasA && wlCell < SMALL_SAMPLE;
        var w1c = (hasA && !smallCell) ? Math.max(0, Math.min(100, Number(aVal))) : 0;
        bar1 = '<span class="tr-mtrack"><span class="tr-mfill gold" style="width:' + w1c.toFixed(1) + '%"></span></span>';
        val1 = '<span class="tr-mm-v">' + (smallCell ? esc(TT('accumShort')) : rateTxt(aVal)) + '</span>';
        aria1 = TT('barWinRate') + ' ' + (smallCell ? TT('accumShort') + ' (' + wlCell + ')' : rateTxt(aVal));
      }
      var hasR = retVal !== null && retVal !== undefined && !isNaN(retVal);
      var wlR = (st.win || 0) + (st.loss || 0);
      var smallR = hasR && !openMode && wlR < SMALL_SAMPLE;
      var hasBarR = hasR && !smallR;
      var rn = hasR ? Number(retVal) : 0;
      var rcls = retCls(rn);
      var half = maxAbs > 0 ? Math.min(50, Math.abs(rn) / maxAbs * 50) : 0;
      var rstyle = rn >= 0 ? 'left:50%;width:' + half.toFixed(1) + '%' : 'left:' + (50 - half).toFixed(1) + '%;width:' + half.toFixed(1) + '%';
      var bar2 = '<span class="tr-mtrack"><span class="tr-mzero"></span>' + (hasBarR ? '<span class="tr-mfill ' + rcls + '" style="' + rstyle + '"></span>' : '') + '</span>';
      var val2 = '<span class="tr-mm-v' + (hasR && !smallR ? ' ' + rcls : '') + '">' + (smallR ? esc(TT('accumShort')) : (hasR ? pctStr(rn) : '–')) + '</span>';
      var aria2 = (openMode ? TT('barAvgOpen') : TT('barAvgClosed')) + ' ' + (smallR ? TT('accumShort') + ' (' + wlR + ')' : (hasR ? pctStr(rn) : '–'));
      return '<button type="button" class="tr-mcell' + (S.market === mk ? ' on' : '') + '" data-dim="market" data-v="' + mk + '" aria-pressed="' + (S.market === mk ? 'true' : 'false') + '" aria-label="' + esc(label + ' · ' + countTxt + ' · ' + aria1 + ' · ' + aria2) + '">' +
        '<span class="tr-mcell-top">' + flagHtml(mk) + '<span class="tr-mcell-name">' + esc(label) + '</span><span class="tr-mcell-n">' + esc(countShort) + '</span></span>' +
        '<span class="tr-mm"><span class="tr-mm-k">' + esc(k1) + '</span>' + bar1 + val1 + '</span>' +
        '<span class="tr-mm"><span class="tr-mm-k">' + esc(k2) + '</span>' + bar2 + val2 + '</span></button>';
    }
    function tierCellHtml(g, st, retVal, winRate, openMode) {
      var label = TT('gradeN', { g: g });
      var countTxt = TT('rowCount', { n: st.total || 0 });
      var countShort = TT('rowCountShort', { n: st.total || 0 });
      var hasR = retVal !== null && retVal !== undefined && !isNaN(retVal);
      var wlT = (st.win || 0) + (st.loss || 0);
      var smallRT = hasR && !openMode && wlT < SMALL_SAMPLE;
      var rcls = hasR ? retCls(retVal) : 'flat';
      var sub, ariaSub;
      if (openMode) {
        var op = st.open || 0;
        sub = 'OPEN ' + TT('rowCountShort', { n: op });
        ariaSub = TT('barOpenCount') + ' ' + op;
      } else {
        var smallT = (winRate !== null && winRate !== undefined && !isNaN(winRate)) && wlT < SMALL_SAMPLE;
        sub = TT('barShortWin') + ' ' + (smallT ? TT('accumShort') + ' ' + wlT : rateTxt(winRate));
        ariaSub = TT('barWinRate') + ' ' + (smallT ? TT('accumShort') + ' (' + wlT + ')' : rateTxt(winRate));
      }
      var ariaRet = (openMode ? TT('barAvgOpen') : TT('barAvgClosed')) + ' ' + (smallRT ? TT('accumShort') + ' (' + wlT + ')' : (hasR ? pctStr(retVal) : '–'));
      return '<button type="button" class="tr-tcell' + (S.grade === g ? ' on' : '') + '" data-dim="grade" data-v="' + g + '" aria-pressed="' + (S.grade === g ? 'true' : 'false') + '" aria-label="' + esc(label + ' · ' + countTxt + ' · ' + ariaSub + ' · ' + ariaRet) + '">' +
        '<span class="tr-tc-top"><span class="tr-gbadge g-' + g + '">' + g + '</span><span class="tr-tc-n">' + esc(countShort) + '</span></span>' +
        '<span class="tr-tc-ret ' + (smallRT ? 'accum' : rcls) + '">' + (smallRT ? esc(TT('accumShort')) : (hasR ? esc(pctStr(retVal)) : '–')) + '</span>' +
        '<span class="tr-tc-sub">' + esc(sub) + '</span></button>';
    }
    function renderCharts() {
      var overall = (TR.summary || {}).overall || {};
      var closedN = overall.closed || 0;
      var openMode = MODE === 'open';
      var mt = $('trModeToggle');
      if (mt) mt.innerHTML =
        '<button type="button" data-mode="open" aria-pressed="' + (MODE === 'open' ? 'true' : 'false') + '">' + esc(TT('modeOpen')) + '</button>' +
        '<button type="button" data-mode="closed" aria-pressed="' + (MODE === 'closed' ? 'true' : 'false') + '">' + esc(TT('modeClosed')) + '</button>';
      var note = $('trModeNote');
      if (note) {
        if (MODE === 'closed' && closedN === 0) { note.textContent = TT('closedZeroNote'); note.hidden = false; }
        else if (MODE === 'open' && closedN === 0) { note.textContent = TT('openFallbackNote'); note.hidden = false; }
        else { note.hidden = true; note.textContent = ''; }
      }
      var bm = (TR.summary || {}).by_market || {};
      var mCells = MARKETS.map(function (mk) { return statCells(bm[mk] || {}, MODE); });
      var mMaxCount = 1, mReturns = [];
      mCells.forEach(function (c) { if (openMode) mMaxCount = Math.max(mMaxCount, c.a || 0); mReturns.push(c.b); });
      var mMaxAbs = niceAbs(mReturns);
      var mh = $('trChartMarket');
      if (mh) mh.innerHTML = MARKETS.map(function (mk, i) { return marketCellHtml(mk, bm[mk] || {}, mCells[i].a, mCells[i].b, mMaxCount, mMaxAbs, openMode); }).join('');
      var bg = (TR.summary || {}).by_grade || {};
      var gh = $('trChartGrade');
      if (gh) gh.innerHTML = GRADES.map(function (g) {
        var st = bg[g] || {};
        var c = statCells(st, MODE);
        return tierCellHtml(g, st, c.b, c.a, openMode);
      }).join('');
    }

    /* ---------- rendering: filter chips (전체 → 신규 → 진행 중 → WIN → LOSS → 만료) ---------- */
    function countFor(dim, v) {
      var n = 0;
      for (var i = 0; i < ALL.length; i++) {
        var s = ALL[i];
        if (dim !== 'market' && !passDim(s, 'market')) continue;
        if (dim !== 'grade' && !passDim(s, 'grade')) continue;
        if (dim !== 'status' && !passDim(s, 'status')) continue;
        if (!matchesQuery(s, Q)) continue;
        if (!matchDim(s, dim, v)) continue;
        n++;
      }
      return n;
    }
    function chipHtml(dim, v, labelHtml) {
      var on = S[dim] === v;
      return '<button type="button" class="tr-chip' + (dim === 'status' && v === 'NEW' ? ' st-new' : '') + (dim === 'grade' && v !== 'ALL' ? ' g-' + v : '') + '" data-dim="' + dim + '" data-v="' + esc(v) + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
        labelHtml + '<span class="cnt">' + nfmt(countFor(dim, v)) + '</span></button>';
    }
    function stLabel(st) { return st === 'OPEN' ? TT('stOpen') : st === 'WIN' ? TT('stWin') : st === 'LOSS' ? TT('stLoss') : TT('stExpired'); }
    function renderChips() {
      var host = $('trFilterChips'); if (!host) return;
      var mkChips = chipHtml('market', 'ALL', esc(TT('filterAll'))) + MARKETS.map(function (mk) { return chipHtml('market', mk, flagHtml(mk) + esc(marketLabel(mk))); }).join('');
      var grChips = chipHtml('grade', 'ALL', esc(TT('filterAll'))) + GRADES.map(function (g) { return chipHtml('grade', g, esc(TT('gradeN', { g: g }))); }).join('');
      var stChips = chipHtml('status', 'ALL', esc(TT('filterAll'))) + chipHtml('status', 'NEW', esc(TT('stNew'))) + STATUSES.map(function (st) { return chipHtml('status', st, esc(stLabel(st))); }).join('');
      host.innerHTML = '<div class="tr-chiprow" data-dim="market" role="group" aria-label="' + esc(TT('filterMarketAria')) + '">' + mkChips + '</div>' +
        '<div class="tr-chiprow" data-dim="grade" role="group" aria-label="' + esc(TT('filterGradeAria')) + '">' + grChips + '</div>' +
        '<div class="tr-chiprow" data-dim="status" role="group" aria-label="' + esc(TT('filterStatusAria')) + '">' + stChips + '</div>';
    }

    /* ---------- rendering: details list ---------- */
    function activeFilterText() {
      var parts = [];
      if (S.market !== 'ALL') parts.push(marketLabel(S.market));
      if (S.grade !== 'ALL') parts.push(TT('gradeN', { g: S.grade }));
      if (S.status !== 'ALL') parts.push(S.status === 'NEW' ? TT('stNew') : stLabel(S.status));
      if (Q) parts.push('"' + Q + '"');
      return parts.length ? parts.join(' · ') : TT('filterAll');
    }
    function updateDetailsHead() {
      var e = $('trDetailsSub');
      if (e) e.textContent = TT('detailsSub', { filter: activeFilterText() });
    }
    function cardHtml(s) {
      var isOpen = s.status === 'OPEN';
      var toPrice = isOpen ? (s.last_price !== null && s.last_price !== undefined ? s.last_price : s.entry_price)
        : (s.exit_close !== null && s.exit_close !== undefined ? s.exit_close : s.last_price);
      var ret = Number(s.return_pct || 0);
      var rcls = retCls(ret);
      var held = TT('cardHeld', { d: s.days_held || 0 });
      var dateTxt = isOpen
        ? TT('cardEntry') + ' ' + fmtDate(s.entry_date || '–') + ' → ' + TT('cardOpenNow') + ' · ' + held
        : TT('cardEntry') + ' ' + fmtDate(s.entry_date || '–') + ' → ' + TT('cardExit') + ' ' + fmtDate(s.exit_date || '–') + ' · ' + held;
      var pxLabel = isOpen ? TT('cardNow') : TT('cardExitPx');
      var capTxt = (s.market_cap_usd !== null && s.market_cap_usd !== undefined) ? TT('cardMcap', { v: fmtCap(s.market_cap_usd) }) : '';
      var metaHtml = '<span>' + flagHtml(s.market) + ' ' + esc(marketLabel(s.market)) + '</span><span>' + esc(dateTxt) + '</span>' + (capTxt ? '<span>' + esc(capTxt) + '</span>' : '');
      var href = '/etf/' + String(s.market).toLowerCase() + '/' + encodeURIComponent(s.ticker) + '/';
      var pxOf = function (v) { return fmtPrice(v, s.currency, s.decimals); };
      return '<a class="tr-card" href="' + esc(href) + '" aria-label="' + esc(nm(s) + ' ' + s.ticker + ' · ' + TT('cardOpenBoard')) + '">' +
        '<span class="tr-card-top">' +
          '<span class="tr-gbadge g-' + esc(s.grade) + '">' + esc(s.grade) + '</span>' +
          '<span class="tr-cname">' + esc(nm(s)) + '</span>' +
          '<span class="tr-ctk">' + esc(s.ticker) + '</span>' +
          '<span class="tr-badges">' +
            '<span class="tr-stag st-' + esc(s.status) + '">' + esc(s.status) + '</span>' +
            '<span class="tr-board">→ ' + esc(TT('cardBoard')) + '</span>' +
          '</span>' +
        '</span>' +
        '<span class="tr-cmeta">' + metaHtml + '</span>' +
        '<span class="tr-cpx">' +
          '<span class="tr-cpx-v"><span class="tr-pxlab">' + esc(TT('cardEntry')) + '</span> ' + esc(pxOf(s.entry_price)) +
            ' <span class="tr-arrow">→</span> <span class="tr-pxlab">' + esc(pxLabel) + '</span> ' + esc(pxOf(toPrice)) + '</span>' +
          '<span class="tr-cret ' + rcls + '">' + esc(pctStr(ret)) + '</span>' +
        '</span>' +
        '<span class="tr-clv">' +
          '<span>' + esc(TT('cardTarget')) + ' <b>' + esc(pxOf(s.target_price)) + '</b></span>' +
          '<span>' + esc(TT('cardExitLine')) + ' <b>' + esc(pxOf(s.exit_price)) + '</b></span>' +
          '<span>' + esc(TT('cardSupport')) + ' <b>' + esc(pxOf(s.support_min)) + '~' + esc(pxOf(s.support_max)) + '</b></span>' +
        '</span>' +
      '</a>';
    }
    function renderList() {
      var arr = ALL.filter(passes).sort(cmpSort);
      var matched = arr.length;
      var shown = arr.slice(0, LIMIT);
      var list = $('trListHost');
      if (list) list.innerHTML = matched ? shown.map(cardHtml).join('') : ('<div class="tr-state">' + esc(TT('emptyNoMatch')) + '</div>');
      var cnt = $('trListCount');
      if (cnt) cnt.textContent = TT('listCount', { shown: shown.length, matched: matched, all: ALL.length });
      var more = $('trMore');
      if (more) {
        if (matched > shown.length) { more.hidden = false; more.textContent = TT('moreBtn', { n: matched - shown.length }); }
        else more.hidden = true;
      }
      var reset = $('trReset');
      if (reset) reset.hidden = !(S.market !== 'ALL' || S.grade !== 'ALL' || S.status !== 'ALL' || Q);
    }
    function renderAll() {
      renderStatic();
      renderHero();
      renderKpis();
      renderCharts();
      renderChips();
      updateDetailsHead();
      renderList();
    }

    /* ---------- events ---------- */
    var modeHost = $('trModeToggle');
    if (modeHost) modeHost.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('[data-mode]') : null; if (!b) return;
      MODE = b.getAttribute('data-mode'); renderCharts();
    });
    function onChartClick(ev) {
      var btn = ev.target.closest ? ev.target.closest('[data-dim][data-v]') : null; if (!btn) return;
      var dim = btn.getAttribute('data-dim'), v = btn.getAttribute('data-v');
      S[dim] = (S[dim] === v) ? 'ALL' : v;
      LIMIT = 60;
      renderCharts(); renderChips(); updateDetailsHead(); renderList();
    }
    var cmh = $('trChartMarket'); if (cmh) cmh.addEventListener('click', onChartClick);
    var cgh = $('trChartGrade'); if (cgh) cgh.addEventListener('click', onChartClick);
    var chips = $('trFilterChips');
    if (chips) chips.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('.tr-chip') : null; if (!b) return;
      S[b.getAttribute('data-dim')] = b.getAttribute('data-v');
      LIMIT = 60;
      renderCharts(); renderChips(); updateDetailsHead(); renderList();
    });
    var si = $('trSearch'), sc = $('trSearchClear');
    if (si) si.addEventListener('input', function () {
      Q = this.value.trim(); LIMIT = 60;
      if (sc) sc.hidden = !Q;
      renderChips(); updateDetailsHead(); renderList();
    });
    if (sc) sc.addEventListener('click', function () {
      if (si) { si.value = ''; si.focus(); }
      Q = ''; sc.hidden = true;
      renderChips(); updateDetailsHead(); renderList();
    });
    var sortSel = $('trSort');
    if (sortSel) sortSel.addEventListener('change', function () { SORT = this.value; LIMIT = 60; renderList(); });
    var more = $('trMore');
    if (more) more.addEventListener('click', function () { LIMIT += 60; renderList(); });
    var reset = $('trReset');
    if (reset) reset.addEventListener('click', function () {
      S.market = 'ALL'; S.grade = 'ALL'; S.status = 'ALL'; Q = ''; SORT = 'mcap'; LIMIT = 60;
      if (si) si.value = ''; if (sc) sc.hidden = true;
      renderStatic(); renderCharts(); renderChips(); updateDetailsHead(); renderList();
    });
    document.addEventListener('etf-lang', function () { renderAll(); });
    renderAll();
  }

  /* ================= boot ================= */
  function boot() {
    applyLang(LANG);
    wireLangButtons();
    wireTheme();
    if (document.getElementById('home-app')) initHome();
    else if (document.getElementById('etf-item')) initDetail();
    else if (document.getElementById('etf-tr')) initTrack();
    else wireLangButtons();
  }
  /* More ▾ · 언어 ▾ · 시장 ▾ 드롭다운 — 바깥 클릭 시 닫기 (열기/닫기는 <details> 기본 동작) */
  document.addEventListener('click', function (e) {
    var open = document.querySelectorAll('.nav-more[open], .lang-more[open], .country-more[open]');
    if (!open.length) return;
    if (e.target.closest && e.target.closest('.nav-more, .lang-more, .country-more')) return;
    for (var i = 0; i < open.length; i++) open[i].removeAttribute('open');
  });
  /* 언어 ▾ · 시장 ▾ 드롭다운 — ESC 닫기(포커스 복귀) */
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' && e.key !== 'Esc') return;
    var open = document.querySelectorAll('.lang-more[open], .country-more[open]');
    for (var i = 0; i < open.length; i++) {
      open[i].removeAttribute('open');
      var s = open[i].querySelector('summary');
      if (s) { try { s.focus(); } catch (err) {} }
    }
  });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
