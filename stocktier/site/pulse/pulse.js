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

  /* ---------- UI labels (5 languages) ---------- */
  var I18N = {
    en: {
      nav_pulse: 'Market Pulse', nav_board: 'Tier Board', nav_etf: 'ETF Tiers',
      nav_tr: 'Track Record', nav_compare: 'Stock vs Stock', nav_more: 'More', nav_method: 'Methodology',
      nav_guides: 'Guides', nav_about: 'About', nav_contact: 'Contact', nav_charttier: '🎮 ChartTier',
      tab_us: 'US Market Board', tab_kr: 'Korea Market Board', updated: 'Updated', asof: 'Session',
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
      page_title: 'Market Pulse — US Pre-Market Scenario Board (Hourly Tracking) | StockTier Global'
    },
    ko: {
      nav_pulse: '마켓 펄스', nav_board: '주식 티어보드', nav_etf: 'ETF 티어',
      nav_tr: '성적표', nav_compare: '종목 비교', nav_more: '더보기', nav_method: '방법론',
      nav_guides: '가이드', nav_about: '소개', nav_contact: '문의', nav_charttier: '🎮 ChartTier',
      tab_us: '미국 마켓보드', tab_kr: '한국 마켓보드', updated: '최종 갱신', asof: '세션',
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
      page_title: '마켓 펄스 — 한국·미국 마켓보드 (시간대별 트래킹) | StockTier Global'
    },
    ja: {
      nav_pulse: 'マーケットパルス', nav_board: '株式ティア', nav_etf: 'ETFティア',
      nav_tr: '成績表', nav_compare: '銘柄比較', nav_more: 'その他', nav_method: '方法論',
      nav_guides: 'ガイド', nav_about: '紹介', nav_contact: 'お問い合わせ', nav_charttier: '🎮 ChartTier',
      tab_us: '米国マーケットボード', tab_kr: '韓国マーケットボード', updated: '最終更新', asof: 'セッション',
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
      page_title: 'マーケットパルス — 米国マーケットボード | StockTier Global'
    },
    zh: {
      nav_pulse: '市场脉搏', nav_board: '股票梯队', nav_etf: 'ETF梯队',
      nav_tr: '成绩单', nav_compare: '个股对比', nav_more: '更多', nav_method: '方法论',
      nav_guides: '指南', nav_about: '关于', nav_contact: '联系', nav_charttier: '🎮 ChartTier',
      tab_us: '美国市场看板', tab_kr: '韩国市场看板', updated: '最后更新', asof: '交易日',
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
      page_title: '市场脉搏 — 美国市场看板 | StockTier Global'
    },
    id: {
      nav_pulse: 'Market Pulse', nav_board: 'Papan Tier Saham', nav_etf: 'Tier ETF',
      nav_tr: 'Rekam Jejak', nav_compare: 'Bandingkan Saham', nav_more: 'Lainnya', nav_method: 'Metodologi',
      nav_guides: 'Panduan', nav_about: 'Tentang', nav_contact: 'Kontak', nav_charttier: '🎮 ChartTier',
      tab_us: 'Papan Pasar AS', tab_kr: 'Papan Pasar Korea', updated: 'Diperbarui', asof: 'Sesi',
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
        return n ? '<div class="hint" style="margin-top:6px">' + esc(n) + '</div>' : '';
      }).join('');
      return krSectionHtml(ld.flow, lang) + krSectionHtml(ld.burst, lang) + notes;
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
    var dline = tr(b.date_line, lang);
    return '<section class="card verdict-card board-card">' +
      '<div class="card-head"><h2>' + esc(tr(b.title, lang)) + '</h2><span class="cap">' + esc(t(lang, b.key === 'kr' ? 'cap_kr' : 'cap_us')) + '</span></div>' +
      regimeHtml(b.regime, lang) +
      (dline ? '<div class="board-date"><span class="bd-ico" aria-hidden="true">📅</span><span>' + esc(dline) + '</span></div>' : '') +
      '<div class="vtbl">' + slotsHtml(b, lang) + '</div>' +
      '<p class="hint board-foot">' + esc(t(lang, 'track_foot')) + '</p></section>' +
      commentHtml(b, lang) +
      '<section class="card leaders-card">' + leadersHtml(b, lang) + '</section>' +
      '<a class="cta-banner" href="/" rel="noopener">' + esc(t(lang, 'cta_board')) + '</a>' +
      evidenceHtml(b, lang);
  }

  function macroHtml(lang) {
    var list = (board.macro && board.macro[activeTab]) || [];
    return list.map(function (m) {
      var cp = m.chg_pct;
      return '<div class="m-item"><span class="m-k">' + esc(tr(m.label, lang)) + '</span>' +
        '<span class="m-v">' + esc(m.value || '—') +
        (cp !== null && cp !== undefined ? '<span class="m-c ' + signCls(cp) + '">' + esc(pct(cp)) + '</span>' : '') +
        '</span></div>';
    }).join('');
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
    var strip = $('#macroStrip');
    if (strip) {
      strip.setAttribute('data-board', activeTab);
      if (board) strip.innerHTML = macroHtml(lang);
    }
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
