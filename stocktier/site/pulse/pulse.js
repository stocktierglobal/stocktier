/* StockTier Market Pulse (/pulse/) — front-end: 5-language labels, EN/KO content (JA·ZH·ID label pack),
   US/KR tab switcher, stg_theme dark/light toggle. Static HTML is the EN pre-render (SEO); on load the
   board is hydrated from /data/pulse_latest.json and re-rendered for the active language. */
(function () {
  'use strict';
  var LANGS = ['en', 'ko', 'ja', 'zh', 'id'];
  var KEY = 'stg_lang';
  var board = null;
  var visitStats = null;
  var activeTab = 'us';
  var userPickedTab = false;

  /* ---------- UI labels (5 languages) ---------- */
  var I18N = {
    en: {
      back_board: 'Tier Board', nav_pulse: 'Market Pulse', nav_board: 'Tier Board', nav_etf: 'ETF Tiers',
      nav_tr: 'Track Record', nav_compare: 'Stock vs Stock', nav_more: 'More', nav_method: 'Methodology',
      nav_guides: 'Guides', nav_about: 'About', nav_contact: 'Contact', nav_charttier: '🎮 ChartTier',
      tab_us: 'US Market Board', tab_kr: 'Korea Market Board', updated: 'Updated', asof: 'Session',
      hero_score_cap: 'weighted score (−2 ~ +2)', gap_est: 'Gap estimate', drivers: 'Data drivers — score × weight',
      prev_close: 'Prev close', exp_range: 'Expected range', now: 'Now', close: 'Close',
      next_fut: 'Next session futures', hero_us: 'US Market Board — S&P 500 · Nasdaq · SOX',
      hero_kr: 'Korea Market Board — KOSPI · KOSDAQ · KOSPI 200 futures',
      cap_us: '09:00 ET pre-open futures → 09:30 open → 16:00 ET close',
      cap_kr: '06:30 pre-open base (after KRX night futures close) → hourly → 15:30 close · KST',
      track_title: '⏱ Hourly tracking — verdict & notes',
      track_cap: 'Status: Base (pre-open scenario) · Confirmed (actual) · Scheduled (pending)',
      band_note: 'Band widths scale with 20-day realized volatility',
      col_time: 'Time / status', col_note: 'Note / result',
      col_kr: ['KOSPI', 'KOSDAQ', 'Futures'], col_us: ['S&P 500', 'Nasdaq', 'VIX · ES'],
      track_foot: 'Scenario states: Upside tilt · Neutral · mixed · Downside caution. Each box shows the state together with the expected range (reference) or actual change. Reference scenario based on past statistics — not investment advice.',
      comment_title: '🧭 Market analysis',
      leaders_kr_empty: 'No consecutive net-buy candidates.',
      period_return: 'Period return', net_buying: 'net buying', last_day: 'last day', price: 'price',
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
      foot_privacy: 'Privacy', foot_terms: 'Terms', foot_disclaimer: 'Disclaimer', visitors: 'Visitors · Today {t} · Total {n}', page_title: 'Market Pulse — US & Korea Pre-Market Scenario Board (Hourly Tracking) | StockTier Global'
    },
    ko: {
      back_board: '주식 티어보드', nav_pulse: '마켓 펄스', nav_board: '주식 티어보드', nav_etf: 'ETF 티어',
      nav_tr: '성적표', nav_compare: '종목 비교', nav_more: '더보기', nav_method: '방법론',
      nav_guides: '가이드', nav_about: '소개', nav_contact: '문의', nav_charttier: '🎮 ChartTier',
      tab_us: '미국 마켓보드', tab_kr: '한국 마켓보드', updated: '최종 갱신', asof: '세션',
      hero_score_cap: '가중 점수 (−2 ~ +2)', gap_est: '갭 예상', drivers: '데이터 근거 — 점수 × 가중치',
      prev_close: '전일 종가', exp_range: '예상 범위', now: '현재', close: '종가',
      next_fut: '다음 세션 선물', hero_us: '미국 마켓보드 — S&P 500 · 나스닥 · SOX',
      hero_kr: '한국 마켓보드 — 코스피 · 코스닥 · 코스피200 선물',
      cap_us: '09:00 ET 장전 선물 → 09:30 개장 → 16:00 ET 마감',
      cap_kr: '06:30 장전 기준선(KRX 야간선물 마감 직후) → 매시 정각 → 15:30 마감 · KST',
      track_title: '⏱ 시간대별 트래킹 — 결론 & 비고',
      track_cap: '상태: 기준(장전 시나리오) · 확정(실제) · 예정(대기)',
      band_note: '예상 밴드 폭은 최근 20거래일 실제 변동폭 비례 조정',
      col_time: '시각 / 상태', col_note: '비고 / 결과',
      col_kr: ['코스피', '코스닥', '선물'], col_us: ['S&P 500', '나스닥', '선물 / VIX'],
      track_foot: '시나리오 상태: 상방 우위 · 중립·혼조 · 하방 경계. 각 박스는 방향과 함께 예상 범위(참고) 또는 실제 등락률을 보여줍니다. 과거 통계 기반 참고 시나리오이며 투자 권유가 아닙니다.',
      comment_title: '🧭 시장 분석 코멘트',
      leaders_kr_empty: '연속 순매수 조건에 맞는 종목이 없습니다.',
      period_return: '기간 수익률', net_buying: '순매수', last_day: '최근일', price: '현재가',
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
      foot_privacy: '개인정보', foot_terms: '이용약관', foot_disclaimer: '면책', visitors: '방문자 · 오늘 {t} · 누적 {n}', page_title: '마켓 펄스 — 미국·한국 장전 시나리오 보드 (시간대별 트래킹) | StockTier Global'
    },
    ja: {
      back_board: 'ティアボード', nav_pulse: 'マーケットパルス', nav_board: '株式ティア', nav_etf: 'ETFティア',
      nav_tr: '成績表', nav_compare: '銘柄比較', nav_more: 'その他', nav_method: '方法論',
      nav_guides: 'ガイド', nav_about: '紹介', nav_contact: 'お問い合わせ', nav_charttier: '🎮 ChartTier',
      tab_us: '米国マーケットボード', tab_kr: '韓国マーケットボード', updated: '最終更新', asof: 'セッション',
      hero_score_cap: '加重スコア (−2 ~ +2)', gap_est: 'ギャップ予想', drivers: 'データ根拠 — スコア × 重み',
      prev_close: '前日終値', exp_range: '予想レンジ', now: '現在', close: '終値',
      next_fut: '次セッション先物', hero_us: '米国マーケットボード — S&P 500 · Nasdaq · SOX',
      hero_kr: '韓国マーケットボード — KOSPI · KOSDAQ · KOSPI200先物',
      cap_us: '09:00 ET 寄り前先物 → 09:30 寄り付き → 16:00 ET 引け',
      cap_kr: '06:30 寄り前基準（KRX 夜間先物終了直後）→ 毎正時 → 15:30 引け · KST',
      track_title: '⏱ 時間帯トラッキング — 判定 & 備考',
      track_cap: '状態: 基準（寄り前シナリオ） · 確定（実績） · 予定（待機）',
      band_note: '予想バンド幅は直近20営業日の実現変動幅に比例して調整',
      col_time: '時刻 / 状態', col_note: '備考 / 結果',
      col_kr: ['KOSPI', 'KOSDAQ', '先物'], col_us: ['S&P 500', 'Nasdaq', '先物 / VIX'],
      track_foot: 'シナリオ状態：上振れ優勢・中立・混在・下振れ警戒。各ボックスは方向と予想レンジ（参考）または実際の騰落率を示します。過去統計に基づく参考シナリオであり、投資勧誘ではありません。',
      comment_title: '🧭 市場分析コメント',
      leaders_kr_empty: '連続純買いの候補はありません。',
      period_return: '期間リターン', net_buying: '純買い', last_day: '直近日', price: '現在値',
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
      foot_privacy: 'プライバシー', foot_terms: '利用規約', foot_disclaimer: '免責', visitors: '訪問者 · 今日 {t} · 累計 {n}', page_title: 'マーケットパルス — 米国・韓国 寄り前シナリオボード | StockTier Global'
    },
    zh: {
      back_board: '股票梯队', nav_pulse: '市场脉搏', nav_board: '股票梯队', nav_etf: 'ETF梯队',
      nav_tr: '成绩单', nav_compare: '个股对比', nav_more: '更多', nav_method: '方法论',
      nav_guides: '指南', nav_about: '关于', nav_contact: '联系', nav_charttier: '🎮 ChartTier',
      tab_us: '美国市场看板', tab_kr: '韩国市场看板', updated: '最后更新', asof: '交易日',
      hero_score_cap: '加权评分 (−2 ~ +2)', gap_est: '缺口预估', drivers: '数据依据 — 评分 × 权重',
      prev_close: '前收盘', exp_range: '预期区间', now: '当前', close: '收盘',
      next_fut: '下一交易日期货', hero_us: '美国市场看板 — S&P 500 · 纳斯达克 · SOX',
      hero_kr: '韩国市场看板 — KOSPI · KOSDAQ · KOSPI200期货',
      cap_us: '09:00 ET 盘前期货 → 09:30 开盘 → 16:00 ET 收盘',
      cap_kr: '06:30 盘前基准（KRX夜盘期货收盘后）→ 每小时 → 15:30 收盘 · KST',
      track_title: '⏱ 时段追踪 — 结论与备注',
      track_cap: '状态：基准（盘前情景） · 确认（实际） · 预计（待定）',
      band_note: '预期区间宽度按近20日实际波动幅度比例调整',
      col_time: '时间 / 状态', col_note: '备注 / 结果',
      col_kr: ['KOSPI', 'KOSDAQ', '期货'], col_us: ['S&P 500', '纳斯达克', '期货 / VIX'],
      track_foot: '情景状态：上行占优 · 中性·震荡 · 下行警惕。每个方框同时显示方向与预期区间（参考）或实际涨跌幅。基于历史统计的参考情景，不构成投资建议。',
      comment_title: '🧭 市场分析评论',
      leaders_kr_empty: '没有连续净买入候选。',
      period_return: '期间收益', net_buying: '净买入', last_day: '最近日', price: '现价',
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
      foot_privacy: '隐私', foot_terms: '条款', foot_disclaimer: '免责声明', visitors: '访客 · 今日 {t} · 累计 {n}', page_title: '市场脉搏 — 美国·韩国盘前情景看板 | StockTier Global'
    },
    id: {
      back_board: 'Papan Tier', nav_pulse: 'Market Pulse', nav_board: 'Papan Tier Saham', nav_etf: 'Tier ETF',
      nav_tr: 'Rekam Jejak', nav_compare: 'Bandingkan Saham', nav_more: 'Lainnya', nav_method: 'Metodologi',
      nav_guides: 'Panduan', nav_about: 'Tentang', nav_contact: 'Kontak', nav_charttier: '🎮 ChartTier',
      tab_us: 'Papan Pasar AS', tab_kr: 'Papan Pasar Korea', updated: 'Diperbarui', asof: 'Sesi',
      hero_score_cap: 'skor tertimbang (−2 ~ +2)', gap_est: 'Perkiraan gap', drivers: 'Dasar data — skor × bobot',
      prev_close: 'Penutupan sebelumnya', exp_range: 'Rentang perkiraan', now: 'Sekarang', close: 'Penutupan',
      next_fut: 'Futures sesi berikutnya', hero_us: 'Papan Pasar AS — S&P 500 · Nasdaq · SOX',
      hero_kr: 'Papan Pasar Korea — KOSPI · KOSDAQ · futures KOSPI 200',
      cap_us: '09:00 ET futures pra-pembukaan → 09:30 pembukaan → 16:00 ET penutupan',
      cap_kr: '06:30 basis pra-pembukaan (setelah futures malam KRX) → tiap jam → 15:30 penutupan · KST',
      track_title: '⏱ Pelacakan per jam — kesimpulan & catatan',
      track_cap: 'Status: Basis (skenario pra-pembukaan) · Terkonfirmasi (aktual) · Terjadwal (menunggu)',
      band_note: 'Lebar rentang skala dengan volatilitas terealisasi 20 hari',
      col_time: 'Waktu / status', col_note: 'Catatan / hasil',
      col_kr: ['KOSPI', 'KOSDAQ', 'Futures'], col_us: ['S&P 500', 'Nasdaq', 'Futures / VIX'],
      track_foot: 'Status skenario: Kecenderungan naik · Netral · campuran · Waspada turun. Kotak menampilkan arah bersama rentang perkiraan (referensi) atau perubahan aktual. Skenario referensi berbasis statistik historis, bukan saran investasi.',
      comment_title: '🧭 Komentar analisis pasar',
      leaders_kr_empty: 'Tidak ada kandidat beli bersih beruntun.',
      period_return: 'Imbal hasil periode', net_buying: 'beli bersih', last_day: 'hari terakhir', price: 'harga',
      le_foreign: 'Asing', le_inst: 'Institusi', le_pension: 'Pensiun',
      ev_cap: '2015–2026 · backtest 12 tahun', ev_model: 'Model', ev_limits: 'Batasan',
      disc_core: 'Papan ini menghitung skenario pasar secara transparan berdasarkan kriteria makro, futures malam, dan aliran modal yang kami tetapkan, hanya untuk referensi. Tidak ada jaminan arah indeks atau imbal hasil, dan semua keputusan investasi sepenuhnya menjadi tanggung jawab pengguna.',
      rule_main: 'Semua skenario, rentang, dan angka di halaman ini adalah referensi kuantitatif dari data pasar publik dan statistik historis. Bukan rekomendasi transaksi, target harga, atau nasihat investasi, dan hasil masa lalu tidak menjamin imbal hasil mendatang.',
      rule_warn: 'Peringatan investasi', rule_warn2: 'Pasar dapat bergerak berlawanan dengan skenario apa pun. Keputusan dan konsekuensinya adalah tanggung jawab investor.',
      rule_src: 'Sumber: Naver Finance (indeks · arus investor · program trading · FX · seri intraday) · KRX Information Data System (futures malam KOSPI 200 MDCSTAT12701 · peringkat beli bersih investor MDCSTAT02401) · Yahoo Finance (indeks AS · futures · makro · ETF sektor · saham) · CNBC (kuotasi after-hours AS). Backtest 12 tahun (2015–2026) dipakai untuk skor skenario dan pita perkiraan.',
      cta_board: '🔍 Ingin tahu peringkat tier dan level support saham pantauan Anda? → Buka Papan Tier StockTier Global ↗',
      nl_eyebrow: 'STOCKTIER DAILY', nl_title: 'Skenario pra-pembukaan di kotak masuk setiap pagi',
      nl_desc: 'Ringkasan harian gratis perubahan tier dan papan pra-pembukaan.',
      nl_btn: 'Berlangganan gratis', nl_note: 'Dikirim via Buttondown. Berhenti kapan saja.',
      foot_pulse: 'Market Pulse', foot_board: 'Papan Tier', foot_etf: 'Tier ETF', foot_tr: 'Rekam Jejak',
      foot_compare: 'Bandingkan', foot_method: 'Metodologi', foot_about: 'Tentang', foot_contact: 'Kontak',
      foot_privacy: 'Privasi', foot_terms: 'Ketentuan', foot_disclaimer: 'Penafian', visitors: 'Pengunjung · Hari ini {t} · Total {n}', page_title: 'Market Pulse — Papan Skenario Pra-Pembukaan AS & Korea | StockTier Global'
    }
  };

  var TIER_LBL = {
    en: { strong_long: 'Strong Long', long: 'Long', mild_long: 'Mild Long', neutral: 'Neutral', mild_short: 'Mild Short', short: 'Short', strong_short: 'Strong Short' },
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
  function pct(v) { return (v === null || v === undefined || isNaN(v)) ? '—' : ((v > 0 ? '+' : '') + Number(v).toFixed(2) + '%'); }
  function eokEn(v) { if (v === null || v === undefined) return '—'; var s = v > 0 ? '+' : (v < 0 ? '-' : ''); return s + 'KRW ' + (Math.abs(v) / 10).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 }) + 'bn'; }
  function eokKo(v) { if (v === null || v === undefined) return '—'; return (v > 0 ? '+' : '') + Math.round(v).toLocaleString('ko-KR') + '억'; }
  function tierLbl(lang, tier, tone) {
    var key = tier || TONE_TIER[tone || 'flat'] || 'neutral';
    return (TIER_LBL[lang] && TIER_LBL[lang][key]) || TIER_LBL.en[key] || key;
  }
  function statusLbl(lang, st) { return (STATUS_LBL[lang] && STATUS_LBL[lang][st]) || STATUS_LBL.en[st] || st; }

  /* ---------- renderers (mirror of the Python static pre-render) ---------- */
  function cellHtml(c, lang) {
    var st = c.status || 'confirmed';
    var state = c.state || 'flat';
    var line3 = c.line3 ? '<div class="vsub">' + esc(tr(c.line3, lang)) + '</div>' : '';
    return '<div class="vcell st-' + st + ' tone-' + state + '">' +
      '<div class="vbadge vb-' + state + '">' + esc(tierLbl(lang, c.tier, state)) +
      '<span class="vb-r">' + esc(c.box_range || '—') + '</span></div>' +
      '<div class="vnow">' + esc(c.line2 || '—') + '</div>' + line3 + '</div>';
  }

  function slotsHtml(b, lang) {
    var cols = t(lang, b.key === 'kr' ? 'col_kr' : 'col_us');
    var rows = ['<div class="vrow vhead"><div class="vc-time">' + esc(t(lang, 'col_time')) + '</div>' +
      '<div class="vcells"><div class="vc-idx">' + esc(cols[0]) + '</div><div class="vc-idx">' + esc(cols[1]) + '</div><div class="vc-idx">' + esc(cols[2]) + '</div></div>' +
      '<div class="vc-note">' + esc(t(lang, 'col_note')) + '</div></div>'];
    (b.slots || []).forEach(function (s) {
      var st = s.status || 'confirmed';
      rows.push('<div class="vrow tslot st-' + st + '" data-status="' + st + '">' +
        '<div class="vtime"><span class="vt">' + esc(s.time) + '</span><span class="vtag tag-' + st + '">' + esc(statusLbl(lang, st)) + '</span></div>' +
        '<div class="vcells">' + (s.cells || []).map(function (c) { return cellHtml(c, lang); }).join('') + '</div>' +
        '<div class="vnote" title="' + esc(tr(s.detail, lang)) + '">' + esc(tr(s.note, lang)) + '</div></div>');
    });
    return rows.join('');
  }

  function heroHtml(b, lang) {
    var sc = b.scenario;
    var tone = sc.tone || 'flat';
    var cards = (b.indices || []).map(function (ix) {
      var band = ix.band || {};
      var nowHtml = '';
      if (ix.now && ix.now.value !== null && ix.now.value !== undefined) {
        nowHtml = '<div class="ic-row"><span class="ic-k">' + esc(t(lang, 'now')) + '</span><span class="ic-v ' + signCls(ix.now.chg_pct) + '">' + esc(ix.now.value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })) + ' <small>' + esc(pct(ix.now.chg_pct)) + '</small></span></div>';
      } else if (ix.chg_pct !== null && ix.chg_pct !== undefined) {
        nowHtml = '<div class="ic-row"><span class="ic-k">' + esc(t(lang, 'close')) + '</span><span class="ic-v ' + signCls(ix.chg_pct) + '">' + esc(pct(ix.chg_pct)) + '</span></div>';
      }
      var extraHtml = '';
      if (ix.extra) {
        extraHtml = '<div class="ic-row"><span class="ic-k">' + esc(tr(ix.extra.label, lang)) + '</span><span class="ic-v">' + esc(tr(ix.extra.value, lang)) + '</span></div>';
      }
      var prev = (ix.prev_close === null || ix.prev_close === undefined) ? '—' : Number(ix.prev_close).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      return '<div class="idx-card"><div class="ic-top"><span class="ic-name">' + esc(tr(ix.name, lang)) + '</span>' +
        '<span class="chip tone-' + ix.state + '">' + esc(tierLbl(lang, ix.tier, ix.state)) + '</span></div>' +
        '<div class="ic-row"><span class="ic-k">' + esc(t(lang, 'prev_close')) + '</span><span class="ic-v">' + esc(prev) + '</span></div>' +
        '<div class="ic-row"><span class="ic-k">' + esc(t(lang, 'exp_range')) + '</span><span class="ic-v band">' + esc(band.txt || '—') + '</span></div>' +
        (band.pt_txt ? '<div class="ic-row"><span class="ic-k"></span><span class="ic-v pt">' + esc(band.pt_txt) + '</span></div>' : '') +
        nowHtml + extraHtml + '</div>';
    }).join('');
    var facs = (sc.factors || []).map(function (f) {
      var cl = f.ws > 0.05 ? 'pos' : (f.ws < -0.05 ? 'neg' : 'zero');
      return '<div class="frow"><div class="fname">' + esc(tr(f.name, lang)) + '</div>' +
        '<div class="fscore ' + cl + '">' + (f.ws > 0 ? '+' : '') + Number(f.ws).toFixed(1) + '</div>' +
        '<div class="fval">' + esc(tr(f.value, lang)) + '</div>' +
        (tr(f.note, lang) ? '<div class="fnote">' + esc(tr(f.note, lang)) + '</div>' : '') + '</div>';
    }).join('');
    return '<div class="hero-top"><div><div class="cap">' + esc(tr(b.session_label, lang)) + '</div>' +
      '<div class="hero-label ' + tone + '">' + esc(tierLbl(lang, sc.tier, tone)) + '</div></div>' +
      '<div class="score"><span class="score-num ' + tone + '">' + (sc.score >= 0 ? '+' : '') + Number(sc.score).toFixed(2) + '</span>' +
      '<span class="score-cap">' + esc(t(lang, 'hero_score_cap')) + '</span></div></div>' +
      '<p class="summary">' + esc(tr(sc.summary, lang)) + '</p>' +
      (sc.gap_est !== null && sc.gap_est !== undefined ? '<div class="hint">' + esc(t(lang, 'gap_est')) + ' ' + esc(pct(sc.gap_est)) + ' · ' + esc(tr(sc.intra_tag, lang)) + '</div>' : '') +
      '<div class="idx-cards">' + cards + '</div>' +
      '<div class="hint bt-note">📊 ' + esc(tr(sc.backtest_note, lang)) + '</div>' +
      '<details class="sub-factors"><summary>' + esc(t(lang, 'drivers')) + '</summary><div class="facs">' + facs + '</div></details>';
  }

  function regimeHtml(reg, lang) {
    if (!reg) return '';
    var chips = (reg.notes || []).map(function (n) {
      return '<span class="rchip" title="' + esc(tr(n.note, lang)) + '">' + esc(tr(n.name, lang)) + '</span>';
    }).join('');
    return '<div class="regime"><div class="regime-title">' + esc(tr(reg.title, lang)) + '</div><div class="r-reasons">' + chips + '</div></div>';
  }

  function leadersHtml(b, lang) {
    var ld = b.leaders || {};
    if (ld.kind === 'kr') {
      var rows = (ld.items || []).map(function (it) {
        var badges = (it.classes || []).map(function (c) {
          var nm = t(lang, c.key === 'foreign' ? 'le_foreign' : (c.key === 'inst' ? 'le_inst' : 'le_pension'));
          return '<span class="bdg warn">' + esc(nm) + ' ' + c.streak + (lang === 'ko' ? '일' : (lang === 'ja' ? '日' : (lang === 'zh' ? '天' : 'd'))) + '</span>';
        }).join('');
        var ret = it.ret_period;
        var netTxt = lang === 'ko'
          ? (t(lang, 'net_buying') + ' ' + eokKo(it.net_cum_yuk) + ' (' + t(lang, 'last_day') + ' ' + eokKo(it.net_last_yuk) + ') · ' + t(lang, 'price') + ' ' + Math.round(it.price || 0).toLocaleString('ko-KR') + '원 (' + pct(it.chg_pct) + ')')
          : (t(lang, 'net_buying') + ' ' + eokEn(it.net_cum_yuk) + ' (' + t(lang, 'last_day') + ' ' + eokEn(it.net_last_yuk) + ') · ' + t(lang, 'price') + ' ' + Math.round(it.price || 0).toLocaleString('en-US') + ' (' + pct(it.chg_pct) + ')');
        var gb = it.grade ? '<a class="gb g-' + esc(it.grade) + '" href="' + esc(it.link) + '" title="StockTier tier ' + esc(it.grade) + '">' + esc(it.grade) + '</a> ' : '';
        return '<div class="rec-row"><div class="rec-top"><div class="rec-name">' + gb + '<a href="' + esc(it.link) + '">' + esc(it.name) + '</a><span>' + esc(it.code) + '</span></div>' +
          '<div class="rec-px"><span class="' + signCls(ret) + '">' + esc(pct(ret)) + '</span></div></div>' +
          '<div class="rec-meta">' + esc(t(lang, 'period_return')) + ' ' + esc(pct(ret)) + ' · ' + esc(netTxt) + '</div>' +
          '<div class="rec-badges">' + badges + '</div></div>';
      }).join('');
      return '<div class="card-head"><h2>🏦 ' + esc(tr(ld.title, lang)) + '</h2><span class="cap">' + esc(tr(ld.cap, lang)) + '</span></div>' +
        '<div class="rec">' + (rows || '<div class="empty">' + esc(t(lang, 'leaders_kr_empty')) + '</div>') + '</div>' +
        '<div class="hint" style="margin-top:8px">' + esc(tr(ld.note, lang)) + '</div>';
    }
    var srows = (ld.sectors || []).map(function (s) {
      var le = (s.leaders || []).map(function (x) {
        var gb = x.grade ? '<a class="gb g-' + esc(x.grade) + '" href="' + esc(x.link) + '" title="StockTier tier ' + esc(x.grade) + '">' + esc(x.grade) + '</a> ' : '';
        return gb + '<a href="' + esc(x.link) + '">' + esc(x.ticker) + '</a> <span class="' + signCls(x.chg_pct) + '">' + esc(pct(x.chg_pct)) + '</span>';
      }).join(' · ');
      var sg = s.grade ? '<a class="gb g-' + esc(s.grade) + '" href="' + esc(s.link) + '" title="StockTier ETF tier ' + esc(s.grade) + '">' + esc(s.grade) + '</a> ' : '';
      return '<div class="srow"><div class="srow-top">' + sg + '<a class="setf" href="' + esc(s.link) + '">' + esc(s.etf) + '</a>' +
        '<span class="snm">' + esc(tr(s.name, lang)) + '</span>' +
        '<span class="schg ' + signCls(s.chg_pct) + '">' + esc(pct(s.chg_pct)) + '</span></div>' +
        '<div class="smeta">RS 5d <b class="' + signCls(s.rs5) + '">' + esc(pct(s.rs5)) + '</b> · RS 20d <b class="' + signCls(s.rs20) + '">' + esc(pct(s.rs20)) + '</b> · Vol ×' + (s.vol_ratio === null || s.vol_ratio === undefined ? '—' : Number(s.vol_ratio).toFixed(2)) + '</div>' +
        '<div class="slead">' + (le || '—') + '</div></div>';
    }).join('');
    return '<div class="card-head"><h2>📊 ' + esc(tr(ld.title, lang)) + '</h2><span class="cap">' + esc(tr(ld.cap, lang)) + '</span></div>' +
      '<div class="slist">' + srows + '</div>' +
      '<div class="hint" style="margin-top:8px">' + esc(tr(ld.note, lang)) + '</div>';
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
    return '<section class="card verdict-card hero-card">' +
      '<div class="card-head"><h2>' + esc(t(lang, b.key === 'kr' ? 'hero_kr' : 'hero_us')) + '</h2><span class="cap">' + esc(t(lang, b.key === 'kr' ? 'cap_kr' : 'cap_us')) + '</span></div>' +
      heroHtml(b, lang) + regimeHtml(b.regime, lang) + '</section>' +
      '<section class="card verdict-card track-card"><div class="card-head"><h2>' + esc(t(lang, 'track_title')) + '</h2>' +
      '<span class="cap">' + esc(t(lang, 'track_cap')) + '</span></div>' +
      '<p class="band-note">' + esc(t(lang, 'band_note')) + '</p>' +
      '<div class="vtbl">' + slotsHtml(b, lang) + '</div>' +
      '<p class="hint" style="margin-top:8px">' + esc(t(lang, 'track_foot')) + '</p></section>' +
      '<section class="card comment-card"><div class="card-head"><h2>' + esc(t(lang, 'comment_title')) + '</h2>' +
      '<span class="cap">' + esc(t(lang, 'updated')) + ' ' + esc(b.updated || '') + ' ' + esc(b.cycle || '') + '</span></div>' +
      '<p class="comment-body">' + esc(tr(b.comment.body, lang)) + '</p></section>' +
      '<section class="card leaders-card">' + leadersHtml(b, lang) + '</section>' +
      '<a class="cta-banner" href="https://stocktierglobal.com/" target="_blank" rel="noopener">' + esc(t(lang, 'cta_board')) + '</a>' +
      evidenceHtml(b, lang);
  }

  function macroHtml(lang) {
    return (board.macro || []).map(function (m) {
      return '<div class="m-item"><span class="m-k">' + esc(tr(m.label, lang)) + '</span>' +
        '<span class="m-v">' + esc(m.value) + '</span>' +
        '<span class="m-c ' + signCls(m.chg_pct) + '">' + esc(pct(m.chg_pct)) + '</span></div>';
    }).join('');
  }

  function applyI18n(lang) {
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      var v = t(lang, k);
      if (v) el.textContent = v;
    });
    document.title = t(lang, 'page_title');
  }

  function renderAll() {
    var lang = document.documentElement.lang || 'en';
    if (!LANGS.includes(lang)) lang = 'en';
    document.querySelectorAll('.lang-switch button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-set-lang') === lang ? 'true' : 'false');
    });
    applyI18n(lang);
    if (!board) return;
    var strip = $('#macroStrip');
    if (strip) strip.innerHTML = macroHtml(lang);
    var upd = $('#updAt');
    if (upd) upd.textContent = board.generated_kst || '';
    ['us', 'kr'].forEach(function (k) {
      var panel = document.getElementById('tab-' + k);
      if (panel && board[k]) panel.innerHTML = panelHtml(board[k], lang);
    });
    // session meta
    var meta = document.querySelector('.pulse-meta');
    if (meta && board.kr) {
      var sm = meta.querySelector('#metaSession');
      if (sm) sm.textContent = tr(board.kr.session_label, lang);
    }
    renderVisitors(lang);
    showTab(activeTab);
  }

  function renderVisitors(lang) {
    var el = document.getElementById('pulseVisitors');
    if (!el || !visitStats) return;
    var tpl = t(lang, 'visitors');
    el.hidden = false;
    el.innerHTML = esc(tpl).replace('{t}', '<b>' + esc(Number(visitStats.today || 0).toLocaleString('en-US')) + '</b>')
      .replace('{n}', '<b>' + esc(Number(visitStats.total || 0).toLocaleString('en-US')) + '</b>');
  }

  function showTab(k) {
    activeTab = (k === 'kr') ? 'kr' : 'us';
    ['us', 'kr'].forEach(function (x) {
      var btn = document.getElementById('tabbtn-' + x);
      var panel = document.getElementById('tab-' + x);
      var on = x === activeTab;
      if (btn) btn.setAttribute('aria-selected', on ? 'true' : 'false');
      if (panel) panel.hidden = !on;
    });
  }

  function setLang(lang, persist) {
    if (!LANGS.includes(lang)) lang = 'en';
    document.documentElement.lang = lang;
    document.documentElement.setAttribute('data-lang', lang);
    if (persist) { try { localStorage.setItem(KEY, lang); } catch (e) {} }
    if (!userPickedTab) activeTab = (lang === 'ko') ? 'kr' : 'us';
    renderAll();
  }

  function applyTheme(t) {
    var th = (t === 'light') ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', th);
    var ico = document.querySelector('#themeToggle .tt-ico');
    if (ico) ico.textContent = (th === 'dark') ? '☀️' : '🌙';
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
    // auto: Korean visitor → KO + KR board; everyone else → EN + US board (the site default)
    if (isKoreaVisitor()) return 'ko';
    return 'en';
  }

  function detectMarket(lang) {
    var q = '';
    try {
      var sp = new URLSearchParams(location.search);
      q = String(sp.get('market') || sp.get('tab') || '').toLowerCase();
    } catch (e) {}
    if (q === 'us' || q === 'kr') return { market: q, manual: true };
    try {
      var m = localStorage.getItem('stg_pulse_market');
      if (m === 'us' || m === 'kr') return { market: m, manual: true };
    } catch (e) {}
    return { market: (lang === 'ko') ? 'kr' : 'us', manual: false };
  }

  function boot() {
    // theme (localStorage 'stg_theme' — same key as the StockTier main board)
    var th = 'dark';
    try { th = localStorage.getItem('stg_theme') || 'dark'; } catch (e) {}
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
    ['us', 'kr'].forEach(function (x) {
      var btn = document.getElementById('tabbtn-' + x);
      if (btn) btn.addEventListener('click', function () {
        userPickedTab = true;
        try { localStorage.setItem('stg_pulse_market', x); } catch (e) {}
        showTab(x);
      });
    });

    // first paint with the resolved language (static HTML is EN)
    if (lang !== 'en') { document.title = t(lang, 'page_title'); }
    applyI18n(lang);
    showTab(activeTab);

    fetch('/data/pulse_latest.json', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)); })
      .then(function (j) { board = j; renderAll(); })
      .catch(function (e) { try { console.warn('[pulse] board data unavailable', e); } catch (_) {} });

    // visitor counter — /pulse/ footer only (shared /api/stats)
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
