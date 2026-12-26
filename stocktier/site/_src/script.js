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
      tagline_note: '이 등급은 기업 가치가 아니라 오늘의 추세·수급 상태를 나타내는 정량 참고치입니다.',
      dist_label: '오늘의 등급 분포',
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
      detail_back: '티어보드', detail_save: '스코어카드 PNG 저장', save_hint: '스코어카드를 이미지로 저장해 공유할 수 있어요 (1080×1350)',
      detail_share: 'X에 공유', detail_copy: '링크 복사', range_sep: '~', share_text: '{name}({ticker}) {grade}등급 {score}점 · 지지 {sup} · 저항 {res} · 이탈 {exit}', toast_copied: '링크를 복사했어요', x_follow: 'X에서 Stocktier Global 팔로우',
      lv_support: '지지 참고대', lv_resistance: '상단 저항 참고선', lv_exit: '하방 이탈 참고선',
      lv_avg: '평균 {v}', lv_note: '현재가 대비 거리 · 지지 참고대 평균 {avg} 대비 저항 {res}·이탈 {exit} · 손익비 {rr} ({basis})',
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
      m_dist: '현재가 대비 거리', m_dist_sub: '지지평균 대비 · 저항 {res} · 이탈 {exit}', m_rr_close: '현재가 기준 {v}', lv_res_short: '저항', lv_exit_short: '이탈',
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
      prov_x: 'X (트위터)', prov_google: '구글', prov_kakao: '카카오', prov_naver: '네이버',
      cons_all: '만 14세 이상이며 <b>개인정보 수집·이용</b>과 <b>이용약관</b>에 모두 동의합니다 <b>(필수)</b>',
      cons_privacy_detail: '수집 항목: 닉네임, 간편로그인 제공자, 투표·댓글 참여 기록 · 수집 목적: 커뮤니티 투표·댓글 기능 제공 및 부정 참여 방지 · 보유 기간: 서비스 운영 기간 내(탈퇴 요청 시 즉시 파기) · 동의를 거부할 수 있으며, 거부 시 투표·댓글 참여가 제한됩니다.',
      cons_terms_detail: '커뮤니티에서는 매매 추천·투자 자문·시세 조종·욕설·광고성 글을 금지합니다. 작성된 댓글은 서비스 운영 목적으로 열람·보관될 수 있고, 위반 시 사전 통지 없이 삭제될 수 있습니다. 투표와 댓글은 개인의 의견이며 투자 판단의 근거가 될 수 없습니다.',
      login_submit: '동의하고 시작하기',
      login_note: '간편로그인은 Stocktier Global 커뮤니티 계정입니다. 닉네임과 참여 기록은 서버(Cloudflare D1)에 저장되어 모든 방문자에게 표시됩니다. 실제 X·구글·카카오·네이버 계정의 비밀번호를 요청하거나 계정에 로그인하지 않습니다.',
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
      prov_label_kakao: '카카오', prov_label_naver: '네이버', prov_label_google: '구글', prov_label_x: 'X (트위터)',
      card_disclaimer: '본 카드는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.',
      foot_extra: '등급 변동(Tier Movers)은 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산한 결과입니다.',
      foot_nav_title: 'STOCKTIER 안내',
      nav_methodology: '산출 방법론', nav_glossary: '지표 용어사전', nav_about: '소개', nav_privacy: '개인정보처리방침', nav_terms: '이용약관', nav_disclaimer: '투자 유의·면책',
      info_lead: '{name} 페이지는 Stocktier Global 웹사이트(stocktierglobal.com)에서 확인하실 수 있어요. 티어보드 앱에서는 요약만 제공합니다.',
      info_open: '{name} 웹사이트에서 열기',
      info_note: '새 창으로 웹사이트의 같은 페이지가 열립니다. 지금 보던 앱 화면은 그대로 유지됩니다.',
      close_word: '종가', exch_time: '거래소 시간대: ', boll_word: '볼린저', verdict_word: '판정: ', peer_word: '업종', vs_peer_word: '대비', div_yield_word: '배당수익률', industry_word: '업종', rsi_ob: '과열 경계', rsi_os: '과매도', rsi_neutral: '중립권', sessions_word: '거래일', flow_both_days: '동반', flow_single_days: '단독', flow_foreign_streak: '외국인 연속 순매수 ', png_prev_close: '전일 종가 ', png_axes: '축별 점수', png_points: '핵심 투자 포인트',
      x_country: '국가·시장', x_lang: '언어', x_indices: '시장 지수', x_group_filter: '시장·그룹 필터', x_grade_filter: '티어 필터', x_rules: '산정 기준', x_foot_nav: '사이트 안내', x_detail: '종목 상세', x_back: '티어보드로 돌아가기', x_card: '퀀트 스코어카드', x_basis: '산출 근거', x_providers: '로그인 제공자', x_close: '닫기'
    },
    en: {
      tagline: 'Global quantitative tier board',
      tagline_note: 'These tiers reflect today’s trend and volume & flow setup, not company value — a quantitative reference.',
      dist_label: 'Today’s tier mix',
      all: 'All',
      search_ph: 'Search name or ticker',
      search_clear: 'Clear search',
      movers_title: 'Tier Movers', movers_sub: 'Grade changes vs previous close (T-1)', movers_short: 'vs T-1', movers_empty: 'No grade changes vs the previous session.',
      movers_up: 'Upgrades', movers_down: 'Downgrades',
      result_all: 'All {n} instruments', result_shown: 'Showing {n}', sort: 'Sorted by score',
      no_result: 'No matches. Check the name or ticker.',
      tier_S_desc: 'Top-tier setup with trend, volume & flow and relative strength aligned',
      tier_A_desc: 'Favorable mid-term trend and momentum (pullback confirmed)',
      tier_B_desc: 'Neutral setup — direction needs confirmation',
      tier_C_desc: 'Weak setup with bearish alignment, relative weakness or outflows',
      tier_S_empty: 'No S-tier names today. S requires a score of 88+, the RS/trend gates and bullish alignment. Check the top tiers below.',
      tier_empty: 'No {g}-tier instruments match the filter.',
      cnt_names: 'names', score_pts: 'pts',
      rules_title: 'How it is calculated',
      visitors_today: 'Visitors today', visitors_total: 'Total visitors', visitors_local: 'counted on this device', visitors_live: 'live count',
      detail_back: 'Tier board', detail_save: 'Save scorecard PNG', save_hint: 'Download the scorecard as an image (1080×1350)',
      detail_share: 'Share on X', detail_copy: 'Copy link', range_sep: '–', share_text: '{name} ({ticker}) · {grade} tier, {score} pts · Support {sup} · Resistance {res} · Exit {exit}', toast_copied: 'Link copied', x_follow: 'Follow Stocktier Global on X',
      lv_support: 'Support zone', lv_resistance: 'Resistance line', lv_exit: 'Downside exit line',
      lv_avg: 'Avg {v}', lv_note: 'Distance vs current price · vs support average {avg}: resistance {res}, exit {exit} · R/R {rr} ({basis})',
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
      m_dist: 'Distance vs current price', m_dist_sub: 'vs support average · resistance {res} · exit {exit}', m_rr_close: 'from close {v}', lv_res_short: 'Resistance', lv_exit_short: 'Exit',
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
      login_title: 'Quick sign-in', login_lead: 'Pick X or Google (or Kakao · Naver), enter a nickname — that is all it takes to join.',
      login_nick: 'Nickname', login_nick_ph: 'Nickname (1–20 chars)',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver',
      cons_all: 'I am 14 or older and agree to the <b>Privacy Policy</b> and <b>Terms of Service</b> <b>(required)</b>',
      cons_privacy_detail: 'Collected: nickname, sign-in provider, vote/comment activity · Purpose: community voting and comments, abuse prevention · Retention: while the service operates (deleted on request) · You may refuse, but voting and comments will be unavailable.',
      cons_terms_detail: 'The community prohibits trading recommendations, investment advice, market manipulation, abuse and spam. Comments may be stored for moderation and removed without notice for violations. Votes and comments are personal opinions, not investment advice.',
      login_submit: 'Agree and continue',
      login_note: 'Quick sign-in creates a Stocktier Global community account: your nickname and activity are stored on the server (Cloudflare D1) and shown to all visitors. It never asks for, or signs in with, real X, Google, Kakao or Naver credentials.',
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
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X',
      card_disclaimer: 'Quantitative reference from public market data, not investment advice or a recommendation. Final decisions rest with the investor.',
      foot_extra: 'Tier Movers compares the latest close (T) with the previous session (T-1) using the same engine.',
      foot_nav_title: 'STOCKTIER GUIDES',
      nav_methodology: 'Methodology', nav_glossary: 'Glossary', nav_about: 'About', nav_privacy: 'Privacy', nav_terms: 'Terms', nav_disclaimer: 'Disclaimer',
      info_lead: 'The {name} page is available on the Stocktier Global website (stocktierglobal.com). The tier-board app shows only the summary.',
      info_open: 'Open {name} on the website',
      info_note: 'Opens the same page of the website in a new window. Your current app screen stays as it is.',
      close_word: 'close', exch_time: 'Exchange time: ', boll_word: 'Bollinger', verdict_word: 'Verdict: ', peer_word: 'peer', vs_peer_word: 'vs', div_yield_word: 'Dividend yield', industry_word: 'industry', rsi_ob: 'overbought watch', rsi_os: 'oversold', rsi_neutral: 'neutral zone', sessions_word: 'sessions', flow_both_days: 'both', flow_single_days: 'single', flow_foreign_streak: 'foreign streak ', png_prev_close: 'Prev close ', png_axes: 'AXIS SCORES', png_points: 'KEY POINTS',
      x_country: 'Country / Market', x_lang: 'Language', x_indices: 'Market indices', x_group_filter: 'Market & group filter', x_grade_filter: 'Tier filter', x_rules: 'Scoring rules', x_foot_nav: 'Site guides', x_detail: 'Stock detail', x_back: 'Back to tier board', x_card: 'Quant scorecard', x_basis: 'Calculation basis', x_providers: 'Sign-in provider', x_close: 'Close'
    },
    ja: {
      tagline: 'グローバル定量ティアボード',
      tagline_note: 'この評価は企業価値ではなく、本日のトレンド・需給の状態を示す定量的な参考値です。',
      dist_label: '本日の評価分布',
      all: 'すべて',
      search_ph: '銘柄名またはティッカーで検索',
      search_clear: '検索語をクリア',
      movers_title: '格付変動', movers_sub: '前日終値(T-1)比で格付が変わった銘柄', movers_short: 'T-1比', movers_empty: '前日比で格付が変わった銘柄はありません。',
      movers_up: '格上げ', movers_down: '格下げ',
      result_all: '全{n}銘柄', result_shown: '{n}銘柄を表示', sort: 'スコア順',
      no_result: '検索結果がありません。銘柄名またはティッカーを確認してください。',
      tier_S_desc: 'トレンド・需給・相対強度が揃った指標最上位の局面',
      tier_A_desc: '中期の流れと勢いが良好な局面（押し目確認を含む）',
      tier_B_desc: '方向感の確認が必要な中立局面',
      tier_C_desc: '逆配列・相対的な弱さ・需給流出が重なった弱気局面',
      tier_S_empty: '本日はS評価の銘柄がありません。Sは総合88点以上かつ相対強度・トレンドのゲート、順配列のすべてを満たす必要があります。上位の評価から候補を確認してください。',
      tier_empty: '条件に合う{g}評価の銘柄がありません。',
      cnt_names: '銘柄', score_pts: '点',
      rules_title: '算出方法',
      visitors_today: '本日の訪問者', visitors_total: '累計訪問者', visitors_local: 'この端末で集計', visitors_live: 'リアルタイム集計',
      detail_back: 'ティアボード', detail_save: 'スコアカードPNG保存', save_hint: 'スコアカードを画像として保存して共有できます（1080×1350）',
      detail_share: 'Xでシェア', detail_copy: 'リンクをコピー', range_sep: '〜', share_text: '{name}（{ticker}）{grade}評価 {score}点 · サポート {sup} · レジスタンス {res} · 離脱 {exit}', toast_copied: 'リンクをコピーしました', x_follow: 'XでStocktier Globalをフォロー',
      lv_support: 'サポート参考帯', lv_resistance: '上値抵抗参考線', lv_exit: '下値離脱参考線',
      lv_avg: '平均 {v}', lv_note: '現在値比の距離 · サポート参考帯平均 {avg} 比：レジスタンス {res}・離脱 {exit} · リスクリワード {rr}（{basis}）',
      sec_axes5: '5軸スコア', sec_axes4: '4軸スコア', sec_points: '主要ポイント',
      card_prev: '前日', card_new: '新規上場 · {n}営業日', card_lev: 'レバレッジ 3X', card_inv: 'インバース 3X',
      tier_word: 'TIER', as_of: '基準日',
      verdict_title: '5軸判定', verdict_title4: '4軸判定',
      basis_btn: '5軸判定・算出根拠指標を見る', basis_btn4: '4軸判定・算出根拠指標を見る',
      basis_title: '5軸判定・算出根拠指標', basis_title4: '4軸判定・算出根拠指標',
      basis_judge: '軸ごとの判定', basis_metrics: '算出根拠指標', basis_notes: '適用されたゲート・補正', basis_notices: '注意・ご案内',
      m_price: '現在値', m_mcap: '時価総額', m_tval: '売買代金（当日）', m_sector: '業種・セクター', m_peer_per: '比較平均PER', m_peer_pbr: '比較平均PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '出来高比率', m_vol_sub: '20日平均比', m_highvol: '高ボラティリティ（≥6%）', m_dailyvol: '日次ボラティリティ',
      m_ma5: '5日線', m_ma20: '20日線', m_ma60: '60日線', m_ma120: '120日線', m_na: '未算出（上場初期）',
      m_bb: 'ボリンジャー(20,2)', m_bb_mid: '中心', m_high60: '60日高値', m_high60_sub: '高値比 {v}', m_low20: '20日最安値', m_high20: '20日高値',
      m_valuation: 'PER / PBR', m_div: '配当利回り', m_flow: '需給（5営業日）', m_flow_us: '売買代金トレンド', m_flow_vol: '売買代金比率',
      m_rs: '指数比リターン', m_rs_20: '{b} 比 20日', m_rr: 'リスクリワード', m_rr_sub: 'サポート平均・レジスタンス・離脱基準',
      m_res_basis: 'レジスタンス基準', m_sup_basis: 'サポート基準', m_hist: '上場後の営業日数', m_prev: '前日(T-1)スコア・評価',
      m_dist: '現在値比の距離', m_dist_sub: 'サポート平均比 · レジスタンス {res}・離脱 {exit}', m_rr_close: '現在値基準 {v}', lv_res_short: 'レジスタンス', lv_exit_short: '離脱',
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
      login_title: '簡単ログイン', login_lead: 'X・Google（またはKakao・Naver）を選び、ニックネームを入力するだけですぐ参加できます。',
      login_nick: 'ニックネーム', login_nick_ph: 'ニックネーム（1〜20文字）',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver',
      cons_all: '14歳以上で、<b>個人情報の収集・利用</b>および<b>利用規約</b>に同意します <b>（必須）</b>',
      cons_privacy_detail: '収集項目：ニックネーム、簡単ログイン提供元、投票・コメント参加記録 · 収集目的：コミュニティの投票・コメント機能の提供、不正参加の防止 · 保有期間：サービス運営期間内（退会申請時は即時破棄） · 同意を拒否できますが、拒否すると投票・コメントへの参加が制限されます。',
      cons_terms_detail: 'コミュニティでは売買推奨・投資助言・相場操縦・暴言・広告目的の投稿を禁止します。書かれたコメントはサービス運営目的で閲覧・保管されることがあり、違反時は事前の通知なく削除されることがあります。投票とコメントは個人の意見であり、投資判断の根拠にはなりません。',
      login_submit: '同意して始める',
      login_note: '簡単ログインはStocktier Globalのコミュニティアカウントです。ニックネームと参加記録はサーバー（Cloudflare D1）に保存され、すべての訪問者に表示されます。実際のX・Google・Kakao・Naverアカウントのパスワードを求めたり、それらのアカウントでログインしたりすることはありません。',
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
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X',
      card_disclaimer: '本カードは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。',
      foot_extra: '格付変動(Tier Movers)は最新終値日(T)と前営業日(T-1)を同じエンジンで計算した結果です。',
      foot_nav_title: 'STOCKTIER 案内',
      nav_methodology: '算出方法', nav_glossary: '指標用語集', nav_about: '紹介', nav_privacy: 'プライバシーポリシー', nav_terms: '利用規約', nav_disclaimer: '投資上の注意・免責',
      info_lead: '{name} ページは Stocktier Global ウェブサイト(stocktierglobal.com)でご覧いただけます。ティアボードアプリでは要約のみを提供します。',
      info_open: '{name} をウェブサイトで開く',
      info_note: '新しいウィンドウでウェブサイトの同じページが開きます。ご覧中のアプリ画面はそのまま保持されます。',
      close_word: '終値', exch_time: '取引所時間帯：', boll_word: 'ボリンジャー', verdict_word: '判定：', peer_word: '平均', vs_peer_word: '比', div_yield_word: '配当利回り', industry_word: '業種', rsi_ob: '過熱警戒', rsi_os: '売られ過ぎ', rsi_neutral: '中立圏', sessions_word: '営業日', flow_both_days: '同時', flow_single_days: '単独', flow_foreign_streak: '外国人連続純買い ', png_prev_close: '前日終値 ', png_axes: 'AXIS SCORES', png_points: '主要ポイント',
      x_country: '国・市場', x_lang: '言語', x_indices: '市場指数', x_group_filter: '市場・グループ絞り込み', x_grade_filter: '評価フィルター', x_rules: '算出基準', x_foot_nav: 'サイト案内', x_detail: '銘柄詳細', x_back: 'ティアボードに戻る', x_card: 'クオントスコアカード', x_basis: '算出根拠', x_providers: 'ログイン提供元', x_close: '閉じる'
    },
    zh: {
      tagline: '全球量化分级看板',
      tagline_note: '该等级反映的是今日的趋势与资金状态，而非企业价值，仅供量化参考。',
      dist_label: '今日等级分布',
      all: '全部',
      search_ph: '搜索名称或代码',
      search_clear: '清除搜索词',
      movers_title: '等级变动', movers_sub: '较前收盘(T-1)等级发生变化的标的', movers_short: '较T-1', movers_empty: '较前一交易日没有等级发生变化的标的。',
      movers_up: '上调', movers_down: '下调',
      result_all: '共{n}只标的', result_shown: '显示 {n} 只', sort: '按分数排序',
      no_result: '没有搜索结果。请检查名称或代码。',
      tier_S_desc: '趋势、资金与相对强度齐备的指标最强区间',
      tier_A_desc: '中期走势与动能良好（含回调确认）',
      tier_B_desc: '方向有待确认的中性区间',
      tier_C_desc: '空头排列、相对弱势与资金流出叠加的偏弱区间',
      tier_S_empty: '今日没有S级标的。S需要总分88分以上，并同时满足相对强度、趋势门槛与多头排列。请查看上位等级中的候选。',
      tier_empty: '没有符合筛选条件的{g}级标的。',
      cnt_names: '只', score_pts: '分',
      rules_title: '如何计算',
      visitors_today: '今日访客', visitors_total: '累计访客', visitors_local: '本设备统计', visitors_live: '实时统计',
      detail_back: '分级看板', detail_save: '保存评分卡PNG', save_hint: '可将评分卡保存为图片并分享（1080×1350）',
      detail_share: '分享到 X', detail_copy: '复制链接', range_sep: '~', share_text: '{name}（{ticker}）{grade}级 {score}分 · 支撑 {sup} · 阻力 {res} · 离场 {exit}', toast_copied: '已复制链接', x_follow: '在 X 关注 Stocktier Global',
      lv_support: '支撑参考区', lv_resistance: '上方阻力参考线', lv_exit: '下行离场参考线',
      lv_avg: '均值 {v}', lv_note: '相对现价的距离 · 较支撑参考区均值 {avg}：阻力 {res}·离场 {exit} · 盈亏比 {rr}（{basis}）',
      sec_axes5: '五轴评分', sec_axes4: '四轴评分', sec_points: '核心看点',
      card_prev: '昨日', card_new: '新上市 · {n}个交易日', card_lev: '杠杆 3X', card_inv: '反向 3X',
      tier_word: 'TIER', as_of: '基准日',
      verdict_title: '五轴判定', verdict_title4: '四轴判定',
      basis_btn: '查看五轴判定与计算依据指标', basis_btn4: '查看四轴判定与计算依据指标',
      basis_title: '五轴判定与计算依据指标', basis_title4: '四轴判定与计算依据指标',
      basis_judge: '各轴判定', basis_metrics: '计算依据指标', basis_notes: '已适用的门槛与修正', basis_notices: '提示与注意',
      m_price: '现价', m_mcap: '总市值', m_tval: '成交额（当日）', m_sector: '行业·板块', m_peer_per: '对比平均PER', m_peer_pbr: '对比平均PBR',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: '成交量比率', m_vol_sub: '较20日均值', m_highvol: '高波动（≥6%）', m_dailyvol: '日波动',
      m_ma5: '5日均线', m_ma20: '20日均线', m_ma60: '60日均线', m_ma120: '120日均线', m_na: '未计算（上市初期）',
      m_bb: '布林带(20,2)', m_bb_mid: '中轨', m_high60: '60日高点', m_high60_sub: '较高点 {v}', m_low20: '20日最低', m_high20: '20日最高',
      m_valuation: 'PER / PBR', m_div: '股息率', m_flow: '资金流向（5个交易日）', m_flow_us: '成交额趋势', m_flow_vol: '成交额比率',
      m_rs: '相对指数超额收益', m_rs_20: '较 {b} 20日', m_rr: '盈亏比', m_rr_sub: '支撑均值 · 阻力 · 离场基准',
      m_res_basis: '阻力基准', m_sup_basis: '支撑基准', m_hist: '上市以来交易日', m_prev: '昨日(T-1)分数·等级',
      m_dist: '相对现价的距离', m_dist_sub: '较支撑均值 · 阻力 {res}·离场 {exit}', m_rr_close: '按现价 {v}', lv_res_short: '阻力', lv_exit_short: '离场',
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
      login_title: '简单登录', login_lead: '选择 X 或 Google（或 Kakao、Naver），输入昵称即可立即参与。',
      login_nick: '昵称', login_nick_ph: '昵称（1~20字）',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver',
      cons_all: '我已满14周岁，并同意<b>个人信息收集与使用</b>及<b>服务条款</b> <b>（必填）</b>',
      cons_privacy_detail: '收集项目：昵称、简单登录提供方、投票·评论参与记录 · 收集目的：提供社区投票·评论功能及防止不当参与 · 保存期限：服务运营期间内（申请退出时立即销毁） · 您可以拒绝同意，但拒绝后将无法参与投票·评论。',
      cons_terms_detail: '社区禁止买卖推荐、投资建议、操纵行情、辱骂及广告内容。发表的评论可能为服务运营目的被查阅和保存，违规时可能不经通知予以删除。投票与评论仅为个人观点，不能作为投资判断依据。',
      login_submit: '同意并开始',
      login_note: '简单登录即创建 Stocktier Global 社区账号：昵称与参与记录会保存在服务器（Cloudflare D1）并向所有访客展示。不会要求真实的 X、Google、Kakao、Naver 账号密码，也不会登录这些账号。',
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
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X',
      card_disclaimer: '本卡片为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。',
      foot_extra: '等级变动(Tier Movers)为最新收盘日(T)与上一交易日(T-1)用同一引擎计算的结果。',
      foot_nav_title: 'STOCKTIER 指南',
      nav_methodology: '计算方法', nav_glossary: '指标词典', nav_about: '关于', nav_privacy: '隐私政策', nav_terms: '服务条款', nav_disclaimer: '投资提示·免责声明',
      info_lead: '{name} 页面可在 Stocktier Global 网站(stocktierglobal.com)查看。分级看板应用仅提供摘要。',
      info_open: '在网站打开 {name}',
      info_note: '将在新窗口打开网站的同一页面，当前应用画面保持不变。',
      close_word: '收盘', exch_time: '交易所时区：', boll_word: '布林带', verdict_word: '判定：', peer_word: '平均', vs_peer_word: '较', div_yield_word: '股息率', industry_word: '行业', rsi_ob: '超买警戒', rsi_os: '超卖', rsi_neutral: '中性区间', sessions_word: '个交易日', flow_both_days: '同步', flow_single_days: '单边', flow_foreign_streak: '外资连续净买入 ', png_prev_close: '前收盘 ', png_axes: 'AXIS SCORES', png_points: '核心看点',
      x_country: '国家·市场', x_lang: '语言', x_indices: '市场指数', x_group_filter: '市场·分组筛选', x_grade_filter: '等级筛选', x_rules: '计算规则', x_foot_nav: '网站指南', x_detail: '标的详情', x_back: '返回分级看板', x_card: '量化评分卡', x_basis: '计算依据', x_providers: '登录提供方', x_close: '关闭'
    },
    id: {
      tagline: 'Papan tieri kuantitatif global',
      tagline_note: 'Tieri ini mencerminkan kondisi tren dan arus volume hari ini, bukan nilai perusahaan — referensi kuantitatif.',
      dist_label: 'Komposisi tieri hari ini',
      all: 'Semua',
      search_ph: 'Cari nama atau ticker',
      search_clear: 'Hapus pencarian',
      movers_title: 'Pergeseran Tieri', movers_sub: 'Perubahan peringkat vs penutupan sebelumnya (T-1)', movers_short: 'vs T-1', movers_empty: 'Tidak ada perubahan peringkat vs sesi sebelumnya.',
      movers_up: 'Naik', movers_down: 'Turun',
      result_all: 'Semua {n} instrumen', result_shown: 'Menampilkan {n}', sort: 'Urut skor tertinggi',
      no_result: 'Tidak ada hasil. Periksa nama atau ticker.',
      tier_S_desc: 'Kondisi teratas dengan tren, arus volume, dan kekuatan relatif sejajar',
      tier_A_desc: 'Tren jangka menengah dan momentum baik (pullback terkonfirmasi)',
      tier_B_desc: 'Netral — arah masih perlu konfirmasi',
      tier_C_desc: 'Lemah dengan susunan bearish, kelemahan relatif, atau arus keluar',
      tier_S_empty: 'Tidak ada saham tieri S hari ini. S memerlukan skor 88+, gerbang RS/tren, dan susunan naik. Lihat tieri di bawah.',
      tier_empty: 'Tidak ada instrumen tieri {g} yang cocok dengan filter.',
      cnt_names: 'saham', score_pts: 'poin',
      rules_title: 'Cara perhitungan',
      visitors_today: 'Pengunjung hari ini', visitors_total: 'Total pengunjung', visitors_local: 'dihitung di perangkat ini', visitors_live: 'hitungan langsung',
      detail_back: 'Papan tieri', detail_save: 'Simpan PNG skor', save_hint: 'Unduh kartu skor sebagai gambar (1080×1350)',
      detail_share: 'Bagikan di X', detail_copy: 'Salin tautan', range_sep: '–', share_text: '{name} ({ticker}) · tieri {grade}, {score} poin · Support {sup} · Resistance {res} · Exit {exit}', toast_copied: 'Tautan disalin', x_follow: 'Ikuti Stocktier Global di X',
      lv_support: 'Zona support', lv_resistance: 'Garis resistance', lv_exit: 'Garis exit bawah',
      lv_avg: 'Rata-rata {v}', lv_note: 'Jarak vs harga saat ini · vs rata-rata support {avg}: resistance {res}, exit {exit} · R/R {rr} ({basis})',
      sec_axes5: 'SKOR 5 SUMBU', sec_axes4: 'SKOR 4 SUMBU', sec_points: 'POIN KUNCI',
      card_prev: 'Sblm', card_new: 'IPO BARU · {n}H', card_lev: 'LEVERAGED 3X', card_inv: 'INVERSE 3X',
      tier_word: 'TIER', as_of: 'Per',
      verdict_title: 'Putusan 5 Sumbu', verdict_title4: 'Putusan 4 Sumbu',
      basis_btn: 'Lihat putusan 5 sumbu & metrik perhitungan', basis_btn4: 'Lihat putusan 4 sumbu & metrik perhitungan',
      basis_title: 'Putusan 5 Sumbu & Metrik Perhitungan', basis_title4: 'Putusan 4 Sumbu & Metrik Perhitungan',
      basis_judge: 'Putusan per sumbu', basis_metrics: 'Metrik perhitungan', basis_notes: 'Gerbang & penyesuaian yang diterapkan', basis_notices: 'Pemberitahuan',
      m_price: 'Harga', m_mcap: 'Kapitalisasi pasar', m_tval: 'Nilai transaksi (hari ini)', m_sector: 'Sektor', m_peer_per: 'PER rata-rata sebanding', m_peer_pbr: 'PBR rata-rata sebanding',
      m_rsi: 'RSI(14)', m_atr: 'ATR(14)', m_vol: 'Rasio volume', m_vol_sub: 'vs rata-rata 20 hari', m_highvol: 'volatilitas tinggi (≥6%)', m_dailyvol: 'volatilitas harian',
      m_ma5: 'MA 5 hari', m_ma20: 'MA 20 hari', m_ma60: 'MA 60 hari', m_ma120: 'MA 120 hari', m_na: 'Tidak tersedia (IPO baru)',
      m_bb: 'Bollinger (20,2)', m_bb_mid: 'tengah', m_high60: 'Tertinggi 60 hari', m_high60_sub: '{v} vs puncak', m_low20: 'Terendah 20 hari', m_high20: 'Tertinggi 20 hari',
      m_valuation: 'PER / PBR', m_div: 'Imbal hasil dividen', m_flow: 'Arus investor (5 sesi)', m_flow_us: 'Tren nilai transaksi', m_flow_vol: 'Rasio nilai transaksi',
      m_rs: 'Imbal hasil lebih vs indeks', m_rs_20: '20 hari vs {b}', m_rr: 'Risk / reward', m_rr_sub: 'rata-rata support · resistance · exit',
      m_res_basis: 'Basis resistance', m_sup_basis: 'Basis support', m_hist: 'Hari perdagangan sejak IPO', m_prev: 'Skor / tieri sebelumnya (T-1)',
      m_dist: 'Jarak vs harga saat ini', m_dist_sub: 'vs rata-rata support · resistance {res} · exit {exit}', m_rr_close: 'dari penutupan {v}', lv_res_short: 'Resistance', lv_exit_short: 'Exit',
      hist_new: 'IPO baru — sebagian indikator jangka panjang terbatas', hist_ok: 'Riwayat lengkap',
      val_loss: 'Merugi / n/a',
      community_title: 'Komunitas',
      vote_q: 'Apakah Anda setuju dengan tieri {tier} ini?',
      vote_agree: 'Setuju', vote_disagree: 'Tidak setuju', vote_total: '{n} suara', vote_mine: 'Suara Anda: {v}', vote_none: 'Belum ada suara',
      vote_login_hint: 'Masuk untuk memberi suara dan komentar',
      cmt_title: 'Komentar', cmt_ph: 'Bagikan pandangan Anda tentang saham ini (maks. 500 karakter)', cmt_submit: 'Kirim komentar',
      cmt_empty: 'Belum ada komentar. Jadilah yang pertama.', cmt_login_btn: 'Masuk untuk ikut',
      cmt_loading: 'Memuat…',
      cmt_edit: 'Ubah', cmt_delete: 'Hapus', cmt_save: 'Simpan', cmt_cancel: 'Batal', cmt_confirm: 'Konfirmasi',
      cmt_delete_q: 'Hapus komentar ini?', cmt_edited: '(diedit)', cmt_edit_ph: 'Ubah komentar (maks. 500 karakter)',
      login_title: 'Masuk cepat', login_lead: 'Pilih X atau Google (atau Kakao · Naver), masukkan nama panggilan — selesai untuk bergabung.',
      login_nick: 'Nama panggilan', login_nick_ph: 'Nama panggilan (1–20 karakter)',
      prov_x: 'X', prov_google: 'Google', prov_kakao: 'Kakao', prov_naver: 'Naver',
      cons_all: 'Saya berusia 14 tahun ke atas dan menyetujui <b>Kebijakan Privasi</b> serta <b>Syarat Layanan</b> <b>(wajib)</b>',
      cons_privacy_detail: 'Data yang dikumpulkan: nama panggilan, penyedia masuk, aktivitas suara/komentar · Tujuan: voting dan komentar komunitas, pencegahan penyalahgunaan · Retensi: selama layanan beroperasi (dihapus atas permintaan) · Anda dapat menolak, tetapi voting dan komentar tidak tersedia.',
      cons_terms_detail: 'Komunitas melarang rekomendasi transaksi, nasihat investasi, manipulasi pasar, pelecehan, dan spam. Komentar dapat disimpan untuk moderasi dan dihapus tanpa pemberitahuan bila melanggar. Suara dan komentar adalah opini pribadi, bukan nasihat investasi.',
      login_submit: 'Setuju dan lanjutkan',
      login_note: 'Masuk cepat membuat akun komunitas Stocktier Global: nama panggilan dan aktivitas Anda disimpan di server (Cloudflare D1) dan terlihat oleh semua pengunjung. Layanan ini tidak pernah meminta atau memakai kredensial X, Google, Kakao, atau Naver asli.',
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
      prov_label_kakao: 'Kakao', prov_label_naver: 'Naver', prov_label_google: 'Google', prov_label_x: 'X',
      card_disclaimer: 'Referensi kuantitatif dari data pasar publik, bukan nasihat investasi atau rekomendasi. Keputusan akhir ada pada investor.',
      foot_extra: 'Pergeseran Tieri membandingkan penutupan terbaru (T) dengan sesi sebelumnya (T-1) memakai mesin yang sama.',
      foot_nav_title: 'PANDUAN STOCKTIER',
      nav_methodology: 'Metodologi', nav_glossary: 'Glosarium', nav_about: 'Tentang', nav_privacy: 'Privasi', nav_terms: 'Ketentuan', nav_disclaimer: 'Penafian',
      info_lead: 'Halaman {name} tersedia di situs Stocktier Global (stocktierglobal.com). Aplikasi papan tieri hanya menampilkan ringkasan.',
      info_open: 'Buka {name} di situs web',
      info_note: 'Membuka halaman yang sama di situs web pada jendela baru. Layar aplikasi Anda tetap seperti saat ini.',
      close_word: 'tutup', exch_time: 'Waktu bursa: ', boll_word: 'Bollinger', verdict_word: 'Putusan: ', peer_word: 'sebanding', vs_peer_word: 'vs', div_yield_word: 'Imbal hasil dividen', industry_word: 'industri', rsi_ob: 'waspada overbought', rsi_os: 'oversold', rsi_neutral: 'zona netral', sessions_word: 'sesi', flow_both_days: 'gabungan', flow_single_days: 'tunggal', flow_foreign_streak: 'asing beli bersih ', png_prev_close: 'Penutupan sblm ', png_axes: 'SKOR SUMBU', png_points: 'POIN KUNCI',
      x_country: 'Negara / Pasar', x_lang: 'Bahasa', x_indices: 'Indeks pasar', x_group_filter: 'Filter pasar & grup', x_grade_filter: 'Filter tieri', x_rules: 'Aturan penilaian', x_foot_nav: 'Panduan situs', x_detail: 'Detail saham', x_back: 'Kembali ke papan tieri', x_card: 'Kartu skor kuantitatif', x_basis: 'Dasar perhitungan', x_providers: 'Penyedia masuk', x_close: 'Tutup'
    }
  };

  function t(k, vars) {
    var s = I18N[state.lang][k];
    if (s == null) s = I18N.ko[k] || k;
    return String(s).replace(/\{(\w+)\}/g, function (m, key) { return (vars && vars[key] != null) ? vars[key] : ''; });
  }
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var LANG_NAME = { ko: '한국어', en: 'English', ja: '日本語', zh: '简体中文', id: 'Bahasa Indonesia' };
  function L() { return state.lang === 'en'; }
  function langField(o, key) {
    if (!o) return '';
    if (state.lang === 'ko') return o[key];
    var v = o[key + '_' + state.lang];
    if (v != null && v !== '') return v;
    return o[key + '_en'] || o[key] || '';
  }
  function langList(s, key) {
    var v = s[key + '_' + state.lang];
    if (v && Object.prototype.toString.call(v) === '[object Array]') return v;
    if (state.lang === 'ko') return s[key] || [];
    return s[key + '_en'] || s[key] || [];
  }
  function nmOf(x) {
    if (!x) return '';
    if (state.lang === 'ko') return x.name_ko || x.name || x.name_en || '';
    if (state.lang === 'en') return x.name_en || x.name || '';
    return x['name_' + state.lang] || x.name_en || x.name || '';
  }

  /* ================= state ================= */
  /* Default first screen: always US + EN (US-site concept).
     A URL query (?market=&lang=) or a header choice the user saved (localStorage) wins over the default. */
  var DEFAULT_LOCALE = { country: 'US', lang: 'en' };
  var sCountry = store.get('stg_country');
  var sLang = store.get('stg_lang');
  var initCountry = (sCountry && ORDER.indexOf(sCountry) >= 0) ? sCountry : (ORDER.indexOf(DEFAULT_LOCALE.country) >= 0 ? DEFAULT_LOCALE.country : ORDER[0]);
  var initLang = (LANGS.indexOf(sLang) >= 0) ? sLang : DEFAULT_LOCALE.lang;
  var state = {
    country: initCountry,
    lang: initLang,
    group: 'ALL', grade: 'ALL', q: '',
    open: { S: true, A: true, B: false, C: false },
    detail: null
  };
  if (ORDER.indexOf(state.country) < 0) state.country = ORDER[0];
  if (LANGS.indexOf(state.lang) < 0) state.lang = 'en';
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
    if (state.lang === 'ko') return s.sector || s.industry || '';
    return langField(s, 'sector') || langField(s, 'industry') || '';
  }
  function th(s) { return langField(s, 'theme') || s.theme || ''; }
  function st(o, key) { return langField(o, key); }
  function fmtScore(v) { return (Math.round(v * 10) / 10).toString(); }
  var toastTimer = null;
  function toast(msg) { var el = $('toast'); el.textContent = msg; el.classList.add('show'); clearTimeout(toastTimer); toastTimer = setTimeout(function () { el.classList.remove('show'); }, 2200); }
  function curMeta() { return META.markets[state.country]; }
  function curStocks() { return MKTS[state.country].stocks || []; }
  function curMovers() { return MKTS[state.country].tier_movers || []; }

  function gradeTheme(g) { var arr = (META.markets[state.country].grade_scale || []).filter(function (x) { return x.grade === g; }); return arr.length ? (langField(arr[0], 'theme') || arr[0].theme) : ''; }
  function tvShort(f) { var x = st(f, 'tv_state'); var parts = String(x).split('— '); return parts.length > 1 ? parts[parts.length - 1] : x; }
  var AXIS_L = {
    ko: { trend: '추세·위치', rs: '상대강도', flow_kr: '수급·거래량', flow_vol: '거래대금·자금유입', momentum: '모멘텀', value: '가치', s_trend: '추세', s_rs: '상대강도', s_flow: '수급', s_momentum: '모멘텀', s_value: '가치' },
    en: { trend: 'Trend & position', rs: 'Relative strength', flow_kr: 'Volume & Flow', flow_vol: 'Volume & Flow', momentum: 'Momentum', value: 'Valuation', s_trend: 'Trend', s_rs: 'RS', s_flow: 'Volume & Flow', s_momentum: 'Mom.', s_value: 'Valuation' },
    ja: { trend: 'トレンド・位置', rs: '相対強度', flow_kr: '需給・出来高', flow_vol: '売買代金・資金流入', momentum: 'モメンタム', value: 'バリュエーション', s_trend: 'トレンド', s_rs: '相対強度', s_flow: '需給', s_momentum: 'モメンタム', s_value: 'バリュエーション' },
    zh: { trend: '趋势·位置', rs: '相对强度', flow_kr: '资金·成交量', flow_vol: '成交额·资金流向', momentum: '动量', value: '估值', s_trend: '趋势', s_rs: '相对强度', s_flow: '资金', s_momentum: '动量', s_value: '估值' },
    id: { trend: 'Tren & posisi', rs: 'Kekuatan relatif', flow_kr: 'Arus & volume', flow_vol: 'Volume & Arus', momentum: 'Momentum', value: 'Valuasi', s_trend: 'Tren', s_rs: 'RS', s_flow: 'Arus', s_momentum: 'Mom.', s_value: 'Valuasi' }
  };
  function axisName(k, s) {
    var d = AXIS_L[state.lang] || AXIS_L.en;
    if (k === 'trend') return d.trend;
    if (k === 'rs') return d.rs;
    if (k === 'flow') return (s.flow && s.flow.model === 'kr_supply') ? d.flow_kr : d.flow_vol;
    if (k === 'momentum') return d.momentum;
    return d.value;
  }
  function axisShort(k) {
    var d = AXIS_L[state.lang] || AXIS_L.en;
    if (k === 'trend') return d.s_trend;
    if (k === 'rs') return d.s_rs;
    if (k === 'flow') return d.s_flow;
    if (k === 'momentum') return d.s_momentum;
    return d.s_value;
  }
  function axisKeys(s) { return s.model === 'etf4' ? ['trend', 'rs', 'flow', 'momentum'] : ['trend', 'rs', 'flow', 'momentum', 'value']; }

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
  var COUNTRY_ORDER = ['US', 'KR', 'JP', 'HK'];
  /* 기본 4개 탭 옆 More ▾ 드롭다운으로 전환하는 신규 6개 시장 */
  var MORE_KEYS = ['TW', 'IN', 'CA', 'AU', 'EU', 'ID'];
  var FLAGS = { US: '🇺🇸', KR: '🇰🇷', JP: '🇯🇵', HK: '🇭🇰', TW: '🇹🇼', IN: '🇮🇳', CA: '🇨🇦', AU: '🇦🇺', EU: '🇪🇺', ID: '🇮🇩' };
  var COUNTRY_TAG = { US: 'US', KR: 'KR', JP: 'JP', HK: 'CN/HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', EU: 'EU', ID: 'ID' };
  function closeMoreMenu() {
    var w = $('countryMoreWrap'); if (!w) return;
    w.classList.remove('open');
    var b = $('countryMoreBtn'); if (b) b.setAttribute('aria-expanded', 'false');
    var m = $('countryMoreMenu'); if (m) m.hidden = true;
  }
  function selectCountry(k) {
    closeMoreMenu();
    if (state.country === k) return;
    state.country = k; state.group = 'ALL'; state.q = '';
    $('search').value = ''; $('searchClear').classList.remove('show');
    store.set('stg_country', k);
    renderAll();
  }
  function renderHeader() {
    document.documentElement.lang = state.lang;
    var cs = $('countrySwitch'); cs.innerHTML = '';
    var order = COUNTRY_ORDER.filter(function (k) { return ORDER.indexOf(k) >= 0; });
    var extra = MORE_KEYS.filter(function (k) { return ORDER.indexOf(k) >= 0; });
    order.forEach(function (k) {
      var m = META.markets[k];
      var b = document.createElement('button'); b.type = 'button';
      b.setAttribute('aria-pressed', state.country === k ? 'true' : 'false');
      b.setAttribute('aria-label', langField(m, 'name') || k);
      b.title = langField(m, 'name') || k;
      b.innerHTML = '<span class="flag" aria-hidden="true">' + (FLAGS[k] || '') + '</span>' + esc(COUNTRY_TAG[k] || k);
      b.addEventListener('click', function () { selectCountry(k); });
      cs.appendChild(b);
    });
    var oldWrap = $('countryMoreWrap');
    if (oldWrap) oldWrap.parentNode.removeChild(oldWrap);
    if (extra.length) {
      var wrap = document.createElement('div'); wrap.className = 'more-wrap'; wrap.id = 'countryMoreWrap';
      var curExtra = extra.indexOf(state.country) >= 0;
      var mb = document.createElement('button'); mb.type = 'button'; mb.className = 'more-btn' + (curExtra ? ' active' : ''); mb.id = 'countryMoreBtn';
      mb.setAttribute('aria-haspopup', 'true'); mb.setAttribute('aria-expanded', 'false');
      mb.setAttribute('aria-label', t('x_country') + ' — More');
      mb.innerHTML = '<span class="mb-more">More <span aria-hidden="true">▾</span></span>' +
        '<span class="mb-cur"><span class="flag" aria-hidden="true">' + (FLAGS[state.country] || '') + '</span>' + esc(COUNTRY_TAG[state.country] || state.country) + ' ▾</span>';
      var menu = document.createElement('div'); menu.className = 'more-menu'; menu.id = 'countryMoreMenu'; menu.setAttribute('role', 'menu'); menu.hidden = true;
      extra.forEach(function (k) {
        var m = META.markets[k];
        var b = document.createElement('button'); b.type = 'button'; b.setAttribute('role', 'menuitemradio');
        b.setAttribute('aria-checked', state.country === k ? 'true' : 'false');
        b.setAttribute('aria-pressed', state.country === k ? 'true' : 'false');
        b.setAttribute('data-more-market', k);
        b.title = langField(m, 'name') || k;
        b.innerHTML = '<span class="flag" aria-hidden="true">' + (FLAGS[k] || '') + '</span><span class="mm-tag">' + esc(COUNTRY_TAG[k] || k) + '</span><span class="mm-name">' + esc(langField(m, 'market_name') || langField(m, 'name') || k) + '</span>';
        b.addEventListener('click', function (e) { e.stopPropagation(); selectCountry(k); });
        menu.appendChild(b);
      });
      mb.addEventListener('click', function (e) {
        e.stopPropagation();
        var open = !wrap.classList.contains('open');
        wrap.classList.toggle('open', open);
        mb.setAttribute('aria-expanded', open ? 'true' : 'false');
        menu.hidden = !open;
      });
      wrap.appendChild(mb); wrap.appendChild(menu);
      if (cs.parentNode) cs.parentNode.insertBefore(wrap, cs.nextSibling);
    }
    var ls = $('langSwitch'); ls.innerHTML = '';
    LANGS.forEach(function (lg) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = lg.toUpperCase();
      b.setAttribute('aria-pressed', state.lang === lg ? 'true' : 'false');
      b.setAttribute('aria-label', LANG_NAME[lg] || lg);
      b.title = LANG_NAME[lg] || lg;
      b.addEventListener('click', function () { setLang(lg); });
      ls.appendChild(b);
    });
    var m = curMeta(); var ix = MKTS[state.country].indices || [];
    var sub = $('brandSub');
    if (sub && m.base_date) sub.textContent = 'stocktierglobal.com · ' + String(m.base_date).slice(5) + ' ' + t('close_word');
    var top = $('topAsOf');
    if (top && m.base_date) top.textContent = String(m.base_date) + ' ' + t('close_word');
    var bar = $('indexBar'); bar.className = 'index-bar' + (ix.length === 1 ? ' n1' : (ix.length === 2 ? ' n2' : ''));
    bar.innerHTML = ix.map(function (i) {
      var n = langField(i, 'name') || i.name;
      return '<div class="index-box"><span class="ix-name">' + esc(n) + '</span>' +
        '<span class="ix-close mono">' + dec(i.close, 2) + '</span>' +
        '<span class="ix-chg ' + cls(i.change_pct) + '">' + arrow(i.change_pct) + ' ' + dec(i.change, Math.abs(i.change) >= 100 ? 0 : 2) + ' (' + pct(i.change_pct) + ')</span></div>';
    }).join('');
    $('asOf').textContent = langField(m, 'base_label') || m.base_label;
    $('asOfNote').textContent = t('exch_time') + (m.timezone || '');
    var ph = $('search'); ph.placeholder = t('search_ph'); ph.setAttribute('aria-label', t('search_ph'));
    $('sortLine').textContent = t('sort');
    applyAria();
    renderHomeLead(m);
  }
  function applyAria() {
    function set(id, key) { var el = $(id); if (el) el.setAttribute('aria-label', t(key)); }
    set('countrySwitch', 'x_country'); set('langSwitch', 'x_lang'); set('indexBar', 'x_indices');
    set('searchClear', 'search_clear'); set('groupTabs', 'x_group_filter'); set('gradeChips', 'x_grade_filter');
    set('moversSection', 'movers_title'); set('rules', 'x_rules'); set('footNav', 'x_foot_nav');
    set('detail', 'x_detail'); set('backBtn', 'x_back'); set('card', 'x_card'); set('verdict', 'verdict_title');
    set('community', 'community_title'); set('basisModal', 'x_basis'); set('infoModal', 'x_foot_nav');
    set('loginModal', 'login_title'); set('providers', 'x_providers'); set('detailLang', 'x_lang');
    var cb = document.querySelectorAll('[data-close]');
    for (var i = 0; i < cb.length; i++) cb[i].setAttribute('aria-label', t('x_close'));
  }
  function renderHomeLead(m) {
    var tg = $('homeTagline'), nt = $('homeTaglineNote'), db = $('distBar');
    if (!tg || !db) return;
    tg.textContent = t('tagline');
    if (nt) nt.textContent = t('tagline_note');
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

  function groupDefs() {
    var m = curMeta();
    var list = [{ key: 'ALL', label: t('all') }];
    (m.groups || []).forEach(function (g) { list.push({ key: g.key, label: langField(g, 'name') || g.name }); });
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
  function moverName(m) { return nmOf(m); }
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
  var RULES_TEXT = {
    KR: {
      ko: [
        ['<b>유니버스</b> — 코스피 시가총액 상위 200 풀에서 거래대금 상위 50종목(우선주·스팩·관리종목·거래정지 제외) + 코스닥 거래대금 상위 30종목(상장 이력 120거래일 미만 제외). 총 80종목.'],
        ['<b>5대 영역 100점</b> — 추세·위치 25 + 지수 대비 상대강도 25 + 수급·거래량 25 + 모멘텀 15 + 가치 10.'],
        ['<b>등급</b> — S 88+ (총점 88+·상대강도 20+·추세 20+·정배열 모두 충족) / A 70~87 / B 55~69 / C 55 미만. 상대강도 10점 이하 최대 A, 0점 최대 B, 60·120일선 하락 역배열 최대 A, 볼린저 하단 터치 후 양봉 전환 없으면 최대 B, 정배열 미충족 주식·당일 +7% 급등 최대 B, 손익비 1.5 미만 1단계 강등(단, 70점 이상으로 상한 게이트 적용 시 B 유지).'],
        ['<b>가격대</b> — 최근 120거래일 일봉(20/60/120일선, 볼린저밴드(20,2), RSI(14), ATR(14))으로 산출. 표시 %는 지지 참고대 평균 대비 거리.'],
        ['<b>수급·가치</b> — 최근 5거래일(KRX 정규장) 외국인·기관 순매수 일수. PER·PBR은 업종 평균(시총 상위 15종목 시총 가중 조화평균)과 비교, 적자·미산출은 5점 중립.'],
        ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산해 등급이 바뀐 종목. T-1 수급은 최근 5거래일 스냅샷에서 당일을 제외한 4거래일, 밸류에이션은 최신 펀더멘털을 동일 적용.']
      ],
      en: [
        ['<b>Universe</b> — KOSPI top 50 by trading value from the top-200 market-cap pool (preferred shares, SPACs, managed/halted names excluded) + KOSDAQ top 30 by trading value (listed ≥120 sessions). 80 names in total.'],
        ['<b>5-axis 100 points</b> — Trend & position 25 + Relative strength vs index 25 + Volume &amp; Flow 25 + Momentum 15 + Valuation 10.'],
        ['<b>Grades</b> — S ≥88 (total 88+, RS 20+, trend 20+, bullish alignment) / A 70–87 / B 55–69 / C &lt;55. RS ≤10 → max A, RS 0 → max B; falling 60/120-day bear alignment → max A; lower-band touch without bullish reversal → max B; stocks without bullish alignment or up ≥7% today → max B; risk/reward &lt;1.5 → one-step downgrade (a 70+ score capped at B stays at B).'],
        ['<b>Reference levels</b> — 120 sessions of daily OHLCV (20/60/120-day MAs, Bollinger 20,2, RSI 14, ATR 14). Percentages are measured against the support-zone average.'],
        ['<b>Volume &amp; Flow / Valuation</b> — Foreign & institutional net buying over the last 5 KRX sessions; PER·PBR compared with the industry average (top-15 by market cap, cap-weighted harmonic mean); loss-making or missing → neutral 5 pts.'],
        ['<b>Tier Movers</b> — Latest close (T) and the previous session (T-1) are scored by the same engine. T-1 volume & flow uses the 4 prior sessions of the latest 5-day snapshot; valuation uses the same latest fundamentals.']
      ],
      ja: [
        ['<b>ユニバース</b> — KOSPI時価総額上位200銘柄プールから売買代金上位50銘柄（優先株・SPAC・管理銘柄・売買停止は除外）＋KOSDAQ売買代金上位30銘柄（上場120営業日未満は除外）。計80銘柄。'],
        ['<b>5軸100点</b> — トレンド・位置 25 ＋ 指数比相対強度 25 ＋ 需給・出来高 25 ＋ モメンタム 15 ＋ バリュエーション 10。'],
        ['<b>評価</b> — S 88+（総合88+・相対強度20+・トレンド20+・順配列のすべて充足）／A 70〜87／B 55〜69／C 55未満。相対強度10点以下は上限A、0点は上限B、60・120日線下落の逆配列は上限A、下バンドタッチ後に陽線転換なしは上限B、順配列なしの個別株・当日+7%以上の急騰は上限B、リスクリワード1.5未満は1段階格下げ（ただし70点以上で上限制限の銘柄はB維持）。'],
        ['<b>参考価格帯</b> — 直近120営業日の日足（20/60/120日線、ボリンジャーバンド(20,2)、RSI(14)、ATR(14)）で算出。表示%はサポート参考帯平均比。'],
        ['<b>需給・バリュエーション</b> — 直近5営業日（KRX通常取引）の外国人・機関の純買い日数。PER・PBRは業種平均（時価総額上位15銘柄の時価総額加重調和平均）と比較、赤字・未算出は5点中立。'],
        ['<b>格付変動(Tier Movers)</b> — 最新終値日(T)と前営業日(T-1)を同じエンジンで計算し格付が変わった銘柄。T-1の需給は直近5営業日スナップショットから当日を除く4営業日、バリュエーションは最新ファンダメンタルを同様に適用。']
      ],
      zh: [
        ['<b>标的范围</b> — 从KOSPI市值前200只中按成交额取前50（剔除优先股、SPAC、管理类及停牌股）＋KOSDAQ成交额前30（上市不足120个交易日剔除）。共80只。'],
        ['<b>五轴100分</b> — 趋势与位置 25 ＋ 相对指数强度 25 ＋ 资金与成交量 25 ＋ 动量 15 ＋ 估值 10。'],
        ['<b>等级</b> — S 88+（总分88+、相对强度20+、趋势20+且多头排列全部满足）／A 70~87／B 55~69／C 55以下。相对强度≤10分最高A、0分最高B，60/120日均线下行空头排列最高A，触及布林下轨后未收阳线最高B，未形成多头排列的个股·当日大涨+7%以上最高B，盈亏比低于1.5降一档（但70分以上已受上限B限制的标的维持B）。'],
        ['<b>参考价位</b> — 以近120个交易日日线（20/60/120日均线、布林带(20,2)、RSI(14)、ATR(14)）计算。所示%为相对支撑参考区均值的距离。'],
        ['<b>资金与估值</b> — 近5个交易日（KRX常规交易）外资与机构净买入天数。PER·PBR与行业平均（市值前15只的市值加权调和平均）比较，亏损或未计算为5分中性。'],
        ['<b>等级变动(Tier Movers)</b> — 最新收盘日(T)与上一交易日(T-1)用同一引擎计算后等级发生变化的标的。']
      ]
    },
    US: {
      ko: [
        ['<b>유니버스</b> — v6 5장 미국 181종목/ETF: 지수·배당·섹터·채권·커버드콜 ETF 23 + 레버리지·인버스 ETF 6 + AI·반도체·메모리·파운드리·소프트웨어 41 + 빅테크·플랫폼·고변동 성장주 61 + 균형형 섹터 주도주 50.'],
        ['<b>5대 영역 100점(개별주)</b> — 추세 25 + 지수 대비 상대강도 25 + 거래대금·자금유입 25 + 모멘텀 15 + 가치 10. 미국 주식은 일별 투자자별 수급 데이터가 제한되어 거래대금 급증도(15)+5일 거래대금 추세(10)로 대체.'],
        ['<b>ETF 4축 100점</b> — 추세·이평선 30 + 기초지수 대비 상대강도 30 + 거래대금·자금유입 25 + RSI/변동성 모멘텀 15 (ATR 6% 이상 고변동성은 모멘텀 상한 8). 개별주 PER/PBR·수급 미적용.'],
        ['<b>레버리지·인버스 ETF</b> — 최대 B등급 상한, 하방 이탈 참고선 이탈폭 상한(지지 평균 대비 −8%), 일간 수익률 감쇠 경고 표시. 인버스는 기초지수 역방향 기준.'],
        ['<b>신규 상장</b> — 상장 이력 120거래일 미만(ANT 25일, SKHY 118일)은 60·120일선 등 장기 지표를 누락 처리하고 가용 단기 지표로 환산하거나 중립(50% 수준) 처리, 카드에 안내 문구 표시.'],
        ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산. 조기 폐장일(정규장 3.5시간 등)은 거래량을 6.5시간 기준으로 환산해 보정.'],
        ['<b>데이터</b> — Yahoo Finance chart(일봉 OHLCV)·quoteSummary(PER·PBR·시총·섹터). 섹터 평균은 시총 가중 조화평균(구성 2종목 미만 섹터는 미국 전체 평균으로 대체).']
      ],
      en: [
        ['<b>Universe</b> — v6 US 181 names: index/dividend/sector/bond/covered-call ETFs 23 + leveraged/inverse ETFs 6 + AI/semis/memory/foundry/software 41 + Big Tech/platform/high-volatility growth 61 + balanced sector leaders 50.'],
        ['<b>5-axis 100 points (stocks)</b> — Trend 25 + Relative strength vs index 25 + Volume &amp; Flow 25 + Momentum 15 + Valuation 10. US investor-level flow is limited, so trading-value surge (15) and 5-day trading-value trend (10) are used instead.'],
        ['<b>ETF 4-axis 100 points</b> — Trend/averages 30 + Relative strength vs underlying index 30 + Volume &amp; Flow 25 + RSI/volatility momentum 15 (ATR ≥6% caps momentum at 8). Company PER/PBR and investor flow are not applied.'],
        ['<b>Leveraged / inverse ETFs</b> — capped at grade B; exit-distance cap (downside exit limited to −8% below the support average); daily-reset volatility-decay warning. Inverse products are measured against the inverted underlying index.'],
        ['<b>New listings</b> — under 120 sessions (ANT 25, SKHY 118): 60/120-day MAs are left out without error and replaced by available short-term measures or neutral (50%); the card shows a notice.'],
        ['<b>Tier Movers</b> — latest close (T) and previous session (T-1) scored by the same engine. Early-close sessions (e.g. 3.5 trading hours) have volume normalised to a 6.5-hour session.'],
        ['<b>Data</b> — Yahoo Finance chart (daily OHLCV) and quoteSummary (PER, PBR, market cap, sector). Sector averages are cap-weighted harmonic means; single-stock sectors fall back to the US universe average.']
      ],
      ja: [
        ['<b>ユニバース</b> — v6 米国181銘柄/ETF：指数・配当・セクター・債券・カバードコールETF 23 ＋ レバレッジ・インバースETF 6 ＋ AI・半導体・メモリ・ファウンドリ・ソフトウェア 41 ＋ ビッグテック・プラットフォーム・高ボラ成長株 61 ＋ バランス型セクターリーダー 50。'],
        ['<b>5軸100点（個別株）</b> — トレンド 25 ＋ 指数比相対強度 25 ＋ 売買代金・資金流入 25 ＋ モメンタム 15 ＋ バリュエーション 10。米国株は投資家別の日次需給が限られるため、売買代金急増度(15)＋5日売買代金トレンド(10)で代替。'],
        ['<b>ETF 4軸100点</b> — トレンド・移動平均 30 ＋ 基礎指数比相対強度 30 ＋ 売買代金・資金流入 25 ＋ RSI/ボラティリティ・モメンタム 15（ATR 6%以上の高ボラはモメンタム上限8）。個別株PER/PBR・需給は非適用。'],
        ['<b>レバレッジ・インバースETF</b> — 上限B評価、下値離脱参考線の乖離幅上限（サポート平均比 −8%）、日次リターン減衰の警告を表示。インバースは基礎指数の逆方向基準。'],
        ['<b>新規上場</b> — 上場120営業日未満（ANT 25日、SKHY 118日）は60・120日線などの長期指標を欠損処理し、利用可能な短期指標で換算または中立（50%水準）として処理、カードに案内を表示。'],
        ['<b>格付変動(Tier Movers)</b> — 最新終値日(T)と前営業日(T-1)を同じエンジンで計算。短縮取引日（通常取引3.5時間など）は出来高を6.5時間基準に換算して補正。'],
        ['<b>データ</b> — Yahoo Finance chart（日足OHLCV）・quoteSummary（PER・PBR・時価総額・セクター）。セクター平均は時価総額加重調和平均（構成2銘柄未満は米国全体平均で代替）。']
      ],
      zh: [
        ['<b>标的范围</b> — v6 美股181只/ETF：指数·红利·板块·债券·备兑ETF 23 ＋ 杠杆·反向ETF 6 ＋ AI·半导体·存储·晶圆代工·软件 41 ＋ 大型科技·平台·高波动成长股 61 ＋ 均衡型板块龙头 50。'],
        ['<b>五轴100分（个股）</b> — 趋势 25 ＋ 相对指数强度 25 ＋ 成交额与资金流向 25 ＋ 动量 15 ＋ 估值 10。美股缺少每日投资者分类数据，改用成交额激增度(15)＋5日成交额趋势(10)替代。'],
        ['<b>ETF 四轴100分</b> — 趋势·均线 30 ＋ 相对基础指数强度 30 ＋ 成交额与资金流向 25 ＋ RSI/波动动量 15（ATR≥6%时动量上限8）。不适用个股PER/PBR与资金分类。'],
        ['<b>杠杆·反向ETF</b> — 最高B级，适用下行离场参考线跌幅上限（支撑均值下方−8%），并显示每日收益损耗警示。反向产品以基础指数反向为基准。'],
        ['<b>新上市</b> — 上市不足120个交易日（ANT 25日、SKHY 118日）的60/120日均线等长期指标按缺失处理，以可用短期指标折算或按中性（50%水平）处理，并在卡片提示。'],
        ['<b>等级变动(Tier Movers)</b> — 最新收盘日(T)与上一交易日(T-1)用同一引擎计算。半日市（如3.5小时交易）成交量按6.5小时基准换算修正。'],
        ['<b>数据</b> — Yahoo Finance chart（日线OHLCV）与 quoteSummary（PER·PBR·市值·板块）。板块平均为市值加权调和平均（板块仅1只时以美股全体平均替代）。']
      ]
    },
    JP: {
      ko: [
        ['<b>유니버스</b> — 도쿄증권거래소 대표 대형주 51종목: 반도체·전자·IT·통신 21 + 자동차·중공업·소재·에너지 8 + 금융·상사·부동산 10 + 소비재·헬스케어·엔터 12. Yahoo Finance 1년 일봉(최신 거래일이 닛케이 225와 일치)과 펀더멘털 조회가 안정적인 종목만 편입.'],
        ['<b>5대 영역 100점</b> — 추세·위치 25 + 닛케이 225 대비 상대강도 25 + 거래대금·자금유입 25 + 모멘텀 15 + 가치 10. 일본 주식은 일별 투자자별 수급 데이터가 제한되어 거래대금 급증도(15)+5일 거래대금 추세(10)로 대체.'],
        ['<b>등급</b> — S 88+ (총점 88+·상대강도 20+·추세 20+·정배열 모두 충족) / A 70~87 / B 55~69 / C 55 미만. 상대강도 10점 이하 최대 A, 0점 최대 B, 60·120일선 하락 역배열 최대 A, 볼린저 하단 터치 후 양봉 전환 없으면 최대 B, 정배열 미충족 주식·당일 +7% 급등 최대 B, 손익비 1.5 미만 1단계 강등(단, 70점 이상으로 상한 게이트 적용 시 B 유지).'],
        ['<b>가격대</b> — 최근 일봉(20/60/120일선, 볼린저밴드(20,2), RSI(14), ATR(14))으로 산출. 엔화(¥) 정수 표시, 표시 %는 지지 참고대 평균 대비 거리.'],
        ['<b>가치</b> — PER·PBR을 같은 섹터 평균(시총 가중 조화평균, 구성 2종목 이상)과 비교(구성 1종목 섹터는 일본 전체 평균). 적자·미산출은 5점 중립.'],
        ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산해 등급이 바뀐 종목. 전일(T-1)은 최신 봉을 제외한 전일까지의 시계열로 산출.'],
        ['<b>데이터</b> — Yahoo Finance chart(일봉 OHLCV)·quoteSummary(PER·PBR·시총·섹터). 도쿄 정규장(09:00–15:30 JST) 종가 기준.']
      ],
      en: [
        ['<b>Universe</b> — 51 Tokyo Stock Exchange large caps: semiconductors/electronics/IT/telecom 21 + autos/heavy industry/materials/energy 8 + finance/trading houses/real estate 10 + consumer/healthcare/entertainment 12. Only names with a complete Yahoo Finance 1-year daily history (latest session matches the Nikkei 225) and stable fundamentals are included.'],
        ['<b>5-axis 100 points</b> — Trend & position 25 + Relative strength vs Nikkei 225 25 + Volume &amp; Flow 25 + Momentum 15 + Valuation 10. Japanese investor-level flow is limited, so trading-value surge (15) and 5-day trading-value trend (10) are used instead.'],
        ['<b>Grades</b> — S ≥88 (total 88+, RS 20+, trend 20+, bullish alignment) / A 70–87 / B 55–69 / C &lt;55. RS ≤10 → max A, RS 0 → max B; falling 60/120-day bear alignment → max A; lower-band touch without bullish reversal → max B; stocks without bullish alignment or up ≥7% today → max B; risk/reward &lt;1.5 → one-step downgrade (a 70+ score capped at B stays at B).'],
        ['<b>Reference levels</b> — daily OHLCV (20/60/120-day MAs, Bollinger 20,2, RSI 14, ATR 14). Prices are shown in yen (¥, integer); percentages are measured against the support-zone average.'],
        ['<b>Valuation</b> — PER·PBR compared with the sector average (cap-weighted harmonic mean, 2+ members; single-stock sectors use the Japan universe average). Loss-making or missing → neutral 5 pts.'],
        ['<b>Tier Movers</b> — latest close (T) and previous session (T-1) scored by the same engine; T-1 uses the series up to the prior session.'],
        ['<b>Data</b> — Yahoo Finance chart (daily OHLCV) and quoteSummary (PER, PBR, market cap, sector). Tokyo regular session (09:00–15:30 JST) close.']
      ],
      ja: [
        ['<b>ユニバース</b> — 東京証券取引所の代表的な大型株51銘柄：半導体・電子・IT・通信 21 ＋ 自動車・重工業・素材・エネルギー 8 ＋ 金融・商社・不動産 10 ＋ 消費財・ヘルスケア・エンタメ 12。Yahoo Financeの1年日足（最新取引日が日経平均と一致）とファンダメンタル取得が安定した銘柄のみ採用。'],
        ['<b>5軸100点</b> — トレンド・位置 25 ＋ 日経平均比相対強度 25 ＋ 売買代金・資金流入 25 ＋ モメンタム 15 ＋ バリュエーション 10。日本株は投資家別の日次需給が限られるため、売買代金急増度(15)＋5日売買代金トレンド(10)で代替。'],
        ['<b>評価</b> — S 88+（総合88+・相対強度20+・トレンド20+・順配列のすべて充足）／A 70〜87／B 55〜69／C 55未満。相対強度10点以下は上限A、0点は上限B、60・120日線下落の逆配列は上限A、下バンドタッチ後に陽線転換なしは上限B、順配列なしの個別株・当日+7%以上の急騰は上限B、リスクリワード1.5未満は1段階格下げ（ただし70点以上で上限制限の銘柄はB維持）。'],
        ['<b>参考価格帯</b> — 日足（20/60/120日線、ボリンジャーバンド(20,2)、RSI(14)、ATR(14)）で算出。円（¥）整数表示、表示%はサポート参考帯平均比。'],
        ['<b>バリュエーション</b> — PER・PBRを同一セクター平均（時価総額加重調和平均、構成2銘柄以上）と比較（構成1銘柄セクターは日本全体平均）。赤字・未算出は5点中立。'],
        ['<b>格付変動(Tier Movers)</b> — 最新終値日(T)と前営業日(T-1)を同じエンジンで計算し格付が変わった銘柄。T-1は最新日を除いた前日までの系列で算出。'],
        ['<b>データ</b> — Yahoo Finance chart（日足OHLCV）・quoteSummary（PER・PBR・時価総額・セクター）。東京通常取引（09:00–15:30 JST）終値基準。']
      ],
      zh: [
        ['<b>标的范围</b> — 东京证券交易所代表大型股51只：半导体·电子·IT·通信 21 ＋ 汽车·重工业·材料·能源 8 ＋ 金融·商社·房地产 10 ＋ 消费·医疗健康·娱乐 12。仅收录 Yahoo Finance 1年日线完整（最新交易日与日经225一致）且基本面数据稳定的标的。'],
        ['<b>五轴100分</b> — 趋势与位置 25 ＋ 相对日经225强度 25 ＋ 成交额与资金流向 25 ＋ 动量 15 ＋ 估值 10。日本股票缺少每日投资者分类数据，改用成交额激增度(15)＋5日成交额趋势(10)替代。'],
        ['<b>等级</b> — S 88+（总分88+、相对强度20+、趋势20+且多头排列全部满足）／A 70~87／B 55~69／C 55以下。相对强度≤10分最高A、0分最高B，60/120日均线下行空头排列最高A，触及布林下轨后未收阳线最高B，未形成多头排列的个股·当日大涨+7%以上最高B，盈亏比低于1.5降一档（但70分以上已受上限B限制的标的维持B）。'],
        ['<b>参考价位</b> — 以日线（20/60/120日均线、布林带(20,2)、RSI(14)、ATR(14)）计算。以日元(¥)整数显示，所示%为相对支撑参考区均值的距离。'],
        ['<b>估值</b> — PER·PBR与同板块平均（市值加权调和平均，成员2只以上）比较（仅1只的板块以日本全体平均替代）。亏损或未计算为5分中性。'],
        ['<b>等级变动(Tier Movers)</b> — 最新收盘日(T)与上一交易日(T-1)用同一引擎计算后等级发生变化的标的。'],
        ['<b>数据</b> — Yahoo Finance chart（日线OHLCV）与 quoteSummary（PER·PBR·市值·板块）。以东京常规交易（09:00–15:30 JST）收盘价为准。']
      ]
    },
    HK: {
      ko: [
        ['<b>유니버스</b> — 홍콩증권거래소 대표 중국·홍콩 대형주 50종목: 인터넷·플랫폼·게임 11 + 반도체·하드웨어·전기차 11 + 금융·보험 10 + 통신·에너지·소재·부동산 8 + 소비재·헬스케어 10. 1년 일봉(최신 거래일이 항셍지수와 일치)과 펀더멘털 조회가 안정적인 종목만 편입(상장 120거래일 미만·ETF 제외).'],
        ['<b>5대 영역 100점</b> — 추세·위치 25 + 항셍지수 대비 상대강도 25 + 거래대금·자금유입 25 + 모멘텀 15 + 가치 10. 수급은 거래대금 급증도(15)+5일 거래대금 추세(10)로 대체.'],
        ['<b>등급</b> — S 88+ (총점 88+·상대강도 20+·추세 20+·정배열 모두 충족) / A 70~87 / B 55~69 / C 55 미만. 상대강도 10점 이하 최대 A, 0점 최대 B, 60·120일선 하락 역배열 최대 A, 볼린저 하단 터치 후 양봉 전환 없으면 최대 B, 정배열 미충족 주식·당일 +7% 급등 최대 B, 손익비 1.5 미만 1단계 강등(단, 70점 이상으로 상한 게이트 적용 시 B 유지).'],
        ['<b>가격대</b> — 최근 일봉(20/60/120일선, 볼린저밴드(20,2), RSI(14), ATR(14))으로 산출. 홍콩달러(HK$) 소수 2자리 표시. 반일 거래일(크리스마스 이브 오전장 등)은 거래량을 정규장 기준으로 환산.'],
        ['<b>가치</b> — PER·PBR을 같은 섹터 평균(시총 가중 조화평균, 구성 2종목 이상)과 비교(구성 1종목 섹터는 홍콩/중국 전체 평균). 적자·미산출은 5점 중립.'],
        ['<b>등급 변동(Tier Movers)</b> — 최신 종가일(T)과 직전 거래일(T-1)을 같은 엔진으로 계산해 등급이 바뀐 종목.'],
        ['<b>데이터</b> — Yahoo Finance chart(일봉 OHLCV)·quoteSummary(PER·PBR·시총·섹터). 홍콩 정규장(HKT) 종가 기준.']
      ],
      en: [
        ['<b>Universe</b> — 50 Hong Kong / China large caps on HKEX: internet/platform/gaming 11 + semiconductors/hardware/EV 11 + finance/insurance 10 + telecom/energy/materials/property 8 + consumer/healthcare 10. Only names with a complete Yahoo Finance 1-year daily history (latest session matches the Hang Seng Index) and stable fundamentals (listed ≥120 sessions; ETFs excluded).'],
        ['<b>5-axis 100 points</b> — Trend & position 25 + Relative strength vs Hang Seng Index 25 + Volume &amp; Flow 25 + Momentum 15 + Valuation 10. Volume &amp; Flow is proxied by trading-value surge (15) and 5-day trading-value trend (10).'],
        ['<b>Grades</b> — S ≥88 (total 88+, RS 20+, trend 20+, bullish alignment) / A 70–87 / B 55–69 / C &lt;55. RS ≤10 → max A, RS 0 → max B; falling 60/120-day bear alignment → max A; lower-band touch without bullish reversal → max B; stocks without bullish alignment or up ≥7% today → max B; risk/reward &lt;1.5 → one-step downgrade (a 70+ score capped at B stays at B).'],
        ['<b>Reference levels</b> — daily OHLCV (20/60/120-day MAs, Bollinger 20,2, RSI 14, ATR 14). Prices in Hong Kong dollars (HK$, 2 decimals). Volumes on half-day sessions (e.g. Christmas Eve morning) are normalised to a full session.'],
        ['<b>Valuation</b> — PER·PBR compared with the sector average (cap-weighted harmonic mean, 2+ members; single-stock sectors use the HK/China universe average). Loss-making or missing → neutral 5 pts.'],
        ['<b>Tier Movers</b> — latest close (T) and previous session (T-1) scored by the same engine.'],
        ['<b>Data</b> — Yahoo Finance chart (daily OHLCV) and quoteSummary (PER, PBR, market cap, sector). Hong Kong regular session (HKT) close.']
      ],
      ja: [
        ['<b>ユニバース</b> — 香港証券取引所の中国・香港大型株50銘柄：インターネット・プラットフォーム・ゲーム 11 ＋ 半導体・ハードウェア・EV 11 ＋ 金融・保険 10 ＋ 通信・エネルギー・素材・不動産 8 ＋ 消費財・ヘルスケア 10。1年日足（最新取引日がハンセン指数と一致）とファンダメンタル取得が安定した銘柄のみ採用（上場120営業日未満・ETFは除外）。'],
        ['<b>5軸100点</b> — トレンド・位置 25 ＋ ハンセン指数比相対強度 25 ＋ 売買代金・資金流入 25 ＋ モメンタム 15 ＋ バリュエーション 10。需給は売買代金急増度(15)＋5日売買代金トレンド(10)で代替。'],
        ['<b>評価</b> — S 88+（総合88+・相対強度20+・トレンド20+・順配列のすべて充足）／A 70〜87／B 55〜69／C 55未満。相対強度10点以下は上限A、0点は上限B、60・120日線下落の逆配列は上限A、下バンドタッチ後に陽線転換なしは上限B、順配列なしの個別株・当日+7%以上の急騰は上限B、リスクリワード1.5未満は1段階格下げ（ただし70点以上で上限制限の銘柄はB維持）。'],
        ['<b>参考価格帯</b> — 日足（20/60/120日線、ボリンジャーバンド(20,2)、RSI(14)、ATR(14)）で算出。香港ドル（HK$）小数2桁表示。半日取引日（クリスマスイブ午前など）は出来高を通常取引日ベースに換算。'],
        ['<b>バリュエーション</b> — PER・PBRを同一セクター平均（時価総額加重調和平均、構成2銘柄以上）と比較（構成1銘柄セクターは香港・中国全体平均）。赤字・未算出は5点中立。'],
        ['<b>格付変動(Tier Movers)</b> — 最新終値日(T)と前営業日(T-1)を同じエンジンで計算し格付が変わった銘柄。'],
        ['<b>データ</b> — Yahoo Finance chart（日足OHLCV）・quoteSummary（PER・PBR・時価総額・セクター）。香港通常取引（HKT）終値基準。']
      ],
      zh: [
        ['<b>标的范围</b> — 香港交易所中国·香港代表大型股50只：互联网·平台·游戏 11 ＋ 半导体·硬件·电动车 11 ＋ 金融·保险 10 ＋ 通信·能源·材料·房地产 8 ＋ 消费·医疗健康 10。仅收录1年日线完整（最新交易日与恒生指数一致）且基本面数据稳定的标的（上市不足120个交易日及ETF除外）。'],
        ['<b>五轴100分</b> — 趋势与位置 25 ＋ 相对恒生指数强度 25 ＋ 成交额与资金流向 25 ＋ 动量 15 ＋ 估值 10。资金以成交额激增度(15)＋5日成交额趋势(10)替代。'],
        ['<b>等级</b> — S 88+（总分88+、相对强度20+、趋势20+且多头排列全部满足）／A 70~87／B 55~69／C 55以下。相对强度≤10分最高A、0分最高B，60/120日均线下行空头排列最高A，触及布林下轨后未收阳线最高B，未形成多头排列的个股·当日大涨+7%以上最高B，盈亏比低于1.5降一档（但70分以上已受上限B限制的标的维持B）。'],
        ['<b>参考价位</b> — 以日线（20/60/120日均线、布林带(20,2)、RSI(14)、ATR(14)）计算。以港币(HK$)两位小数显示。半日市（如平安夜上午）成交量已按全日基准换算。'],
        ['<b>估值</b> — PER·PBR与同板块平均（市值加权调和平均，成员2只以上）比较（仅1只的板块以香港/中国全体平均替代）。亏损或未计算为5分中性。'],
        ['<b>等级变动(Tier Movers)</b> — 最新收盘日(T)与上一交易日(T-1)用同一引擎计算后等级发生变化的标的。'],
        ['<b>数据</b> — Yahoo Finance chart（日线OHLCV）与 quoteSummary（PER·PBR·市值·板块）。以香港常规交易（HKT）收盘价为准。']
      ]
    }
  };
  var RULES_TEXT_ID = {
    KR: [
      ['<b>Universe</b> — 50 saham KOSPI dengan nilai transaksi terbesar dari kumpulan 200 kapitalisasi terbesar (saham preferen, SPAC, saham pengawasan/halt dikecualikan) + 30 saham KOSDAQ menurut nilai transaksi (tercatat ≥120 sesi). Total 80 saham.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs indeks 25 + Arus & volume 25 + Momentum 15 + Valuasi 10.'],
      ['<b>Peringkat</b> — S ≥88 (total 88+, RS 20+, tren 20+, susunan naik) / A 70–87 / B 55–69 / C &lt;55. RS ≤10 → maks A, RS 0 → maks B; susunan bearish MA 60/120 hari menurun → maks A; menyentuh pita bawah tanpa pembalikan bullish → maks B; saham tanpa susunan naik atau melonjak ≥7% hari ini → maks B; risk/reward &lt;1.5 → turun satu tingkat (skor 70+ yang dibatasi di B tetap B).'],
      ['<b>Level referensi</b> — 120 sesi OHLCV harian (MA 20/60/120 hari, Bollinger 20,2, RSI 14, ATR 14). Persentase diukur terhadap rata-rata zona support.'],
      ['<b>Arus & valuasi</b> — Beli bersih asing & institusi pada 5 sesi KRX terakhir. PER·PBR dibanding rata-rata industri (15 saham kapitalisasi teratas, rata-rata harmonik tertimbang kapitalisasi); merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — Penutupan terbaru (T) dan sesi sebelumnya (T-1) dinilai dengan mesin yang sama.'],
    ],
    US: [
      ['<b>Universe</b> — v6 AS 181 saham/ETF: ETF indeks·dividen·sektor·obligasi·covered-call 23 + ETF leveraged·inverse 6 + AI·semikonduktor·memori·foundry·software 41 + Big Tech·platform·pertumbuhan volatil tinggi 61 + pemimpin sektor seimbang 50.'],
      ['<b>5 sumbu 100 poin (saham)</b> — Tren 25 + Kekuatan relatif vs indeks 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Data arus per investor di AS terbatas, sehingga dipakai lonjakan nilai transaksi (15) + tren nilai transaksi 5 hari (10).'],
      ['<b>ETF 4 sumbu 100 poin</b> — Tren·MA 30 + Kekuatan relatif vs indeks dasar 30 + Volume &amp; Arus 25 + momentum RSI/volatilitas 15 (ATR ≥6% membatasi momentum di 8).'],
      ['<b>ETF leveraged/inverse</b> — maksimal peringkat B, batas jarak exit (tidak lebih dari −8% di bawah rata-rata support), peringatan peluruhan volatilitas harian.'],
      ['<b>IPO baru</b> — kurang dari 120 sesi (ANT 25, SKHY 118): MA 60/120 hari tidak tersedia dan diganti ukuran jangka pendek yang tersedia atau netral (50%); kartu menampilkan pemberitahuan.'],
      ['<b>Pergeseran Tieri</b> — Penutupan terbaru (T) dan sesi sebelumnya (T-1) dinilai mesin yang sama. Sesi tutup lebih awal volume dinormalisasi ke sesi 6,5 jam.'],
      ['<b>Data</b> — Yahoo Finance chart (OHLCV harian) dan quoteSummary (PER, PBR, kapitalisasi, sektor). Rata-rata sektor: harmonik tertimbang kapitalisasi.'],
    ],
    JP: [
      ['<b>Universe</b> — 51 saham besar Bursa Tokyo: semikonduktor·elektronik·IT·telekomunikasi 21 + otomotif·industri berat·material·energi 8 + keuangan·perdagangan umum·properti 10 + konsumen·kesehatan·hiburan 12. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan Nikkei 225) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs Nikkei 225 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Data arus per investor terbatas → lonjakan nilai transaksi (15) + tren nilai transaksi 5 hari (10).'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; RS ≤10 maks A, RS 0 maks B; susunan bearish MA 60/120 menurun maks A; sentuh pita bawah tanpa candle bullish maks B; tanpa susunan naik atau melonjak ≥7% hari ini maks B; risk/reward &lt;1.5 turun satu tingkat (skor 70+ yang dibatasi di B tetap B).'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120 hari, Bollinger 20,2, RSI 14, ATR 14). Harga dalam yen (¥) bilangan bulat; persentase terhadap rata-rata support.'],
      ['<b>Valuasi</b> — PER·PBR dibanding rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Jepang). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama; T-1 memakai seri hingga sesi sebelumnya.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler Tokyo (09:00–15:30 JST) pada penutupan.'],
    ],
    HK: [
      ['<b>Universe</b> — 50 saham besar Hong Kong/Tiongkok di HKEX: internet·platform·gim 11 + semikonduktor·perangkat keras·EV 11 + keuangan·asuransi 10 + telekomunikasi·energi·material·properti 8 + konsumen·kesehatan 10. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan Hang Seng Index) dan fundamental stabil (≥120 sesi; ETF dikecualikan).'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs Hang Seng 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus diproksi dengan lonjakan nilai transaksi (15) + tren 5 hari (10).'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam dolar Hong Kong (HK$, 2 desimal). Volume sesi setengah hari dinormalisasi ke sesi penuh.'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata HK/Tiongkok). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler Hong Kong (HKT) pada penutupan.'],
    ],
    TW: [
      ['<b>Universe</b> — 50 saham besar Bursa Taiwan (TWSE): semikonduktor·elektronik·AI 20 + keuangan·asuransi 14 + industri·material·energi·konsumen 13 + telekomunikasi 3. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan indeks Taiwan Weighted) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs indeks Taiwan Weighted (TWII) 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam dolar Taiwan Baru (NT$, 2 desimal).'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Taiwan). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler TWSE (09:00–13:30 TST) pada penutupan.'],
    ],
    IN: [
      ['<b>Universe</b> — 49 saham besar Bursa Nasional India (NSE): IT·software 6 + bank·NBFC·asuransi 12 + energi·material·industri 14 + konsumen·otomotif·telekomunikasi 13 + farmasi·kesehatan·infrastruktur 4. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan Nifty 50) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs Nifty 50 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam rupee India (₹, 2 desimal).'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata India). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler NSE (09:15–15:30 IST) pada penutupan.'],
    ],
    CA: [
      ['<b>Universe</b> — 36 saham besar Bursa Toronto (TSX): bank·asuransi·manajemen aset 10 + energi·pipeline 7 + software·layanan informasi 4 + perkeretaapian·pertambangan·industri 8 + telekomunikasi·ritel·konsumen 7. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan S&amp;P/TSX Composite) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs S&amp;P/TSX Composite 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam dolar Kanada (C$, 2 desimal).'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Kanada). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler TSX (ET) pada penutupan.'],
    ],
    AU: [
      ['<b>Universe</b> — 36 saham besar Bursa Australia (ASX): pertambangan·energi 7 + bank·asuransi·bursa 8 + kesehatan 6 + telekomunikasi·software·media 8 + ritel·infrastruktur·industri 7. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan S&amp;P/ASX 200) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs S&amp;P/ASX 200 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam dolar Australia (A$, 2 desimal).'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Australia). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler ASX (AEST) pada penutupan.'],
    ],
    EU: [
      ['<b>Universe</b> — 50 saham besar 6 bursa Eropa (Amsterdam·Paris·Frankfurt·London·Zurich·Kopenhagen): teknologi·industri 11 + barang mewah·konsumen 10 + keuangan·asuransi 10 + kesehatan·farmasi 7 + energi·material·utilitas 8 + telekomunikasi·barang konsumsi 4. Hanya yang riwayat 1 tahun lengkap dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs STOXX Europe 600 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam mata uang lokal masing-masing saham (€, £, CHF, kr); saham London dikonversi dari pence (GBp) ke pound (£).'],
      ['<b>Kalender bursa</b> — Hari libur tiap bursa berbeda, jadi kartu saham memakai tanggal sesi terbaru bursanya masing-masing.'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Eropa). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary.'],
    ],
    ID: [
      ['<b>Universe</b> — 35 saham besar Bursa Efek Indonesia (IDX): bank·keuangan syariah 6 + telekomunikasi·digital 5 + energi·pertambangan·kimia 10 + konsumen·kesehatan 10 + industri·infrastruktur 4. Hanya yang riwayat 1 tahun lengkap (sesi terbaru sama dengan IDX Composite) dan fundamental stabil.'],
      ['<b>5 sumbu 100 poin</b> — Tren & posisi 25 + Kekuatan relatif vs IDX Composite (JKSE) 25 + Volume &amp; Arus 25 + Momentum 15 + Valuasi 10. Arus memakai nilai transaksi dan tren nilai transaksi 5 hari.'],
      ['<b>Peringkat</b> — S ≥88 / A 70–87 / B 55–69 / C &lt;55; gerbang RS, susunan bearish, pita bawah, tanpa susunan naik (maks B), lonjakan harian (maks B), dan risk/reward sama seperti di atas.'],
      ['<b>Level referensi</b> — OHLCV harian (MA 20/60/120, Bollinger 20,2, RSI 14, ATR 14). Harga dalam rupiah (Rp) dengan pemisah ribuan, bilangan bulat.'],
      ['<b>Valuasi</b> — PER·PBR vs rata-rata sektor (harmonik tertimbang kapitalisasi, ≥2 saham; sektor 1 saham memakai rata-rata Indonesia). Merugi/tidak tersedia → netral 5 poin.'],
      ['<b>Pergeseran Tieri</b> — T dan T-1 dinilai mesin yang sama.'],
      ['<b>Data</b> — Yahoo Finance chart &amp; quoteSummary; sesi reguler IDX (WIB) pada penutupan.'],
    ],
  };
  function rulesList() {
    var byMk = RULES_TEXT[state.country] || RULES_TEXT.US;
    if (state.lang === 'id' && RULES_TEXT_ID[state.country]) return RULES_TEXT_ID[state.country];
    return byMk[state.lang] || byMk.en;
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
      html += '<a href="' + l[0] + '/?lang=' + state.lang + '" data-foot="' + l[0] + '">' + esc(t(l[1])) + '</a>';
    });
    html += '<span class="fn-dot" aria-hidden="true">·</span><a class="fn-x" href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer" aria-label="' + esc(t('x_follow')) + '"><span aria-hidden="true">𝕏</span> @Stocktierglobal</a>';
    el.innerHTML = html;
  }
  function openSiteInfo(slug, label) {
    $('infoTitle').textContent = label;
    $('infoBody').innerHTML = '<p class="info-lead">' + esc(t('info_lead', { name: label })) + '</p>' +
      '<a class="info-link" href="' + SITE_ORIGIN + slug + '/?lang=' + state.lang + '" target="_blank" rel="noopener noreferrer">' + esc(t('info_open', { name: label })) + ' ↗</a>' +
      '<p class="info-note">' + esc(t('info_note')) + '</p>';
    showModal('infoModal');
  }
  function renderRules() {
    var m = curMeta();
    var items = rulesList().map(function (r) { return '<li>' + r[0] + '</li>'; }).join('');
    var extra = m.leverage_warning ? langField(m, 'leverage_warning') : '';
    $('rules').innerHTML = '<h2>' + esc(t('rules_title')) + '</h2><ul>' + items + '</ul>' +
      '<p style="margin:8px 0 0">' + esc(langField(m, 'data_note')) + '</p>' +
      (extra ? '<p style="margin:6px 0 0">' + esc(extra) + '</p>' : '');
    $('footDisclaimer').textContent = langField(META, 'disclaimer') + ' · ' + t('foot_extra') + ' · Stocktier Global · stocktierglobal.com';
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
      var pv = { x: t('prov_label_x'), google: t('prov_label_google'), kakao: t('prov_label_kakao'), naver: t('prov_label_naver') }[c.provider] || c.provider;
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
        '<div class="card-asof mono">' + esc(t('as_of')) + ' ' + esc(s.base_date) + '</div>' +
      '</div>' +
    '</div>' +
    '<div class="card-levels">' +
      '<div class="lv lv-sup"><label>' + esc(t('lv_support')) + '</label>' + supportLines(lv, cur).map(function (ln) { return lvVal(ln); }).join('') + (isSingleSupport(lv) ? '' : '<small class="lv-avg" style="font-size:' + lvAvgFs(supAvgTxt) + 'px">' + esc(supAvgTxt) + '</small>') + '</div>' +
      '<div class="lv"><label>' + esc(t('lv_resistance')) + '</label>' + lvVal(price(lv.resistance, cur)) + '<small class="' + (lv.pct_to_resistance_from_close >= 0 ? 'pct-pos' : 'pct-neg') + '">' + pctClose(lv.pct_to_resistance_from_close) + '</small></div>' +
      '<div class="lv"><label>' + esc(t('lv_exit')) + '</label>' + lvVal(price(lv.exit, cur)) + '<small class="pct-neg">' + pctClose(lv.pct_to_exit_from_close) + '</small></div>' +
    '</div>' +
    '<div class="lv-note">' + esc(t('lv_note', { avg: price(lv.support_avg, cur), res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support), rr: lv.risk_reward.toFixed(2), basis: langField(lv, 'resistance_basis') })) + '</div>' +
    warnHTML +
    '<div class="card-sec-title">' + esc(isEtf ? t('sec_axes4') : t('sec_axes5')) + '</div><div class="axes">' + axes + '</div>' +
    '<div class="card-sec-title">' + esc(t('sec_points')) + '</div><div class="points">' + pts + '</div>' +
    '<div class="card-foot">' + esc(t('card_disclaimer')) + '</div>' +
    '<div class="card-brand"><span>STOCKTIER GLOBAL · stocktierglobal.com</span><span>' + esc(t('as_of')) + ' ' + esc(s.base_date) + '</span></div>';
  }

  function judgeText(s, k) {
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
        return 'Last 5 sessions foreign & institutional net buying: both ' + f.both_buy_days + 'd · single ' + f.single_buy_days + 'd (foreign streak ' + f.foreign_consec_buy + 'd) · Volume ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')';
      }
      var s1;
      if (lg === 'ko') s1 = '거래대금 20일 평균 대비 ' + f.volume_ratio_pct + '% (' + st(f, 'volume_state') + ')';
      else if (lg === 'ja') s1 = '売買代金は20日平均比 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
      else if (lg === 'zh') s1 = '成交额为20日平均的 ' + f.volume_ratio_pct + '%（' + st(f, 'volume_state') + '）';
      else if (lg === 'id') s1 = 'Nilai transaksi ' + f.volume_ratio_pct + '% dari rata-rata 20 hari (' + st(f, 'volume_state') + ')';
      else s1 = 'Trading value ' + f.volume_ratio_pct + '% of 20-day avg (' + st(f, 'volume_state') + ')';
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
      var perTxt = 'PER ' + v.per.toFixed(2) + 'x';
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
      var pbrTxt = 'PBR ' + v.pbr.toFixed(2) + 'x';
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
  function verdictHTML(s) {
    var rows = axisKeys(s).map(function (k) {
      return '<div class="judge-row"><span class="j-label">' + esc(axisName(k, s)) + '</span><span class="j-desc">' + esc(judgeText(s, k)) + '</span><span class="j-score">' + fmtScore(s.breakdown[k]) + '/' + s.breakdown_max[k] + '</span></div>';
    }).join('');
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
    var rows = axisKeys(s).map(function (k) {
      return '<div class="judge-row"><span class="j-label">' + esc(axisName(k, s)) + '</span><span class="j-desc">' + esc(judgeText(s, k)) + '</span><span class="j-score">' + fmtScore(s.breakdown[k]) + '/' + s.breakdown_max[k] + '</span></div>';
    }).join('');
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
      cell(t('m_rr'), lv.risk_reward.toFixed(2), esc(t('m_rr_sub')) + ' · ' + esc(t('m_rr_close', { v: lv.risk_reward_from_close != null ? lv.risk_reward_from_close.toFixed(2) : '-' })) ) +
      cell(t('m_res_basis'), esc(langField(lv, 'resistance_basis')), esc(t('m_sup_basis') + ' ' + langField(lv, 'support_basis'))) +
      cell(t('m_hist'), s.history_days + ' ' + t('sessions_word'), esc(s.flags.new_listing ? t('hist_new') : t('hist_ok'))) +
      cell(t('m_prev'), s.prev ? (s.prev.grade + ' · ' + fmtScore(s.prev.score)) : '-', s.prev ? (esc(s.prev.date) + ' · ' + (s.prev.delta > 0 ? '+' : '') + s.prev.delta + t('score_pts')) : '');
    var notes = langList(s, 'notes');
    var notices = langList(s, 'notices');
    return '<div class="basis-h">' + esc(t('basis_judge')) + '</div><div class="judge">' + rows + '</div>' +
      (notes.length ? '<ul class="note-list">' + notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : '') +
      (notices.length ? '<div class="basis-h">' + esc(t('basis_notices')) + '</div><div class="notice-list">' + notices.map(function (n) { return '<div class="notice ' + (s.flags.leveraged ? 'warn' : 'info') + '">' + (s.flags.leveraged ? '⚠ ' : 'ℹ ') + esc(n) + '</div>'; }).join('') + '</div>' : '') +
      '<div class="basis-h">' + esc(t('basis_metrics')) + '</div><div class="kv">' + cells + '</div>';
  }

  /* X 공유 루프 — 현재 언어의 정적 종목 페이지 URL + 종목명·등급·점수·지지/저항/이탈 프리필 */
  function shareInfo(s) {
    var mk = (state.detail ? state.detail.mk : state.country).toLowerCase();
    var url = SITE_ORIGIN + mk + '/' + s.ticker + '/?lang=' + state.lang;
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
    function done() { toast(t('toast_copied')); }
    function fallback() { if (legacyCopy(url)) done(); else toast(t('err_network')); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done).catch(fallback);
    } else fallback();
  }
  function renderDetail(s) {
    var card = $('card'); card.className = 'card ' + s.grade; card.innerHTML = cardHTML(s);
    $('verdict').innerHTML = verdictHTML(s);
    $('basisBtnLabel').textContent = basisBtnText(s);
    $('backLabel').textContent = t('detail_back');
    $('saveLabel').textContent = t('detail_save');
    $('saveHint').textContent = t('save_hint');
    $('shareXLabel').textContent = t('detail_share');
    $('copyLinkLabel').textContent = t('detail_copy');
    var sx = $('shareXBtn');
    if (sx) { var sh = shareInfo(s); sx.href = sh.intent; sx.setAttribute('aria-label', t('detail_share') + ' — ' + nm(s)); }
    var dl = $('detailLang'); if (dl) { if (dl.tagName === 'SELECT') dl.value = state.lang; else dl.textContent = LANG_NAME[state.lang] || state.lang; }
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
    $('consAll').innerHTML = t('cons_all');
    $('consentDetail').textContent = t('cons_privacy_detail') + ' ' + t('cons_terms_detail');
    $('loginSubmit').textContent = t('login_submit');
    $('loginNote').textContent = t('login_note');
    var icons = { x: '𝕏 ', google: 'G ', kakao: '💬 ', naver: 'N ' };
    var pv = document.querySelectorAll('#providers .prov');
    for (var i = 0; i < pv.length; i++) {
      var p = pv[i].getAttribute('data-provider');
      pv[i].textContent = (icons[p] || '') + t('prov_label_' + p);
    }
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
  function drawScorecard(s) {
    var W = 1080, H = 1350, PAD = 56;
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
    if (s.prev && s.prev.grade !== s.grade) pills.push([t('card_prev') + ' ' + s.prev.grade + ' → ' + s.grade, gRank(s.grade) > gRank(s.prev.grade) ? '#ff9aa3' : '#9cc2ff', 'rgba(255,255,255,.07)', 'rgba(255,255,255,.25)']);

    var singleSup = isSingleSupport(lv);
    var boxes = [
      { label: t('lv_support'), lines: supportLines(lv, cur), sub: singleSup ? '' : t('lv_avg', { v: price(lv.support_avg, cur) }), color: '#b9cbe0' },
      { label: t('lv_resistance'), lines: [price(lv.resistance, cur)], sub: pctClose(lv.pct_to_resistance_from_close), color: '#4fe0ab' },
      { label: t('lv_exit'), lines: [price(lv.exit, cur)], sub: pctClose(lv.pct_to_exit_from_close), color: '#ff8b98' }
    ];
    var noteTxt = t('lv_note', { avg: price(lv.support_avg, cur), res: pct1(lv.pct_to_resistance_from_support), exit: pct1(lv.pct_to_exit_from_support), rr: lv.risk_reward.toFixed(2), basis: langField(lv, 'resistance_basis') });
    var notices = langList(s, 'notices').slice(0, 3);
    var keys = axisKeys(s);
    var phraseSet = s.phrases[state.lang] || s.phrases.ko;
    var pointDefs = [];
    ['trend', 'flow', 'value', 'indicators'].forEach(function (pk) { if (phraseSet[pk]) pointDefs.push(phraseSet[pk]); });

    /* ---- metrics: t = 0 generous (fills 1350 canvas) .. 1 compact (worst-case fallback) ---- */
    function metrics(t, ex) {
      ex = ex || {};
      function I(a, b) { return Math.round(a + (b - a) * t); }
      function F(a, b) { return a + (b - a) * t; }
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
        axisHeadFs: I(18, 17), rowH: I(48, 42), axisLabelFs: I(23, 21), barH: I(16, 14), axisScoreFs: I(22, 20),
        pointFs: F(23, 20.5), pointLh: F(31, 27.5), pointTagGap: 12,
        g1: I(26, 14) + (ex.g1 || 0),
        g2: I(26, 20) + (ex.g2 || 0),
        gNN: I(10, 6) + (ex.gNN || 0),
        g3: I(34, 16) + (ex.g3 || 0),
        g3b: I(12, 8) + (ex.g3b || 0),
        g4: I(30, 14) + (ex.g4 || 0),
        g4b: I(12, 8) + (ex.g4b || 0),
        gItem: I(14, 6) + (ex.gItem || 0)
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
      p.noteSize = fitFont(ctx, noteTxt, '600', m.noteFs, FONT, innerW);
      var yc = p.noteY + Math.round(m.noteFs * 0.34);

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

      /* axes */
      p.axisHeadY = Math.round(yc + m.g3);
      p.rowsTop = Math.round(p.axisHeadY + m.g3b);
      p.axesBottom = p.rowsTop + keys.length * m.rowH;

      /* key points */
      p.pointsHeadY = Math.round(p.axesBottom + m.g4);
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
        g3: 28, g3b: 8, g4: 28, g4b: 10,
        gItem: nI > 1 ? 10 * (nI - 1) : 0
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

    /* ---- header ---- */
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
    ctx.fillText(t('as_of') + ' ' + s.base_date, W - PAD, plan.asOfY);

    /* ---- left column ---- */
    var lx = PAD;
    ctx.textAlign = 'left'; ctx.fillStyle = '#F8FAFC';
    ctx.font = '900 ' + plan.nameSize + 'px ' + FONT; ctx.fillText(nameTxt, lx, 172);
    plan.pillPos.forEach(function (q) { drawPill(ctx, q.x, q.y, q.p[0], q.p[1], q.p[2], q.p[3], m.pillFs, m.pillH, plan.pillPad); });
    ctx.textAlign = 'left'; ctx.fillStyle = '#ffffff';
    var priceTxt = price(s.close, cur);
    ctx.font = '900 ' + m.priceFs + 'px ' + MONO; ctx.fillText(priceTxt, lx, plan.priceY);
    var pw = ctx.measureText(priceTxt).width;
    ctx.font = '800 ' + m.chgFs + 'px ' + FONT; ctx.fillStyle = s.change_pct > 0 ? '#F6465D' : (s.change_pct < 0 ? '#4DA3FF' : '#94A3B8');
    ctx.fillText(arrow(s.change_pct) + ' ' + pct(s.change_pct), lx + pw + 14, plan.priceY - Math.round(m.priceFs * 0.06));
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + m.prevFs + 'px ' + FONT;
    ctx.fillText(t('png_prev_close') + price(s.prev_close, cur) + ' (' + signedMoney(s.change, cur) + ')', lx, plan.prevY);

    var topEnd = plan.topEnd;
    ctx.strokeStyle = 'rgba(255,255,255,.10)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PAD, topEnd); ctx.lineTo(W - PAD, topEnd); ctx.stroke();

    /* ---- levels ---- */
    boxes.forEach(function (b, i) {
      var x = PAD + i * (plan.boxW + m.boxGap);
      rr(ctx, x, plan.boxY, plan.boxW, m.boxH, m.boxRad); ctx.fillStyle = 'rgba(255,255,255,.04)'; ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.09)'; ctx.lineWidth = 1.6; ctx.stroke();
      ctx.textAlign = 'center';
      var geo = plan.lvGeom[i];
      ctx.fillStyle = '#94A3B8'; ctx.font = '700 ' + m.lvLabelFs + 'px ' + FONT; ctx.fillText(b.label, x + plan.boxW / 2, geo.labelY);
      ctx.fillStyle = '#ffffff';
      b.lines.forEach(function (ln, li) {
        ctx.font = '900 ' + plan.lvValueSizes[i][li] + 'px ' + FONT;
        ctx.fillText(ln, x + plan.boxW / 2, geo.valueYs[li]);
      });
      if (b.sub) { ctx.fillStyle = b.color; ctx.font = '800 ' + m.lvSubFs + 'px ' + FONT; ctx.fillText(b.sub, x + plan.boxW / 2, geo.subY); }
    });
    ctx.textAlign = 'left';
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 ' + plan.noteSize + 'px ' + FONT;
    ctx.fillText(noteTxt, PAD, plan.noteY);

    /* ---- notices ---- */
    plan.noticesBlk.forEach(function (nb) {
      rr(ctx, PAD, nb.y, innerW, nb.h, 12);
      ctx.fillStyle = s.flags.leveraged ? 'rgba(255,170,60,.14)' : 'rgba(96,165,250,.12)'; ctx.fill();
      ctx.strokeStyle = s.flags.leveraged ? 'rgba(255,190,100,.4)' : 'rgba(120,180,255,.32)'; ctx.lineWidth = 1.4; ctx.stroke();
      ctx.fillStyle = s.flags.leveraged ? '#ffd79a' : '#bcd9ff'; ctx.font = '600 ' + m.noticeFs + 'px ' + FONT;
      for (var li = 0; li < nb.lines.length; li++) ctx.fillText(nb.lines[li], PAD + 20, nb.y + m.noticeLh + li * m.noticeLh);
    });

    /* ---- axes ---- */
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 ' + m.axisHeadFs + 'px ' + MONO; spaced(ctx, t('png_axes'), PAD, plan.axisHeadY, 2);
    keys.forEach(function (k, i) {
      var ry = plan.rowsTop + i * m.rowH;
      var val = s.breakdown[k], max = s.breakdown_max[k];
      ctx.textAlign = 'left'; ctx.fillStyle = '#CBD5E1'; ctx.font = '700 ' + m.axisLabelFs + 'px ' + FONT;
      ctx.fillText(axisName(k, s), PAD, ry + Math.round(m.rowH * 0.645));
      var tx = PAD + 236, tw = innerW - 236 - 104;
      var barY = ry + (m.rowH - m.barH) / 2;
      rr(ctx, tx, barY, tw, m.barH, m.barH / 2); ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.fill();
      var fw = Math.max(m.barH / 2, tw * Math.min(1, val / max));
      var fg2 = ctx.createLinearGradient(tx, 0, tx + fw, 0); fg2.addColorStop(0, g.c); fg2.addColorStop(1, '#ffffff');
      rr(ctx, tx, barY, fw, m.barH, m.barH / 2); ctx.fillStyle = fg2; ctx.fill();
      ctx.textAlign = 'right'; ctx.fillStyle = '#CBD5E1'; ctx.font = '700 ' + m.axisScoreFs + 'px ' + MONO;
      ctx.fillText(fmtScore(val) + '/' + max, W - PAD, ry + Math.round(m.rowH * 0.645));
      ctx.textAlign = 'left';
    });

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
    ctx.fillStyle = '#64748B'; ctx.fillText(' · stocktierglobal.com', PAD + wb + wg + 8, H - 24);
    ctx.fillStyle = '#64748B'; ctx.textAlign = 'right'; ctx.fillText(t('as_of') + ' ' + s.base_date, W - PAD, H - 24);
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
  function renderAll() { renderHeader(); renderTabs(); renderChips(); renderMovers(); renderBoard(); renderRules(); if (visCache) renderVisitors(visCache.today, visCache.total, visCache.local); }
  function bindStatic() {
    $('search').addEventListener('input', function (e) { state.q = e.target.value || ''; $('searchClear').classList.toggle('show', !!state.q); renderChips(); renderBoard(); });
    $('searchClear').addEventListener('click', function () { state.q = ''; $('search').value = ''; $('searchClear').classList.remove('show'); renderChips(); renderBoard(); $('search').focus(); });
    $('backBtn').addEventListener('click', function () { closeDetail(false); });
    $('saveBtn').addEventListener('click', exportPNG);
    var copyBtn = $('copyLinkBtn');
    if (copyBtn) copyBtn.addEventListener('click', copyShareLink);
    $('detailLang').addEventListener('change', function (e) { setLang(e.target.value); });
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
      if (e.target && e.target.closest && !e.target.closest('#countryMoreWrap')) closeMoreMenu();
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
      if (e.key === 'Escape' && $('countryMoreWrap') && $('countryMoreWrap').classList.contains('open')) { closeMoreMenu(); return; }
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
      if (q.lang) { state.lang = q.lang; store.set('stg_lang', q.lang); }
      if (q.mk) { state.country = q.mk; state.group = 'ALL'; state.q = ''; store.set('stg_country', q.mk); }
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
