#!/usr/bin/env python3
"""StockTier Global — 동종업종 · ETF 비교 (/compare/ + 인기 VS 정적 SEO 페이지 24종).

생성 산출물
  site/compare/index.html                 인터랙티브 비교 허브 (검색·프리셋·최대 3종목·?a=US:SPY&b=US:QQQ)
  site/compare/{slug}/index.html          인기 VS 정적 SEO 페이지 24종 (SPY vs QQQ, NVDA vs MU, 005930 vs 000660 …)
  site/data/compare_data.json             허브용 경량 데이터셋 (주식 643 + ETF 535 = 1,178종목)
  site/data/compare_pages.json            정적 페이지 URL 매니페스트 (sitemap.xml 자동 포함용)
  site/data/i18n/compare.json             허브 언어팩 (ko·ja·zh·id)
  site/data/i18n/compare-{slug}.json      정적 페이지 언어팩 (ko·ja·zh·id)

빌드 파이프라인 연동
  build_seo.build() 안에서 호출되고(run.py --market … → build_seo.build()), sitemap.xml 에
  /compare/ + 정적 24 URL 이 자동 포함된다. 매일 최신 종가·등급·한줄평으로 다시 생성된다.

사용법
  python3 stocktier/src/build_compare.py
"""
from __future__ import annotations

import datetime
import html as H
import json
import os
import re
import shutil
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import langsplit  # noqa: E402
import oneliner  # noqa: E402
from ga4 import GA4_BLOCK, has_single_ga4  # noqa: E402
from adsense import ADSENSE_BLOCK, ADSENSE_CLIENT, has_single_adsense  # noqa: E402

SITE = os.path.join(ROOT, "site")
CMP_DIR = os.path.join(SITE, "compare")
DATA_DIR = os.path.join(SITE, "data")
I18N_DIR = os.path.join(DATA_DIR, "i18n")
ETF_DATA = os.path.join(SITE, "etf", "data")
GLOBAL_JSON = os.path.join(DATA_DIR, "global_latest.json")
COMPARE_DATA_JSON = os.path.join(DATA_DIR, "compare_data.json")
COMPARE_MANIFEST_JSON = os.path.join(DATA_DIR, "compare_pages.json")

DOMAIN = "https://stocktierglobal.com"
LANGS = ("ko", "en", "ja", "zh", "id")
AXIS_KEYS = ("trend", "rs", "flow", "mom", "val")

THEME_EARLY = ("<script>(function(){try{var t=localStorage.getItem('stg_theme');"
               "var d=document.documentElement.getAttribute('data-theme-default')||'light';"
               "document.documentElement.setAttribute('data-theme',(t==='light'||t==='dark')?t:d);}catch(e){}})();</script>")

FAVICON = ('<link rel="icon" href="/favicon.ico?v=2" sizes="any">\n'
           '<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png?v=2">\n'
           '<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png?v=2">\n'
           '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png?v=2">\n'
           '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2">\n'
           '<link rel="manifest" href="/manifest.webmanifest?v=2">')

# 인기 검색 VS 정적 SEO 페이지 18종 — 전부 실제 유니버스(주식 643 · ETF 535)에 존재하는 티커만 사용
#   한국(KR) 7쌍(종목명 표시) + 미국(US) 11쌍(2열 인기 카드가 꽉 차도록 짝수 18쌍)
PAIRS = [
    # --- 미국 주식 5쌍 (US 먼저) ---
    ("US:NVDA", "US:MU"),        # 1
    ("US:AAPL", "US:MSFT"),      # 2
    ("US:AMZN", "US:GOOGL"),     # 3
    ("US:TSLA", "US:RIVN"),      # 4
    ("US:MA", "US:V"),           # 5
    # --- 미국 ETF 6쌍 ---
    ("US:SPY", "US:QQQ"),        # 6
    ("US:VOO", "US:VTI"),        # 7
    ("US:SCHD", "US:JEPI"),      # 8
    ("US:TQQQ", "US:SOXL"),      # 9
    ("US:SMH", "US:SOXX"),       # 10
    ("US:GLD", "US:SLV"),        # 11
    # --- 한국 주식 5쌍 (종목코드가 아닌 종목명으로 노출) ---
    ("KR:005930", "KR:000660"),  # 12 삼성전자 vs SK하이닉스
    ("KR:005380", "KR:000270"),  # 13 현대차 vs 기아
    ("KR:035420", "KR:035720"),  # 14 NAVER vs 카카오
    ("KR:034020", "KR:267260"),  # 15 두산에너빌리티 vs HD현대일렉트릭
    ("KR:012450", "KR:079550"),  # 16 한화에어로스페이스 vs LIG디펜스앤에어로스페이스
    # --- 한국 ETF 1쌍 ---
    ("KR:069500", "KR:360750"),  # 17 KODEX 200 vs TIGER 미국S&P500 (ETF)
    # --- 한국 주식 1쌍 (인기 카드 짝수 18쌍) ---
    ("KR:105560", "KR:055550"),  # 18 KB금융 vs 신한지주
]

# 빠른 프리셋 버튼 — 미국 대표 4개 먼저 + 한국 대표 3개(종목명)
PRESETS = [
    ("US:SPY", "US:QQQ"),
    ("US:NVDA", "US:MU"),
    ("US:SCHD", "US:JEPI"),
    ("US:AAPL", "US:MSFT"),
    ("KR:005930", "KR:000660"),
    ("KR:005380", "KR:000270"),
    ("KR:035420", "KR:035720"),
]
DEFAULT_PAIR = ("US:SPY", "US:QQQ")

# ---------------------------------------------------------------------------
# 공통 텍스트 (5개국어)
# ---------------------------------------------------------------------------


def L(ko, en, ja, zh, id_):
    return {"ko": ko, "en": en, "ja": ja, "zh": zh, "id": id_}


MARKET_NAMES = {
    "US": L("미국", "United States", "米国", "美国", "Amerika Serikat"),
    "KR": L("한국", "Korea", "韓国", "韩国", "Korea"),
    "JP": L("일본", "Japan", "日本", "日本", "Jepang"),
    "HK": L("홍콩/중국", "Hong Kong / China", "香港・中国", "香港/中国", "Hong Kong / Tiongkok"),
    "TW": L("대만", "Taiwan", "台湾", "台湾", "Taiwan"),
    "IN": L("인도", "India", "インド", "印度", "India"),
    "CA": L("캐나다", "Canada", "カナダ", "加拿大", "Kanada"),
    "AU": L("호주", "Australia", "オーストラリア", "澳大利亚", "Australia"),
    "EU": L("유럽", "Europe", "欧州", "欧洲", "Eropa"),
    "ID": L("인도네시아", "Indonesia", "インドネシア", "印度尼西亚", "Indonesia"),
}
TYPE_NAMES = {
    "stock": L("주식", "Stock", "株式", "股票", "Saham"),
    "etf": L("ETF", "ETF", "ETF", "ETF", "ETF"),
}
AXIS_LABELS = {
    "trend": L("추세·위치", "Trend & position", "トレンド・位置", "趋势·位置", "Tren & posisi"),
    "rs": L("상대강도 (지수 대비)", "Relative strength vs index", "相対強度（指数比）", "相对强度（对比指数）", "Kekuatan relatif vs indeks"),
    "flow": L("수급·거래량", "Volume & flow", "需給・出来高", "资金·成交量", "Volume & aliran"),
    "mom": L("모멘텀", "Momentum", "モメンタム", "动量", "Momentum"),
    "val": L("가치", "Valuation", "バリュエーション", "估值", "Valuasi"),
}
SIZE_LABEL_STOCK = L("시가총액", "Market cap", "時価総額", "市值", "Kapitalisasi pasar")
SIZE_LABEL_ETF = L("순자산 (AUM)", "Net assets (AUM)", "純資産 (AUM)", "净资产 (AUM)", "Aset bersih (AUM)")
SIZE_LABEL_MIXED = L("시가총액 / 순자산", "Market cap / AUM", "時価総額 / 純資産", "市值 / 净资产", "Kapitalisasi / AUM")

LBL_TIER = L("종합 등급", "Tier", "総合格付", "综合等级", "Tier")
LBL_SCORE = L("종합 점수", "Score", "総合スコア", "综合评分", "Skor")
LBL_PRICE = L("현재가", "Price", "現在値", "现价", "Harga")
LBL_SUPPORT = L("지지 참고대", "Support zone", "サポート参考帯", "支撑参考区", "Zona support")
LBL_EXIT = L("하방 이탈", "Downside ref", "下値参考", "下行参考", "Referensi bawah")
# 상단 저항 = 목표가가 아니라 기준가 +10% 고정 참조선(상세 페이지의 '상단 저항 참고선'과 같은 뜻).
# 모바일 2열 카드(라벨 폭 390px에서 ~104px · 원화 가격이면 ~86px)에 한 줄로 들어가는 길이로 맞춘다.
LBL_RES = L("저항 +10%", "Resistance +10%", "上値抵抗 +10%", "上方阻力 +10%", "Resistance +10%")
LBL_ASOF = L("기준일", "As of", "基準日", "基准日", "Per tanggal")
LBL_FEE = L("운용보수", "Expense ratio", "経費率", "费率", "Beban pengelolaan")
LBL_DIV = L("배당수익률", "Dividend yield", "配当利回り", "股息率", "Imbal hasil dividen")
LBL_VIEW_DETAIL = L("상세 페이지 보기 ↗", "View detail page ↗", "詳細ページを見る ↗", "查看详情页 ↗", "Lihat halaman detail ↗")
LBL_ONE_LINER = L("한 줄평", "One-liner", "ひとこと評価", "一句话点评", "Ringkasan singkat")

# 검색 입력 placeholder — 모바일 2열 입력칸(390px에서 글자 폭 ~116px, 360px에서 ~101px)에 잘리지 않는 길이.
# (compare.js 의 DICT[...].placeholder 와 같은 값 — 빌드 가드가 둘을 대조한다)
CMP_PLACEHOLDER = L("종목·티커 검색", "Ticker / name", "ティッカー", "代码·名称", "Ticker / nama")

HUB_TEXTS = {
    "title": L("주식·ETF 비교 — 종목·ETF 나란히 비교 | StockTier Global",
               "Compare Stocks & ETFs Side by Side — Tier, Score & 5 Axes | StockTier Global",
               "株式・ETF 比較 — 格付・スコア・5軸を並べて比較 | StockTier Global",
               "股票·ETF 对比 — 等级·评分·五大轴并排比较 | StockTier Global",
               "Bandingkan Saham & ETF — Tier, Skor & 5 Sumbu Berdampingan | StockTier Global"),
    "desc": L("{stocks}개 주식과 {etfs}개 ETF({mkts}개 시장) 중 2~3종목을 골라 나란히 비교하세요. 종합 등급(S/A/B/C)·점수·한 줄평·TrendFlow 5대 축·지지 참고대·하방 이탈·상단 저항·시가총액/순자산을 한 화면에서 봅니다.",
               "Compare any two or three of {stocks} stocks and {etfs} ETFs across {mkts} markets. Tier (S/A/B/C), score, one-liner, five TrendFlow axes, support zone, downside reference, resistance and market cap / net assets on one screen.",
               "{mkts}市場・{stocks}銘柄の株式と{etfs}本のETFから2〜3銘柄を選んで並べて比較。総合格付(S/A/B/C)・スコア・ひとこと評価・TrendFlow 5軸・サポート参考帯・下値参考・上値抵抗・時価総額/純資産を一画面で。",
               "在{mkts}个市场{stocks}只股票与{etfs}只ETF中任选2~3只并排对比：综合等级(S/A/B/C)、评分、一句话点评、TrendFlow五大轴、支撑参考区、下行参考、上方阻力与市值/净资产，一屏看全。",
               "Bandingkan dua atau tiga dari {stocks} saham dan {etfs} ETF di {mkts} pasar: tier (S/A/B/C), skor, ringkasan singkat, lima sumbu TrendFlow, zona support, referensi bawah, resistance, dan kapitalisasi/aset bersih dalam satu layar."),
    "h1": L("주식·ETF 나란히 비교", "Compare stocks & ETFs head-to-head", "株式・ETFを並べて比較", "股票·ETF 并排对比", "Bandingkan saham & ETF berdampingan"),
    "lead": L("티커나 종목명(예: SPY, NVDA, 삼성전자)을 검색해 2종목(최대 3종목)을 고르면 등급·점수·5대 축·참고 가격대·규모를 한 화면에서 비교할 수 있습니다.",
              "Search by ticker or name (e.g. SPY, NVDA, AAPL) and pick two instruments — three if you like — to compare tier, score, the five TrendFlow axes, reference price levels and size on one screen.",
              "ティッカーや銘柄名（例：SPY、NVDA、AAPL）で検索し、2銘柄（最大3銘柄）を選ぶと、格付・スコア・5軸・参考価格帯・規模を一画面で比較できます。",
              "按代码或名称搜索（如 SPY、NVDA、AAPL），选择2只（最多3只）即可在同一屏幕对比等级、评分、五大轴、参考价位和规模。",
              "Cari dengan ticker atau nama (mis. SPY, NVDA, AAPL), lalu pilih dua — atau tiga — instrumen untuk membandingkan tier, skor, lima sumbu TrendFlow, level harga referensi, dan ukuran dalam satu layar."),
    "label_a": L("종목 A", "Stock / ETF A", "銘柄 A", "标的 A", "Saham / ETF A"),
    "label_b": L("종목 B", "Stock / ETF B", "銘柄 B", "标的 B", "Saham / ETF B"),
    "label_c": L("종목 C (선택)", "Third (optional)", "銘柄 C（任意）", "标的 C（可选）", "Ketiga (opsional)"),
    "swap": L("A와 B 맞바꾸기", "Swap A and B", "AとBを入れ替え", "交换A与B", "Tukar A dan B"),
    "add_c": L("+ 3번째 추가", "+ Add third", "+ 3件目を追加", "+ 添加第三个", "+ Tambah ketiga"),
    "remove_c": L("3번째 빼기", "Remove third", "3件目を外す", "移除第三个", "Hapus ketiga"),
    "copy": L("비교 링크 복사", "Copy Compare Link", "比較リンクをコピー", "复制对比链接", "Salin tautan perbandingan"),
    "presets": L("빠른 프리셋", "Quick presets", "クイックプリセット", "快速预设", "Preset cepat"),
    "popular": L("인기 비교", "Popular comparisons", "人気の比較", "热门对比", "Perbandingan populer"),
    "disclaimer": L("모든 등급·점수·참고 가격대는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. 최종 판단과 책임은 투자자 본인에게 있습니다.",
                   "All tiers, scores and reference levels are quantitative calculations from public market data — not trading recommendations or investment advice. Final decisions and responsibility rest with the investor.",
                   "すべての格付・スコア・参考価格帯は公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。",
                   "所有等级、评分与参考价位均为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。",
                   "Semua tier, skor, dan level referensi adalah perhitungan kuantitatif dari data pasar publik — bukan rekomendasi perdagangan atau nasihat investasi. Keputusan akhir ada pada investor."),
}

