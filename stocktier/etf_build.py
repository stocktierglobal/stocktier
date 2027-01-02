#!/usr/bin/env python3
"""StockTier ETF 정적 사이트 빌더 — /etf/ · /etf/{market}/{ticker}/ · /etf/track-record/ (9개국 535종목).

  python3 etf_build.py            # 빌드 + 검증
입력: site/etf/data/{us,au,ca,hk,eu,in,jp,kr,tw}_latest.json · track_record.json
출력: site/etf/index.html · site/etf/{market}/{ticker}/index.html (535) · site/etf/track-record/index.html · site/etf/data/etf_pages.json
"""
from __future__ import annotations

import datetime as dt
import html as H
import json
import math
import os
import re
import sys
import urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
_SRC = os.path.join(ROOT, "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
import etf_universe as U  # noqa: E402
import langsplit  # noqa: E402
import oneliner  # noqa: E402  (심플 한줄평 — src/oneliner.py 단일 원천)

SITE = os.path.join(ROOT, "site")
ETF = os.path.join(SITE, "etf")
DATA = os.path.join(ETF, "data")
I18N_DIR = os.path.join(DATA, "i18n")
DOMAIN = "https://stocktierglobal.com"
ADSENSE = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5013525445530690" '
           'crossorigin="anonymous"></script>')
