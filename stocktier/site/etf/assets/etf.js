/* Stocktier ETF — light theme front-end (home · detail · track record · scorecard PNG) */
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

  /* ================= i18n ================= */
  var I18N = {
    ko: {
      nav_board: 'ETF 티어', nav_track: '성적표', nav_main: '본 사이트 ↗',
      hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
      hero_title: '글로벌 ETF 정량 티어보드',
      hero_lead: '미국 250 · 한국 100 대표 ETF를 자산군별로 같은 v8 TrendFlow 변형 A(95:5) 기준으로 채점해 매일 S·A·B·C 등급으로 정리합니다. 등급은 절대 수익률이 아니라 같은 자산군 안에서의 상대 위치입니다.',
      asof: '기준일 {d} · 갱신 {t}',
      pill_universe: 'US 250 · KR 100', pill_model: 'v8 TrendFlow 변형 A · 95:5', pill_rel: '자산군 내 상대 등급', pill_horizon: '성적표 120일 보유 · 레버리지 60일',
      tab_soon: '준비 중',
      idx_title: '시장 지수 추세 등급',
      grp_all: '전체 자산군',
      search_ph: '티커·ETF 이름 검색',
      grade_all: '전체',
      sort_score: '점수 높은 순', sort_aum: '순자산 큰 순', sort_change: '등락률 높은 순', sort_name: '티커순',
      dist_title: '오늘의 등급 분포', dist_note: '자산군 내 상대 등급',
      movers_title: '등급 변동', movers_sub: '전일(T-1) 대비 등급이 바뀐 ETF', movers_empty: '전일 대비 등급이 바뀐 ETF가 없습니다.',
      result_all: '전체 {n}종목', result_shown: '{n}종목 표시', no_result: '검색 결과가 없어요. 티커나 ETF 이름을 확인해 주세요.',
      loading: 'ETF 데이터를 불러오는 중…', load_err: '데이터를 불러오지 못했어요. 새로고침해 주세요.',
      bond_relative: '채권형 내 상대 등급', commodity_risk: '원자재 변동성 · 꼬리손실 주의', leverage_risk: '고위험 레버리지 · 감쇠 주의', leverage_cap: '최대 B등급 상한',
      captured: 'B상한 적용', pts: '점',
      back: 'ETF 티어보드',
      sec_unified: '5대 통합 점수', sec_unified_note: 'TrendFlow 95% + 보조 3축 5%',
      u_trend: '장기 추세 위치', u_trend_sub: '200일선 · 250일 위치 · 50>200',
      u_flow: '거래량·대금 흐름', u_flow_sub: '5/20일 거래량 · 거래대금 추세 · 당일 거래량',
      u_rs: '상대강도 (지수 대비)', u_rs_sub: '지수 대비 10일 {a}%p · 20일 {b}%p',
      u_mom: '모멘텀 (RSI·추세)', u_mom_sub: 'RSI(14) {rsi}',
      u_val: '가치 (보수율·배당률)', u_val_sub: '보수율 {fee} · 배당률 {dy}',
      sec_points: '핵심 포인트', sec_metrics: '주요 지표', sec_related: '같은 자산군 상위 ETF', sec_basis: '산출 근거',
      m_fee: '보수율', m_div: '배당률', m_aum: '순자산', m_pos250: '250일 범위 위치', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
      m_volratio: '거래량 비율', m_ma200: '200일선', m_close: '현재가', m_change: '등락률', m_band: '레인지 밴드', m_pos: '250일 위치',
      m_above: '위', m_below: '아래', m_of20: '20일 평균 대비',
      rb_title: '참고 구간', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 표시용', rb_exit: '하방 이탈', rb_sup: '지지 참고대', rb_now: '현재가', rb_res: '상단 저항', rb_base: '기준', rb_avg: '평균 {v}',
      rb_info: '하방 이탈·상단 저항 = 종가 ±clip(2×ATR(14)%, 2%, 12%) · 지지 참고대 = 20일 최저 ~ 볼린저 하단. 레인지 바는 표시용 참고선이며 성적표 정산에는 쓰지 않습니다.',
      save_png: '스코어카드 PNG 저장', share_x: 'X에 공유', copy_link: '링크 복사', copied: '링크를 복사했어요', saved_png: '스코어카드를 저장했어요', save_fail: '저장에 실패했어요', share_text: '{name} ({ticker}) · {grade}티어 {score}점 · 보수율 {fee} · 배당률 {dy}',
      basis_text: 'v8 TrendFlow 변형 A(95:5): 장기 추세 3지표(200일선 위 · 250일 고저 위치 · 50>200)와 거래량·대금 3지표(5/20일 거래량 비 · 거래대금 추세 · 당일 거래량 비)의 z점수 평균을 100·sigmoid(2.2·z̄)로 점수화하고(200일선 아래 & 250일 위치 30~60%면 −8), 보조 3축(지수 대비 상대강도 · RSI 모멘텀 · 보수율·배당률 가치)을 5% 섞습니다. 등급 경계는 자산군별 Train 분위수로 고정했고, 레버리지·인버스는 최대 B등급입니다.',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: '매일 아침 ETF 티어를 메일로', nl_desc: 'S등급 상향·하향과 자산군별 상위 ETF 요약을 무료로 보내드립니다.', nl_btn: '무료 구독', nl_ph: '이메일 주소', nl_note: 'Buttondown으로 발송하며 언제든 구독을 해지할 수 있습니다.',
      disclaimer: '모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다. ETF 등급은 자산군 내 상대 위치이고 과거 성과가 미래 수익을 보장하지 않습니다. 레버리지·인버스 ETF는 변동성 감쇠로 장기 보유 시 손실이 커질 수 있습니다.',
      foot_data: '데이터: Yahoo Finance 일봉 · Yahoo info (US 보수율·배당률) · Naver 통합 API (KR totalFee·dividendYieldTtm)',
      tr_kicker: 'TRACK RECORD', tr_title: 'ETF 성적표', tr_lead: '등급 스냅샷을 매 거래일 기록하고, 일반 ETF는 120거래일·레버리지·인버스는 60거래일 단순 보유(만료 정산)로 검증합니다. 수익률은 배당 재투자 조정 종가 기준입니다.',
      tr_update: '갱신 {t}', tr_since: '시드 {d}부터', tr_rules_title: '트래킹 규칙',
      tr_rule_1: '신호: 매 거래일 종가 기준 전 종목 등급 스냅샷(진입가 = 해당 종가).',
      tr_rule_2: '정산: 일반 ETF는 진입 후 120거래일, 레버리지·인버스는 60거래일째 조정 종가로 단순 보유 만료 정산.',
      tr_rule_3: '수익률 = (만기 조정 종가 ÷ 진입 조정 종가 − 1) × 100 · 승률 = 수익률 > 0 비중.',
      tr_rule_4: '레버리지·인버스는 최대 B등급 상한 · 중첩 관측(매일 스냅샷)이라 통계적 독립성은 없습니다.',
      tr_kpi_total: '누적 관측', tr_kpi_closed: '만기 정산', tr_kpi_open: '진행 중', tr_kpi_avg: '만기 평균 수익률', tr_kpi_win: '만기 승률',
      tr_tab_grades: '등급별 성과', tr_tab_group: '자산군별 성과', tr_tab_open: '진행 중(OPEN)', tr_tab_closed: '만기 완료',
      tr_col_grade: '등급', tr_col_group: '자산군', tr_col_market: '시장', tr_col_n: '관측', tr_col_avg: '평균 수익률', tr_col_win: '승률', tr_col_tail: '하위 10% 평균',
      tr_col_date: '신호일', tr_col_ticker: '티커', tr_col_name: '이름', tr_col_entry: '진입가', tr_col_due: '만기 기준일', tr_col_exit: '청산가', tr_col_ret: '수익률', tr_col_status: '상태', tr_col_left: '남은 거래일',
      tr_status_open: '진행 중', tr_status_closed: '만기', tr_no_rows: '기록이 없습니다.', tr_show: '{n}건 표시', tr_prev: '이전', tr_next: '다음',
      tr_note: '진행 중 수익률은 최신 종가 기준 평가손익(참고)입니다. 등급표의 관측은 매일 스냅샷이 겹쳐 있어 서로 독립이 아닙니다. 레버리지·인버스는 60거래일 기준만 집계합니다.',
      tr_both: '전체 시장', tr_mkt_us: '미국', tr_mkt_kr: '한국'
    },
    en: {
      nav_board: 'ETF Tiers', nav_track: 'Track Record', nav_main: 'Main site ↗',
      hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
      hero_title: 'Global ETF Quantitative Tier Board',
      hero_lead: '250 US and 100 Korean ETFs scored every day with the same v8 TrendFlow variant A (95:5) engine within each asset class. A tier is a relative position inside its own asset class, not an absolute return forecast.',
      asof: 'As of {d} · updated {t}',
      pill_universe: 'US 250 · KR 100', pill_model: 'v8 TrendFlow variant A · 95:5', pill_rel: 'Asset-class relative', pill_horizon: 'Track record: 120-day hold · leverage 60-day',
      tab_soon: 'soon',
      idx_title: 'Market index trend tiers',
      grp_all: 'All asset classes',
      search_ph: 'Search ticker or ETF name',
      grade_all: 'All',
      sort_score: 'Highest score', sort_aum: 'Largest AUM', sort_change: 'Top gainers', sort_name: 'Ticker',
      dist_title: 'Today\'s tier distribution', dist_note: 'asset-class relative',
      movers_title: 'Tier movers', movers_sub: 'ETFs whose tier changed vs the previous close (T-1)', movers_empty: 'No tier changes versus the previous close.',
      result_all: 'All {n} ETFs', result_shown: '{n} shown', no_result: 'No results. Check the ticker or ETF name.',
      loading: 'Loading ETF data…', load_err: 'Could not load the data. Please refresh.',
      bond_relative: 'Asset-class relative', commodity_risk: 'Commodity volatility · tail-loss caution', leverage_risk: 'High-risk leverage · decay warning', leverage_cap: 'Capped at tier B',
      captured: 'B cap applied', pts: 'pts',
      back: 'ETF tier board',
      sec_unified: 'Five unified scores', sec_unified_note: 'TrendFlow 95% + 3 auxiliary axes 5%',
      u_trend: 'Long-term trend position', u_trend_sub: '200D MA · 250D range · 50>200',
      u_flow: 'Volume & turnover flow', u_flow_sub: '5d/20d volume · turnover trend · today\'s volume',
      u_rs: 'Relative strength (vs index)', u_rs_sub: 'vs index 10d {a}%p · 20d {b}%p',
      u_mom: 'Momentum (RSI·trend)', u_mom_sub: 'RSI(14) {rsi}',
      u_val: 'Value (fee · dividend)', u_val_sub: 'Expense ratio {fee} · dividend yield {dy}',
      sec_points: 'Key points', sec_metrics: 'Key metrics', sec_related: 'Top ETFs in the same asset class', sec_basis: 'How it is calculated',
      m_fee: 'Expense ratio', m_div: 'Dividend yield', m_aum: 'Net assets', m_pos250: '250D range position', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
      m_volratio: 'Volume ratio', m_ma200: '200D MA', m_close: 'Close', m_change: 'Change', m_band: 'Range band', m_pos: '250D position',
      m_above: 'above', m_below: 'below', m_of20: 'vs 20D average',
      rb_title: 'Reference range', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · visual only', rb_exit: 'Exit', rb_sup: 'Support zone', rb_now: 'Now', rb_res: 'Resistance', rb_base: 'Base', rb_avg: 'Avg {v}',
      rb_info: 'Exit / resistance = close ± clip(2×ATR(14)%, 2%, 12%) · support zone = 20-day low to lower Bollinger band. The range bar is a visual reference only and is not used to settle the track record.',
      save_png: 'Save scorecard PNG', share_x: 'Share on X', copy_link: 'Copy link', copied: 'Link copied', saved_png: 'Scorecard saved', save_fail: 'Could not save', share_text: '{name} ({ticker}) · {grade} tier {score} pts · fee {fee} · yield {dy}',
      basis_text: 'v8 TrendFlow variant A (95:5): the mean z-score of three long-term trend features (above 200D MA · position in the 250D range · 50>200) and three volume/turnover features (5d/20d volume ratio · turnover trend · today\'s volume ratio) is mapped by 100·sigmoid(2.2·z̄), −8 below the 200D MA in the 30–60% zone, plus 5% auxiliary (relative strength vs index, RSI momentum, fee/dividend value). Tier cut-offs are frozen per asset class from the training period; leveraged and inverse ETFs are capped at tier B.',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'ETF tiers in your inbox every morning', nl_desc: 'Free daily digest of tier upgrades, downgrades and top ETFs by asset class.', nl_btn: 'Subscribe free', nl_ph: 'Email address', nl_note: 'Delivered via Buttondown. Unsubscribe at any time.',
      disclaimer: 'All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice. ETF tiers are relative positions inside an asset class and past results do not guarantee future returns. Leveraged and inverse ETFs can suffer large losses from volatility decay.',
      foot_data: 'Data: Yahoo Finance daily bars · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)',
      tr_kicker: 'TRACK RECORD', tr_title: 'ETF Track Record', tr_lead: 'Tier snapshots are recorded every trading day and settled as a simple hold: 120 trading days for standard ETFs and 60 trading days for leveraged/inverse ETFs. Returns use dividend-reinvested adjusted closes.',
      tr_update: 'Updated {t}', tr_since: 'Seed from {d}', tr_rules_title: 'Tracking rules',
      tr_rule_1: 'Signal: every trading day\'s close, a tier snapshot for every ETF (entry = that close).',
      tr_rule_2: 'Settlement: simple hold to the adjusted close 120 trading days later (60 for leveraged/inverse).',
      tr_rule_3: 'Return = (exit adjusted close ÷ entry adjusted close − 1) × 100 · win rate = share of observations with return > 0.',
      tr_rule_4: 'Leveraged/inverse ETFs are capped at tier B · overlapping daily snapshots are not statistically independent.',
      tr_kpi_total: 'Observations', tr_kpi_closed: 'Settled', tr_kpi_open: 'Open', tr_kpi_avg: 'Avg settled return', tr_kpi_win: 'Settled win rate',
      tr_tab_grades: 'By tier', tr_tab_group: 'By asset class', tr_tab_open: 'Open', tr_tab_closed: 'Settled',
      tr_col_grade: 'Tier', tr_col_group: 'Asset class', tr_col_market: 'Market', tr_col_n: 'Obs.', tr_col_avg: 'Avg return', tr_col_win: 'Win rate', tr_col_tail: 'Bottom 10% avg',
      tr_col_date: 'Signal date', tr_col_ticker: 'Ticker', tr_col_name: 'Name', tr_col_entry: 'Entry', tr_col_due: 'Due date', tr_col_exit: 'Exit', tr_col_ret: 'Return', tr_col_status: 'Status', tr_col_left: 'Days left',
      tr_status_open: 'Open', tr_status_closed: 'Settled', tr_no_rows: 'No records yet.', tr_show: '{n} shown', tr_prev: 'Prev', tr_next: 'Next',
      tr_note: 'Open returns are mark-to-market against the latest close (reference only). Daily snapshots overlap and are not independent. Leveraged/inverse ETFs are counted on the 60-day rule only.',
      tr_both: 'All markets', tr_mkt_us: 'US', tr_mkt_kr: 'KR'
    }
  };
  I18N.ja = {
    nav_board: 'ETFティア', nav_track: '実績', nav_main: '本サイト ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: 'グローバルETF定量ティアボード',
    hero_lead: '米国250・韓国100の代表的ETFを資産クラスごとに同じ v8 TrendFlow 変形A(95:5) で採点し、毎日 S・A・B・C に整理します。ティアは絶対リターンではなく同じ資産クラス内の相対位置です。',
    asof: '基準日 {d} · 更新 {t}',
    pill_universe: 'US 250 · KR 100', pill_model: 'v8 TrendFlow 変形A · 95:5', pill_rel: '資産クラス内相対評価', pill_horizon: '実績 120日保有 · レバレッジ60日',
    tab_soon: '準備中',
    idx_title: '市場指数のトレンド評価',
    grp_all: '全資産クラス',
    search_ph: 'ティッカー・ETF名で検索',
    grade_all: 'すべて',
    sort_score: 'スコア順', sort_aum: '純資産順', sort_change: '上昇率順', sort_name: 'ティッカー順',
    dist_title: '本日のティア分布', dist_note: '資産クラス内相対評価',
    movers_title: 'ティア変動', movers_sub: '前日(T-1)終値からティアが変わったETF', movers_empty: '前日比でティアが変わったETFはありません。',
    result_all: '全{n}銘柄', result_shown: '{n}銘柄表示', no_result: '検索結果がありません。ティッカーやETF名を確認してください。',
    loading: 'ETFデータを読み込み中…', load_err: 'データを読み込めませんでした。再読み込みしてください。',
    bond_relative: '債券内の相対評価', commodity_risk: 'コモディティ変動性・テールリスク注意', leverage_risk: '高リスク・レバレッジ減価注意', leverage_cap: '上限B評価',
    captured: 'B上限適用', pts: '点',
    back: 'ETFティアボード',
    sec_unified: '5大統合スコア', sec_unified_note: 'TrendFlow 95% + 補助3軸 5%',
    u_trend: '長期トレンド位置', u_trend_sub: '200日線 · 250日位置 · 50>200',
    u_flow: '出来高・売買代金の流れ', u_flow_sub: '5/20日出来高 · 売買代金トレンド · 当日出来高',
    u_rs: '相対強度（指数比）', u_rs_sub: '指数比 10日 {a}%p · 20日 {b}%p',
    u_mom: 'モメンタム（RSI・トレンド）', u_mom_sub: 'RSI(14) {rsi}',
    u_val: 'バリュー（信託報酬・配当）', u_val_sub: '信託報酬 {fee} · 配当利回り {dy}',
    sec_points: '主なポイント', sec_metrics: '主要指標', sec_related: '同じ資産クラスの上位ETF', sec_basis: '算出根拠',
    m_fee: '信託報酬', m_div: '配当利回り', m_aum: '純資産', m_pos250: '250日レンジ内位置', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: '出来高比率', m_ma200: '200日線', m_close: '現在値', m_change: '前日比', m_band: 'レンジ幅', m_pos: '250日位置',
    m_above: '上', m_below: '下', m_of20: '20日平均比',
    rb_title: '参考レンジ', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 表示用', rb_exit: '下値離脱', rb_sup: 'サポート参考帯', rb_now: '現在値', rb_res: '上値抵抗', rb_base: '基準', rb_avg: '平均 {v}',
    rb_info: '下値離脱・上値抵抗 = 終値 ±clip(2×ATR(14)%, 2%, 12%) · サポート参考帯 = 20日安値〜ボリンジャー下限。レンジバーは表示用の参考線で、実績の精算には使いません。',
    save_png: 'スコアカードPNG保存', share_x: 'Xでシェア', copy_link: 'リンクをコピー', copied: 'リンクをコピーしました', saved_png: 'スコアカードを保存しました', save_fail: '保存に失敗しました', share_text: '{name} ({ticker}) · {grade}ティア {score}点 · 信託報酬 {fee} · 配当 {dy}',
    basis_text: 'v8 TrendFlow 変形A(95:5)：長期トレンド3指標（200日線上・250日高安位置・50>200）と出来高・売買代金3指標（5/20日出来高比・売買代金トレンド・当日出来高比）のzスコア平均を 100·sigmoid(2.2·z̄) で採点し（200日線下かつ250日位置30〜60%は−8）、補助3軸（指数比相対強度・RSIモメンタム・信託報酬・配当のバリュー）を5%混ぜます。ティア境界は資産クラス別の訓練分位で固定、レバレッジ・インバースは上限Bです。',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: '毎朝、ETFティアをメールで', nl_desc: 'Sティアの昇格・降格と資産クラス別トップETFを無料でお届けします。', nl_btn: '無料購読', nl_ph: 'メールアドレス', nl_note: 'Buttondownで配信します。いつでも解除できます。',
    disclaimer: 'すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。ETFティアは資産クラス内の相対位置であり、過去の成果は将来の利益を保証しません。レバレッジ・インバースETFは変動性減価により長期保有で損失が拡大することがあります。',
    foot_data: 'データ: Yahoo Finance 日足 · Yahoo info (US netExpenseRatio・dividendYield) · Naver統合API (KR totalFee・dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'ETF実績', tr_lead: '毎取引日にティアのスナップショットを記録し、一般ETFは120取引日・レバレッジ/インバースは60取引日の単純保有（満了精算）で検証します。リターンは配当再投資の調整終値基準です。',
    tr_update: '更新 {t}', tr_since: 'シード {d}から', tr_rules_title: 'トラッキングルール',
    tr_rule_1: 'シグナル：毎取引日の終値で全銘柄のティアをスナップショット（エントリー＝その終値）。',
    tr_rule_2: '精算：一般ETFは120取引日後、レバレッジ・インバースは60取引日後の調整終値で単純保有として満了精算。',
    tr_rule_3: 'リターン =（満了調整終値 ÷ エントリー調整終値 − 1）× 100 · 勝率 = リターン > 0 の割合。',
    tr_rule_4: 'レバレッジ・インバースは上限B · 毎日のスナップショットは重複しており統計的に独立ではありません。',
    tr_kpi_total: '累積観測', tr_kpi_closed: '満了精算', tr_kpi_open: '進行中', tr_kpi_avg: '満了平均リターン', tr_kpi_win: '満了勝率',
    tr_tab_grades: 'ティア別成果', tr_tab_group: '資産クラス別成果', tr_tab_open: '進行中(OPEN)', tr_tab_closed: '満了完了',
    tr_col_grade: 'ティア', tr_col_group: '資産クラス', tr_col_market: '市場', tr_col_n: '観測', tr_col_avg: '平均リターン', tr_col_win: '勝率', tr_col_tail: '下位10%平均',
    tr_col_date: 'シグナル日', tr_col_ticker: 'ティッカー', tr_col_name: '名称', tr_col_entry: 'エントリー', tr_col_due: '満了基準日', tr_col_exit: '清算価格', tr_col_ret: 'リターン', tr_col_status: '状態', tr_col_left: '残り取引日',
    tr_status_open: '進行中', tr_status_closed: '満了', tr_no_rows: '記録がありません。', tr_show: '{n}件表示', tr_prev: '前へ', tr_next: '次へ',
    tr_note: '進行中のリターンは最新終値基準の評価損益（参考）です。ティア表の観測は毎日のスナップショットが重複しており独立ではありません。レバレッジ・インバースは60取引日基準のみ集計します。',
    tr_both: '全市場', tr_mkt_us: '米国', tr_mkt_kr: '韓国'
  };
  I18N.zh = {
    nav_board: 'ETF分级', nav_track: '战绩', nav_main: '主站 ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: '全球ETF量化分级看板',
    hero_lead: '对美国250只、韩国100只代表性ETF，在每个资产类别内用同一套 v8 TrendFlow 变体A(95:5) 每日打分，给出 S·A·B·C 分级。分级是同一资产类别内的相对位置，不是绝对收益预测。',
    asof: '基准日 {d} · 更新 {t}',
    pill_universe: 'US 250 · KR 100', pill_model: 'v8 TrendFlow 变体A · 95:5', pill_rel: '资产类别内相对评级', pill_horizon: '战绩 120日持有 · 杠杆60日',
    tab_soon: '即将上线',
    idx_title: '市场指数趋势评级',
    grp_all: '全部资产类别',
    search_ph: '搜索代码或ETF名称',
    grade_all: '全部',
    sort_score: '按分数', sort_aum: '按规模', sort_change: '按涨幅', sort_name: '按代码',
    dist_title: '今日分级分布', dist_note: '资产类别内相对评级',
    movers_title: '分级变动', movers_sub: '较前一交易日(T-1)分级发生变化的ETF', movers_empty: '前一日没有分级变化的ETF。',
    result_all: '全部 {n}只', result_shown: '显示 {n}只', no_result: '没有搜索结果，请检查代码或ETF名称。',
    loading: '正在加载ETF数据…', load_err: '数据加载失败，请刷新重试。',
    bond_relative: '债券内相对评级', commodity_risk: '商品波动·尾部损失注意', leverage_risk: '高风险杠杆·损耗注意', leverage_cap: '最高B级上限',
    captured: '应用B上限', pts: '分',
    back: 'ETF分级看板',
    sec_unified: '五大综合评分', sec_unified_note: 'TrendFlow 95% + 辅助3轴 5%',
    u_trend: '长期趋势位置', u_trend_sub: '200日线 · 250日区间位置 · 50>200',
    u_flow: '成交量·成交额流向', u_flow_sub: '5/20日成交量 · 成交额趋势 · 当日成交量',
    u_rs: '相对强度（对比指数）', u_rs_sub: '对比指数 10日 {a}%p · 20日 {b}%p',
    u_mom: '动量（RSI·趋势）', u_mom_sub: 'RSI(14) {rsi}',
    u_val: '估值（费率·股息率）', u_val_sub: '费率 {fee} · 股息率 {dy}',
    sec_points: '核心要点', sec_metrics: '主要指标', sec_related: '同资产类别领先ETF', sec_basis: '计算依据',
    m_fee: '费率', m_div: '股息率', m_aum: '净资产', m_pos250: '250日区间位置', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: '成交量比', m_ma200: '200日线', m_close: '现价', m_change: '涨跌幅', m_band: '区间幅度', m_pos: '250日位置',
    m_above: '上方', m_below: '下方', m_of20: '相对20日均量',
    rb_title: '参考区间', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · 仅作参考', rb_exit: '下行离场', rb_sup: '支撑参考区', rb_now: '现价', rb_res: '上方阻力', rb_base: '基准', rb_avg: '均值 {v}',
    rb_info: '下行离场·上方阻力 = 收盘价 ±clip(2×ATR(14)%, 2%, 12%) · 支撑参考区 = 20日最低价至布林带下轨。区间条仅为展示参考，不用于战绩结算。',
    save_png: '保存记分卡PNG', share_x: '分享到X', copy_link: '复制链接', copied: '已复制链接', saved_png: '记分卡已保存', save_fail: '保存失败', share_text: '{name} ({ticker}) · {grade}级 {score}分 · 费率 {fee} · 股息 {dy}',
    basis_text: 'v8 TrendFlow 变体A(95:5)：三大长期趋势指标（200日线上方·250日高低位置·50>200）与三大成交量·成交额指标（5/20日量比·成交额趋势·当日量比）的z分均值经 100·sigmoid(2.2·z̄) 映射（200日线下方且250日位置30~60%扣−8），再混入5%辅助三轴（相对指数强度·RSI动量·费率与股息估值）。分级边界按资产类别训练期分位数固定，杠杆与反向ETF最高B级。',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: '每天早上把ETF分级发到邮箱', nl_desc: '免费发送S级升降级与各资产类别领先ETF摘要。', nl_btn: '免费订阅', nl_ph: '邮箱地址', nl_note: '通过Buttondown发送，可随时退订。',
    disclaimer: '本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。ETF分级是资产类别内的相对位置，过往表现不代表未来收益。杠杆及反向ETF可能因波动损耗在长期持有时扩大损失。',
    foot_data: '数据: Yahoo Finance 日线 · Yahoo info (US netExpenseRatio·dividendYield) · Naver 综合API (KR totalFee·dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'ETF战绩', tr_lead: '每个交易日记录分级快照，普通ETF按120个交易日、杠杆/反向按60个交易日简单持有（到期结算）检验。收益按股息再投资调整收盘价计算。',
    tr_update: '更新 {t}', tr_since: '种子自 {d}', tr_rules_title: '追踪规则',
    tr_rule_1: '信号：每个交易日收盘，全部ETF的分级快照（入场价=该收盘价）。',
    tr_rule_2: '结算：普通ETF为入场后第120个交易日、杠杆/反向为第60个交易日的调整收盘价，简单持有到期结算。',
    tr_rule_3: '收益 =（到期调整收盘价 ÷ 入场调整收盘价 − 1）× 100 · 胜率 = 收益 > 0 的占比。',
    tr_rule_4: '杠杆·反向最高B级 · 每日快照相互重叠，不具统计独立性。',
    tr_kpi_total: '累计观测', tr_kpi_closed: '到期结算', tr_kpi_open: '进行中', tr_kpi_avg: '到期平均收益', tr_kpi_win: '到期胜率',
    tr_tab_grades: '按分级', tr_tab_group: '按资产类别', tr_tab_open: '进行中(OPEN)', tr_tab_closed: '到期完成',
    tr_col_grade: '分级', tr_col_group: '资产类别', tr_col_market: '市场', tr_col_n: '观测', tr_col_avg: '平均收益', tr_col_win: '胜率', tr_col_tail: '后10%均值',
    tr_col_date: '信号日', tr_col_ticker: '代码', tr_col_name: '名称', tr_col_entry: '入场价', tr_col_due: '到期基准日', tr_col_exit: '结算价', tr_col_ret: '收益', tr_col_status: '状态', tr_col_left: '剩余交易日',
    tr_status_open: '进行中', tr_status_closed: '到期', tr_no_rows: '暂无记录。', tr_show: '显示 {n}条', tr_prev: '上一页', tr_next: '下一页',
    tr_note: '进行中收益为按最新收盘价计算的浮动盈亏（参考）。分级表观测为每日重叠快照，不独立。杠杆·反向仅按60交易日口径统计。',
    tr_both: '全部市场', tr_mkt_us: '美国', tr_mkt_kr: '韩国'
  };
  I18N.id = {
    nav_board: 'Tieri ETF', nav_track: 'Rekam Jejak', nav_main: 'Situs utama ↗',
    hero_kicker: 'STOCKTIER ETF · GLOBAL ETF TIER BOARD',
    hero_title: 'Papan Tieri ETF Global Kuantitatif',
    hero_lead: '250 ETF AS dan 100 ETF Korea dinilai setiap hari dengan mesin v8 TrendFlow varian A (95:5) yang sama di dalam setiap kelas aset. Tieri adalah posisi relatif di kelas asetnya, bukan ramalan return absolut.',
    asof: 'Per {d} · diperbarui {t}',
    pill_universe: 'US 250 · KR 100', pill_model: 'v8 TrendFlow varian A · 95:5', pill_rel: 'Relatif kelas aset', pill_horizon: 'Rekam jejak 120 hari · leverage 60 hari',
    tab_soon: 'segera',
    idx_title: 'Tieri tren indeks pasar',
    grp_all: 'Semua kelas aset',
    search_ph: 'Cari ticker atau nama ETF',
    grade_all: 'Semua',
    sort_score: 'Skor tertinggi', sort_aum: 'AUM terbesar', sort_change: 'Kenaikan teratas', sort_name: 'Ticker',
    dist_title: 'Distribusi tieri hari ini', dist_note: 'relatif kelas aset',
    movers_title: 'Perubahan tieri', movers_sub: 'ETF yang tierinya berubah dari penutupan sebelumnya (T-1)', movers_empty: 'Tidak ada perubahan tieri dibanding penutupan sebelumnya.',
    result_all: 'Semua {n} ETF', result_shown: '{n} ditampilkan', no_result: 'Tidak ada hasil. Periksa ticker atau nama ETF.',
    loading: 'Memuat data ETF…', load_err: 'Gagal memuat data. Muat ulang halaman.',
    bond_relative: 'Peringkat relatif kelas aset', commodity_risk: 'Komoditas volatil · kerugian ekstrem', leverage_risk: 'Leverage risiko tinggi · perhatian peluruhan', leverage_cap: 'Batas tieri B',
    captured: 'Batas B', pts: 'poin',
    back: 'Papan tieri ETF',
    sec_unified: 'Lima skor terpadu', sec_unified_note: 'TrendFlow 95% + 3 sumbu tambahan 5%',
    u_trend: 'Posisi tren jangka panjang', u_trend_sub: 'MA 200 hari · rentang 250 hari · 50>200',
    u_flow: 'Arus volume & nilai transaksi', u_flow_sub: 'Volume 5/20 hari · tren nilai · volume hari ini',
    u_rs: 'Kekuatan relatif (vs indeks)', u_rs_sub: 'vs indeks 10h {a}%p · 20h {b}%p',
    u_mom: 'Momentum (RSI·tren)', u_mom_sub: 'RSI(14) {rsi}',
    u_val: 'Valuasi (rasio biaya·dividen)', u_val_sub: 'Rasio biaya {fee} · imbal hasil {dy}',
    sec_points: 'Poin utama', sec_metrics: 'Metrik utama', sec_related: 'ETF teratas di kelas aset sama', sec_basis: 'Dasar perhitungan',
    m_fee: 'Rasio biaya', m_div: 'Imbal hasil dividen', m_aum: 'Aset bersih', m_pos250: 'Posisi rentang 250 hari', m_rsi: 'RSI(14)', m_atr: 'ATR(14)',
    m_volratio: 'Rasio volume', m_ma200: 'MA 200 hari', m_close: 'Penutupan', m_change: 'Perubahan', m_band: 'Pita rentang', m_pos: 'Posisi 250 hari',
    m_above: 'di atas', m_below: 'di bawah', m_of20: 'vs rata-rata 20 hari',
    rb_title: 'Rentang referensi', rb_kick: 'REFERENCE RANGE', rb_note: '±2×ATR(14)% · visual saja', rb_exit: 'Exit', rb_sup: 'Zona support', rb_now: 'Harga', rb_res: 'Resistance', rb_base: 'Dasar', rb_avg: 'Rata-rata {v}',
    rb_info: 'Exit / resistance = penutupan ± clip(2×ATR(14)%, 2%, 12%) · zona support = terendah 20 hari hingga lower Bollinger. Bilah rentang hanya referensi visual dan tidak dipakai untuk penyelesaian rekam jejak.',
    save_png: 'Simpan PNG kartu skor', share_x: 'Bagikan di X', copy_link: 'Salin tautan', copied: 'Tautan disalin', saved_png: 'Kartu skor disimpan', save_fail: 'Gagal menyimpan', share_text: '{name} ({ticker}) · tieri {grade} {score} poin · biaya {fee} · dividen {dy}',
    basis_text: 'v8 TrendFlow varian A (95:5): rata-rata z dari tiga fitur tren jangka panjang (di atas MA 200 · posisi rentang 250 hari · 50>200) dan tiga fitur volume/nilai (rasio volume 5/20 hari · tren nilai transaksi · rasio volume hari ini) dipetakan dengan 100·sigmoid(2.2·z̄), −8 saat di bawah MA 200 di zona 30–60%, ditambah 5% tambahan (kekuatan relatif, momentum RSI, valuasi biaya/dividen). Batas tieri dibekukan per kelas aset dari periode latih; ETF leverage & inverse dibatasi tieri B.',
    nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'Tieri ETF di email setiap pagi', nl_desc: 'Ringkasan gratis kenaikan/penurunan tieri dan ETF teratas per kelas aset.', nl_btn: 'Langganan gratis', nl_ph: 'Alamat email', nl_note: 'Dikirim via Buttondown. Berhenti berlangganan kapan saja.',
    disclaimer: 'Semua skor, tieri, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi. Tieri ETF adalah posisi relatif dalam kelas aset dan kinerja masa lalu tidak menjamin hasil di masa depan. ETF leverage dan inverse dapat merugi besar akibat peluruhan volatilitas.',
    foot_data: 'Data: Yahoo Finance harian · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)',
    tr_kicker: 'TRACK RECORD', tr_title: 'Rekam Jejak ETF', tr_lead: 'Snapshot tieri dicatat setiap hari bursa dan diselesaikan sebagai hold sederhana: 120 hari bursa untuk ETF biasa dan 60 hari bursa untuk leverage/inverse. Return memakai penutupan disesuaikan (dividen diinvestasikan ulang).',
    tr_update: 'Diperbarui {t}', tr_since: 'Seed sejak {d}', tr_rules_title: 'Aturan pelacakan',
    tr_rule_1: 'Sinyal: setiap penutupan hari bursa, snapshot tieri semua ETF (entri = penutupan itu).',
    tr_rule_2: 'Penyelesaian: hold sederhana ke penutupan disesuaikan 120 hari bursa kemudian (60 untuk leverage/inverse).',
    tr_rule_3: 'Return = (penutupan disesuaikan akhir ÷ penutupan disesuaikan awal − 1) × 100 · win rate = porsi return > 0.',
    tr_rule_4: 'ETF leverage/inverse dibatasi tieri B · snapshot harian saling tumpang tindih, tidak independen secara statistik.',
    tr_kpi_total: 'Observasi', tr_kpi_closed: 'Selesai', tr_kpi_open: 'Terbuka', tr_kpi_avg: 'Rata-rata return selesai', tr_kpi_win: 'Win rate selesai',
    tr_tab_grades: 'Per tieri', tr_tab_group: 'Per kelas aset', tr_tab_open: 'Terbuka (OPEN)', tr_tab_closed: 'Selesai',
    tr_col_grade: 'Tieri', tr_col_group: 'Kelas aset', tr_col_market: 'Pasar', tr_col_n: 'Obs.', tr_col_avg: 'Rata-rata return', tr_col_win: 'Win rate', tr_col_tail: 'Rata-rata 10% bawah',
    tr_col_date: 'Tanggal sinyal', tr_col_ticker: 'Ticker', tr_col_name: 'Nama', tr_col_entry: 'Masuk', tr_col_due: 'Jatuh tempo', tr_col_exit: 'Keluar', tr_col_ret: 'Return', tr_col_status: 'Status', tr_col_left: 'Sisa hari',
    tr_status_open: 'Terbuka', tr_status_closed: 'Selesai', tr_no_rows: 'Belum ada catatan.', tr_show: '{n} ditampilkan', tr_prev: 'Sebelumnya', tr_next: 'Berikutnya',
    tr_note: 'Return terbuka adalah mark-to-market terhadap penutupan terbaru (referensi). Snapshot harian saling tumpang tindih. ETF leverage/inverse dihitung hanya dengan aturan 60 hari.',
    tr_both: 'Semua pasar', tr_mkt_us: 'AS', tr_mkt_kr: 'Korea'
  };

  /* ================= lang ================= */
  function isLang(l) { return LANGS.indexOf(l) >= 0; }
  function detectLang() {
    try {
      var q = new URLSearchParams(location.search).get('lang');
      if (isLang(q)) return q;
    } catch (e) {}
    try { var s = localStorage.getItem('etf_lang'); if (isLang(s)) return s; } catch (e) {}
    try {
      var ls = navigator.languages || [navigator.language || 'en'];
      for (var i = 0; i < ls.length; i++) {
        var p = String(ls[i] || '').toLowerCase().split('-')[0];
        if (p === 'ko' || p === 'en' || p === 'ja' || p === 'id') return p;
        if (p === 'zh') return 'zh';
      }
    } catch (e) {}
    return 'en';
  }
  var LANG = detectLang();
  function applyLang(l) {
    if (!isLang(l)) l = 'en';
    LANG = l;
    document.documentElement.setAttribute('lang', l === 'zh' ? 'zh-CN' : l);
    document.documentElement.setAttribute('data-lang', l);
    try { localStorage.setItem('etf_lang', l); } catch (e) {}
    var bs = document.querySelectorAll('[data-set-lang]');
    for (var i = 0; i < bs.length; i++) bs[i].setAttribute('aria-pressed', bs[i].getAttribute('data-set-lang') === l ? 'true' : 'false');
    try { document.dispatchEvent(new CustomEvent('etf-lang', { detail: l })); } catch (e) {}
  }
  function t(key, vars) {
    var d = I18N[LANG] || I18N.en;
    var s = (d[key] !== undefined ? d[key] : (I18N.en[key] !== undefined ? I18N.en[key] : key));
    if (vars) for (var k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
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
  function fmtPrice(v, cur, dec) {
    if (v == null || isNaN(v)) return '—';
    dec = dec == null ? 2 : dec;
    if (cur === 'KRW') {
      var s = fmtNum(v, 0);
      if (LANG === 'ko') return s + '원';
      return '₩' + s;
    }
    return '$' + fmtNum(v, dec);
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
  function fmtAum(v, market) {
    if (v == null || isNaN(v) || v <= 0) return '—';
    var n = Number(v);
    if (market === 'KR') {
      if (LANG === 'ko') {
        if (n >= 1e12) return (n / 1e12).toFixed(1) + '조';
        return Math.round(n / 1e8).toLocaleString() + '억';
      }
      if (n >= 1e12) return '₩' + (n / 1e12).toFixed(1) + 'T';
      return '₩' + (n / 1e8).toFixed(0) + '100M';
    }
    if (n >= 1e12) return '$' + (n / 1e12).toFixed(2) + 'T';
    if (n >= 1e9) return '$' + (n / 1e9).toFixed(1) + 'B';
    if (n >= 1e6) return '$' + (n / 1e6).toFixed(0) + 'M';
    return '$' + Math.round(n).toLocaleString();
  }
  function groupLabel(g) { var c = cfg().labels || {}; var x = c.group && c.group[g]; return x ? x[LANG] || x.en : g; }
  function catLabel(c) { var l = cfg().labels || {}; var x = l.cat && l.cat[c]; return x ? x[LANG] || x.en : c; }
  function badgeLabel(b) { var l = cfg().labels || {}; var x = l.badge && l.badge[b]; return x ? x[LANG] || x.en : b; }
  function badgeClass(b) {
    return { bond_relative: 'bond_relative', commodity_risk: 'commodity_risk', leverage_risk: 'leverage_risk', leverage_cap: 'leverage_cap', captured: 'captured' }[b] || '';
  }
  function gradeBadge(g, cls) { return '<span class="gb ' + (cls || '') + ' ' + esc(g) + '">' + esc(g) + '</span>'; }

  /* ================= flags ================= */
  var FLAGS = {"US":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#b31942\"/><rect y=\"1.23\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"3.69\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"6.15\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"8.62\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"11.08\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect y=\"13.54\" width=\"24\" height=\"1.23\" fill=\"#fff\"/><rect width=\"9.6\" height=\"8.62\" fill=\"#0a3161\"/><g fill=\"#fff\"><circle cx=\"0.95\" cy=\"1.05\" r=\".42\"/><circle cx=\"2.37\" cy=\"1.05\" r=\".42\"/><circle cx=\"3.79\" cy=\"1.05\" r=\".42\"/><circle cx=\"5.21\" cy=\"1.05\" r=\".42\"/><circle cx=\"6.63\" cy=\"1.05\" r=\".42\"/><circle cx=\"8.05\" cy=\"1.05\" r=\".42\"/><circle cx=\"1.66\" cy=\"2.35\" r=\".42\"/><circle cx=\"3.08\" cy=\"2.35\" r=\".42\"/><circle cx=\"4.50\" cy=\"2.35\" r=\".42\"/><circle cx=\"5.92\" cy=\"2.35\" r=\".42\"/><circle cx=\"7.34\" cy=\"2.35\" r=\".42\"/><circle cx=\"0.95\" cy=\"3.65\" r=\".42\"/><circle cx=\"2.37\" cy=\"3.65\" r=\".42\"/><circle cx=\"3.79\" cy=\"3.65\" r=\".42\"/><circle cx=\"5.21\" cy=\"3.65\" r=\".42\"/><circle cx=\"6.63\" cy=\"3.65\" r=\".42\"/><circle cx=\"8.05\" cy=\"3.65\" r=\".42\"/><circle cx=\"1.66\" cy=\"4.95\" r=\".42\"/><circle cx=\"3.08\" cy=\"4.95\" r=\".42\"/><circle cx=\"4.50\" cy=\"4.95\" r=\".42\"/><circle cx=\"5.92\" cy=\"4.95\" r=\".42\"/><circle cx=\"7.34\" cy=\"4.95\" r=\".42\"/><circle cx=\"0.95\" cy=\"6.25\" r=\".42\"/><circle cx=\"2.37\" cy=\"6.25\" r=\".42\"/><circle cx=\"3.79\" cy=\"6.25\" r=\".42\"/><circle cx=\"5.21\" cy=\"6.25\" r=\".42\"/><circle cx=\"6.63\" cy=\"6.25\" r=\".42\"/><circle cx=\"8.05\" cy=\"6.25\" r=\".42\"/></g></svg>","KR":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><g transform=\"translate(12 8) scale(.16667)\"><path fill=\"#fff\" d=\"M-72-48v96H72v-96z\"/><g stroke=\"#000\" stroke-width=\"4\"><path transform=\"rotate(33.69006752598)\" d=\"M-50-12v24m6 0v-24m6 0v24m76 0V1m0-2v-11m6 0v11m0 2v11m6 0V1m0-2v-11\"/><path transform=\"rotate(-33.69006752598)\" d=\"M-50-12v24m6 0V1m0-2v-11m6 0v24m76 0V1m0-2v-11m6 0v24m6 0V1m0-2v-11\"/></g><g transform=\"rotate(33.69006752598)\"><path fill=\"#cd2e3a\" d=\"M12 0a18 18 0 11-36 0 24 24 0 1148 0\"/><path fill=\"#0047a0\" d=\"M-24 0a24 24 0 1048 0A12 12 0 100 0a12 12 0 11-24 0\"/></g></g></svg>","JP":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><circle cx=\"12\" cy=\"8\" r=\"4.8\" fill=\"#bc002d\"/></svg>","HK":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#ee1c25\"/><g transform=\"scale(.026667)\" fill=\"#fff\"><path transform=\"rotate(0 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(0 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(72 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(72 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(144 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(144 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(216 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(216 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/><path transform=\"rotate(288 450 300)\" d=\"M493 125a28 28 0 0 0-15 42 45 45 0 0 1-20 66 39 39 0 0 0-11 64 68 68 0 0 1-17-94 16 16 0 0 1-1-1 70 70 0 0 0 17 96 90 90 0 0 1 47-173\"/><path transform=\"rotate(288 450 300)\" d=\"M452 181l-28 12 29 6-20-23 3 30\"/></g></svg>","TW":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><g transform=\"scale(.2)\"><rect width=\"120\" height=\"80\" fill=\"#fe0000\"/><rect width=\"60\" height=\"40\" fill=\"#000094\"/><g fill=\"#fff\"><path d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/><path transform=\"rotate(30 30 20)\" d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/><path transform=\"rotate(60 30 20)\" d=\"M30 5l4 15-4 15-4-15zM15 20l15 4 15-4-15-4z\"/></g><circle cx=\"30\" cy=\"20\" r=\"8\" fill=\"#fff\" stroke=\"#000094\"/></g></svg>","IN":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><rect width=\"24\" height=\"5.33\" fill=\"#ff6820\"/><rect y=\"10.67\" width=\"24\" height=\"5.33\" fill=\"#046a38\"/><circle cx=\"12\" cy=\"8\" r=\"2.45\" fill=\"#07038d\"/><circle cx=\"12\" cy=\"8\" r=\"2.12\" fill=\"#fff\"/><g stroke=\"#07038d\" stroke-width=\".2\"><line x1=\"12.45\" y1=\"8.00\" x2=\"14.05\" y2=\"8.00\"/><line x1=\"12.43\" y1=\"8.12\" x2=\"13.98\" y2=\"8.53\"/><line x1=\"12.39\" y1=\"8.22\" x2=\"13.78\" y2=\"9.03\"/><line x1=\"12.32\" y1=\"8.32\" x2=\"13.45\" y2=\"9.45\"/><line x1=\"12.22\" y1=\"8.39\" x2=\"13.03\" y2=\"9.78\"/><line x1=\"12.12\" y1=\"8.43\" x2=\"12.53\" y2=\"9.98\"/><line x1=\"12.00\" y1=\"8.45\" x2=\"12.00\" y2=\"10.05\"/><line x1=\"11.88\" y1=\"8.43\" x2=\"11.47\" y2=\"9.98\"/><line x1=\"11.78\" y1=\"8.39\" x2=\"10.98\" y2=\"9.78\"/><line x1=\"11.68\" y1=\"8.32\" x2=\"10.55\" y2=\"9.45\"/><line x1=\"11.61\" y1=\"8.22\" x2=\"10.22\" y2=\"9.03\"/><line x1=\"11.57\" y1=\"8.12\" x2=\"10.02\" y2=\"8.53\"/><line x1=\"11.55\" y1=\"8.00\" x2=\"9.95\" y2=\"8.00\"/><line x1=\"11.57\" y1=\"7.88\" x2=\"10.02\" y2=\"7.47\"/><line x1=\"11.61\" y1=\"7.78\" x2=\"10.22\" y2=\"6.97\"/><line x1=\"11.68\" y1=\"7.68\" x2=\"10.55\" y2=\"6.55\"/><line x1=\"11.78\" y1=\"7.61\" x2=\"10.97\" y2=\"6.22\"/><line x1=\"11.88\" y1=\"7.57\" x2=\"11.47\" y2=\"6.02\"/><line x1=\"12.00\" y1=\"7.55\" x2=\"12.00\" y2=\"5.95\"/><line x1=\"12.12\" y1=\"7.57\" x2=\"12.53\" y2=\"6.02\"/><line x1=\"12.22\" y1=\"7.61\" x2=\"13.03\" y2=\"6.22\"/><line x1=\"12.32\" y1=\"7.68\" x2=\"13.45\" y2=\"6.55\"/><line x1=\"12.39\" y1=\"7.77\" x2=\"13.78\" y2=\"6.97\"/><line x1=\"12.43\" y1=\"7.88\" x2=\"13.98\" y2=\"7.47\"/></g><circle cx=\"12\" cy=\"8\" r=\".42\" fill=\"#07038d\"/></svg>","CA":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#d52b1e\"/><g transform=\"scale(.0025)\"><path fill=\"#fff\" d=\"m2400 0h4800v4800h-4800zm2490 4430-45-863a95 95 0 0 1 111-98l859 151-116-320a65 65 0 0 1 20-73l941-762-212-99a65 65 0 0 1-34-79l186-572-542 115a65 65 0 0 1-73-38l-105-247-423 454a65 65 0 0 1-111-57l204-1052-327 189a65 65 0 0 1-91-27l-332-652-332 652a65 65 0 0 1-91 27l-327-189 204 1052a65 65 0 0 1-111 57l-423-454-105 247a65 65 0 0 1-73 38l-542-115 186 572a65 65 0 0 1-34 79l-212 99 941 762a65 65 0 0 1 20 73l-116 320 859-151a95 95 0 0 1 111 98l-45 863z\"/></g></svg>","AU":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#00008b\"/><svg x=\"0\" y=\"0\" width=\"12\" height=\"8\" viewBox=\"0 0 12 8\"><rect width=\"12\" height=\"8\" fill=\"#00008b\"/><path d=\"M0 0L12 8M12 0L0 8\" stroke=\"#fff\" stroke-width=\"1.7\"/><path d=\"M0 0L12 8M12 0L0 8\" stroke=\"#cf142b\" stroke-width=\".8\"/><path d=\"M6 0V8M0 4H12\" stroke=\"#fff\" stroke-width=\"2.6\"/><path d=\"M6 0V8M0 4H12\" stroke=\"#cf142b\" stroke-width=\"1.4\"/></svg><g fill=\"#fff\"><path d=\"M6.00 10.25L6.36 11.36L7.45 10.95L6.80 11.92L7.80 12.51L6.64 12.61L6.80 13.77L6.00 12.92L5.20 13.77L5.36 12.61L4.20 12.51L5.20 11.92L4.55 10.95L5.64 11.36Z\"/><path d=\"M18.00 12.34L18.16 12.86L18.67 12.66L18.37 13.12L18.84 13.39L18.30 13.44L18.37 13.97L18.00 13.58L17.63 13.97L17.70 13.44L17.16 13.39L17.63 13.12L17.33 12.66L17.84 12.86Z\"/><path d=\"M15.00 6.14L15.16 6.66L15.67 6.46L15.37 6.92L15.84 7.19L15.30 7.24L15.37 7.77L15.00 7.38L14.63 7.77L14.70 7.24L14.16 7.19L14.63 6.92L14.33 6.46L14.84 6.66Z\"/><path d=\"M18.00 1.84L18.16 2.36L18.67 2.16L18.37 2.62L18.84 2.89L18.30 2.94L18.37 3.47L18.00 3.08L17.63 3.47L17.70 2.94L17.16 2.89L17.63 2.62L17.33 2.16L17.84 2.36Z\"/><path d=\"M20.65 5.04L20.81 5.56L21.32 5.36L21.02 5.82L21.49 6.09L20.95 6.14L21.02 6.67L20.65 6.28L20.28 6.67L20.35 6.14L19.81 6.09L20.28 5.82L19.98 5.36L20.49 5.56Z\"/><path d=\"M19.20 8.13L19.34 8.46L19.69 8.49L19.42 8.72L19.51 9.07L19.20 8.88L18.89 9.07L18.98 8.72L18.71 8.49L19.06 8.46Z\"/></g></svg>","EU":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#003399\"/><g fill=\"#ffcc00\"><path transform=\"rotate(0 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(30 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(60 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(90 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(120 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(150 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(180 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(210 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(240 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(270 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(300 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/><path transform=\"rotate(330 12 8)\" d=\"M12.00 1.50L12.25 2.21L13.00 2.23L12.40 2.68L12.62 3.40L12.00 2.97L11.38 3.40L11.60 2.68L11.00 2.23L11.75 2.21Z\"/></g></svg>","ID":"<svg class=\"flag-ic\" viewBox=\"0 0 24 16\" aria-hidden=\"true\" focusable=\"false\"><rect width=\"24\" height=\"16\" fill=\"#fff\"/><rect width=\"24\" height=\"8\" fill=\"#e70011\"/></svg>"};
  function flagHTML(mk) {
    var f = FLAGS[mk] || '';
    return f.replace('class="flag-ic"', 'class="flag-ic" style="width:18px;height:12px;display:inline-block"');
  }

  /* ================= range bar ================= */
  function rbGeom(item) {
    var rg = item.range;
    var dmin = Math.min(rg.low, rg.support_low);
    var dmax = Math.max(rg.high, rg.support_high);
    if (!(dmax > dmin)) dmax = dmin + Math.max(1, Math.abs(dmin) * 0.01);
    function p(x) { return Math.max(0, Math.min(100, (x - dmin) / (dmax - dmin) * 100)); }
    return { p: p, pExit: p(rg.low), pRes: p(rg.high), pNow: p(rg.now), pSL: p(rg.support_low), pSH: p(rg.support_high) };
  }
  function rangeBarHTML(item) {
    var g = rbGeom(item), rg = item.range, cur = item.currency, dec = item.decimals;
    var supMid = (rg.support_low + rg.support_high) / 2;
    function rel(x) { return fmtPct((x / rg.now - 1) * 100); }
    var supVal = (cur === 'KRW' && dec === 0)
      ? (fmtNum(rg.support_low, 0) + '~' + fmtNum(rg.support_high, 0))
      : (fmtPrice(rg.support_low, cur, dec) + ' ~ ' + fmtPrice(rg.support_high, cur, dec));
    return '<div class="rb" data-rb="1">' +
      '<div class="rb-head"><span class="rb-kick">' + esc(t('rb_kick')) + '</span><span class="rb-t">' + esc(t('rb_title')) + '</span><span class="rb-note">' + esc(t('rb_note')) + '</span></div>' +
      '<div class="rb-shell">' +
        '<div class="rb-track"></div>' +
        '<div class="rb-zone" style="left:' + g.pSL.toFixed(2) + '%;width:' + Math.max(1.5, g.pSH - g.pSL).toFixed(2) + '%"></div>' +
        '<div class="rb-pin exit" style="left:' + g.pExit.toFixed(2) + '%"></div>' +
        '<div class="rb-pin res" style="left:' + g.pRes.toFixed(2) + '%"></div>' +
        '<div class="rb-pin now" style="left:' + g.pNow.toFixed(2) + '%"></div>' +
        '<div class="rb-lab exit" data-role="exit" data-anchor="' + g.pExit.toFixed(2) + '" style="left:' + g.pExit.toFixed(2) + '%"><span class="k">' + esc(t('rb_exit')) + '</span><span class="v">' + fmtPrice(rg.low, cur, dec) + '</span><span class="s">' + rel(rg.low) + '</span></div>' +
        '<div class="rb-lab sup" data-role="sup" data-anchor="' + (((g.pSL + g.pSH) / 2)).toFixed(2) + '" style="left:' + ((g.pSL + g.pSH) / 2).toFixed(2) + '%"><span class="k">' + esc(t('rb_sup')) + '</span><span class="v">' + esc(supVal) + '</span><span class="s">' + esc(t('rb_avg', { v: fmtPrice(supMid, cur, dec) })) + '</span></div>' +
        '<div class="rb-lab now" data-role="now" data-anchor="' + g.pNow.toFixed(2) + '" style="left:' + g.pNow.toFixed(2) + '%"><span class="k">' + esc(t('rb_now')) + '</span><span class="v">' + fmtPrice(rg.now, cur, dec) + '</span><span class="s">' + esc(t('rb_base')) + '</span></div>' +
        '<div class="rb-lab res" data-role="res" data-anchor="' + g.pRes.toFixed(2) + '" style="left:' + g.pRes.toFixed(2) + '%"><span class="k">' + esc(t('rb_res')) + '</span><span class="v">' + fmtPrice(rg.high, cur, dec) + '</span><span class="s">' + rel(rg.high) + '</span></div>' +
      '</div>' +
    '</div>';
  }
  function layoutRangeBars(root) {
    var bars = (root || document).querySelectorAll('.rb[data-rb]');
    for (var bi = 0; bi < bars.length; bi++) {
      var bar = bars[bi];
      var shell = bar.querySelector('.rb-shell');
      if (!shell) continue;
      var W = shell.clientWidth;
      if (!W) continue;
      var labs = Array.prototype.slice.call(bar.querySelectorAll('.rb-lab'));
      if (!labs.length) continue;
      var items = labs.map(function (el) {
        el.style.top = '44px';
        el.style.transform = 'none';
        el.style.left = '0px';
        var w = el.offsetWidth;
        var anchor = parseFloat(el.getAttribute('data-anchor')) / 100 * W;
        var role = el.getAttribute('data-role');
        var left;
        if (role === 'exit') left = anchor;
        else if (role === 'res') left = anchor - w;
        else left = anchor - w / 2;
        return { el: el, role: role, anchor: anchor, w: w, left: left };
      });
      items.sort(function (a, b) { return a.left - b.left; });
      var GAP = 6;
      for (var i = 0; i < items.length; i++) {
        if (items[i].left < 0) items[i].left = 0;
        if (i > 0 && items[i].left < items[i - 1].left + items[i - 1].w + GAP) {
          items[i].left = items[i - 1].left + items[i - 1].w + GAP;
        }
      }
      for (var j = items.length - 1; j >= 0; j--) {
        if (items[j].left + items[j].w > W) items[j].left = Math.max(0, W - items[j].w);
        if (j < items.length - 1 && items[j].left + items[j].w > items[j + 1].left - GAP) {
          items[j].left = Math.max(0, items[j + 1].left - GAP - items[j].w);
        }
      }
      // 2차 왼쪽→오른쪽 재확인
      for (var k = 1; k < items.length; k++) {
        if (items[k].left < items[k - 1].left + items[k - 1].w + GAP) {
          items[k].left = items[k - 1].left + items[k - 1].w + GAP;
        }
      }
      for (var m = 0; m < items.length; m++) {
        items[m].el.style.left = Math.round(items[m].left) + 'px';
      }
      bar.classList.add('rb-ready');
    }
  }

  /* ================= canvas scorecard (1080×1350) ================= */
  function wrapLines(ctx, text, maxW, maxLines) {
    var words = String(text || '').split(/\s+/);
    var lines = [], cur = '';
    for (var i = 0; i < words.length; i++) {
      var test = cur ? cur + ' ' + words[i] : words[i];
      if (ctx.measureText(test).width <= maxW || !cur) { cur = test; }
      else { lines.push(cur); cur = words[i]; }
      if (lines.length >= maxLines) break;
    }
    if (cur && lines.length < maxLines) lines.push(cur);
    return lines;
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
  function drawScorecard(item, lang) {
    var cv = document.createElement('canvas');
    cv.width = 1080; cv.height = 1350;
    var ctx = cv.getContext('2d');
    var tt = function (k, vars) {
      var d = I18N[lang] || I18N.en;
      var s = (d[k] !== undefined ? d[k] : I18N.en[k]);
      if (vars) for (var x in vars) s = s.split('{' + x + '}').join(vars[x]);
      return s;
    };
    var FONT = '-apple-system,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans JP","Noto Sans SC",Arial,sans-serif';
    var gc = GRADE_COLOR[item.grade] || '#0F172A';
    var gbg = GRADE_BG[item.grade] || '#F1F5F9';
    // background
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 0, 1080, 1350);
    var grd = ctx.createLinearGradient(0, 0, 1080, 500);
    grd.addColorStop(0, '#FFFDF7'); grd.addColorStop(1, '#F4F7FD');
    ctx.fillStyle = grd; ctx.fillRect(0, 0, 1080, 470);
    ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, 470); ctx.lineTo(1080, 470); ctx.stroke();
    // top blush
    ctx.fillStyle = 'rgba(201,154,46,.10)'; ctx.beginPath(); ctx.arc(1010, 60, 220, 0, Math.PI * 2); ctx.fill();
    // header
    ctx.textBaseline = 'alphabetic';
    ctx.fillStyle = '#0F172A'; ctx.font = '900 30px ' + FONT;
    ctx.fillText('STOCKTIER', 60, 96);
    var wST = ctx.measureText('STOCKTIER').width;
    ctx.fillStyle = '#E7C35C'; rr(ctx, 60 + wST + 14, 66, 74, 36, 10); ctx.fill();
    ctx.fillStyle = '#3B2B05'; ctx.font = '900 20px ' + FONT; ctx.fillText('ETF', 60 + wST + 14 + 20, 91);
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 22px ' + FONT; ctx.textAlign = 'right';
    ctx.fillText('SCORECARD · ' + item.base_date, 1020, 94);
    ctx.textAlign = 'left';
    // ticker + name
    ctx.fillStyle = '#0F172A'; ctx.font = '900 76px ' + FONT;
    ctx.fillText(item.ticker, 60, 218);
    var tw = ctx.measureText(item.ticker).width;
    ctx.font = '800 22px ' + FONT; ctx.fillStyle = '#64748B';
    ctx.fillText(groupLabel(item.group) + ' · ' + catLabel(item.cat), 60 + tw + 24, 214);
    ctx.fillStyle = '#475569'; ctx.font = '600 27px ' + FONT;
    var nameLines = wrapLines(ctx, item.name, 960, 2);
    for (var i = 0; i < nameLines.length; i++) ctx.fillText(nameLines[i], 60, 258 + i * 34);
    // grade badge
    var by = 320;
    ctx.fillStyle = gbg; rr(ctx, 60, by, 148, 148, 30); ctx.fill();
    ctx.strokeStyle = gc; ctx.lineWidth = 4; rr(ctx, 60, by, 148, 148, 30); ctx.stroke();
    ctx.fillStyle = gc; ctx.font = '900 104px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(item.grade, 60 + 74, by + 78);
    ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
    // ring
    var cx = 916, cy = by + 74, r = 80;
    ctx.lineWidth = 18; ctx.strokeStyle = '#E8EDF5'; ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.stroke();
    ctx.lineWidth = 18; ctx.lineCap = 'round'; ctx.strokeStyle = gc; ctx.beginPath();
    ctx.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.max(0, Math.min(100, item.score)) / 100); ctx.stroke();
    ctx.fillStyle = '#0F172A'; ctx.font = '900 52px ' + FONT; ctx.textAlign = 'center';
    ctx.fillText(String(item.score), cx, cy + 10);
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 17px ' + FONT; ctx.fillText('/ 100', cx, cy + 40);
    ctx.textAlign = 'left';
    // auxiliary text near badge (score delta + tier word)
    ctx.fillStyle = '#64748B'; ctx.font = '800 24px ' + FONT;
    ctx.fillText('v8 TrendFlow ' + (lang === 'ko' ? '변형 A' : lang === 'ja' ? '変形A' : lang === 'zh' ? '变体A' : lang === 'id' ? 'varian A' : 'variant A') + ' · 95:5', 238, by + 52);
    ctx.fillStyle = '#0F172A'; ctx.font = '900 34px ' + FONT;
    ctx.fillText(groupLabel(item.group), 238, by + 98);
    ctx.fillStyle = '#64748B'; ctx.font = '700 22px ' + FONT;
    if (item.prev) ctx.fillText('T-1 ' + item.prev.grade + ' ' + item.prev.score + ' → ' + item.score + (item.prev.delta >= 0 ? ' (+' : ' (') + item.prev.delta + ')', 238, by + 134);
    // badges row
    var badges = (item.badges || []);
    if (badges.length) {
      var bx = 60, byy = 492;
      ctx.font = '800 19px ' + FONT;
      for (var b = 0; b < badges.length; b++) {
        var bl = badgeLabel(badges[b]);
        var bw = ctx.measureText(bl).width + 28;
        if (bx + bw > 1020) break;
        var bgcol = badges[b] === 'bond_relative' ? '#E2EBFF' : badges[b] === 'commodity_risk' ? '#FFF4E0' : badges[b] === 'captured' ? '#FCF3D9' : '#FCE4E7';
        var fgcol = badges[b] === 'bond_relative' ? '#2356C9' : badges[b] === 'commodity_risk' ? '#B45309' : badges[b] === 'captured' ? '#A97A0E' : '#BE3243';
        ctx.fillStyle = bgcol; rr(ctx, bx, byy, bw, 34, 10); ctx.fill();
        ctx.fillStyle = fgcol; ctx.fillText(bl, bx + 14, byy + 24);
        bx += bw + 8;
      }
    }
    // range bar block
    var ry = 548, rh = 246;
    ctx.fillStyle = '#F8FAFC'; rr(ctx, 54, ry, 972, rh, 26); ctx.fill();
    ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 2; rr(ctx, 54, ry, 972, rh, 26); ctx.stroke();
    ctx.fillStyle = '#94A3B8'; ctx.font = '900 17px ' + FONT;
    ctx.fillText('REFERENCE RANGE', 84, ry + 40);
    ctx.fillStyle = '#0F172A'; ctx.font = '900 24px ' + FONT;
    ctx.fillText(tt('rb_title'), 84 + 190, ry + 41);
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 17px ' + FONT; ctx.textAlign = 'right';
    ctx.fillText(tt('rb_note'), 996, ry + 40);
    ctx.textAlign = 'left';
    // rail
    var rl = 96, rr2 = 984, railY = ry + 96, railW = rr2 - rl;
    var gg = rbGeom(item);
    function X(p) { return rl + railW * p / 100; }
    var rg = item.range;
    var grad = ctx.createLinearGradient(rl, 0, rr2, 0);
    grad.addColorStop(0, '#F6CBD2'); grad.addColorStop(0.32, '#DCE6FF'); grad.addColorStop(0.5, '#EEF2F8'); grad.addColorStop(0.7, '#DCE6FF'); grad.addColorStop(1, '#D7F1E7');
    ctx.fillStyle = grad; rr(ctx, rl, railY - 7, railW, 14, 7); ctx.fill();
    ctx.strokeStyle = 'rgba(148,163,184,.4)'; ctx.lineWidth = 1.5; rr(ctx, rl, railY - 7, railW, 14, 7); ctx.stroke();
    // support zone
    var zx1 = X(gg.pSL), zx2 = X(gg.pSH);
    ctx.fillStyle = 'rgba(37,86,201,.16)'; rr(ctx, zx1, railY - 19, Math.max(6, zx2 - zx1), 38, 10); ctx.fill();
    ctx.strokeStyle = 'rgba(37,86,201,.55)'; ctx.lineWidth = 2; rr(ctx, zx1, railY - 19, Math.max(6, zx2 - zx1), 38, 10); ctx.stroke();
    // pins
    ctx.fillStyle = '#D0455A'; ctx.fillRect(X(gg.pExit) - 1.5, railY - 16, 3, 32);
    ctx.fillStyle = '#15803D'; ctx.fillRect(X(gg.pRes) - 1.5, railY - 16, 3, 32);
    ctx.beginPath(); ctx.arc(X(gg.pNow), railY, 11, 0, Math.PI * 2); ctx.fillStyle = '#FFFFFF'; ctx.fill();
    ctx.beginPath(); ctx.arc(X(gg.pNow), railY, 8.5, 0, Math.PI * 2); ctx.fillStyle = '#0F172A'; ctx.fill();
    // labels (4 columns, collision-free using simple lanes)
    var dec = item.decimals, cur = item.currency;
    function pr(x) { return cur === 'KRW' ? fmtNum(x, 0) + (lang === 'ko' ? '원' : '') : '$' + fmtNum(x, dec); }
    function relpc(x) { var v = (x / rg.now - 1) * 100; return (v > 0 ? '+' : '') + v.toFixed(1) + '%'; }
    var cols = [
      { role: 'exit', x: X(gg.pExit), align: 'left', k: tt('rb_exit'), v: pr(rg.low), s: relpc(rg.low), c: '#C13A50' },
      { role: 'sup', x: (X(gg.pSL) + X(gg.pSH)) / 2, align: 'center', k: tt('rb_sup'), v: cur === 'KRW' ? (fmtNum(rg.support_low, 0) + '~' + fmtNum(rg.support_high, 0)) : (pr(rg.support_low) + '~' + pr(rg.support_high)), s: tt('rb_avg', { v: pr((rg.support_low + rg.support_high) / 2) }), c: '#2356C9' },
      { role: 'now', x: X(gg.pNow), align: 'center', k: tt('rb_now'), v: pr(rg.now), s: tt('rb_base'), c: '#0F172A' },
      { role: 'res', x: X(gg.pRes), align: 'right', k: tt('rb_res'), v: pr(rg.high), s: relpc(rg.high), c: '#147A3B' }
    ];
    var boxes = [];
    for (var q = 0; q < cols.length; q++) {
      ctx.font = '900 26px ' + FONT;
      var vw = ctx.measureText(cols[q].v).width;
      ctx.font = '900 17px ' + FONT;
      var kw = ctx.measureText(cols[q].k).width;
      ctx.font = '800 18px ' + FONT;
      var sw = ctx.measureText(cols[q].s).width;
      var wdt = Math.max(vw, kw, sw) + 8;
      var left = cols[q].align === 'left' ? cols[q].x : cols[q].align === 'right' ? cols[q].x - wdt : cols[q].x - wdt / 2;
      boxes.push({ w: wdt, left: left, col: cols[q] });
    }
    boxes.sort(function (a, b) { return a.left - b.left; });
    for (var a1 = 0; a1 < boxes.length; a1++) { if (boxes[a1].left < 70) boxes[a1].left = 70; if (a1 > 0 && boxes[a1].left < boxes[a1 - 1].left + boxes[a1 - 1].w + 10) boxes[a1].left = boxes[a1 - 1].left + boxes[a1 - 1].w + 10; }
    for (var a2 = boxes.length - 1; a2 >= 0; a2--) { if (boxes[a2].left + boxes[a2].w > 1010) boxes[a2].left = 1010 - boxes[a2].w; if (a2 < boxes.length - 1 && boxes[a2].left + boxes[a2].w > boxes[a2 + 1].left - 10) boxes[a2].left = boxes[a2 + 1].left - 10 - boxes[a2].w; }
    for (var a3 = 0; a3 < boxes.length; a3++) {
      var bb = boxes[a3], cc = bb.col;
      var ly = ry + 148;
      ctx.textAlign = 'left';
      ctx.fillStyle = cc.c; ctx.font = '900 17px ' + FONT; ctx.fillText(cc.k, bb.left, ly);
      ctx.fillStyle = '#0F172A'; ctx.font = '900 26px ' + FONT; ctx.fillText(cc.v, bb.left, ly + 32);
      ctx.fillStyle = '#94A3B8'; ctx.font = '800 18px ' + FONT; ctx.fillText(cc.s, bb.left, ly + 56);
    }
    ctx.textAlign = 'left';
    // unified bars
    var uy = 828;
    ctx.fillStyle = '#0F172A'; ctx.font = '900 24px ' + FONT; ctx.fillText(tt('sec_unified'), 60, uy);
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 17px ' + FONT; ctx.textAlign = 'right'; ctx.fillText(tt('sec_unified_note'), 1020, uy); ctx.textAlign = 'left';
    var uni = item.unified || [];
    var ax = { trend: 'u_trend', flow: 'u_flow', rs: 'u_rs', mom: 'u_mom', val: 'u_val' };
    for (var u = 0; u < uni.length; u++) {
      var yy = uy + 34 + u * 66;
      var isAux = (u >= 2);
      ctx.fillStyle = '#334155'; ctx.font = '800 21px ' + FONT; ctx.fillText(tt(ax[uni[u].key]), 60, yy + 18);
      ctx.fillStyle = '#94A3B8'; ctx.font = '800 16px ' + FONT; ctx.textAlign = 'right'; ctx.fillText(uni[u].weight + '%', 928, yy + 18);
      ctx.fillStyle = '#0F172A'; ctx.font = '900 25px ' + FONT; ctx.textAlign = 'right'; ctx.fillText(uni[u].score.toFixed(1), 1020, yy + 22); ctx.textAlign = 'left';
      ctx.fillStyle = '#EDF1F6'; rr(ctx, 60, yy + 30, 860, 13, 6.5); ctx.fill();
      var fw = Math.max(8, 860 * Math.max(0, Math.min(100, uni[u].score)) / 100);
      var bgr = ctx.createLinearGradient(60, 0, 60 + fw, 0);
      if (isAux) { bgr.addColorStop(0, '#F2D387'); bgr.addColorStop(1, '#C6962A'); }
      else { bgr.addColorStop(0, '#A9BEF2'); bgr.addColorStop(1, '#3E6BDE'); }
      ctx.fillStyle = bgr; rr(ctx, 60, yy + 30, fw, 13, 6.5); ctx.fill();
    }
    // metrics boxes
    var my = 1218;
    var feeTxt = fmtFee(item.expense_ratio), dyTxt = item.dividend_yield == null ? '—' : Number(item.dividend_yield).toFixed(2) + '%';
    var posTxt = item.v8 && item.v8.features && item.v8.features.pos250 != null ? Number(item.v8.features.pos250).toFixed(0) + '%' : '—';
    var rsiTxt = item.indicators && item.indicators.rsi != null ? Number(item.indicators.rsi).toFixed(1) : '—';
    var mets = [
      { k: tt('m_fee'), v: feeTxt, s: '' },
      { k: tt('m_div'), v: dyTxt, s: '' },
      { k: tt('m_pos250'), v: posTxt, s: (item.v8 && item.v8.features && item.v8.features.abv200 === 1 ? tt('m_above') : tt('m_below')) + ' 200D' },
      { k: tt('m_rsi'), v: rsiTxt, s: 'ATR ' + (item.indicators && item.indicators.atr_pct != null ? Number(item.indicators.atr_pct).toFixed(1) + '%' : '—') }
    ];
    var mw = 230, mgap = 17;
    for (var k = 0; k < mets.length; k++) {
      var mx = 60 + k * (mw + mgap);
      ctx.fillStyle = '#F8FAFC'; rr(ctx, mx, my, mw, 82, 16); ctx.fill();
      ctx.strokeStyle = '#E2E8F0'; ctx.lineWidth = 1.5; rr(ctx, mx, my, mw, 82, 16); ctx.stroke();
      ctx.fillStyle = '#94A3B8'; ctx.font = '800 15px ' + FONT; ctx.fillText(mets[k].k, mx + 14, my + 26);
      ctx.fillStyle = '#0F172A'; ctx.font = '900 26px ' + FONT; ctx.fillText(mets[k].v, mx + 14, my + 58);
      if (mets[k].s) { ctx.fillStyle = '#94A3B8'; ctx.font = '700 13px ' + FONT; ctx.textAlign = 'right'; ctx.fillText(mets[k].s, mx + mw - 12, my + 58); ctx.textAlign = 'left'; }
    }
    // footer
    ctx.fillStyle = '#E2E8F0'; ctx.fillRect(60, 1318, 960, 1.5);
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 17px ' + FONT;
    ctx.fillText('stocktierglobal.com/etf/' + (item.market === 'US' ? 'us' : 'kr') + '/' + item.ticker + '/', 60, 1344);
    ctx.textAlign = 'right';
    var dl = (I18N[lang] || I18N.en).disclaimer || '';
    ctx.fillText(lang === 'ko' ? '정량 참고 지표 · 투자 자문 아님' : lang === 'ja' ? '定量参考値・投資助言ではありません' : lang === 'zh' ? '量化参考值 · 不构成投资建议' : lang === 'id' ? 'Referensi kuantitatif · bukan nasihat investasi' : 'Quantitative reference · not investment advice', 1020, 1344);
    ctx.textAlign = 'left';
    return cv;
  }

  /* ================= toast ================= */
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

  /* ================= home app ================= */
  var HOME = null;
  function initHome() {
    HOME = { data: {}, boot: cfg(), state: { market: 'US', grade: 'all', group: 'all', q: '', sort: 'score' }, loadToken: 0 };
    try {
      var qm = new URLSearchParams(location.search).get('market');
      if (qm && (qm.toUpperCase() === 'KR' || qm.toUpperCase() === 'US')) HOME.state.market = qm.toUpperCase();
      else { var sm = localStorage.getItem('etf_market'); if (sm === 'KR' || sm === 'US') HOME.state.market = sm; }
    } catch (e) {}
    var $ = function (id) { return document.getElementById(id); };
    var qEl = $('etfQ'), sortEl = $('etfSort');
    if (qEl) qEl.addEventListener('input', function () { HOME.state.q = this.value || ''; renderList(); });
    if (sortEl) sortEl.addEventListener('change', function () { HOME.state.sort = this.value; renderList(); });
    var seg = $('gradeSeg');
    if (seg) seg.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-grade]'); if (!b) return;
      HOME.state.grade = b.getAttribute('data-grade'); renderList();
    });
    wireLangButtons();
    document.addEventListener('etf-lang', function () { renderHomeChrome(); if (HOME.data[HOME.state.market]) renderMarket(); });
    window.addEventListener('resize', function () {});
    renderHomeChrome();
    loadMarket(HOME.state.market, true);
  }
  var TAB_LABELS = { US: 'US', KR: 'KR', JP: 'JP', HK: 'HK', TW: 'TW', IN: 'IN', CA: 'CA', AU: 'AU', EU: 'EU', ID: 'ID' };
  function renderHomeChrome() {
    var b = HOME.boot || cfg();
    var $ = function (id) { return document.getElementById(id); };
    document.title = t('hero_title') + ' — Stocktier ETF';
    var set = function (id, txt) { var e = $(id); if (e) e.textContent = txt; };
    set('hKicker', t('hero_kicker'));
    set('hTitle', t('hero_title'));
    set('hLead', t('hero_lead'));
    var m = $('hMeta');
    if (m) {
      var d = HOME.data[HOME.state.market] ? HOME.data[HOME.state.market].meta : null;
      var asof = d ? t('asof', { d: d.base_date, t: (d.generated_label || '').replace(' KST', '') }) : '';
      m.innerHTML = '<span class="pill gold"><b>' + esc(t('pill_universe')) + '</b></span>' +
        '<span class="pill"><b>' + esc(t('pill_model')) + '</b></span>' +
        '<span class="pill">' + esc(t('pill_rel')) + '</span>' +
        '<span class="pill">' + esc(t('pill_horizon')) + '</span>' +
        (asof ? '<span class="pill" id="asofPill">' + esc(asof) + '</span>' : '');
    }
    // static labels
    var sl = { idxTitle: 'idx_title', distTitle: 'dist_title', moversTitle: 'movers_title', nlEyebrow: 'nl_eyebrow', nlTitle: 'nl_title', nlDesc: 'nl_desc', nlNote: 'nl_note', discTitle: 'disclaimer', footData: 'foot_data' };
    for (var k in sl) { var e2 = $(k); if (e2) e2.textContent = t(sl[k]); }
    if ($('etfQ')) $('etfQ').placeholder = t('search_ph');
    if ($('nlBtn')) $('nlBtn').textContent = t('nl_btn');
    if ($('nlEmail')) $('nlEmail').placeholder = t('nl_ph');
    if ($('footTr')) $('footTr').textContent = t('nav_track');
    if ($('footBoard')) $('footBoard').textContent = t('nav_board');
    if ($('navBoard')) $('navBoard').textContent = t('nav_board');
    if ($('navTrack')) $('navTrack').textContent = t('nav_track');
    if ($('navMain')) $('navMain').textContent = t('nav_main');
    // tabs
    var tabsEl = $('mkTabs');
    if (tabsEl) {
      var boot = cfg();
      var tabs = boot.tabs || ['US', 'KR', 'JP', 'HK', 'TW', 'IN', 'CA', 'AU', 'EU', 'ID'];
      var active = boot.active || ['US', 'KR'];
      var html = '';
      for (var i = 0; i < tabs.length; i++) {
        var mk = tabs[i]; var on = active.indexOf(mk) >= 0;
        if (on) html += '<button type="button" class="mk-tab' + (HOME.state.market === mk ? ' active' : '') + '" data-mk="' + mk + '">' + flagHTML(mk) + '<span>' + esc(TAB_LABELS[mk] || mk) + '</span></button>';
        else html += '<button type="button" class="mk-tab off" disabled>' + flagHTML(mk) + '<span>' + esc(TAB_LABELS[mk] || mk) + '</span><span class="soon">' + esc(t('tab_soon')) + '</span></button>';
      }
      tabsEl.innerHTML = html;
      var btn = tabsEl.querySelectorAll('[data-mk]');
      for (var j = 0; j < btn.length; j++) btn[j].addEventListener('click', function () {
        var mk = this.getAttribute('data-mk'); if (mk === HOME.state.market) return;
        HOME.state.market = mk; HOME.state.grade = 'all'; HOME.state.group = 'all'; HOME.state.q = ''; if ($('etfQ')) $('etfQ').value = '';
        try { localStorage.setItem('etf_market', mk); history.replaceState(null, '', location.pathname + '?market=' + mk.toLowerCase()); } catch (e) {}
        gtagEvent('switch_market', { market: mk });
        renderHomeChrome();
        loadMarket(mk, false);
      });
    }
    // sort options
    var sEl = $('etfSort');
    if (sEl) {
      var opts = [['score', 'sort_score'], ['aum', 'sort_aum'], ['change', 'sort_change'], ['name', 'sort_name']];
      var cur = HOME.state.sort; sEl.innerHTML = opts.map(function (o) { return '<option value="' + o[0] + '"' + (o[0] === cur ? ' selected' : '') + '>' + esc(t(o[1])) + '</option>'; }).join('');
    }
    // grade seg
    var seg = $('gradeSeg');
    if (seg) {
      var gs = ['all', 'S', 'A', 'B', 'C'];
      seg.innerHTML = gs.map(function (g) { return '<button type="button" data-grade="' + g + '" class="' + (HOME.state.grade === g ? 'on' : '') + '">' + esc(g === 'all' ? t('grade_all') : g) + '</button>'; }).join('');
    }
  }
  function loadMarket(mk, first) {
    if (HOME.data[mk]) { renderMarket(); return; }
    var grid = document.getElementById('grid');
    if (grid) grid.innerHTML = '<div class="loading">' + esc(t('loading')) + '</div>';
    var token = ++HOME.loadToken;
    fetch('data/' + mk.toLowerCase() + '_latest.json', { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error('http ' + r.status); return r.json(); })
      .then(function (d) { HOME.data[mk] = d; if (token !== HOME.loadToken) return; renderHomeChrome(); renderMarket(); })
      .catch(function () { if (grid) grid.innerHTML = '<div class="empty-note">' + esc(t('load_err')) + '</div>'; });
  }
  function renderMarket() {
    var d = HOME.data[HOME.state.market]; if (!d) return;
    var $ = function (id) { return document.getElementById(id); };
    // indices
    var ix = $('idxGrid');
    if (ix) ix.innerHTML = (d.indices || []).map(function (x) {
      var ch = x.change_pct == null ? '' : '<span class="ch ' + (x.change_pct > 0 ? 'up' : x.change_pct < 0 ? 'down' : 'flat') + '">' + fmtPct(x.change_pct) + '</span>';
      return '<div class="idx-card">' + gradeBadge(x.grade) + '<div class="ix-body"><div class="nm">' + esc(LANG === 'ko' ? (x.name_ko || x.name) : x.name) + '</div>' +
        '<div class="val">' + fmtNum(x.close, 2) + ch + '</div></div></div>';
    }).join('');
    // group chips
    var gc = $('grpChips');
    if (gc) {
      var counts = d.meta.group_counts || {};
      var stocks = d.stocks || [];
      var gd = {};
      stocks.forEach(function (s) { (gd[s.group] = gd[s.group] || { S: 0, A: 0, B: 0, C: 0 })[s.grade]++; });
      var groups = Object.keys(counts);
      var html = '<button type="button" class="grp-chip' + (HOME.state.group === 'all' ? ' on' : '') + '" data-group="all"><span>' + esc(t('grp_all')) + '</span><span class="cnt">' + stocks.length + '</span></button>';
      var colors = { S: '#D4A730', A: '#2FB894', B: '#4E7BE8', C: '#DE6B79' };
      groups.forEach(function (g) {
        var dd = gd[g] || {};
        var dots = ['S', 'A', 'B', 'C'].map(function (k) { return dd[k] ? '<i style="background:' + colors[k] + '" title="' + k + ' ' + dd[k] + '"></i>' : ''; }).join('');
        html += '<button type="button" class="grp-chip' + (HOME.state.group === g ? ' on' : '') + '" data-group="' + esc(g) + '"><span>' + esc(groupLabel(g)) + '</span><span class="cnt">' + (counts[g] || 0) + '</span><span class="dots">' + dots + '</span></button>';
      });
      gc.innerHTML = html;
      var btns = gc.querySelectorAll('[data-group]');
      for (var i = 0; i < btns.length; i++) btns[i].addEventListener('click', function () { HOME.state.group = this.getAttribute('data-group'); renderMarket(); });
    }
    // distribution
    var db = $('distBox');
    if (db) {
      var dd2 = d.meta.distribution || {};
      var tot = (dd2.S || 0) + (dd2.A || 0) + (dd2.B || 0) + (dd2.C || 0) || 1;
      var bar = ['S', 'A', 'B', 'C'].map(function (g) { return '<span class="d' + g + '" style="width:' + ((dd2[g] || 0) / tot * 100).toFixed(2) + '%"></span>'; }).join('');
      var leg = ['S', 'A', 'B', 'C'].map(function (g) { return '<span>' + gradeBadge(g) + ' ' + g + '<b>' + (dd2[g] || 0) + '</b></span>'; }).join('');
      db.innerHTML = '<div class="dist-head">' + esc(t('dist_title')) + '<span>' + esc(t('dist_note')) + '</span></div><div class="dist-bar">' + bar + '</div><div class="dist-legend">' + leg + '</div>';
    }
    // movers
    var mb = $('moversBox');
    if (mb) {
      var mv = d.tier_movers || [];
      var head = '<div class="movers-head">' + esc(t('movers_title')) + ' <small>' + esc(t('movers_sub')) + ' · ' + mv.length + '</small></div>';
      if (!mv.length) mb.innerHTML = head + '<div class="movers-row"><span class="pill">' + esc(t('movers_empty')) + '</span></div>';
      else mb.innerHTML = head + '<div class="movers-row">' + mv.slice(0, 40).map(function (x) {
        var href = (HOME.state.market === 'US' ? 'us/' : 'kr/') + encodeURIComponent(x.ticker) + '/';
        return '<a class="mv ' + x.direction + '" href="' + href + '"><span class="arr">' + (x.direction === 'up' ? '▲' : '▼') + '</span>' + gradeBadge(x.prev_tier) + '<span class="dn">→</span>' + gradeBadge(x.tier) + '<b>' + esc(x.ticker) + '</b><span class="dn">' + fmtPctP(x.score_delta) + '</span></a>';
      }).join('') + '</div>';
    }
    renderList();
  }
  function renderList() {
    var d = HOME.data[HOME.state.market]; if (!d) return;
    var st = HOME.state;
    var q = (st.q || '').trim().toLowerCase();
    var list = (d.stocks || []).filter(function (s) {
      if (st.grade !== 'all' && s.grade !== st.grade) return false;
      if (st.group !== 'all' && s.group !== st.group) return false;
      if (q && (s.ticker.toLowerCase().indexOf(q) < 0 && String(s.name).toLowerCase().indexOf(q) < 0 && String(catLabel(s.cat)).toLowerCase().indexOf(q) < 0)) return false;
      return true;
    });
    if (st.sort === 'aum') list.sort(function (a, b) { return (b.aum || 0) - (a.aum || 0); });
    else if (st.sort === 'change') list.sort(function (a, b) { return (b.change_pct || -999) - (a.change_pct || -999); });
    else if (st.sort === 'name') list.sort(function (a, b) { return a.ticker < b.ticker ? -1 : a.ticker > b.ticker ? 1 : 0; });
    else list.sort(function (a, b) { return (b.score || 0) - (a.score || 0) || (b.aum || 0) - (a.aum || 0); });
    var rl = document.getElementById('resultLine');
    if (rl) rl.textContent = (list.length === (d.stocks || []).length) ? t('result_all', { n: list.length }) : t('result_shown', { n: list.length }) + ' / ' + (d.stocks || []).length;
    var seg = document.getElementById('gradeSeg');
    if (seg) Array.prototype.forEach.call(seg.children, function (b) { b.className = (b.getAttribute('data-grade') === st.grade ? 'on' : ''); });
    var grid = document.getElementById('grid');
    if (!grid) return;
    if (!list.length) { grid.innerHTML = '<div class="empty-note">' + esc(t('no_result')) + '</div>'; return; }
    grid.innerHTML = list.map(cardHTML).join('');
  }
  function cardHTML(s) {
    var href = (s.market === 'US' ? 'us/' : 'kr/') + encodeURIComponent(s.ticker) + '/';
    var pc = s.change_pct == null ? '' : '<span class="chg ' + (s.change_pct > 0 ? 'up' : s.change_pct < 0 ? 'down' : 'flat') + '"><span>' + fmtPct(s.change_pct) + '</span></span>';
    var bars = (s.unified || []).map(function (u, i) { return '<i class="f' + i + '"><span style="width:' + Math.max(3, Math.min(100, u.score)).toFixed(0) + '%"></span></i>'; }).join('');
    var bd = (s.badges || []).map(function (b) { return '<span class="badge ' + badgeClass(b) + '">' + esc(badgeLabel(b)) + '</span>'; }).join('');
    return '<a class="card g-' + esc(s.grade) + '" href="' + href + '" data-ticker="' + esc(s.ticker) + '">' +
      '<div class="card-top">' + gradeBadge(s.grade) + '<span class="tk">' + esc(s.ticker) + '</span><span class="cat">' + esc(catLabel(s.cat)) + '</span></div>' +
      '<div class="card-name">' + esc(s.name) + '</div>' +
      '<div class="card-mid"><div><div class="price">' + fmtPrice(s.close, s.currency, s.decimals) + '</div>' + pc + '</div>' +
      '<div class="score-wrap"><span class="score">' + Number(s.score).toFixed(1) + '<small>' + esc(t('pts')) + '</small></span></div></div>' +
      '<div class="ufive">' + bars + '</div>' +
      (bd ? '<div class="badges">' + bd + '</div>' : '') +
    '</a>';
  }

  /* ================= detail page ================= */
  function initDetail() {
    var el = document.getElementById('etf-item');
    var item = null;
    try { item = JSON.parse(el.textContent); } catch (e) {}
    if (!item) return;
    wireLangButtons();
    layoutRangeBars();
    var re = function () { setTimeout(function () { layoutRangeBars(); }, 30); };
    window.addEventListener('resize', re);
    document.addEventListener('etf-lang', function () { re(); });
    if (document.fonts && document.fonts.ready && document.fonts.ready.then) document.fonts.ready.then(function () { layoutRangeBars(); });
    gtagEvent('view_stock', { market: item.market, ticker: item.ticker });
    var saveBtn = document.getElementById('saveBtn');
    if (saveBtn) saveBtn.addEventListener('click', function () {
      try {
        var cv = drawScorecard(item, LANG);
        cv.toBlob(function (blob) {
          if (!blob) { toast(t('save_fail')); return; }
          var a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = 'StocktierETF_' + item.ticker + '_' + item.grade + '_' + item.base_date + '.png';
          document.body.appendChild(a); a.click();
          setTimeout(function () { URL.revokeObjectURL(a.href); if (a.parentNode) a.parentNode.removeChild(a); }, 1500);
          toast(t('saved_png'));
          gtagEvent('download_scorecard', { ticker: item.ticker, market: item.market, grade: item.grade });
        }, 'image/png');
      } catch (e) { toast(t('save_fail')); }
    });
    var shareBtn = document.getElementById('shareBtn');
    if (shareBtn) shareBtn.addEventListener('click', function () {
      var url = location.origin + location.pathname;
      var txt = t('share_text', { name: item.name, ticker: item.ticker, grade: item.grade, score: item.score, fee: fmtFee(item.expense_ratio), dy: (item.dividend_yield == null ? '—' : Number(item.dividend_yield).toFixed(2) + '%') });
      var u = 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(txt) + '&url=' + encodeURIComponent(url);
      window.open(u, '_blank', 'noopener');
      gtagEvent('share_link', { method: 'x', ticker: item.ticker });
    });
    var copyBtn = document.getElementById('copyBtn');
    if (copyBtn) copyBtn.addEventListener('click', function () {
      var url = location.origin + location.pathname;
      var done = function () { toast(t('copied')); gtagEvent('share_link', { method: 'copy', ticker: item.ticker }); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { toast(url); });
      else { toast(url); }
    });
  }

  /* ================= track record page ================= */
  var TR = null;
  function initTrack() {
    wireLangButtons();
    var el = document.getElementById('etf-tr');
    if (!el) return;
    try { TR = JSON.parse(el.textContent); } catch (e) { return; }
    var state = { tab: 'grades', market: 'all', page: 0, pageSize: 30 };
    var $ = function (id) { return document.getElementById(id); };
    function renderTabs() {
      var tabs = $('trTabs'); if (!tabs) return;
      var defs = [['grades', 'tr_tab_grades'], ['group', 'tr_tab_group'], ['open', 'tr_tab_open'], ['closed', 'tr_tab_closed']];
      tabs.innerHTML = defs.map(function (d) { return '<button type="button" class="tr-tab' + (state.tab === d[0] ? ' on' : '') + '" data-tab="' + d[0] + '">' + esc(t(d[1])) + '</button>'; }).join('');
      Array.prototype.forEach.call(tabs.querySelectorAll('[data-tab]'), function (b) { b.addEventListener('click', function () { state.tab = this.getAttribute('data-tab'); state.page = 0; renderTabs(); renderPanel(); }); });
    }
    function renderPanel() {
      var panels = ['grades', 'group', 'open', 'closed'];
      panels.forEach(function (p) { var e = $('trPanel-' + p); if (e) e.hidden = (p !== state.tab); });
      var la = $('trListArea');
      var isList = (state.tab === 'open' || state.tab === 'closed');
      if (la) la.hidden = !isList;
      if (isList) renderList();
    }
    function renderList() {
      var wrap = $('trListHost'); if (!wrap) return;
      var rows = (state.tab === 'open' ? (TR.open || []) : (TR.closed || [])).filter(function (r) { return state.market === 'all' || r.market === state.market; });
      var countEl = $('trListCount'); if (countEl) countEl.textContent = t('tr_show', { n: rows.length });
      var pages = Math.max(1, Math.ceil(rows.length / state.pageSize));
      if (state.page >= pages) state.page = 0;
      var pageRows = rows.slice(state.page * state.pageSize, (state.page + 1) * state.pageSize);
      var cols = state.tab === 'open'
        ? ['tr_col_date', 'tr_col_ticker', 'tr_col_name', 'tr_col_group', 'tr_col_grade', 'tr_col_entry', 'tr_col_due', 'tr_col_left', 'tr_col_ret']
        : ['tr_col_date', 'tr_col_ticker', 'tr_col_name', 'tr_col_group', 'tr_col_grade', 'tr_col_entry', 'tr_col_exit', 'tr_col_ret'];
      var th = cols.map(function (c) { return '<th>' + esc(t(c)) + '</th>'; }).join('');
      var body = pageRows.map(function (r) {
        var href = '/' + 'etf/' + r.market.toLowerCase() + '/' + encodeURIComponent(r.ticker) + '/';
        var tds = [];
        if (state.tab === 'open') {
          tds = ['<td>' + esc(r.date) + '</td>', '<td><a href="' + href + '"><b>' + esc(r.ticker) + '</b></a></td>', '<td>' + esc(r.name) + '</td>', '<td>' + esc(groupLabel(r.group)) + '</td>', '<td>' + gradeBadge(r.grade) + '</td>',
            '<td class="num">' + fmtPrice(r.entry, r.currency, r.decimals) + '</td>', '<td>' + esc(r.due_date || '—') + '</td>', '<td class="num">' + (r.days_left == null ? '—' : r.days_left) + '</td>',
            '<td class="num ret ' + (r.ret >= 0 ? 'pos' : 'neg') + '">' + fmtPct(r.ret) + '</td>'];
        } else {
          tds = ['<td>' + esc(r.date) + '</td>', '<td><a href="' + href + '"><b>' + esc(r.ticker) + '</b></a></td>', '<td>' + esc(r.name) + '</td>', '<td>' + esc(groupLabel(r.group)) + '</td>', '<td>' + gradeBadge(r.grade) + '</td>',
            '<td class="num">' + fmtPrice(r.entry, r.currency, r.decimals) + '</td>', '<td class="num">' + fmtPrice(r.exit, r.currency, r.decimals) + '</td>',
            '<td class="num ret ' + (r.ret >= 0 ? 'pos' : 'neg') + '">' + fmtPct(r.ret) + '</td>'];
        }
        return '<tr>' + tds.join('') + '</tr>';
      }).join('');
      wrap.innerHTML = rows.length ? ('<div class="tr-scroll"><table class="tr-table"><thead><tr>' + th + '</tr></thead><tbody>' + body + '</tbody></table></div>') :
        '<div class="rules">' + esc(t('tr_no_rows')) + '</div>';
      var pager = $('trPager');
      if (pager) pager.innerHTML = pages > 1 ? ('<button type="button" id="trPrev"' + (state.page <= 0 ? ' disabled' : '') + '>' + esc(t('tr_prev')) + '</button><span>' + (state.page + 1) + ' / ' + pages + '</span><button type="button" id="trNext"' + (state.page >= pages - 1 ? ' disabled' : '') + '>' + esc(t('tr_next')) + '</button>') : '';
      if (pager) {
        var pv = document.getElementById('trPrev'), nx = document.getElementById('trNext');
        if (pv) pv.addEventListener('click', function () { state.page--; renderList(); });
        if (nx) nx.addEventListener('click', function () { state.page++; renderList(); });
      }
    }
    renderTabs();
    document.addEventListener('etf-lang', function () { renderTabs(); renderPanel(); });
    var mr = $('trMarket'); if (mr) mr.addEventListener('change', function () { state.market = this.value; state.page = 0; renderList(); });
    renderPanel();
  }

  /* ================= boot ================= */
  function boot() {
    applyLang(LANG);
    wireLangButtons();
    if (document.getElementById('home-app')) initHome();
    else if (document.getElementById('etf-item')) initDetail();
    else if (document.getElementById('etf-tr')) initTrack();
    else wireLangButtons();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