PAIR_TEXTS = {
    "crumb_home": L("StockTier Global", "StockTier Global", "StockTier Global", "StockTier Global", "StockTier Global"),
    "crumb_cmp": L("비교", "Compare", "比較", "对比", "Bandingkan"),
    "eyebrow_etf": L("ETF 비교", "ETF COMPARISON", "ETF 比較", "ETF 对比", "PERBANDINGAN ETF"),
    "eyebrow_stock": L("주식 비교", "STOCK COMPARISON", "株式 比較", "股票对比", "PERBANDINGAN SAHAM"),
    "title": L("{A} vs {B} 비교 — 등급·점수·5대 축·참고 가격대 | StockTier Global",
               "{A} vs {B} — Tier, Score & 5-Axis Comparison | StockTier Global",
               "{A} vs {B} 比較 — 格付・スコア・5軸・参考価格帯 | StockTier Global",
               "{A} vs {B} 对比 — 等级·评分·五大轴·参考价位 | StockTier Global",
               "{A} vs {B} — Perbandingan Tier, Skor & 5 Sumbu | StockTier Global"),
    "h2_cards": L("한눈에 보기", "At a glance", "ひと目でわかる要点", "一览", "Sekilas"),
    "h2_verdict": L("숫자로 본 비교", "What the numbers show", "数字で見る比較", "数字看对比", "Ringkasan angka"),
    "h2_table": L("항목별 정면 비교", "Head-to-head comparison", "項目別の比較", "逐项对比", "Perbandingan berdampingan"),
    "h2_axes": L("5대 축 점수 비교", "Five-axis score comparison", "5軸スコア比較", "五大轴评分对比", "Perbandingan skor lima sumbu"),
    "h2_read": L("이 비교를 읽는 법", "How to read this comparison", "この比較の読み方", "如何阅读此对比", "Cara membaca perbandingan ini"),
    "h2_faq": L("자주 묻는 질문", "Frequently asked questions", "よくある質問", "常见问题", "Pertanyaan umum"),
    "h2_related": L("함께 보면 좋은 비교", "Related comparisons", "関連比較", "相关对比", "Perbandingan terkait"),
    "th_metric": L("항목", "Metric", "項目", "项目", "Metrik"),
    "read": L("이 페이지는 두 종목의 공개 시세 기반 정량 수치를 같은 기준으로 나란히 놓은 것입니다. 등급(S·A·B·C)과 종합 점수(0~100)는 같은 v8 TrendFlow 엔진으로 매일 계산되며, 5대 축은 추세 위치·지수 대비 상대강도·수급(거래량)·모멘텀·가치 점수입니다. 지지 참고대·하방 이탈·상단 저항은 현재가와 변동성(ATR)·이동평균에서 산출한 참고 가격선이며 매매 지시가 아닙니다.",
                 "This page places the public-data quantitative figures of two instruments side by side on the same basis. Tiers (S·A·B·C) and the 0–100 score are recalculated daily with the same v8 TrendFlow engine; the five axes are trend position, relative strength vs the index, volume & flow, momentum and valuation. The support zone, downside reference and resistance are reference price lines derived from the close, volatility (ATR) and moving averages — not trade instructions.",
                 "このページは2銘柄の公開相場に基づく定量数値を同じ基準で並べたものです。格付（S・A・B・C）と総合スコア（0〜100）は同じ v8 TrendFlow エンジンで毎日再計算され、5軸はトレンド位置・指数比相対強度・需給（出来高）・モメンタム・バリュエーションのスコアです。サポート参考帯・下値参考・上値抵抗は現在値とボラティリティ（ATR）・移動平均から算出した参考価格線であり、売買指示ではありません。",
                 "本页将两只标的基于公开行情的量化数值放在同一标准下并排展示。等级（S·A·B·C）与综合评分（0~100）由同一套 v8 TrendFlow 引擎每日重算；五大轴为趋势位置、相对指数强度、资金（成交量）、动量与估值评分。支撑参考区、下行参考与上方阻力为按现价、波动率（ATR）与移动均线计算的参考价位，并非交易指令。",
                 "Halaman ini menempatkan angka kuantitatif berbasis data publik dari dua instrumen berdampingan dengan dasar yang sama. Tier (S·A·B·C) dan skor 0–100 dihitung ulang setiap hari dengan mesin v8 TrendFlow yang sama; lima sumbunya adalah posisi tren, kekuatan relatif vs indeks, volume & aliran, momentum, dan valuasi. Zona support, referensi bawah, dan resistance adalah garis harga referensi dari harga penutupan, volatilitas (ATR), dan rata-rata bergerak — bukan instruksi transaksi."),
    "cta_interactive": L("인터랙티브 비교에서 열기 ⇄", "Open in interactive compare ⇄", "インタラクティブ比較で開く ⇄", "在互动对比中打开 ⇄", "Buka di perbandingan interaktif ⇄"),
    "cta_hub": L("다른 종목·ETF와 비교하기 ⇄", "Compare other stocks & ETFs ⇄", "他の銘柄・ETFと比較する ⇄", "对比其他股票·ETF ⇄", "Bandingkan saham & ETF lain ⇄"),
    "table_note": L("참고 가격대는 지지 참고대(평균), 하방 이탈, 상단 저항 기준이며 기준일 종가로 계산됩니다. 점수·등급이 높은 쪽에 강조 표시가 붙습니다.",
                    "Reference levels show the support zone (average), downside reference and resistance, calculated from the base-date close. The higher figure in each score row is highlighted.",
                    "参考価格帯はサポート参考帯（平均）・下値参考・上値抵抗で、基準日の終値から算出されます。スコアが高い側に強調表示が付きます。",
                    "参考价位为支撑参考区（均值）、下行参考与上方阻力，按基准日收盘价计算。评分较高的一侧会加粗强调。",
                    "Level referensi menampilkan zona support (rata-rata), referensi bawah, dan resistance yang dihitung dari penutupan tanggal dasar. Angka skor yang lebih tinggi disorot."),
    "quiet": L("기준일 종가 기준 정량 계산 참고치 · 매매 추천·투자 자문 아님 · StockTier Global",
               "Quantitative reference from the base-date close · Not investment advice · StockTier Global",
               "基準日終値時点の定量的な参考値 · 投資助言ではありません · StockTier Global",
               "按基准日收盘计算的量化参考值 · 不构成投资建议 · StockTier Global",
               "Referensi kuantitatif dari penutupan tanggal dasar · Bukan nasihat investasi · StockTier Global"),
}


# ---------------------------------------------------------------------------
# 포맷 헬퍼
# ---------------------------------------------------------------------------

def e(v):
    return H.escape(str(v if v is not None else ""), quote=True)


def sp(d):
    """5개국어 <span data-lang> 묶음 (값은 이미 안전한 HTML 문자열)."""
    return "".join(f'<span data-lang="{lg}">{d[lg]}</span>' for lg in LANGS)


def sp_text(d):
    return sp({lg: e(d[lg]) for lg in LANGS})