GA4 = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-6FMZCMGSNY"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-6FMZCMGSNY');
</script>"""
LANGS = ("ko", "en", "ja", "zh", "id")
COMPARE_NAV_LABELS = {"ko": "ETF 비교", "en": "ETF Compare", "ja": "ETF 比較", "zh": "ETF 对比", "id": "Bandingkan ETF"}

# Shared light/dark theme (localStorage 'stg_theme' is shared with the main site).
# Default is applied in HTML (ETF = light, main site = dark); this early script only overrides when the user picked one.
THEME_EARLY = ("<script>(function(){try{var t=localStorage.getItem('stg_theme');"
               "var d=document.documentElement.getAttribute('data-theme-default')||'light';"
               "document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}catch(e){}})();</script>")
THEME_BTN = ("<button class=\"theme-toggle\" id=\"themeToggle\" type=\"button\" data-theme-toggle "
             "aria-label=\"Switch theme\" title=\"Switch theme\"><span class=\"tt-ico\" aria-hidden=\"true\">☀️</span></button>")
# Country tab order identical to the main site's COUNTRY_ORDER (site/_src/script.js)
COUNTRY_ORDER = ["US", "AU", "CA", "HK", "EU", "ID", "IN", "JP", "KR", "TW"]

# English display names for the 60 KR-listed ETFs (English-first static pages; Korean name stays on ?lang=ko / KO)
KR_EN_NAMES = {
    "069500": "KODEX 200", "102110": "TIGER 200", "229200": "KODEX KOSDAQ 150", "148020": "RISE 200",
    "278530": "KODEX 200 TR", "232080": "TIGER KOSDAQ 150", "161510": "PLUS High Dividend Stock",
    "105190": "ACE 200", "152100": "PLUS 200", "226490": "KODEX KOSPI",
    "360750": "TIGER US S&P 500", "133690": "TIGER US NASDAQ 100", "379800": "KODEX US S&P 500",
    "379810": "KODEX US NASDAQ 100", "381180": "TIGER US Philadelphia Semiconductor NASDAQ",
    "458730": "TIGER US Dividend Dow Jones", "360200": "ACE US S&P 500", "381170": "TIGER US Tech TOP10 INDXX",
    "367380": "ACE US NASDAQ 100", "426030": "TIME US NASDAQ 100 Active",
    "486290": "TIGER US NASDAQ 100 Target Daily Covered Call", "390390": "KODEX US Semiconductor",
    "442580": "PLUS Global HBM Semiconductor", "487230": "KODEX US AI Power Core Infrastructure",
    "465580": "ACE US Big Tech TOP7 Plus", "446720": "SOL US Dividend Dow Jones",
    "396500": "TIGER Semiconductor TOP10", "091160": "KODEX Semiconductor", "395160": "KODEX AI Semiconductor TOP2 Plus",
    "487240": "KODEX AI Power Core Equipment", "395270": "HANARO Fn K-Semiconductor",
    "305720": "KODEX Secondary Battery Industry", "455850": "SOL AI Semiconductor Materials & Equipment",
    "445290": "KODEX Robot Active", "466920": "SOL Shipbuilding TOP3 Plus",
    "0117V0": "TIGER Korea AI Power Equipment TOP3 Plus", "364980": "TIGER Secondary Battery TOP10",
    "329200": "TIGER REITs Real Estate Infrastructure", "466940": "TIGER Bank High Dividend Plus TOP10",
    "459580": "KODEX CD Rate Active", "488770": "KODEX Money Market Active", "423160": "KODEX KOFR Rate Active",
    "357870": "TIGER CD Rate Investment KIS", "449170": "TIGER KOFR Rate Active",
    "273130": "KODEX Comprehensive Bond (AA- or higher) Active", "214980": "KODEX Short-term Bond PLUS",
    "114260": "KODEX Korea Treasury 3-Year (Benchmark)", "411060": "ACE KRX Gold Spot", "0072R0": "TIGER KRX Gold Spot",
    "144600": "KODEX Silver Futures (H)", "261220": "KODEX WTI Crude Oil Futures (H)", "160580": "TIGER Copper Spot",
    "122630": "KODEX Leverage", "233740": "KODEX KOSDAQ 150 Leverage", "114800": "KODEX Inverse",
    "252670": "KODEX 200 Futures Inverse 2X", "418660": "TIGER US NASDAQ 100 Leverage (Synthetic)",
    "462330": "KODEX Secondary Battery Industry Leverage", "494310": "KODEX Semiconductor Leverage",
    "488080": "TIGER Semiconductor TOP10 Leverage",
    "153130": "KODEX Short-term Bond", "449180": "KODEX US S&P 500 (H)", "251340": "KODEX KOSDAQ 150 Futures Inverse",
    "409820": "KODEX US NASDAQ 100 Leverage (Synthetic H)", "272580": "TIGER Short-term Bond Active",
    "139320": "TIGER Gold & Silver Futures (H)", "402970": "ACE US Dividend Dow Jones", "314250": "KODEX US Big Tech 10 (H)",
    "489250": "KODEX US Dividend Dow Jones", "385540": "RISE Comprehensive Bond (A- or higher) Active",
    "091180": "KODEX Automobile", "0091P0": "TIGER Korea Nuclear Power", "463250": "TIGER K-Defense & Space",
    "225040": "TIGER US S&P 500 Leverage (Synthetic H)", "469150": "ACE AI Semiconductor TOP3+", "0080G0": "KODEX Defense TOP10",
    "421320": "PLUS Aerospace", "434730": "HANARO Nuclear iSelect", "295040": "SOL 200 TR", "364970": "TIGER Bio TOP10",
    "379780": "RISE US S&P 500", "294400": "KIWOOM 200 TR", "456600": "TIME Global AI Active", "449450": "PLUS K-Defense",
    "494670": "TIGER Shipbuilding TOP10", "237350": "KODEX KOSPI 100", "476800": "KODEX Korea Real Estate REITs Infrastructure",
    "441800": "TIME Korea Plus Dividend Active", "368590": "RISE US NASDAQ 100",
    "423920": "TIGER US Philadelphia Semiconductor Leverage (Synthetic)", "278540": "KODEX MSCI Korea TR",
    "441640": "KODEX US Dividend Covered Call Active", "305540": "TIGER Secondary Battery Theme",
    "462900": "KoAct Bio Healthcare Active", "091230": "TIGER Semiconductor", "446770": "ACE Global Semiconductor TOP4 Plus",
    "471990": "KODEX AI Semiconductor Core Equipment", "469070": "RISE AI & Robot", "453850": "ACE US 30-Year Treasury Active (H)",
    "091170": "KODEX Bank",
}


def en_name(item):
    return KR_EN_NAMES.get(item["ticker"], item["name"]) if item.get("market") == "KR" else item["name"]



def esc(s):
    return H.escape(str("" if s is None else s), quote=True)


def _load(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 정적 페이지용 5개국어 문구
# ---------------------------------------------------------------------------
PY = {
    "nav_board": {"ko": "ETF 티어", "en": "ETF Tiers", "ja": "ETFティア", "zh": "ETF分级", "id": "Tier ETF"},
    "nav_tier_board": {"ko": "티어보드", "en": "Tier Board", "ja": "ティアボード", "zh": "分级看板", "id": "Papan Tier"},
    "nav_more": {"ko": "더보기", "en": "More", "ja": "その他", "zh": "更多", "id": "Lainnya"},
    "nav_charttier": {"ko": "🎮 ChartTier", "en": "🎮 ChartTier", "ja": "🎮 ChartTier", "zh": "🎮 ChartTier", "id": "🎮 ChartTier"},
    "nav_track": {"ko": "검증 기록", "en": "Track Record", "ja": "実績", "zh": "战绩", "id": "Rekam Jejak"},
    "nav_vs": {"ko": "ETF vs ETF", "en": "ETF vs ETF", "ja": "ETF vs ETF", "zh": "ETF vs ETF", "id": "ETF vs ETF"},
    "nav_calc": {"ko": "계산기·절세", "en": "Calculator · Tax", "ja": "計算機・節税", "zh": "计算器·节税", "id": "Kalkulator · Pajak"},
    "nav_method": {"ko": "산출 방법론", "en": "Methodology", "ja": "算出方法", "zh": "计算方法", "id": "Metodologi"},
    "nav_guides": {"ko": "ETF 가이드", "en": "ETF Guides", "ja": "ETFガイド", "zh": "ETF指南", "id": "Panduan ETF"},
    "nav_glossary": {"ko": "용어사전", "en": "Glossary", "ja": "用語集", "zh": "词典", "id": "Glosarium"},
    "nav_about": {"ko": "소개", "en": "About", "ja": "紹介", "zh": "关于", "id": "Tentang"},
    "nav_contact": {"ko": "문의", "en": "Contact", "ja": "お問い合わせ", "zh": "联系我们", "id": "Kontak"},
    "switch_stock": {"ko": "주식 티어", "en": "Stock tiers", "ja": "株式ティア", "zh": "股票分级", "id": "Tier saham"},
    "switch_pulse": {"ko": "📡 시황", "en": "📡 Market", "ja": "📡 市況", "zh": "📡 大盤", "id": "📡 Pasar"},
    "nav_main": {"ko": "주식 티어 ↗", "en": "Stock tiers ↗", "ja": "株式ティア ↗", "zh": "股票分级 ↗", "id": "Tier saham ↗"},
    "home_h1": {"ko": "지금 추세·수급 셋업이 강한 ETF에 S를 줍니다.", "en": "S goes to ETFs with the strongest trend & flow setup right now.", "ja": "今のトレンド・需給セットアップが強いETFにSを付けます。", "zh": "把 S 给当下趋势与量能结构最强的 ETF。", "id": "S diberikan kepada ETF dengan setup tren & arus terkuat saat ini."},
    "nav_live": {"ko": "추적중", "en": "TRACKING", "ja": "追跡中", "zh": "追踪中", "id": "Melacak"},
    "back": {"ko": "ETF 티어보드", "en": "ETF tier board", "ja": "ETFティアボード", "zh": "ETF分级看板", "id": "Papan tier ETF"},
    "asof": {"ko": "기준일 {d}", "en": "As of {d}", "ja": "基準日 {d}", "zh": "基准日 {d}", "id": "Per {d}"},
    "sec_unified": {"ko": "5대 통합 점수", "en": "Five unified scores", "ja": "5大統合スコア", "zh": "五大综合评分", "id": "Lima skor terpadu"},
    "sec_unified_note": {"ko": "TrendFlow 95% + 보조 3축 5%", "en": "TrendFlow 95% + 3 auxiliary axes 5%", "ja": "TrendFlow 95% + 補助3軸 5%", "zh": "TrendFlow 95% + 辅助3轴 5%", "id": "TrendFlow 95% + 3 sumbu tambahan 5%"},
    "sec_points": {"ko": "핵심 포인트", "en": "Key points", "ja": "主なポイント", "zh": "核心要点", "id": "Poin utama"},
    "sec_metrics": {"ko": "주요 지표", "en": "Key metrics", "ja": "主要指標", "zh": "主要指标", "id": "Metrik utama"},
    "sec_related": {"ko": "같은 자산군 상위 ETF", "en": "Top ETFs in the same asset class", "ja": "同じ資産クラスの上位ETF", "zh": "同资产类别领先ETF", "id": "ETF teratas di kelas aset sama"},
    "sec_basis": {"ko": "산출 근거", "en": "How it is calculated", "ja": "算出根拠", "zh": "计算依据", "id": "Dasar perhitungan"},
    "u_trend": {"ko": "장기 추세 위치", "en": "Long-term trend position", "ja": "長期トレンド位置", "zh": "长期趋势位置", "id": "Posisi tren jangka panjang"},
    "u_trend_sub": {"ko": "200일선 · 250일 위치 · 50>200", "en": "200D MA · 250D range · 50>200", "ja": "200日線 · 250日位置 · 50>200", "zh": "200日线 · 250日区间位置 · 50>200", "id": "MA 200 hari · rentang 250 hari · 50>200"},
    "u_flow": {"ko": "거래량·대금 흐름", "en": "Volume & turnover flow", "ja": "出来高・売買代金の流れ", "zh": "成交量·成交额流向", "id": "Arus volume & nilai transaksi"},
    "u_flow_sub": {"ko": "5/20일 거래량 · 거래대금 추세 · 당일 거래량", "en": "5d/20d volume · turnover trend · today's volume", "ja": "5/20日出来高 · 売買代金トレンド · 当日出来高", "zh": "5/20日成交量 · 成交额趋势 · 当日成交量", "id": "Volume 5/20 hari · tren nilai · volume hari ini"},
    "u_rs": {"ko": "상대강도 (지수 대비)", "en": "Relative strength (vs index)", "ja": "相対強度（指数比）", "zh": "相对强度（对比指数）", "id": "Kekuatan relatif (vs indeks)"},
    "u_rs_sub": {"ko": "지수 대비 10일 {a}%p · 20일 {b}%p", "en": "vs index 10d {a}pp · 20d {b}pp", "ja": "指数比 10日 {a}%p · 20日 {b}%p", "zh": "对比指数 10日 {a}%p · 20日 {b}%p", "id": "vs indeks 10h {a}%p · 20h {b}%p"},
    "u_rs_self": {"ko": "기준지수 본인 — 자기 비교는 산출하지 않습니다", "en": "Benchmark index itself — self-comparison not scored", "ja": "基準指数そのもの — 自己比較は算出しません", "zh": "基准指数本身 — 不计算自我比较", "id": "Indeks acuan itu sendiri — perbandingan diri tidak dihitung"},
    "u_rs_self_tag": {"ko": "기준지수", "en": "Benchmark", "ja": "基準指数", "zh": "基准指数", "id": "Benchmark"},
    "u_mom": {"ko": "모멘텀 (RSI·추세)", "en": "Momentum (RSI·trend)", "ja": "モメンタム（RSI・トレンド）", "zh": "动量（RSI·趋势）", "id": "Momentum (RSI·tren)"},
    "u_mom_sub": {"ko": "RSI(14) {rsi}", "en": "RSI(14) {rsi}", "ja": "RSI(14) {rsi}", "zh": "RSI(14) {rsi}", "id": "RSI(14) {rsi}"},
    "u_val": {"ko": "가치 (보수율·배당률)", "en": "Value (fee · dividend)", "ja": "バリュー（信託報酬・配当）", "zh": "估值（费率·股息率）", "id": "Valuasi (rasio biaya·dividen)"},
    "u_val_sub": {"ko": "보수율 {fee} · 배당률 {dy}", "en": "Expense ratio {fee} · dividend yield {dy}", "ja": "信託報酬 {fee} · 配当利回り {dy}", "zh": "费率 {fee} · 股息率 {dy}", "id": "Rasio biaya {fee} · imbal hasil {dy}"},
    "m_fee": {"ko": "보수율", "en": "Expense ratio", "ja": "信託報酬", "zh": "费率", "id": "Rasio biaya"},
    "m_div": {"ko": "배당률", "en": "Dividend yield", "ja": "配当利回り", "zh": "股息率", "id": "Imbal hasil dividen"},
    "m_aum": {"ko": "순자산", "en": "Net assets", "ja": "純資産", "zh": "净资产", "id": "Aset bersih"},
    "m_pos250": {"ko": "250일 범위 위치", "en": "250D range position", "ja": "250日レンジ内位置", "zh": "250日区间位置", "id": "Posisi rentang 250 hari"},
    "m_rsi": {"ko": "RSI(14)", "en": "RSI(14)", "ja": "RSI(14)", "zh": "RSI(14)", "id": "RSI(14)"},
    "m_atr": {"ko": "ATR(14)", "en": "ATR(14)", "ja": "ATR(14)", "zh": "ATR(14)", "id": "ATR(14)"},
    "m_volratio": {"ko": "당일 거래량 ÷ 20일 평균 (원값)", "en": "Today's volume ÷ 20D average (raw)", "ja": "当日出来高 ÷ 20日平均（実測）", "zh": "当日成交量 ÷ 20日均量（原始值）", "id": "Volume hari ini ÷ rata-rata 20 hari (mentah)"},
    "m_ma200": {"ko": "200일선", "en": "200D MA", "ja": "200日線", "zh": "200日线", "id": "MA 200 hari"},
    "m_of20": {"ko": "점수 입력은 그룹 중앙값으로 나눈 상대값", "en": "score input = raw ÷ group median", "ja": "スコア入力はグループ中央値で除算", "zh": "评分输入 = 原始值 ÷ 组中位数", "id": "input skor = mentah ÷ median grup"},
    "m_above": {"ko": "200일선 위", "en": "above 200D", "ja": "200日線上", "zh": "200日线上方", "id": "di atas 200 hari"},
    "m_below": {"ko": "200일선 아래", "en": "below 200D", "ja": "200日線下", "zh": "200日线下方", "id": "di bawah 200 hari"},
    "abv_above": {"ko": "위", "en": "above", "ja": "上", "zh": "上方", "id": "di atas"},
    "abv_below": {"ko": "아래", "en": "below", "ja": "下", "zh": "下方", "id": "di bawah"},
    "rb_title": {"ko": "참고 구간", "en": "Reference range", "ja": "参考レンジ", "zh": "参考区间", "id": "Rentang referensi"},
    "rb_kick": {"ko": "REFERENCE RANGE", "en": "REFERENCE RANGE", "ja": "REFERENCE RANGE", "zh": "REFERENCE RANGE", "id": "REFERENCE RANGE"},
    "rb_range": {"ko": "하방 이탈 — 상단 저항", "en": "Downside ref — Resistance", "ja": "下値参考 — 上値抵抗", "zh": "下行参考 — 上方阻力", "id": "Referensi bawah — Resistance"},
    "tier_word": {"ko": "TIER", "en": "TIER", "ja": "TIER", "zh": "TIER", "id": "TIER"},
    "as_of": {"ko": "기준일", "en": "As of", "ja": "基準日", "zh": "基准日", "id": "Per"},
    "prev_close": {"ko": "전일", "en": "Prev close", "ja": "前日終値", "zh": "前收盘", "id": "Penutupan sblm"},
    "card_prev": {"ko": "전일", "en": "Prev", "ja": "前日", "zh": "前日", "id": "Sblm"},
    "watch": {"ko": "관심종목", "en": "Watchlist", "ja": "ウォッチ", "zh": "自选", "id": "Daftar pantau"},
    "save_hint": {"ko": "스코어카드 PNG(1080×1350)로 저장해 공유할 수 있어요", "en": "Save the scorecard as a 1080×1350 PNG to share it", "ja": "スコアカードPNG（1080×1350）で保存して共有できます", "zh": "可保存为1080×1350记分卡PNG后分享", "id": "Simpan kartu skor PNG (1080×1350) untuk dibagikan"},
    "vol_high": {"ko": "고변동성 주의", "en": "High volatility", "ja": "高ボラティリティ注意", "zh": "高波动警戒", "id": "Volatilitas tinggi"},
    "vol_med": {"ko": "중변동성", "en": "Medium volatility", "ja": "中ボラティリティ", "zh": "中等波动", "id": "Volatilitas sedang"},
    "vol_low": {"ko": "저변동성", "en": "Low volatility", "ja": "低ボラティリティ", "zh": "低波动", "id": "Volatilitas rendah"},
    "card_disc": {"ko": "모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다.",
                  "en": "All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice.",
                  "ja": "すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。",
                  "zh": "本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。",
                  "id": "Semua skor, tier, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi."},
    "dist_label": {"ko": "오늘의 등급 분포", "en": "Today's tier distribution", "ja": "本日のティア分布", "zh": "今日分级分布", "id": "Distribusi tier hari ini"},
    "dist_note": {"ko": "자산군 내 상대 등급", "en": "asset-class relative", "ja": "資産クラス内相対評価", "zh": "资产类别内相对评级", "id": "relatif kelas aset"},
    "movers_title": {"ko": "등급 변동", "en": "Tier movers", "ja": "ティア変動", "zh": "分级变动", "id": "Pergerakan tier"},
    "movers_short": {"ko": "T-1 대비", "en": "vs T-1", "ja": "T-1比", "zh": "较T-1", "id": "vs T-1"},
    "movers_up": {"ko": "상향", "en": "up", "ja": "上昇", "zh": "上调", "id": "naik"},
    "movers_down": {"ko": "하향", "en": "down", "ja": "降格", "zh": "下调", "id": "turun"},
    "movers_empty": {"ko": "전일 대비 등급이 바뀐 ETF가 없습니다.", "en": "No tier changes versus the previous close.", "ja": "前日比でティアが変わったETFはありません。", "zh": "较前一交易日无分级变动。", "id": "Tidak ada perubahan tier dibanding penutupan sebelumnya."}, 
    "idx_grade": {"ko": "지수 추세 등급", "en": "index trend grade", "ja": "指数トレンド評価", "zh": "指数趋势分级", "id": "tier tren indeks"},
    "rb_note": {"ko": "2×ATR(14)% 기준 · 하방·상단 비대칭 가능 · 표시용", "en": "2×ATR(14)% band · downside / upside can differ · visual only", "ja": "2×ATR(14)%基準・下値と上値は異なる場合あり・表示用", "zh": "基于2×ATR(14)% · 下行与上行可不同 · 仅作参考", "id": "berbasis 2×ATR(14)% · bawah/atas bisa berbeda · visual saja"},
    "rb_exit": {"ko": "하방 이탈", "en": "Downside ref", "ja": "下値参考", "zh": "下行参考", "id": "Referensi bawah"},
    "rb_sup": {"ko": "지지 참고대", "en": "Support zone", "ja": "サポート参考帯", "zh": "支撑参考区", "id": "Zona support"},
    "rb_now": {"ko": "현재가", "en": "Now", "ja": "現在値", "zh": "现价", "id": "Harga"},
    "rb_res": {"ko": "상단 저항", "en": "Resistance", "ja": "上値抵抗", "zh": "上方阻力", "id": "Resistance"},
    "rb_base": {"ko": "기준", "en": "Base", "ja": "基準", "zh": "基准", "id": "Dasar"},
    "rb_avg": {"ko": "평균 {v}", "en": "Avg {v}", "ja": "平均 {v}", "zh": "均值 {v}", "id": "Rata-rata {v}"},
    "rb_info": {"ko": "하방 이탈·상단 저항은 종가에서 각각 ATR(14)의 2배 폭(최소 2%, 최대 12%로 제한)을 빼거나 더해 계산합니다 — 폭의 상한은 같지만 지지 참고대 하단이 하방 이탈선보다 아래면 하방 이탈 = 지지 참고대 하단 × (1 − 같은 폭)이 되어 하방·상단 폭이 비대칭으로 나타납니다 · 지지 참고대 = 20일 최저 ~ 볼린저 하단. 레인지 바는 표시용 참고선이며 검증 기록 정산에는 쓰지 않습니다.",
                "en": "Downside ref and resistance are the close minus / plus a 2×ATR(14)% width (clipped to 2–12%). The cap is the same on both sides, but when the support zone's lower bound sits below the downside line the downside ref becomes support-zone low × (1 − same width), so the downside and upside widths shown on the bar are asymmetric · support zone = 20-day low to lower Bollinger band. The range bar is a visual reference only and is not used to settle the track record.",
                "ja": "下値参考・上値抵抗は終値から ATR(14) の2倍幅（最小2%・最大12%にクリップ）を引く／足して計算します。上限は同じですが、サポート参考帯の下限が下値参考線より下にある場合、下値参考はサポート参考帯の下限 × (1 − 同じ幅) となり、下値と上値の幅が非対称になります · サポート参考帯 = 20日安値〜ボリンジャー下限。レンジバーは表示用の参考線で、実績の精算には使いません。",
                "zh": "下行参考与上方阻力分别以收盘价减去／加上 2×ATR(14)% 的幅度（限制在 2–12%）计算。上下限相同，但若支撑参考区下沿位于下行参考线下方，下行参考 = 支撑参考区下沿 × (1 − 相同幅度)，因此区间条上显示的下行与上行幅度并不对称 · 支撑参考区 = 20日最低价至布林带下轨。区间条仅为展示参考，不用于战绩结算。",
                "id": "Referensi bawah dan resistance dihitung dari penutupan dikurangi / ditambah lebar 2×ATR(14)% (dibatasi 2–12%). Batasnya sama di kedua sisi, tetapi jika batas bawah zona support berada di bawah garis referensi bawah, referensi bawah = batas bawah zona support × (1 − lebar yang sama) sehingga lebar bawah dan atas pada bilah tampak tidak simetris · zona support = terendah 20 hari hingga lower Bollinger. Bilah rentang hanya referensi visual dan tidak dipakai untuk penyelesaian rekam jejak."},
    "rb_info_sum": {"ko": "참고 구간 산식 보기", "en": "How the reference range is calculated", "ja": "参考レンジの算式を見る", "zh": "查看参考区间的计算方式", "id": "Cara menghitung rentang referensi"},
    "ext_tv": {"ko": "TradingView 차트", "en": "TradingView chart", "ja": "TradingView チャート", "zh": "TradingView 图表", "id": "Grafik TradingView"},
    "ext_yh": {"ko": "Yahoo Finance 시세", "en": "Yahoo Finance quote", "ja": "Yahoo Finance 相場", "zh": "Yahoo Finance 行情", "id": "Kutipan Yahoo Finance"},
    "ext_aria": {"ko": "외부 차트·시세 보기", "en": "Open external chart & quote", "ja": "外部チャート・相場を見る", "zh": "查看外部图表与行情", "id": "Buka grafik & kuotasi eksternal"},
    "save_png": {"ko": "스코어카드 PNG 저장", "en": "Save scorecard PNG", "ja": "スコアカードPNG保存", "zh": "保存记分卡PNG", "id": "Simpan PNG kartu skor"},
    "share_x": {"ko": "X에 공유", "en": "Share on X", "ja": "Xでシェア", "zh": "分享到X", "id": "Bagikan di X"},
    "copy_link": {"ko": "링크 복사", "en": "Copy link", "ja": "リンクをコピー", "zh": "复制链接", "id": "Salin tautan"},
    "nl_eyebrow": {"ko": "STOCKTIER DAILY", "en": "STOCKTIER DAILY", "ja": "STOCKTIER DAILY", "zh": "STOCKTIER DAILY", "id": "STOCKTIER DAILY"},
    "nl_title": {"ko": "매일 아침 ETF 티어를 메일로", "en": "ETF tiers in your inbox every morning", "ja": "毎朝、ETFティアをメールで", "zh": "每天早上把ETF分级发到邮箱", "id": "Tier ETF di email setiap pagi"},
    "nl_desc": {"ko": "S등급 상향·하향과 자산군별 상위 ETF 요약을 무료로 보내드립니다.", "en": "Free daily digest of tier upgrades, downgrades and top ETFs by asset class.", "ja": "Sティアの昇格・降格と資産クラス別トップETFを無料でお届けします。", "zh": "免费发送S级升降级与各资产类别领先ETF摘要。", "id": "Ringkasan gratis kenaikan/penurunan tier dan ETF teratas per kelas aset."},
    "nl_btn": {"ko": "무료 구독", "en": "Subscribe free", "ja": "無料購読", "zh": "免费订阅", "id": "Langganan gratis"},
    "nl_ph": {"ko": "이메일 주소", "en": "Email address", "ja": "メールアドレス", "zh": "邮箱地址", "id": "Alamat email"},
    "nl_note": {"ko": "Buttondown으로 발송하며 언제든 구독을 해지할 수 있습니다.", "en": "Delivered via Buttondown. Unsubscribe at any time.", "ja": "Buttondownで配信します。いつでも解除できます。", "zh": "通过Buttondown发送，可随时退订。", "id": "Dikirim via Buttondown. Berhenti berlangganan kapan saja."},
    "disclaimer": {"ko": "모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다. ETF 등급은 자산군 내 상대 위치이고 과거 성과가 미래 수익을 보장하지 않습니다. 레버리지·인버스 ETF는 변동성 감쇠로 장기 보유 시 손실이 커질 수 있습니다.",
                   "en": "All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice. ETF tiers are relative positions inside an asset class and past results do not guarantee future returns. Leveraged and inverse ETFs can suffer large losses from volatility decay.",
                   "ja": "すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。ETFティアは資産クラス内の相対位置であり、過去の成果は将来の利益を保証しません。レバレッジ・インバースETFは変動性減価により長期保有で損失が拡大することがあります。",
                   "zh": "本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。ETF分级是资产类别内的相对位置，过往表现不代表未来收益。杠杆及反向ETF可能因波动损耗在长期持有时扩大损失。",
                   "id": "Semua skor, tier, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi. Tier ETF adalah posisi relatif dalam kelas aset dan kinerja masa lalu tidak menjamin hasil di masa depan. ETF leverage dan inverse dapat merugi besar akibat peluruhan volatilitas."},
    "foot_data": {"ko": "데이터: Yahoo Finance 일봉 · Yahoo info (US 보수율·배당률) · Naver 통합 API (KR totalFee·dividendYieldTtm) · 7개국 보수율·순자산 보완(reviewetf.com.au·JPX·CMoney·etfbees·stockanalysis)",
                  "en": "Data: Yahoo Finance daily bars · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm) · 7-market fee & AUM supplements (reviewetf.com.au, JPX, CMoney, etfbees, stockanalysis)",
                  "ja": "データ: Yahoo Finance 日足 · Yahoo info (US netExpenseRatio・dividendYield) · Naver統合API (KR totalFee・dividendYieldTtm) · 7か国報酬率・純資産の補完（reviewetf.com.au・JPX・CMoney・etfbees・stockanalysis）",
                  "zh": "数据: Yahoo Finance 日线 · Yahoo info (US netExpenseRatio·dividendYield) · Naver 综合API (KR totalFee·dividendYieldTtm) · 七个市场费率与净资产补充（reviewetf.com.au·JPX·CMoney·etfbees·stockanalysis）",
                  "id": "Data: Yahoo Finance harian · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm) · suplemen biaya & AUM 7 pasar (reviewetf.com.au, JPX, CMoney, etfbees, stockanalysis)"},
    "basis_text": {"ko": "v8 TrendFlow 변형 A(95:5): 장기 추세 3지표(200일선 위 · 250일 고저 위치 · 50>200)와 거래량·대금 3지표(5/20일 거래량 비 · 거래대금 추세 · 당일 거래량 비)의 z점수 평균을 100·sigmoid(2.2·z̄)로 점수화하고(200일선 아래 & 250일 위치 30~60%면 −8), 보조 3축(지수 대비 상대강도 · RSI 모멘텀 · 보수율·배당률 가치)을 5% 섞습니다. 등급 경계는 자산군별 Train 분위수로 고정했고, 레버리지·인버스는 최대 B등급입니다. 거래량 3지표는 그룹 일별 중앙값으로 정규화합니다.",
                   "en": "v8 TrendFlow variant A (95:5): the mean z-score of three long-term trend features (above 200D MA · position in the 250D range · 50>200) and three volume/turnover features (5d/20d volume ratio · turnover trend · today's volume ratio) is mapped by 100·sigmoid(2.2·z̄), −8 below the 200D MA in the 30–60% zone, plus 5% auxiliary (relative strength vs index, RSI momentum, fee/dividend value). Tier cut-offs are frozen per asset class from the training period; leveraged and inverse ETFs are capped at tier B. The three volume features are normalised by the group's daily median.",
                   "ja": "v8 TrendFlow 変形A(95:5)：長期トレンド3指標（200日線上・250日高安位置・50>200）と出来高・売買代金3指標（5/20日出来高比・売買代金トレンド・当日出来高比）のzスコア平均を 100·sigmoid(2.2·z̄) で採点し（200日線下かつ250日位置30〜60%は−8）、補助3軸（指数比相対強度・RSIモメンタム・信託報酬・配当のバリュー）を5%混ぜます。ティア境界は資産クラス別の訓練分位で固定、レバレッジ・インバースは上限Bです。出来高3指標はグループの日次中央値で正規化します。",
                   "zh": "v8 TrendFlow 变体A(95:5)：三大长期趋势指标（200日线上方·250日高低位置·50>200）与三大成交量·成交额指标（5/20日量比·成交额趋势·当日量比）的z分均值经 100·sigmoid(2.2·z̄) 映射（200日线下方且250日位置30~60%扣−8），再混入5%辅助三轴（相对指数强度·RSI动量·费率与股息估值）。分级边界按资产类别训练期分位数固定，杠杆与反向ETF最高B级。三个成交量指标按组内当日中位数归一。",
                   "id": "v8 TrendFlow varian A (95:5): rata-rata z dari tiga fitur tren jangka panjang (di atas MA 200 · posisi rentang 250 hari · 50>200) dan tiga fitur volume/nilai (rasio volume 5/20 hari · tren nilai transaksi · rasio volume hari ini) dipetakan dengan 100·sigmoid(2.2·z̄), −8 saat di bawah MA 200 di zona 30–60%, ditambah 5% tambahan (kekuatan relatif, momentum RSI, valuasi biaya/dividen). Batas tier dibekukan per kelas aset dari periode latih; ETF leverage & inverse dibatasi tier B. Tiga fitur volume dinormalkan dengan median harian grup."},
    # 핵심 포인트 템플릿
    "p_tier": {"ko": "{group} {gn}종목 중 {grank}위(상위 {pct}%) · v8 TrendFlow 95:5 통합 점수 {score}점 → {grade}티어.",
               "en": "Ranks #{grank} of {gn} in {group} (top {pct}%) · v8 TrendFlow 95:5 score {score} → {grade} tier.",
               "ja": "{group} {gn}銘柄中 {grank}位（上位{pct}%）· v8 TrendFlow 95:5 スコア {score}点 → {grade}ティア。",
               "zh": "{group} {gn}只中第{grank}位（前{pct}%）· v8 TrendFlow 95:5 综合分 {score} → {grade}级。",
               "id": "Peringkat #{grank} dari {gn} di {group} (top {pct}%) · skor v8 TrendFlow 95:5 {score} → tier {grade}."},
    "p_trend": {"ko": "장기 추세: 종가가 200일선 {abv} · 250일 고저 범위의 {pos}% 위치 · 50일선이 200일선 {a50txt} → 추세 점수 {trend}.",
                "en": "Long-term trend: close {abv} the 200-day MA · {pos}% of the 250-day range · 50-day MA {a50txt} the 200-day MA → trend score {trend}.",
                "ja": "長期トレンド：終値は200日線の{abv}・250日高安レンジの{pos}%位置・50日線は200日線の{a50txt} → トレンドスコア {trend}。",
                "zh": "长期趋势：收盘价位于200日线{abv} · 250日区间{pos}%位置 · 50日线位于200日线{a50txt} → 趋势分 {trend}。",
                "id": "Tren jangka panjang: penutupan {abv} MA 200 hari · posisi {pos}% rentang 250 hari · MA 50 {a50txt} MA 200 → skor tren {trend}."},
    "p_flow": {"ko": "거래량·대금 흐름(점수용 상대값): 5/20일 거래량 비 {vr5} · 거래대금 추세 {tvt} · 당일 상대거래량 {dayvol} (각각 당일 그룹 중앙값 ÷) → 흐름 점수 {flow}.",
               "en": "Volume & turnover flow (score inputs, each divided by the group's daily median): 5d/20d volume ratio {vr5} · turnover trend {tvt} · today's relative volume {dayvol} → flow score {flow}.",
               "ja": "出来高・売買代金の流れ（スコア用相対値・当日グループ中央値で除算）：5/20日出来高比 {vr5}・売買代金トレンド {tvt}・当日の相対出来高 {dayvol} → 流れスコア {flow}。",
               "zh": "成交量·成交额流向（评分用相对值，分别除以当日组内中位数）：5/20日量比 {vr5} · 成交额趋势 {tvt} · 当日相对成交量 {dayvol} → 流向分 {flow}。",
               "id": "Arus volume & nilai (input skor, masing-masing dibagi median harian grup): rasio volume 5/20 hari {vr5} · tren nilai {tvt} · volume relatif hari ini {dayvol} → skor arus {flow}."},
    "p_rs": {"ko": "지수({bench}) 대비 10일 {ex10}%p · 20일 {ex20}%p · RSI(14) {rsi} → 상대강도 {rs} · 모멘텀 {mom}.",
             "en": "Versus {bench}: 10-day {ex10}pp · 20-day {ex20}pp · RSI(14) {rsi} → relative strength {rs} · momentum {mom}.",
             "ja": "指数({bench})比 10日 {ex10}%p・20日 {ex20}%p・RSI(14) {rsi} → 相対強度 {rs}・モメンタム {mom}。",
             "zh": "对比{bench}：10日 {ex10}%p · 20日 {ex20}%p · RSI(14) {rsi} → 相对强度 {rs} · 动量 {mom}。",
             "id": "Vs {bench}: 10 hari {ex10}%p · 20 hari {ex20}%p · RSI(14) {rsi} → kekuatan relatif {rs} · momentum {mom}."},
    "p_rs_self": {"ko": "기준지수({bench}) 본인 — 자기 자신과의 상대강도는 산출하지 않습니다(— 기준지수) · RSI(14) {rsi} → 모멘텀 {mom}.",
                  "en": "Benchmark index itself ({bench}) — relative strength vs itself is not scored (— Benchmark) · RSI(14) {rsi} → momentum {mom}.",
                  "ja": "基準指数（{bench}）そのもの — 自己比の相対強度は算出しません（— 基準指数）・RSI(14) {rsi} → モメンタム {mom}。",
                  "zh": "基准指数（{bench}）本身 — 不计算与自身的相对强度（— 基准指数）· RSI(14) {rsi} → 动量 {mom}。",
                  "id": "Indeks acuan itu sendiri ({bench}) — kekuatan relatif terhadap diri sendiri tidak dihitung (— Benchmark) · RSI(14) {rsi} → momentum {mom}."},
    "p_val": {"ko": "보수율 {fee} · 배당률 {dy} → 가치 점수 {val} (같은 자산군 내 보수율·배당률 순위).",
              "en": "Expense ratio {fee} · dividend yield {dy} → value score {val} (fee & yield rank within the asset class).",
              "ja": "信託報酬 {fee}・配当利回り {dy} → バリュースコア {val}（同資産クラス内の報酬・配当順位）。",
              "zh": "费率 {fee} · 股息率 {dy} → 估值分 {val}（同资产类别内费率与股息排名）。",
              "id": "Rasio biaya {fee} · imbal hasil {dy} → skor valuasi {val} (peringkat biaya & dividen di kelas aset)."},
    "p_range": {"ko": "참고 범위: 하방 이탈 {low} ~ 상단 저항 {high} (ATR(14) 2배 폭 {band}% 기준 · 하방·상단 비대칭 가능) · 지지 참고대 {slo}~{shi} (20일 최저~볼린저 하단).",
                "en": "Reference range: downside ref {low} — resistance {high} (2×ATR(14) width {band}% · downside and upside can differ) · support zone {slo}–{shi} (20-day low to lower Bollinger).",
                "ja": "参考レンジ：下値参考 {low}〜上値抵抗 {high}（ATR(14) 2倍幅 {band}%基準・下値と上値は異なる場合あり）・サポート参考帯 {slo}〜{shi}（20日安値〜ボリンジャー下限）。",
                "zh": "参考区间：下行参考 {low} ~ 上方阻力 {high}（基于2×ATR(14)幅度 {band}% · 下行与上行可不同）· 支撑参考区 {slo}~{shi}（20日最低至布林带下轨）。",
                "id": "Rentang referensi: referensi bawah {low} — resistance {high} (lebar 2×ATR(14) {band}% · bawah dan atas bisa berbeda) · zona support {slo}–{shi} (terendah 20 hari hingga lower Bollinger)."},
    "p_bond": {"ko": "채권형 내 상대 등급: 금리 방향과 신용 스프레드에 민감해 다른 자산군과 수익률 절대 수준이 다릅니다.",
               "en": "Asset-class relative: bond ETFs are driven by rate direction and credit spreads, so their absolute return level differs from equity ETFs.",
               "ja": "債券内の相対評価：金利方向と信用スプレッドに敏感で、他資産クラスとはリターンの絶対水準が異なります。",
               "zh": "债券内相对评级：受利率方向与信用利差影响，绝对收益水平与其他资产类别不同。",
               "id": "Peringkat relatif kelas aset: ETF obligasi dipengaruhi arah suku bunga dan spread kredit sehingga level return absolutnya berbeda dari ETF saham."},
    "p_commodity": {"ko": "원자재형: 변동성과 꼬리손실이 커서(과거 하위 10% 손실 −30~−50%) 비중 관리가 중요합니다.",
                    "en": "Commodities: high volatility and fat tails (historical bottom-10% losses of −30% to −50%) make position sizing important.",
                    "ja": "コモディティ：変動性とテールリスクが大きく（過去の下位10%損失 −30〜−50%）、配分管理が重要です。",
                    "zh": "商品型：波动性与尾部损失较大（历史后10%损失 −30~−50%），仓位管理尤为重要。",
                    "id": "Komoditas: volatilitas dan ekor risiko besar (kerugian 10% terbawah historis −30% hingga −50%) sehingga ukuran posisi penting."},
    "p_leverage": {"ko": "레버리지·인버스: 변동성 감쇠로 장기 보유 시 손실이 커질 수 있어 등급은 최대 B이며 60거래일 검증 기록으로만 검증합니다.",
                   "en": "Leveraged · inverse: volatility decay can deepen losses over time, so the tier is capped at B and the track record only uses the 60-day horizon.",
                   "ja": "レバレッジ・インバース：変動性減価で長期保有の損失が拡大し得るため、ティアは上限Bで60取引日の実績のみで検証します。",
                   "zh": "杠杆·反向：波动损耗可能在长期持有时放大损失，因此分级最高B级并仅以60交易日战绩检验。",
                   "id": "Leverage · inverse: peluruhan volatilitas dapat memperbesar kerugian, sehingga tier dibatasi B dan rekam jejak hanya memakai horizon 60 hari."},
    # 검증 기록
    "captured": {"ko": "B상한 적용", "en": "B cap applied", "ja": "B上限適用", "zh": "应用B上限", "id": "Batas B diterapkan"},
    "badge_lev": {"ko": "레버리지 · 최대 B", "en": "Leveraged · B cap", "ja": "レバレッジ · 上限B", "zh": "杠杆 · 最高B", "id": "Leverage · maks B"},
    "tr_kicker": {"ko": "TRACK RECORD", "en": "TRACK RECORD", "ja": "TRACK RECORD", "zh": "TRACK RECORD", "id": "TRACK RECORD"},
    "tr_title": {"ko": "ETF 검증 기록", "en": "ETF Track Record", "ja": "ETF実績", "zh": "ETF战绩", "id": "Rekam Jejak ETF"},
    "tr_lead": {"ko": "등급 스냅샷을 매 거래일 기록하고, 일반 ETF는 120거래일·레버리지·인버스는 60거래일 단순 보유(만료 정산)로 검증합니다. 수익률은 배당 재투자 조정 종가 기준입니다.",
                "en": "Tier snapshots are recorded every trading day and settled as a simple hold: 120 trading days for standard ETFs and 60 trading days for leveraged/inverse ETFs. Returns use dividend-reinvested adjusted closes.",
                "ja": "毎取引日にティアのスナップショットを記録し、一般ETFは120取引日・レバレッジ/インバースは60取引日の単純保有（満了精算）で検証します。リターンは配当再投資の調整終値基準です。",
                "zh": "每个交易日记录分级快照，普通ETF按120个交易日、杠杆/反向按60个交易日简单持有（到期结算）检验。收益按股息再投资调整收盘价计算。",
                "id": "Snapshot tier dicatat setiap hari bursa dan diselesaikan sebagai hold sederhana: 120 hari bursa untuk ETF biasa dan 60 hari bursa untuk leverage/inverse. Return memakai penutupan disesuaikan."},
    "tr_since": {"ko": "시드 {d}부터 · 스냅샷 {n}일", "en": "Seed from {d} · {n} snapshot days", "ja": "シード {d}から · スナップショット {n}日", "zh": "种子自 {d} · 快照 {n}日", "id": "Seed sejak {d} · {n} hari snapshot"},
    "tr_update": {"ko": "갱신 {t}", "en": "Updated {t}", "ja": "更新 {t}", "zh": "更新 {t}", "id": "Diperbarui {t}"},
    "tr_rules_title": {"ko": "트래킹 규칙", "en": "Tracking rules", "ja": "トラッキングルール", "zh": "追踪规则", "id": "Aturan pelacakan"},
    "tr_rule_1": {"ko": "기록: 매 거래일 종가 기준 전 종목 등급 스냅샷(관찰 시작가 = 해당 종가).", "en": "Record: every trading day's close, a tier snapshot for every ETF (study start = that close).", "ja": "記録：毎取引日の終値で全銘柄のティアをスナップショット（観察開始＝その終値）。", "zh": "记录：每个交易日收盘，全部ETF的分级快照（观察起点价=该收盘价）。", "id": "Catatan: setiap penutupan hari bursa, snapshot tier semua ETF (mulai observasi = penutupan itu)."},
    "tr_rule_2": {"ko": "정산: 일반 ETF는 관찰 시작 후 120거래일, 레버리지·인버스는 60거래일째 조정 종가로 단순 보유 만료 정산.", "en": "Settlement: simple hold to the adjusted close 120 trading days after the study start (60 for leveraged/inverse).", "ja": "精算：一般ETFは観察開始から120取引日後、レバレッジ・インバースは60取引日後の調整終値で単純保有として満了精算。", "zh": "结算：普通ETF为观察起点后第120个交易日、杠杆/反向为第60个交易日的调整收盘价，简单持有到期结算。", "id": "Penyelesaian: hold sederhana ke penutupan disesuaikan 120 hari bursa setelah mulai observasi (60 untuk leverage/inverse)."},
    "tr_rule_3": {"ko": "수익률 = (만기 조정 종가 ÷ 관찰 시작 조정 종가 − 1) × 100 · 승률 = 수익률 > 0 비중.", "en": "Return = (settlement adjusted close ÷ start adjusted close − 1) × 100 · win rate = share of observations with return > 0.", "ja": "リターン =（満了調整終値 ÷ 観察開始調整終値 − 1）× 100 · 勝率 = リターン > 0 の割合。", "zh": "收益 =（到期调整收盘价 ÷ 观察起点调整收盘价 − 1）× 100 · 胜率 = 收益 > 0 的占比。", "id": "Return = (penutupan disesuaikan akhir ÷ penutupan disesuaikan awal − 1) × 100 · win rate = porsi return > 0."},
    "tr_rule_4": {"ko": "레버리지·인버스는 최대 B등급 상한 · 매일 스냅샷이 겹쳐(중첩) 있어 통계적 독립성은 없습니다.", "en": "Leveraged/inverse ETFs are capped at tier B · overlapping daily snapshots are not statistically independent.", "ja": "レバレッジ・インバースは上限B · 毎日のスナップショットは重複しており統計的に独立ではありません。", "zh": "杠杆·反向最高B级 · 每日快照相互重叠，不具统计独立性。", "id": "ETF leverage/inverse dibatasi tier B · snapshot harian saling tumpang tindih, tidak independen secara statistik."},
    "tr_kpi_total": {"ko": "누적 관측", "en": "Observations", "ja": "累積観測", "zh": "累计观测", "id": "Observasi"},
    "tr_kpi_closed": {"ko": "만기 정산", "en": "Settled", "ja": "満了精算", "zh": "到期结算", "id": "Selesai"},
    "tr_kpi_open": {"ko": "진행 중", "en": "Open", "ja": "進行中", "zh": "进行中", "id": "Terbuka"},
    "tr_kpi_avg": {"ko": "만기 평균 수익률", "en": "Avg settled return", "ja": "満了平均リターン", "zh": "到期平均收益", "id": "Rata-rata return selesai"},
    "tr_kpi_win": {"ko": "만기 승률", "en": "Settled win rate", "ja": "満了勝率", "zh": "到期胜率", "id": "Win rate selesai"},
    "tr_tab_grades": {"ko": "등급별 성과", "en": "By tier", "ja": "ティア別成果", "zh": "按分级", "id": "Per tier"},
    "tr_tab_group": {"ko": "자산군별 성과", "en": "By asset class", "ja": "資産クラス別成果", "zh": "按资产类别", "id": "Per kelas aset"},
    "tr_tab_open": {"ko": "진행 중(OPEN)", "en": "Open", "ja": "進行中(OPEN)", "zh": "进行中(OPEN)", "id": "Terbuka (OPEN)"},
    "tr_tab_closed": {"ko": "만기 완료", "en": "Settled", "ja": "満了完了", "zh": "到期完成", "id": "Selesai"},
    "tr_col_grade": {"ko": "등급", "en": "Tier", "ja": "ティア", "zh": "分级", "id": "Tier"},
    "tr_col_group": {"ko": "자산군", "en": "Asset class", "ja": "資産クラス", "zh": "资产类别", "id": "Kelas aset"},
    "tr_col_market": {"ko": "시장", "en": "Market", "ja": "市場", "zh": "市场", "id": "Pasar"},
    "tr_col_n": {"ko": "관측", "en": "Obs.", "ja": "観測", "zh": "观测", "id": "Obs."},
    "tr_col_avg": {"ko": "평균 수익률", "en": "Avg return", "ja": "平均リターン", "zh": "平均收益", "id": "Rata-rata return"},
    "tr_col_win": {"ko": "승률", "en": "Win rate", "ja": "勝率", "zh": "胜率", "id": "Win rate"},
    "tr_col_tail": {"ko": "하위 10% 평균", "en": "Bottom 10% avg", "ja": "下位10%平均", "zh": "后10%均值", "id": "Rata-rata 10% bawah"},
    "tr_col_open_avg": {"ko": "진행 평가", "en": "Open avg", "ja": "進行評価", "zh": "进行中估值", "id": "Rata-rata terbuka"},
    "tr_note": {"ko": "진행 중 수익률은 최신 종가 기준 평가손익(참고)입니다. 등급표의 관측은 매일 스냅샷이 겹쳐 있어 서로 독립이 아닙니다. 레버리지·인버스는 60거래일 기준만 집계합니다.",
                "en": "Open returns are mark-to-market against the latest close (reference only). Daily snapshots overlap and are not independent. Leveraged/inverse ETFs are counted on the 60-day rule only.",
                "ja": "進行中のリターンは最新終値基準の評価損益（参考）です。ティア表の観測は毎日のスナップショットが重複しており独立ではありません。レバレッジ・インバースは60取引日基準のみ集計します。",
                "zh": "进行中收益为按最新收盘价计算的浮动盈亏（参考）。分级表观测为每日重叠快照，不独立。杠杆·反向仅按60交易日口径统计。",
                "id": "Return terbuka adalah mark-to-market terhadap penutupan terbaru (referensi). Snapshot harian saling tumpang tindih. ETF leverage/inverse dihitung hanya dengan aturan 60 hari."},
    "tr_both": {"ko": "전체 시장", "en": "All markets", "ja": "全市場", "zh": "全部市场", "id": "Semua pasar"},
    "tr_mkt_us": {"ko": "미국", "en": "US", "ja": "米国", "zh": "美国", "id": "AS"},
    "tr_mkt_kr": {"ko": "한국", "en": "KR", "ja": "韓国", "zh": "韩国", "id": "Korea"},
    "tr_banner": {"ko": "매 거래일 종가 기준 등급 스냅샷을 기록하고, 일반 ETF 120거래일·레버리지·인버스 60거래일 단순 보유로 만기 정산합니다. 결과가 좋든 나쁘든 매일 그대로 공개합니다.",
                  "en": "A tier snapshot is recorded every trading day's close and settled as a simple hold — 120 trading days for standard ETFs, 60 for leveraged/inverse. Results are published every day, good or bad.",
                  "ja": "毎取引日の終値基準でティアのスナップショットを記録し、一般ETFは120取引日・レバレッジ/インバースは60取引日の単純保有で満了精算します。結果の良し悪しにかかわらず毎日そのまま公開します。",
                  "zh": "每个交易日收盘记录分级快照，普通ETF按120个交易日、杠杆/反向按60个交易日简单持有到期结算。无论结果好坏，每天如实公布。",
                  "id": "Snapshot tier dicatat pada setiap penutupan hari bursa dan diselesaikan sebagai hold sederhana — 120 hari bursa untuk ETF biasa, 60 hari untuk leverage/inverse. Hasil dipublikasikan setiap hari, baik maupun buruk."},
    "tr_kpi_open_win": {"ko": "진행 중 승률", "en": "Open win rate", "ja": "進行中勝率", "zh": "进行中胜率", "id": "Win rate terbuka"},
    "tr_kpi_open_avg": {"ko": "진행 중 평균 수익률", "en": "Open avg return", "ja": "進行中平均リターン", "zh": "进行中平均收益", "id": "Rata-rata return terbuka"},
    "tr_chart_title": {"ko": "한눈에 보는 성적", "en": "Results at a glance", "ja": "一目でわかる実績", "zh": "战绩一览", "id": "Hasil sekilas"},
    "tr_chart_sub": {"ko": "자산군·등급·시장별 평균 수익률과 승률. 정산 완료 관측 기준이며 진행 중(평가손익)으로 전환할 수 있습니다.",
                    "en": "Average return and win rate by asset class, tier and market. Settled observations by default; toggle to mark-to-market open positions.",
                    "ja": "資産クラス・ティア・市場別の平均リターンと勝率。満了精算済みの観測が基準で、進行中（評価損益）に切り替えられます。",
                    "zh": "按资产类别、分级、市场的平均收益与胜率。默认使用到期结算观测，可切换为进行中（浮动盈亏）。",
                    "id": "Rata-rata return dan win rate per kelas aset, tier, dan pasar. Default observasi selesai; beralih ke posisi terbuka (mark-to-market)."},
    "tr_chart_group": {"ko": "자산군별", "en": "By asset class", "ja": "資産クラス別", "zh": "按资产类别", "id": "Per kelas aset"},
    "tr_chart_grade": {"ko": "등급별", "en": "By tier", "ja": "ティア別", "zh": "按分级", "id": "Per tier"},
    "tr_chart_market": {"ko": "시장별", "en": "By market", "ja": "市場別", "zh": "按市场", "id": "Per pasar"},
    "tr_mode_settled": {"ko": "만기 정산", "en": "Settled (120D / 60D)", "ja": "満了精算（120日/60日）", "zh": "到期结算（120日/60日）", "id": "Selesai (120H / 60H)"},
    "tr_mode_open": {"ko": "진행 중 평가", "en": "Open (mark-to-market)", "ja": "進行中（評価損益）", "zh": "进行中（浮动盈亏）", "id": "Terbuka (mark-to-market)"},
    "tr_details_title": {"ko": "전체 관측 기록", "en": "Every observation", "ja": "全観測記録", "zh": "全部观测记录", "id": "Semua observasi"},
    "tr_details_sub": {"ko": "위 수치의 근거가 되는 원시 스냅샷을 검색·필터·정렬해 볼 수 있습니다.",
                      "en": "Search, filter and sort the raw snapshots behind the numbers above.",
                      "ja": "上の数値の根拠となる生のスナップショットを検索・絞り込み・並べ替えできます。",
                      "zh": "可搜索、筛选并排序上方数字所依据的原始快照。",
                      "id": "Cari, filter, dan urutkan snapshot mentah di balik angka di atas."},
    "tr_reset": {"ko": "필터 초기화", "en": "Reset filters", "ja": "フィルターをリセット", "zh": "重置筛选", "id": "Atur ulang filter"},
    "tr_search_ph": {"ko": "티커·ETF 이름 검색", "en": "Search ticker or ETF name", "ja": "ティッカー・ETF名を検索", "zh": "搜索代码或ETF名称", "id": "Cari ticker atau nama ETF"},
    "tr_more": {"ko": "더 보기", "en": "Show more", "ja": "もっと見る", "zh": "查看更多", "id": "Tampilkan lebih banyak"},
    "tr_count": {"ko": "{shown} / {total}건 표시", "en": "{shown} of {total} shown", "ja": "{shown} / {total}件を表示", "zh": "显示 {shown} / {total} 条", "id": "{shown} dari {total} ditampilkan"},
    "tr_disc_title": {"ko": "해석 시 유의사항", "en": "How to read this record", "ja": "解釈上の注意", "zh": "解读须知", "id": "Cara membaca rekam jejak ini"},
    "loading_etf": {"ko": "ETF 데이터를 불러오는 중…", "en": "Loading ETF data…", "ja": "ETFデータを読み込み中…", "zh": "正在加载ETF数据…", "id": "Memuat data ETF…"},
    "tr_short": {"ko": "오늘 전 시장 지지 참고대 진입 {n}종목", "en": "Today's Support Zone entries · all markets: {n}", "ja": "本日 全市場サポートゾーン新規 {n}銘柄", "zh": "今日全市场支撑区新进 {n}只", "id": "Entri Support Zone hari ini · semua pasar: {n}"},
    "tr_short_go": {"ko": "검증 기록 보기", "en": "View Track Record", "ja": "実績を見る", "zh": "查看战绩", "id": "Lihat Rekam Jejak"},
    "tr_new_badge": {"ko": "오늘 검증 기록 신규 진입", "en": "New in today's track record", "ja": "本日の実績に新規登場", "zh": "今日战绩新进", "id": "Baru di track record hari ini"},
    # /etf/ 상단 간결한 등급 안내 (접이식 <details>)
    "grade_note_sum": {"ko": "등급 기준: 자산군 내 상대 등급 S·A·B·C", "en": "How grading works: relative inside each asset class (S·A·B·C)", "ja": "評級の基準：資産クラス内の相対評価（S・A・B・C）", "zh": "评级标准：资产类别内相对评级（S·A·B·C）", "id": "Dasar peringkat: relatif di dalam kelas aset (S·A·B·C)"},
    "grade_note_lead": {"ko": "모든 ETF는 같은 v8 TrendFlow 점수(0~100)로 채점하고, 자기 자산군 안의 고정 경계로 S·A·B·C를 매깁니다. 자산군이 다르면 등급을 직접 비교할 수 없습니다.", "en": "Every ETF gets the same 0–100 v8 TrendFlow score and is graded S·A·B·C against fixed cut-offs inside its own asset class. Grades from different asset classes are not directly comparable.", "ja": "すべてのETFを同じ v8 TrendFlow スコア（0〜100）で採点し、同じ資産クラス内の固定カットオフで S・A・B・C を付けます。資産クラスが違うと評級を直接比べられません。", "zh": "所有 ETF 采用相同的 v8 TrendFlow 分数（0~100）评分，并在各自资产类别内按固定阈值评为 S·A·B·C。不同资产类别的评级不能直接比较。", "id": "Setiap ETF dinilai dengan skor v8 TrendFlow 0–100 yang sama dan diberi peringkat S·A·B·C memakai ambang tetap di kelas asetnya sendiri. Peringkat antar kelas aset tidak bisa dibandingkan langsung."},
    "grade_note_s": {"ko": "S — 자산군 내 상위 15% 경계 이상 · 추세·수급 최상위", "en": "S — above the top-15% cut-off · strongest trend & flow in its class", "ja": "S — 上位15%カットオフ以上・資産クラス内で最強のトレンド・需給", "zh": "S — 高于前15%阈值 · 资产类别内趋势与资金流最强", "id": "S — di atas ambang 15% teratas · tren & arus terkuat di kelasnya"},
    "grade_note_a": {"ko": "A — 자산군 내 상위 35% 경계 이상", "en": "A — above the top-35% cut-off", "ja": "A — 上位35%カットオフ以上", "zh": "A — 高于前35%阈值", "id": "A — di atas ambang 35% teratas"},
    "grade_note_b": {"ko": "B — 자산군 내 상위 65% 경계 이상 (레버리지·인버스 최대 등급)", "en": "B — above the top-65% cut-off (leveraged/inverse capped at B)", "ja": "B — 上位65%カットオフ以上（レバレッジ・インバースは最大B）", "zh": "B — 高于前65%阈值（杠杆·反向最高B）", "id": "B — di atas ambang 65% teratas (leverage/inverse maksimal B)"},
    "grade_note_c": {"ko": "C — 그 미만 · 추세 약화 구간", "en": "C — below that · weakening trend", "ja": "C — それ未満・トレンド弱体化", "zh": "C — 低于该阈值 · 趋势走弱", "id": "C — di bawahnya · tren melemah"},
    "grade_note_more": {"ko": "방법론·등급 경계 자세히 보기 →", "en": "Full methodology & thresholds →", "ja": "方法論・しきい値の詳細 →", "zh": "查看方法论与阈值 →", "id": "Metodologi & ambang lengkap →"},
}


def sp(key, vars=None, tag=None):
    """5개국어 <span data-lang> 묶음."""
    out = []
    for lg in LANGS:
        v = PY[key][lg]
        if vars:
            for k, x in vars.items():
                v = v.replace("{" + k + "}", str(x))
        out.append(f'<span data-lang="{lg}">{esc(v)}</span>')
    return "".join(out)


def lbl(key, vars=None):
    """5개국어 <span data-lang> (span 내부 전용)."""
    return sp(key, vars)


# ---------------------------------------------------------------------------
# 포맷
# ---------------------------------------------------------------------------
def fmt_num(v, dec=2):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "—"
    return f"{float(v):,.{dec}f}"


def fmt_price(v, cur, dec):
    if v is None:
        return "—"
    if cur == "KRW":
        return f"{float(v):,.0f}원"
    sym = {"USD": "$", "AUD": "A$", "CAD": "C$", "HKD": "HK$", "INR": "₹", "JPY": "¥", "TWD": "NT$",
           "EUR": "€", "GBP": "£", "CHF": "CHF "}.get(cur, "$")
    d = 2 if dec is None else int(dec)
    return sym + f"{float(v):,.{d}f}"


def fmt_pct(v, dec=2):
    if v is None:
        return "—"
    n = float(v)
    return ("+" if n > 0 else "") + f"{n:.{dec}f}%"


def fmt_fee(v):
    if v is None:
        return "—"
    n = float(v)
    d = 4 if n < 0.01 else (3 if n < 0.1 else 2)
    s = f"{n:.{d}f}".rstrip("0").rstrip(".")
    return s + "%"


AUM_SYM = {"USD": "$", "AUD": "A$", "CAD": "C$", "HKD": "HK$", "INR": "₹", "JPY": "¥", "TWD": "NT$",
           "EUR": "€", "GBP": "£", "CHF": "CHF "}


def fmt_aum(v, cur):
    if v is None or not v:
        return "—"
    n = float(v)
    if cur in ("KRW", "KR"):
        if n >= 1e12:
            return f"{n / 1e12:.1f}조"
        return f"{round(n / 1e8):,.0f}억"
    sym = AUM_SYM.get(cur, "$")
    if n >= 1e12:
        return f"{sym}{n / 1e12:.2f}T"
    if n >= 1e9:
        return f"{sym}{n / 1e9:.1f}B"
    if n >= 1e6:
        return f"{sym}{n / 1e6:.0f}M"
    return f"{sym}{n:,.0f}"


# ---------------------------------------------------------------------------
# 공통 HTML 조각
# ---------------------------------------------------------------------------
def i18n_key(*parts):
    return re.sub(r"[^a-z0-9]+", "-", "-".join(str(p) for p in parts).lower()).strip("-")


def split_and_write(html_text, key):
    """EN 기본 HTML + 타 언어 JSON (/etf/data/i18n/{key}.json)으로 분리한다."""
    new_html, tr, stats = langsplit.split_html(html_text)
    langsplit.write_json(os.path.join(I18N_DIR, key + ".json"), tr)
    return new_html, stats


def head_html(title, desc, canonical, boot, og_title=None, og_desc=None, page_type="website", og_type=None, i18n=None, drawer=True):
    boot_json = json.dumps(boot, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    ogt = esc(og_title or title)
    ogd = esc(og_desc or desc)
    i18n_meta = f'\n<meta name="etf-i18n" content="/etf/data/i18n/{esc(i18n)}.json">' if i18n else ""
    drawer_css = '\n<link rel="stylesheet" href="/assets/nav-drawer.css">' if drawer else ""
    drawer_js = '\n<script src="/assets/nav-drawer.js" data-root="/" data-surface="etf" defer></script>' if drawer else ""
    return f"""<!DOCTYPE html>
