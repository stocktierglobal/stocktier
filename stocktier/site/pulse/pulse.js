/* StockTier Market Pulse (/pulse/) — front-end v2: 5-language labels, EN/KO content (JA·ZH·ID label pack),
   US/KR board switcher (EN = US-only edition, KO = KR + US), stg_theme dark/light toggle.
   Static HTML is the EN pre-render (SEO); on load the board is hydrated from /data/pulse_latest.json
   and re-rendered for the active language. */
(function () {
  'use strict';
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var KEY = 'stg_lang';
  var board = null;
  var visitStats = null;
  var activeTab = 'us';
  var userPickedTab = false;
  var PL_LOGO = new Image();
  var PL_LOGO_OK = false;
  PL_LOGO.onload = function () { PL_LOGO_OK = true; };
  PL_LOGO.src = '/logo.png';

  /* ---------- UI labels (5 languages) ---------- */
  var I18N = {
    en: {
      nav_pulse: 'Market Pulse', nav_board: 'Tier Board', nav_etf: 'ETF Tiers',
      nav_tr: 'Track Record', nav_compare: 'Stock vs Stock', nav_more: 'More', nav_method: 'Methodology',
      nav_guides: 'Guides', nav_about: 'About', nav_contact: 'Contact', nav_charttier: '🎮 ChartTier',
      tab_us: 'US Market Board', tab_kr: 'Korea Market Board', updated: 'Updated', asof: 'Session',
      idx_close: 'Close', idx_intra: 'Intraday', idx_prev: 'Prev close', leaders_note_sum: 'How to read these numbers',
      col_time: 'Time (ET)', col_note: 'Note / result',
      col_kr: ['KOSPI', 'KOSDAQ', 'Futures'], col_us: ['S&P 500', 'Nasdaq', 'SOX'],
      cap_us: '8:30 AM ET pre-open → 9:30 AM open → hourly → 4:00 PM ET close',
      cap_kr: '6:30 AM pre-open base → hourly → 3:30 PM close (KST)',
      track_foot: 'Base = pre-open scenario band · Confirmed = actual change · Scheduled = pending. Band widths scale with 20-day realized volatility.',
      comment_title: '🧭 Market analysis',
      leaders_kr_empty: 'No matching candidates.',
      period_return: 'Period return', net_buying: 'net buying', last_day: 'last day', price: 'price', mcap: 'mcap',
      le_foreign: 'Foreign', le_inst: 'Institutions', le_pension: 'Pension',
      ev_cap: '2015–2026 · 12-year backtest', ev_model: 'Model', ev_limits: 'Limitations',
      disc_core: 'This board transparently computes market scenarios strictly from our defined macro, overnight futures, and capital-flow criteria for reference only. No directional accuracy or return is guaranteed, and all investment decisions remain solely with the user.',
      rule_main: 'All scenarios, ranges and figures on this page are quantitative references built from public market data and past statistics. They are not trading recommendations or investment advice, and past results do not guarantee future returns.',
      rule_warn: 'Investment caution', rule_warn2: "Markets can move against any scenario. Decisions and their consequences are the investor's own.",
      rule_src: 'Data: Naver Finance (indices · investor flows · program trading · FX · intraday series) · KRX Information Data System (KOSPI 200 night futures MDCSTAT12701 · investor net-buy rankings MDCSTAT02401) · Yahoo Finance (US indices · futures · macro · sector ETFs · stocks) · CNBC (US after-hours quotes). The 12-year (2015–2026) macro and flow backtest feeds the scenario score and expected band.',
      cta_board: '🔍 Curious where your watchlist stocks rank today? → Open StockTier Global Tier Board ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'Pre-market scenarios in your inbox every morning',
      nl_desc: 'Free daily digest of tier upgrades, downgrades and the pre-market board.',
      nl_btn: 'Subscribe free', nl_note: 'Delivered via Buttondown. Unsubscribe at any time.',
      foot_pulse: 'Market Pulse', foot_board: 'Tier Board', foot_etf: 'ETF Tiers', foot_tr: 'Track Record',
      foot_compare: 'Compare', foot_method: 'Methodology', foot_about: 'About', foot_contact: 'Contact',
      foot_privacy: 'Privacy', foot_terms: 'Terms', foot_disclaimer: 'Disclaimer', visitors: 'Visitors · Today {t} · Total {n}',
      png_save: 'Save PNG', png_preparing: 'Preparing PNG…', png_saved: 'PNG saved · check your downloads', png_err: 'Could not create the PNG',
      arc_dir_short: 'Dir', card_scenario: 'Scenario', card_updated: 'Updated',
      arc_collect: 'Collecting {mk} track record ({n}/{m} sessions)',
      arc_mk_us: 'US', arc_mk_kr: 'KR',
      arc_sum_mkt: '{mk} cumulative record',
      arc_cap: 'Adds automatically after each close',
      arc_cap_ready: '{n} sessions recorded · adds automatically after each close',
      arc_empty: 'No completed {mk} sessions yet — the first one is added automatically after the close.',
      arc_sum_title: 'Cumulative record', arc_sum_sessions: '{n} sessions',
      arc_sum_band: 'Band hit rate', arc_sum_dir: 'Direction match',
      arc_sum_all: 'All', arc_sum_kr: 'Korea', arc_sum_us: 'US',
      arc_older_show: 'Show older sessions ({n})', arc_older_hide: 'Hide older sessions',
      card_disc: 'Reference scenario based on public market data — not investment advice. Past results do not guarantee future returns.',
      page_title: 'Market Pulse — Korea · US Pre-Market Scenario Board (Hourly Tracking) | StockTier Global'
    },
    ko: {
      nav_pulse: '마켓 펄스', nav_board: '주식 티어보드', nav_etf: 'ETF 티어',
      nav_tr: '성적표', nav_compare: '종목 비교', nav_more: '더보기', nav_method: '방법론',
      nav_guides: '가이드', nav_about: '소개', nav_contact: '문의', nav_charttier: '🎮 ChartTier',
      tab_us: '미국 마켓보드', tab_kr: '한국 마켓보드', updated: '최종 갱신', asof: '세션',
      idx_close: '마감', idx_intra: '장중', idx_prev: '전일 종가', leaders_note_sum: '지표 읽는 법',
      col_time: '시각 (KST)', col_note: '비고 / 결과',
      col_kr: ['코스피', '코스닥', '선물'], col_us: ['S&P 500', '나스닥', 'SOX'],
      cap_us: '22:30 장전 → 23:30 개장 → 매시 → 06:00 마감 (KST)',
      cap_kr: '06:30 장전 기준선 → 매시 정각 → 15:30 마감 (KST)',
      track_foot: '기준 = 장전 시나리오 예상 밴드 · 확정 = 실제 등락률 · 예정 = 대기 · 밴드 폭은 최근 20거래일 변동성에 비례합니다.',
      comment_title: '🧭 시장 분석 코멘트',
      leaders_kr_empty: '조건에 맞는 종목이 없습니다.',
      period_return: '기간 수익률', net_buying: '순매수', last_day: '최근일', price: '현재가', mcap: '시총',
      le_foreign: '외국인', le_inst: '기관', le_pension: '연기금',
      ev_cap: '2015~2026 · 12년 백테스트', ev_model: '모델', ev_limits: '한계',
      disc_core: '본 보드는 당사가 정한 매크로 지표·야간선물·수급 평가 기준에 따라 시장 시나리오를 투명하게 계산하여 참고용으로 제공할 뿐입니다. 특정 지수 방향이나 수익을 보장하지 않으며, 투자 판단의 최종 책임은 이용자 본인에게 있습니다.',
      rule_main: '이 페이지의 모든 시나리오·범위·수치는 공개 시세와 과거 통계로 계산한 정량적 참고 자료입니다. 매매 추천이나 투자 자문이 아니며, 과거 결과가 미래 수익을 보장하지 않습니다.',
      rule_warn: '투자주의', rule_warn2: '시장은 어떤 시나리오와도 반대로 움직일 수 있습니다. 투자 판단과 그 결과는 전적으로 투자자 본인의 책임입니다.',
      rule_src: '출처: 네이버 증권(지수·투자자 수급·프로그램 매매·환율·장중 시계열) · 한국거래소 정보데이터시스템(코스피200 야간선물 MDCSTAT12701 · 투자자별 순매수 상위종목 MDCSTAT02401) · Yahoo Finance(미국 지수·선물·매크로·섹터 ETF·종목) · CNBC(미국 시간외 시세). 12년(2015~2026) 매크로·수급 백테스트를 시나리오 점수와 예상 밴드에 반영했습니다.',
      cta_board: '🔍 내 관심 종목의 현재 티어와 지지 참고대가 궁금하다면? → StockTier Global 티어보드 보기 ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: '매일 아침 장전 시나리오를 메일로 받아보세요',
      nl_desc: '등급 변경과 장전 마켓보드를 무료로 요약해 보냅니다.',
      nl_btn: '무료 구독', nl_note: 'Buttondown 발송 · 언제든 구독 취소할 수 있습니다.',
      foot_pulse: '마켓 펄스', foot_board: '주식 티어보드', foot_etf: 'ETF 티어', foot_tr: '성적표',
      foot_compare: '종목 비교', foot_method: '방법론', foot_about: '소개', foot_contact: '문의',
      foot_privacy: '개인정보', foot_terms: '이용약관', foot_disclaimer: '면책', visitors: '방문자 · 오늘 {t} · 누적 {n}',
      png_save: 'PNG 저장', png_preparing: 'PNG 준비 중…', png_saved: 'PNG 저장됨 · 다운로드 폴더를 확인하세요', png_err: 'PNG를 만들지 못했습니다',
      arc_dir_short: '방향', card_scenario: '장전 시나리오', card_updated: '최종 갱신',
      arc_collect: '{mk} 누적 기록 수집 중 ({n}/{m}세션)',
      arc_mk_us: '미국', arc_mk_kr: '한국',
      arc_sum_mkt: '{mk} 누적 기록',
      arc_cap: '매일 마감 후 자동 누적',
      arc_cap_ready: '{n}세션 기록 · 매일 마감 후 자동 누적',
      arc_empty: '아직 완료된 {mk} 세션이 없습니다 — 첫 세션은 마감 후 자동으로 기록됩니다.',
      arc_sum_title: '누적 종합 기록', arc_sum_sessions: '{n}세션',
      arc_sum_band: '밴드 적중률', arc_sum_dir: '방향 일치율',
      arc_sum_all: '전체', arc_sum_kr: '한국', arc_sum_us: '미국',
      arc_older_show: '이전 기록 펼치기 ({n}건)', arc_older_hide: '이전 기록 접기',
      card_disc: '공개 시세 기반 참고 시나리오이며 투자 권유가 아닙니다. 과거 결과가 미래 수익을 보장하지 않습니다.',
      page_title: '마켓 펄스 — 한국·미국 마켓보드 (시간대별 트래킹) | StockTier Global'
    },
    ja: {
      nav_pulse: 'マーケットパルス', nav_board: '株式ティア', nav_etf: 'ETFティア',
      nav_tr: '成績表', nav_compare: '銘柄比較', nav_more: 'その他', nav_method: '方法論',
      nav_guides: 'ガイド', nav_about: '紹介', nav_contact: 'お問い合わせ', nav_charttier: '🎮 ChartTier',
      tab_us: '米国マーケットボード', tab_kr: '韓国マーケットボード', updated: '最終更新', asof: 'セッション',
      idx_close: '大引け', idx_intra: '取引中', idx_prev: '前日終値', leaders_note_sum: '指標の見方',
      col_time: '時刻 (ET)', col_note: '備考 / 結果',
      col_kr: ['KOSPI', 'KOSDAQ', '先物'], col_us: ['S&P 500', 'ナスダック', 'SOX'],
      cap_us: '8:30 AM ET 寄り前 → 9:30 AM 寄り付き → 毎時 → 4:00 PM ET 引け',
      cap_kr: '06:30 寄り前基準 → 毎正時 → 15:30 引け (KST)',
      track_foot: '基準＝寄り前シナリオの予想バンド・確定＝実際の騰落率・予定＝待機。バンド幅は直近20営業日の変動性に比例します。',
      comment_title: '🧭 市場分析コメント', leaders_kr_empty: '条件に合う銘柄はありません。',
      period_return: '期間リターン', net_buying: '純買い', last_day: '直近日', price: '現在値', mcap: '時価総額',
      le_foreign: '外国人', le_inst: '機関', le_pension: '年金',
      ev_cap: '2015–2026 · 12年バックテスト', ev_model: 'モデル', ev_limits: '限界',
      disc_core: '本ボードは、当社が定めたマクロ指標・夜間先物・需給評価基準に基づき市場シナリオを透明に算出し、参考用として提供するだけです。特定の指数方向や収益を保証せず、投資判断の最終責任は利用者本人にあります。',
      rule_main: 'このページのすべてのシナリオ・レンジ・数値は公開相場と過去統計から算出した定量的な参考資料です。売買推奨・目標価格・投資助言ではなく、過去の結果は将来の収益を保証しません。',
      rule_warn: '投資注意', rule_warn2: '市場はどのシナリオとも逆に動くことがあります。投資判断とその結果は投資家本人の責任です。',
      rule_src: '出典: Naver Finance（指数・投資者需給・プログラム売買・為替・時間帯系列） · KRX 情報データシステム（KOSPI200夜間先物 MDCSTAT12701 · 投資者別純買い上位 MDCSTAT02401） · Yahoo Finance（米国指数・先物・マクロ・セクターETF・個別株） · CNBC（米国時間外）。12年（2015–2026）バックテストをスコアと予想バンドに反映。',
      cta_board: '🔍 ウォッチリスト銘柄の現在のティアとサポート参考帯を見る → StockTier Global ティアボードへ ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: '毎朝、寄り前シナリオをメールで',
      nl_desc: '格付け変更と寄り前マーケットボードの無料ダイジェスト。',
      nl_btn: '無料購読', nl_note: 'Buttondown 配信 · いつでも解除できます。',
      foot_pulse: 'マーケットパルス', foot_board: '株式ティア', foot_etf: 'ETFティア', foot_tr: '成績表',
      foot_compare: '銘柄比較', foot_method: '方法論', foot_about: '紹介', foot_contact: 'お問い合わせ',
      foot_privacy: 'プライバシー', foot_terms: '利用規約', foot_disclaimer: '免責', visitors: '訪問者 · 今日 {t} · 累計 {n}',
      png_save: 'PNG保存', png_preparing: 'PNG準備中…', png_saved: 'PNGを保存しました', png_err: 'PNGを作成できませんでした',
      arc_dir_short: '方向', card_scenario: 'シナリオ', card_updated: '最終更新',
      arc_collect: '{mk}の記録を収集中 ({n}/{m}セッション)',
      arc_mk_us: '米国', arc_mk_kr: '韓国',
      arc_sum_mkt: '{mk}の累積記録',
      arc_cap: '毎日クローズ後に自動追加',
      arc_cap_ready: '{n}セッション記録 · 毎日クローズ後に自動追加',
      arc_empty: '完了した{mk}セッションはまだありません — 最初のセッションはクローズ後に自動で追加されます。',
      arc_sum_title: '累積記録', arc_sum_sessions: '{n}セッション',
      arc_sum_band: 'バンド的中率', arc_sum_dir: '方向一致率',
      arc_sum_all: '全体', arc_sum_kr: '韓国', arc_sum_us: '米国',
      arc_older_show: '過去の記録を表示 ({n}件)', arc_older_hide: '過去の記録を隠す',
      card_disc: '公開相場に基づく参考シナリオであり、投資助言ではありません。過去の結果は将来の収益を保証しません。',
      page_title: 'マーケットパルス — 米国マーケットボード | StockTier Global'
    },
    zh: {
      nav_pulse: '市场脉搏', nav_board: '股票梯队', nav_etf: 'ETF梯队',
      nav_tr: '成绩单', nav_compare: '个股对比', nav_more: '更多', nav_method: '方法论',
      nav_guides: '指南', nav_about: '关于', nav_contact: '联系', nav_charttier: '🎮 ChartTier',
      tab_us: '美国市场看板', tab_kr: '韩国市场看板', updated: '最后更新', asof: '交易日',
      idx_close: '收盘', idx_intra: '盘中', idx_prev: '前收盘', leaders_note_sum: '指标说明',
      col_time: '时间 (ET)', col_note: '备注 / 结果',
      col_kr: ['KOSPI', 'KOSDAQ', '期货'], col_us: ['S&P 500', '纳斯达克', 'SOX'],
      cap_us: '8:30 AM ET 盘前 → 9:30 AM 开盘 → 每小时 → 4:00 PM ET 收盘',
      cap_kr: '06:30 盘前基准 → 每小时 → 15:30 收盘 (KST)',
      track_foot: '基准＝盘前情景预期区间 · 确认＝实际涨跌幅 · 预计＝待定。区间宽度按近20日波动性比例调整。',
      comment_title: '🧭 市场分析评论', leaders_kr_empty: '没有符合条件的候选。',
      period_return: '期间收益', net_buying: '净买入', last_day: '最近日', price: '现价', mcap: '市值',
      le_foreign: '外资', le_inst: '机构', le_pension: '养老金',
      ev_cap: '2015–2026 · 12年回测', ev_model: '模型', ev_limits: '局限',
      disc_core: '本看板仅依据我们设定的宏观指标、夜盘期货与资金流评估标准透明计算市场情景，仅供参考。不保证任何指数方向或收益，投资决策的最终责任由用户本人承担。',
      rule_main: '本页所有情景、区间与数字均为基于公开行情与历史统计的量化参考资料，并非交易推荐、目标价或投资建议，过往结果不保证未来收益。',
      rule_warn: '投资注意', rule_warn2: '市场可能与任何情景相反运行。投资决策及其后果由投资者本人负责。',
      rule_src: '来源：Naver Finance（指数·投资者资金流·程序交易·汇率·分时序列） · KRX 信息数据系统（KOSPI200夜盘期货 MDCSTAT12701 · 投资者净买入排行 MDCSTAT02401） · Yahoo Finance（美国指数·期货·宏观·行业ETF·个股） · CNBC（美国盘后）。12年（2015–2026）回测已用于情景评分与预期区间。',
      cta_board: '🔍 想看你关注的股票当前梯队与支撑参考区？→ 打开 StockTier Global 梯队看板 ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: '每天早晨收到盘前情景邮件',
      nl_desc: '免费汇总评级变动与盘前市场看板。',
      nl_btn: '免费订阅', nl_note: 'Buttondown 推送 · 可随时退订。',
      foot_pulse: '市场脉搏', foot_board: '股票梯队', foot_etf: 'ETF梯队', foot_tr: '成绩单',
      foot_compare: '个股对比', foot_method: '方法论', foot_about: '关于', foot_contact: '联系',
      foot_privacy: '隐私', foot_terms: '条款', foot_disclaimer: '免责声明', visitors: '访客 · 今日 {t} · 累计 {n}',
      png_save: '保存PNG', png_preparing: '正在生成 PNG…', png_saved: 'PNG 已保存', png_err: '无法生成 PNG',
      arc_dir_short: '方向', card_scenario: '盘前情景', card_updated: '最后更新',
      arc_collect: '{mk} 累计记录收集中 ({n}/{m}个交易日)',
      arc_mk_us: '美国', arc_mk_kr: '韩国',
      arc_sum_mkt: '{mk}累计记录',
      arc_cap: '每个交易日收盘后自动添加',
      arc_cap_ready: '已记录 {n} 个交易日 · 每个交易日收盘后自动添加',
      arc_empty: '还没有已完成的{mk}交易日 — 第一个交易日将在收盘后自动添加。',
      arc_sum_title: '累计综合记录', arc_sum_sessions: '{n}个交易日',
      arc_sum_band: '区间命中率', arc_sum_dir: '方向一致率',
      arc_sum_all: '整体', arc_sum_kr: '韩国', arc_sum_us: '美国',
      arc_older_show: '展开以往记录 ({n}条)', arc_older_hide: '收起以往记录',
      card_disc: '基于公开行情的参考情景，并非投资建议。过往结果不保证未来收益。',
      page_title: '市场脉搏 — 美国市场看板 | StockTier Global'
    },
    id: {
      nav_pulse: 'Market Pulse', nav_board: 'Papan Tier Saham', nav_etf: 'Tier ETF',
      nav_tr: 'Rekam Jejak', nav_compare: 'Bandingkan Saham', nav_more: 'Lainnya', nav_method: 'Metodologi',
      nav_guides: 'Panduan', nav_about: 'Tentang', nav_contact: 'Kontak', nav_charttier: '🎮 ChartTier',
      tab_us: 'Papan Pasar AS', tab_kr: 'Papan Pasar Korea', updated: 'Diperbarui', asof: 'Sesi',
      idx_close: 'Tutup', idx_intra: 'Intraday', idx_prev: 'Penutupan sblm', leaders_note_sum: 'Cara membaca angka ini',
      col_time: 'Waktu (ET)', col_note: 'Catatan / hasil',
      col_kr: ['KOSPI', 'KOSDAQ', 'Futures'], col_us: ['S&P 500', 'Nasdaq', 'SOX'],
      cap_us: '8:30 AM ET pra-pembukaan → 9:30 AM pembukaan → tiap jam → 4:00 PM ET penutupan',
      cap_kr: '06:30 basis pra-pembukaan → tiap jam → 15:30 penutupan (KST)',
      track_foot: 'Basis = pita skenario pra-pembukaan · Terkonfirmasi = perubahan aktual · Terjadwal = menunggu. Lebar pita mengikuti volatilitas 20 hari.',
      comment_title: '🧭 Komentar analisis pasar', leaders_kr_empty: 'Tidak ada kandidat yang cocok.',
      period_return: 'Imbal hasil periode', net_buying: 'beli bersih', last_day: 'hari terakhir', price: 'harga', mcap: 'kap. pasar',
      le_foreign: 'Asing', le_inst: 'Institusi', le_pension: 'Pensiun',
      ev_cap: '2015–2026 · backtest 12 tahun', ev_model: 'Model', ev_limits: 'Batasan',
      disc_core: 'Papan ini menghitung skenario pasar secara transparan berdasarkan kriteria makro, futures malam, dan aliran modal yang kami tetapkan, hanya untuk referensi. Tidak ada jaminan arah indeks atau imbal hasil, dan semua keputusan investasi sepenuhnya menjadi tanggung jawab pengguna.',
      rule_main: 'Semua skenario, rentang, dan angka di halaman ini adalah referensi kuantitatif dari data pasar publik dan statistik historis. Bukan rekomendasi transaksi, target harga, atau nasihat investasi, dan hasil masa lalu tidak menjamin imbal hasil mendatang.',
      rule_warn: 'Peringatan investasi', rule_warn2: 'Pasar dapat bergerak berlawanan dengan skenario apa pun. Keputusan dan konsekuensinya adalah tanggung jawab investor.',
      rule_src: 'Sumber: Naver Finance (indeks · arus investor · program trading · FX · seri intraday) · KRX Information Data System (futures malam KOSPI 200 MDCSTAT12701 · peringkat beli bersih investor MDCSTAT02401) · Yahoo Finance (indeks AS · futures · makro · ETF sektor · saham) · CNBC (kuotasi after-hours AS). Backtest 12 tahun (2015–2026) dipakai untuk skor skenario dan pita perkiraan.',
      cta_board: '🔍 Ingin tahu peringkat tier saham pantauan Anda? → Buka Papan Tier StockTier Global ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'Skenario pra-pembukaan di kotak masuk setiap pagi',
      nl_desc: 'Ringkasan harian gratis perubahan tier dan papan pra-pembukaan.',
      nl_btn: 'Berlangganan gratis', nl_note: 'Dikirim via Buttondown. Berhenti kapan saja.',
      foot_pulse: 'Market Pulse', foot_board: 'Papan Tier', foot_etf: 'Tier ETF', foot_tr: 'Rekam Jejak',
      foot_compare: 'Bandingkan', foot_method: 'Metodologi', foot_about: 'Tentang', foot_contact: 'Kontak',
      foot_privacy: 'Privasi', foot_terms: 'Ketentuan', foot_disclaimer: 'Penafian', visitors: 'Pengunjung · Hari ini {t} · Total {n}',
      png_save: 'Simpan PNG', png_preparing: 'Menyiapkan PNG…', png_saved: 'PNG tersimpan', png_err: 'Tidak dapat membuat PNG',
      arc_dir_short: 'Arah', card_scenario: 'Skenario', card_updated: 'Diperbarui',
      arc_collect: 'Mengumpulkan rekam jejak {mk} ({n}/{m} sesi)',
      arc_mk_us: 'AS', arc_mk_kr: 'Korea',
      arc_sum_mkt: 'Rekor kumulatif {mk}',
      arc_cap: 'Ditambahkan otomatis setelah setiap penutupan',
      arc_cap_ready: '{n} sesi tercatat · ditambahkan otomatis setelah setiap penutupan',
      arc_empty: 'Belum ada sesi {mk} yang selesai — sesi pertama ditambahkan otomatis setelah penutupan.',
      arc_sum_title: 'Rekor kumulatif', arc_sum_sessions: '{n} sesi',
      arc_sum_band: 'Akurasi band', arc_sum_dir: 'Kesesuaian arah',
      arc_sum_all: 'Semua', arc_sum_kr: 'Korea', arc_sum_us: 'AS',
      arc_older_show: 'Tampilkan sesi sebelumnya ({n})', arc_older_hide: 'Sembunyikan sesi sebelumnya',
      card_disc: 'Skenario referensi dari data pasar publik — bukan nasihat investasi. Hasil masa lalu tidak menjamin imbal hasil mendatang.',
      page_title: 'Market Pulse — Papan Skenario Pra-Pembukaan AS | StockTier Global'
    }
  };

  var TIER_LBL = {
    en: { strong_long: 'Strongly Bullish', long: 'Bullish', mild_long: 'Slightly Bullish', neutral: 'Neutral', mild_short: 'Slightly Bearish', short: 'Bearish', strong_short: 'Strongly Bearish' },
    ko: { strong_long: '강롱', long: '롱', mild_long: '약롱', neutral: '중립', mild_short: '약숏', short: '숏', strong_short: '강숏' },
    ja: { strong_long: '強ロング', long: 'ロング', mild_long: '弱ロング', neutral: '中立', mild_short: '弱ショート', short: 'ショート', strong_short: '強ショート' },
    zh: { strong_long: '强多', long: '多', mild_long: '弱多', neutral: '中性', mild_short: '弱空', short: '空', strong_short: '强空' },
    id: { strong_long: 'Long Kuat', long: 'Long', mild_long: 'Long Ringan', neutral: 'Netral', mild_short: 'Short Ringan', short: 'Short', strong_short: 'Short Kuat' }
  };
  var TONE_TIER = { up: 'mild_long', flat: 'neutral', down: 'mild_short' };

  var STATUS_LBL = {
    en: { base: 'Base', confirmed: 'Confirmed', forecast: 'Scheduled' },
    ko: { base: '기준', confirmed: '확정', forecast: '예정' },
    ja: { base: '基準', confirmed: '確定', forecast: '予定' },
    zh: { base: '基准', confirmed: '确认', forecast: '预计' },
    id: { base: 'Basis', confirmed: 'Terkonfirmasi', forecast: 'Terjadwal' }
  };

  /* ---------- helpers ---------- */
  function $(s, el) { return (el || document).querySelector(s); }
  function esc(s) { return String(s === null || s === undefined ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function tr(o, lang) { if (o && typeof o === 'object') { return o[lang] || o.en || o.ko || ''; } return o === null || o === undefined ? '' : String(o); }
  function t(lang, key) { return (I18N[lang] && I18N[lang][key]) || I18N.en[key] || key; }
  function signCls(v) { return v === null || v === undefined || isNaN(v) ? 'flat' : (v > 0 ? 'up' : (v < 0 ? 'down' : 'flat')); }
  /* US English formatting: 24h 'HH:MM' → '8:30 AM' / '4:00 PM' */
  function time12(hhmm) {
    var m = /^(\d{1,2}):(\d{2})$/.exec(String(hhmm === null || hhmm === undefined ? '' : hhmm).trim());
    if (!m) return hhmm;
    var h = parseInt(m[1], 10), ap = h < 12 ? 'AM' : 'PM';
    return (h % 12 || 12) + ':' + m[2] + ' ' + ap;
  }
  /* '-0.4%~+0.8%' → '-0.4% / +0.8%' · '7,364~7,453' → '7,364–7,453' (KO keeps '~') */
  function rangeEn(s) {
    if (s === null || s === undefined) return '—';
    var str = String(s);
    if (str.indexOf('~') < 0) return str;
    var p = str.split('~');
    return (str.indexOf('%') >= 0 ? p[0] + ' / ' + p[1] : p[0] + '–' + p[1]);
  }
  function pct(v) { return (v === null || v === undefined || isNaN(v)) ? '—' : ((v > 0 ? '+' : '') + Number(v).toFixed(2) + '%'); }
  function eokEn(v) { if (v === null || v === undefined) return '—'; var s = v > 0 ? '+' : (v < 0 ? '-' : ''); return s + 'KRW ' + (Math.abs(v) / 10).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + 'bn'; }
  function eokKo(v) { if (v === null || v === undefined) return '—'; return (v > 0 ? '+' : '') + Math.round(v).toLocaleString('ko-KR') + '억'; }
  function wonEok(v) { if (v === null || v === undefined) return '—'; return Math.round(v).toLocaleString('ko-KR') + '억'; }
  function mcapTxt(lang, v) {
    if (v === null || v === undefined || isNaN(v)) return '—';
    if (v >= 10000) return (lang === 'ko') ? (v / 10000).toFixed(1) + '조' : 'KRW ' + (v / 10000).toFixed(1) + 'tn';
    return (lang === 'ko') ? Math.round(v).toLocaleString('ko-KR') + '억' : 'KRW ' + (v / 100).toFixed(1) + 'bn';
  }
  function tierLbl(lang, tier, tone) {
    var key = tier || TONE_TIER[tone || 'flat'] || 'neutral';
    return (TIER_LBL[lang] && TIER_LBL[lang][key]) || TIER_LBL.en[key] || key;
  }
  function statusLbl(lang, st) { return (STATUS_LBL[lang] && STATUS_LBL[lang][st]) || STATUS_LBL.en[st] || st; }
  function tierChip(lang, grade, link, sm) {
    var txt = grade ? (lang === 'ko' ? grade + ' 티어 보기 ↗' : grade + ' Tier ↗') : (lang === 'ko' ? '티어 보기 ↗' : 'View tier ↗');
    return '<a class="tier-chip' + (grade ? ' g-' + esc(grade) : '') + (sm ? ' sm' : '') + '" href="' + esc(link) + '">' + esc(txt) + '</a>';
  }

  /* ---------- renderers (mirror of the Python static pre-render) ---------- */
  function cellHtml(c, lang) {
    var st = c.status || 'confirmed';
    var state = c.state || 'flat';
    var line3 = c.line3 ? '<div class="vsub">' + esc(tr(c.line3, lang)) + '</div>' : '';
    var ko = (lang === 'ko');
    return '<div class="vcell st-' + st + ' tone-' + state + '">' +
      '<div class="vbadge vb-' + state + '"><span class="vb-l">' + esc(tierLbl(lang, c.tier, state)) + '</span>' +
      '<span class="vb-r">' + esc((ko ? (c.box_range || '—') : rangeEn(c.box_range))) + '</span></div>' +
      '<div class="vnum"><div class="vnow">' + esc(ko ? (c.line2 || '—') : rangeEn(c.line2)) + '</div>' + line3 + '</div></div>';
  }

  function slotsHtml(b, lang) {
    var cols = t(lang, b.key === 'kr' ? 'col_kr' : 'col_us');
    var rows = ['<div class="vrow vhead"><div class="vc-time">' + esc(t(lang, 'col_time')) + '</div>' +
      '<div class="vcells"><div class="vc-idx">' + esc(cols[0]) + '</div><div class="vc-idx">' + esc(cols[1]) + '</div><div class="vc-idx">' + esc(cols[2]) + '</div></div>' +
      '<div class="vc-note">' + esc(t(lang, 'col_note')) + '</div></div>'];
    (b.slots || []).forEach(function (s) {
      var st = s.status || 'confirmed';
      var tm;
      if (lang === 'ko') tm = (b.key === 'us') ? (s.time_kst || s.time) : s.time;
      else tm = time12(s.time);
      rows.push('<div class="vrow tslot st-' + st + '" data-status="' + st + '">' +
        '<div class="vtime"><span class="vt">' + esc(tm) + '</span><span class="vtag tag-' + st + '">' + esc(statusLbl(lang, st)) + '</span></div>' +
        '<div class="vcells">' + (s.cells || []).map(function (c) { return cellHtml(c, lang); }).join('') + '</div>' +
        '<div class="vnote" title="' + esc(tr(s.detail, lang)) + '">' + esc(tr(s.note, lang)) + '</div></div>');
    });
    return rows.join('');
  }

  function regimeHtml(reg, lang) {
    if (!reg) return '';
    var chips = (reg.notes || []).map(function (n) {
      return '<span class="rchip" title="' + esc(tr(n.note, lang)) + '">' + esc(tr(n.name, lang)) + '</span>';
    }).join('');
    return '<div class="regime-line"><span class="regime-title">' + esc(tr(reg.title, lang)) + '</span>' + chips + '</div>';
  }

  function commentHtml(b, lang) {
    var cm = b.comment || {};
    var upd = (lang === 'ko') ? (b.updated || '') : time12(b.updated || '');
    return '<section class="card comment-card"><div class="card-head"><h2>' + esc(t(lang, 'comment_title')) + '</h2>' +
      '<span class="cap">' + esc(t(lang, 'updated')) + ' ' + esc(upd) + ' ' + esc(b.cycle || '') + '</span></div>' +
      '<p class="comment-body">' + esc(tr(cm.body, lang)) + '</p>' +
      (cm.disclaimer ? '<p class="disc-line">' + esc(tr(cm.disclaimer, lang)) + '</p>' : '') + '</section>';
  }

  function krSectionHtml(sec, lang) {
    if (!sec) return '';
    var rows = (sec.items || []).map(function (it) {
      var badges = [];
      if (sec.key === 'flow') {
        (it.classes || []).forEach(function (c) {
          var nm = t(lang, c.key === 'foreign' ? 'le_foreign' : (c.key === 'inst' ? 'le_inst' : 'le_pension'));
          var unit = (lang === 'ko') ? '일' : (lang === 'ja' ? '日' : (lang === 'zh' ? '天' : 'd'));
          badges.push('<span class="bdg warn">' + esc(nm) + ' ' + c.streak + unit + '</span>');
        });
        badges.push('<span class="bdg">' + esc(t(lang, 'mcap')) + ' ' + esc(mcapTxt(lang, it.mcap_eok)) + '</span>');
      } else {
        badges.push('<span class="bdg">거래대금 ' + esc(wonEok(it.value_eok)) + '</span>');
        badges.push('<span class="bdg">' + esc(t(lang, 'mcap')) + ' ' + esc(mcapTxt(lang, it.mcap_eok)) + '</span>');
      }
      var meta = (sec.key === 'flow')
        ? (t(lang, 'period_return') + ' ' + pct(it.ret_period) + ' · ' + t(lang, 'net_buying') + ' ' + (lang === 'ko' ? eokKo(it.net_cum_yuk) : eokEn(it.net_cum_yuk)))
        : tr(it.desc, lang);
      return '<div class="rec-row"><div class="rec-top"><div class="rec-name"><a href="' + esc(it.link) + '">' + esc(it.name) + '</a><span>' + esc(it.code) + '</span></div>' +
        '<div class="rec-px"><span class="' + signCls(it.chg_pct) + '">' + esc(pct(it.chg_pct)) + '</span></div></div>' +
        '<div class="rec-meta">' + esc(meta) + '</div>' +
        '<div class="rec-foot"><div class="rec-badges">' + badges.join('') + '</div>' +
        tierChip(lang, it.grade, it.link || ('/kr/' + it.code + '/')) + '</div></div>';
    }).join('');
    return '<div class="lsec"><div class="lsec-head"><h3>' + esc(tr(sec.title, lang)) + '</h3>' +
      '<span class="cap">' + esc(tr(sec.cap, lang)) + '</span></div>' +
      '<div class="rec">' + (rows || '<div class="empty">' + esc(t(lang, 'leaders_kr_empty')) + '</div>') + '</div></div>';
  }

  function leadersHtml(b, lang) {
    var ld = b.leaders || {};
    if (ld.kind === 'kr') {
      var notes = [ld.flow, ld.burst].filter(Boolean).map(function (sec) {
        var n = tr(sec.note, lang);
        return n ? '<div class="hint">' + esc(n) + '</div>' : '';
      }).join('');
      return krSectionHtml(ld.flow, lang) + krSectionHtml(ld.burst, lang) +
        (notes ? '<details class="fold-hint"><summary>' + esc(t(lang, 'leaders_note_sum')) + '</summary><div class="fold-hint-body">' + notes + '</div></details>' : '');
    }
    var srows = (ld.sectors || []).map(function (s) {
      var chips = (s.chips || []).map(function (c) {
        return '<span class="chipk k-' + esc(c.k) + '">' + esc(tr(c.text, lang)) + '</span>';
      }).join('');
      var le = (s.leaders || []).map(function (x) {
        return '<span class="slead-item"><a href="' + esc(x.link) + '">' + esc(x.ticker) + '</a> ' +
          '<span class="' + signCls(x.chg_pct) + '">' + esc(pct(x.chg_pct)) + '</span> ' +
          tierChip(lang, x.grade, x.link || ('/us/' + x.ticker + '/'), true) + '</span>';
      }).join(' ');
      return '<div class="srow"><div class="srow-top"><a class="setf" href="' + esc(s.link) + '">' + esc(s.etf) + '</a>' +
        '<span class="snm">' + esc(tr(s.name, lang)) + '</span>' +
        '<span class="schg ' + signCls(s.chg_pct) + '">' + esc(pct(s.chg_pct)) + '</span>' +
        tierChip(lang, s.grade, s.link || ('/etf/us/' + s.etf + '/'), true) + '</div>' +
        '<div class="schips">' + chips + '</div>' +
        '<div class="slead">' + (le || '—') + '</div></div>';
    }).join('');
    return '<div class="card-head"><h2>📊 ' + esc(tr(ld.title, lang)) + '</h2><span class="cap">' + esc(tr(ld.cap, lang)) + '</span></div>' +
      '<div class="slist">' + srows + '</div>' +
      (tr(ld.note, lang) ? '<details class="fold-hint"><summary>' + esc(t(lang, 'leaders_note_sum')) + '</summary><div class="fold-hint-body"><div class="hint">' + esc(tr(ld.note, lang)) + '</div></div></details>' : '');
  }

  function evidenceHtml(b, lang) {
    var ev = b.evidence || {};
    var rows = (ev.rows || []).map(function (r) {
      return '<div class="evrow"><div class="ev-k">' + esc(tr(r.k, lang)) + '</div><div class="ev-v">' + esc(r.v) + '</div><div class="ev-n">' + esc(tr(r.n, lang)) + '</div></div>';
    }).join('');
    var lim = (ev.limits || []).map(function (x) { return '<li>' + esc(tr(x, lang)) + '</li>'; }).join('');
    return '<details class="card evidence-card" id="evidence-' + b.key + '"><summary><span>📐 ' + esc(tr(ev.title, lang)) + '</span><span class="cap">' + esc(t(lang, 'ev_cap')) + '</span></summary>' +
      '<div class="evrows">' + rows + '</div>' +
      '<div class="dcard" style="margin-top:10px"><h3>' + esc(t(lang, 'ev_model')) + '</h3><p class="hint">' + esc(tr(ev.formula, lang)) + '</p></div>' +
      '<div class="dcard" style="margin-top:10px"><h3>' + esc(t(lang, 'ev_limits')) + '</h3><ul class="lims">' + lim + '</ul></div></details>';
  }

  function panelHtml(b, lang) {
    var dline = tr(b.date_line, lang);
    return '<section class="card verdict-card board-card">' +
      '<div class="card-head"><h2>' + esc(tr(b.title, lang)) + '</h2><span class="cap">' + esc(t(lang, b.key === 'kr' ? 'cap_kr' : 'cap_us')) + '</span></div>' +
      regimeHtml(b.regime, lang) +
      (dline ? '<div class="board-date"><span class="bd-ico" aria-hidden="true">📅</span><span>' + esc(dline) + '</span></div>' : '') +
      '<div class="vtbl">' + slotsHtml(b, lang) + '</div>' +
      '<p class="hint board-foot">' + esc(t(lang, 'track_foot')) + '</p></section>' +
      '<div class="macro-strip" data-board="' + esc(b.key) + '" aria-label="Macro indicators">' + macroHtml(b, lang) + '</div>' +
      commentHtml(b, lang) +
      '<section class="card leaders-card">' + leadersHtml(b, lang) + '</section>' +
      '<a class="cta-banner" href="/" rel="noopener">' + esc(t(lang, 'cta_board')) + '</a>' +
      evidenceHtml(b, lang);
  }

  /* 현재 지수 3칸 카드 — 보드별 지수 라벨(한국어: 코스피·코스닥·코스피200 선물 / 나스닥·SOX) */
  var IDX_LABELS = {
    SPX: { en: 'S&P 500', ko: 'S&P 500', ja: 'S&P 500', zh: 'S&P 500', id: 'S&P 500' },
    NDX: { en: 'Nasdaq', ko: '나스닥', ja: 'ナスダック', zh: '纳斯达克', id: 'Nasdaq' },
    SOX: { en: 'SOX', ko: 'SOX', ja: 'SOX', zh: 'SOX', id: 'SOX' },
    KOSPI: { en: 'KOSPI', ko: '코스피', ja: 'KOSPI', zh: 'KOSPI', id: 'KOSPI' },
    KOSDAQ: { en: 'KOSDAQ', ko: '코스닥', ja: 'KOSDAQ', zh: 'KOSDAQ', id: 'KOSDAQ' },
    FUT: { en: 'KOSPI 200 fut.', ko: 'K200 선물', ja: 'K200先物', zh: 'K200期货', id: 'K200 futures' }
  };
  function idxCardRows(b) {
    var out = [];
    (b.indices || []).forEach(function (ix) {
      var val = null, chg = null, kind = '';
      for (var i = (b.slots || []).length - 1; i >= 0; i--) {
        var sl = b.slots[i];
        if (sl.status !== 'confirmed') continue;
        var c = null;
        (sl.cells || []).forEach(function (x) { if (x.key === ix.key) c = x; });
        if (c && c.status === 'confirmed' && c.value !== null && c.value !== undefined) {
          val = c.value; chg = c.chg_pct; kind = (sl.kind === 'close') ? 'close' : 'intra'; break;
        }
      }
      if (val === null || val === undefined) {
        if (ix.now && ix.now.value !== null && ix.now.value !== undefined) { val = ix.now.value; chg = ix.now.chg_pct; kind = 'intra'; }
        else { val = ix.prev_close; chg = ix.chg_pct; kind = 'prev'; }
      }
      out.push({ key: ix.key, val: val, chg: chg, kind: kind });
    });
    return out;
  }
  function idxCardsHtml(lang) {
    var b = board && board[activeTab];
    if (!b) return '';
    return idxCardRows(b).map(function (r) {
      var lab = (IDX_LABELS[r.key] || {})[lang] || (IDX_LABELS[r.key] || {}).en || r.key;
      var stK = r.kind === 'close' ? 'idx_close' : (r.kind === 'intra' ? 'idx_intra' : 'idx_prev');
      var v = (r.val === null || r.val === undefined || isNaN(r.val)) ? '—' : Number(r.val).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      var ch = r.chg;
      var cls = signCls(ch);
      var arrow = (ch !== null && ch !== undefined && ch > 0) ? '▲' : ((ch !== null && ch !== undefined && ch < 0) ? '▼' : '');
      return '<div class="idx-card"><div class="idx-top"><span class="idx-name">' + esc(lab) + '</span><span class="idx-state">' + esc(t(lang, stK)) + '</span></div>' +
        '<div class="idx-val">' + esc(v) + '</div>' +
        '<div class="idx-chg ' + cls + '">' + arrow + ' ' + esc(pct(ch)) + '</div></div>';
    }).join('');
  }

  function macroHtml(b, lang) {
    var key = (b && b.key) || activeTab;
    var list = (board.macro && board.macro[key]) || [];
    return list.map(function (m) {
      var cp = m.chg_pct;
      return '<div class="m-item"><span class="m-k">' + esc(tr(m.label, lang)) + '</span>' +
        '<span class="m-v">' + esc(m.value || '—') +
        (cp !== null && cp !== undefined ? '<span class="m-c ' + signCls(cp) + '">' + esc(pct(cp)) + '</span>' : '') +
        '</span></div>';
    }).join('');
  }

  /* ---------- Archive — expected vs actual (recent closed sessions) ----------
     선택한 시장(activeTab: us | kr)의 세션만 표시·집계한다 — 다른 시장 세션과 절대 섞지 않는다.
     <20세션: 큰 적중률 % 없이 수집 상태 배지 + 그 시장의 일별 로그.
     >=20세션: 그 시장만의 누적 요약 바(세션 수·밴드 적중률·방향 일치율) + 최근 6세션 + 이전 기록 접기/펼치기. ---------- */
  function arcPct(v) { return (v === null || v === undefined || isNaN(v)) ? '—' : Number(v).toFixed(1) + '%'; }
  function arcMarketLabel(lang, mk) {
    var k = 'arc_mk_' + mk;
    return (I18N[lang] && I18N[lang][k]) || I18N.en[k] || String(mk || '').toUpperCase();
  }
  function arcMarketPack(arc, mk) {
    if (!arc) return null;
    var markets = arc.markets || {};
    if (markets[mk]) {
      var mb = markets[mk] || {};
      var sm0 = mb.summary || null;
      var cnt = Number((mb.count !== null && mb.count !== undefined) ? mb.count : ((sm0 && sm0.total) || 0)) || 0;
      return { count: cnt, summary: sm0, recent: mb.recent || [], older: mb.older || [] };
    }
    /* 구버전 페이로드 호환 — 세션 목록에서 그 시장만 걸러 집계한다 */
    var thr0 = Number((arc.summary && arc.summary.threshold) || 20);
    var all = (arc.recent || arc.sessions || []).concat(arc.older || []);
    var mine = all.filter(function (s) { return String(s.market || '').toLowerCase() === mk; });
    var smk = (arc.summary && arc.summary.by_market && arc.summary.by_market[mk]) || null;
    var n = smk ? Number(smk.total || 0) : mine.length;
    var summary = { threshold: thr0, ready: n >= thr0 };
    if (smk) { for (var k in smk) { if (Object.prototype.hasOwnProperty.call(smk, k)) summary[k] = smk[k]; } }
    return {
      count: n, summary: summary,
      recent: (n >= thr0) ? mine.slice(0, 6) : mine,
      older: (n >= thr0) ? mine.slice(6, 66) : []
    };
  }
  function archiveHtml(lang, mk) {
    var arc = (board && board.archive) || null;
    if (!arc) return '';
    mk = String(mk || activeTab || 'us').toLowerCase();
    var pack = arcMarketPack(arc, mk) || { count: 0, summary: null, recent: [], older: [] };
    var sm = pack.summary || {};
    var mkl = arcMarketLabel(lang, mk);
    var recent = pack.recent || [];
    var ready = !!sm.ready;
    var total = Number(pack.count || 0);
    function sessHtml(s) {
      var rows = (s.indices || []).map(function (r) {
        var hit = !!r.hit;
        var dm = r.dir_match;
        var dcls = dm === true ? 'ok' : (dm === false ? 'no' : 'na');
        var dtxt = dm === true ? '✓' : (dm === false ? '✗' : '—');
        return '<div class="arc-row"><span class="arc-name">' + esc(tr(r.name, lang)) + '</span>' +
          '<span class="arc-band">' + esc(r.band_txt || '—') + '</span>' +
          '<span class="arc-act ' + signCls(r.actual_pct) + '">' + esc(r.actual_txt || '—') + '</span>' +
          '<span class="arc-badge ' + (hit ? 'hit' : 'miss') + '">' + (hit ? 'HIT' : 'MISS') + '</span>' +
          '<span class="arc-dir ' + dcls + '" title="' + esc(t(lang, 'arc_dir_short')) + '">' + dtxt + '</span></div>';
      }).join('');
      var dirTxt = s.dir_total ? (' · ' + esc(t(lang, 'arc_dir_short')) + ' ' + s.dir_count + '/' + s.dir_total) : '';
      return '<div class="arc-sess"><div class="arc-top">' +
        '<span class="arc-mk">' + esc(tr(s.market_label, lang)) + '</span>' +
        '<span class="arc-date">' + esc(tr(s.date_label, lang)) + (lang === 'ko' ? ' · 기준 ' : ' · Base ') + esc(s.base_time || '') + '</span>' +
        '<span class="arc-sum"><b>HIT ' + (s.hit_count || 0) + '/' + (s.hit_total || 0) + '</b>' + dirTxt + '</span>' +
        '</div>' + rows + '</div>';
    }
    var topHtml = '';
    if (ready) {
      function cell(st, kp, kc, kt) {
        st = st || {};
        return '<span class="arc-sum-cell"><b>' + esc(arcPct(st[kp])) + '</b><i>' + (Number(st[kc]) || 0) + '/' + (Number(st[kt]) || 0) + '</i></span>';
      }
      var body = '<div class="arc-sum-row"><span class="arc-sum-rl">' + esc(mkl) + '</span>' +
        cell(sm, 'hit_pct', 'hit_count', 'hit_total') + cell(sm, 'dir_pct', 'dir_count', 'dir_total') + '</div>';
      var sessTxt = esc(t(lang, 'arc_sum_sessions')).replace('{n}', '<b>' + total + '</b>');
      topHtml = '<div class="arc-summary">' +
        '<div class="arc-sum-top"><span class="arc-sum-title">' + esc(t(lang, 'arc_sum_mkt').replace('{mk}', mkl)) + '</span>' +
        '<span class="arc-sum-total">' + sessTxt + '</span></div>' +
        '<div class="arc-sum-grid">' +
        '<div class="arc-sum-row arc-sum-head"><span class="arc-sum-rl"></span><span>' + esc(t(lang, 'arc_sum_band')) + '</span><span>' + esc(t(lang, 'arc_sum_dir')) + '</span></div>' +
        body + '</div></div>';
    } else {
      var thr = Number(sm.threshold || 20);
      topHtml = '<div class="arc-collect" role="status"><span class="arc-collect-ico" aria-hidden="true">⏳</span><span>' +
        esc(t(lang, 'arc_collect').replace('{mk}', mkl).replace('{n}', String(total)).replace('{m}', String(thr))) + '</span></div>';
    }
    var recentHtml = recent.length
      ? recent.map(sessHtml).join('')
      : '<div class="arc-empty">' + esc(t(lang, 'arc_empty').replace('{mk}', mkl)) + '</div>';
    var older = (ready && pack.older) ? pack.older : [];
    var olderHtml = '';
    if (older.length) {
      olderHtml = '<details class="arc-older"><summary class="arc-older-btn">' +
        '<span class="ao-open">' + esc(t(lang, 'arc_older_show').replace('{n}', String(older.length))) + '</span>' +
        '<span class="ao-close">' + esc(t(lang, 'arc_older_hide')) + '</span>' +
        '<span class="ao-caret" aria-hidden="true">▾</span></summary>' +
        '<div class="arc-list arc-older-list">' + older.map(sessHtml).join('') + '</div></details>';
    }
    var note = tr(arc.note, lang);
    var capTxt = ready ? t(lang, 'arc_cap_ready').replace('{n}', String(total)) : t(lang, 'arc_cap');
    return '<div class="card-head"><h2>🗂️ ' + esc(tr(arc.title, lang)) + '<span class="arc-tag">ARCHIVE</span><span class="arc-mkt">' + esc(mkl) + '</span></h2>' +
      '<span class="cap">' + esc(capTxt) + '</span></div>' +
      topHtml + '<div class="arc-list">' + recentHtml + '</div>' + olderHtml +
      (note ? '<p class="hint arc-note">' + esc(note) + '</p>' : '');
  }

  function renderArchive(lang) {
    var el = document.getElementById('archiveSection');
    if (!el || !board) return; /* 데이터 로드 전에는 정적 프리렌더(EN·US)를 그대로 둔다 */
    var h = archiveHtml(lang, activeTab);
    if (!h) { el.hidden = true; el.innerHTML = ''; return; }
    el.hidden = false;
    el.innerHTML = h;
  }

  /* ---------- One-click PNG share card (1080×1350, pure Canvas API, no external CDN) ---------- */
  function plLogoReady() { return PL_LOGO_OK && PL_LOGO.naturalWidth > 0; }
  function ensurePlLogo(cb) {
    if (plLogoReady() || (PL_LOGO.complete && PL_LOGO.naturalWidth > 0)) { cb(); return; }
    var done = false;
    function fin() { if (done) return; done = true; cb(); }
    try { PL_LOGO.addEventListener('load', fin); PL_LOGO.addEventListener('error', fin); } catch (e) {}
    setTimeout(fin, 1200);
  }
  function cPath(ctx, x, y, w, h, r) {
    var rr = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + rr, y);
    ctx.lineTo(x + w - rr, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
    ctx.lineTo(x + w, y + h - rr);
    ctx.quadraticCurveTo(x + w, y + h, x + w - rr, y + h);
    ctx.lineTo(x + rr, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - rr);
    ctx.lineTo(x, y + rr);
    ctx.quadraticCurveTo(x, y, x + rr, y);
    ctx.closePath();
  }
  function cBox(ctx, x, y, w, h, r, fill, stroke, lw) {
    cPath(ctx, x, y, w, h, r);
    if (fill) { ctx.fillStyle = fill; ctx.fill(); }
    if (stroke) { ctx.lineWidth = lw || 1; ctx.strokeStyle = stroke; ctx.stroke(); }
  }
  function cFit(ctx, text, weight, size, maxW, fam) {
    var s = size;
    while (s > 10) {
      ctx.font = weight + ' ' + s + 'px ' + fam;
      if (ctx.measureText(text).width <= maxW) break;
      s -= 1;
    }
    ctx.font = weight + ' ' + s + 'px ' + fam;
    return s;
  }
  function pulseColors(mk) {
    if (mk === 'kr') {
      return { up: '#E0586C', down: '#4C98E6', flat: '#5A6472',
        upSoft: 'rgba(224,88,108,.16)', upLine: 'rgba(224,88,108,.55)', upFg: '#F3A3AF',
        downSoft: 'rgba(76,152,230,.17)', downLine: 'rgba(76,152,230,.55)', downFg: '#9DC8F6',
        flatSoft: 'rgba(148,163,184,.08)', flatLine: 'rgba(148,163,184,.42)', flatFg: '#A8B3C4' };
    }
    return { up: '#1B9E73', down: '#DE5A5A', flat: '#5A6472',
      upSoft: 'rgba(27,158,115,.17)', upLine: 'rgba(27,158,115,.55)', upFg: '#79D6B4',
      downSoft: 'rgba(222,90,90,.16)', downLine: 'rgba(222,90,90,.55)', downFg: '#F4AAAA',
      flatSoft: 'rgba(148,163,184,.08)', flatLine: 'rgba(148,163,184,.42)', flatFg: '#A8B3C4' };
  }
  function drawPulseCard(mk, lang) {
    var W = 1080, H = 1350;
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    var b = board[mk];
    var sc = b.scenario || {};
    var cols = pulseColors(mk);
    var FONT = '"Pretendard","Noto Sans KR","Noto Sans CJK KR","Apple SD Gothic Neo",system-ui,sans-serif';
    var MONO = 'ui-monospace,"JetBrains Mono",Menlo,Consolas,monospace';

    /* background + frame */
    ctx.fillStyle = '#0B0E14'; ctx.fillRect(0, 0, W, H);
    var grd = ctx.createRadialGradient(W / 2, -140, 60, W / 2, -140, 820);
    grd.addColorStop(0, 'rgba(250,204,21,0.13)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = grd; ctx.fillRect(0, 0, W, H);
    cBox(ctx, 22, 22, W - 44, H - 44, 34, null, '#2A2F3A', 2.5);

    /* header — circular logo + STOCKTIER PULSE + url */
    var lx = 56, ly = 50, ls = 84;
    if (plLogoReady()) {
      ctx.save(); ctx.beginPath(); ctx.arc(lx + ls / 2, ly + ls / 2, ls / 2, 0, Math.PI * 2); ctx.closePath(); ctx.clip();
      ctx.drawImage(PL_LOGO, lx, ly, ls, ls); ctx.restore();
    } else {
      ctx.beginPath(); ctx.arc(lx + ls / 2, ly + ls / 2, ls / 2, 0, Math.PI * 2); ctx.fillStyle = '#FACC15'; ctx.fill();
      ctx.fillStyle = '#0B0C10'; ctx.fillRect(lx + 24, ly + 44, 9, 18); ctx.fillRect(lx + 37, ly + 32, 9, 30); ctx.fillRect(lx + 50, ly + 20, 9, 42);
    }
    ctx.textBaseline = 'middle'; ctx.textAlign = 'left';
    ctx.fillStyle = '#F8FAFC'; ctx.font = '900 42px ' + FONT; ctx.fillText('STOCKTIER', lx + ls + 18, ly + 30);
    var ww = ctx.measureText('STOCKTIER').width;
    var px = lx + ls + 18 + ww + 10;
    ctx.font = '900 20px ' + FONT;
    var pw = ctx.measureText('PULSE').width + 22;
    cBox(ctx, px, ly + 11, pw, 36, 8, '#FACC15');
    ctx.fillStyle = '#0B0C10'; ctx.fillText('PULSE', px + 11, ly + 30);
    ctx.fillStyle = '#94A3B8'; ctx.font = '600 21px ' + FONT; ctx.fillText('stocktierglobal.com/pulse', lx + ls + 18, ly + 68);
    var tab = tr(b.tab_label, lang);
    ctx.font = '800 20px ' + FONT;
    var tw = ctx.measureText(tab).width + 30;
    cBox(ctx, W - 56 - tw, ly + 16, tw, 44, 22, 'rgba(250,204,21,.12)', 'rgba(250,204,21,.5)', 1.5);
    ctx.fillStyle = '#FDE68A'; ctx.textAlign = 'center'; ctx.fillText(tab, W - 56 - tw / 2, ly + 39); ctx.textAlign = 'left';

    /* session date/time line */
    ctx.textBaseline = 'alphabetic';
    var dline = tr(b.date_line, lang) || '';
    var dfs = cFit(ctx, dline, '900', 34, W - 112, FONT);
    ctx.fillStyle = '#F8FAFC'; ctx.fillText(dline, 56, 170);

    /* scenario chip */
    var stxt = t(lang, 'card_scenario') + ' · ' + tr(sc.label, lang) + '  ' + (Number(sc.score || 0) > 0 ? '+' : '') + Number(sc.score || 0).toFixed(2);
    ctx.font = '800 23px ' + FONT;
    var sw = Math.min(W - 112, ctx.measureText(stxt).width + 34);
    cBox(ctx, 56, 190, sw, 44, 12, 'rgba(255,255,255,.05)', 'rgba(148,163,184,.35)', 1.5);
    ctx.fillStyle = sc.tone === 'up' ? cols.upFg : (sc.tone === 'down' ? cols.downFg : '#CBD5E1');
    ctx.fillText(stxt, 73, 218);

    /* macro strip — 보드별 항목 수에 맞춰 칸을 나눈다 (KR 2칸 · US 3칸) */
    var macros = ((board.macro && board.macro[mk]) || []).slice(0, 3);
    var mn = Math.max(1, macros.length);
    var mgap = 14, mw = (968 - mgap * (mn - 1)) / mn;
    macros.forEach(function (m, i) {
      var x = 56 + i * (mw + mgap);
      cBox(ctx, x, 250, mw, 96, 16, '#12141A', '#232734', 1.5);
      var lab = tr(m.label, lang);
      cFit(ctx, lab, '700', 20, mw - 36, FONT);
      ctx.fillStyle = '#94A3B8'; ctx.fillText(lab, x + 18, 284);
      var val = m.value || '—';
      var cp = (m.chg_pct === null || m.chg_pct === undefined) ? null : m.chg_pct;
      var cpt = cp === null ? '' : pct(cp);
      ctx.font = '900 22px ' + FONT;
      var cpw = cpt ? ctx.measureText(cpt).width : 0;
      cFit(ctx, val, '900', 30, mw - 36 - (cpw ? cpw + 8 : 0), MONO);
      ctx.fillStyle = '#F8FAFC'; ctx.fillText(val, x + 18, 328);
      if (cpt) {
        ctx.font = '800 21px ' + MONO;
        ctx.textAlign = 'right';
        ctx.fillStyle = cp > 0 ? cols.up : (cp < 0 ? cols.down : '#94A3B8');
        ctx.fillText(cpt, x + mw - 16, 327);
        ctx.textAlign = 'left';
      }
    });

    /* table header */
    var cellX0 = 190, cgap = 8, cw = (1024 - cellX0 - cgap * 2) / 3;
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#94A3B8'; ctx.font = '800 20px ' + FONT;
    ctx.fillText(t(lang, 'col_time'), 56, 384);
    var cols3 = t(lang, mk === 'kr' ? 'col_kr' : 'col_us');
    cols3.forEach(function (nm, i) {
      ctx.textAlign = 'center'; ctx.fillStyle = '#CBD5E1'; ctx.font = '800 21px ' + FONT;
      ctx.fillText(nm, cellX0 + i * (cw + cgap) + cw / 2, 384);
    });
    ctx.textAlign = 'left';
    ctx.strokeStyle = '#232734'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(56, 402); ctx.lineTo(1024, 402); ctx.stroke();

    /* slot rows */
    var Y0 = 410, RH = 88;
    (b.slots || []).slice(0, 9).forEach(function (s, ri) {
      var rowY = Y0 + ri * RH;
      var st = s.status || 'confirmed';
      var tm = (lang === 'ko') ? (mk === 'us' ? (s.time_kst || s.time) : s.time) : time12(s.time);
      ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = '#F8FAFC'; ctx.font = '900 26px ' + MONO;
      ctx.fillText(tm, 56, rowY + 33);
      /* status tag */
      var stl = statusLbl(lang, st);
      ctx.font = '900 15px ' + FONT; ctx.textBaseline = 'middle';
      var sgw = ctx.measureText(stl).width + 20;
      var sgFill = st === 'base' ? '#FACC15' : (st === 'confirmed' ? '#22C55E' : 'rgba(148,163,184,.06)');
      var sgStroke = st === 'base' ? '#F59E0B' : (st === 'confirmed' ? null : 'rgba(148,163,184,.45)');
      var sgColor = st === 'base' ? '#0B0C10' : (st === 'confirmed' ? '#FFFFFF' : '#94A3B8');
      if (st === 'forecast') ctx.setLineDash([4, 3]);
      cBox(ctx, 56, rowY + 44, sgw, 28, 6, sgFill, sgStroke, 1.5);
      ctx.setLineDash([]);
      ctx.fillStyle = sgColor; ctx.textAlign = 'center'; ctx.fillText(stl, 56 + sgw / 2, rowY + 58); ctx.textAlign = 'left';

      (s.cells || []).slice(0, 3).forEach(function (c, ci) {
        var cx = cellX0 + ci * (cw + cgap);
        var by = rowY + 4, bh = 80;
        var state = c.state || 'flat';
        var fg1, fg2, fg3;
        if (st === 'base') {
          cBox(ctx, cx, by, cw, bh, 12, 'rgba(250,204,21,.11)');
          ctx.setLineDash([6, 4]);
          cPath(ctx, cx + 1, by + 1, cw - 2, bh - 2, 12); ctx.lineWidth = 2; ctx.strokeStyle = 'rgba(250,204,21,.8)'; ctx.stroke();
          ctx.setLineDash([]);
          fg1 = '#FDE047'; fg2 = '#FEF08A'; fg3 = '#CBD5E1';
        } else if (st === 'confirmed') {
          cBox(ctx, cx, by, cw, bh, 12, state === 'up' ? cols.up : (state === 'down' ? cols.down : cols.flat));
          fg1 = '#FFFFFF'; fg2 = '#FFFFFF'; fg3 = 'rgba(255,255,255,.84)';
        } else {
          var bg = state === 'up' ? cols.upSoft : (state === 'down' ? cols.downSoft : cols.flatSoft);
          var ln = state === 'up' ? cols.upLine : (state === 'down' ? cols.downLine : cols.flatLine);
          cBox(ctx, cx, by, cw, bh, 12, bg);
          if (state === 'flat') ctx.setLineDash([4, 3]);
          cPath(ctx, cx + 1, by + 1, cw - 2, bh - 2, 12); ctx.lineWidth = 1.5; ctx.strokeStyle = ln; ctx.stroke();
          ctx.setLineDash([]);
          fg1 = state === 'up' ? cols.upFg : (state === 'down' ? cols.downFg : cols.flatFg);
          fg2 = fg1; fg3 = fg1;
        }
        var rangeTxt = (lang === 'ko') ? (c.box_range || '—') : rangeEn(c.box_range || '—');
        var valTxt = (lang === 'ko') ? (c.line2 || '—') : rangeEn(c.line2 || '—');
        var tlbl = tierLbl(lang, c.tier, state);
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        cFit(ctx, tlbl, '800', 19, cw - 14, FONT); ctx.fillStyle = fg1; ctx.fillText(tlbl, cx + cw / 2, by + 20);
        cFit(ctx, rangeTxt, '900', 25, cw - 14, MONO); ctx.fillStyle = fg2; ctx.fillText(rangeTxt, cx + cw / 2, by + 43);
        cFit(ctx, valTxt, '700', 17, cw - 16, MONO); ctx.fillStyle = fg3; ctx.fillText(valTxt, cx + cw / 2, by + 64);
        ctx.textAlign = 'left';
      });
    });

    /* footer — watermark + updated + 1-line disclaimer */
    ctx.textBaseline = 'alphabetic';
    ctx.strokeStyle = '#232734'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(56, 1226); ctx.lineTo(1024, 1226); ctx.stroke();
    ctx.fillStyle = '#FACC15'; ctx.font = '900 25px ' + FONT; ctx.fillText('stocktierglobal.com/pulse', 56, 1266);
    ctx.textAlign = 'right'; ctx.fillStyle = '#94A3B8'; ctx.font = '600 19px ' + FONT;
    var updTxt = t(lang, 'card_updated') + ' ' + ((lang === 'ko') ? (board.generated_kst || '') : (board.generated_et || ''));
    ctx.fillText(updTxt, 1024, 1264);
    ctx.textAlign = 'left';
    var disc = t(lang, 'card_disc');
    cFit(ctx, disc, '500', 18, 968, FONT); ctx.fillStyle = '#64748B'; ctx.fillText(disc, 56, 1300);
    return cv;
  }

  function savePulsePng() {
    if (!board || !board[activeTab]) return;
    var lang = document.documentElement.lang || 'en';
    if (LANGS.indexOf(lang) < 0) lang = 'en';
    var btn = document.getElementById('pulsePngBtn');
    var lab = btn ? btn.querySelector('[data-i18n]') : null;
    var old = lab ? lab.textContent : '';
    if (lab) lab.textContent = t(lang, 'png_preparing');
    if (btn) btn.disabled = true;
    function finish() { if (btn) btn.disabled = false; if (lab) lab.textContent = old || t(lang, 'png_save'); }
    ensurePlLogo(function () {
      try {
        var cv = drawPulseCard(activeTab, lang);
        var name = 'StockTierPulse_' + activeTab.toUpperCase() + '_' + (board[activeTab].session_date || board.generated_date || '') + '_' + (lang === 'ko' ? 'KO' : 'EN') + '.png';
        function deliver(href, revoke) {
          var a = document.createElement('a');
          a.href = href; a.download = name; a.style.display = 'none';
          document.body.appendChild(a); a.click();
          setTimeout(function () { try { document.body.removeChild(a); } catch (e) {} if (revoke) { try { URL.revokeObjectURL(href); } catch (e2) {} } }, 1500);
          try { if (typeof window.gtag === 'function') window.gtag('event', 'download_pulse_png', { market: activeTab, lang: lang }); } catch (eG) {}
          finish();
        }
        if (cv.toBlob) {
          cv.toBlob(function (blob) {
            if (!blob) { finish(); return; }
            deliver(URL.createObjectURL(blob), true);
          }, 'image/png');
        } else {
          deliver(cv.toDataURL('image/png'), false);
        }
      } catch (e) {
        try { console.warn('[pulse] png failed', e); } catch (_) {}
        finish();
      }
    });
  }

  function applyI18n(lang) {
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      var v = t(lang, k);
      if (v && typeof v === 'string') el.textContent = v;
    });
    document.title = t(lang, 'page_title');
  }

  function ensurePanel(k) {
    var panel = document.getElementById('tab-' + k);
    if (panel) return panel;
    var root = document.getElementById('boardRoot');
    if (!root || !board || !board[k]) return null;
    panel = document.createElement('section');
    panel.className = 'tab-panel';
    panel.id = 'tab-' + k;
    panel.setAttribute('data-board', k);
    panel.setAttribute('role', 'tabpanel');
    root.appendChild(panel);
    return panel;
  }

  function renderVisitors(lang) {
    var el = document.getElementById('pulseVisitors');
    if (!el) return;
    /* 방문자 카운터는 KO 모드에서만 표시 (EN·JA·ZH·ID 숨김) */
    if (lang !== 'ko' || !visitStats) { el.hidden = true; el.innerHTML = ''; return; }
    var tpl = t(lang, 'visitors');
    el.hidden = false;
    el.innerHTML = esc(tpl).replace('{t}', '<b>' + esc(Number(visitStats.today || 0).toLocaleString('en-US')) + '</b>')
      .replace('{n}', '<b>' + esc(Number(visitStats.total || 0).toLocaleString('en-US')) + '</b>');
  }

  function showTab(k) {
    var lang = document.documentElement.lang || 'en';
    var krAllowed = (lang === 'ko');
    activeTab = krAllowed ? ((k === 'kr') ? 'kr' : 'us') : 'us';
    var tabsEl = document.querySelector('.pulse-tabs');
    if (tabsEl) tabsEl.hidden = !krAllowed;
    ['us', 'kr'].forEach(function (x) {
      var btn = document.getElementById('tabbtn-' + x);
      var panel = document.getElementById('tab-' + x);
      var on = x === activeTab;
      if (btn) btn.setAttribute('aria-selected', on ? 'true' : 'false');
      if (panel) panel.hidden = !on;
    });
    var sm = document.getElementById('metaSession');
    if (sm && board && board[activeTab]) sm.textContent = tr(board[activeTab].session_label, lang);
    var ic = $('#idxCards');
    if (ic && board) { ic.setAttribute('data-board', activeTab); ic.innerHTML = idxCardsHtml(lang); }
    syncIdxHeight();
    renderArchive(lang);
  }

  /* 상단 지수 3칸 카드(sticky)의 실제 높이를 --idx-h 로 알려
     보드의 sticky 열 머리글(.vrow.vhead)이 그 바로 아래에 붙게 한다 */
  function syncIdxHeight() {
    var ic = document.getElementById('idxCards');
    if (!ic) return;
    var set = function () {
      var h = Math.round(ic.getBoundingClientRect().height);
      if (h > 0) document.documentElement.style.setProperty('--idx-h', h + 'px');
    };
    set();
    if (typeof requestAnimationFrame === 'function') requestAnimationFrame(set);
  }
  if (typeof window !== 'undefined') {
    window.addEventListener('resize', function () { try { syncIdxHeight(); } catch (e) {} });
    window.addEventListener('load', function () { try { syncIdxHeight(); } catch (e) {} });
  }

  function ensureKrTabButton(lang) {
    if (document.getElementById('tabbtn-kr')) return;
    var tabs = document.querySelector('.pulse-tabs');
    if (!tabs) return;
    var b = document.createElement('button');
    b.className = 'seg-btn';
    b.type = 'button';
    b.setAttribute('role', 'tab');
    b.id = 'tabbtn-kr';
    b.setAttribute('data-tab', 'kr');
    b.setAttribute('aria-selected', 'false');
    b.textContent = t(lang, 'tab_kr');
    b.addEventListener('click', function () {
      userPickedTab = true;
      activeTab = 'kr';
      try { localStorage.setItem('stg_pulse_market', 'kr'); } catch (e) {}
      renderAll();
    });
    tabs.appendChild(b);
  }

  function renderAll() {
    var lang = document.documentElement.lang || 'en';
    if (!LANGS.includes(lang)) lang = 'en';
    if (lang === 'ko') ensureKrTabButton(lang);
    document.querySelectorAll('.lang-switch button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-set-lang') === lang ? 'true' : 'false');
    });
    syncLangMore(lang);
    applyI18n(lang);
    if (!board) return;
    if (lang !== 'ko') activeTab = 'us';
    else if (!userPickedTab) activeTab = 'kr';
    ['us', 'kr'].forEach(function (k) {
      if (k === 'kr' && lang !== 'ko') {
        var pk = document.getElementById('tab-kr');
        if (pk) pk.hidden = true;
        return;
      }
      var panel = ensurePanel(k);
      if (panel && board[k]) panel.innerHTML = panelHtml(board[k], lang);
    });
    var upd = $('#updAt');
    if (upd) upd.textContent = (lang === 'ko') ? (board.generated_kst || '') : (board.generated_et || '');
    showTab(activeTab);
    renderVisitors(lang);
  }

  /* 언어 ▾ 드롭다운(JA·ZH·ID) — 현재 언어가 안에 있으면 ▾ 버튼에 코드(JA 등)를 표시하고 닫는다 */
  function syncLangMore(lang) {
    var mores = document.querySelectorAll('.lang-switch .lang-more');
    for (var i = 0; i < mores.length; i++) {
      var hit = null, bs = mores[i].querySelectorAll('[data-set-lang]');
      for (var j = 0; j < bs.length; j++) { if (bs[j].getAttribute('data-set-lang') === lang) hit = lang; }
      if (hit) {
        mores[i].classList.add('active');
        var c = mores[i].querySelector('.lm-code');
        if (c) c.textContent = hit.toUpperCase();
      } else { mores[i].classList.remove('active'); }
      mores[i].removeAttribute('open');
    }
  }
  /* 언어 ▾ 드롭다운 — 바깥 클릭·ESC 닫기 */
  document.addEventListener('click', function (e) {
    var open = document.querySelectorAll('.lang-more[open]');
    if (!open.length) return;
    if (e.target.closest && e.target.closest('.lang-more')) return;
    for (var i = 0; i < open.length; i++) open[i].removeAttribute('open');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape' && e.key !== 'Esc') return;
    var open = document.querySelectorAll('.lang-more[open]');
    for (var i = 0; i < open.length; i++) {
      open[i].removeAttribute('open');
      var s = open[i].querySelector('summary');
      if (s) { try { s.focus(); } catch (err) {} }
    }
  });

  function setLang(lang, persist) {
    if (!LANGS.includes(lang)) lang = 'en';
    document.documentElement.lang = lang;
    document.documentElement.setAttribute('data-lang', lang);
    if (persist) { try { localStorage.setItem(KEY, lang); } catch (e) {} }
    if (lang !== 'ko') activeTab = 'us';
    else if (!userPickedTab) activeTab = 'kr';
    renderAll();
  }

  function applyTheme(th) {
    var v = (th === 'light') ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', v);
    var ico = document.querySelector('#themeToggle .tt-ico');
    if (ico) ico.textContent = (v === 'dark') ? '☀️' : '🌙';
  }

  /* Korea visitor detection — timezone Asia/Seoul OR navigator.language starts with ko.
     Used only when there is no manual choice (localStorage) and no URL parameter. */
  function isKoreaVisitor() {
    try {
      var tz = (Intl.DateTimeFormat().resolvedOptions().timeZone) || '';
      if (tz === 'Asia/Seoul') return true;
    } catch (e) {}
    try {
      var nl = String((navigator.languages && navigator.languages[0]) || navigator.language || '').toLowerCase();
      if (nl.indexOf('ko') === 0) return true;
    } catch (e) {}
    return false;
  }

  function detectLang() {
    var q = '';
    try { q = String(new URLSearchParams(location.search).get('lang') || '').toLowerCase(); } catch (e) {}
    if (LANGS.includes(q)) return q;
    try {
      var s = localStorage.getItem(KEY);
      if (s && LANGS.includes(s)) return s;
    } catch (e) {}
    if (isKoreaVisitor()) return 'ko';
    return 'en';
  }

  function detectMarket(lang) {
    var q = '';
    try {
      var sp = new URLSearchParams(location.search);
      q = String(sp.get('market') || sp.get('tab') || '').toLowerCase();
    } catch (e) {}
    if (lang === 'ko' && (q === 'us' || q === 'kr')) return { market: q, manual: true };
    try {
      var m = localStorage.getItem('stg_pulse_market');
      if (lang === 'ko' && (m === 'us' || m === 'kr')) return { market: m, manual: true };
    } catch (e) {}
    return { market: (lang === 'ko') ? 'kr' : 'us', manual: false };
  }

  function boot() {
    var th = 'light';
    try { th = localStorage.getItem('stg_theme') || 'light'; } catch (e) {}
    applyTheme(th === 'light' ? 'light' : 'dark');

    var lang = detectLang();
    document.documentElement.lang = lang;
    document.documentElement.setAttribute('data-lang', lang);
    var mk = detectMarket(lang);
    activeTab = mk.market;
    userPickedTab = mk.manual;

    document.querySelectorAll('.lang-switch button').forEach(function (b) {
      b.addEventListener('click', function () { setLang(b.getAttribute('data-set-lang'), true); });
    });
    var tt = document.getElementById('themeToggle');
    if (tt) tt.addEventListener('click', function () {
      var cur = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      applyTheme(cur);
      try { localStorage.setItem('stg_theme', cur); } catch (e) {}
    });
    var pngBtn = document.getElementById('pulsePngBtn');
    if (pngBtn) pngBtn.addEventListener('click', savePulsePng);
    ['us', 'kr'].forEach(function (x) {
      var btn = document.getElementById('tabbtn-' + x);
      if (btn) btn.addEventListener('click', function () {
        userPickedTab = true;
        activeTab = x;
        try { localStorage.setItem('stg_pulse_market', x); } catch (e) {}
        renderAll();
      });
    });

    if (lang !== 'en') { document.title = t(lang, 'page_title'); }
    applyI18n(lang);
    showTab(activeTab);

    fetch('/data/pulse_latest.json', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)); })
      .then(function (j) { board = j; renderAll(); })
      .catch(function (e) { try { console.warn('[pulse] board data unavailable', e); } catch (_) {} });

    fetch('/api/stats', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        if (j && j.ok) { visitStats = { today: j.today, total: j.total }; renderVisitors(document.documentElement.lang || 'en'); }
      })
      .catch(function () {});
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