def fmt_score(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "—"
    return str(int(f)) if f == int(f) else f"{f:.1f}"


def fmt_pct(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "—"
    return f"{f:+.2f}%"


SIZE_SYM = {
    "USD": "$", "KRW": "₩", "JPY": "¥", "HKD": "HK$", "TWD": "NT$", "INR": "₹",
    "CAD": "C$", "AUD": "A$", "IDR": "Rp ", "EUR": "€", "GBP": "£", "CHF": "CHF ",
    "DKK": "kr ", "SEK": "kr ", "NOK": "kr ",
}


def _size_west(v, sym):
    if v >= 1e12:
        return f"{sym}{v / 1e12:.2f}T"
    if v >= 1e9:
        return f"{sym}{v / 1e9:.2f}B"
    if v >= 1e6:
        return f"{sym}{v / 1e6:.1f}M"
    if v >= 1e3:
        return f"{sym}{v / 1e3:.1f}K"
    return f"{sym}{v:,.0f}"


def size_fmt(v, cur, lang):
    """시가총액/순자산 표기 — compare.js 의 fmtSize 와 같은 규칙(동/서양 단위)."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "—"
    if v <= 0:
        return "—"
    cur = cur or "USD"
    sym = SIZE_SYM.get(cur, cur + " ")
    if cur == "KRW" and lang in ("ko", "ja", "zh"):
        if lang == "ko":
            return f"{v / 1e12:,.2f}조 원" if v >= 1e12 else f"{v / 1e8:,.0f}억 원"
        if lang == "ja":
            return f"{v / 1e12:,.2f}兆ウォン" if v >= 1e12 else f"{v / 1e8:,.0f}億ウォン"
        return f"{v / 1e12:,.2f}万亿韩元" if v >= 1e12 else f"{v / 1e8:,.0f}亿韩元"
    if cur == "JPY" and lang in ("ko", "ja", "zh"):
        if lang == "ko":
            return f"{v / 1e12:,.2f}조 엔" if v >= 1e12 else f"{v / 1e8:,.0f}억 엔"
        if lang == "ja":
            return f"{v / 1e12:,.2f}兆円" if v >= 1e12 else f"{v / 1e8:,.0f}億円"
        return f"{v / 1e12:,.2f}万亿日元" if v >= 1e12 else f"{v / 1e8:,.0f}亿日元"
    return _size_west(v, sym)


def _bs():
    import build_seo as bs
    return bs


def price_by_lang(v, cur):
    bs = _bs()
    return {lg: bs.price_l(v, cur, lg) for lg in LANGS}


def fmt_price_plain(v, cur):
    return _bs().fmt_price(v, cur)


# ---------------------------------------------------------------------------
# 데이터 수집 — 주식 643 + ETF 535
# ---------------------------------------------------------------------------

def _load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _kr_en_names():
    try:
        import etf_build
        return dict(getattr(etf_build, "KR_EN_NAMES", {}) or {})
    except Exception:  # noqa: BLE001
        return {}


def collect_items(data):
    """주식(global_latest.json) + ETF(site/etf/data/*_latest.json) → 허브·정적 페이지 공용 view 리스트."""
    items = []
    kr_en = _kr_en_names()
    meta_mk = (data.get("meta") or {}).get("markets") or {}
    markets = data.get("markets") or {}
    order = (data.get("meta") or {}).get("market_order") or list(markets.keys())
    for mk in order:
        mkt = markets.get(mk) or {}
        stocks = mkt.get("stocks") or []
        mm = meta_mk.get(mk) or {}
        for s in stocks:
            tk = str(s.get("ticker") or "")
            if not tk:
                continue
            en = s.get("name_en") or s.get("name") or tk
            nm = {"ko": s.get("name_ko") or en, "en": en,
                  "ja": s.get("name_ja") or en, "zh": s.get("name_zh") or en, "id": s.get("name_id") or en}
            ol_key, _ol = oneliner.stock_one_liner(s)
            ax = _axes(s)
            lv = s.get("levels") or {}
            size = s.get("market_cap")
            items.append({
                "k": f"{mk}:{tk}", "mk": mk, "tk": tk, "ty": "stock",
                "nm": nm, "g": str(s.get("grade") or "C"), "s": _num(s.get("score")),
                "bd": s.get("base_date") or mm.get("base_date") or "", "px": _num(s.get("close")),
                "ch": _num(s.get("change_pct")), "cur": s.get("currency") or "USD",
                "dec": int(s.get("decimals") if s.get("decimals") is not None else 2),
                "ol": ol_key, "ax": ax,
                "lv": {"sup": _num(lv.get("support_avg")), "smin": _num(lv.get("support_min")),
                       "smax": _num(lv.get("support_max")), "res": _num(lv.get("resistance")),
                       "exit": _num(lv.get("exit"))},
                "sz": _num(size), "szc": s.get("currency") or "USD",
                "ex": s.get("exchange") or s.get("market") or "",
                "url": f"/{mk.lower()}/{tk}/",
                "er": None, "dy": None,
                "rk": s.get("rank"), "cnt": mm.get("count") or len(stocks),
            })
    # ETF 9개 시장
    for fn in sorted(os.listdir(ETF_DATA)):
        if not fn.endswith("_latest.json"):
            continue
        d = _load_json(os.path.join(ETF_DATA, fn))
        for it in (d.get("stocks") or []):
            mk = str(it.get("market") or fn.split("_")[0]).upper()
            tk = str(it.get("ticker") or "")
            if not tk:
                continue
            raw_name = it.get("name") or tk
            if mk == "KR":
                en = kr_en.get(tk, raw_name)
                nm = {"ko": raw_name, "en": en, "ja": en, "zh": en, "id": en}
            else:
                nm = {lg: raw_name for lg in LANGS}
            ol_key, _ol = oneliner.etf_one_liner(it)
            lv = it.get("levels") or {}
            rng = it.get("range") or {}
            items.append({
                "k": f"{mk}:{tk}", "mk": mk, "tk": tk, "ty": "etf",
                "nm": nm, "g": str(it.get("grade") or "C"), "s": _num(it.get("score")),
                "bd": it.get("base_date") or "", "px": _num(it.get("close")),
                "ch": _num(it.get("change_pct")), "cur": it.get("currency") or "USD",
                "dec": int(it.get("decimals") if it.get("decimals") is not None else 2),
                "ol": ol_key, "ax": _axes(it),
                "lv": {"sup": _num(lv.get("support_avg")), "smin": _num(lv.get("support_min")),
                       "smax": _num(lv.get("support_max")), "res": _num(lv.get("resistance")),
                       "exit": _num(lv.get("exit"))},
                "sz": _num(it.get("aum")), "szc": it.get("aum_currency") or it.get("currency") or "USD",
                "ex": it.get("market") or mk,
                "url": f"/etf/{mk.lower()}/{tk}/",
                "er": _num(it.get("expense_ratio")), "dy": _num(it.get("dividend_yield")),
                "rk": it.get("rank"), "cnt": (d.get("meta") or {}).get("count"),
                "sz_txt": it.get("aum_text"),
            })
    return items


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f:
        return None
    return f


def _axes(obj):
    m = {}
    for u in (obj.get("unified") or []):
        k = u.get("key")
        if k in AXIS_KEYS:
            v = _num(u.get("score"))
            if v is not None:
                m[k] = round(v, 1)
    return [m.get(k, 0.0) for k in AXIS_KEYS]


# ---------------------------------------------------------------------------
# 텍스트 조립 (정적 페이지)
# ---------------------------------------------------------------------------

def _size_label(va, vb):
    if va["ty"] == "etf" and vb["ty"] == "etf":
        return SIZE_LABEL_ETF
    if va["ty"] == "stock" and vb["ty"] == "stock":
        return SIZE_LABEL_STOCK
    return SIZE_LABEL_MIXED


def _type_label(v):
    return TYPE_NAMES[v["ty"]]


def _display_name(v):
    """제목·문장용 표시명: 한국(KR)은 종목명만, 그 외는 이미 티커가 포함되면 이름만 아니면 '이름(티커)'."""
    return {lg: (v["nm"][lg] if (v["mk"] == "KR" or v["tk"] in v["nm"][lg]) else f"{v['nm'][lg]} ({v['tk']})") for lg in LANGS}


def _is_kr_pair(va, vb):
    return va["mk"] == "KR" and vb["mk"] == "KR"


def pair_label(va, vb, lg="en"):
    """'A vs B' 표시 라벨 — 한국(KR) 쌍은 종목명(각 언어), 그 외는 티커."""
    if _is_kr_pair(va, vb):
        return f"{va['nm'][lg]} vs {vb['nm'][lg]}"
    return f"{va['tk']} vs {vb['tk']}"


def pair_label_spans(va, vb):
    """'A vs B' 5개국어 data-lang 스팬 — KR 종목은 종목명, 그 외는 고정 티커."""
    if _is_kr_pair(va, vb):
        return "".join(f'<span data-lang="{lg}">{e(pair_label(va, vb, lg))}</span>' for lg in LANGS)
    return e(f"{va['tk']} vs {vb['tk']}")


def pair_h1_html(va, vb):
    """H1 — KR 종목은 종목명(data-lang 5개국어), 그 외는 티커."""
    if _is_kr_pair(va, vb):
        a_sp = "".join(f'<span data-lang="{lg}">{e(va["nm"][lg])}</span>' for lg in LANGS)
        b_sp = "".join(f'<span data-lang="{lg}">{e(vb["nm"][lg])}</span>' for lg in LANGS)
        return f'{a_sp} <span class="cmp-vs-word">vs</span> {b_sp}'
    return f'{e(va["tk"])} <span class="cmp-vs-word">vs</span> {e(vb["tk"])}'


def disp_name(v, lg):
    """표시명 — 한국(KR) 종목·ETF 는 종목코드 대신 종목명, 그 외는 티커."""
    return v["nm"][lg] if v["mk"] == "KR" else v["tk"]


def disp_spans(v):
    if v["mk"] == "KR":
        return "".join(f'<span data-lang="{lg}">{e(v["nm"][lg])}</span>' for lg in LANGS)
    return e(v["tk"])


def _sub_disp(v):
    if v["mk"] == "KR":
        return "KRX" if v["ty"] == "etf" else (v.get("ex") or "KRX")
    return v["tk"]


def _card_meta_spans(v):
    sz_lab = SIZE_LABEL_ETF if v["ty"] == "etf" else SIZE_LABEL_STOCK
    sz = {lg: size_fmt(v["sz"], v["szc"], lg) for lg in LANGS}
    out = sp_text(sz_lab) + " " + sp_text(sz)
    if v["ty"] == "etf" and v.get("er") is not None:
        out += " · " + sp_text(LBL_FEE) + " " + e(f"{float(v['er']):.2f}%")
    bd_nb = (v.get("bd") or "—").replace("-", "\u2011")
    out += " · " + sp_text(LBL_ASOF) + " " + sp_text({lg: bd_nb for lg in LANGS})
    return out


def _pair_copy(va, vb):
    """두 종목의 정적 페이지용 5개국어 문장 묶음."""
    A, B = va["tk"], vb["tk"]
    krp = _is_kr_pair(va, vb)
    Al = {lg: (va["nm"][lg] if krp else A) for lg in LANGS}
    Bl = {lg: (vb["nm"][lg] if krp else B) for lg in LANGS}
    na, nb = _display_name(va), _display_name(vb)
    gA, gB = va["g"], vb["g"]
    sA, sB = fmt_score(va["s"]), fmt_score(vb["s"])
    d = round((va["s"] or 0) - (vb["s"] or 0), 1)
    Wl = {lg: (Al[lg] if d > 0 else (Bl[lg] if d < 0 else None)) for lg in LANGS} if d != 0 else None
    ad = abs(d)
    date_ = va["bd"] or vb["bd"] or ""
    supA, supB = price_by_lang(va["lv"]["sup"], va["cur"]), price_by_lang(vb["lv"]["sup"], vb["cur"])
    exitA, exitB = price_by_lang(va["lv"]["exit"], va["cur"]), price_by_lang(vb["lv"]["exit"], vb["cur"])
    resA, resB = price_by_lang(va["lv"]["res"], va["cur"]), price_by_lang(vb["lv"]["res"], vb["cur"])
    szA = {lg: size_fmt(va["sz"], va["szc"], lg) for lg in LANGS}
    szB = {lg: size_fmt(vb["sz"], vb["szc"], lg) for lg in LANGS}
    szLab = _size_label(va, vb)

    # 점수 문장
    if Wl is None:
        score_sent = L(
            f"종합 점수는 {Al['ko']} {sA}점, {Bl['ko']} {sB}점으로 같습니다.",
            f"{Al['en']} and {Bl['en']} both score {sA} pts.",
            f"総合スコアは {Al['ja']} {sA}点、{Bl['ja']} {sB}点で同じです。",
            f"综合评分 {Al['zh']} {sA}分、{Bl['zh']} {sB}分，相同。",
            f"Skor {Al['id']} {sA} poin dan {Bl['id']} {sB} poin, sama.")
    else:
        score_sent = L(
            f"종합 점수는 {Al['ko']} {sA}점, {Bl['ko']} {sB}점으로 {Wl['ko']}가 {ad}점 높습니다.",
            f"{Al['en']} scores {sA} pts vs {Bl['en']} {sB} pts — {Wl['en']} is higher by {ad}.",
            f"総合スコアは {Al['ja']} {sA}点、{Bl['ja']} {sB}点で、{Wl['ja']}が {ad}点高いです。",
            f"综合评分 {Al['zh']} {sA}分 vs {Bl['zh']} {sB}分，{Wl['zh']}高出 {ad} 分。",
            f"Skor {Al['id']} {sA} poin vs {Bl['id']} {sB} poin — {Wl['id']} lebih tinggi {ad} poin.")
    # 등급 문장
    if gA == gB:
        tier_sent = L(
            f"종합 등급은 둘 다 {gA}등급입니다.",
            f"Both sit in tier {gA}.",
            f"総合格付はどちらも {gA} 評価です。",
            f"综合等级均为 {gA} 级。",
            f"Keduanya berada di tier {gA}.")
    else:
        tier_sent = L(
            f"종합 등급은 {Al['ko']} {gA}등급, {Bl['ko']} {gB}등급입니다.",
            f"Tiers: {Al['en']} {gA}, {Bl['en']} {gB}.",
            f"総合格付は {Al['ja']} {gA}、{Bl['ja']} {gB} です。",
            f"综合等级：{Al['zh']} {gA} 级，{Bl['zh']} {gB} 级。",
            f"Tier: {Al['id']} {gA}, {Bl['id']} {gB}.")
    # 5대 축 문장
    na_win = sum(1 for i in range(5) if va["ax"][i] > vb["ax"][i])
    nb_win = sum(1 for i in range(5) if va["ax"][i] < vb["ax"][i])
    ties = 5 - na_win - nb_win
    gaps = [abs(va["ax"][i] - vb["ax"][i]) for i in range(5)]
    imax = max(range(5), key=lambda i: gaps[i])
    axis_key = AXIS_KEYS[imax]
    ax_lab = AXIS_LABELS[axis_key]
    ax_lead = L(
        f"5대 축 중 {Al['ko']}가 {na_win}개, {Bl['ko']}가 {nb_win}개에서 앞서고 {ties}개는 같습니다. 차이가 가장 큰 축은 {ax_lab['ko']}({fmt_score(va['ax'][imax])} vs {fmt_score(vb['ax'][imax])})입니다.",
        f"{Al['en']} leads {na_win} of 5 axes, {Bl['en']} leads {nb_win}, with {ties} tied. The widest gap is {ax_lab['en']} ({fmt_score(va['ax'][imax])} vs {fmt_score(vb['ax'][imax])}).",
        f"5軸のうち {Al['ja']} が {na_win}、{Bl['ja']} が {nb_win} で先行し、{ties} 軸は同等です。差が最も大きい軸は {ax_lab['ja']}（{fmt_score(va['ax'][imax])} vs {fmt_score(vb['ax'][imax])}）です。",
        f"五大轴中 {Al['zh']} 领先 {na_win} 轴，{Bl['zh']} 领先 {nb_win} 轴，另有 {ties} 轴持平。差距最大的轴是{ax_lab['zh']}（{fmt_score(va['ax'][imax])} vs {fmt_score(vb['ax'][imax])}）。",
        f"Dari 5 sumbu, {Al['id']} unggul {na_win}, {Bl['id']} unggul {nb_win}, {ties} sama. Selisih terbesar ada di {ax_lab['id']} ({fmt_score(va['ax'][imax])} vs {fmt_score(vb['ax'][imax])}).",
    )
    # 규모 문장
    size_sent = L(
        f"규모 — {szLab['ko']}: {Al['ko']} {szA['ko']}, {Bl['ko']} {szB['ko']}입니다.",
        f"Size — {szLab['en']}: {Al['en']} {szA['en']} vs {Bl['en']} {szB['en']}.",
        f"規模 — {szLab['ja']}: {Al['ja']} {szA['ja']}、{Bl['ja']} {szB['ja']}。",
        f"规模 — {szLab['zh']}：{Al['zh']} {szA['zh']} vs {Bl['zh']} {szB['zh']}。",
        f"Ukuran — {szLab['id']}: {Al['id']} {szA['id']} vs {Bl['id']} {szB['id']}.")

    # 제목·메타 설명
    title = {}
    for lg in LANGS:
        title[lg] = PAIR_TEXTS["title"][lg].format(A=Al[lg], B=Bl[lg])
    desc = {}
    date_en = va["bd"] or vb["bd"] or ""
    desc["ko"] = (f"{Al['ko']} vs {Bl['ko']} — {date_} 종가 기준 등급 {gA} vs {gB}, 점수 {sA} vs {sB}, TrendFlow 5대 축, "
                  f"지지 참고대 {supA['ko']} vs {supB['ko']}, 하방 이탈 {exitA['ko']} vs {exitB['ko']}, "
                  f"상단 저항 {resA['ko']} vs {resB['ko']}, {szLab['ko']} {szA['ko']} vs {szB['ko']}를 비교합니다.")
    desc["en"] = (f"{Al['en']} vs {Bl['en']} compared as of {date_en}: tier {gA} vs {gB}, score {sA} vs {sB}, five TrendFlow axes, "
                  f"support zone {supA['en']} vs {supB['en']}, downside reference {exitA['en']} vs {exitB['en']}, "
                  f"resistance {resA['en']} vs {resB['en']}, and {szLab['en']} {szA['en']} vs {szB['en']}.")
    desc["ja"] = (f"{Al['ja']} vs {Bl['ja']} を {date_} 終値基準で比較：格付 {gA} vs {gB}、スコア {sA} vs {sB}、TrendFlow 5軸、"
                  f"サポート参考帯 {supA['ja']} vs {supB['ja']}、下値参考 {exitA['ja']} vs {exitB['ja']}、"
                  f"上値抵抗 {resA['ja']} vs {resB['ja']}、{szLab['ja']} {szA['ja']} vs {szB['ja']}。")
    desc["zh"] = (f"{Al['zh']} vs {Bl['zh']}，按 {date_} 收盘对比：等级 {gA} vs {gB}、评分 {sA} vs {sB}、TrendFlow 五大轴、"
                  f"支撑参考区 {supA['zh']} vs {supB['zh']}、下行参考 {exitA['zh']} vs {exitB['zh']}、"
                  f"上方阻力 {resA['zh']} vs {resB['zh']}、{szLab['zh']} {szA['zh']} vs {szB['zh']}。")
    desc["id"] = (f"{Al['id']} vs {Bl['id']} per {date_}: tier {gA} vs {gB}, skor {sA} vs {sB}, lima sumbu TrendFlow, "
                  f"zona support {supA['id']} vs {supB['id']}, referensi bawah {exitA['id']} vs {exitB['id']}, "
                  f"resistance {resA['id']} vs {resB['id']}, dan {szLab['id']} {szA['id']} vs {szB['id']}.")
    # 리드 문장
    lead = L(
        f"{na['ko']}와 {nb['ko']}를 {date_} 종가 기준으로 나란히 비교합니다. 등급 {gA} vs {gB}, 점수 {sA} vs {sB}.",
        f"{na['en']} and {nb['en']} side by side, based on the {date_en} close. Tier {gA} vs {gB}, score {sA} vs {sB}.",
        f"{na['ja']}と{nb['ja']}を {date_} 終値基準で並べて比較します。格付 {gA} vs {gB}、スコア {sA} vs {sB}。",
        f"按 {date_} 收盘并排对比 {na['zh']} 与 {nb['zh']}。等级 {gA} vs {gB}，评分 {sA} vs {sB}。",
        f"{na['id']} dan {nb['id']} berdampingan berdasarkan penutupan {date_}. Tier {gA} vs {gB}, skor {sA} vs {sB}.")
    return {
        "title": title, "desc": desc, "lead": lead,
        "verdict": {"score": score_sent, "tier": tier_sent, "axes": ax_lead, "size": size_sent},
        "date": date_, "size_label": szLab,
    }


def _faq_qa(va, vb, copy):
    """정적 페이지 FAQ 4~5문항 (5개국어) + 영문 JSON-LD 용."""
    A, B = va["tk"], vb["tk"]
    krp = _is_kr_pair(va, vb)
    Al = {lg: (va["nm"][lg] if krp else A) for lg in LANGS}
    Bl = {lg: (vb["nm"][lg] if krp else B) for lg in LANGS}
    na, nb = _display_name(va), _display_name(vb)
    gA, gB = va["g"], vb["g"]
    sA, sB = fmt_score(va["s"]), fmt_score(vb["s"])
    date_ = copy["date"]
    qa = []

    # Q1 — 무엇을 비교하는 두 종목인가
    if va["ty"] == "etf" and vb["ty"] == "etf":
        what = L(
            f"{Al['ko']}({na['ko']})와 {Bl['ko']}({nb['ko']})는 둘 다 ETF입니다. {Al['ko']}는 {MARKET_NAMES[va['mk']]['ko']} 상장 ETF(순자산 {size_fmt(va['sz'], va['szc'], 'ko')}, 운용보수 {fmt_fee(va['er'], 'ko')}), {Bl['ko']}는 {MARKET_NAMES[vb['mk']]['ko']} 상장 ETF(순자산 {size_fmt(vb['sz'], vb['szc'], 'ko')}, 운용보수 {fmt_fee(vb['er'], 'ko')})입니다.",
            f"Both {Al['en']} ({na['en']}) and {Bl['en']} ({nb['en']}) are ETFs. {Al['en']} is a {MARKET_NAMES[va['mk']]['en']}-listed ETF (net assets {size_fmt(va['sz'], va['szc'], 'en')}, expense ratio {fmt_fee(va['er'], 'en')}); {Bl['en']} is a {MARKET_NAMES[vb['mk']]['en']}-listed ETF (net assets {size_fmt(vb['sz'], vb['szc'], 'en')}, expense ratio {fmt_fee(vb['er'], 'en')}).",
            f"{Al['ja']}（{na['ja']}）と {Bl['ja']}（{nb['ja']}）はどちらもETFです。{Al['ja']} は{MARKET_NAMES[va['mk']]['ja']}上場のETF（純資産 {size_fmt(va['sz'], va['szc'], 'ja')}、経費率 {fmt_fee(va['er'], 'ja')}）、{Bl['ja']} は{MARKET_NAMES[vb['mk']]['ja']}上場のETF（純資産 {size_fmt(vb['sz'], vb['szc'], 'ja')}、経費率 {fmt_fee(vb['er'], 'ja')}）です。",
            f"{Al['zh']}（{na['zh']}）与 {Bl['zh']}（{nb['zh']}）都是 ETF。{Al['zh']} 是{MARKET_NAMES[va['mk']]['zh']}上市 ETF（净资产 {size_fmt(va['sz'], va['szc'], 'zh')}，费率 {fmt_fee(va['er'], 'zh')}）；{Bl['zh']} 是{MARKET_NAMES[vb['mk']]['zh']}上市 ETF（净资产 {size_fmt(vb['sz'], vb['szc'], 'zh')}，费率 {fmt_fee(vb['er'], 'zh')}）。",
            f"{Al['id']} ({na['id']}) dan {Bl['id']} ({nb['id']}) keduanya ETF. {Al['id']} adalah ETF yang tercatat di {MARKET_NAMES[va['mk']]['id']} (aset bersih {size_fmt(va['sz'], va['szc'], 'id')}, beban pengelolaan {fmt_fee(va['er'], 'id')}); {Bl['id']} adalah ETF yang tercatat di {MARKET_NAMES[vb['mk']]['id']} (aset bersih {size_fmt(vb['sz'], vb['szc'], 'id')}, beban pengelolaan {fmt_fee(vb['er'], 'id')}).")
    else:
        what = L(
            f"{Al['ko']}({na['ko']})와 {Bl['ko']}({nb['ko']})는 {MARKET_NAMES[va['mk']]['ko']}·{MARKET_NAMES[vb['mk']]['ko']} 유니버스의 주식입니다. {Al['ko']} 시가총액 {size_fmt(va['sz'], va['szc'], 'ko')}, {Bl['ko']} 시가총액 {size_fmt(vb['sz'], vb['szc'], 'ko')}입니다.",
            f"{Al['en']} ({na['en']}) and {Bl['en']} ({nb['en']}) are stocks in the {MARKET_NAMES[va['mk']]['en']} and {MARKET_NAMES[vb['mk']]['en']} universe. Market cap: {Al['en']} {size_fmt(va['sz'], va['szc'], 'en')}, {Bl['en']} {size_fmt(vb['sz'], vb['szc'], 'en')}.",
            f"{Al['ja']}（{na['ja']}）と {Bl['ja']}（{nb['ja']}）は{MARKET_NAMES[va['mk']]['ja']}・{MARKET_NAMES[vb['mk']]['ja']}ユニバースの株式です。時価総額は {Al['ja']} {size_fmt(va['sz'], va['szc'], 'ja')}、{Bl['ja']} {size_fmt(vb['sz'], vb['szc'], 'ja')} です。",
            f"{Al['zh']}（{na['zh']}）与 {Bl['zh']}（{nb['zh']}）是{MARKET_NAMES[va['mk']]['zh']}·{MARKET_NAMES[vb['mk']]['zh']}股票池中的股票。市值：{Al['zh']} {size_fmt(va['sz'], va['szc'], 'zh')}，{Bl['zh']} {size_fmt(vb['sz'], vb['szc'], 'zh')}。",
            f"{Al['id']} ({na['id']}) dan {Bl['id']} ({nb['id']}) adalah saham di universe {MARKET_NAMES[va['mk']]['id']} dan {MARKET_NAMES[vb['mk']]['id']}. Kapitalisasi: {Al['id']} {size_fmt(va['sz'], va['szc'], 'id')}, {Bl['id']} {size_fmt(vb['sz'], vb['szc'], 'id')}.")
    qa.append((L(f"{Al['ko']}와 {Bl['ko']}는 어떤 대상인가요?", f"What are {Al['en']} and {Bl['en']}?", f"{Al['ja']} と {Bl['ja']} はどんな銘柄ですか？", f"{Al['zh']} 与 {Bl['zh']} 是什么标的？", f"Apa itu {Al['id']} dan {Bl['id']}?"), what))

    # Q2 — 등급·점수
    q2 = L(f"{Al['ko']}와 {Bl['ko']}의 현재 등급과 점수는 얼마인가요?",
           f"What are the current tier and score of {Al['en']} and {Bl['en']}?",
           f"{Al['ja']} と {Bl['ja']} の現在の格付とスコアは？",
           f"{Al['zh']} 与 {Bl['zh']} 当前的等级和评分是多少？",
           f"Berapa tier dan skor {Al['id']} dan {Bl['id']} saat ini?")
    a2 = L(f"{date_} 종가 기준 {Al['ko']}는 {gA}등급 {sA}점, {Bl['ko']}는 {gB}등급 {sB}점입니다. 등급은 같은 v8 TrendFlow 엔진의 0~100 점수를 시장·자산군 경계로 나눈 결과입니다.",
           f"As of the {date_} close, {Al['en']} is tier {gA} at {sA} pts and {Bl['en']} is tier {gB} at {sB} pts. Tiers are cut from the same v8 TrendFlow 0–100 score using market / asset-class thresholds.",
           f"{date_} 終値基準で {Al['ja']} は {gA} 評価 {sA} 点、{Bl['ja']} は {gB} 評価 {sB} 点です。格付は同じ v8 TrendFlow エンジンの 0〜100 スコアを市場・資産クラスの境界で区切ったものです。",
           f"按 {date_} 收盘，{Al['zh']} 为 {gA} 级 {sA} 分，{Bl['zh']} 为 {gB} 级 {sB} 分。等级由同一套 v8 TrendFlow 的 0~100 评分按市场/资产类别阈值划分。",
           f"Per penutupan {date_}, {Al['id']} tier {gA} dengan {sA} poin dan {Bl['id']} tier {gB} dengan {sB} poin. Tier dipotong dari skor v8 TrendFlow 0–100 yang sama dengan ambang per pasar / kelas aset.")
    qa.append((q2, a2))

    # Q3 — 5대 축
    q3 = L(f"5대 축(추세·상대강도·수급·모멘텀·가치)에서는 어느 쪽이 앞서나요?",
           f"Which one leads on the five axes (trend, relative strength, volume & flow, momentum, valuation)?",
           f"5軸（トレンド・相対強度・需給・モメンタム・バリュエーション）ではどちらが先行していますか？",
           f"在五大轴（趋势、相对强度、资金、动量、估值）上哪一方领先？",
           f"Siapa yang unggul pada lima sumbu (tren, kekuatan relatif, volume & aliran, momentum, valuasi)?")
    na_win = sum(1 for i in range(5) if va["ax"][i] > vb["ax"][i])
    nb_win = sum(1 for i in range(5) if va["ax"][i] < vb["ax"][i])
    ties = 5 - na_win - nb_win
    ax_pairs = " · ".join(f"{AXIS_LABELS[k]['en'].split(' (')[0]} {fmt_score(va['ax'][i])}/{fmt_score(vb['ax'][i])}" for i, k in enumerate(AXIS_KEYS))
    a3 = L(f"{Al['ko']}가 {na_win}개 축, {Bl['ko']}가 {nb_win}개 축에서 앞서고 {ties}개는 같습니다. 축별 점수({Al['ko']}/{Bl['ko']}): " + " · ".join(f"{AXIS_LABELS[k]['ko'].split(' (')[0]} {fmt_score(va['ax'][i])}/{fmt_score(vb['ax'][i])}" for i, k in enumerate(AXIS_KEYS)) + ".",
           f"{Al['en']} leads {na_win} axes, {Bl['en']} leads {nb_win}, with {ties} tied. Axis scores ({Al['en']}/{Bl['en']}): " + ax_pairs + ".",
           f"{Al['ja']} が {na_win} 軸、{Bl['ja']} が {nb_win} 軸で先行し、{ties} 軸は同等です。軸別スコア（{Al['ja']}/{Bl['ja']}）：" + " · ".join(f"{AXIS_LABELS[k]['ja'].split('（')[0]} {fmt_score(va['ax'][i])}/{fmt_score(vb['ax'][i])}" for i, k in enumerate(AXIS_KEYS)) + "。",
           f"{Al['zh']} 领先 {na_win} 轴，{Bl['zh']} 领先 {nb_win} 轴，{ties} 轴持平。各轴评分（{Al['zh']}/{Bl['zh']}）：" + " · ".join(f"{AXIS_LABELS[k]['zh'].split('（')[0]} {fmt_score(va['ax'][i])}/{fmt_score(vb['ax'][i])}" for i, k in enumerate(AXIS_KEYS)) + "。",
           f"{Al['id']} unggul {na_win} sumbu, {Bl['id']} unggul {nb_win}, {ties} sama. Skor per sumbu ({Al['id']}/{Bl['id']}): " + " · ".join(f"{AXIS_LABELS[k]['id'].split(' (')[0]} {fmt_score(va['ax'][i])}/{fmt_score(vb['ax'][i])}" for i, k in enumerate(AXIS_KEYS)) + ".")
    qa.append((q3, a3))

    # Q4 — 가격 참고대
    q4 = L(f"{Al['ko']}와 {Bl['ko']}의 지지 참고대·하방 이탈·상단 저항은 각각 얼마인가요?",
           f"What are the support zone, downside reference and resistance levels for {Al['en']} and {Bl['en']}?",
           f"{Al['ja']} と {Bl['ja']} のサポート参考帯・下値参考・上値抵抗はそれぞれいくらですか？",
           f"{Al['zh']} 与 {Bl['zh']} 的支撑参考区、下行参考和上方阻力分别是多少？",
           f"Berapa zona support, referensi bawah, dan resistance untuk {Al['id']} dan {Bl['id']}?")
    pA_sup, pB_sup = price_by_lang(va["lv"]["sup"], va["cur"]), price_by_lang(vb["lv"]["sup"], vb["cur"])
    pA_ex, pB_ex = price_by_lang(va["lv"]["exit"], va["cur"]), price_by_lang(vb["lv"]["exit"], vb["cur"])
    pA_res, pB_res = price_by_lang(va["lv"]["res"], va["cur"]), price_by_lang(vb["lv"]["res"], vb["cur"])
    a4 = L(f"{Al['ko']}는 지지 참고대 {pA_sup['ko']}, 하방 이탈 {pA_ex['ko']}, 상단 저항 {pA_res['ko']}이고, {Bl['ko']}는 지지 참고대 {pB_sup['ko']}, 하방 이탈 {pB_ex['ko']}, 상단 저항 {pB_res['ko']}입니다. 모두 기준일 종가와 변동성·이동평균에서 계산한 참고선입니다.",
           f"{Al['en']}: support zone {pA_sup['en']}, downside reference {pA_ex['en']}, resistance {pA_res['en']}. {Bl['en']}: support zone {pB_sup['en']}, downside reference {pB_ex['en']}, resistance {pB_res['en']}. All are reference lines computed from the base-date close, volatility and moving averages.",
           f"{Al['ja']} はサポート参考帯 {pA_sup['ja']}、下値参考 {pA_ex['ja']}、上値抵抗 {pA_res['ja']}、{Bl['ja']} はサポート参考帯 {pB_sup['ja']}、下値参考 {pB_ex['ja']}、上値抵抗 {pB_res['ja']} です。いずれも基準日の終値とボラティリティ・移動平均から計算した参考線です。",
           f"{Al['zh']}：支撑参考区 {pA_sup['zh']}、下行参考 {pA_ex['zh']}、上方阻力 {pA_res['zh']}；{Bl['zh']}：支撑参考区 {pB_sup['zh']}、下行参考 {pB_ex['zh']}、上方阻力 {pB_res['zh']}。均为按基准日收盘价、波动率与移动均线计算的参考线。",
           f"{Al['id']}: zona support {pA_sup['id']}, referensi bawah {pA_ex['id']}, resistance {pA_res['id']}. {Bl['id']}: zona support {pB_sup['id']}, referensi bawah {pB_ex['id']}, resistance {pB_res['id']}. Semua adalah garis referensi dari penutupan tanggal dasar, volatilitas, dan rata-rata bergerak.")
    qa.append((q4, a4))

    # Q5 — ETF 전용: 보수·배당
    if va["ty"] == "etf" and vb["ty"] == "etf" and (va.get("er") is not None or vb.get("er") is not None):
        q5 = L(f"{Al['ko']}와 {Bl['ko']}의 운용보수와 배당수익률은 어떻게 다른가요?",
               f"How do {Al['en']} and {Bl['en']} differ in expense ratio and dividend yield?",
               f"{Al['ja']} と {Bl['ja']} の経費率と配当利回りはどう違いますか？",
               f"{Al['zh']} 与 {Bl['zh']} 的费率和股息率有何不同？",
               f"Bagaimana perbedaan beban pengelolaan dan imbal hasil dividen {Al['id']} dan {Bl['id']}?")
        a5 = L(f"{Al['ko']}는 운용보수 {fmt_fee(va['er'], 'ko')}, 배당수익률 {fmt_yield(va['dy'], 'ko')}이고 {Bl['ko']}는 운용보수 {fmt_fee(vb['er'], 'ko')}, 배당수익률 {fmt_yield(vb['dy'], 'ko')}입니다.",
               f"{Al['en']}: expense ratio {fmt_fee(va['er'], 'en')}, dividend yield {fmt_yield(va['dy'], 'en')}. {Bl['en']}: expense ratio {fmt_fee(vb['er'], 'en')}, dividend yield {fmt_yield(vb['dy'], 'en')}.",
               f"{Al['ja']} は経費率 {fmt_fee(va['er'], 'ja')}、配当利回り {fmt_yield(va['dy'], 'ja')}、{Bl['ja']} は経費率 {fmt_fee(vb['er'], 'ja')}、配当利回り {fmt_yield(vb['dy'], 'ja')} です。",
               f"{Al['zh']}：费率 {fmt_fee(va['er'], 'zh')}，股息率 {fmt_yield(va['dy'], 'zh')}；{Bl['zh']}：费率 {fmt_fee(vb['er'], 'zh')}，股息率 {fmt_yield(vb['dy'], 'zh')}。",
               f"{Al['id']}: beban pengelolaan {fmt_fee(va['er'], 'id')}, imbal hasil dividen {fmt_yield(va['dy'], 'id')}. {Bl['id']}: beban pengelolaan {fmt_fee(vb['er'], 'id')}, imbal hasil dividen {fmt_yield(vb['dy'], 'id')}.")
        qa.append((q5, a5))
    return qa


def fmt_fee(v, lang):
    if v is None:
        return "—"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "—"
    s = f"{f:.2f}%"
    return s


def fmt_yield(v, lang):
    if v is None:
        return "—"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "—"
    return f"{f:.2f}%"


# ---------------------------------------------------------------------------
# HTML — 정적 VS 페이지
# ---------------------------------------------------------------------------

def _axis_chart_html(va, vb):
    """5대 축 점수 — 두 종목을 한 패널의 그룹 가로 막대로 비교 (범례 + 축 5행)."""
    legend = (f'<span class="cmp-axleg s0"><i aria-hidden="true"></i>{disp_spans(va)}</span>'
              f'<span class="cmp-axleg s1"><i aria-hidden="true"></i>{disp_spans(vb)}</span>')
    rows = []
    for i, k in enumerate(AXIS_KEYS):
        a_v, b_v = va["ax"][i], vb["ax"][i]
        wa, wb = max(2, min(100, a_v)), max(2, min(100, b_v))
        aw = " win" if a_v > b_v else ""
        bw = " win" if b_v > a_v else ""
        rows.append(
            f'    <div class="cmp-axrow">'
            f'<div class="cmp-axlab">{sp_text(AXIS_LABELS[k])}</div>'
            f'<div class="cmp-axbars">'
            f'<div class="cmp-axbar"><div class="cmp-axtrack"><span class="cmp-axfill s0{aw}" style="width:{wa}%"></span></div><b class="cmp-axnum{aw}">{fmt_score(a_v)}</b></div>'
            f'<div class="cmp-axbar"><div class="cmp-axtrack"><span class="cmp-axfill s1{bw}" style="width:{wb}%"></span></div><b class="cmp-axnum{bw}">{fmt_score(b_v)}</b></div>'
            f'</div></div>')
    return ('    <div class="cmp-axchart">\n'
            f'      <div class="cmp-axlegend">{legend}</div>\n'
            + "\n".join(rows) + '\n    </div>')


def _card_html(v):
    g = v["g"]
    ch = v["ch"]
    cls = "up" if (ch or 0) > 0 else ("down" if (ch or 0) < 0 else "flat")
    arrow = "▲" if (ch or 0) > 0 else ("▼" if (ch or 0) < 0 else "")
    px = price_by_lang(v["px"], v["cur"])
    sup = price_by_lang(v["lv"]["sup"], v["cur"])
    ex = price_by_lang(v["lv"]["exit"], v["cur"])
    res = price_by_lang(v["lv"]["res"], v["cur"])
    olt = oneliner.TEXTS.get(v["ol"]) or oneliner.TEXTS[oneliner.DEFAULT_KEY]
    olt5 = {lg: olt[lg] for lg in LANGS}
    return f'''    <article class="cmp-card g-{e(g)}">
      <div class="cmp-card-top">
        <div class="cmp-card-id">
          <div class="cmp-tags"><span class="badge brand">{sp_text(_type_label(v))}</span><span class="badge">{sp_text(MARKET_NAMES.get(v["mk"], MARKET_NAMES["US"]))}</span><span class="badge mono cmp-ex">{e(v["ex"])}</span></div>
          <h3 class="cmp-name">{sp_text(v["nm"])}</h3>
          <div class="cmp-ticker mono">{e(_sub_disp(v))}</div>
        </div>
        <div class="cmp-grade">
          <span class="grade lg {e(g)}">{e(g)}</span>
          <span class="cmp-score mono">{fmt_score(v["s"])}<small>/100</small></span>
        </div>
      </div>
      <div class="cmp-pxblock">
        <div class="cmp-price-row">
          <span class="cmp-px-k">{sp_text(LBL_PRICE)}</span>
          <span class="cmp-price mono">{sp_text(px)}</span>
          <span class="cmp-chg {cls}">{arrow} {sp_text({lg: fmt_pct(ch) for lg in LANGS})}</span>
        </div>
        <div class="cmp-lv-grid">
          <div class="cmp-lv"><span class="k">{sp_text(LBL_SUPPORT)}</span><b class="mono">{sp_text(sup)}</b></div>
          <div class="cmp-lv"><span class="k">{sp_text(LBL_EXIT)}</span><b class="mono">{sp_text(ex)}</b></div>
          <div class="cmp-lv"><span class="k">{sp_text(LBL_RES)}</span><b class="mono">{sp_text(res)}</b></div>
        </div>
      </div>
      <div class="onetake"><span class="ot-lab">{sp_text(LBL_ONE_LINER)}</span><p class="ot-text">{sp_text(olt5)}</p></div>
      <div class="cmp-card-meta">{_card_meta_spans(v)}</div>
      <a class="btn ghost cmp-detail" href="../..{e(v["url"])}">{sp_text(LBL_VIEW_DETAIL)}</a>
    </article>'''


def _row_axis(label, va, vb, a_val, b_val, fmt=fmt_score, win=True):
    a_txt = fmt(a_val) if fmt else a_val
    b_txt = fmt(b_val) if fmt else b_val
    a_s, b_s = str(a_val), str(b_val)
    wa = " win" if (win and isinstance(a_val, (int, float)) and isinstance(b_val, (int, float)) and a_val > b_val) else ""
    wb = " win" if (win and isinstance(a_val, (int, float)) and isinstance(b_val, (int, float)) and b_val > a_val) else ""
    return (f'<tr><th scope="row">{sp_text(label)}</th>'
            f'<td class="mono{wa}">{a_txt if isinstance(a_txt, str) else sp_text(a_txt)}</td>'
            f'<td class="mono{wb}">{b_txt if isinstance(b_txt, str) else sp_text(b_txt)}</td></tr>')


def pair_page(va, vb, slug, related, copy, qa):
    A, B = va["tk"], vb["tk"]
    canonical = f"{DOMAIN}/compare/{slug}/"
    i18n_key = re.sub(r"[^a-z0-9]+", "-", f"compare-{slug}").strip("-")
    type_eyebrow = PAIR_TEXTS["eyebrow_etf"] if (va["ty"] == "etf" and vb["ty"] == "etf") else (
        PAIR_TEXTS["eyebrow_stock"] if va["ty"] == "stock" and vb["ty"] == "stock" else None)
    eyebrow = type_eyebrow or L("종목 비교", "COMPARISON", "比較", "对比", "PERBANDINGAN")
    szLab = copy["size_label"]

    verdict_li = "".join(f"<li>{sp_text(copy['verdict'][k])}</li>" for k in ("score", "tier", "axes", "size"))

    faq_html = "\n".join(
        f'    <div class="cmp-faq-item"><h3 class="cmp-faq-q">{sp_text(q)}</h3><p class="cmp-faq-a">{sp_text(a)}</p></div>'
        for q, a in qa)

    rel_html = []
    for r in related[:6]:
        krp = r.get("va", {}).get("mk") == "KR" and r.get("vb", {}).get("mk") == "KR"
        if krp:
            bhtml = pair_label_spans(r["va"], r["vb"])
        else:
            bhtml = f'<span class="mono">{e(r["a"])} vs {e(r["b"])}</span>'
        rel_html.append(
            f'<a href="../{e(r["slug"])}/"><b>{bhtml}</b>'
            f'<span>{sp_text({lg: r["nm"][lg] for lg in LANGS})}</span></a>')
    related_block = "\n      ".join(rel_html)

    # JSON-LD
    ld_page = {
        "@context": "https://schema.org", "@type": "WebPage",
        "name": copy["title"]["en"], "description": copy["desc"]["en"], "url": canonical,
        "inLanguage": ["en", "ko", "ja", "zh", "id"], "dateModified": copy["date"],
        "isPartOf": {"@type": "WebSite", "name": "StockTier Global", "url": DOMAIN + "/"},
        "about": [{"@type": "Thing", "name": _display_name(va)["en"]}, {"@type": "Thing", "name": _display_name(vb)["en"]}],
    }
    bc = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Compare", "item": DOMAIN + "/compare/"},
            {"@type": "ListItem", "position": 3, "name": pair_label(va, vb, "en"), "item": canonical},
        ],
    }
    ld_faq = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q["en"], "acceptedAnswer": {"@type": "Answer", "text": a["en"]}} for q, a in qa[:4]],
    }

    doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light" data-theme-default="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5F2EB">
{THEME_EARLY}
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{e(copy["title"]["ko"])}" data-en="{e(copy["title"]["en"])}" data-ja="{e(copy["title"]["ja"])}" data-zh="{e(copy["title"]["zh"])}" data-id="{e(copy["title"]["id"])}">{e(copy["title"]["en"])}</title>
<meta name="description" content="{e(copy["desc"]["en"])}" data-ko="{e(copy["desc"]["ko"])}" data-en="{e(copy["desc"]["en"])}" data-ja="{e(copy["desc"]["ja"])}" data-zh="{e(copy["desc"]["zh"])}" data-id="{e(copy["desc"]["id"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="StockTier Global">
<meta property="og:title" content="{e(copy["title"]["en"])}">
<meta property="og:description" content="{e(copy["desc"]["en"])}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{DOMAIN}/og-cover.png?v=20261230">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{e(copy["title"]["en"])}">
<meta name="twitter:description" content="{e(copy["desc"]["en"])}">
<meta name="twitter:image" content="{DOMAIN}/og-cover.png?v=20261230">
{FAVICON}
<link rel="stylesheet" href="../../assets/site.css">
<link rel="stylesheet" href="../../assets/nav-drawer.css">
<link rel="stylesheet" href="../../compare/assets/compare.css">
<script src="../../assets/site.js" defer></script>
<script src="../../assets/nav-drawer.js" data-root="../../" data-surface="main" defer></script>
<script type="application/ld+json">{json.dumps(ld_page, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
</head>
<body>
{{HEADER}}
<main class="wrap cmp-page">
  <nav class="crumb" aria-label="Breadcrumb">
    <a href="../../index.html">StockTier Global</a><span aria-hidden="true">/</span>
    <a href="../">{sp_text(PAIR_TEXTS["crumb_cmp"])}</a><span aria-hidden="true">/</span>
    <span>{pair_label_spans(va, vb)}</span>
  </nav>

  <section class="cmp-hero">
    <div class="eyebrow">{sp_text(eyebrow)}</div>
    <h1>{pair_h1_html(va, vb)}</h1>
    <p class="lead">{sp_text(copy["lead"])}</p>
    <div class="meta-line"><span class="dot-live" aria-hidden="true"></span><b>{e(copy["date"])}</b> · {sp_text(LBL_ASOF)}</div>
  </section>

  <section class="cmp-cards" aria-label="At a glance">
{_card_html(va)}
    <div class="cmp-vs" aria-hidden="true">VS</div>
{_card_html(vb)}
  </section>

  <h2>{sp_text(PAIR_TEXTS["h2_verdict"])}</h2>
  <div class="callout brand cmp-verdict"><ul>{verdict_li}</ul></div>

  <h2>{sp_text(PAIR_TEXTS["h2_axes"])}</h2>
{_axis_chart_html(va, vb)}

  <h2>{sp_text(PAIR_TEXTS["h2_read"])}</h2>
  <p>{sp_text(PAIR_TEXTS["read"])}</p>

  <h2>{sp_text(PAIR_TEXTS["h2_faq"])}</h2>
  <div class="cmp-faq">
{faq_html}
  </div>

  <h2>{sp_text(PAIR_TEXTS["h2_related"])}</h2>
  <div class="rel-list cmp-rel">
      {related_block}
      <a href="../"><b>{sp_text(PAIR_TEXTS["cta_hub"])}</b></a>
  </div>

  <div class="cta-box">
    <a class="btn primary" href="../?a={e(va["k"])}&amp;b={e(vb["k"])}">{sp_text(PAIR_TEXTS["cta_interactive"])}</a>
    <div class="btn-row">
      <a class="btn ghost" href="../..{e(va["url"])}">{disp_spans(va)} {sp_text(LBL_VIEW_DETAIL)}</a>
      <a class="btn ghost" href="../..{e(vb["url"])}">{disp_spans(vb)} {sp_text(LBL_VIEW_DETAIL)}</a>
      <a class="btn ghost" href="../../methodology/">{sp_text(L("산출 방법론", "Methodology", "算定方法", "计算方法", "Metodologi"))}</a>
    </div>
  </div>
  <p class="quiet cmp-quiet">{sp_text(PAIR_TEXTS["quiet"])}</p>
</main>
{{FOOTER}}
</body>
</html>
'''
    return doc, i18n_key, canonical


# ---------------------------------------------------------------------------
# HTML — 인터랙티브 허브 /compare/
# ---------------------------------------------------------------------------

def hub_page(data, items, pair_rows):
    total_stocks = sum(1 for it in items if it["ty"] == "stock")
    total_etfs = sum(1 for it in items if it["ty"] == "etf")
    # 표기 기준 수는 유니버스 전체(주식 643 · ETF 535) — 당일 일시 누락 종목이 있어도 메타 문구는 기준 수로 고정
    try:
        import etf_universe as _EU
        canon_etfs = _EU.total_expected()
    except Exception:  # noqa: BLE001
        canon_etfs = 535
    total_etfs = max(total_etfs, canon_etfs)
    mkts = len({it["mk"] for it in items})
    params = {"stocks": total_stocks, "etfs": total_etfs, "mkts": mkts}
    title = {lg: HUB_TEXTS["title"][lg] for lg in LANGS}
    desc = {lg: HUB_TEXTS["desc"][lg].format(**params) for lg in LANGS}
    lead = {lg: HUB_TEXTS["lead"][lg] for lg in LANGS}
    canonical = f"{DOMAIN}/compare/"

    preset_btns = []
    for a_k, b_k in PRESETS:
        ia = next((it for it in items if it["k"] == a_k), None)
        ib = next((it for it in items if it["k"] == b_k), None)
        if not ia or not ib:
            continue
        if ia["mk"] == "KR" and ib["mk"] == "KR":
            # 한국 종목은 종목코드 대신 종목명(5개국어 스팬 — 한국어 모드에서 한국 종목명으로 표시)
            label = "".join(f'<span data-lang="{lg}">{e(pair_label(ia, ib, lg))}</span>' for lg in LANGS)
            cls = "cmp-preset cmp-preset-kr cmp-kr-only"
        else:
            label = e(f"{ia['tk']} vs {ib['tk']}")
            cls = "cmp-preset"
        preset_btns.append(f'<button type="button" class="{cls}" data-a="{e(a_k)}" data-b="{e(b_k)}">{label}</button>')

    pop_links = []
    for r in pair_rows:
        a, b = r["va"], r["vb"]
        # 한국 비교는 DOM·정적 HTML 에는 그대로 두고(정적 URL·KO 언어팩·SEO 유지) 화면에는 KO 에서만 보인다
        krp = (a["mk"] == "KR" or b["mk"] == "KR")
        bcls = "" if krp else ' class="mono"'
        acls = "cmp-pop-item cmp-kr-only" if krp else "cmp-pop-item"
        sub = f'{sp_text(TYPE_NAMES[a["ty"]])} · {sp_text(MARKET_NAMES.get(a["mk"], MARKET_NAMES["US"]))}'
        pop_links.append(
            f'<a class="{acls}" href="{e(r["slug"])}/"><b{bcls}>{pair_label_spans(a, b)}</b>'
            f'<span class="cmp-pop-sub">{sub}</span></a>')

    boot = {
        "olLabel": oneliner.LABEL,
        "olTexts": oneliner.TEXTS,
        "market": MARKET_NAMES,
        "type": TYPE_NAMES,
        "dataUrl": "/data/compare_data.json",
        "default": {"a": DEFAULT_PAIR[0], "b": DEFAULT_PAIR[1]},
    }
    boot_json = json.dumps(boot, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    ld_page = {
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title["en"], "description": desc["en"], "url": canonical,
        "inLanguage": ["en", "ko", "ja", "zh", "id"],
        "isPartOf": {"@type": "WebSite", "name": "StockTier Global", "url": DOMAIN + "/"},
    }
    bc = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "Compare", "item": canonical},
        ],
    }
    # 구조화 데이터도 EN 기본 화면에 보이는 목록과 같게 US 쌍만 (한국 비교는 KO 전용 노출)
    ld_rows = [r for r in pair_rows if r["va"]["mk"] != "KR" and r["vb"]["mk"] != "KR"]
    ld_list = {
        "@context": "https://schema.org", "@type": "ItemList",
        "name": "Popular StockTier comparisons",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": pair_label(r["va"], r["vb"], "en"), "url": r["canonical"]}
            for i, r in enumerate(ld_rows)
        ],
    }

    doc = f'''<!DOCTYPE html>
<html lang="en" data-theme="light" data-theme-default="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5F2EB">
{THEME_EARLY}
{GA4_BLOCK}
{ADSENSE_BLOCK}
<title data-ko="{e(title["ko"])}" data-en="{e(title["en"])}" data-ja="{e(title["ja"])}" data-zh="{e(title["zh"])}" data-id="{e(title["id"])}">{e(title["en"])}</title>
<meta name="description" content="{e(desc["en"])}" data-ko="{e(desc["ko"])}" data-en="{e(desc["en"])}" data-ja="{e(desc["ja"])}" data-zh="{e(desc["zh"])}" data-id="{e(desc["id"])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="StockTier Global">
<meta property="og:title" content="{e(title["en"])}">
<meta property="og:description" content="{e(desc["en"])}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{DOMAIN}/og-cover.png?v=20261230">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta property="og:locale:alternate" content="ko_KR">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{e(title["en"])}">
<meta name="twitter:description" content="{e(desc["en"])}">
<meta name="twitter:image" content="{DOMAIN}/og-cover.png?v=20261230">
{FAVICON}
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/nav-drawer.css">
<link rel="stylesheet" href="/compare/assets/compare.css">
<script src="/assets/site.js" defer></script>
<script src="/assets/nav-drawer.js" data-root="/" data-surface="main" defer></script>
<script src="/compare/assets/compare.js" defer></script>
<script id="cmp-boot" type="application/json">{boot_json}</script>
<script type="application/ld+json">{json.dumps(ld_page, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(bc, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_list, ensure_ascii=False)}</script>
</head>
<body>
{{HEADER}}
<main class="wrap cmp-page cmp-hub">
  <section class="cmp-hero cmp-hero-hub">
    <div class="eyebrow">COMPARE · STOCKTIER GLOBAL</div>
    <h1>{sp_text(HUB_TEXTS["h1"])}</h1>
    <p class="lead">{sp_text(lead)}</p>
  </section>

  <section class="cmp-picker" aria-label="Compare picker">
    <div class="cmp-picker-row">
    <div class="cmp-slots">
      <div class="cmp-slot" data-slot="a">
        <label class="cmp-lab" for="cmpSearchA">{sp_text(HUB_TEXTS["label_a"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchA" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(CMP_PLACEHOLDER['en'])}" aria-label="Stock or ETF A">
          <div class="cmp-dd" id="cmpDdA" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipA"></div>
      </div>
      <button class="cmp-swap" id="cmpSwap" type="button" aria-label="Swap A and B" title="Swap">⇄</button>
      <div class="cmp-slot" data-slot="b">
        <label class="cmp-lab" for="cmpSearchB">{sp_text(HUB_TEXTS["label_b"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchB" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(CMP_PLACEHOLDER['en'])}" aria-label="Stock or ETF B">
          <div class="cmp-dd" id="cmpDdB" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipB"></div>
      </div>
      <div class="cmp-slot cmp-slot-c" id="cmpSlotC" hidden>
        <label class="cmp-lab" for="cmpSearchC">{sp_text(HUB_TEXTS["label_c"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchC" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{e(CMP_PLACEHOLDER['en'])}" aria-label="Stock or ETF C">
          <div class="cmp-dd" id="cmpDdC" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipC"></div>
      </div>
    </div>
    <div class="cmp-actions">
      <button class="btn ghost cmp-btn" id="cmpAddC" type="button">{sp_text(HUB_TEXTS["add_c"])}</button>
      <button class="btn primary cmp-btn" id="cmpCopy" type="button">{sp_text(HUB_TEXTS["copy"])}</button>
    </div>
    </div>
  </section>

  <section class="cmp-presets-wrap" aria-label="Quick presets">
    <div class="cmp-sec-k">{sp_text(HUB_TEXTS["presets"])}</div>
    <div class="cmp-presets" id="cmpPresets">
      {''.join(preset_btns)}
    </div>
  </section>

  <section id="cmpResult" class="cmp-result" aria-live="polite">
    <div class="cmp-loading">…</div>
  </section>

  <section class="cmp-popular" aria-label="Popular comparisons">
    <div class="cmp-sec-k">{sp_text(HUB_TEXTS["popular"])}</div>
    <div class="cmp-pop-grid">
      {chr(10).join(pop_links)}
    </div>
  </section>

  <p class="cmp-disc">{sp_text(HUB_TEXTS["disclaimer"])}</p>
</main>
{{FOOTER}}
</body>
</html>
'''
    return doc, "compare", canonical


# ---------------------------------------------------------------------------
# HTML — ETF 전용 인터랙티브 허브 /etf/compare/ (100% ETF · 미국 ETF 우선)
# ---------------------------------------------------------------------------

ETF_HUB_CANON = DOMAIN + "/etf/compare/"
ETF_COMPARE_DATA = os.path.join(ETF_DATA, "compare_etf_data.json")

# 인기 ETF 비교 — 미국 ETF 먼저, 한국 ETF 다음 (전부 etf_latest 에 실존하는 ETF)
ETF_PAIRS = [
    ("US:SPY", "US:QQQ"), ("US:VOO", "US:VTI"), ("US:SCHD", "US:VYM"), ("US:SMH", "US:SOXX"),
    ("US:TLT", "US:IEF"), ("US:JEPI", "US:JEPQ"), ("US:VUG", "US:SCHG"), ("US:DIA", "US:IWM"),
    ("KR:069500", "KR:102110"), ("KR:360750", "KR:133690"),
    ("KR:458730", "KR:446720"), ("KR:379800", "KR:360200"), ("KR:379810", "KR:367380"),
    ("KR:278530", "KR:102110"),  # KODEX 200TR vs TIGER 200 (인기 카드 짝수 14쌍)
]
ETF_PRESETS = [
    ("US:SPY", "US:QQQ"), ("US:VOO", "US:VTI"), ("US:SCHD", "US:VYM"),
    ("KR:069500", "KR:102110"), ("KR:360750", "KR:133690"), ("KR:458730", "KR:446720"),
]
ETF_DEFAULT_PAIR = ("US:SPY", "US:QQQ")

ETF_HUB_TEXTS = {
    "title": L("ETF 비교 — ETF 나란히 비교 | StockTier ETF",
               "Compare ETFs Side by Side — Tier, Score & 5 Axes | StockTier ETF",
               "ETF 比較 — 格付・スコア・5軸を並べて比較 | StockTier ETF",
               "ETF 对比 — 等级·评分·五大轴并排比较 | StockTier ETF",
               "Bandingkan ETF — Tier, Skor & 5 Sumbu Berdampingan | StockTier ETF"),
    "desc": L("미국·한국 등 9개국 ETF 중 2~3종을 골라 나란히 비교하세요. 종합 등급(S/A/B/C)·점수·한 줄평·TrendFlow 5대 축·지지 참고대·하방 이탈·상단 저항·순자산(AUM)을 한 화면에서 봅니다.",
              "Compare any two or three ETFs across nine markets. Tier (S/A/B/C), score, one-liner, five TrendFlow axes, support zone, downside reference, resistance and net assets (AUM) on one screen.",
              "9市場のETFから2〜3本を選んで並べて比較。総合格付(S/A/B/C)・スコア・ひとこと評価・TrendFlow 5軸・サポート参考帯・下値参考・上値抵抗・純資産(AUM)を一画面で。",
              "在九大市场ETF中任选2~3只并排对比：综合等级(S/A/B/C)、评分、一句话点评、TrendFlow五大轴、支撑参考区、下行参考、上方阻力与净资产(AUM)，一屏看全。",
              "Bandingkan dua atau tiga ETF dari sembilan pasar: tier (S/A/B/C), skor, ringkasan singkat, lima sumbu TrendFlow, zona support, referensi bawah, resistance, dan aset bersih (AUM) dalam satu layar."),
    "h1": L("ETF 나란히 비교", "Compare ETFs head-to-head", "ETFを並べて比較", "ETF 并排对比", "Bandingkan ETF berdampingan"),
    "lead": L("티커나 ETF명(예: SPY, QQQ, KODEX 200)을 검색해 2종목(최대 3종목)을 고르면 등급·점수·5대 축·참고 가격대·순자산을 한 화면에서 비교할 수 있습니다.",
              "Search by ticker or ETF name (e.g. SPY, QQQ, SCHD) and pick two — three if you like — to compare tier, score, the five TrendFlow axes, reference price levels and net assets on one screen.",
              "ティッカーやETF名（例：SPY、QQQ、SCHD）で検索し、2本（最大3本）を選ぶと、格付・スコア・5軸・参考価格帯・純資産を一画面で比較できます。",
              "按代码或ETF名称搜索（如 SPY、QQQ、SCHD），选择2只（最多3只）即可在同一屏幕对比等级、评分、五大轴、参考价位和净资产。",
              "Cari dengan ticker atau nama ETF (mis. SPY, QQQ, SCHD), lalu pilih dua — atau tiga — untuk membandingkan tier, skor, lima sumbu TrendFlow, level harga referensi, dan aset bersih dalam satu layar."),
    "label_a": L("ETF A", "ETF A", "ETF A", "ETF A", "ETF A"),
    "label_b": L("ETF B", "ETF B", "ETF B", "ETF B", "ETF B"),
    "label_c": L("ETF C (선택)", "ETF C (optional)", "ETF C（任意）", "ETF C（可选）", "ETF C (opsional)"),
    "presets": L("빠른 프리셋", "Quick presets", "クイックプリセット", "快速预设", "Preset cepat"),
    "popular": L("인기 ETF 비교", "Popular ETF comparisons", "人気のETF比較", "热门ETF对比", "Perbandingan ETF populer"),
    "crumb_cmp": L("ETF 비교", "ETF Compare", "ETF 比較", "ETF 对比", "Bandingkan ETF"),
    "placeholder": CMP_PLACEHOLDER,
    "pick_hint": L("위에서 두 ETF를 선택하면 나란히 비교합니다.", "Pick two ETFs above to compare.",
                   "上で2本のETFを選ぶと並べて比較します。", "选择上方两个ETF即可并排对比。",
                   "Pilih dua ETF di atas untuk membandingkan."),
    "aria_a": L("ETF A 검색", "Search ETF A", "ETF A を検索", "搜索ETF A", "Cari ETF A"),
    "aria_b": L("ETF B 검색", "Search ETF B", "ETF B を検索", "搜索ETF B", "Cari ETF B"),
    "aria_c": L("ETF C 검색", "Search ETF C", "ETF C を検索", "搜索ETF C", "Cari ETF C"),
    "disclaimer": L("모든 등급·점수·참고 가격대는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. ETF 등급은 자산군 내 상대 위치입니다. 최종 판단과 책임은 투자자 본인에게 있습니다.",
                    "All tiers, scores and reference levels are quantitative calculations from public market data — not trading recommendations or investment advice. ETF tiers are relative positions within an asset class. Final decisions and responsibility rest with the investor.",
                    "すべての格付・スコア・参考価格帯は公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。ETFの格付は資産クラス内の相対位置です。最終判断と責任は投資家ご本人にあります。",
                    "所有等级、评分与参考价位均为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。ETF等级为资产类别内的相对位置。最终判断与责任由投资者本人承担。",
                    "Semua tier, skor, dan level referensi adalah perhitungan kuantitatif dari data pasar publik — bukan rekomendasi perdagangan atau nasihat investasi. Tier ETF adalah posisi relatif di dalam kelas aset. Keputusan akhir ada pada investor."),
}


def etf_compare_dataset():
    """ETF 전용 비교 데이터셋 — collect_items({}) 는 글로벌 주식 없이 etf_latest 만 모은다."""
    items = [it for it in collect_items({}) if it["ty"] == "etf"]
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00")
    dataset = {
        "generated_at": now,
        "counts": {"etfs": len(items), "total": len(items)},
        "order": ["US", "KR", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"],
        "items": [
            {"k": it["k"], "mk": it["mk"], "tk": it["tk"], "ty": it["ty"], "nm": it["nm"],
             "g": it["g"], "s": it["s"], "bd": it["bd"], "px": it["px"], "ch": it["ch"],
             "cur": it["cur"], "dec": it["dec"], "ol": it["ol"], "ax": it["ax"],
             "lv": it["lv"], "sz": it["sz"], "szc": it["szc"], "ex": it["ex"],
             "url": it["url"], "er": it["er"], "dy": it["dy"]}
            for it in items
        ],
    }
    return items, dataset


def _etf_hub_parts(items):
    """ETF 허브의 프리셋·인기 비교 버튼 HTML 과 부트 객체."""
    by = {it["k"]: it for it in items}
    preset_btns = []
    for a_k, b_k in ETF_PRESETS:
        ia, ib = by.get(a_k), by.get(b_k)
        if not ia or not ib:
            continue
        if ia["mk"] == "KR" and ib["mk"] == "KR":
            label = "".join(f'<span data-lang="{lg}">{e(pair_label(ia, ib, lg))}</span>' for lg in LANGS)
            cls = "cmp-preset cmp-preset-kr cmp-kr-only"
        else:
            label = e(f"{ia['tk']} vs {ib['tk']}")
            cls = "cmp-preset"
        preset_btns.append(f'<button type="button" class="{cls}" data-a="{e(a_k)}" data-b="{e(b_k)}">{label}</button>')
    pop_links, valid_pairs = [], []
    for a_k, b_k in ETF_PAIRS:
        a, b = by.get(a_k), by.get(b_k)
        if not a or not b or a["ty"] != "etf" or b["ty"] != "etf":
            continue
        valid_pairs.append((a_k, b_k))
        # 한국 ETF 비교는 DOM 에는 두고(KO 언어팩 유지) 화면에는 KO 에서만 보인다
        krp = a["mk"] == "KR" or b["mk"] == "KR"
        bcls = "" if krp else ' class="mono"'
        acls = "cmp-pop-item cmp-kr-only" if krp else "cmp-pop-item"
        sub = f'{sp_text(TYPE_NAMES["etf"])} · {sp_text(MARKET_NAMES.get(a["mk"], MARKET_NAMES["US"]))}'
        pop_links.append(
            f'<a class="{acls}" href="?a={e(a_k)}&amp;b={e(b_k)}" data-a="{e(a_k)}" data-b="{e(b_k)}">'
            f'<b{bcls}>{pair_label_spans(a, b)}</b><span class="cmp-pop-sub">{sub}</span></a>')
    texts = {}
    for lg in LANGS:
        texts[lg] = {
            "placeholder": ETF_HUB_TEXTS["placeholder"][lg],
            "pick_hint": ETF_HUB_TEXTS["pick_hint"][lg],
            "aria_a": ETF_HUB_TEXTS["aria_a"][lg],
            "aria_b": ETF_HUB_TEXTS["aria_b"][lg],
            "aria_c": ETF_HUB_TEXTS["aria_c"][lg],
        }
    boot = {
        "olLabel": oneliner.LABEL, "olTexts": oneliner.TEXTS,
        "market": MARKET_NAMES, "type": TYPE_NAMES,
        "dataUrl": "/etf/data/compare_etf_data.json",
        "default": {"a": ETF_DEFAULT_PAIR[0], "b": ETF_DEFAULT_PAIR[1]},
        "kind": "etf", "texts": texts,
    }
    return preset_btns, pop_links, valid_pairs, boot


def build_etf_hub():
    """site/etf/compare/index.html + site/etf/data/compare_etf_data.json 생성 (멱등)."""
    import etf_build as EB
    items, dataset = etf_compare_dataset()
    os.makedirs(ETF_DATA, exist_ok=True)
    with open(ETF_COMPARE_DATA, "w", encoding="utf-8") as f:
        f.write(json.dumps(dataset, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))

    preset_btns, pop_links, valid_pairs, boot = _etf_hub_parts(items)
    boot_json = json.dumps(boot, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    title = ETF_HUB_TEXTS["title"]
    desc = ETF_HUB_TEXTS["desc"]
    en_title = title["en"]
    head = EB.head_html(en_title, desc["en"], ETF_HUB_CANON, EB.boot_obj(), og_title=en_title, og_desc=desc["en"],
                        page_type="website", i18n="compare")
    title_attr = " ".join(f'data-{lg}="{e(title[lg])}"' for lg in LANGS)
    head = re.sub(r"<title>.*?</title>", lambda _m: f"<title {title_attr}>{e(en_title)}</title>", head, count=1, flags=re.S)
    desc_attr = " ".join(f'data-{lg}="{e(desc[lg])}"' for lg in LANGS)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  lambda _m: f'<meta name="description" content="{e(desc["en"])}" {desc_attr}>', head, count=1)

    ld_page = {
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title["en"], "description": desc["en"], "url": ETF_HUB_CANON,
        "inLanguage": ["en", "ko", "ja", "zh", "id"], "dateModified": (dataset.get("generated_at") or "")[:10],
        "isPartOf": {"@type": "WebSite", "name": "StockTier ETF", "url": DOMAIN + "/etf/"},
    }
    bc = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "StockTier Global", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "StockTier ETF", "item": DOMAIN + "/etf/"},
            {"@type": "ListItem", "position": 3, "name": "ETF Compare", "item": ETF_HUB_CANON},
        ],
    }
    by = {it["k"]: it for it in items}
    # 구조화 데이터도 EN 기본 화면에 보이는 목록과 같게 US 쌍만 (한국 ETF 비교는 KO 전용 노출)
    ld_pairs = [(a_k, b_k) for (a_k, b_k) in valid_pairs
                if a_k in by and b_k in by and by[a_k]["mk"] != "KR" and by[b_k]["mk"] != "KR"]
    ld_list = {
        "@context": "https://schema.org", "@type": "ItemList",
        "name": "Popular StockTier ETF comparisons",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1,
             "name": pair_label(by[a_k], by[b_k], "en"), "url": f"{ETF_HUB_CANON}?a={a_k}&b={b_k}"}
            for i, (a_k, b_k) in enumerate(ld_pairs)
        ],
    }
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n'
                      for x in (ld_page, bc, ld_list))
    extra = ('<meta name="robots" content="index,follow,max-image-preview:large">\n'
             '<link rel="stylesheet" href="/compare/assets/compare.css">\n'
             '<link rel="stylesheet" href="/etf/assets/etf-compare.css">\n'
             '<script src="/compare/assets/compare.js" defer></script>\n'
             f'<script id="cmp-boot" type="application/json">{boot_json}</script>\n' + ld_html)
    head = head.replace("</head>", extra + "</head>", 1)

    ph_en = e(ETF_HUB_TEXTS["placeholder"]["en"])
    body_html = f"""<div class="app etf-cmp-app">
{EB.header_html(active="compare")}
<main class="cmp-page cmp-hub">
  <section class="cmp-hero cmp-hero-hub">
    <div class="eyebrow">ETF COMPARE · STOCKTIER ETF</div>
    <h1>{sp_text(ETF_HUB_TEXTS["h1"])}</h1>
    <p class="lead">{sp_text(ETF_HUB_TEXTS["lead"])}</p>
  </section>

  <section class="cmp-picker" aria-label="ETF compare picker">
    <div class="cmp-picker-row">
    <div class="cmp-slots">
      <div class="cmp-slot" data-slot="a">
        <label class="cmp-lab" for="cmpSearchA">{sp_text(ETF_HUB_TEXTS["label_a"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchA" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{ph_en}" aria-label="ETF A">
          <div class="cmp-dd" id="cmpDdA" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipA"></div>
      </div>
      <button class="cmp-swap" id="cmpSwap" type="button" aria-label="Swap A and B" title="Swap">⇄</button>
      <div class="cmp-slot" data-slot="b">
        <label class="cmp-lab" for="cmpSearchB">{sp_text(ETF_HUB_TEXTS["label_b"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchB" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{ph_en}" aria-label="ETF B">
          <div class="cmp-dd" id="cmpDdB" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipB"></div>
      </div>
      <div class="cmp-slot cmp-slot-c" id="cmpSlotC" hidden>
        <label class="cmp-lab" for="cmpSearchC">{sp_text(ETF_HUB_TEXTS["label_c"])}</label>
        <div class="cmp-search">
          <input id="cmpSearchC" class="cmp-input" type="search" inputmode="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{ph_en}" aria-label="ETF C">
          <div class="cmp-dd" id="cmpDdC" role="listbox" hidden></div>
        </div>
        <div class="cmp-chip" id="cmpChipC"></div>
      </div>
    </div>
    <div class="cmp-actions">
      <button class="btn ghost cmp-btn" id="cmpAddC" type="button">{sp_text(HUB_TEXTS["add_c"])}</button>
      <button class="btn primary cmp-btn" id="cmpCopy" type="button">{sp_text(HUB_TEXTS["copy"])}</button>
    </div>
    </div>
  </section>

  <section class="cmp-presets-wrap" aria-label="Quick presets">
    <div class="cmp-sec-k">{sp_text(ETF_HUB_TEXTS["presets"])}</div>
    <div class="cmp-presets" id="cmpPresets">
      {''.join(preset_btns)}
    </div>
  </section>

  <section id="cmpResult" class="cmp-result" aria-live="polite">
    <div class="cmp-loading">…</div>
  </section>

  <section class="cmp-popular" id="cmpPopular" aria-label="Popular ETF comparisons">
    <div class="cmp-sec-k">{sp_text(ETF_HUB_TEXTS["popular"])}</div>
    <div class="cmp-pop-grid" id="cmpPopGrid">
      {chr(10).join(pop_links)}
    </div>
  </section>

  <p class="cmp-disc">{sp_text(ETF_HUB_TEXTS["disclaimer"])}</p>
</main>
{EB.footer_html()}
</div>
</body>
</html>"""
    full, _st = EB.split_and_write(head + body_html, "compare")
    out_dir = os.path.join(SITE, "etf", "compare")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(full)
    print(f"  ETF Compare: /etf/compare/ · ETF {len(items)}종 · 인기 쌍 {len(valid_pairs)} · compare_etf_data.json {len(items)}종")
    return {"items": len(items), "pairs": valid_pairs, "path": os.path.join(out_dir, "index.html")}


def etf_hub_checks():
    """ETF 비교 허브(/etf/compare/) 검증 항목."""
    checks = []
    hp = os.path.join(SITE, "etf", "compare", "index.html")
    txt = open(hp, encoding="utf-8").read() if os.path.exists(hp) else ""
    try:
        ds = _load_json(ETF_COMPARE_DATA)
    except Exception:  # noqa: BLE001
        ds = {}
    items = ds.get("items") or []
    by = {it["k"]: it for it in items}
    src_etf = 0
    for fn in sorted(os.listdir(ETF_DATA)):
        if fn.endswith("_latest.json"):
            try:
                src_etf += len((_load_json(os.path.join(ETF_DATA, fn)) or {}).get("stocks") or [])
            except Exception:  # noqa: BLE001
                pass
    ga_ok = txt.count("googletagmanager.com/gtag/js?id=G-6FMZCMGSNY") == 1
    ads_ok = txt.count("adsbygoogle.js?client=ca-pub-5013525445530690") == 1
    checks.append(("ETF 비교 허브 /etf/compare/ 파일 · canonical · GA4·AdSense 1개 · compare.js/css · cmp-boot",
                   bool(txt) and f'<link rel="canonical" href="{ETF_HUB_CANON}">' in txt and ga_ok and ads_ok
                   and "/compare/assets/compare.js" in txt and "/compare/assets/compare.css" in txt and 'id="cmp-boot"' in txt
                   and 'dataUrl":"/etf/data/compare_etf_data.json' in txt and 'class="cmp-table"' not in txt,
                   f"{len(txt) / 1024:.1f} KB · canonical {'OK' if ETF_HUB_CANON in txt else 'FAIL'} · GA4 {'OK' if ga_ok else 'FAIL'} · AdSense {'OK' if ads_ok else 'FAIL'}"))
    all_etf = bool(items) and all(it.get("ty") == "etf" and str(it.get("url", "")).startswith("/etf/") for it in items)
    checks.append(("ETF 비교 데이터 100% ETF (주식 0 · compare_etf_data.json)",
                   all_etf and len(items) == src_etf and (ds.get("counts") or {}).get("etfs") == len(items),
                   f"ETF {len(items)} · 원본 {src_etf} · 주식 {sum(1 for it in items if it.get('ty') != 'etf')}"))
    pair_ok, pair_bad, order_ok = True, [], True
    seen_kr = False
    for a_k, b_k in ETF_PAIRS:
        a, b = by.get(a_k), by.get(b_k)
        if not a or not b or a.get("ty") != "etf" or b.get("ty") != "etf":
            pair_ok = False
            pair_bad.append(f"{a_k}/{b_k}")
            continue
        is_kr = a.get("mk") == "KR" or b.get("mk") == "KR"
        if is_kr:
            seen_kr = True
        elif seen_kr:
            order_ok = False
    pop_n = len(re.findall(r'class="cmp-pop-item\b', txt))
    us_pairs = [p for p in ETF_PAIRS if p[0].startswith("US:")]
    kr_pairs = [p for p in ETF_PAIRS if p[0].startswith("KR:")]
    checks.append(("ETF 인기 비교 100% 실존 ETF 쌍 · 미국 ETF 우선 → 한국 ETF 다음",
                   pair_ok and order_ok and pop_n == len(ETF_PAIRS) and len(us_pairs) >= 5 and len(kr_pairs) >= 3,
                   f"쌍 {len(ETF_PAIRS)} (US {len(us_pairs)} → KR {len(kr_pairs)}) · 링크 {pop_n}" + (f" · 누락/비ETF {pair_bad[:4]}" if pair_bad else "")))
    pack = {}
    try:
        with open(os.path.join(SITE, "etf", "data", "i18n", "compare.json"), encoding="utf-8") as f:
            pack = json.load(f)
    except Exception:  # noqa: BLE001
        pack = {}
    html_plain = H.unescape(txt)
    pack_txt = H.unescape(json.dumps(pack, ensure_ascii=False))

    def _vis(html_txt):
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_txt, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t)
        return H.unescape(t)
    hub_vis = _vis(txt)
    kr_pair_names_ok = True
    for a_k, b_k in kr_pairs:
        a, b = by.get(a_k), by.get(b_k)
        if not a or not b:
            kr_pair_names_ok = False
            continue
        for it in (a, b):
            if it["nm"]["en"] not in html_plain:
                kr_pair_names_ok = False
            if it["nm"]["ko"] not in pack_txt and it["nm"]["ko"] != it["nm"]["en"]:
                kr_pair_names_ok = False
            if it["nm"]["ko"] not in html_plain and it["nm"]["ko"] not in pack_txt:
                kr_pair_names_ok = False
    code_vis = [a_k.split(":")[1] for a_k, b_k in kr_pairs if a_k.split(":")[1] in hub_vis or b_k.split(":")[1] in hub_vis]
    kr_ok = (kr_pair_names_ok and "KODEX 200 vs TIGER 200" in html_plain
             and "TIGER US S&amp;P 500 vs TIGER US NASDAQ 100" in txt
             and "TIGER 미국S&amp;P500 vs TIGER 미국나스닥100" in json.dumps(pack, ensure_ascii=False)
             and "TIGER 미국배당다우존스 vs SOL 미국배당다우존스" in json.dumps(pack, ensure_ascii=False)
             and not code_vis)
    checks.append(("ETF 인기 비교 한국 ETF — 코드가 아닌 한글 ETF명(5개국어 언어팩)",
                   kr_ok and all(lg in _pack_langs(pack) for lg in ("ko", "ja", "zh", "id")),
                   f"KR 쌍 {len(kr_pairs)} · 언어팩 {len(pack)}키 · 보이는 코드 {len(code_vis)}"))
    epop_tags = re.findall(r'<a class="([^"]*\bcmp-pop-item\b[^"]*)"[^>]*>(.*?)</a>', txt, re.S)
    epre_tags = re.findall(r'<button[^>]*class="([^"]*\bcmp-preset\b[^"]*)"[^>]*>(.*?)</button>', txt, re.S)
    epop_bad = [t[0] for t in epop_tags if ("Korea" in t[1]) != ("cmp-kr-only" in t[0])]
    epre_bad = [t[0] for t in epre_tags if ("cmp-preset-kr" in t[0]) != ("cmp-kr-only" in t[0])]
    ecss = open(os.path.join(CMP_DIR, "assets", "compare.css"), encoding="utf-8").read()
    ekr_pop = sum(1 for t in epop_tags if "cmp-kr-only" in t[0])
    ekr_pre = sum(1 for t in epre_tags if "cmp-kr-only" in t[0])
    add_ok = ('html:not([lang="ko"]) .cmp-kr-only' in ecss and not epop_bad and not epre_bad
              and len(epop_tags) == len(ETF_PAIRS) and len(epre_tags) == len(ETF_PRESETS)
              and ekr_pop == len(kr_pairs) and ekr_pre == len([p for p in ETF_PRESETS if p[0].startswith("KR:")]))
    checks.append(("ETF 언어별 비교 노출 — EN(비-KO)=US 전용: 한국 ETF 인기 비교·프리셋은 cmp-kr-only(KO 에서만 표시)",
                   add_ok,
                   f"한국 인기 비교 {ekr_pop}/{len(epop_tags)}(미국 {len(epop_tags) - ekr_pop}) · 한국 프리셋 {ekr_pre}/{len(epre_tags)} · 불일치 {len(epop_bad)}/{len(epre_bad)}"))
    eph_ok = (f'placeholder="{e(ETF_HUB_TEXTS["placeholder"]["en"])}"' in txt
              and "Ticker or ETF name (SPY, QQQ, KODEX 200)" not in txt
              and all(f'"placeholder":"{CMP_PLACEHOLDER[lg]}"' in txt for lg in ("ko", "ja", "zh", "id")))
    checks.append(("ETF 검색 placeholder — 모바일 2열 폭에 맞는 짧은 문구(5개국어 boot texts)",
                   eph_ok, f"EN '{CMP_PLACEHOLDER['en']}' · KO '{CMP_PLACEHOLDER['ko']}' · {'OK' if eph_ok else '불일치'}"))
    nav_ok = ('href="/etf/compare/"' in txt and 'ETF vs ETF' in txt
              and 'Stock vs Stock' not in pack_txt and '주식 vs 주식' not in pack_txt)
    checks.append(("ETF 헤더 ⚔️ ETF vs ETF → /etf/compare/ (Stock vs Stock 라벨 제거)",
                   nav_ok, f"href {'OK' if '/etf/compare/' in txt else 'FAIL'} · ETF vs ETF {'OK' if 'ETF vs ETF' in txt else 'FAIL'}"))
    return checks


def validate_etf_hub():
    checks = etf_hub_checks()
    print("\n=== ETF Compare 검증 ===")
    ok = True
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
        ok &= bool(passed)
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    return ok


# ---------------------------------------------------------------------------
# 레거시 정적 페이지(정책 7 + 검증 기록) 내비·푸터에 Compare ⇄ 추가 (멱등)
# ---------------------------------------------------------------------------

LEGACY_NAV_PAGES = ["about", "methodology", "glossary", "contact", "privacy", "terms", "disclaimer", "track-record"]
NAV_COMPARE_PACK = {"ko": "비교", "ja": "比較", "zh": "对比", "id": "Bandingkan"}
PULSE_NAV_PACK = {"ko": "📡 시황", "ja": "📡 市況", "zh": "📡 大盤", "id": "📡 Pasar"}
ETF_NAV_PACK = {"ko": "ETF 티어", "ja": "ETFティア", "zh": "ETF分级", "id": "Tier ETF"}


def patch_legacy_pages():
    """수동 관리 정적 페이지(정책 7 + 검증 기록)의 More ▾ 메뉴·푸터에 Compare ⇄ 링크와 언어팩 키를 멱등 추가."""
    changed = []
    for slug in LEGACY_NAV_PAGES:
        p = os.path.join(SITE, slug, "index.html")
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        orig = txt
        if 'href="../compare/"' not in txt:
            # More ▾ 메뉴 안에 링크 추가 (data-i18n="nav_compare")
            m = re.search(r'(<div class="nav-more-menu">.*?)(\s*</div>\s*</details>)', txt, re.S)
            if m:
                txt = txt[:m.start(2)] + '\n          <a href="../compare/"><span data-i18n="nav_compare">Compare ⇄</span></a>' + txt[m.start(2):]
            # 푸터: ChartTier 링크 뒤에 추가 (푸터 구역만)
            fi = txt.find("<footer")
            if fi >= 0:
                ci = txt.find("🎮 ChartTier</a>", fi)
                if ci >= 0:
                    end = ci + len("🎮 ChartTier</a>")
                    txt = txt[:end] + '<span class="dot">·</span><a href="../compare/"><span data-i18n="nav_compare">Compare ⇄</span></a>' + txt[end:]
        # 브랜드 옆 알약 버튼을 📡 Market Pulse(/pulse/) 링크로 교체 (기존 ETF 티어 알약 → 중복 제거)
        #   nav 의 'ETF Tiers'(data-i18n="0")와 키를 공유하지 않도록 새 키 nav_pulse 를 쓴다.
        mm = re.search(r'<a class="brand-switch has-id(?: pulse-link)?" href="(?:\.\./etf/|\.\./pulse/)"[^>]*>.*?</a>', txt, re.S)
        if mm and ('href="../etf/"' in mm.group(0) or 'data-i18n="0"' in mm.group(0) or "pulse-link" not in mm.group(0)):
            new_anchor = ('<a class="brand-switch has-id pulse-link" href="../pulse/" aria-label="StockTier Market Pulse">'
                          '<span data-i18n="nav_pulse">📡 Market</span><span class="ar" aria-hidden="true">↗</span></a>')
            txt = txt[:mm.start()] + new_anchor + txt[mm.end():]
            changed.append(slug + ":pill")
        # 알약 EN 기본 문구 정규화 — 짧은 라벨(📡 Market)로 통일 (언어팩은 nav_pulse 키가 담당)
        txt = re.sub(r'(<span data-i18n="nav_pulse">).*?(</span>)', lambda m: m.group(1) + "📡 Market" + m.group(2), txt, flags=re.S)
        pack_path = os.path.join(I18N_DIR, slug + ".json")
        if os.path.exists(pack_path):
            try:
                pack = json.load(open(pack_path, encoding="utf-8"))
            except Exception:  # noqa: BLE001
                pack = None
            pack_dirty = False
            if isinstance(pack, dict) and "nav_compare" not in pack:
                pack["nav_compare"] = dict(NAV_COMPARE_PACK)
                pack_dirty = True
            if isinstance(pack, dict):
                # 이전 패치로 key "0"(ETF Tiers)이 마켓 펄스 문구로 덮였으면 되돌린다
                cur0 = pack.get("0") or {}
                if "펄스" in str(cur0.get("ko", "")) or "Pulse" in str(cur0.get("en", "")):
                    pack["0"] = dict(ETF_NAV_PACK)
                    pack_dirty = True
                if pack.get("nav_pulse") != PULSE_NAV_PACK:
                    pack["nav_pulse"] = dict(PULSE_NAV_PACK)
                    pack_dirty = True
            if pack_dirty:
                with open(pack_path, "w", encoding="utf-8") as f:
                    f.write(json.dumps(pack, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
                changed.append(slug + ":pack")
        if txt != orig:
            with open(p, "w", encoding="utf-8") as f:
                f.write(txt)
            changed.append(slug)
    return changed


# ---------------------------------------------------------------------------
# 검증
# ---------------------------------------------------------------------------

class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.metas = []
        self.title = ""
        self._in_title = False
        self.h1 = ""
        self._in_h1 = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("a", "link"):
            self.links.append((tag, d.get("href") or ""))
        elif tag == "meta":
            self.metas.append(d)
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self._in_h1 = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "h1":
            self._in_h1 = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_h1:
            self.h1 += data


def _parse_html(path):
    txt = open(path, encoding="utf-8").read()
    c = _Links()
    c.feed(txt)
    c.close()
    return txt, c


def _pack_langs(pk):
    out = set()
    for k, v in (pk or {}).items():
        if isinstance(v, dict):
            out.update(v.keys())
    return out


def _local_target(page_dir, href):
    if not href:
        return None
    h = href.strip()
    if h.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
        return None
    p = urlsplit(h).path
    if not p:
        return None
    if p.startswith("/"):
        target = os.path.normpath(os.path.join(SITE, p.lstrip("/")))
    else:
        target = os.path.normpath(os.path.join(page_dir, p))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    elif h.split("?")[0].endswith("/"):
        target = os.path.join(target, "index.html")
    return target


def validate(pair_rows, items_by_key):
    checks = []

    def add(name, ok, detail):
        checks.append((name, bool(ok), detail))

    # 1) 데이터셋
    n_stock = sum(1 for it in items_by_key.values() if it["ty"] == "stock")
    n_etf = sum(1 for it in items_by_key.values() if it["ty"] == "etf")
    # ETF 수는 일일 갱신 데이터의 실제 종목 수(상장폐지·데이터 누락으로 1~2개 변동 가능)
    src_etf = 0
    for fn in sorted(os.listdir(ETF_DATA)):
        if fn.endswith("_latest.json"):
            try:
                src_etf += len((_load_json(os.path.join(ETF_DATA, fn)) or {}).get("stocks") or [])
            except Exception:  # noqa: BLE001
                pass
    add("데이터셋 compare_data.json (주식 643 + ETF 전체 = 전 종목)", n_stock == 643 and n_etf == src_etf,
        f"주식 {n_stock} · ETF {n_etf}(원본 {src_etf}) · 합계 {n_stock + n_etf} · {os.path.getsize(COMPARE_DATA_JSON) / 1024:.0f} KB")

    # 2) 정적 페이지 18 (한국 7쌍 + 미국 11쌍)
    n_kr = sum(1 for r in pair_rows if r["va"]["mk"] == "KR" and r["vb"]["mk"] == "KR")
    n_us = sum(1 for r in pair_rows if r["va"]["mk"] == "US" and r["vb"]["mk"] == "US")
    add("인기 VS 정적 페이지 18종 생성 (한국 7쌍 + 미국 11쌍)", len(pair_rows) == len(PAIRS) and n_kr == 7 and n_us == 11,
        f"{len(pair_rows)}쌍 (KR {n_kr} · US {n_us}) · " + ", ".join(r["slug"] for r in pair_rows))

    bad_canon, bad_meta, bad_tag, bad_lang, bad_h1, bad_table, bad_faq, bad_ld = [], [], [], [], [], [], [], []
    titles, descs = {}, {}
    dup_titles, dup_descs = [], []
    broken = []
    checked_links = 0
    for r in pair_rows:
        p, txt, c = r["path"], *_parse_html(r["path"])
        canon = r["canonical"]
        if f'<link rel="canonical" href="{canon}">' not in txt:
            bad_canon.append(r["slug"])
        metas = {m.get("name") or m.get("property"): (m.get("content") or "") for m in c.metas if m.get("name") or m.get("property")}
        if (metas.get("og:url") != canon or not metas.get("og:title") or not metas.get("og:description")
                or not metas.get("description") or len(metas.get("description", "")) < 60 or not metas.get("twitter:title")):
            bad_meta.append(r["slug"])
        if not has_single_ga4(txt) or not has_single_adsense(txt):
            bad_tag.append(r["slug"])
        if not all(f'data-set-lang="{lg}"' in txt for lg in ("en", "ko", "ja", "zh", "id")) or "data-theme-toggle" not in txt:
            bad_tag.append(r["slug"] + ":lang/theme")
        pack = {}
        mp = re.search(r'<meta name="st-i18n" content="([^"]+)"', txt)
        if mp:
            pp = os.path.join(SITE, mp.group(1).lstrip("/"))
            if os.path.exists(pp):
                pack = json.load(open(pp, encoding="utf-8"))
        if 'data-i18n="' not in txt or not all(lg in _pack_langs(pack) for lg in ("ko", "ja", "zh", "id")):
            bad_lang.append(r["slug"])
        if pair_label(r["va"], r["vb"], "en") not in c.h1:
            bad_h1.append(r["slug"])
        if ('class="cmp-table"' in txt or txt.count('class="cmp-axchart"') != 1 or txt.count('class="cmp-axrow"') != 5
                or 'class="onetake"' not in txt or 'class="cmp-card-meta"' not in txt):
            bad_table.append(r["slug"])
        if txt.count('class="cmp-faq-item"') < 4 or '"@type": "FAQPage"' not in txt:
            bad_faq.append(r["slug"])
        if '"@type": "WebPage"' not in txt or '"@type": "BreadcrumbList"' not in txt:
            bad_ld.append(r["slug"])
        if c.title in titles:
            dup_titles.append(c.title)
        titles[c.title] = r["slug"]
        dkey = metas.get("description", "")
        if dkey in descs:
            dup_descs.append(dkey)
        descs[dkey] = r["slug"]
        page_dir = os.path.dirname(p)
        for tag, href in c.links:
            if tag == "link" and (href.startswith("https://") or href.startswith("data:")):
                continue
            tgt = _local_target(page_dir, href)
            if tgt is None:
                continue
            checked_links += 1
            if not os.path.exists(tgt):
                broken.append((r["slug"], href))
    add("정적 18페이지 canonical · OG/meta", not bad_canon and not bad_meta, f"canonical 이상 {len(bad_canon)} · meta 이상 {len(bad_meta)}")
    add("정적 18페이지 GA4·AdSense 정확히 1개 · 5개 언어 스위치 · 테마 토글", not bad_tag, f"이상 {len(bad_tag)}" + (f" {bad_tag[:3]}" if bad_tag else ""))
    add("정적 18페이지 EN 기본 HTML + ko·ja·zh·id 언어팩(data-i18n)", not bad_lang, f"이상 {len(bad_lang)}" + (f" {bad_lang[:3]}" if bad_lang else ""))
    add("정적 18페이지 H1에 두 티커(한국은 종목명) · 중복 표 제거 · 5대 축 차트 1개 · 한 줄평", not bad_h1 and not bad_table, f"H1 이상 {len(bad_h1)} · 표/축 이상 {len(bad_table)}")
    add("정적 18페이지 FAQ(4문항+) · FAQPage/WebPage/Breadcrumb 구조화 데이터", not bad_faq and not bad_ld, f"FAQ 이상 {len(bad_faq)} · LD 이상 {len(bad_ld)}")
    add("정적 18페이지 고유 title·description", not dup_titles and not dup_descs, f"title {len(titles)}종 · description {len(descs)}종 · 중복 {len(dup_titles)}/{len(dup_descs)}")
    # 한국 6쌍 — 페이지 H1·언어팩·인기 링크에 종목명(종목코드 아님)이 실제로 들어갔는지
    kr_name_missing = []
    for r in pair_rows:
        if r["va"]["mk"] != "KR" or r["vb"]["mk"] != "KR":
            continue
        txt = open(r["path"], encoding="utf-8").read()
        ko_label = pair_label(r["va"], r["vb"], "ko")
        if r["va"]["nm"]["en"] not in txt:
            kr_name_missing.append(r["slug"] + ":en")
        mp = re.search(r'<meta name="st-i18n" content="([^"]+)"', txt)
        pack_txt = ""
        if mp and os.path.exists(os.path.join(SITE, mp.group(1).lstrip("/"))):
            pack_txt = open(os.path.join(SITE, mp.group(1).lstrip("/")), encoding="utf-8").read()
        if ko_label not in pack_txt:
            kr_name_missing.append(r["slug"] + ":ko")
    kr_rows6 = [r for r in pair_rows if r["va"]["mk"] == "KR" and r["vb"]["mk"] == "KR"]
    add("한국 인기 비교 7쌍 — 종목코드가 아닌 종목명(한/영)으로 제목·본문 표시", not kr_name_missing and len(kr_rows6) == 7,
        f"KR {len(kr_rows6)}쌍 · 누락 {len(kr_name_missing)}" + (f" {kr_name_missing[:4]}" if kr_name_missing else " · " + ", ".join(pair_label(r["va"], r["vb"], "ko") for r in kr_rows6)))

    # 3) 허브 /compare/
    hp = os.path.join(CMP_DIR, "index.html")
    htxt, hc = _parse_html(hp)
    hmeta = {m.get("name") or m.get("property"): (m.get("content") or "") for m in hc.metas if m.get("name") or m.get("property")}
    hub_pack = {}
    hm = re.search(r'<meta name="st-i18n" content="([^"]+)"', htxt)
    if hm:
        hpp = os.path.join(SITE, hm.group(1).lstrip("/"))
        if os.path.exists(hpp):
            hub_pack = json.load(open(hpp, encoding="utf-8"))
    hub_ok = (f'<link rel="canonical" href="{DOMAIN}/compare/">' in htxt and hmeta.get("og:url") == DOMAIN + "/compare/"
              and has_single_ga4(htxt) and has_single_adsense(htxt)
              and all(x in htxt for x in ('id="cmpSearchA"', 'id="cmpSearchB"', 'id="cmpSlotC"', 'id="cmpCopy"', 'id="cmpPresets"', 'id="cmpResult"',
                                          "compare.js", "compare.css", 'id="cmp-boot"', 'data-theme-toggle'))
              and 'data-i18n="' in htxt and all(lg in _pack_langs(hub_pack) for lg in ("ko", "ja", "zh", "id")))
    add("허브 /compare/ (검색 2+1슬롯·프리셋·링크 복사·canonical·GA4·AdSense·5개 언어·테마)", hub_ok,
        f"{os.path.getsize(hp) / 1024:.1f} KB · pack keys {len(hub_pack)} · presets {htxt.count('cmp-preset')} · popular {len(re.findall(r'class="cmp-pop-item\b', htxt))}")
    preset_n = len(re.findall(r'<button[^>]*class="cmp-preset', htxt))
    pack_txt = json.dumps(hub_pack, ensure_ascii=False)
    kr_preset_ok = (preset_n == len(PRESETS) and "삼성전자 vs SK하이닉스" in pack_txt and "현대차 vs 기아" in pack_txt
                    and "NAVER vs 카카오" in pack_txt and 'cmp-preset-kr' in htxt)
    add("허브 프리셋 — 한국 3쌍은 종목명(ko 언어팩) · 미국 4쌍 · 합계 7", kr_preset_ok,
        f"프리셋 {preset_n}개 · 한국어 이름 3쌍 {'OK' if kr_preset_ok else '누락'} · " + ", ".join(f"{a}-{b}" for a, b in PRESETS))
    hub_dir = os.path.dirname(hp)
    for tag, href in hc.links:
        if tag == "link" and (href.startswith("https://") or href.startswith("data:")):
            continue
        tgt = _local_target(hub_dir, href)
        if tgt is None:
            continue
        checked_links += 1
        if not os.path.exists(tgt):
            broken.append(("compare", href))
    add("Compare 내부 링크 무결성(허브 + 정적 18 + 상세 페이지 + 언어팩)", not broken,
        f"{checked_links}개 링크 확인 · 깨진 링크 {len(broken)}" + (f" {broken[:4]}" if broken else ""))
    # 삭제된 구버전 정적 쌍 디렉터리·언어팩 잔존 0
    want_slugs = {r["slug"] for r in pair_rows}
    stale_dirs = [d for d in os.listdir(CMP_DIR) if os.path.isdir(os.path.join(CMP_DIR, d)) and d != "assets" and d not in want_slugs]
    stale_packs = [f for f in os.listdir(I18N_DIR) if f.startswith("compare-") and f.endswith(".json") and f[len("compare-"):-len(".json")] not in want_slugs]
    add("구버전 인기 VS 정적 페이지·언어팩 정리(잔존 0)", not stale_dirs and not stale_packs,
        f"디렉터리 {len(stale_dirs)} · 언어팩 {len(stale_packs)}" + (f" {stale_dirs[:3]}" if stale_dirs else ""))

    # 3b) 허브 인기 비교 순서 — 미국(US) 먼저 → 한국(KR) 다음 · 한국은 종목명(코드 미노출)
    first_kr = next((i for i, r in enumerate(pair_rows) if r["va"]["mk"] == "KR" or r["vb"]["mk"] == "KR"), len(pair_rows))
    us_first_ok = (first_kr > 0 and first_kr < len(pair_rows)
                   and all(r["va"]["mk"] == "US" and r["vb"]["mk"] == "US" for r in pair_rows[:first_kr])
                   and all(r["va"]["mk"] == "KR" and r["vb"]["mk"] == "KR" for r in pair_rows[first_kr:]))
    add("허브 인기 비교 순서 — 미국(US) 먼저 → 한국(KR) 다음 · 한국은 종목명(코드 미노출)",
        us_first_ok and "삼성전자 vs SK하이닉스" in pack_txt and not re.search(r"\b005930 vs", htxt) and "cmp-pop-code" not in htxt,
        f"US {first_kr}쌍 → KR {len(pair_rows) - first_kr}쌍 · 첫 쌍 {pair_label(pair_rows[0]['va'], pair_rows[0]['vb'], 'ko') if pair_rows else ''}")

    # 3b-2) 언어별 노출 — EN(비-KO)=US 전용: 한국 비교는 DOM 에 두되 cmp-kr-only 로 KO 에서만 보인다
    css_cmp = open(os.path.join(CMP_DIR, "assets", "compare.css"), encoding="utf-8").read()
    js_cmp = open(os.path.join(CMP_DIR, "assets", "compare.js"), encoding="utf-8").read()
    pop_tags = re.findall(r'<a class="([^"]*\bcmp-pop-item\b[^"]*)"[^>]*>(.*?)</a>', htxt, re.S)
    pre_tags = re.findall(r'<button[^>]*class="([^"]*\bcmp-preset\b[^"]*)"[^>]*>(.*?)</button>', htxt, re.S)
    pop_gate_bad = [t[0] for t in pop_tags if ("Korea" in t[1]) != ("cmp-kr-only" in t[0])]
    pre_gate_bad = [t[0] for t in pre_tags if ("cmp-preset-kr" in t[0]) != ("cmp-kr-only" in t[0])]
    gate_css = 'html:not([lang="ko"]) .cmp-kr-only' in css_cmp
    kr_pop_n = sum(1 for t in pop_tags if "cmp-kr-only" in t[0])
    kr_pre_n = sum(1 for t in pre_tags if "cmp-kr-only" in t[0])
    add("언어별 비교 노출 — EN(비-KO)=US 전용: 한국 인기 비교·프리셋은 cmp-kr-only(KO 에서만 표시)",
        gate_css and not pop_gate_bad and not pre_gate_bad and len(pop_tags) == len(pair_rows) and len(pre_tags) == len(PRESETS)
        and kr_pop_n == n_kr and kr_pre_n == len([p for p in PRESETS if p[0].startswith("KR:")]),
        f"CSS 게이팅 {'OK' if gate_css else 'FAIL'} · 한국 인기 비교 {kr_pop_n}/{len(pop_tags)}(미국 {len(pop_tags) - kr_pop_n}) · "
        f"한국 프리셋 {kr_pre_n}/{len(pre_tags)} · 불일치 {len(pop_gate_bad)}/{len(pre_gate_bad)}")
    # 3b-3) placeholder·저항 라벨 — 정적 HTML(EN) 과 compare.js 5개국어가 같은 문구
    ph_ok = (f'placeholder="{e(CMP_PLACEHOLDER["en"])}"' in htxt
             and 'placeholder="Ticker or name (SPY, NVDA)"' not in htxt
             and all(f"placeholder: '{CMP_PLACEHOLDER[lg]}'" in js_cmp for lg in ("en", "ko", "ja", "zh", "id")))
    res_ok = all(f"resistance: '{LBL_RES[lg]}'" in js_cmp for lg in ("en", "ko", "ja", "zh", "id"))
    add("검색 placeholder · 상단 저항 라벨 — 정적 HTML·compare.js 5개국어 동기(모바일 2열 폭 길이)",
        ph_ok and res_ok,
        f"placeholder EN '{CMP_PLACEHOLDER['en']}' · KO '{CMP_PLACEHOLDER['ko']}' · 저항 EN '{LBL_RES['en']}' · KO '{LBL_RES['ko']}'"
        f" · {'OK' if ph_ok and res_ok else '불일치'}")

    # 3c) 한국(KR) 쌍 정적 페이지 — 보이는 본문에 종목코드가 남지 않는다 (종목명만)
    def _visible(html_txt):
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_txt, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t)
        return H.unescape(t)
    kr_leak = []
    for r in pair_rows:
        if r["va"]["mk"] == "KR" or r["vb"]["mk"] == "KR":
            vis = _visible(open(r["path"], encoding="utf-8").read())
            for tk in (r["va"]["tk"], r["vb"]["tk"]):
                if re.search(r"(?<![0-9A-Za-z])" + re.escape(tk) + r"(?![0-9A-Za-z])", vis):
                    kr_leak.append(f"{r['slug']}:{tk}")
    add("한국 종목·ETF 정적 VS 페이지 — 보이는 본문에 종목코드 대신 종목명만",
        not kr_leak, f"KR 포함 {sum(1 for r in pair_rows if r['va']['mk'] == 'KR' or r['vb']['mk'] == 'KR')}쌍 · 코드 노출 {len(kr_leak)}" + (f" {kr_leak[:4]}" if kr_leak else ""))

    # 3d) ETF VS 정적 페이지 '함께 보면 좋은 비교' 는 ETF 쌍만
    etf_rel_bad = []
    for r in pair_rows:
        if r["va"]["ty"] == "etf" and r["vb"]["ty"] == "etf":
            for x in r["related"]:
                if x["va"]["ty"] != "etf" or x["vb"]["ty"] != "etf":
                    etf_rel_bad.append(r["slug"])
                    break
    add("ETF VS 정적 페이지 '함께 보면 좋은 비교' — ETF 쌍만(주식 혼입 0)", not etf_rel_bad,
        f"ETF 쌍 {sum(1 for r in pair_rows if r['va']['ty'] == 'etf' and r['vb']['ty'] == 'etf')} · 이상 {len(etf_rel_bad)}" + (f" {etf_rel_bad[:4]}" if etf_rel_bad else ""))

    # 4) 내비·모달 연결
    st_html = os.path.join(SITE, "index.html")
    st_txt = open(st_html, encoding="utf-8").read() if os.path.exists(st_html) else ""
    nav_ok = (("nav_compare" in st_txt) and ("compare/" in st_txt) and ("detail_compare" in st_txt) and ("compareHref" in st_txt))
    add("본 사이트 홈 내비·푸터·모달 Compare 연결 (script.js)", nav_ok, "nav_compare · compareHref · detail_compare · compare/")
    etf_home = os.path.join(SITE, "etf", "index.html")
    etxt = open(etf_home, encoding="utf-8").read() if os.path.exists(etf_home) else ""
    etf_pack = {}
    ep = os.path.join(SITE, "etf", "data", "i18n", "home.json")
    if os.path.exists(ep):
        etf_pack = json.load(open(ep, encoding="utf-8"))
    etf_ok = ('href="/etf/compare/"' in etxt and "ETF vs ETF" in etxt and "Bandingkan" in json.dumps(etf_pack, ensure_ascii=False))
    add("ETF 사이트 ⚔️ ETF vs ETF · 푸터 ETF Compare ⇄ → /etf/compare/ (5개국어)", etf_ok, "href=/etf/compare/ · ETF vs ETF · pack ETF 비교 라벨 포함")
    detail = os.path.join(SITE, "us", "NVDA", "index.html")
    dtxt = open(detail, encoding="utf-8").read() if os.path.exists(detail) else ""
    d_ok = ('href="../../compare/"' in dtxt and 'data-i18n' in dtxt)
    add("본 사이트 정적 종목 상세 내비·푸터 Compare ⇄ 링크", d_ok, "us/NVDA 내 Compare 링크")
    legacy_ok, legacy_bad = all(
        os.path.exists(os.path.join(SITE, s, "index.html")) and 'href="../compare/"' in open(os.path.join(SITE, s, "index.html"), encoding="utf-8").read()
        for s in LEGACY_NAV_PAGES), []
    add("정책 7페이지·검증 기록 내비·푸터 Compare ⇄ 링크", legacy_ok, f"{len(LEGACY_NAV_PAGES)}페이지")

    # 5) sitemap 반영
    sm_path = os.path.join(SITE, "sitemap.xml")
    sm_txt = open(sm_path, encoding="utf-8").read() if os.path.exists(sm_path) else ""
    want = [DOMAIN + "/compare/"] + [r["canonical"] for r in pair_rows]
    missing_sm = [u for u in want if f"<loc>{u}</loc>" not in sm_txt]
    add("sitemap.xml 에 /compare/ + 정적 18 URL 자동 포함", not missing_sm, f"{len(want) - len(missing_sm)}/{len(want)} URL 포함" + (f" 누락 {missing_sm[:3]}" if missing_sm else ""))

    # 6) 금지어
    banned = re.compile(r"entry\s+signal|entry\s+zone|\bBUY\b")
    hit = []
    for r in pair_rows:
        t = open(r["path"], encoding="utf-8").read()
        if banned.search(t):
            hit.append(r["slug"])
    if banned.search(htxt):
        hit.append("compare")
    add("금지어 미사용 (entry signal · Entry Zone · BUY)", not hit, f"검출 {len(hit)}")
    checks.extend(etf_hub_checks())

    ok = all(x[1] for x in checks)
    print("\n=== Compare 페이지 검증 ===")
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    return ok


# ---------------------------------------------------------------------------
# 빌드
# ---------------------------------------------------------------------------

def _slug_of(a_key, b_key):
    at = a_key.split(":", 1)[1].lower()
    bt = b_key.split(":", 1)[1].lower()
    s1 = re.sub(r"[^a-z0-9]+", "-", at).strip("-")
    s2 = re.sub(r"[^a-z0-9]+", "-", bt).strip("-")
    return f"{s1}-vs-{s2}"


def build(data=None, skip_validate=False):
    import build_seo as bs
    data = data or _load_json(GLOBAL_JSON)
    items = collect_items(data)
    items_by_key = {it["k"]: it for it in items}

    # 허브용 데이터셋 — compare.js 가 읽는 경량 JSON
    dataset = {
        "generated_at": (data.get("meta") or {}).get("generated_at") or "",
        "counts": {"stocks": sum(1 for it in items if it["ty"] == "stock"),
                   "etfs": sum(1 for it in items if it["ty"] == "etf"),
                   "total": len(items)},
        "order": ["US", "KR", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"],
        "items": [
            {"k": it["k"], "mk": it["mk"], "tk": it["tk"], "ty": it["ty"], "nm": it["nm"],
             "g": it["g"], "s": it["s"], "bd": it["bd"], "px": it["px"], "ch": it["ch"],
             "cur": it["cur"], "dec": it["dec"], "ol": it["ol"], "ax": it["ax"],
             "lv": it["lv"], "sz": it["sz"], "szc": it["szc"], "ex": it["ex"],
             "url": it["url"], "er": it["er"], "dy": it["dy"]}
            for it in items
        ],
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(COMPARE_DATA_JSON, "w", encoding="utf-8") as f:
        f.write(json.dumps(dataset, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))

    # 구버전 정적 VS 페이지·언어팩 정리 — 이전 매니페스트·잔존 디렉터리와 현재 PAIRS 비교 (멱등)
    new_slugs = {_slug_of(a_k, b_k) for a_k, b_k in PAIRS}
    old_slugs = set()
    if os.path.exists(COMPARE_MANIFEST_JSON):
        try:
            old_man = json.load(open(COMPARE_MANIFEST_JSON, encoding="utf-8"))
            for u in (old_man.get("urls") or []):
                m = re.match(rf"{re.escape(DOMAIN)}/compare/([^/]+)/?$", str(u))
                if m:
                    old_slugs.add(m.group(1))
        except Exception:  # noqa: BLE001
            old_slugs = set()
    if os.path.isdir(CMP_DIR):
        for d in os.listdir(CMP_DIR):
            if os.path.isdir(os.path.join(CMP_DIR, d)) and d != "assets" and re.match(r"^[a-z0-9-]+-vs-[a-z0-9-]+$", d):
                old_slugs.add(d)
    removed = []
    for slug in sorted(old_slugs - new_slugs):
        dp = os.path.join(CMP_DIR, slug)
        if os.path.isdir(dp):
            shutil.rmtree(dp)
            removed.append(slug)
        pk = os.path.join(I18N_DIR, f"compare-{slug}.json")
        if os.path.exists(pk):
            os.remove(pk)

    # 쌍 해석
    pair_rows = []
    for a_k, b_k in PAIRS:
        va = items_by_key.get(a_k)
        vb = items_by_key.get(b_k)
        if not va or not vb:
            raise SystemExit(f"Compare: 유니버스에 없는 티커 — {a_k} / {b_k}")
        slug = _slug_of(a_k, b_k)
        copy = _pair_copy(va, vb)
        qa = _faq_qa(va, vb, copy)
        pair_rows.append({"a_key": a_k, "b_key": b_k, "slug": slug, "va": va, "vb": vb, "copy": copy, "qa": qa,
                          "canonical": f"{DOMAIN}/compare/{slug}/"})

    # related — 같은 A/B 공유 → 같은 자산군(ETF↔ETF · 주식↔주식) → 나머지 순으로 채운다
    def _rel_entry(r2):
        return {"slug": r2["slug"], "a": r2["va"]["tk"], "b": r2["vb"]["tk"], "va": r2["va"], "vb": r2["vb"],
                "nm": {lg: f"{r2['va']['nm'][lg]} · {r2['vb']['nm'][lg]}" for lg in LANGS}}
    for r in pair_rows:
        rel = []
        for r2 in pair_rows:
            if r2 is r:
                continue
            if r["a_key"] in (r2["a_key"], r2["b_key"]) or r["b_key"] in (r2["a_key"], r2["b_key"]):
                rel.append(_rel_entry(r2))
        if len(rel) < 4:
            for r2 in pair_rows:
                if r2 is r or any(x["slug"] == r2["slug"] for x in rel):
                    continue
                if r2["va"]["ty"] == r["va"]["ty"] and r2["vb"]["ty"] == r["vb"]["ty"]:
                    rel.append(_rel_entry(r2))
                if len(rel) >= 4:
                    break
        if len(rel) < 4:
            for r2 in pair_rows:
                if r2 is r or any(x["slug"] == r2["slug"] for x in rel):
                    continue
                rel.append(_rel_entry(r2))
                if len(rel) >= 4:
                    break
        r["related"] = rel

    # 정적 페이지 쓰기 + 언어팩 분리
    written = []
    for r in pair_rows:
        doc, key, canonical = pair_page(r["va"], r["vb"], r["slug"], r["related"], r["copy"], r["qa"])
        doc = doc.replace("{HEADER}", bs.header_html("../../", active="compare")).replace("{FOOTER}", bs.footer_html("../../"))
        new_html, tr, _st = langsplit.split_html(doc)
        pack_path = os.path.join(I18N_DIR, key + ".json")
        langsplit.write_json(pack_path, tr)
        if 'name="st-i18n"' not in new_html:
            new_html = new_html.replace("</head>", f'<meta name="st-i18n" content="/data/i18n/{key}.json">\n</head>', 1)
        out_dir = os.path.join(CMP_DIR, r["slug"])
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "index.html")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(new_html)
        r["path"] = out_path
        written.append(canonical)

    # 허브 페이지 쓰기 + 언어팩 분리
    hdoc, hkey, _hcanon = hub_page(data, items, pair_rows)
    hdoc = hdoc.replace("{HEADER}", bs.header_html("../", active="compare")).replace("{FOOTER}", bs.footer_html("../"))
    h_new, h_tr, _hst = langsplit.split_html(hdoc)
    langsplit.write_json(os.path.join(I18N_DIR, hkey + ".json"), h_tr)
    if 'name="st-i18n"' not in h_new:
        h_new = h_new.replace("</head>", f'<meta name="st-i18n" content="/data/i18n/{hkey}.json">\n</head>', 1)
    os.makedirs(CMP_DIR, exist_ok=True)
    with open(os.path.join(CMP_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(h_new)

    # 매니페스트 (sitemap 자동 포함용)
    manifest = {"generated_at": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00"),
                "urls": written}
    with open(COMPARE_MANIFEST_JSON, "w", encoding="utf-8") as f:
        f.write(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")))

    # 기존 수동 정적 페이지 Compare 링크 보강
    patched = patch_legacy_pages()
    # ETF 전용 비교 허브 /etf/compare/ + /etf/data/compare_etf_data.json (100% ETF · 미국 우선)
    build_etf_hub()

    print(f"  Compare: 허브 /compare/ · 정적 VS {len(pair_rows)}쌍 · compare_data.json {len(items)}종목 · legacy nav patched {len(patched)} · 정리 {len(removed)}")
    res = {"urls": written, "pairs": len(pair_rows), "items": len(items),
           "pair_rows": pair_rows, "items_by_key": items_by_key}
    if not skip_validate:
        # 단독 실행: sitemap.xml 에 compare URL 이 아직 없으면 먼저 갱신(종목 페이지는 다시 만들지 않음)
        sm_path = os.path.join(SITE, "sitemap.xml")
        sm_txt = open(sm_path, encoding="utf-8").read() if os.path.exists(sm_path) else ""
        if f"<loc>{DOMAIN}/compare/</loc>" not in sm_txt or any(f"<loc>{u}</loc>" not in sm_txt for u in written):
            try:
                bs.refresh_sitemap(None, written)
            except Exception as exc:  # noqa: BLE001
                print(f"  [warn] sitemap 갱신 실패: {exc}")
        validate(pair_rows, items_by_key)
    return res


if __name__ == "__main__":
    build()