<html lang="en" data-lang="en" data-theme="light" data-theme-default="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#F5F2EB">
{THEME_EARLY}
{GA4}
{ADSENSE}
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{page_type}">
<meta property="og:site_name" content="StockTier ETF">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{ogd}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{DOMAIN}/og-cover.png?v=20261230">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{ogt}">
<meta name="twitter:description" content="{ogd}">
<meta name="twitter:image" content="{DOMAIN}/og-cover.png?v=20261230">
<link rel="icon" href="/favicon.ico?v=2" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">
<link rel="stylesheet" href="/etf/assets/etf.css">{drawer_css}
<script defer src="/etf/assets/etf.js"></script>{drawer_js}
<script id="etf-boot" type="application/json">{boot_json}</script>{i18n_meta}
</head>
<body>"""


def _etf_base_dates():
    """시장별 최근 거래일 기준일 — 홈 기준일 옆 지연·휴장 배지 계산용."""
    out = {}
    for mk in U.MARKET_TABS:
        d = _load(os.path.join(DATA, f"{mk.lower()}_latest.json"), {}) or {}
        bd = (d.get("meta") or {}).get("base_date")
        if bd:
            out[mk] = bd
    return out


def boot_obj():
    return {
        "labels": {
            "group": U.GROUP_LABELS,
            "cat": U.CATEGORY_LABELS,
            "badge": {
                "bond_relative": U.BADGE_BOND,
                "commodity_risk": U.BADGE_COMMODITY,
                "leverage_risk": U.BADGE_LEVERAGE,
                "leverage_cap": PY["badge_lev"],
                "captured": PY["captured"],
            },
        },
        "tabs": U.MARKET_TABS,
        "active": U.ACTIVE_MARKETS,
        "enNames": KR_EN_NAMES,
        "marketNames": {
            "US": {"ko": "미국", "en": "United States", "ja": "米国", "zh": "美国", "id": "Amerika Serikat"},
            "AU": {"ko": "호주", "en": "Australia", "ja": "オーストラリア", "zh": "澳大利亚", "id": "Australia"},
            "CA": {"ko": "캐나다", "en": "Canada", "ja": "カナダ", "zh": "加拿大", "id": "Kanada"},
            "HK": {"ko": "홍콩", "en": "Hong Kong", "ja": "香港", "zh": "香港", "id": "Hong Kong"},
            "EU": {"ko": "유럽 (영국·스위스 포함)", "en": "Europe (incl. UK/CH)", "ja": "欧州（英国・スイス含む）", "zh": "欧洲（含英国·瑞士）", "id": "Eropa (termasuk Inggris/Swiss)"},
            "ID": {"ko": "인도네시아", "en": "Indonesia", "ja": "インドネシア", "zh": "印度尼西亚", "id": "Indonesia"},
            "IN": {"ko": "인도", "en": "India", "ja": "インド", "zh": "印度", "id": "India"},
            "JP": {"ko": "일본", "en": "Japan", "ja": "日本", "zh": "日本", "id": "Jepang"},
            "KR": {"ko": "한국", "en": "Korea", "ja": "韓国", "zh": "韩国", "id": "Korea"},
            "TW": {"ko": "대만", "en": "Taiwan", "ja": "台湾", "zh": "台湾", "id": "Taiwan"},
        },
        "baseDates": _etf_base_dates(),
    }


def header_html(active=None, spans=True):
    """ETF site header (main-site 2-row layout): brand + [주식 티어 ↗] switch pill + language switch, 1-line nav.
    상단 메뉴 v2 — 핵심 4개(📊 Tier Board · 🔁 ETF Tiers · 🏆 Track Record · ⚔️ Stock vs Stock)만 노출하고,
    🎮 ChartTier · Calculator · Methodology · ETF Guides · Glossary · About · Contact 는 작은 `More ▾` 드롭다운(<details>) + 푸터 일반 링크."""
    def nav_a(href, key, slug, cls="", ico=""):
        cur = ' aria-current="page"' if active == slug else ""
        inner = sp(key) if spans else f'<span id="nav{slug.title()}">{esc(PY[key]["ko"])}</span>'
        c = f' class="{cls}"' if cls else ""
        e_ = f'<span class="ni" aria-hidden="true">{ico}</span>' if ico else ""
        return f'<a href="{href}"{cur}{c}>{e_}{inner}</a>'
    tr_cur = ' aria-current="page"' if active == "track" else ""
    tr_badge = "".join(f'<span data-lang="{lg}">{esc(PY["nav_live"][lg])}</span>' for lg in LANGS)
    tr_live = (f'<a href="/etf/track-record/" class="tr-live"{tr_cur}><span class="ni" aria-hidden="true">🏆</span>{sp("nav_track")}'
               f'<span class="tr-live-badge" aria-hidden="true"><i></i>{tr_badge}</span></a>')
    vs_cur = ' aria-current="page"' if active == "compare" else ""
    lang_names = {"en": "English", "ko": "한국어", "ja": "日本語", "zh": "简体中文", "id": "Bahasa Indonesia"}
    lang_btns = "".join(
        f'<button type="button" data-set-lang="{lg}" aria-pressed="{"true" if lg == "en" else "false"}" aria-label="{lang_names[lg]}">{lg.upper()}</button>'
        for lg in ("en", "ko"))
    lang_more = "".join(
        f'<button type="button" data-set-lang="{lg}" aria-pressed="false" aria-label="{lang_names[lg]}"><span class="lm-abbr">{lg.upper()}</span><span class="lm-name">{lang_names[lg]}</span></button>'
        for lg in ("ja", "zh", "id"))
    lang_btns += ('<details class="lang-more"><summary class="lang-more-btn" aria-haspopup="true" aria-label="More languages" title="More languages">'
                  '<span class="lm-code" aria-hidden="true">JA</span><span class="lm-caret" aria-hidden="true">▾</span></summary>'
                  f'<div class="lang-more-menu" role="group" aria-label="More languages">{lang_more}</div></details>')
    more_items = [
        ("/etf/calculator/", "nav_calc", "calc"),
        ("/etf/methodology/", "nav_method", "method"),
        ("/etf/guides/", "nav_guides", "guides"),
        ("/etf/glossary/", "nav_glossary", "glossary"),
        ("/etf/about/", "nav_about", "about"),
        ("/etf/contact/", "nav_contact", "contact"),
    ]
    more_html = "\n          ".join(nav_a(href, key, slug) for href, key, slug in more_items)
    more_html += f'\n          {nav_a("/charttier/", "nav_charttier", "charttier")}'
    more_active = " nav-more-active" if active in ("calc", "method", "guides", "glossary", "about", "contact", "charttier") else ""
    return f"""<header class="top">
  <div class="top-row">
    <a class="brand" href="/etf/" aria-label="StockTier ETF">
      <span class="brand-mark has-logo" aria-hidden="true"><img src="/logo.png" alt="" width="34" height="34" decoding="async"></span>
      <span class="brand-text"><span class="wordmark"><span class="wm-main">STOCKTIER</span><span class="wm-global">ETF</span></span><span class="site">stocktierglobal.com/etf</span></span>
    </a>
    <a class="brand-switch pulse-link" href="/pulse/" aria-label="StockTier Market Pulse"><span>{sp('switch_pulse')}</span><span class="ar" aria-hidden="true">↗</span></a>
    <div class="lang-switch" role="group" aria-label="Language">{lang_btns}</div>{THEME_BTN}
  </div>
  <nav class="main-nav" aria-label="Site menu">
    <a href="/"><span class="ni" aria-hidden="true">📊</span>{sp('nav_tier_board')}</a>
    {nav_a('/etf/', 'nav_board', 'board', ico='🔁')}
    {tr_live}
    <a href="/etf/compare/"{vs_cur}><span class="ni" aria-hidden="true">⚔️</span>{sp('nav_vs')}</a>
    <details class="nav-more">
      <summary class="nav-more-btn{more_active}" aria-haspopup="true">{sp('nav_more')} <span class="nm-caret" aria-hidden="true">▾</span></summary>
      <div class="nav-more-menu">
          {more_html}
      </div>
    </details>
  </nav>
</header>"""

def newsletter_html():
    return f"""<section class="nl-card" aria-label="StockTier Daily newsletter">
  <div class="nl-eyebrow">{sp('nl_eyebrow')}</div>
  <h2 class="nl-title">{sp('nl_title')}</h2>
  <p class="nl-desc">{sp('nl_desc')}</p>
  <form class="nl-form" action="https://buttondown.com/api/emails/embed-subscribe/stocktierdaily" method="post" target="popupwindow">
    <input type="email" name="email" required placeholder="{esc(PY['nl_ph']['en'])}" aria-label="Email" autocomplete="email">
    <input type="hidden" value="1" name="embed">
    <button type="submit">{sp('nl_btn')}</button>
  </form>
  <p class="nl-note">{sp('nl_note')}</p>
</section>"""


def disclaimer_html():
    return f"""<div class="rules"><p>{sp('disclaimer')}</p><p style="opacity:.85">{sp('foot_data')}</p></div>"""


def footer_html():
    links = [("/etf/", "nav_board"), ("/etf/track-record/", "nav_track"), ("/etf/calculator/", "nav_calc"),
             ("/etf/methodology/", "nav_method"), ("/etf/guides/", "nav_guides"), ("/etf/glossary/", "nav_glossary"),
             ("/etf/about/", "nav_about"), ("/etf/contact/", "nav_contact")]
    parts = []
    for href, key in links:
        lbl = "".join(f'<span data-lang="{lg}">{esc(PY[key][lg])}</span>' for lg in LANGS)
        parts.append(f'<a href="{href}">{lbl}</a>')
    parts.append('<a href="/etf/privacy/"><span data-lang="ko">개인정보처리방침</span><span data-lang="en">Privacy</span><span data-lang="ja">プライバシー</span><span data-lang="zh">隐私政策</span><span data-lang="id">Privasi</span></a>')
    parts.append('<a href="/terms/"><span data-lang="ko">이용약관</span><span data-lang="en">Terms</span><span data-lang="ja">利用規約</span><span data-lang="zh">服务条款</span><span data-lang="id">Ketentuan</span></a>')
    parts.append('<a href="/disclaimer/"><span data-lang="ko">면책·주의</span><span data-lang="en">Disclaimer</span><span data-lang="ja">免責事項</span><span data-lang="zh">免责声明</span><span data-lang="id">Penafian</span></a>')
    parts.append('<a href="/"><span data-lang="ko">주식 티어 ↗</span><span data-lang="en">Stock tiers ↗</span><span data-lang="ja">株式ティア ↗</span><span data-lang="zh">股票分级 ↗</span><span data-lang="id">Tier saham ↗</span></a>')
    cmp_foot = "".join(f'<span data-lang="{lg}">{esc(COMPARE_NAV_LABELS[lg])}</span>' for lg in LANGS)
    parts.append(f'<a href="/etf/compare/">{cmp_foot} ⇄</a>')
    nav = '<span class="fn-dot" aria-hidden="true">·</span>'.join(parts)
    nav += '<span class="fn-dot" aria-hidden="true">·</span><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a>'
    return f"""<footer class="foot">
  <nav class="foot-nav" aria-label="Site links">
    {nav}
  </nav>
  <p class="disclaimer">© 2026 StockTier Global · StockTier ETF · stocktierglobal.com/etf/</p>
</footer>"""


def grade_badge(g, cls=""):
    return f'<span class="gb {cls} {esc(g)}">{esc(g)}</span>'


def badge_html(b):
    labels = {"bond_relative": U.BADGE_BOND, "commodity_risk": U.BADGE_COMMODITY, "leverage_risk": U.BADGE_LEVERAGE, "leverage_cap": PY["badge_lev"], "captured": PY["captured"]}[b]
    spans = "".join(f'<span data-lang="{lg}">{esc(labels[lg])}</span>' for lg in LANGS)
    return f'<span class="badge {b}">{spans}</span>'


def compact_badges(badges):
    """레버리지·인버스 배지는 '레버리지 · 최대 B' 1개로 통합(leverage_risk+leverage_cap+captured → leverage_cap)."""
    out = []
    for b in (badges or []):
        k = "leverage_cap" if b in ("leverage_risk", "leverage_cap", "captured") else b
        if k not in out:
            out.append(k)
    return out


def pct_close(n):
    n = float(n)
    d = 2 if abs(n) < 0.1 else 1
    return ("+" if n > 0 else "") + f"{n:.{d}f}%"


def fmt_score(v):
    r = round(float(v), 1)
    return str(int(r)) if r == int(r) else f"{r:.1f}"


def _mono_stops(stops):
    out, last = [], 0.0
    for c, p in stops:
        p = max(last, min(1.0, float(p)))
        out.append((c, p)); last = p
    return out


def range_geom(item):
    """Reference range bar domain = min(exit, support low, now) → max(resistance, support high, now) + 4% margin.
    저변동성 종목에서 지지 참고대가 하방 이탈보다 아래일 때도 파란 점·밴드가 왼쪽에, 빨간 이탈 점이 그 오른쪽에 분리되어 그려진다."""
    rg = item["range"]
    stopV, resV, nowV = float(rg["low"]), float(rg["high"]), float(rg["now"])
    supMin, supMax = float(rg["support_low"]), float(rg["support_high"])
    lo = min(stopV, supMin, nowV); hi = max(resV, supMax, nowV)
    pad = (hi - lo) * 0.04 if hi > lo else 1.0
    lo -= pad; hi += pad
    dom = hi - lo
    if abs(dom) < 1e-9:
        dom = 1.0
    def pos(x):
        v = (float(x) - lo) / dom
        return max(0.0, min(1.0, v)) if math.isfinite(v) else 0.0
    pExit, pRes = pos(stopV), pos(resV)
    return {"pLo": pos(supMin), "pHi": pos(supMax), "pNow": pos(nowV),
            "pAvg": pos((supMin + supMax) / 2.0), "pExit": pExit, "pRes": pRes,
            "exitAlign": "left" if pExit <= 0.07 else "center", "resAlign": "right" if pRes >= 0.93 else "center"}


def range_grad_stops(g, now_color="var(--rb-now)"):
    """Track gradient stops sorted by real price position: support band blue · exit red · now pin · resistance green."""
    marks = [
        ("#60A5FA", g["pLo"]), ("#60A5FA", g["pHi"]),
        ("#FF5C6C", g["pExit"]), ("#22C55E", g["pRes"]), (now_color, g["pNow"]),
    ]
    marks.sort(key=lambda x: x[1])
    stops = [(marks[0][0], 0.0)]
    for c, p in marks:
        stops.append((c, max(0.0, min(1.0, p))))
    stops.append((marks[-1][0], 1.0))
    return stops


def range_bar_html(item):
    """Reference range bar — identical component to the main site (.rangebar / rb-stage / rb-labels)."""
    rg = item["range"]; cur = item["currency"]; dec = item["decimals"]
    g = range_geom(item)
    pLo, pHi, pNow, pAvg = g["pLo"], g["pHi"], g["pNow"], g["pAvg"]
    pExit, pRes = g["pExit"], g["pRes"]
    stops = _mono_stops(range_grad_stops(g))
    grad = "linear-gradient(90deg," + ",".join(f"{c} {p * 100:.2f}%" for c, p in stops) + ")"
    single = round(float(rg["support_low"])) == round(float(rg["support_high"]))
    sup_txt = fmt_price(rg["support_low"], cur, dec) if single else f"{fmt_price(rg['support_low'], cur, dec)} ~ {fmt_price(rg['support_high'], cur, dec)}"
    sup_avg = fmt_price(rg["support_avg"], cur, dec)
    sup_sub = pct_close((float(rg["support_low"]) / float(rg["now"]) - 1) * 100) if single else sp("rb_avg", {"v": sup_avg})
    now_v = float(rg["now"])
    pct_exit = pct_close((float(rg["low"]) / now_v - 1) * 100)
    pct_res = pct_close((float(rg["high"]) / now_v - 1) * 100)
    aria = f"{PY['rb_title']['en']}: {fmt_price(rg['low'], cur, dec)} — {sup_txt} — {fmt_price(rg['now'], cur, dec)} — {fmt_price(rg['high'], cur, dec)}"
    return f"""<div class="rangebar" role="img" data-rb="1" aria-label="{esc(aria)}" style="--rb-now-x:{pNow * 100:.2f}%">
  <div class="rb-head">
    <span class="rb-title"><i class="rb-ey"></i>{sp('rb_title')}<em>{sp('rb_kick')}</em></span>
    <span class="rb-range">{sp('rb_range')}</span>
  </div>
  <div class="rb-stage">
    <div class="rb-nowcap" data-anchor="{pNow:.4f}" style="left:{pNow * 100:.2f}%"><span class="rb-nowcap-lab">{sp('rb_now')}</span><span class="rb-nowcap-px">{fmt_price(rg['now'], cur, dec)}</span></div>
    <div class="rb-glow" style="background:{grad}"></div>
    <div class="rb-track" style="background:{grad}"></div>
    <div class="rb-band" style="left:{pLo * 100:.2f}%;width:{max(0.0, (pHi - pLo) * 100):.2f}%"></div>
    <span class="rb-pt rb-exit" style="left:{pExit * 100:.2f}%"></span>
    <span class="rb-pt rb-sup" style="left:{pAvg * 100:.2f}%"></span>
    <span class="rb-pt rb-res" style="left:{pRes * 100:.2f}%"></span>
    <span class="rb-pt rb-now" style="left:{pNow * 100:.2f}%"><span class="rb-halo"></span><span class="rb-core"></span></span>
  </div>
  <div class="rb-labels">
    <div class="rb-lab rb-exit" data-role="exit" data-anchor="{pExit:.4f}" data-align="{g['exitAlign']}">
      <span class="rb-chip"><i></i>{sp('rb_exit')}</span>
      <span class="rb-price">{fmt_price(rg['low'], cur, dec)}</span>
      <span class="rb-sub rb-neg">{pct_exit}</span>
    </div>
    <div class="rb-lab rb-sup" data-role="sup" data-anchor="{pAvg:.4f}" data-align="center">
      <span class="rb-chip"><i></i>{sp('rb_sup')}</span>
      <span class="rb-price{' rb-sm' if not single else ''}">{esc(sup_txt)}</span>
      <span class="rb-sub">{sup_sub}</span>
    </div>
    <div class="rb-lab rb-res" data-role="res" data-anchor="{pRes:.4f}" data-align="{g['resAlign']}">
      <span class="rb-chip"><i></i>{sp('rb_res')}</span>
      <span class="rb-price">{fmt_price(rg['high'], cur, dec)}</span>
      <span class="rb-sub {'rb-pos' if float(rg['high']) >= now_v else 'rb-neg'}">{pct_res}</span>
    </div>
  </div>
</div>"""


# ---------------------------------------------------------------------------
# P0-1 초기 HTML 프리렌더 (JS 실행 전 크롤러에도 내용이 보이는 정적 요약)
# ---------------------------------------------------------------------------
ETF_MARKET_EN = {"US": "United States", "AU": "Australia", "CA": "Canada", "HK": "Hong Kong", "EU": "Europe (incl. UK/CH)",
                 "IN": "India", "JP": "Japan", "KR": "Korea", "TW": "Taiwan"}


def _us_date(iso):
    mm = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{mm[int(m) - 1]} {int(d)}, {y}"
    except Exception:  # noqa: BLE001
        return str(iso or "")


def etf_home_prerender(markets):
    order = ["US", "KR", "AU", "CA", "HK", "EU", "IN", "JP", "TW"]
    order = [k for k in order if k in markets]
    # 실제로 오늘 점수가 매겨진 ETF 수 — 유니버스 기준 수와 다를 수 있으므로 문구는 실제 수로 쓰고 차이를 그대로 밝힌다.
    total = sum(len(markets[k]["stocks"]) for k in order)
    expected = U.total_expected() if hasattr(U, "total_expected") else total
    dates = " · ".join(f"{k} {_us_date(markets[k]['meta'].get('base_date'))}" for k in order)
    out = ['<section class="prerender" id="etfPrerender" aria-label="StockTier ETF daily tier summary">',
           '<p class="pr-kicker">STOCKTIER ETF · DAILY TIER SUMMARY</p>',
           f'<h2>StockTier ETF today — {total} ETFs scored across {len(order)} markets</h2>']
    if total != expected:
        out.append(f'<p class="pr-asof">Universe: {expected} ETFs across nine markets · {total} scored in this session ({expected - total} temporarily unavailable).</p>')
    out.append(f'<p class="pr-asof">Latest regular-session close: {esc(dates)} · Close dates are each market&rsquo;s local exchange date; US update timestamps are shown in ET.</p>')
    out.append('<p>Every ETF is scored 0–100 daily with the same v8 TrendFlow (var. A 95:5) engine inside its own asset class, then graded S · A · B · C by fixed absolute score cut-offs per asset class. '
               'Leveraged and inverse ETFs are capped at grade B. Reference range lines (downside ref · support zone · resistance) are ATR-based, not symmetric.</p>')
    out.append('<table class="pr-table"><thead><tr><th>Market</th><th>Close date</th><th>ETFs</th><th>S</th><th>A</th><th>B</th><th>C</th><th>Top S-tier ETFs</th></tr></thead><tbody>')
    breadth = []
    for mk in order:
        d = markets[mk]
        ss = d["stocks"]
        cnt = {g: sum(1 for x in ss if x.get("grade") == g) for g in ("S", "A", "B", "C")}
        n = len(ss) or 1
        if cnt["S"] == 0 or cnt["C"] / n >= 0.7:
            breadth.append(f'{ETF_MARKET_EN.get(mk, mk)} ({cnt["S"]} S-tier · {cnt["C"]} of {len(ss)} in C, {cnt["C"] / n * 100:.0f}%)')
        top = sorted([x for x in ss if x.get("grade") == "S"], key=lambda x: -(float(x.get("score") or 0)))[:4]
        links = ", ".join(f'<a href="/etf/{mk.lower()}/{esc(x["ticker"])}/">{esc(x["ticker"])}</a>' for x in top) or "—"
        out.append(f'<tr><td>{esc(ETF_MARKET_EN.get(mk, mk))}</td><td>{esc(_us_date(d["meta"].get("base_date")))}</td><td>{len(ss)}</td>'
                   f'<td>{cnt["S"]}</td><td>{cnt["A"]}</td><td>{cnt["B"]}</td><td>{cnt["C"]}</td><td>{links}</td></tr>')
    out.append('</tbody></table>')
    if breadth:
        out.append('<p class="pr-breadth"><b>Market breadth note</b> — ' + "; ".join(breadth) + '. S · A · B · C are fixed absolute score bands per asset class, '
                   'so when trend and volume are broadly weak across a market, few ETFs clear the S floor and most sit in C. That is the rule working as designed, not a data error.</p>')
    out.append('<p class="pr-more"><a href="/etf/track-record/">ETF Track Record</a> · <a href="/etf/methodology/">Methodology</a> · '
               '<a href="/etf/calculator/">Compound &amp; Tax Calculator</a> · <a href="/">Stock tier board</a></p>')
    out.append('</section>')
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 홈 /etf/
# ---------------------------------------------------------------------------
def build_home(boot, counts=None, prerender=None):
    counts = counts or {}
    # 타이틀·설명의 수치는 오늘 실제로 점수가 매겨진 ETF 수와 시장별 수에서 바로 만든다(하드코딩 금지).
    total = sum(counts.values()) if counts else 0
    order = ["US", "KR", "AU", "CA", "HK", "EU", "IN", "JP", "TW"]
    mk_txt = " · ".join(f"{mk} {counts.get(mk, 0)}" for mk in order if counts.get(mk))
    title = f"StockTier ETF — Global ETF Quantitative Tier Board (9 markets · {total} ETFs)"
    desc = (f"StockTier ETF — {total} ETFs across nine markets ({mk_txt}) scored every day with the v8 TrendFlow 95:5 engine inside each asset class. "
            "S·A·B·C tiers, light-theme reference range bar, 5 unified scores, 1080×1350 scorecard PNG and a 120-day (leverage 60-day) track record. 5 languages.")
    canonical = DOMAIN + "/etf/"
    search_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
    clear_svg = '✕'
    body = f"""<div class="app" id="home-app">
{header_html(active='board', spans=True)}
  <div class="top-row2"><div class="country-switch" id="mkTabs" role="group" aria-label="Market"></div></div>
  <div class="index-bar" id="idxGrid" aria-label="Market indices"></div>
  <div class="asof-line"><span class="dot-live" aria-hidden="true"></span><span id="asOf"></span><span class="asof-delay" id="asOfDelay" hidden></span></div>
  <details class="grade-note" id="gradeNote">
    <summary>{sp('grade_note_sum')}</summary>
    <div class="gn-body">
      <h1 class="home-title">{sp('home_h1')}</h1>
      <p class="gn-lead">{sp('grade_note_lead')}</p>
      <ul class="gn-list">
        <li><b class="gn-b S" aria-hidden="true">S</b><span>{sp('grade_note_s')}</span></li>
        <li><b class="gn-b A" aria-hidden="true">A</b><span>{sp('grade_note_a')}</span></li>
        <li><b class="gn-b B" aria-hidden="true">B</b><span>{sp('grade_note_b')}</span></li>
        <li><b class="gn-b C" aria-hidden="true">C</b><span>{sp('grade_note_c')}</span></li>
      </ul>
      <p class="gn-more"><a href="/etf/methodology/#grades">{sp('grade_note_more')}</a></p>
    </div>
  </details>
  <div class="grp-chips" id="grpChips" role="group" aria-label="Asset class"></div>
  <div class="toolbar">
    <div class="toolbar-inner">
      <div class="search-wrap">{search_svg}<input id="etfQ" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Search ticker or ETF name" aria-label="Search ticker or ETF name"><button class="search-clear" id="searchClear" type="button" aria-label="Clear search">{clear_svg}</button></div>
      <div class="chips" id="gradeSeg" role="group" aria-label="Tier filter"></div>
    </div>
  </div>
  <div class="dist dist-strip" id="distBox" aria-label="Tier distribution"></div>
  <p class="breadth-note" id="breadthNote" hidden></p>
  <a class="tr-shortcut" id="trShortcut" href="track-record/" hidden></a>
  <section id="moversBox" aria-label="Tier movers"></section>
  <div class="result-line"><span id="resultLine"></span><div class="sort-switch" id="etfSort" role="group" aria-label="Sort"></div></div>
  <div class="tier-board" id="grid">{prerender or ('<div class="loading"><img class="ld-logo" src="/logo.png" alt="" width="60" height="60" decoding="async"><span>' + sp("loading_etf") + '</span></div>')}</div>
  {newsletter_html()}
  {disclaimer_html()}
  {footer_html()}
</div>
</body>
</html>"""
    os.makedirs(ETF, exist_ok=True)
    p = os.path.join(ETF, "index.html")
    full = head_html(title, desc, canonical, boot, i18n="home") + body
    full, _st = split_and_write(full, "home")
    with open(p, "w", encoding="utf-8") as f:
        f.write(full)
    return p


# ---------------------------------------------------------------------------
# 상세 /etf/us/{TICKER}/ · /etf/kr/{CODE}/
# ---------------------------------------------------------------------------
AX_DEFS = [("trend", "u_trend", "u_trend_sub"), ("flow", "u_flow", "u_flow_sub"), ("rs", "u_rs", "u_rs_sub"), ("mom", "u_mom", "u_mom_sub"), ("val", "u_val", "u_val_sub")]


def point_texts(item, ctx):
    """핵심 포인트 — 5개국어 문장 목록 (dict lang -> text)."""
    f = item["v8"]["features"]; u = {x["key"]: x["score"] for x in item["unified"]}
    aux = item.get("aux") or {}
    ind = item.get("indicators") or {}
    rg = item["range"]; cur = item["currency"]; dec = item["decimals"]
    fee = fmt_fee(item.get("expense_ratio")); dy = item.get("dividend_yield")
    dy = "—" if dy is None else f"{float(dy):.2f}%"
    rsi = ind.get("rsi"); rsi_s = "—" if rsi is None else f"{float(rsi):.1f}"
    pos = f.get("pos250"); pos_s = "—" if pos is None else f"{float(pos):.0f}"
    fee_adj = (item["v8"].get("features_adj") or {})
    vr5, tvt, dayvol = fee_adj.get("vr5"), fee_adj.get("tvt"), fee_adj.get("dayvol")
    def n2(x):
        return "—" if x is None else f"{float(x):.2f}"
    bullets = []
    def add(key, vars_by_lang):
        bullets.append({lg: PY[key][lg].format(**vars_by_lang[lg]) for lg in LANGS})
    add("p_tier", {lg: {"group": U.GROUP_LABELS[item["group"]][lg], "gn": ctx["gn"], "grank": ctx["grank"], "pct": ctx["pct"], "score": item["score"], "grade": item["grade"]} for lg in LANGS})
    abv_key = "abv_above" if f.get("abv200") == 1 else "abv_below"
    a50_key = "abv_above" if f.get("a50") == 1 else "abv_below"
    add("p_trend", {lg: {"abv": PY[abv_key][lg], "pos": pos_s, "a50txt": PY[a50_key][lg], "trend": u.get("trend", "—")} for lg in LANGS})
    add("p_flow", {lg: {"vr5": n2(vr5), "tvt": n2(tvt), "dayvol": n2(dayvol), "flow": u.get("flow", "—")} for lg in LANGS})
    ex10 = aux.get("ex10"); ex20 = aux.get("ex20")
    self_bench = str(item.get("benchmark") or "").strip().upper() == str(item.get("ticker") or "").strip().upper()
    if self_bench:
        add("p_rs_self", {lg: {"bench": item.get("benchmark", ""), "rsi": rsi_s, "mom": u.get("mom", "—")} for lg in LANGS})
    else:
        add("p_rs", {lg: {"bench": item.get("benchmark", ""), "ex10": "—" if ex10 is None else f"{float(ex10):+.2f}", "ex20": "—" if ex20 is None else f"{float(ex20):+.2f}", "rsi": rsi_s, "rs": u.get("rs", "—"), "mom": u.get("mom", "—")} for lg in LANGS})
    add("p_val", {lg: {"fee": fee, "dy": dy, "val": u.get("val", "—")} for lg in LANGS})
    add("p_range", {lg: {"low": fmt_price(rg["low"], cur, dec), "high": fmt_price(rg["high"], cur, dec), "band": f"{rg['band_pct']:.1f}", "slo": fmt_price(rg["support_low"], cur, dec), "shi": fmt_price(rg["support_high"], cur, dec)} for lg in LANGS})
    if item["group"] in U.BOND_GROUPS:
        add("p_bond", {lg: {} for lg in LANGS})
    if item["group"] in U.COMMODITY_GROUPS:
        add("p_commodity", {lg: {} for lg in LANGS})
    if item["group"] in U.LEVERAGE_GROUPS:
        add("p_leverage", {lg: {} for lg in LANGS})
    return bullets


ETF_TV_PREFIX = {"AX": "ASX", "TO": "TSX", "HK": "HKEX", "NS": "NSE", "TW": "TWSE", "TWO": "TPEX", "T": "TSE",
                 "L": "LSE", "DE": "XETR", "AS": "EURONEXT", "PA": "EURONEXT", "MI": "MIL", "SW": "SIX",
                 "MC": "BME", "CO": "OMXCOP"}


def etf_tv_symbol(item):
    """ETF → TradingView 심볼. 본 사이트 build_seo.tv_symbol 과 같은 교환코드 규칙(접미사 기준)."""
    tk = str(item.get("ticker") or "").strip()
    if "." in tk:
        base, suf = tk.rsplit(".", 1)
        pre = ETF_TV_PREFIX.get(suf.upper())
        if str(item.get("market") or "").upper() == "HK":
            base = base.lstrip("0") or "0"
        return f"{pre}:{base}" if pre else base
    return tk  # US·KR 코드는 거래소 접두 없이 ticker 로 해석된다


def etf_tv_url(item):
    from urllib.parse import quote
    return "https://www.tradingview.com/symbols/" + quote(etf_tv_symbol(item).replace(":", "-"), safe="")


def etf_yahoo_symbol(item):
    tk = str(item.get("ticker") or "").strip()
    if str(item.get("market") or "").upper() == "KR":
        return tk + ".KS"
    return tk


def etf_yahoo_url(item):
    from urllib.parse import quote
    return "https://finance.yahoo.com/quote/" + quote(etf_yahoo_symbol(item), safe="") + "/"


def detail_page(item, market_data, boot):
    mk = item["market"]; mkl = mk.lower(); tk = item["ticker"]
    url = f"{DOMAIN}/etf/{mkl}/{tk}/"
    name = item["name"]
    name_en = en_name(item)
    grade = item["grade"]
    score_s = fmt_score(item["score"])
    title = f"{tk} ETF Rating Today: {grade} Tier"
    if item.get("dividend_yield") is not None:
        title += f" · Yield {float(item['dividend_yield']):.2f}%"
    if item.get("expense_ratio") is not None:
        title += f" · ER {fmt_fee(item.get('expense_ratio'))}"
    title += " | StockTier"
    desc_parts = [f"{tk} ({name_en}) — v8 TrendFlow 95:5 score {score_s}, {grade} tier inside {U.GROUP_LABELS[item['group']]['en']}."]
    if item.get("expense_ratio") is not None:
        desc_parts.append(f"Expense ratio {fmt_fee(item.get('expense_ratio'))}.")
    if item.get("dividend_yield") is not None:
        desc_parts.append(f"Dividend yield {float(item['dividend_yield']):.2f}%.")
    desc_parts.append("Quantitative reference from public market data, not investment advice.")
    desc = " ".join(desc_parts)
    stocks = market_data["stocks"]
    group_list = [s for s in stocks if s["group"] == item["group"]]
    group_list.sort(key=lambda s: (-(s["score"] or 0), s["ticker"]))
    grank = next((i + 1 for i, s in enumerate(group_list) if s["ticker"] == tk), 1)
    gn = len(group_list)
    ctx = {"gn": gn, "grank": grank, "pct": round(grank / max(1, gn) * 100, 1)}
    bullets = point_texts(item, ctx)

    # ---- gauge (thick circular score ring, same as main site) ----
    r = 44.0
    circ = 2 * math.pi * r
    off = circ * (1 - max(0.0, min(100.0, float(item["score"]))) / 100.0)
    gauge = (f'<div class="gauge-wrap" role="img" aria-label="score {esc(score_s)} / 100">'
             f'<svg class="gauge-svg" viewBox="0 0 112 112" aria-hidden="true">'
             f'<circle class="g-track" cx="56" cy="56" r="{r:.0f}"></circle>'
             f'<circle class="g-val" cx="56" cy="56" r="{r:.0f}" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{off:.1f}"></circle>'
             f'</svg><div class="gauge-center"><b>{esc(score_s)}</b><span>/ 100</span></div></div>')

    # ---- 5 unified score bars (main site layout: label + score / track / sub note) ----
    def exfmt(x):
        return "—" if x is None else f"{float(x):+.2f}"
    rsi = (item.get("indicators") or {}).get("rsi")
    rsi_s = "—" if rsi is None else f"{float(rsi):.1f}"
    fee_s = fmt_fee(item.get("expense_ratio"))
    dy_s = "—" if item.get("dividend_yield") is None else f"{float(item['dividend_yield']):.2f}%"
    sub_by_key = {
        "trend": sp("u_trend_sub"),
        "flow": sp("u_flow_sub"),
        "rs": sp("u_rs_sub", {"a": exfmt((item.get("aux") or {}).get("ex10")), "b": exfmt((item.get("aux") or {}).get("ex20"))}),
        "mom": sp("u_mom_sub", {"rsi": rsi_s}),
        "val": sp("u_val_sub", {"fee": fee_s, "dy": dy_s}),
    }
    self_bench = str(item.get("benchmark") or "").strip().upper() == str(tk).strip().upper()
    if self_bench:
        sub_by_key["rs"] = sp("u_rs_self")
    ubars = []
    for i, (k, lk, sk) in enumerate(AX_DEFS):
        u = next((x for x in item["unified"] if x["key"] == k), None)
        if not u:
            continue
        if k == "rs" and self_bench:
            # 벤치마크 자신(SPY 등) — 자기 비교 RS 50.0 대신 정직하게 — (Benchmark)/(기준지수)로 표시
            ubars.append(f'<div class="ubar na" data-key="rs">'
                         f'<div class="ubar-top"><span class="ubar-lab">{sp("u_rs")} <em class="ubar-tag">{sp("u_rs_self_tag")}</em></span><span class="ubar-num">—</span></div>'
                         f'<div class="ubar-track" role="img" aria-label="{esc(PY["u_rs_self_tag"]["en"])} — N/A"><span class="ubar-fill" style="width:0%"></span></div>'
                         f'<div class="ubar-sub">{sub_by_key[k]}</div></div>')
            continue
        w = max(3, min(100, round(float(u["score"]))))
        ubars.append(f'<div class="ubar" data-key="{k}">'
                     f'<div class="ubar-top"><span class="ubar-lab">{sp(lk)}</span><span class="ubar-num">{float(u["score"]):.1f}</span></div>'
                     f'<div class="ubar-track" role="img" aria-label="{esc(lk)} {float(u["score"]):.1f} / 100"><span class="ubar-fill" style="width:{w}%"></span></div>'
                     f'<div class="ubar-sub">{sub_by_key[k]}</div></div>')

    # ---- key metrics (kv cells, main site .kv style) ----
    ind = item.get("indicators") or {}
    f = item["v8"]["features"]
    def cell(kkey, v, s=""):
        return f'<div class="cell"><label>{sp(kkey)}</label><b>{esc(v)}</b>' + (f'<small>{s}</small>' if s else '') + '</div>'
    pos_v = f.get("pos250")
    pos_txt = "—" if pos_v is None else f"{float(pos_v):.0f}%"
    abv_lbl = sp("m_above") if f.get("abv200") == 1 else sp("m_below")
    cells = [
        cell("m_fee", fee_s),
        cell("m_div", dy_s),
        cell("m_aum", fmt_aum(item.get("aum"), item.get("aum_currency") or item.get("currency") or mk)),
        cell("m_pos250", pos_txt, abv_lbl),
        cell("m_rsi", rsi_s),
        cell("m_atr", "—" if ind.get("atr_pct") is None else f"{float(ind['atr_pct']):.1f}%"),
        cell("m_volratio", "—" if ind.get("vol_ratio") is None else f"{float(ind['vol_ratio']):.2f}x", sp("m_of20")),
        cell("m_ma200", fmt_price(ind.get("ma200"), item["currency"], item["decimals"]), abv_lbl),
    ]

    # ---- key points ----
    pts_html = []
    for b in bullets:
        spans = "".join(f'<span data-lang="{lg}">{esc(b[lg])}</span>' for lg in LANGS)
        pts_html.append(f'<div class="point"><span class="pt-dot" aria-hidden="true"></span><span class="pt-text">{spans}</span></div>')

    # ---- badges: group, category(theme), asset-class notices, volatility, T-1 move ----
    cat_lbl = U.CATEGORY_LABELS[item["cat"]]
    grp_lbl = U.GROUP_LABELS[item["group"]]
    catsp = "".join(f'<span data-lang="{lg}">{esc(cat_lbl[lg])}</span>' for lg in LANGS)
    grpsp = "".join(f'<span data-lang="{lg}">{esc(grp_lbl[lg])}</span>' for lg in LANGS)
    theme_html = "" if cat_lbl["ko"] == grp_lbl["ko"] else f'<span class="badge theme">{catsp}</span>'
    badges_html = "".join(badge_html(b) for b in compact_badges(item.get("badges", [])))
    atr_pct = ind.get("atr_pct")
    vol_html = ""
    if atr_pct is not None:
        lvl = "high" if float(atr_pct) >= 6 else ("medium" if float(atr_pct) >= 3 else "low")
        vkey = {"high": "vol_high", "medium": "vol_med", "low": "vol_low"}[lvl]
        vol_html = f'<span class="badge vol {lvl}">{sp(vkey)}&nbsp;· ATR {float(atr_pct):.1f}%</span>'
    prev = item.get("prev") or {}
    move_html = ""
    if prev and prev.get("grade") and prev.get("grade") != grade:
        updown = "up" if {"S": 3, "A": 2, "B": 1, "C": 0}.get(grade, 0) > {"S": 3, "A": 2, "B": 1, "C": 0}.get(prev.get("grade"), 0) else "down"
        move_html = f'<span class="badge move {updown}">{sp("card_prev")}&nbsp;{esc(prev["grade"])} → {esc(grade)}</span>'

    # ---- related ----
    rel = [s for s in group_list if s["ticker"] != tk][:6]
    def nm_span(it):
        if it.get("market") == "KR" and en_name(it) != it["name"]:
            return "".join(f'<span data-lang="{lg}">{esc(it["name"] if lg == "ko" else en_name(it))}</span>' for lg in LANGS)
        return esc(it["name"])
    rel_html = "".join(
        f'<a class="rel" href="/etf/{mkl}/{s["ticker"]}/">{grade_badge(s["grade"])}<div style="min-width:0"><div class="rt">{esc(s["ticker"])}</div><div class="rn">{nm_span(s)}</div></div><div class="rs">{float(s["score"]):.1f}</div></a>'
        for s in rel)

    item_dump = dict(item)
    if self_bench:
        item_dump["benchmark_self"] = True
    item_json = json.dumps(item_dump, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    bullets_json = json.dumps(bullets, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pc = item.get("change_pct")
    pc_cls = "up" if (pc or 0) > 0 else ("down" if (pc or 0) < 0 else "flat")
    arrow = "▲" if (pc or 0) > 0 else ("▼" if (pc or 0) < 0 else "")
    prev_close = item.get("prev_close")
    chg = item.get("change")
    prev_line = ""
    if prev_close is not None:
        prev_line = f'{sp("prev_close")} {fmt_price(prev_close, item["currency"], item["decimals"])}'
        if chg is not None:
            sign = "+" if float(chg) > 0 else ("-" if float(chg) < 0 else "")
            prev_line += f' · {sign}{fmt_price(abs(float(chg)), item["currency"], item["decimals"])}'
    share_text = f"{tk} ({name_en}) · {grade} tier {score_s} pts"
    share_href = "https://x.com/intent/post?text=" + urllib.parse.quote(share_text) + "&url=" + urllib.parse.quote(url)
    # 한국(KR) ETF는 종목명을 크고 진하게 · 6자리 종목코드를 아래에 작고 연하게 (본 사이트 한국 주식 상세 카드와 동일). US는 티커 크게 유지.
    if mk == "KR":
        head_name = f'<h1 class="card-name kr">{nm_span(item)}</h1>\n        <div class="card-subname card-code">{esc(tk)}</div>'
        exch_txt = esc(mk)
    else:
        head_name = f'<h1 class="card-name">{esc(tk)}</h1>\n        <div class="card-subname">{nm_span(item)}</div>'
        exch_txt = f'{esc(mk)} · {esc(tk)}'
    tv_url = etf_tv_url(item); yh_url = etf_yahoo_url(item)
    ext_html = (
        f'<div class="ext-links" role="group" aria-label="{esc(PY["ext_aria"]["en"])}">'
        f'<a class="ext-pill" href="{esc(tv_url)}" target="_blank" rel="noopener">{sp("ext_tv")}<span class="ext-arrow" aria-hidden="true">↗</span></a>'
        f'<a class="ext-pill" href="{esc(yh_url)}" target="_blank" rel="noopener">{sp("ext_yh")}<span class="ext-arrow" aria-hidden="true">↗</span></a>'
        f'</div>')
    # 심플 한줄평 — 상세 페이지 상단(점수·레인지바 위)
    ol_key, ol_txt = oneliner.etf_one_liner(item)
    ol_lab = "".join(f'<span data-lang="{lg}">{esc(oneliner.LABEL[lg])}</span>' for lg in LANGS)
    ol_body = "".join(f'<span data-lang="{lg}">{esc(ol_txt[lg])}</span>' for lg in LANGS)
    onetake_html = (f'<div class="onetake" data-state="{esc(ol_key)}"><span class="ot-lab">{ol_lab}</span>'
                    f'<p class="ot-text">{ol_body}</p></div>')
    body = f"""<main class="detail-inner" id="detail">
  <div class="detail-top">
    <a class="back" href="/etf/" aria-label="ETF tier board"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 18l-6-6 6-6"/></svg><span>{sp('back')}</span></a>
    <select class="dlang" id="detailLang" aria-label="Language">
      <option value="en">English</option><option value="ko">한국어</option><option value="ja">日本語</option><option value="zh">简体中文</option><option value="id">Bahasa Indonesia</option>
    </select>
    <button class="theme-toggle" id="themeToggle" type="button" data-theme-toggle aria-label="Switch theme" title="Switch theme"><span class="tt-ico" aria-hidden="true">☀️</span></button>
    <button class="detail-star" id="detailStar" type="button" aria-pressed="false" aria-label="{esc(PY['watch']['en'])}">☆</button>
    <button class="save-btn" id="saveBtn" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7 11 5 5 5-5"/><path d="M4 19h16"/></svg><span>{sp('save_png')}</span></button>
  </div>
  <div class="share-row">
    <a class="share-x" id="shareXBtn" href="{esc(share_href)}" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg><span>{sp('share_x')}</span></a>
    <button class="copy-link" id="copyBtn" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg><span>{sp('copy_link')}</span></button>
  </div>
  <div class="save-hint" id="saveHint">{sp('save_hint')}</div>
  {onetake_html}
  <article class="card {esc(grade)}" id="card" aria-label="ETF scorecard">
    <div class="card-head">
      <div class="card-left">
        <div class="card-eyebrow"><span class="brandline">STOCKTIER ETF</span><span class="sep"></span><span class="exch mono">{exch_txt}</span></div>
        {head_name}
        <div class="card-badges"><span class="badge">{grpsp}</span>{theme_html}{badges_html}{vol_html}{move_html}</div>
        <div class="card-price-row"><span class="card-price">{fmt_price(item['close'], item['currency'], item['decimals'])}</span><span class="card-chg {pc_cls}">{arrow} {fmt_pct(pc)}</span></div>
        <div class="card-sub">{prev_line}</div>
      </div>
      <div class="card-rail">
        <div class="grade-badge-lg" role="img" aria-label="grade {esc(grade)}"><span class="gb-letter">{esc(grade)}</span><span class="gb-label">{sp('tier_word')}</span></div>
        {gauge}
        <div class="card-asof mono">{sp('as_of')} {esc(item['base_date'])}</div>
      </div>
    </div>
    {range_bar_html(item)}
    <details class="fold-note"><summary>{sp('rb_info_sum')}</summary><div class="lv-note">{sp('rb_info')}</div></details>
    {ext_html}
    <div class="card-sec-title">{sp('sec_unified')}</div>
    <div class="ubars">{''.join(ubars)}</div>
    <div class="card-sec-title">{sp('sec_points')}</div>
    <div class="points">{''.join(pts_html)}</div>
    <div class="card-foot">{sp('card_disc')}</div>
    <div class="card-brand"><span>STOCKTIER ETF · stocktierglobal.com/etf/</span><span>{sp('as_of')} {esc(item['base_date'])}</span></div>
  </article>
  <section class="panel" aria-label="Key metrics"><h3>{sp('sec_metrics')}</h3><div class="kv">{''.join(cells)}</div></section>
  <section class="panel" aria-label="Related ETFs"><h3>{sp('sec_related')}</h3><div class="related">{rel_html}</div></section>
  <details class="panel fold-note fold-panel"><summary>{sp('sec_basis')}</summary><div class="rules-body"><p>{sp('basis_text')}</p></div></details>
  {newsletter_html()}
  {disclaimer_html()}
  {footer_html()}
  <script id="etf-item" type="application/json">{item_json}</script>
  <script id="etf-points" type="application/json">{bullets_json}</script>
</main>
</body>
</html>"""
    d = os.path.join(ETF, mkl, tk)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "index.html")
    key = i18n_key(mkl, tk)
    full = head_html(title, desc, url, boot, og_type="article", i18n=key, drawer=False) + body
    full, _st = split_and_write(full, key)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(full)
    return p


# ---------------------------------------------------------------------------
# 검증 기록 /etf/track-record/ — 지지 참고대 진입 정량 검증 기록 (본 사이트 /track-record/ 와 동일 구조)
# ---------------------------------------------------------------------------
def track_page(tr, boot):
    from etf_track_i18n import TR_I18N
    url = DOMAIN + "/etf/track-record/"
    title = "ETF Support-Zone Study — Track Record | StockTier ETF"
    n_uni = (tr.get("universe") or {}).get("total") or (U.total_expected() if hasattr(U, "total_expected") else 0)
    desc = (f"StockTier ETF support-zone study: every trading day the {n_uni} ETFs across nine markets (US, Korea, Australia, Canada, "
            "Hong Kong, Europe, India, Japan, Taiwan) whose close falls inside the "
            "support zone are recorded and settled at the close — WIN at +10%, LOSS at −10%, expiry at 120 days "
            "(60 for leveraged/inverse) — with reach rate and average return by market and tier.")
    payload = dict(tr)
    payload["i18n"] = TR_I18N
    tr_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    # P0-1 초기 HTML 프리렌더 — EN 요약(etf.js 가 로드되면 같은 컨테이너를 다시 렌더한다)
    _en = TR_I18N.get("en") or {}
    _o = (tr.get("summary") or {}).get("overall") or {}
    _bg = (tr.get("summary") or {}).get("by_grade") or {}
    _md = tr.get("market_dates") or {}
    _dates = sorted([v for v in _md.values() if v])
    _range = (f"{_us_date(_dates[0])} ~ {_us_date(_dates[-1])}" if _dates and _dates[0] != _dates[-1] else _us_date(_dates[0] if _dates else ""))
    _wl = int(_o.get("win") or 0) + int(_o.get("loss") or 0)
    _wr = "—" if _o.get("win_rate") is None else f"{float(_o['win_rate']):.1f}%"
    _win_val = esc(_en.get("kpiWinRateAccum") or "Accumulating") if _wl < 20 else esc(_wr)
    _win_sub = (_en.get("kpiWinRateNone") if _wl == 0 else (_en.get("kpiWinRateAccumSub", "") if _wl < 20 else _en.get("kpiWinRateSub", ""))).format(w=int(_o.get("win") or 0), l=int(_o.get("loss") or 0), wl=_wl)
    _ac = _o.get("avg_return_closed")
    _avg_val = esc(_en.get("kpiAvgClosedAccum") or "Accumulating") if (_ac is not None and _wl < 20) else ("–" if _ac is None else f"{float(_ac):+.2f}%")
    _avg_sub = esc(_en.get("kpiAvgClosedAccumSub", "").format(n=_wl, v=("–" if _ac is None else f"{float(_ac):+.2f}%")))
    _ao = _o.get("avg_return_open")
    def _kpi(lab, val, sub):
        return f'<div class="tr-kpi"><div class="tk">{esc(lab)}</div><div class="tv">{val}</div><div class="ts">{esc(sub)}</div></div>'
    pre_kpis = "".join([
        _kpi(_en.get("kpiTotal", "Total study cases"), esc(str(int(_o.get("total") or 0))), "S {0} · A {1} · B {2} · C {3}".format(*[(_bg.get(g) or {}).get("total", 0) for g in ("S", "A", "B", "C")])),
        _kpi(_en.get("kpiClosed", "Closed"), esc(str(int(_o.get("closed") or 0))), str(_en.get("kpiClosedExpired", "") or "")),
        _kpi(_en.get("kpiOpen", "Open (OPEN)"), esc(str(int(_o.get("open") or 0))), _en.get("kpiOpenSub", "")),
        _kpi(_en.get("kpiWinRate", "Upper-bound reach rate (closed)"), _win_val, _win_sub),
        _kpi(_en.get("kpiAvgClosed", "Avg return (closed)"), _avg_val, _avg_sub),
        _kpi(_en.get("kpiAvgOpen", "Avg return (open)"), ("–" if _ao is None else f"{float(_ao):+.2f}%"), _en.get("kpiOpenSub", "")),
    ])
    pre_meta = "".join(f'<span class="pill">{esc(x)}</span>' for x in [
        _en.get("metaUpdated", "Last updated {when}").format(when=tr.get("generated_label") or tr.get("generated_at") or "–"),
        _en.get("metaBasis", "Market data {range}").format(range=_range),
        (_en.get("metaScanned", "{n} ETFs scanned").format(n=(tr.get("universe") or {}).get("total")) if (tr.get("universe") or {}).get("total") else None),
    ] if x)
    pre_banner = esc(_en.get("banner", "Collecting and settling daily in real time since {start} (Forward Test · {expire}-day expiry · {lev}-day for leveraged/inverse)").format(
        start=_us_date(tr.get("start_date") or "–"), expire=int(tr.get("expire_days") or 120), lev=int(tr.get("leverage_expire_days") or 60)))
    _sigs = sorted((tr.get("signals") or []), key=lambda x: (str(x.get("entry_date") or ""), str(x.get("market") or "")), reverse=True)[:12]
    pre_rows = []
    for _s in _sigs:
        _mk = str(_s.get("market") or "").lower()
        _ret = _s.get("return_pct")
        pre_rows.append(f'<div class="tr-row"><a href="/etf/{esc(_mk)}/{esc(_s.get("ticker"))}/"><b>{esc(_s.get("ticker"))}</b></a> · {esc((_s.get("names") or {}).get("en") or "")} · '
                        f'{esc(_s.get("grade"))} {fmt_score(_s.get("score"))} · {esc(str(_s.get("status") or ""))} · recorded close {esc(_us_date(_s.get("entry_date")))} · '
                        f'{("—" if _ret is None else f"{float(_ret):+.2f}%")}</div>')
    pre_list = "".join(pre_rows)
    search_svg = ('<svg class="tr-search-ic" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
                  'stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/>'
                  '<path d="M20 20l-3.6-3.6"/></svg>')
    body = f"""<div class="app" id="track-app">
{header_html(active='track', spans=True)}
<main class="tr-main">
  <section class="hero tr-hero">
    <div class="kicker" id="trEyebrow">{esc(_en.get("eyebrow", ""))}</div>
    <h1 id="trHeroTitle">{esc(_en.get("heroTitle", ""))}</h1>
    <p class="lead" id="trHeroLead">{esc(_en.get("heroLead", ""))}</p>
    <div class="hero-meta" id="trHeroMeta">{pre_meta}</div>
  </section>

  <div class="tr-banner" role="note">
    <span class="tr-live-dot" aria-hidden="true"></span>
    <span id="trBannerText">{pre_banner}</span>
  </div>
  <div class="tr-state" id="trLoadState" role="status"></div>

  <section class="tr-sec" aria-labelledby="trKpiTitle">
    <h2 id="trKpiTitle" class="sr-only">Key figures</h2>
    <div class="tr-kpis" id="trKpis">{pre_kpis}</div>
  </section>

  <section class="tr-sec" id="trCharts" aria-labelledby="trChartHeading">
    <div class="tr-sec-head">
      <div>
        <h2 id="trChartHeading"></h2>
        <p class="tr-sec-sub" id="trChartSub"></p>
      </div>
      <div class="tr-toggle" id="trModeToggle" role="group"></div>
    </div>
    <div class="tr-mode-note" id="trModeNote" hidden></div>
    <div class="tr-charts">
      <article class="tr-panel">
        <div class="tr-panel-head"><h3 id="trChartByMarket"></h3></div>
        <div class="tr-mgrid tr-mgrid-2" id="trChartMarket"></div>
      </article>
      <article class="tr-panel tr-tier-panel">
        <div class="tr-panel-head"><h3 id="trChartByGrade"></h3></div>
        <div class="tr-tierbar" id="trChartGrade"></div>
      </article>
    </div>
    <p class="tr-chart-hint" id="trChartHint"></p>
  </section>

  <section class="tr-sec" id="trDetails" aria-labelledby="trDetailsHeading">
    <div class="tr-sec-head">
      <div>
        <h2 id="trDetailsHeading"></h2>
        <p class="tr-sec-sub" id="trDetailsSub"></p>
      </div>
      <button type="button" class="tr-reset" id="trReset" hidden></button>
    </div>
    <div class="tr-controls">
      <div class="tr-search">{search_svg}<input id="trSearch" type="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Search ticker or ETF name" aria-label="Search ticker or ETF name"><button type="button" class="tr-search-clear" id="trSearchClear" hidden>&times;</button></div>
      <label class="tr-sort"><span class="sr-only" id="trSortLabel">Sort</span><select id="trSort"></select></label>
    </div>
    <div class="tr-chips" id="trFilterChips" role="group"></div>
    <p class="tr-count" id="trListCount" aria-live="polite"></p>
    <div class="tr-list" id="trListHost">{pre_list}</div>
    <button type="button" class="tr-more" id="trMore" hidden></button>
  </section>

  <section class="tr-sec" id="trRules" aria-labelledby="trRulesHeading">
    <h2 id="trRulesHeading"></h2>
    <ul class="tr-rules" id="trRulesList"></ul>
    <div class="tr-disclaimer" role="note">
      <span class="tr-disc-title" id="trDiscTitle"></span>
      <span id="trDiscBody"></span>
    </div>
  </section>

  {newsletter_html()}
  {disclaimer_html()}
  {footer_html()}
  <script id="etf-tr" type="application/json">{tr_json}</script>
</main>
</div>
</body>
</html>"""
    d = os.path.join(ETF, "track-record")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "index.html")
    full = head_html(title, desc, url, boot, i18n="track") + body
    full, _st = split_and_write(full, "track")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(full)
    return p


# ---------------------------------------------------------------------------
# 빌드 + 검증
# ---------------------------------------------------------------------------
class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        for a in ("href", "src"):
            if d.get(a):
                self.hrefs.append((tag, a, d[a]))

    def handle_data(self, data):
        self.text.append(data)


def _parse(path):
    txt = open(path, encoding="utf-8").read()
    p = _Links()
    try:
        p.feed(txt)
    except Exception:  # noqa: BLE001
        pass
    return txt, p


def _url_to_file(u):
    if u.startswith(DOMAIN):
        u = u[len(DOMAIN):]
    if not u.startswith("/"):
        return None
    path = os.path.join(SITE, u.lstrip("/"))
    if u.endswith("/"):
        return os.path.join(path, "index.html")
    if os.path.isdir(path):
        return os.path.join(path, "index.html")
    return path


def cleanup_stale_pages(markets):
    """현재 유니버스에 없는 ETF 상세 페이지 디렉터리(site/etf/{market}/{ticker})를 제거한다."""
    import shutil
    removed = 0
    for mk in U.ACTIVE_MARKETS:
        base = os.path.join(ETF, mk.lower())
        if not os.path.isdir(base):
            continue
        keep = {s["ticker"] for s in markets[mk]["stocks"]}
        for name in os.listdir(base):
            p = os.path.join(base, name)
            if os.path.isdir(p) and name not in keep:
                shutil.rmtree(p)
                removed += 1
    return removed


def build():
    boot = boot_obj()
    markets = {}
    missing = []
    for mk in U.ACTIVE_MARKETS:
        d = _load(os.path.join(DATA, f"{mk.lower()}_latest.json"))
        if not d:
            missing.append(mk)
        else:
            markets[mk] = d
    if missing:
        raise SystemExit(f"site/etf/data/{{{','.join(m.lower() for m in missing)}}}_latest.json 이 없습니다. 먼저 etf_run.py --market all --check 를 실행하세요.")
    tr = _load(os.path.join(DATA, "track_record.json"))
    if not tr:
        raise SystemExit("site/etf/data/track_record.json 이 없습니다. 먼저 etf_tracker.py --update 를 실행하세요.")
    urls = [DOMAIN + "/etf/", DOMAIN + "/etf/track-record/", DOMAIN + "/etf/calculator/"]
    pages = []
    for mk in U.ACTIVE_MARKETS:
        for s in markets[mk]["stocks"]:
            pages.append((mk, s))
    for mk, s in pages:
        detail_page(s, markets[mk], boot)
        urls.append(f"{DOMAIN}/etf/{mk.lower()}/{s['ticker']}/")
    # 유니버스에서 빠진 종목의 상세 페이지 잔여 디렉터리 정리 (9개국)
    removed_pages = cleanup_stale_pages(markets)
    if removed_pages:
        print(f"  정리: 유니버스 밖 상세 페이지 {removed_pages}개 디렉터리 삭제")
    build_home(boot, {mk: len(markets[mk]["stocks"]) for mk in U.ACTIVE_MARKETS}, prerender=etf_home_prerender(markets))
    # track-record "new today" index for the home shortcut banner + 🎯 tile badges (main site build_site.py 와 동일 규칙)
    _md = tr.get("market_dates") or {}
    _new_keys = []
    for _s in (tr.get("signals") or []):
        _mk = str(_s.get("market", "")).lower()
        _is_new = bool(_md.get(_mk) and _s.get("entry_date") == _md.get(_mk)) or \
            (_s.get("status") == "OPEN" and int(_s.get("days_held") or 0) == 0)
        if _is_new:
            _new_keys.append(f"{_mk.upper()}:{_s.get('ticker')}")
    _tr_new_date = max([v for v in _md.values() if v] or [""])
    with open(os.path.join(DATA, "tr_new.json"), "w", encoding="utf-8") as f:
        json.dump({"date": _tr_new_date, "n": len(_new_keys), "keys": _new_keys}, f, ensure_ascii=False, separators=(",", ":"))
    track_page(tr, boot)
    import etf_calc
    etf_calc.build_calculator(boot)
    import etf_pages
    doc_res = etf_pages.build_all(boot)
    import build_compare
    build_compare.build_etf_hub()
    urls = [DOMAIN + "/etf/", DOMAIN + "/etf/track-record/", DOMAIN + "/etf/calculator/", DOMAIN + "/etf/compare/"] + doc_res["urls"] + urls[3:]
    manifest = {"generated_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00"), "urls": urls}
    with open(os.path.join(DATA, "etf_pages.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  빌드: site/etf/index.html · site/etf/track-record/index.html · site/etf/calculator/index.html · 서브페이지 {len(doc_res['pages'])}개 · 상세 페이지 {len(pages)}개 · etf_pages.json {len(urls)} URL")
    ok, checks = validate(boot, markets, tr, urls)
    print("\n=== ETF 사이트 검증 ===")
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    import build_compare
    build_compare.validate_etf_hub()
    import guard
    guard.run_etf_guard()
    return {"pages": len(pages), "urls": len(urls), "ok": ok}


def _load_pack(key):
    try:
        with open(os.path.join(I18N_DIR, key + ".json"), encoding="utf-8") as f:
            return json.load(f) or {}
    except Exception:  # noqa: BLE001
        return {}


def _pack_has_langs(pack, langs):
    seen = set()
    for k, v in pack.items():
        if k.startswith("__") or not isinstance(v, dict):
            continue
        seen.update(v.keys())
    return all(lg in seen for lg in langs)


def validate(boot, markets, tr, urls):
    checks = []

    def add(name, ok, detail):
        checks.append((name, bool(ok), detail))

    total = sum(len(markets[mk]["stocks"]) for mk in U.ACTIVE_MARKETS)
    # 거래소 휴장·일시 데이터 누락으로 그날 1종목이 빠질 수 있다 — 메타(universe_count·count)가 정합하면 target-1 까지 허용
    def _count_ok(mk):
        ss = markets[mk]["stocks"]
        meta = markets[mk].get("meta") or {}
        tgt = U.MARKET_INFO[mk]["target"]
        declared = (meta.get("count") == len(ss) and (meta.get("universe_count") in (None, tgt)))
        return (len(ss) == tgt or (declared and len(ss) == tgt - 1)), tgt - len(ss)
    cks = {mk: _count_ok(mk) for mk in U.ACTIVE_MARKETS}
    counts_ok = all(v[0] for v in cks.values())
    deficit = {mk: v[1] for mk, v in cks.items() if v[1]}
    add("유니버스 데이터 (9개국 535 목표: US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60 · 당일 누락 1 허용)",
        counts_ok, " · ".join(f"{mk} {len(markets[mk]['stocks'])}" for mk in U.ACTIVE_MARKETS) + f" · total {total}" + (f" · 당일 누락 {deficit}" if deficit else ""))

    missing, bad_canon, bad_ga, bad_title, bad_lang, bad_h1, bad_ubar, bad_rb, bad_cta, bad_nl, bad_item, bad_grade = [], [], [], [], [], [], [], [], [], [], [], []
    titles = {}
    for mk in U.ACTIVE_MARKETS:
        mkl = mk.lower()
        for s in markets[mk]["stocks"]:
            tk = s["ticker"]
            p = os.path.join(ETF, mkl, tk, "index.html")
            if not os.path.exists(p):
                missing.append(tk); continue
            txt, parsed = _parse(p)
            canon = f"{DOMAIN}/etf/{mkl}/{tk}/"
            if f'<link rel="canonical" href="{canon}">' not in txt:
                bad_canon.append(tk)
            if txt.count("googletagmanager.com/gtag/js?id=G-6FMZCMGSNY") != 1:
                bad_ga.append(tk)
            m = re.search(r"<title>(.*?)</title>", txt)
            if not m or len(m.group(1)) < 12:
                bad_title.append(tk)
            else:
                if m.group(1) in titles:
                    bad_title.append(tk)
                titles[m.group(1)] = tk
            pk = _load_pack(i18n_key(mkl, tk))
            if 'data-i18n="' not in txt or not _pack_has_langs(pk, ("ko", "ja", "zh", "id")):
                bad_lang.append(tk)
            if mk == "KR":
                if '<h1 class="card-name kr">' not in txt or f'<div class="card-subname card-code">{tk}</div>' not in txt:
                    bad_h1.append(tk)
            elif f'<h1 class="card-name">{tk}</h1>' not in txt:
                bad_h1.append(tk)
            # 자기 벤치마크(SPY 등) RS 행은 'ubar na'로 — (Benchmark) 표시(값 0.0 대신) — 5행 구조는 유지
            if len(re.findall(r'class="ubar(?: na)?" data-key="', txt)) != 5 or txt.count('class="ubar-fill"') != 5:
                bad_ubar.append(tk)
            if txt.count('class="rb-lab ') != 3 or 'class="rb-nowcap"' not in txt or 'rb-now-badge' in txt:
                bad_rb.append(tk)
            if 'id="saveBtn"' not in txt or 'id="shareXBtn"' not in txt or 'id="copyBtn"' not in txt:
                bad_cta.append(tk)
            if "buttondown.com/api/emails/embed-subscribe/stocktierdaily" not in txt:
                bad_nl.append(tk)
            if f'class="card {s["grade"]}"' not in txt or f'class="gb-letter">{s["grade"]}<' not in txt:
                bad_grade.append(tk)
            mm = re.search(r'<script id="etf-item" type="application/json">(.*?)</script>', txt, re.S)
            if not mm:
                bad_item.append(tk)
            else:
                try:
                    it = json.loads(mm.group(1).replace("<\\/", "</"))
                    if it["ticker"] != tk or it["score"] != s["score"] or it["grade"] != s["grade"]:
                        bad_item.append(tk)
                except Exception:  # noqa: BLE001
                    bad_item.append(tk)
    add(f"상세 페이지 {total}개 생성(canonical)", not missing and not bad_canon, f"파일 {total - len(missing)}/{total} · canonical 이상 {len(bad_canon)}")
    add("GA4 단일 삽입(G-6FMZCMGSNY)", not bad_ga, f"{total - len(bad_ga)}/{total}")
    add("고유 title · meta description", not bad_title, f"title {len(titles)}종 · 이상 {len(bad_title)}")
    add("EN 기본 HTML + KO·JA·ZH·ID 언어팩(data-i18n · /etf/data/i18n/*.json)", not bad_lang, f"{total - len(bad_lang)}/{total}")
    add("H1(KR 종목명·코드 분리 · US 티커) · 등급 배지 · etf-item JSON 정합", not bad_h1 and not bad_grade and not bad_item,
        f"h1 {total - len(bad_h1)} · 등급 {total - len(bad_grade)} · JSON {total - len(bad_item)}")
    add("5대 통합 막대 5줄 · 감성 레인지 바(트랙 위 현재가 알약 1개 + 라벨 3개)", not bad_ubar and not bad_rb, f"막대 {total - len(bad_ubar)}/{total} · 레인지 바 {total - len(bad_rb)}/{total}")
    # 레인지 바 순서: 하방 이탈 < 지지 참고대 하단 <= 지지 참고대 상단 < 현재가 < 상단 저항 (역전 0건)
    rb_order_bad = []
    rb_order_n = 0
    for mk in U.ACTIVE_MARKETS:
        for s in markets[mk]["stocks"]:
            rb_order_n += 1
            rg, L = s.get("range") or {}, s.get("levels") or {}
            try:
                ok = (float(rg["low"]) < float(rg["support_low"]) <= float(rg["support_high"])
                      and float(rg["low"]) < float(rg["now"]) < float(rg["high"])
                      and float(L["exit"]) == float(rg["low"]) and float(L["support_min"]) == float(rg["support_low"]))
            except Exception:  # noqa: BLE001
                ok = False
            if not ok:
                rb_order_bad.append(s["ticker"])
    add("레인지 바 가격 순서(하방 이탈 < 지지 참고대 하단 <= 상단 · 현재가 구간 내 · 역전 0건)", not rb_order_bad,
        f"{rb_order_n - len(rb_order_bad)}/{rb_order_n} 정상" + (f", 이상: {rb_order_bad[:5]}" if rb_order_bad else ""))
    add("CTA(스코어카드 PNG 저장·공유·복사) · Buttondown 구독 폼", not bad_cta and not bad_nl, f"CTA {total - len(bad_cta)}/{total} · 구독 폼 {total - len(bad_nl)}/{total}")
    bad_ext = []
    for mk in U.ACTIVE_MARKETS:
        for s in markets[mk]["stocks"]:
            pf = os.path.join(ETF, mk.lower(), s["ticker"], "index.html")
            if not os.path.exists(pf):
                bad_ext.append(s["ticker"]); continue
            tx = open(pf, encoding="utf-8").read()
            if not ("tradingview.com/symbols/" in tx and "finance.yahoo.com/quote/" in tx
                    and tx.count('class="ext-pill"') >= 2 and 'target="_blank" rel="noopener"' in tx):
                bad_ext.append(s["ticker"])
    add("외부 차트 알약 버튼(TradingView · Yahoo Finance · target=_blank · 카드 HTML 전용)", not bad_ext,
        f"{total - len(bad_ext)}/{total} 포함" + (f", 이상: {bad_ext[:5]}" if bad_ext else ""))

    # 홈
    hp = os.path.join(ETF, "index.html")
    htxt = open(hp, encoding="utf-8").read() if os.path.exists(hp) else ""
    h_ok = all(x in htxt for x in ('id="home-app"', 'id="etf-boot"', 'id="mkTabs"', 'id="idxGrid"', 'class="asof-line"', 'class="home-title"', 'id="grpChips"', 'id="gradeSeg"', 'id="etfQ"', 'id="etfSort"', 'id="distBox"', 'id="moversBox"', 'id="grid"',
                                   'etf.js', 'etf.css', "googletagmanager.com/gtag/js?id=G-6FMZCMGSNY"))
    # 압축 첫 화면: 거대한 hero 블록 제거 · 순서(국가 → 지수 → 기준일 → 타이틀 → 자산군 → 분포 → 검증 기록 배너 → 등급 변동 → 결과줄 → 티어 섹션)
    order_ok = (htxt.find('id="mkTabs"') < htxt.find('id="idxGrid"') < htxt.find('class="asof-line"') < htxt.find('class="home-title"') < htxt.find('id="grpChips"') < htxt.find('id="etfQ"') < htxt.find('id="distBox"') < htxt.find('id="trShortcut"') < htxt.find('id="moversBox"') < htxt.find('id="resultLine"') < htxt.find('id="etfSort"') < htxt.find('id="grid"')) if h_ok else False
    hero_removed = ('<section class="hero"' not in htxt) and ('id="hKicker"' not in htxt) and ('id="hLead"' not in htxt) and ('id="hMeta"' not in htxt)
    add("홈 /etf/ (아이보리 · 국가 탭 · 지수 1줄 · 한 줄 타이틀 · 검색·필터 · 정렬 알약 · 분포·변동 · GA4)", h_ok, f"{len(htxt) / 1024:.0f} KB")
    add("홈 첫 화면 압축 (hero 제거 · 국가→지수→기준일→타이틀→자산군 순서)", order_ok and hero_removed, f"순서 {'OK' if order_ok else 'FAIL'} · hero 제거 {'OK' if hero_removed else 'FAIL'}")
    movers_first = (htxt.find('id="moversBox"') < htxt.find('id="resultLine"') < htxt.find('id="grid"')) and htxt.find('id="moversBox"') >= 0
    add("홈 순서 본 사이트와 통일 (등급 변동 박스 위 → 종목 리스트 아래 · 분포 → 숏컷 → 변동 → 결과줄 → 보드)", movers_first, f"moversBox {htxt.find('id=\"moversBox\"')} < resultLine {htxt.find('id=\"resultLine\"')} < grid {htxt.find('id=\"grid\"')}")
    # 상단 전환 버튼 · LIVE 검증 기록 · 서브페이지 5종 + 개인정보처리방침 내비
    home_pack = _load_pack("home")
    nav_ok = all(x in htxt for x in ('class="brand-switch pulse-link"', 'class="tr-live"', 'tr-live-badge', '/etf/track-record/', '/etf/calculator/', '/etf/methodology/', '/etf/guides/', '/etf/glossary/', '/etf/about/', '/etf/contact/', '/etf/compare/', 'ETF vs ETF')) and ('📡 시황' in json.dumps(home_pack, ensure_ascii=False) or '📡 Market' in json.dumps(home_pack, ensure_ascii=False))
    add("ETF 헤더 (브랜드 옆 [📡 시황 ↗] · ⚔️ ETF vs ETF → /etf/compare/ · 추적중 검증 기록 · 서브페이지 내비)", nav_ok, "pulse-link · tr-live · ETF vs ETF · method/guides/glossary/about/contact")
    try:
        bm = re.search(r'<script id="etf-boot" type="application/json">(.*?)</script>', htxt, re.S)
        bj = json.loads(bm.group(1).replace("<\\/", "</"))
        boot_ok = bj.get("active") == U.ACTIVE_MARKETS and bj.get("tabs") == COUNTRY_ORDER and len(bj.get("tabs", [])) == 10 and "group" in bj.get("labels", {})
    except Exception:  # noqa: BLE001
        boot_ok = False
    add("부트 데이터(10개국 탭 = 본 사이트 COUNTRY_ORDER 순서 · 9개국 활성 · ID만 준비 중 · 5개국어 라벨)", boot_ok, "tabs US·AU·CA·HK·EU·ID·IN·JP·KR·TW · active US,AU,CA,HK,EU,IN,JP,KR,TW")

    # 검증 기록
    tp = os.path.join(ETF, "track-record", "index.html")
    ttxt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
    tr_ok = all(x in ttxt for x in ('id="etf-tr"', 'id="trKpis"', 'id="trCharts"', 'id="trChartMarket"', 'id="trChartGrade"', 'id="trModeToggle"', 'id="trDetails"', 'id="trSearch"', 'id="trSort"', 'id="trFilterChips"', 'id="trMore"', 'id="trReset"', 'id="trRules"', 'class="tr-banner"', 'class="tr-live-dot"', 'class="tr-kpis"')) and _pack_has_langs(_load_pack("track"), ("ko", "ja", "zh", "id"))
    try:
        tm = re.search(r'<script id="etf-tr" type="application/json">(.*?)</script>', ttxt, re.S)
        tj = json.loads(tm.group(1).replace("<\\/", "</"))
        so = (tj.get("summary") or {}).get("overall") or {}
        sg = (tj.get("summary") or {}).get("by_grade") or {}
        sm = (tj.get("summary") or {}).get("by_market") or {}
        im = tj.get("i18n") or {}
        i18n_ok = all(lg in im and im[lg].get("stNew") and im[lg].get("kpiOpenSub") and im[lg].get("kpiWinRateSub") and im[lg].get("rules2") for lg in LANGS)
        tr_json_ok = ("signals" in tj and all(k in so for k in ("total", "open", "win", "loss", "expired", "closed", "win_rate"))
                      and all(g in sg for g in ("S", "A", "B", "C")) and all(m in sm for m in ("us", "kr"))
                      and tj.get("expire_days") == 120 and tj.get("leverage_expire_days") == 60 and i18n_ok)
    except Exception:  # noqa: BLE001
        tr_json_ok = False
    so = ((tr.get("summary") or {}).get("overall") or {})
    add("ETF 검증 기록 /etf/track-record/ (지지 참고대 진입 정량 검증 기록 · 본 사이트와 동일 구조 · 5개국어 i18n)", tr_ok and tr_json_ok,
        f"기준일 {tr.get('market_dates')} · 관측 {so.get('total', 0)} (진행 {so.get('open', 0)} · 청산 {so.get('closed', 0)}) · 신호 {len(tr.get('signals', []))}건")
    tr_new_keys = all(x in ttxt for x in ('"stNew"', '"stOpen"', '"stWin"', '"stLoss"', '"stExpired"', '"kpiWinRateAccum"', 'mark-to-market', '"kpiWinRateSub"'))
    add("ETF 검증 기록 필터 · 소표본 가드 (전체→신규→진행 중→WIN→LOSS→만료 · 청산 20건 미만 표본 축적 중 · 5개국어 부제)", tr_new_keys, "stNew/stOpen/stWin/stLoss/stExpired · accum guard · i18n subs")

    # 계산기 · 절세 가이드 /etf/calculator/
    cp = os.path.join(ETF, "calculator", "index.html")
    ctxt = open(cp, encoding="utf-8").read() if os.path.exists(cp) else ""
    calc_required = ('<link rel="canonical" href="' + DOMAIN + '/etf/calculator/">',
                     "googletagmanager.com/gtag/js?id=G-6FMZCMGSNY",
                     'id="calcForm"', 'id="calcChart"', 'id="calcPresets"',
                     'data-acc="kr_general"', 'data-acc="kr_isa"', 'data-acc="kr_pension"', 'data-acc="us_roth"', 'data-acc="us_401k"',
                     'data-preset="spy"', 'data-preset="voo"', 'data-preset="schd"', 'data-preset="kodex"', 'data-preset="tqqq"',
                     'data-panel="kr"', 'data-panel="us"', 'data-panel="jp"', 'data-panel="ca"',
                     "/etf/assets/calculator.css", "/etf/assets/calculator.js",
                     "buttondown.com/api/emails/embed-subscribe/stocktierdaily",
                     'id="calcI18n"')
    calc_missing = [x for x in calc_required if x not in ctxt]
    calc_langs = ('data-i18n="' in ctxt) and _pack_has_langs(_load_pack("calculator"), ("ko", "ja", "zh", "id"))
    calc_h1 = ctxt.count("<h1") == 1
    calc_title = bool(re.search(r"<title>(.*?)</title>", ctxt)) and (re.search(r"<title>(.*?)</title>", ctxt).group(1) not in titles)
    calc_nav = all('/etf/calculator/' in open(f, encoding="utf-8").read() for f in (hp, tp, os.path.join(ETF, "us", markets["US"]["stocks"][0]["ticker"], "index.html")))
    add("ETF 계산기·절세 가이드 /etf/calculator/ (시뮬레이터 · 5개국어 · 절세 계좌 4개국 · GA4)",
        os.path.exists(cp) and not calc_missing and calc_langs and calc_h1 and calc_title and calc_nav,
        f"{len(ctxt) / 1024:.0f} KB · 누락 {len(calc_missing)}" + (f" ({calc_missing[:3]})" if calc_missing else "") + f" · 5개국어 {'OK' if calc_langs else 'FAIL'} · 내비 링크 {'OK' if calc_nav else 'FAIL'}")

    # 내부 링크 무결성 (상세 535 + 홈 + 검증 기록 + 계산기)
    broken = []
    checked = 0
    import etf_pages
    doc_files = [os.path.join(ETF, slug, "index.html") for slug, _, _ in etf_pages.PAGES]
    files = [hp, tp, cp] + doc_files + [os.path.join(ETF, mk.lower(), s["ticker"], "index.html") for mk in U.ACTIVE_MARKETS for s in markets[mk]["stocks"]]
    for pf in files:
        if not os.path.exists(pf):
            continue
        txt, parsed = _parse(pf)
        for tag, attr, val in parsed.hrefs:
            if not val or val.startswith("#") or val.startswith("data:") or val.startswith("mailto:") or val.startswith("javascript:"):
                continue
            if val.startswith("http"):
                continue
            u = val if val.startswith("/") else "/" + os.path.relpath(os.path.normpath(os.path.join(os.path.dirname(pf), val)), SITE).replace(os.sep, "/")
            u = u.split("#")[0].split("?")[0]
            tgt = _url_to_file(u)
            if tgt is None:
                continue
            checked += 1
            if not os.path.exists(tgt):
                broken.append((os.path.relpath(pf, SITE), val))
    add("내부 링크 무결성(상세·홈·검증 기록·계산기·서브페이지)", not broken, f"{checked}개 확인 · 깨진 링크 {len(broken)}" + (f" (예: {broken[:3]})" if broken else ""))

    # sitemap 매니페스트
    mp = os.path.join(DATA, "etf_pages.json")
    try:
        mj = json.load(open(mp, encoding="utf-8"))
        man_ok = len(mj.get("urls", [])) == 10 + total and all(_url_to_file(u) and os.path.exists(_url_to_file(u)) for u in mj["urls"]) and (DOMAIN + "/etf/calculator/") in mj["urls"] and (DOMAIN + "/etf/compare/") in mj["urls"]
        man_sub = all(u in mj["urls"] for u in (DOMAIN + "/etf/methodology/", DOMAIN + "/etf/guides/", DOMAIN + "/etf/glossary/", DOMAIN + "/etf/about/", DOMAIN + "/etf/contact/", DOMAIN + "/etf/privacy/"))
    except Exception:  # noqa: BLE001
        man_ok = False
        man_sub = False
    add(f"sitemap 매니페스트 etf_pages.json ({10 + total} URL · 파일 존재)", man_ok and man_sub, f"홈 1 + 검증 기록 1 + 계산기 1 + ETF 비교 1 + 서브페이지 6 + 상세 {total} · {len(mj.get('urls', [])) if 'mj' in dir() else 0} URL")

    # 서브페이지 (methodology·guides·glossary·about·contact·privacy)
    checks.extend(etf_pages.validate())

    # 디자인 토큰 · 상세 카드 둥근 등급 테두리 · 타일 압축 · PNG 프레임
    css_p = os.path.join(ETF, "assets", "etf.css")
    css_t = open(css_p, encoding="utf-8").read() if os.path.exists(css_p) else ""
    js_p = os.path.join(ETF, "assets", "etf.js")
    js_t = open(js_p, encoding="utf-8").read() if os.path.exists(js_p) else ""
    ivory_ok = all(x in css_t for x in ("--ground:#F5F2EB", "--panel-2:#EFECE3", "--line:#E2DDD2", "--text:#1E293B", "--quiet:#475569"))
    add("아이보리 팔레트 토큰 (--ground #F5F2EB · --panel-2 #EFECE3 · --line #E2DDD2 · --text #1E293B · --quiet #475569)", ivory_ok,
        "etf.css :root" + ("" if ivory_ok else " — 토큰 누락"))
    tile_ok = (".ufive" not in js_t) and (".tile-card .ufive" not in css_t) and ("class=\"ufive\"" not in js_t) and ("flex-wrap:nowrap" in css_t.split(".tile-card .badges")[1][:160] if ".tile-card .badges" in css_t else False)
    sort_ok = all(x in js_t for x in ("sp_aum", "sp_score", "sp_change", "renderSortSwitch", "sort: 'aum'", "function sortItems", "parseFloat")) and ("<select id=\"etfSort\"" not in htxt)
    add("타일 카드 압축 (5축 미니바 제거 · 배지 1줄) · 정렬 알약 [순자산][점수][등락률] 기본 순자산", tile_ok and sort_ok, f"미니바 제거 {'OK' if tile_ok else 'FAIL'} · 정렬 알약 {'OK' if sort_ok else 'FAIL'}")
    tier_ok = all(x in js_t for x in ("tier-head", "tier-body", "tier-title", "tier-count", "class=\"tiles\"", "tier_S_title", "tier_S_desc", "is-zero")) and ('.tier{' in css_t.replace(" ", "") and '.tier-head{' in css_t.replace(" ", "") and '.tiles{' in css_t.replace(" ", ""))
    add("홈 S·A·B·C 티어 섹션 (등급 헤더 설명 1줄 · 종목 수 · 접기/펼치기 · 섹션 내 정렬)", tier_ok, f"js {'OK' if tier_ok else 'FAIL'} · css .tier/.tier-head/.tiles {'OK' if tier_ok else 'FAIL'}")
    small_tr_ok = ("SMALL_SAMPLE = 20" in js_t) and ("kpiWinRateAccum" in js_t) and ("accumShort" in js_t)
    add("ETF 검증 기록 소표본(청산 20건 미만) 승률 강조 금지 · 표본 축적 중 문구", small_tr_ok, "SMALL_SAMPLE = 20 · kpiWinRateAccum · accumShort")
    idx_ok = ("flex-wrap:nowrap" in css_t.split(".index-bar{")[1][:220]) and ("overflow-x:auto" in css_t.split(".index-bar{")[1][:220]) and ("grid-template-columns:repeat(5,minmax(0,1fr))" in css_t)
    add("미국 지수 5개 가로 1줄 스와이프(모바일) · 데스크톱 5열", idx_ok, "flex-nowrap overflow-x-auto · ≥880px 5 columns")
    card_ok = ("border:2.5px solid color-mix(in srgb, var(--g) 62%, #FFFFFF)" in css_t) and ("CARD = { x: 14, y: 14" in js_t) and ("ctx.lineWidth = 7; ctx.strokeStyle = gc.c" in js_t)
    add("둥근 등급 테두리 감성 (상세 카드 2.5px 등급색 보더 + 글로우 · 1080×1350 PNG 둥근 등급 프레임)", card_ok,
        f"card {'OK' if 'border:2.5px solid color-mix' in css_t else 'FAIL'} · png {'OK' if 'CARD = { x: 14' in js_t else 'FAIL'}")

    # ---- v4: 홈 정리 · 상세 티커 자간/컴팩트 · PNG 한 줄 테두리와 정식 로고 · 테마 토글 · 영어(en) 기본 ----
    clean_ok = ('class="badge grp"' not in js_t) and ('class="dots"' not in js_t) and ('.grp-chip .dots' not in css_t)
    add("홈 군더더기 제거 (자산군 칩 4색 도트 · 타일 자산군 알약 제거 · 주의/상한 배지 1줄 유지)", clean_ok,
        f"badge.grp 제거 {'OK' if 'class="badge grp"' not in js_t else 'FAIL'} · dots 제거 {'OK' if 'class="dots"' not in js_t and '.grp-chip .dots' not in css_t else 'FAIL'}")
    tk_ok = bool(re.search(r'\.card-name\{[^}]*letter-spacing:\.02[0-9]?em', css_t))
    add("상세 카드 티커 자간 0.02~0.03em · 카드 내부 블록 컴팩트 간격", tk_ok, "etf.css .card-name letter-spacing " + ("OK" if tk_ok else "FAIL"))
    png_logo_ok = ('/logo.png' in js_t) and ('ctx.drawImage(SC_LOGO' in js_t) and ('function drawLogoMark' in js_t)
    png_border_ok = ('singleBorder' in js_t)
    add("PNG 스코어카드 (한 줄 둥근 등급 테두리 · /logo.png 원형 클립 drawImage + 실패 시 벡터 폴백)", png_logo_ok and png_border_ok,
        f"logo {'OK' if png_logo_ok else 'FAIL'} · border {'OK' if png_border_ok else 'FAIL'}")
    theme_ok = ('html[data-theme="dark"]' in css_t) and ('stg_theme' in js_t) and ('data-theme-toggle' in js_t) and ("data-theme-toggle" in htxt) and ("data-theme-toggle" in ttxt) and ("data-theme-toggle" in ctxt) and all('data-theme-toggle' in open(f, encoding='utf-8').read() for f in doc_files if os.path.exists(f))
    add("☀️/🌙 테마 토글 (ETF 기본 light · stg_theme 공유 · 다크 변수 html[data-theme=dark] · 모든 ETF 페이지 토글 버튼)", theme_ok,
        f"css dark {'OK' if 'html[data-theme=\"dark\"]' in css_t else 'FAIL'} · js stg_theme {'OK' if 'stg_theme' in js_t else 'FAIL'}")
    en_files = [hp, tp, cp] + doc_files + [os.path.join(ETF, mk.lower(), s["ticker"], "index.html") for mk in U.ACTIVE_MARKETS for s in markets[mk]["stocks"]]
    bad_en = []
    for pf in en_files:
        if not os.path.exists(pf):
            continue
        tx = open(pf, encoding="utf-8").read()
        tm2 = re.search(r"<title[^>]*>(.*?)</title>", tx, re.S)
        title_txt = tm2.group(1) if tm2 else ""
        if ('<html lang="en" data-lang="en" data-theme="light" data-theme-default="light">' not in tx
                or 'data-theme-default="light"' not in tx
                or 'property="og:locale" content="en_US"' not in tx
                or re.search(r'[\uac00-\ud7a3]', title_txt)):
            bad_en.append(os.path.relpath(pf, ETF))
    add("모든 ETF 페이지 영어(en) 기본 — html lang=en · title/description/OG/JSON-LD 영문 · 미국 우선", not bad_en,
        f"{len(en_files) - len(bad_en)}/{len(en_files)} · 이상 {bad_en[:3]}")

    # ---- v6: KR 타일 종목명 크게·코드 작게 · 등급변동 KR 이름 · 레버리지 배지 1개 통합 · 상세 배지 중복 제거 · 레인지 바 ----
    tile_kr_ok = all(x in js_t for x in ("tk-name", "card-subrow", "tk-code", "mc-name", "compactBadges", "function moverName"))
    lev_label_ok = all(s in js_t for s in ("레버리지 · 최대 B", "Leveraged · B cap", "レバレッジ · 上限B", "杠杆 · 最高B", "Leverage · maks B"))
    add("KR 타일 종목명 크게·코드 작게 · 등급변동 KR 이름 · 레버리지 · 최대 B 배지 1개 통합(5개국어)",
        tile_kr_ok and lev_label_ok,
        f"tile KR {'OK' if tile_kr_ok else 'FAIL'} · 배지 라벨 5개국어 {'OK' if lev_label_ok else 'FAIL'}")
    dup_theme, multi_lev, kr_code = [], [], []
    for s in markets["KR"]["stocks"]:
        pf = os.path.join(ETF, "kr", s["ticker"], "index.html")
        if not os.path.exists(pf):
            continue
        tx = open(pf, encoding="utf-8").read()
        if 'class="badge theme"' in tx and U.CATEGORY_LABELS[s["cat"]]["ko"] == U.GROUP_LABELS[s["group"]]["ko"]:
            dup_theme.append(s["ticker"])
        if tx.count('class="badge leverage_') > 1 or 'class="badge captured"' in tx:
            multi_lev.append(s["ticker"])
        if f'class="card-subname card-code">{s["ticker"]}<' not in tx or 'class="card-name kr"' not in tx:
            kr_code.append(s["ticker"])
    add("상세 카드 KR 종목명 크게·종목코드 작게 · 배지 중복 제거(그룹=카테고리 1개 · 레버리지 배지 1개)",
        not dup_theme and not multi_lev and not kr_code,
        f"KR {len(markets['KR']['stocks'])} · 중복테마 {len(dup_theme)} · 다중레버리지 {len(multi_lev)} · 코드불일치 {len(kr_code)}")
    rb_css_ok = all(x in css_t for x in (".rb-nowcap", ".tile-card .tk-name", ".card-code", ".card-name.kr"))
    add("레인지 바 새 구조 CSS (트랙 위 .rb-nowcap 현재가 알약 · 라벨 3개) · KR 타일/상세 스타일", rb_css_ok,
        ".rb-nowcap · .tk-name · .card-code · .card-name.kr " + ("OK" if rb_css_ok else "FAIL"))

    ok = all(c[1] for c in checks)
    return ok, checks


if __name__ == "__main__":
    build()
