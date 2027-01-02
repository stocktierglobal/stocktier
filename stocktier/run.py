#!/usr/bin/env python3
"""스톡티어 글로벌(StockTier Global) — KR 80 + US 181 + JP 50 + HK 50 데일리 파이프라인.

사용법:
    python3 stocktier/run.py --market kr --check     # 한국 80종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market us --check     # 미국 163종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market jp --check     # 일본 50종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market hk --check     # 홍콩/중국 50종목 스코어링 + 검증 + 글로벌 빌드
    python3 stocktier/run.py --market all --check    # 한국 + 미국 + 일본 + 홍콩/중국 전체

산출물:
    stocktier/site/data/kr_latest.json
    stocktier/site/data/us_latest.json
    stocktier/site/data/jp_latest.json
    stocktier/site/data/hk_latest.json
    stocktier/site/data/global_latest.json   (KR + US + JP + HK + 등급 변동 통합)
    stocktier/site/index.html, mini-apps/stocktier/*  (build_site)
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import os
import statistics
import sys
import time

import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

import phrases as phrase_lib  # noqa: E402
import scoring  # noqa: E402
import indicators  # noqa: E402
import i18n_ja_zh  # noqa: E402
import i18n_id  # noqa: E402

SERVICE = "스톡티어 글로벌 (StockTier Global)"
SERVICE_EN = "StockTier Global"
SITE = "stocktierglobal.com"
DISCLAIMER = ("본 페이지는 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다. "
              "최종 판단과 책임은 투자자 본인에게 있습니다.")
DISCLAIMER_EN = ("Reference figures are quantitative calculations from public market data, not investment advice or a recommendation. "
                 "Final decisions and responsibility rest with the investor.")
DISCLAIMER_LEV = ("레버리지·인버스 ETF는 일간 수익률 추종 상품으로 변동성 감쇠(복리/일할) 위험이 있으며 장기 보유에 부적합할 수 있음.")
DISCLAIMER_LEV_EN = ("Leveraged/inverse ETFs track daily returns: volatility decay (daily compounding) risk may make them unsuitable for long-term holding.")
DISCLAIMER_JA = "本ページは公開相場に基づく定量的な計算の参考値であり、売買推奨・投資助言ではありません。最終判断と責任は投資家ご本人にあります。"
DISCLAIMER_ZH = "本页面为基于公开行情的量化计算参考值，不构成买卖推荐或投资建议。最终判断与责任由投资者本人承担。"
DISCLAIMER_LEV_JA = "レバレッジ・インバースETFは日次リターン追随型の商品で、ボラティリティ減衰（複利・日割り）リスクがあり、長期保有に不向きな場合があります。"
DISCLAIMER_LEV_ZH = "杠杆/反向ETF为每日收益追踪产品，存在波动损耗（复利/按日）风险，可能不适合长期持有。"

REGION = {"US": ("미국", "US", "米国", "美国"), "JP": ("일본", "Japan", "日本", "日本"), "HK": ("홍콩/중국", "Hong Kong/China", "香港・中国", "香港/中国"),
          "TW": ("대만", "Taiwan", "台湾", "台湾"), "IN": ("인도", "India", "インド", "印度"), "CA": ("캐나다", "Canada", "カナダ", "加拿大"),
          "AU": ("호주", "Australia", "オーストラリア", "澳大利亚"), "EU": ("유럽", "Europe", "欧州", "欧洲"),
          "ID": ("인도네시아", "Indonesia", "インドネシア", "印度尼西亚")}
DECIMALS = {"KRW": 0, "JPY": 0, "USD": 2, "HKD": 2, "TWD": 2, "INR": 2, "CAD": 2, "AUD": 2, "IDR": 0,
            "EUR": 2, "GBP": 2, "CHF": 2, "DKK": 2, "SEK": 2, "NOK": 2}
# 통화별 (표시 기호, 소수 자리) — 유럽 통합(EU)처럼 종목별 통화가 다른 시장용
CURRENCY_INFO = {
    "USD": ("$", 2), "HKD": ("HK$", 2), "JPY": ("¥", 0), "KRW": ("₩", 0),
    "TWD": ("NT$", 2), "INR": ("₹", 2), "CAD": ("C$", 2), "AUD": ("A$", 2), "IDR": ("Rp", 0),
    "EUR": ("€", 2), "GBP": ("£", 2), "CHF": ("CHF", 2), "DKK": ("kr", 2), "SEK": ("kr", 2), "NOK": ("kr", 2),
}
US_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def us_date(iso):
    """ISO YYYY-MM-DD → 미국식 'Dec 29, 2026' (영문 표기용)."""
    try:
        y, m, d = str(iso)[:10].split("-")
        return f"{US_MONTHS[int(m) - 1]} {int(d)}, {y}"
    except Exception:
        return str(iso or "")


TZ_TEXT = {"KR": ("(KST)", "KST", "韓国時間", "韩国时间"), "US": ("(ET)", "ET", "米国東部時間", "美东时间"), "JP": ("(JST)", "JST", "日本時間", "日本时间"), "HK": ("(HKT)", "HKT", "香港時間", "香港时间"),
           "TW": ("(TST)", "TST", "台湾時間", "台湾时间"), "IN": ("(IST)", "IST", "インド時間", "印度时间"), "CA": ("(ET)", "ET", "加東時間", "加东时间"),
           "AU": ("(AEST)", "AEST", "豪州東部時間", "澳东时间"), "EU": ("(CET)", "CET", "欧州中央時間", "欧洲中部时间"),
           "ID": ("(WIB)", "WIB", "西インドネシア時間", "印尼西部时间")}

DATA_NOTE = {
    "US": {
        "ko": "미국 정규장(ET) 종가 기준 · 지수는 S&P 500·NASDAQ·DOW 일봉 종가. 미국 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. 미국 163종목은 일반 주식만 다루며, ETF 535종목은 별도 ETF 티어보드(stocktierglobal.com/etf/)에서 9개국 자산군 내 상대평가로 채점합니다.",
        "en": "US regular-session (ET) closes; indices are S&P 500, NASDAQ and DOW daily closes. For US stocks, investor-level net flow is limited, so turnover-based volume measures feed the six core features instead. The US board covers 163 common stocks only; ETFs are graded separately on the StockTier ETF board (stocktierglobal.com/etf/), 535 funds across nine markets relative to their asset class.",
        "ja": "米国通常取引（ET）終値基準 · 指数はS&P 500・NASDAQ・DOWの日足終値。米国株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。米国ボードは普通株163銘柄のみを扱い、ETF 535本は別のETFティアボード（stocktierglobal.com/etf/）で9市場・資産クラス内の相対評価として採点します。",
        "zh": "以美股常规交易时段（美东时间）收盘价为准 · 指数为标普500、纳斯达克、道指日线收盘。美股因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。美国看板仅覆盖163只普通股；535只ETF在独立的ETF分级看板（stocktierglobal.com/etf/）中按九国资产类别内相对评价。",
    },
    "JP": {
        "ko": "도쿄 정규장(JST) 종가 기준 · 지수는 닛케이 225 일봉 종가. 일본 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Tokyo regular-session (JST) closes; the index is the Nikkei 225 daily close. For Japanese stocks, investor-level net flow is limited, so turnover-based volume measures feed the six core features instead. v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "東京通常取引（JST）終値基準 · 指数は日経平均株価の日足終値。日本株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以东京常规交易时段（日本时间）收盘价为准 · 指数为日经225日线收盘。日本股票因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "HK": {
        "ko": "홍콩 정규장(HKT) 종가 기준 · 지수는 항셍지수·항셍중국기업지수 일봉 종가. 중국·홍콩 주식 수급은 일별 투자자별 순매수 데이터가 제한되어 거래대금·자금유입(5일 추세)으로 대체. 반일 거래일(오전장)은 거래량을 정규장 기준으로 환산. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Hong Kong regular-session (HKT) closes; indices are the Hang Seng Index and Hang Seng China Enterprises Index daily closes. For HK/China stocks, investor-level net flow is limited, so turnover-based volume measures feed the six core features instead. Half-day sessions are normalized to full-session volume. v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "香港通常取引（HKT）終値基準 · 指数はハンセン指数・ハンセン中国企業指数の日足終値。香港・中国株の需給は投資家別の日次純買いデータが限られるため、売買代金・資金流入（5日トレンド）で代替。半日取引日は出来高を通常取引日ベースに換算。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以香港常规交易时段（香港时间）收盘价为准 · 指数为恒生指数与恒生中国企业指数日线收盘。香港/中国股票因缺少每日投资者分类净买入数据，改用成交额与5日资金流向趋势替代。半日市成交额已按全日基准换算。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "KR": {
        "ko": "일봉 OHLCV 기준 정규장 종가 · 지수는 코스피·코스닥 지수 일봉 종가. 등급 변동(T-1)은 직전 거래일까지의 일봉으로 같은 v8 TrendFlow 95:5 엔진을 다시 계산합니다.",
        "en": "Regular-session closing prices from daily OHLCV; indices are KOSPI/KOSDAQ daily closes. Tier-mover (T-1) scores re-run the same v8 TrendFlow 95:5 engine on daily bars through the prior session.",
        "ja": "日足OHLCVに基づく通常取引終値 · 指数はKOSPI・KOSDAQ指数の日足終値。格付変動（T-1）は前営業日までの日足で同じ v8 TrendFlow 95:5 エンジンを再計算します。",
        "zh": "基于日线OHLCV的常规交易时段收盘价 · 指数为KOSPI、KOSDAQ指数日线收盘。等级变动（T-1）以截至上一交易日的日线数据，用同一 v8 TrendFlow 95:5 引擎重新计算。",
    },
    "TW": {
        "ko": "타이완증권거래소(TWSE) 정규장 종가 기준 · 지수는 대만 가권지수(TWII) 일봉 종가. 수급은 거래대금·자금유입(5일 추세)으로 대체. 신타이완달러(NT$) 소수 2자리 표시. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Taiwan Stock Exchange (TWSE) regular-session close; the index is the Taiwan Weighted Index (TWII) daily close. The volume & value flow axis uses the 5D/20D volume ratio, 5D/20D turnover trend and today's volume ratio. Prices in New Taiwan dollars (NT$, 2 decimals). v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "台湾証券取引所（TWSE）通常取引終値基準 · 指数は台湾加権指数（TWII）の日足終値。需給は売買代金・資金流入（5日トレンド）で代替。台湾ドル（NT$）小数2桁表示。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以台湾证券交易所（TWSE）常规交易时段收盘价为准 · 指数为台湾加权指数（TWII）日线收盘。资金供需以成交额与5日资金流向趋势替代。新台币（NT$）保留两位小数。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "IN": {
        "ko": "인도국립증권거래소(NSE) 정규장 종가 기준 · 지수는 니프티 50(NIFTY) 일봉 종가. 수급은 거래대금·자금유입(5일 추세)으로 대체. 인도루피(₹) 소수 2자리 표시. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "National Stock Exchange of India (NSE) regular-session close; the index is the Nifty 50 daily close. The volume & value flow axis uses the 5D/20D volume ratio, 5D/20D turnover trend and today's volume ratio. Prices in Indian rupees (₹, 2 decimals). v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "インド国立証券取引所（NSE）通常取引終値基準 · 指数はニフティ50の日足終値。需給は売買代金・資金流入（5日トレンド）で代替。インドルピー（₹）小数2桁表示。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以印度国家证券交易所（NSE）常规交易时段收盘价为准 · 指数为Nifty 50日线收盘。资金供需以成交额与5日资金流向趋势替代。印度卢比（₹）保留两位小数。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "CA": {
        "ko": "토론토증권거래소(TSX) 정규장 종가 기준 · 지수는 S&P/TSX 종합지수 일봉 종가. 수급은 거래대금·자금유입(5일 추세)으로 대체. 캐나다달러(C$) 소수 2자리 표시. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Toronto Stock Exchange (TSX) regular-session close; the index is the S&P/TSX Composite daily close. The volume & value flow axis uses the 5D/20D volume ratio, 5D/20D turnover trend and today's volume ratio. Prices in Canadian dollars (C$, 2 decimals). v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "トロント証券取引所（TSX）通常取引終値基準 · 指数はS&P/TSX総合指数の日足終値。需給は売買代金・資金流入（5日トレンド）で代替。カナダドル（C$）小数2桁表示。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以多伦多证券交易所（TSX）常规交易时段收盘价为准 · 指数为S&P/TSX综合指数日线收盘。资金供需以成交额与5日资金流向趋势替代。加元（C$）保留两位小数。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "AU": {
        "ko": "호주증권거래소(ASX) 정규장 종가 기준 · 지수는 S&P/ASX 200 일봉 종가. 수급은 거래대금·자금유입(5일 추세)으로 대체. 호주달러(A$) 소수 2자리 표시. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Australian Securities Exchange (ASX) regular-session close; the index is the S&P/ASX 200 daily close. The volume & value flow axis uses the 5D/20D volume ratio, 5D/20D turnover trend and today's volume ratio. Prices in Australian dollars (A$, 2 decimals). v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "オーストラリア証券取引所（ASX）通常取引終値基準 · 指数はS&P/ASX 200の日足終値。需給は売買代金・資金流入（5日トレンド）で代替。豪ドル（A$）小数2桁表示。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以澳大利亚证券交易所（ASX）常规交易时段收盘价为准 · 指数为S&P/ASX 200日线收盘。资金供需以成交额与5日资金流向趋势替代。澳元（A$）保留两位小数。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "EU": {
        "ko": "유럽 주요 거래소(암스테르담·파리·프랑크푸르트·런던·취리히·코펜하겐) 정규장 종가 기준 · 벤치마크는 STOXX 유럽 600. 종목별 현지 통화(€·£·CHF·kr)로 표시하며, 거래소별 휴장일이 다르면 해당 종목 카드의 기준일은 그 거래소의 최신 거래일을 따른다. 런던 종목은 펜스(GBp) 시세를 파운드(£)로 환산. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Major European exchanges (Amsterdam, Paris, Frankfurt, London, Zurich, Copenhagen) regular-session closes; benchmark is the STOXX Europe 600. Prices are shown in each stock's local currency (€, £, CHF, kr); where exchange holidays differ, a stock card uses its own exchange's latest session date. London-listed prices are converted from pence (GBp) to pounds (£). v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "欧州主要取引所（アムステルダム・パリ・フランクフルト・ロンドン・チューリッヒ・コペンハーゲン）通常取引終値基準 · ベンチマークはSTOXX欧州600。銘柄ごとの現地通貨（€・£・CHF・kr）で表示し、取引所ごとに休業日が異なる場合は当該銘柄カードの基準日をその取引所の最新取引日とする。ロンドン銘柄はペンス（GBp）をポンド（£）に換算。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以欧洲主要交易所（阿姆斯特丹、巴黎、法兰克福、伦敦、苏黎世、哥本哈根）常规交易时段收盘价为准 · 基准为STOXX欧洲600。按各股票的当地货币（€、£、CHF、kr）显示；若各交易所节假日不同，该股票卡片以所属交易所的最新交易日为准。伦敦上市股票由便士（GBp）换算为英镑（£）。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
    "ID": {
        "ko": "인도네시아증권거래소(IDX) 정규장 종가 기준 · 지수는 IDX 종합지수(JKSE) 일봉 종가. 수급은 거래대금·자금유입(5일 추세)으로 대체. 루피아(Rp) 1,000단위 쉼표·정수 표시. v8 TrendFlow 95:5 통합 점수(6대 핵심 지표 95% + 보조 3축 5%).",
        "en": "Indonesia Stock Exchange (IDX) regular-session close; the index is the IDX Composite (JKSE) daily close. The volume & value flow axis uses the 5D/20D volume ratio, 5D/20D turnover trend and today's volume ratio. Prices in rupiah (Rp) with thousands separators, integer. v8 TrendFlow 95:5 unified score (six core features 95% + 3 auxiliary axes 5%).",
        "ja": "インドネシア証券取引所（IDX）通常取引終値基準 · 指数はIDX総合指数（JKSE）の日足終値。需給は売買代金・資金流入（5日トレンド）で代替。ルピア（Rp）は1,000単位のカンマ区切り・整数表示。v8 TrendFlow 95:5 統合スコア（6大コアファクター 95% ＋ 補助3軸 5%）。",
        "zh": "以印度尼西亚证券交易所（IDX）常规交易时段收盘价为准 · 指数为IDX综合指数（JKSE）日线收盘。资金供需以成交额与5日资金流向趋势替代。印尼盾（Rp）按千位逗号分隔、整数显示。v8 TrendFlow 95:5 综合评分（六大核心因子 95% ＋ 辅助三轴 5%）。",
    },
}


def load_yaml(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_universe(market_cfg):
    rows = []
    for u in market_cfg["universe"]:
        for r in load_csv(os.path.join(ROOT, u["file"])):
            r["market"] = u["market"]
            rows.append(r)
    return rows


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fmt_date(yyyymmdd):
    s = str(yyyymmdd)
    return f"{s[0:4]}-{s[4:6]}-{s[6:8]}"


def _r(v, nd):
    if v is None:
        return None
    return round(float(v), nd)


# --------------------------------------------------------------------------
# 변형 A (v8-trendflow-1.2) — 거래량 3피처 당일 시장 중앙값 정규화
# --------------------------------------------------------------------------
def _v8_volume_medians(items):
    """items: [(localDate 'YYYYMMDD', features dict), ...] → {date: {"vr5": 중앙값, "tvt": 중앙값, "dayvol": 중앙값}}.

    그 날짜에 봉이 있는 같은 시장(유니버스 전체 종목)의 유효한(>0) 거래량 3피처 중앙값.
    백테스트의 np.nanmedian(x, axis=1) 과 같은 정의 — 결측(None)은 제외하고 남은 값 전체의 중앙값.
    """
    buckets = {}
    for date, feats in items:
        for ft in scoring.V8_VOLUME_FEATURES:
            v = (feats or {}).get(ft)
            if v is None:
                continue
            try:
                fv = float(v)
            except (TypeError, ValueError):
                continue
            if fv > 0 and math.isfinite(fv):
                buckets.setdefault(date, {}).setdefault(ft, []).append(fv)
    return {d: {ft: statistics.median(vals) for ft, vals in dct.items()} for d, dct in buckets.items()}


# --------------------------------------------------------------------------
# 공통 엔트리 빌더
# --------------------------------------------------------------------------
def make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1, decimals=None, region="KR"):
    ind = scored["ind"]
    det = scored["details"]
    lv = scored["levels"]
    n = len(bars)
    close = float(bars[-1]["closePrice"])
    prev_close = float(bars[-2]["closePrice"]) if n >= 2 else close
    if decimals is None:
        decimals = DECIMALS.get(currency, 2)
    base_date = fmt_date(bars[-1]["localDate"])
    prev_date = fmt_date(bars[-2]["localDate"]) if n >= 2 else base_date

    prev_info = None
    if prev_scored is not None:
        delta = round(scored["total"] - prev_scored["total"], 2)
        prev_info = {
            "date": prev_date, "grade": prev_scored["grade"], "score": prev_scored["total"],
            "delta": delta, "grade_changed": prev_scored["grade"] != scored["grade"],
        }

    indicators = {
        "ma5": _r(ind["ma5"], indicator_nd), "ma20": _r(ind["ma20"], indicator_nd),
        "ma60": _r(ind["ma60"], indicator_nd), "ma120": _r(ind["ma120"], indicator_nd),
        "bb_mid": _r(ind["bb_mid"], indicator_nd), "bb_upper": _r(ind["bb_upper"], indicator_nd),
        "bb_lower": _r(ind["bb_lower"], indicator_nd),
        "rsi": _r(ind["rsi"], 1), "atr": _r(ind["atr"], indicator_nd),
        "atr_pct": _r(ind["atr_pct"], 2), "vol_ratio": _r(ind["vol_ratio"], 3),
        "high60": _r(ind["high60"], indicator_nd), "low20": _r(ind["low20"], indicator_nd),
        "high20": _r(ind["high20"], indicator_nd),
        "ma50": _r(ind["ma50"], indicator_nd), "ma200": _r(ind["ma200"], indicator_nd),
        "low250": _r(ind["low250"], indicator_nd), "high250": _r(ind["high250"], indicator_nd),
        "drawdown_60_pct": _r(ind["drawdown_60"], 1),
        "history_days": n,
        "missing": scored["missing"],
    }

    # ---- 일본어(ja) · 중국어(zh) · 인도네시아어(id) 문구 ----
    t = i18n_ja_zh.translate_scored(scored)
    tid = i18n_id.translate_scored_id(scored)
    sector_en = meta.get("sector_en") or meta.get("sector") or ""
    sector_ja, sector_zh = i18n_ja_zh.sector_tr(sector_en)
    sector_id = i18n_id.sector_tr_id(sector_en)
    ind_ja, ind_zh = i18n_ja_zh.industry_tr(meta.get("industry_en") or meta.get("industry"), meta.get("industry"))
    ind_id = i18n_id.industry_tr_id(meta.get("industry_en") or meta.get("industry"), meta.get("industry"))
    peer_ja, peer_zh = i18n_ja_zh.peer_label_tr(det["value"].get("peer_label_en"), det["value"].get("peer_label"), region)
    peer_id = i18n_id.peer_label_tr_id(det["value"].get("peer_label_en"), det["value"].get("peer_label"), region)

    flow = dict(det["flow"])
    flow.update({
        "supply_state_ja": t["supply_state_ja"], "supply_state_zh": t["supply_state_zh"],
        "volume_state_ja": t["volume_state_ja"], "volume_state_zh": t["volume_state_zh"],
        "tv_state_ja": t["tv_state_ja"], "tv_state_zh": t["tv_state_zh"],
        "supply_state_id": tid["supply_state_id"], "volume_state_id": tid["volume_state_id"], "tv_state_id": tid["tv_state_id"],
    })
    levels = dict(lv)
    levels.update({
        "support_basis_ja": t["support_basis_ja"], "support_basis_zh": t["support_basis_zh"],
        "resistance_basis_ja": t["resistance_basis_ja"], "resistance_basis_zh": t["resistance_basis_zh"],
        "support_basis_id": tid["support_basis_id"], "resistance_basis_id": tid["resistance_basis_id"],
    })
    rs = dict(det["rs"])
    rs["benchmark_label_ja"] = meta.get("benchmark_name_ja") or rs.get("benchmark_label_en")
    rs["benchmark_label_zh"] = meta.get("benchmark_name_zh") or rs.get("benchmark_label_en")
    rs["benchmark_label_id"] = meta.get("benchmark_name_en") or rs.get("benchmark_label_en")
    rs["state_ja"] = t["rs_state_ja"]; rs["state_zh"] = t["rs_state_zh"]
    rs["note_ja"] = t["rs_note_ja"]; rs["note_zh"] = t["rs_note_zh"]
    rs["state_id"] = tid["rs_state_id"]; rs["note_id"] = tid["rs_note_id"]

    entry = {
        "ticker": meta["ticker"], "name": meta["name"], "name_en": meta.get("name_en") or meta["name"],
        "name_ko": meta.get("name_ko") or meta.get("name_en") or meta["name"],
        "name_ja": meta.get("name_ja") or meta.get("name_en") or meta["name"],
        "name_zh": meta.get("name_zh") or meta.get("name_en") or meta["name"],
        "name_id": meta.get("name_en") or meta["name"],
        "market_key": meta["market_key"], "market": meta["market"], "group": meta.get("group"),
        "kind": meta["kind"], "model": scored["model"],
        "exchange": meta.get("exchange") or meta["market"],
        "sector": meta.get("sector") or "", "sector_en": meta.get("sector_en") or meta.get("sector") or "",
        "sector_ja": sector_ja, "sector_zh": sector_zh, "sector_id": sector_id,
        "industry": meta.get("industry") or meta.get("sector") or "",
        "industry_en": meta.get("industry_en") or meta.get("industry") or meta.get("sector_en") or "",
        "industry_ja": ind_ja, "industry_zh": ind_zh, "industry_id": ind_id,
        "currency": currency, "decimals": decimals,
        "base_date": base_date, "prev_date": prev_date,
        "close": round(close, decimals) if decimals else int(round(close)),
        "change": round(close - prev_close, decimals) if decimals else int(round(close - prev_close)),
        "change_pct": round((close / prev_close - 1) * 100, 2) if prev_close else 0.0,
        "prev_close": round(prev_close, decimals) if decimals else int(round(prev_close)),
        "grade": scored["grade"], "score": scored["total"],
        "theme": scored["theme"], "theme_en": scored["theme_en"],
        "theme_ja": scored.get("theme_ja") or scored["theme_en"], "theme_zh": scored.get("theme_zh") or scored["theme_en"],
        "theme_id": scored.get("theme_id") or scored["theme_en"],
        "prev": prev_info,
        "grade_changed": bool(prev_info and prev_info["grade_changed"]),
        "breakdown": scored["breakdown"], "breakdown_max": scored["breakdown_max"],
        "unified": scored.get("unified"),
        "levels": levels,
        "indicators": indicators,
        "valuation": {
            "per": det["value"]["per"], "pbr": det["value"]["pbr"], "eps": det["value"]["eps"],
            "div_yield": det["value"]["div_yield"], "cns_per": det["value"]["cns_per"],
            "industry_per": det["value"]["industry_per"], "industry_pbr": det["value"]["industry_pbr"],
            "peer_label": det["value"]["peer_label"], "peer_label_en": det["value"]["peer_label_en"],
            "peer_label_ja": peer_ja, "peer_label_zh": peer_zh, "peer_label_id": peer_id,
            "basis": det["value"]["basis"], "rel_per": det["value"]["rel_per"], "rel_pbr": det["value"]["rel_pbr"],
            "rel": det["value"]["rel"], "value_state": det["value"]["state"], "value_state_en": det["value"]["state_en"],
            "value_state_ja": t["value_state_ja"], "value_state_zh": t["value_state_zh"], "value_state_id": tid["value_state_id"],
        },
        "flow": flow,
        "rs": rs,
        "signals": {
            "trend": {"structure": det["trend"]["structure"],
                      "structure_state": det["trend"]["structure_state"], "structure_state_en": det["trend"]["structure_state_en"],
                      "structure_state_ja": t["structure_state_ja"], "structure_state_zh": t["structure_state_zh"],
                      "structure_state_id": tid["structure_state_id"],
                      "bollinger": det["trend"]["bollinger"],
                      "bollinger_state": det["trend"]["bollinger_state"], "bollinger_state_en": det["trend"]["bollinger_state_en"],
                      "bollinger_state_ja": t["bollinger_state_ja"], "bollinger_state_zh": t["bollinger_state_zh"],
                      "bollinger_state_id": tid["bollinger_state_id"],
                      "bullish_align": det["trend"]["bullish_align"]},
            "rs": {"state": det["rs"]["state"], "state_en": det["rs"]["state_en"],
                   "state_ja": t["rs_state_ja"], "state_zh": t["rs_state_zh"], "state_id": tid["rs_state_id"],
                   "note": det["rs"]["note"], "note_en": det["rs"]["note_en"],
                   "note_ja": t["rs_note_ja"], "note_zh": t["rs_note_zh"], "note_id": tid["rs_note_id"]},
            "flow": {"model": det["flow"]["model"],
                     "supply_state": det["flow"]["supply_state"], "supply_state_en": det["flow"]["supply_state_en"],
                     "supply_state_ja": t["supply_state_ja"], "supply_state_zh": t["supply_state_zh"], "supply_state_id": tid["supply_state_id"],
                     "volume_state": det["flow"]["volume_state"], "volume_state_en": det["flow"]["volume_state_en"],
                     "volume_state_ja": t["volume_state_ja"], "volume_state_zh": t["volume_state_zh"], "volume_state_id": tid["volume_state_id"],
                     "tv_state": det["flow"]["tv_state"], "tv_state_en": det["flow"]["tv_state_en"],
                     "tv_state_ja": t["tv_state_ja"], "tv_state_zh": t["tv_state_zh"], "tv_state_id": tid["tv_state_id"],
                     "supply_score": det["flow"]["supply_score"], "volume_score": det["flow"]["volume_score"],
                     "tv_score": det["flow"]["tv_score"]},
            "momentum": {"rsi": det["momentum"]["rsi"], "state": det["momentum"]["state"], "state_en": det["momentum"]["state_en"],
                         "state_ja": t["momentum_state_ja"], "state_zh": t["momentum_state_zh"], "state_id": tid["momentum_state_id"],
                         "rebound": det["momentum"]["rebound"], "note": det["momentum"]["note"], "note_en": det["momentum"]["note_en"],
                         "note_ja": t["momentum_note_ja"], "note_zh": t["momentum_note_zh"], "note_id": tid["momentum_note_id"],
                         "vol_cap_applied": det["momentum"].get("vol_cap_applied", False)},
            "value": {"state": det["value"]["state"], "state_en": det["value"]["state_en"],
                      "state_ja": t["value_state_ja"], "state_zh": t["value_state_zh"], "state_id": tid["value_state_id"]},
        },
        "phrases": phrase_lib.build_phrases(ind, scored, currency=currency, region=region,
                                           bench=(meta.get("benchmark_name_ja"), meta.get("benchmark_name_zh"), meta.get("benchmark_name_en"))),
        "notes": scored["notes"], "notes_en": scored["notes_en"],
        "notes_ja": t["notes_ja"], "notes_zh": t["notes_zh"], "notes_id": tid["notes_id"],
        "notices": scored["notices"], "notices_en": scored["notices_en"],
        "notices_ja": t["notices_ja"], "notices_zh": t["notices_zh"], "notices_id": tid["notices_id"],
        "v8": scored.get("v8"),
        "flags": scored["flags"],
        "missing": scored["missing"],
        "history_days": n,
        "market_cap": meta.get("market_cap"), "trading_value": meta.get("trading_value"),
        "market_cap_eok": meta.get("market_cap_eok"), "trading_value_eok": meta.get("trading_value_eok"),
        "benchmark": meta.get("benchmark"),
        "benchmark_name": meta.get("benchmark_name"), "benchmark_name_en": meta.get("benchmark_name_en"),
        "benchmark_name_ja": meta.get("benchmark_name_ja"), "benchmark_name_zh": meta.get("benchmark_name_zh"),
        "benchmark_name_id": meta.get("benchmark_name_en"),
        "currency_symbol": meta.get("currency_symbol"),
        "source": meta.get("source", {}),
    }
    return entry


def finalize_market(stocks, indices, meta, market_cfg, cfg):
    stocks.sort(key=lambda s: (-s["score"], -(s.get("market_cap") or 0), s["ticker"]))
    for i, s in enumerate(stocks, 1):
        s["rank"] = i
    dist = {"S": 0, "A": 0, "B": 0, "C": 0}
    for s in stocks:
        dist[s["grade"]] += 1
    movers = []
    for s in stocks:
        p = s.get("prev")
        if p and p["grade"] != s["grade"]:
            movers.append({
                "market_key": s["market_key"], "ticker": s["ticker"], "name": s["name"], "name_en": s["name_en"],
                "name_ko": s.get("name_ko"), "name_ja": s.get("name_ja"), "name_zh": s.get("name_zh"),
                "market": s["market"], "grade": s["grade"], "score": s["score"],
                "prev_grade": p["grade"], "prev_score": p["score"], "score_delta": p["delta"],
                "prev_tier": p["grade"], "tier": s["grade"],
                "direction": "up" if scoring.GRADE_RANK[s["grade"]] > scoring.GRADE_RANK[p["grade"]] else "down",
                "close": s["close"], "change_pct": s["change_pct"], "currency": s["currency"],
                "market_cap": s.get("market_cap"),
                "base_date": s["base_date"], "prev_date": p["date"], "kind": s["kind"],
            })
    # 정렬 규칙 (웹 등급변동 박스 · 종합카드와 동일):
    #   상승(▲) 전부 → 하락(▼) 전부, 상승은 도달 등급 S→A→B(동급이면 큰 상승폭 먼저),
    #   하락은 이탈 등급 S→A→B(동급이면 덜 내려간 쪽 먼저), 각 그룹 안은 시가총액 내림차순.
    def _mover_key(m):
        gr = scoring.GRADE_RANK
        to_r, from_r = gr.get(m["tier"], 0), gr.get(m["prev_tier"], 0)
        cap = m.get("market_cap") or 0
        if m["direction"] == "up":
            return (0, -to_r, from_r, -cap, -(m.get("score") or 0), m["ticker"])
        return (1, -from_r, -to_r, -cap, -(m.get("score") or 0), m["ticker"])
    movers.sort(key=_mover_key)
    meta = dict(meta)
    meta["distribution"] = dist
    meta["count"] = len(stocks)
    meta["tier_movers_count"] = {"up": sum(1 for m in movers if m["direction"] == "up"),
                                 "down": sum(1 for m in movers if m["direction"] == "down")}
    return {"meta": meta, "indices": indices, "stocks": stocks, "tier_movers": movers}


# --------------------------------------------------------------------------
# 지수 추세 등급 (v8 추세 3지표 · 10개국 공통 — 종목 카운트·트래커 미포함)
# --------------------------------------------------------------------------
def _apply_index_trend(idx_obj, bars, cfg):
    """indices 항목에 v8 추세 3지표(abv200·pos250·a50) 점수·등급을 채운다."""
    t = scoring.v8_index_score(bars, cfg)
    idx_obj.update({
        "score": t["score"], "grade": t["grade"],
        "abv200": t["abv200"], "a50": t["a50"], "pos250": t["pos250"],
        "trend": {"zbar": t["zbar"], "penalty": t["penalty"], "z": t["z"],
                   "ma50": t["ma50"], "ma200": t["ma200"], "history_days": t["history_days"]},
    })
    return idx_obj


# --------------------------------------------------------------------------
# KR
# --------------------------------------------------------------------------
def build_kr(cfg, market_cfg):
    rows = load_universe(market_cfg)
    names_en = {r["ticker"]: r["name_en"] for r in load_csv(os.path.join(ROOT, "config", "universe", "kr_names_en.csv"))}
    raw = os.path.join(ROOT, "data", "raw")

    index_series, index_by_date, indices_out = {}, {}, []
    for ix in market_cfg["indices"]:
        bars = load_json(os.path.join(raw, "index", f"{ix['code']}_day.json"))
        closes = [float(b["closePrice"]) for b in bars]
        index_by_date[ix["code"]] = {b["localDate"]: float(b["closePrice"]) for b in bars}
        close, prev = closes[-1], closes[-2]
        index_obj = {
            "code": ix["code"], "key": ix["code"], "name": ix.get("name_ko") or ix["name"],
            "name_ko": ix.get("name_ko") or ix["name"], "name_en": ix.get("name_en") or ix["name"],
            "close": round(close, 2), "change": round(close - prev, 2),
            "change_pct": round((close / prev - 1) * 100, 2) if prev else 0.0,
            "date": fmt_date(bars[-1]["localDate"]), "currency": "KRW",
        }
        indices_out.append(_apply_index_trend(index_obj, bars, cfg))

    # 1차 패스: 종목 데이터 로드 + 거래량 3피처(변형 A 정규화용) 수집 → 날짜별 시장 중앙값
    ctxs, vol_items = [], []
    for r in rows:
        ticker, mkt = r["ticker"], r["market"]
        bars = load_json(os.path.join(raw, "daily", f"{ticker}.json"))
        integration = load_json(os.path.join(raw, "integration", f"{ticker}.json"))
        basic = load_json(os.path.join(raw, "basic", f"{ticker}.json"))
        ic = integration.get("industryCode")
        ind_path = os.path.join(raw, "industry", f"{ic}.json")
        industry = load_json(ind_path) if (ic and os.path.exists(ind_path)) else {}
        bench = market_cfg["benchmark"][mkt]
        bench_names = market_cfg.get("benchmarks", {})
        bn = bench_names.get(bench, {"name": bench, "name_ko": bench})
        ind_now = indicators.compute_indicators(bars)
        vol_items.append((bars[-1]["localDate"], scoring.v8_features(ind_now)[0]))
        ind_prev = None
        if len(bars) >= 22:
            ind_prev = indicators.compute_indicators(bars[:-1])
            vol_items.append((bars[-2]["localDate"], scoring.v8_features(ind_prev)[0]))
        ctxs.append(dict(r=r, ticker=ticker, mkt=mkt, bars=bars, integration=integration, basic=basic,
                         ic=ic, industry=industry, bench=bench, bn=bn, ind_now=ind_now, ind_prev=ind_prev))
    vol_medians = _v8_volume_medians(vol_items)

    stocks = []
    for c in ctxs:
        r, ticker, mkt = c["r"], c["ticker"], c["mkt"]
        bars, integration, basic = c["bars"], c["integration"], c["basic"]
        ic, industry, bench, bn = c["ic"], c["industry"], c["bench"], c["bn"]
        scored = scoring.score_market("stock", bars, index_by_date[bench], cfg,
                                      kr={"integration": integration, "industry": industry, "basic": basic}, decimals=0,
                                      vol_medians=vol_medians.get(bars[-1]["localDate"]), ind=c["ind_now"])

        # T-1(직전 거래일) 평가 — 같은 엔진. 수급은 최근 스냅샷에서 당일을 제외한 4거래일 기준
        prev_scored = None
        if c["ind_prev"] is not None:
            integration_prev = dict(integration)
            deal = integration.get("dealTrendInfos") or []
            integration_prev["dealTrendInfos"] = deal[1:6]
            prev_scored = scoring.score_market("stock", bars[:-1], index_by_date[bench], cfg,
                                               kr={"integration": integration_prev, "industry": industry, "basic": basic}, decimals=0,
                                               vol_medians=vol_medians.get(bars[-2]["localDate"]), ind=c["ind_prev"])

        en_name = names_en.get(ticker, r["name"])
        meta = {
            "ticker": ticker, "name": r["name"], "name_en": en_name,
            "name_ko": r["name"], "name_ja": en_name, "name_zh": en_name,
            "market_key": "KR", "market": mkt, "group": mkt, "kind": "stock",
            "exchange": mkt,
            "sector": '', "sector_en": '',
            "industry": industry.get("name") or "", "industry_en": scoring.kr_industry_en(industry.get("name")) or "",
            "market_cap": int(float(r["market_cap_eok"] or 0)) * 100_000_000,
            "trading_value": int(float(r["trading_value_eok"] or 0)) * 100_000_000,
            "market_cap_eok": int(float(r["market_cap_eok"] or 0)),
            "trading_value_eok": int(float(r["trading_value_eok"] or 0)),
            "benchmark": bench, "benchmark_name": bn.get("name_ko") or bn.get("name"), "benchmark_name_en": bn.get("name") or bench,
            "benchmark_name_ja": bn.get("name_en") or bn.get("name") or bench,
            "benchmark_name_zh": bn.get("name_en") or bn.get("name") or bench,
            "source": {"provider": "NAVER Finance", "basic_traded_at": basic.get("localTradedAt"),
                       "basic_market_status": basic.get("marketStatus"),
                       "deal_trend_dates": [d.get("bizdate") for d in integration.get("dealTrendInfos", [])]},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency="KRW", indicator_nd=1, region="KR")
        e["industry_code"] = ic
        stocks.append(e)

    # 기준일은 설정 파일의 고정값이 아니라 실제 최신 봉 거래일을 따른다 (휴장일에는 직전 거래일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    dn = DATA_NOTE["KR"]
    meta_out = {
        "key": "KR", "market_key": "KR", "market": market_cfg["market"],
        "name": "한국 (KR)", "name_en": "Korea (KR)", "name_ja": "韓国 (KR)", "name_zh": "韩国 (KR)", "name_id": "Korea (KR)",
        "market_name": market_cfg.get("name", "국내주식"), "market_name_en": "Korea Stocks",
        "market_name_ja": "韓国株", "market_name_zh": "韩国股票",
        "currency": market_cfg.get("currency", "KRW"), "currency_symbol": "₩", "decimals": 0,
        "base_date": base_date, "base_label": f"{base_date} 정규장 종가 기준",
        "base_label_en": f"As of {us_date(base_date)} regular session close (KST)",
        "base_label_ja": f"{base_date} 大引け（KST）基準",
        "base_label_zh": f"截至 {base_date} 收盘（韩国时间）",
        "base_label_id": f"Per {base_date} penutupan sesi reguler (KST)",
        "timezone": market_cfg.get("timezone"), "model": "five",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "groups": [{"key": u["market"], "name": u["market"], "name_en": u["market"], "name_ja": u["market"], "name_zh": u["market"],
                    "expect": u["expect"], "rule": u["rule"]}
                   for u in market_cfg["universe"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg, "kr"),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN, "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
        "data_note": dn["ko"], "data_note_en": dn["en"], "data_note_ja": dn["ja"], "data_note_zh": dn["zh"],
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


# --------------------------------------------------------------------------
# 해외시장 (US · JP · HK)
# --------------------------------------------------------------------------
def build_overseas(cfg, market_cfg, key):
    """미국(US)·일본(JP)·홍콩/중국(HK) 공통 빌더 — Yahoo Finance 수집 데이터(data/raw_{market})를 사용한다."""
    rows = load_universe(market_cfg)
    raw = os.path.join(ROOT, "data", f"raw_{key.lower()}")
    peers = load_json(os.path.join(raw, "peers.json"))
    report = load_json(os.path.join(raw, "fetch_report.json"))
    overrides_path = os.path.join(ROOT, "config", "universe", f"{key.lower()}_overrides.csv")
    overrides_list = load_csv(overrides_path) if os.path.exists(overrides_path) else []
    overrides = {r["ticker"]: r for r in overrides_list}
    session = load_json(os.path.join(raw, "session.json")) if os.path.exists(os.path.join(raw, "session.json")) else {}

    currency = market_cfg.get("currency") or ("USD" if key == "US" else "JPY")
    decimals = market_cfg.get("decimals", DECIMALS.get(currency, 2))
    indicator_nd = 0 if decimals == 0 else 2
    symbol = market_cfg.get("currency_symbol") or ("$" if currency == "USD" else "")
    multi_currency = (currency == "MULTI")
    reg = REGION.get(key, ("미국", "US", "米国", "美国"))
    rko, ren = reg[0], reg[1]
    bench_cfg = market_cfg.get("benchmarks") or {}
    group_by_key = {g["key"]: g for g in market_cfg["groups"]}

    index_by_date = {}
    indices_out = []
    for ix in market_cfg["indices"]:
        code = ix["code"].strip("^")
        bars = load_json(os.path.join(raw, "index", f"{code}.json"))
        closes = [float(b["closePrice"]) for b in bars]
        index_by_date[ix["code"]] = {b["localDate"]: float(b["closePrice"]) for b in bars}
        close, prev = closes[-1], closes[-2]
        index_obj = {
            "code": ix["code"], "key": ix.get("key", code),
            "name": ix.get("name_ko") or ix["name"], "name_ko": ix.get("name_ko") or ix["name"],
            "name_en": ix.get("name_en") or ix["name"],
            "name_ja": ix.get("name_ja") or ix.get("name_en") or ix["name"],
            "name_zh": ix.get("name_zh") or ix.get("name_en") or ix["name"],
            "close": round(close, 2), "change": round(close - prev, 2),
            "change_pct": round((close / prev - 1) * 100, 2) if prev else 0.0,
            "date": fmt_date(bars[-1]["localDate"]), "currency": currency,
        }
        indices_out.append(_apply_index_trend(index_obj, bars, cfg))
    # 벤치마크 지수 일봉 (^NDX, ^SOX, ^HSCE 등 indices 밖 벤치마크 포함)
    for code in bench_cfg:
        if code in index_by_date:
            continue
        safe = code.strip("^")
        p = os.path.join(raw, "index", f"{safe}.json")
        if os.path.exists(p):
            bars = load_json(p)
            index_by_date[code] = {b["localDate"]: float(b["closePrice"]) for b in bars}

    # 1차 패스: 종목 데이터 로드 + 거래량 3피처(변형 A 정규화용) 수집 → 날짜별 시장 중앙값
    ctxs, vol_items = [], []
    for r in rows:
        t = r["ticker"]
        bars = load_json(os.path.join(raw, "daily", f"{t}.json"))
        fund = load_json(os.path.join(raw, "fundamentals", f"{t}.json"))
        # 종목별 통화 — 유럽 통합(EU)처럼 한 시장 안에 여러 통화(€·£·CHF·kr)가 섞인 경우
        stock_cur = currency
        stock_dec = decimals
        stock_ind_nd = indicator_nd
        stock_sym = symbol
        if multi_currency:
            stock_cur = fund.get("currency") or currency
            stock_sym, stock_dec = CURRENCY_INFO.get(stock_cur, (stock_cur, 2))
            stock_ind_nd = 0 if stock_dec == 0 else 2
        # 조기 폐장(반일 거래) 보정: 최신 거래일 정규장이 짧으면 정규장 기준으로 거래량 환산
        sess = session.get(t) or {}
        vol_factor = 1.0
        if sess.get("early_close") and sess.get("session_hours") and bars and bars[-1]["localDate"] == sess.get("date"):
            vol_factor = sess.get("volume_factor") or round((sess.get("standard_hours") or 6.5) / sess["session_hours"], 3)
            bars = copy.deepcopy(bars)
            bars[-1]["accumulatedTradingVolume"] = int(round((bars[-1].get("accumulatedTradingVolume") or 0) * vol_factor))
        bench = r["benchmark"]
        bn = bench_cfg.get(bench, {"name": bench, "name_ko": bench})
        kind = r["kind"]
        bench_name = (bn.get("name_ko") or bn.get("name") or bench, bn.get("name") or bn.get("name_en") or bench)
        us_ctx = {"fundamentals": fund, "peers": peers, "sector": fund.get("sector"),
                  "benchmark_name": bench_name, "region": (rko, ren)}
        ind_now = indicators.compute_indicators(bars)
        vol_items.append((bars[-1]["localDate"], scoring.v8_features(ind_now)[0]))
        ind_prev = None
        if len(bars) >= 22:
            ind_prev = indicators.compute_indicators(bars[:-1])
            vol_items.append((bars[-2]["localDate"], scoring.v8_features(ind_prev)[0]))
        ctxs.append(dict(r=r, t=t, bars=bars, fund=fund, stock_cur=stock_cur, stock_dec=stock_dec,
                         stock_ind_nd=stock_ind_nd, stock_sym=stock_sym, sess=sess, vol_factor=vol_factor,
                         bench=bench, bn=bn, kind=kind, bench_name=bench_name, us_ctx=us_ctx,
                         ind_now=ind_now, ind_prev=ind_prev))
    vol_medians = _v8_volume_medians(vol_items)

    stocks = []
    for c in ctxs:
        r, t = c["r"], c["t"]
        bars, fund = c["bars"], c["fund"]
        stock_cur, stock_dec = c["stock_cur"], c["stock_dec"]
        stock_ind_nd, stock_sym = c["stock_ind_nd"], c["stock_sym"]
        sess, vol_factor = c["sess"], c["vol_factor"]
        bench, bn, kind = c["bench"], c["bn"], c["kind"]
        bench_name, us_ctx = c["bench_name"], c["us_ctx"]
        scored = scoring.score_market(kind, bars, index_by_date[bench], cfg, us=us_ctx, decimals=stock_dec,
                                      vol_medians=vol_medians.get(bars[-1]["localDate"]), ind=c["ind_now"])
        prev_scored = None
        if c["ind_prev"] is not None:
            prev_scored = scoring.score_market(kind, bars[:-1], index_by_date[bench], cfg, us=us_ctx, decimals=stock_dec,
                                               vol_medians=vol_medians.get(bars[-2]["localDate"]), ind=c["ind_prev"])
        vol_today = int(bars[-1].get("accumulatedTradingVolume") or 0)
        tv_today = float(bars[-1]["closePrice"]) * vol_today
        kind_label = scoring_kind_label(kind, key)
        g = group_by_key.get(r["group"], {})
        en_name = r.get("name_en") or r["name"]
        meta = {
            "ticker": t, "name": r["name"], "name_en": en_name,
            "name_ko": r.get("name_ko") or r["name"],
            "name_ja": r.get("name_ja") or en_name,
            "name_zh": r.get("name_zh") or en_name,
            "market_key": key, "market": r["exchange"], "group": r["group"], "kind": kind,
            "exchange": r["exchange"] + " · " + key,
            "currency_symbol": stock_sym,
            "sector": fund.get("sector") or kind_label[0], "sector_en": fund.get("sector") or kind_label[0],
            "industry": fund.get("industry") or kind_label[1], "industry_en": fund.get("industry") or kind_label[1],
            "market_cap": fund.get("marketCap"), "trading_value": round(tv_today, 0),
            "market_cap_eok": None, "trading_value_eok": None,
            "benchmark": bench, "benchmark_name": bench_name[0], "benchmark_name_en": bench_name[1],
            "benchmark_name_ja": bn.get("name_ja") or bench_name[1], "benchmark_name_zh": bn.get("name_zh") or bench_name[1],
            "source": {"provider": "Yahoo Finance", "history_days": report["tickers"][t]["history_days"],
                       "first_date": report["tickers"][t]["first_date"], "status": report["tickers"][t]["status"],
                       "override": overrides.get(t),
                       "session_hours": sess.get("session_hours"), "volume_factor": vol_factor},
        }
        e = make_entry(meta, scored, prev_scored, bars, currency=stock_cur, indicator_nd=stock_ind_nd, decimals=stock_dec, region=key)
        e["name_ko"] = meta["name_ko"]
        e["invert"] = (r.get("invert") == "1")
        e["group_label"] = [g.get("name_en") or r["group"], g.get("name") or r["group"],
                            g.get("name_ja") or g.get("name_en") or r["group"], g.get("name_zh") or g.get("name_en") or r["group"]]
        stocks.append(e)

    # 기준일은 실제 최신 봉 거래일을 따른다 (조기 폐장일·휴장일에도 최신 종가일 유지).
    all_dates = [s["base_date"] for s in stocks] + [i["date"] for i in indices_out]
    base_date = max(set(all_dates), key=lambda d: (all_dates.count(d), d)) if all_dates else market_cfg["base_date"]
    if key == "EU" and all_dates:
        # 유럽은 거래소별 휴장일이 달라 종목·지수의 최신 봉 날짜가 섞일 수 있다(예: 런던 휴장).
        # 가장 최근 날짜가 전체 항목의 20% 이상이면 그 날을 시장 기준일로 본다 —
        # 일부 거래소의 수집 데이터가 전일 값으로 남아도 기준일이 뒤로 밀리지 않게 한다.
        latest = max(all_dates)
        if all_dates.count(latest) >= max(2, int(math.ceil(0.2 * len(all_dates)))):
            base_date = latest
    tz_lab, tz_code, tz_ja, tz_zh = TZ_TEXT.get(key, ("(ET)", "ET", "米国東部時間", "美东时间"))
    dn = DATA_NOTE.get(key, DATA_NOTE["US"])
    if key == "EU":
        eu_names = {"name": "유럽 (영국·스위스 포함)", "name_en": "Europe (incl. UK/CH)", "name_ja": "欧州（英国・スイス含む）",
                    "name_zh": "欧洲（含英国·瑞士）", "name_id": "Eropa (termasuk Inggris/Swiss)"}
    else:
        eu_names = {"name": f"{rko} ({key})", "name_en": f"{ren} ({key})", "name_ja": f"{reg[2]} ({key})",
                    "name_zh": f"{reg[3]} ({key})", "name_id": f"{ren} ({key})"}
    meta_out = {
        "key": key, "market_key": key, "market": market_cfg["market"],
        **eu_names,
        "market_name": market_cfg.get("name"), "market_name_en": market_cfg.get("name_en"),
        "market_name_ja": market_cfg.get("name_ja"), "market_name_zh": market_cfg.get("name_zh"),
        "currency": currency, "currency_symbol": symbol, "decimals": decimals,
        "base_date": base_date,
        "base_label": f"{base_date} 정규장 종가 기준 {tz_lab}",
        "base_label_en": f"As of {us_date(base_date)} regular session close {tz_lab}",
        "base_label_ja": f"{base_date} 大引け（{tz_code}）基準",
        "base_label_zh": f"截至 {base_date} 收盘（{tz_zh}）",
        "base_label_id": f"Per {base_date} penutupan sesi reguler ({tz_code})",
        "timezone": market_cfg.get("timezone"), "model": "hybrid",
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "scoring_version": cfg.get("version", ""),
        "weights": cfg["weights"],
        "etf_weights": cfg["etf"]["weights"],
        "groups": [{"key": g["key"], "name": g["name"], "name_en": g.get("name_en") or g["name"],
                    "name_ja": g.get("name_ja") or g.get("name_en") or g["name"],
                    "name_zh": g.get("name_zh") or g.get("name_en") or g["name"],
                    "expect": g["expect"], "rule": g["rule"]} for g in market_cfg["groups"]],
        "universe_rules": [{"market": u["market"], "expect": u["expect"], "rule": u["rule"]} for u in market_cfg["universe"]],
        "grade_scale": grade_scale(cfg, "default"),
        "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN, "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
        "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
        "leverage_warning_ja": DISCLAIMER_LEV_JA, "leverage_warning_zh": DISCLAIMER_LEV_ZH,
        "overrides": overrides_list,
        "data_note": dn["ko"], "data_note_en": dn["en"], "data_note_ja": dn["ja"], "data_note_zh": dn["zh"],
        "peers": peers.get("sectors", {}),
    }
    return finalize_market(stocks, indices_out, meta_out, market_cfg, cfg)


def scoring_kind_label(kind, key="US"):
    if kind == "etf":
        return ("Index / Dividend / Sector ETF", "ETF — index, dividend, sector basket")
    if kind == "lev":
        return ("Leveraged ETF", "Daily 3x leveraged ETF")
    if kind == "inv":
        return ("Inverse ETF", "Daily -3x inverse ETF")
    return ("US Stock", "US equity") if key == "US" else ("Stock", "Equity")


def scoring_group_label(g):
    return {
        "etf": ("지수·배당·섹터 ETF", "Index · Dividend · Sector ETF"),
        "lev": ("레버리지·인버스 ETF", "Leveraged · Inverse ETF"),
        "ai": ("AI·반도체·메모리·파운드리", "AI · Semiconductors · Memory · Foundry"),
        "big": ("빅테크·플랫폼·고변동 성장주", "Big Tech · Platforms · High-Vol Growth"),
        "bal": ("균형형 섹터 주도주", "Balanced Sector Leaders"),
    }.get(g, (g, g))


def grade_scale(cfg, group="default"):
    out = []
    th = (cfg.get("v8") or {}).get("thresholds", {}).get(group) or cfg["grades"]
    for g in ("S", "A", "B", "C"):
        out.append({"grade": g, "min": th.get(g, cfg["grades"][g]), "theme": cfg["grade_theme"][g],
                    "theme_en": cfg["grade_theme_en"][g],
                    "theme_ja": (cfg.get("grade_theme_ja") or {}).get(g, cfg["grade_theme_en"][g]),
                    "theme_zh": (cfg.get("grade_theme_zh") or {}).get(g, cfg["grade_theme_en"][g]),
                    "theme_id": (cfg.get("grade_theme_id") or {}).get(g, cfg["grade_theme_en"][g])})
    return out


# --------------------------------------------------------------------------
# 산출물
# --------------------------------------------------------------------------
MARKET_ORDER = ["KR", "US", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"]


def _paths():
    site_data = os.path.join(ROOT, "site", "data")
    os.makedirs(site_data, exist_ok=True)
    out = {k: os.path.join(site_data, f"{k.lower()}_latest.json") for k in MARKET_ORDER}
    out["GLOBAL"] = os.path.join(site_data, "global_latest.json")
    return out


def write_market(out, market_key):
    paths = _paths()
    payload = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    with open(paths[market_key], "w", encoding="utf-8") as f:
        f.write(payload)
    proc_dir = os.path.join(ROOT, "data", "processed")
    os.makedirs(proc_dir, exist_ok=True)
    with open(os.path.join(proc_dir, f"{market_key.lower()}_scored.json"), "w", encoding="utf-8") as f:
        f.write(payload)
    return paths[market_key]


def write_global(cfg):
    paths = _paths()
    markets = {}
    for k in MARKET_ORDER:
        if os.path.exists(paths[k]):
            markets[k] = load_json(paths[k])
    order = [k for k in MARKET_ORDER if k in markets]
    movers = []
    for k in order:
        movers.extend(markets[k].get("tier_movers", []))
    movers.sort(key=lambda m: (0 if m["direction"] == "up" else 1, -abs(scoring.GRADE_RANK[m["tier"]] - scoring.GRADE_RANK[m["prev_grade"]]), -abs(m["score_delta"])))
    g = {
        "meta": {
            "service": SERVICE, "service_en": SERVICE_EN, "site": SITE,
            "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "scoring_version": cfg.get("version", ""),
            "market_order": order,
            "markets": {k: markets[k]["meta"] for k in order},
            "disclaimer": DISCLAIMER, "disclaimer_en": DISCLAIMER_EN,
            "disclaimer_ja": DISCLAIMER_JA, "disclaimer_zh": DISCLAIMER_ZH,
            "leverage_warning": DISCLAIMER_LEV, "leverage_warning_en": DISCLAIMER_LEV_EN,
            "leverage_warning_ja": DISCLAIMER_LEV_JA, "leverage_warning_zh": DISCLAIMER_LEV_ZH,
        },
        "markets": {k: {"indices": markets[k]["indices"], "stocks": markets[k]["stocks"],
                        "tier_movers": markets[k].get("tier_movers", [])} for k in order},
        "tier_movers": movers,
    }
    with open(paths["GLOBAL"], "w", encoding="utf-8") as f:
        json.dump(g, f, ensure_ascii=False, separators=(",", ":"))
    return paths["GLOBAL"]


# --------------------------------------------------------------------------
# 검증
# --------------------------------------------------------------------------
def run_check(out, cfg, market_cfg, market_key):
    checks = []
    ok_all = True
    stocks = out["stocks"]
    base_date = out["meta"]["base_date"]
    uni = load_universe(market_cfg)

    def add(name, ok, detail, warn=False):
        # warn=True: 결과와 무관하게 통과(WARN)로만 기록하는 참고 체크
        nonlocal ok_all
        checks.append((name, ok, detail, warn))
        if not warn:
            ok_all &= ok

    # 1) 종목 수 · 유니버스 일치
    expect_total = sum(u["expect"] for u in market_cfg["universe"])
    if market_key == "KR":
        uni_keys = {(u.get("market"), u["ticker"]) for u in uni}
        out_keys = {(s["market"], s["ticker"]) for s in stocks}
    else:
        uni_keys = {u["ticker"] for u in uni}
        out_keys = {s["ticker"] for s in stocks}
    uniq = len({s["ticker"] for s in stocks}) == len(stocks)
    ok = len(stocks) == expect_total == len(uni) and uni_keys == out_keys and uniq
    if market_key == "KR":
        exp = {u["market"]: u["expect"] for u in market_cfg["universe"]}
        by = {}
        for s in stocks:
            by[s["market"]] = by.get(s["market"], 0) + 1
        detail = f"KOSPI {by.get('KOSPI', 0)}/{exp.get('KOSPI')} + KOSDAQ {by.get('KOSDAQ', 0)}/{exp.get('KOSDAQ')} = {len(stocks)}"
    else:
        exp = {g["key"]: g["expect"] for g in market_cfg["groups"]}
        by = {}
        for s in stocks:
            by[s["group"]] = by.get(s["group"], 0) + 1
        detail = " · ".join(f"{k} {by.get(k, 0)}/{v}" for k, v in exp.items()) + f" = {len(stocks)}"
    add(f"종목 수 {expect_total}/{expect_total} 및 유니버스 CSV 일치", ok, detail)

    # 2) 종가 유효성
    bad = [s["ticker"] for s in stocks if not (s["close"] and s["close"] > 0)]
    add("종가 유효성(>0)", not bad, f"{len(stocks) - len(bad)}/{len(stocks)} 유효" + (f", 이상: {bad}" if bad else ""))

    # 3) 기준일 일치 (EU: 거래소별 휴장일이 달라 종목·지수별 최신 거래일이 다를 수 있어 최신 2거래일 허용 —
    #    예: 런던증권거래소만 휴장한 날(LSE 박싱데이 대체공휴일 등)엔 LSE 종목 6개와 ^FTSE 지수가 전 거래일 값 유지)
    all_dates = sorted(set([s["base_date"] for s in stocks] + [i["date"] for i in out["indices"]]))
    if market_key == "EU":
        allowed = set(all_dates[-2:])
        latest_date = all_dates[-1]
        bad_stocks = [s for s in stocks if s["base_date"] not in allowed]
        bad_idx = [i["code"] for i in out["indices"] if i["date"] not in allowed]
        stale_idx = [f"{i['code']} {i['date']}" for i in out["indices"] if i["date"] != base_date]
        detail = (f"교환소별 최신 거래일 {', '.join(sorted(allowed))} · 일봉 "
                  f"{len(stocks) - len(bad_stocks)}/{len(stocks)}, 지수 {len(out['indices']) - len(bad_idx)}/{len(out['indices'])}"
                  + (f" (휴장 거래소 지수 전 거래일 유지: {', '.join(stale_idx)})" if stale_idx else ""))
        if not bad_stocks and not bad_idx:
            add(f"기준일 정합(교환소별 최신 거래일 {base_date} 기준)", True, detail)
        else:
            # 거래소(국가)별 부분 휴장으로 소수 종목이 직전 1~2거래일 종가를 유지하는 경우 → FAIL 대신 WARN으로 통과.
            #   조건: ① 최신 2거래일 창에 속한 종목이 80% 이상
            #         ② 나머지 소수 종목은 직전 2거래일 이내(최근 4개 관측 거래일 창) 날짜이고 종가 유효
            #         ③ 지수도 최신 2거래일 창 안 / ④ 시장 기준일이 최신 거래일과 같음
            recent_back = set(all_dates[-4:])
            in_window = (len(stocks) - len(bad_stocks)) / max(1, len(stocks))
            lag_ok = all(s["base_date"] in recent_back and (s.get("close") or 0) > 0 for s in bad_stocks)
            warn_ok = in_window >= 0.8 and lag_ok and not bad_idx and base_date == latest_date
            lag_txt = ", ".join(f"{s['ticker']} {s['base_date']}" for s in bad_stocks[:5])
            if warn_ok:
                detail += (f" — 최신 2거래일 창 {in_window * 100:.0f}% · 휴장 거래소 소수 {len(bad_stocks)}종목이 "
                           f"직전 1~2거래일 종가 유지({lag_txt}) → WARN으로 통과")
                add(f"기준일 정합(교환소별 최신 거래일 {base_date} 기준)", False, detail, warn=True)
            else:
                detail += f", 이상: {[s['ticker'] for s in bad_stocks][:5] + bad_idx[:5]}"
                add(f"기준일 정합(교환소별 최신 거래일 {base_date} 기준)", False, detail)
    else:
        bad_date = [s["ticker"] for s in stocks if s["base_date"] != base_date]
        bad_idx = [i["code"] for i in out["indices"] if i["date"] != base_date]
        add(f"기준일 일치({base_date})", not bad_date and not bad_idx,
            f"일봉 {len(stocks) - len(bad_date)}/{len(stocks)}, 지수 {len(out['indices']) - len(bad_idx)}/{len(out['indices'])}")
        if market_key == "KR":
            # 외인·기관 수급(dealTrendInfos)은 v8 TrendFlow 점수(6피처 95% + 보조 3축 5%)에 쓰이지 않는다.
            # 장 마감 직후에는 네이버 금융 수급 스냅샷의 당일치가 늦게 반영될 수 있어(0/89 등)
            # 수급 최신일 미확보는 FAIL이 아닌 WARN으로만 남기고 통과시킨다(일봉·지수 누락은 위 체크에서 계속 FAIL).
            bad_deal = [s["ticker"] for s in stocks if not s["source"].get("deal_trend_dates")
                        or s["source"]["deal_trend_dates"][0] != base_date.replace("-", "")]
            add("KR 외인·기관 수급 최신일(참고·v8 점수 미반영)", not bad_deal,
                f"수급 최신일 {len(stocks) - len(bad_deal)}/{len(stocks)}"
                + (f" — {len(bad_deal)}종목 당일 수급 미반영, WARN으로 통과" if bad_deal else ""),
                warn=True)

    # 4) v8 95:5 통합 점수·등급 정합성 — 6피처 TrendFlow(95%) + 보조 3축(5%) 재계산 일치·등급 경계
    group = "kr" if market_key == "KR" else "default"
    th = ((cfg.get("v8") or {}).get("thresholds") or {}).get(group) or cfg["grades"]
    mix = (cfg.get("v8") or {}).get("mix") or {}
    tf_w = float(mix.get("tf_weight", 0.95)); aux_w = float(mix.get("aux_weight", 0.05))
    bad_score = []
    for s in stocks:
        v = s.get("v8") or {}
        f = v.get("features") or {}
        try:
            calc = scoring.v8_score_calc(scoring.v8_feature_inputs(v), cfg, group)
            aux_p = v.get("aux") or {}
            exp_aux = (float(aux_p.get("rs", 50.0)) + float(aux_p.get("mom", 50.0)) + float(aux_p.get("val", 50.0))) / 3.0
            exp_final = max(0.0, min(100.0, tf_w * calc["score"] + aux_w * exp_aux))
            exp = round(exp_final, 1)
            exp_g = "S" if exp_final >= th["S"] else "A" if exp_final >= th["A"] else "B" if exp_final >= th["B"] else "C"
            uni = s.get("unified") or []
            uni_ok = (len(uni) == 5 and [u.get("key") for u in uni] == ["trend", "flow", "rs", "mom", "val"]
                      and all(0 <= float(u.get("score", -1)) <= 100 for u in uni)
                      and abs(sum(float(u.get("weight", 0)) for u in uni) - 100.0) < 0.02)
        except Exception:
            bad_score.append(s["ticker"])
            continue
        bd, bm = s.get("breakdown") or {}, s.get("breakdown_max") or {}
        bd_ok = set(bd.keys()) == set(scoring.V8_FEATURES) and all(-1e-9 <= bd[k] <= bm.get(k, 100) + 1e-9 for k in bd)
        lev_ok = (s.get("flags") or {}).get("leveraged") and s["grade"] == "B" and \
            scoring.GRADE_RANK[exp_g] >= scoring.GRADE_RANK["B"]
        if not (abs(s["score"] - exp) < 0.101 and (s["grade"] == exp_g or lev_ok) and bd_ok and uni_ok and s["grade"] in "SABC"):
            bad_score.append(s["ticker"])
    add("v8 95:5 통합 점수·등급 정합성(6피처×0.95 + 보조3축×0.05 재계산 일치·등급 경계·5줄 막대)", not bad_score, f"{len(stocks) - len(bad_score)}/{len(stocks)} 정상" +
        (f", 이상: {bad_score[:5]}" if bad_score else ""))

    # 5) 등급 분포
    d = out["meta"]["distribution"]
    add("등급 분포", True, f"S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']} (합 {sum(d.values())})")

    # 6) 등급 변동(T-1 vs T)
    no_prev = [s["ticker"] for s in stocks if not s.get("prev") or not s["prev"].get("grade")]
    bad_delta = [s["ticker"] for s in stocks if s.get("prev") and abs((s["score"] - s["prev"]["score"]) - s["prev"]["delta"]) > 1e-6]
    bad_prev_date = [s["ticker"] for s in stocks if s.get("prev") and s["prev"]["date"] >= s["base_date"]]
    exp_movers = {(s["ticker"], s["prev"]["grade"], s["grade"]) for s in stocks if s.get("prev") and s["prev"]["grade"] != s["grade"]}
    got_movers = {(m["ticker"], m["prev_tier"], m["tier"]) for m in out["tier_movers"]}
    ok = not no_prev and not bad_delta and not bad_prev_date and exp_movers == got_movers
    add("등급 변동(T-1 vs T) 산출", ok,
        f"전일 점수 보유 {len(stocks) - len(no_prev)}/{len(stocks)}, 변동 {len(out['tier_movers'])}종목"
        f"(상향 {out['meta']['tier_movers_count']['up']}·하향 {out['meta']['tier_movers_count']['down']})" +
        (f", 이상: {no_prev + bad_delta + bad_prev_date}" if (no_prev or bad_delta or bad_prev_date) else ""))

    # 7) 5개국어(ko·en·ja·zh·id) 문구 완성도
    langs = ("ko", "en", "ja", "zh", "id")
    bad_lang = [s["ticker"] for s in stocks
                if not s.get("name_en") or not s.get("name_ko") or not s.get("name_ja") or not s.get("name_zh") or not s.get("name_id")
                or not s.get("theme_en") or not s.get("theme_ja") or not s.get("theme_zh") or not s.get("theme_id")
                or not all(s["phrases"].get(lg, {}).get(k, {}).get("text") for lg in langs for k in ("trend", "flow", "value", "indicators"))
                or not s["signals"]["trend"].get("structure_state_en") or not s["signals"]["trend"].get("structure_state_ja") or not s["signals"]["trend"].get("structure_state_zh") or not s["signals"]["trend"].get("structure_state_id")
                or not s["signals"]["rs"].get("state_en") or not s["signals"]["rs"].get("state_ja") or not s["signals"]["rs"].get("state_zh") or not s["signals"]["rs"].get("state_id")
                or not s["valuation"].get("value_state_ja") or not s["valuation"].get("value_state_zh") or not s["valuation"].get("value_state_id")
                or not s["levels"].get("support_basis_id") or not s["levels"].get("resistance_basis_id")]
    add("5개국어(ko·en·ja·zh·id) 문구 완성도", not bad_lang, f"{len(stocks) - len(bad_lang)}/{len(stocks)} 완비" +
        (f", 이상: {bad_lang[:5]}" if bad_lang else ""))

    # 8) 정배열 필수·당일 급등 상한 게이트 — 정배열 미충족 주식·당일 급등주는 S·A 불가(최대 B)
    bad_align = [s["ticker"] for s in stocks
                 if s["model"] == "five" and not s["flags"]["bullish_align"] and s["grade"] in ("S", "A")]
    bad_surge = [s["ticker"] for s in stocks if s["flags"]["surge"] and s["grade"] in ("S", "A")]
    n_align = sum(1 for s in stocks if s["model"] == "five" and not s["flags"]["bullish_align"])
    n_surge = sum(1 for s in stocks if s["flags"]["surge"])
    add("정배열 미충족 주식·당일 급등주 최대 B 상한", not bad_align and not bad_surge,
        f"정배열 미충족 주식 {n_align}종목 중 S·A {len(bad_align)} · 당일 급등 {n_surge}종목 중 S·A {len(bad_surge)}" +
        (f", 이상: {(bad_align + bad_surge)[:5]}" if (bad_align or bad_surge) else ""))

    # 9) B상한 연쇄 강등 방지 — 점수 70점 이상(S·A 구간) 종목은 방어 게이트 상한으로 B가 되어도
    #    손익비 1.5 미만 강등으로 C까지 내려가지 않고 최소 B를 유지한다
    a_cut = cfg["grades"]["A"]
    bad_cascade = [s["ticker"] for s in stocks if s["score"] >= a_cut and s["grade"] == "C"]
    n_high = sum(1 for s in stocks if s["score"] >= a_cut)
    n_cap_b = sum(1 for s in stocks if s["score"] >= a_cut and s["grade"] == "B")
    add("70점 이상 종목 최소 B 유지(B상한 연쇄 강등 방지)", not bad_cascade,
        f"70점 이상 {n_high}종목 중 B {n_cap_b} · C {len(bad_cascade)}" +
        (f", 이상: {bad_cascade[:5]}" if bad_cascade else ""))

    # 10) 지지대 폭 ATR 연동 상한(2.0~3.5%) 준수 — 가격 최소 단위 반올림 여유 포함
    over_band = []
    widths = []
    for s in stocks:
        lv = s["levels"]
        ind = s["indicators"]
        close = s["close"] or 0
        atr = ind.get("atr") or close * 0.02
        band = min(0.035, max(0.02, (atr / close) * 0.8)) * 100.0 if close else 0.0
        smin, smax = lv.get("support_min") or 0, lv.get("support_max") or 0
        dec = s.get("decimals") or 0
        unit = 1.0 if not dec else 10 ** (-dec)
        tol = (100.0 * unit / smin + 0.02) if smin > 0 else 0.0
        width = (smax / smin - 1.0) * 100.0 if smin > 0 else 0.0
        widths.append(width)
        if smin > smax or smin <= 0 or width > band + tol:
            over_band.append(s["ticker"])
    add("지지대 폭 ATR 연동 상한(2.0~3.5%) 준수", not over_band,
        f"{len(stocks)}종목 · 최대 폭 {max(widths) if widths else 0:.2f}%" +
        (f", 이상: {over_band[:5]}" if over_band else ""))

    # 10-1) 지수 추세 등급 — 10개국 지수 v8 추세 3지표(abv200·pos250·a50) 재계산 일치·기본 경계
    bad_ix = []
    for i in out["indices"]:
        try:
            calc = scoring.v8_index_score_calc({k: i.get(k) for k in scoring.V8_INDEX_FEATURES}, cfg)
            exp_score = round(calc["score"], 1)
        except Exception:
            bad_ix.append(i.get("code"))
            continue
        if (i.get("score") is None or i.get("grade") not in "SABC"
                or abs(float(i["score"]) - exp_score) > 0.101 or i["grade"] != calc["grade"]
                or i.get("abv200") is None or i.get("a50") is None or i.get("pos250") is None):
            bad_ix.append(i.get("code"))
    add("지수 추세 등급(3지표 v8 재계산 일치·기본 경계)", not bad_ix,
        f"{len(out['indices'])}개 지수 " + ", ".join(f"{i.get('key') or i.get('code')} {i.get('grade')}({i.get('score')})" for i in out["indices"])
        + (f", 이상: {bad_ix}" if bad_ix else ""))

    # 11) 최소 익절 거리(+3.0%)·손익비 1.0 확보
    bad_dist = [s["ticker"] for s in stocks
                if (s["levels"].get("pct_to_resistance_from_close") or 0) < 3.0 - 1e-9
                or (s["levels"].get("risk_reward") or 0) < 1.0 - 1e-9]
    min_gain = min((s["levels"].get("pct_to_resistance_from_close") or 0) for s in stocks) if stocks else 0
    min_rr_v = min((s["levels"].get("risk_reward") or 0) for s in stocks) if stocks else 0
    add("최소 익절 거리(+3.0%)·손익비 1.0 확보", not bad_dist,
        f"최소 현재가 대비 {min_gain:+.2f}% · 최소 손익비 {min_rr_v:.2f}" +
        (f", 이상: {bad_dist[:5]}" if bad_dist else ""))

    # 11-1) 하방 이탈 < 지지 참고대 하단 순서 (지지 참고대가 이탈선 아래/같은 역전 0건)
    bad_order_rb = [s["ticker"] for s in stocks
                    if s["levels"].get("exit") is None or s["levels"].get("support_min") is None
                    or not (float(s["levels"]["exit"]) < float(s["levels"]["support_min"]))]
    add("하방 이탈 < 지지 참고대 하단 순서(역전 0건)", not bad_order_rb,
        f"{len(stocks) - len(bad_order_rb)}/{len(stocks)} 정상" +
        (f", 이상: {bad_order_rb[:5]}" if bad_order_rb else ""))

    if market_key == "US":
        lev = [s for s in stocks if s["kind"] in ("lev", "inv")]
        bad_lev = [s["ticker"] for s in lev if s["grade"] not in ("B", "C")]
        warn_ok = all(any("감쇠" in n for n in s["notices"]) for s in lev)
        add("레버리지·인버스 최대 B 상한·감쇠 경고", not bad_lev and warn_ok,
            f"대상 {len(lev)}종목 · 상한 위반 {len(bad_lev)} · 경고 문구 {sum(1 for s in lev if any('감쇠' in n for n in s['notices']))}/{len(lev)}")
        nl = [s for s in stocks if s["flags"]["new_listing"]]
        nl_ok = all(any("상장 초기" in n for n in s["notices"]) for s in nl)
        add("신규 상장 결측 보정·안내", nl_ok,
            ", ".join(f"{s['ticker']}({s['history_days']}거래일, missing={','.join(s['missing']) or '없음'})" for s in nl) or "대상 없음")
        etf_ok = all(s["model"] == "v8" and set(s["breakdown"].keys()) == set(scoring.V8_FEATURES) for s in stocks)
        add("v8 TrendFlow 전 종목 적용(ETF·레버리지 포함)", etf_ok,
            f"{len(stocks)}종목 모두 v8 · ETF {sum(1 for s in stocks if s['kind'] != 'stock')}종목 포함")
        ov = os.path.join(ROOT, "config", "universe", "us_overrides.csv")
        add("overrides.csv 기록", os.path.exists(ov), f"{len(out['meta'].get('overrides', []))}행")
    if market_key in ("JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"):
        # 1년 일봉 완전성(거래정지·장기 누락 없음) + 펀더멘털 조회 안정성
        short = [f"{s['ticker']}({s['history_days']}일)" for s in stocks if s["history_days"] < 230]
        no_fund = [s["ticker"] for s in stocks if not (s.get("market_cap") and s["valuation"].get("pbr") is not None
                                                        and s["valuation"].get("eps") is not None)]
        add("1년 일봉 완전성(거래일 ≥230·거래정지 없음)", not short,
            f"{len(stocks) - len(short)}/{len(stocks)} 완전" + (f", 이상: {short[:5]}" if short else ""))
        add("펀더멘털 조회 안정(시총·PBR·EPS)", not no_fund,
            f"{len(stocks) - len(no_fund)}/{len(stocks)} 확보" + (f", 이상: {no_fund[:5]}" if no_fund else ""))
    return ok_all, checks


def fmt_price(v, currency):
    if currency == "KRW":
        return f"{v:,.0f}원"
    if currency == "JPY":
        return f"¥{v:,.0f}"
    if currency == "HKD":
        return f"HK${v:,.2f}"
    if currency == "TWD":
        return f"NT${v:,.2f}"
    if currency == "INR":
        return f"₹{v:,.2f}"
    if currency == "CAD":
        return f"C${v:,.2f}"
    if currency == "AUD":
        return f"A${v:,.2f}"
    if currency == "IDR":
        return f"Rp {v:,.0f}"
    if currency == "EUR":
        return f"€{v:,.2f}"
    if currency == "GBP":
        return f"£{v:,.2f}"
    if currency == "CHF":
        return f"CHF {v:,.2f}"
    if currency in ("DKK", "SEK", "NOK"):
        return f"kr {v:,.2f}"
    return f"${v:,.2f}"


def print_summary(out, market_key):
    m = out["meta"]
    print(f"\n[{SERVICE}] {m['name']} · {m['base_label']} · {m['count']}종목")
    for ix in out["indices"]:
        print(f"  {ix['name']}: {ix['close']:,.2f} ({ix['change_pct']:+.2f}%)  [{ix.get('grade', '-')} {ix.get('score', '-')}점 · 200일선 {ix.get('abv200', '-')} · 범위 {ix.get('pos250', '-')} · 50>200 {ix.get('a50', '-')}]")
    d = m["distribution"]
    print(f"  등급 분포: S {d['S']} · A {d['A']} · B {d['B']} · C {d['C']}")
    print("\n  상위 15종목:")
    for s in out["stocks"][:15]:
        b = s["breakdown"]
        px = fmt_price(s["close"], s["currency"])
        print(f"  {s['rank']:2d}. [{s['grade']}] {s['ticker']:<9} {s['name']:<16} {s['score']:>5}점  "
              f"(200일 {b['abv200']:>4}·범위 {b['pos250']:>4}·50>200 {b['a50']:>4}·거래량 {b['vr5']:>4}·대금 {b['tvt']:>4}·당일 {b['dayvol']:>4})  "
              f"{px:>12} {s['change_pct']:+6.2f}%  {s['market']}")
    mv = out["tier_movers"]
    print(f"\n  등급 변동(T-1→T): {len(mv)}종목 (상향 {m['tier_movers_count']['up']} · 하향 {m['tier_movers_count']['down']})")
    for x in mv[:30]:
        ar = "▲" if x["direction"] == "up" else "▼"
        print(f"  {ar} {x['ticker']:<9} {x['name']:<16} {x['prev_tier']}→{x['tier']}  ({x['prev_score']}→{x['score']}, {x['score_delta']:+})")


def run_signal_tracker_after_check():
    """GitHub Actions 전용: --check ALL PASS 직후 지지선 신호 트래커를 실행한다.

    - `.github/workflows/update-stocktier.yml`의 일일 커밋은 `stocktier/data/processed`와 `stocktier/site`를
      이미 `git add`하므로, 상태(`processed/signal_tracker_signals.json`·`signal_tracker_runs.jsonl`)와
      공개 데이터(`site/data/track_record.json`)가 같은 커밋에 자동으로 포함된다.
    - 로컬 실행(GITHUB_ACTIONS 미설정)에서는 아무 것도 하지 않는다.
    - 기존 신호 유실/초기화 방지 가드: 상태 파일이 없거나 신호가 0건이면 중단, 실행 전 신호가 모두 남아 있는지 확인.
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    repo_root = os.path.dirname(ROOT)
    tracker = os.path.join(repo_root, "signal_tracker", "tracker.py")
    state = os.path.join(ROOT, "data", "processed", "signal_tracker_signals.json")
    if not os.path.exists(tracker):
        print("\n  [warn] signal_tracker/tracker.py 없음 — 신호 트래커를 건너뜁니다.")
        return
    if not os.path.exists(state):
        print(f"\n  [FAIL] 신호 트래커 상태 파일이 없습니다: {os.path.relpath(state, repo_root)} (초기화 방지 가드)")
        sys.exit(1)
    try:
        prev = json.load(open(state, encoding="utf-8")).get("signals", [])
    except Exception as exc:  # noqa: BLE001
        print(f"\n  [FAIL] 신호 트래커 상태 파일 읽기 실패: {exc}")
        sys.exit(1)
    if not prev:
        print("\n  [FAIL] 신호 트래커 상태가 0건입니다 (초기화 방지 가드로 중단)")
        sys.exit(1)

    import subprocess
    print("\n=== signal_tracker — --check PASS 직후 자동 정산·포착 ===")
    res = subprocess.run([sys.executable, tracker, "--no-render"], cwd=repo_root)
    if res.returncode != 0:
        print(f"  [FAIL] signal_tracker 종료코드 {res.returncode}")
        sys.exit(1)

    try:
        cur = json.load(open(state, encoding="utf-8")).get("signals", [])
    except Exception as exc:  # noqa: BLE001
        print(f"  [FAIL] 신호 트래커 상태 파일 다시 읽기 실패: {exc}")
        sys.exit(1)
    by_id = {s.get("id"): s for s in cur}
    missing = [s.get("id") for s in prev if s.get("id") not in by_id]
    if missing or len(cur) < len(prev):
        print(f"  [FAIL] 신호 트래커 기존 신호 유실: {len(prev)} → {len(cur)}건 (누락 예 {missing[:3]})")
        sys.exit(1)
    open_now = sum(1 for s in cur if s.get("status") == "OPEN")
    print(f"  [OK] 트래커 상태 가드 통과: {len(prev)} → {len(cur)}건 (기존 {len(prev)}건 모두 보존 · OPEN {open_now}건)")
    # 갱신된 track_record.json 으로 /track-record/ 초기 HTML 프리렌더를 다시 쓴다(워크플로 별도 수정 없이 매일 최신 유지)
    import prerender
    if prerender.refresh_track_record():
        print("  [OK] /track-record/ 프리렌더 갱신")
    import guard
    guard.run_main_guard()


def run_etf_after_check(targets):
    """GitHub Actions 전용: --check ALL PASS 직후 ETF 파이프라인을 실행한다 (ETF 9개국: KR·US + AU·CA·HK·EU·IN·JP·TW).

    워크플로 파일을 수정하지 않고 기존 시장별 크론 뒤에 붙는 방식:
      etf_run.py --market {market} --check  →  etf_tracker.py --update  →  etf_build.py
    상태·공개 데이터가 `stocktier/site` · `stocktier/data/processed` 에 있으므로 같은 일일 커밋에 포함된다.
    ETF 스텝 실패는 본 주식 파이프라인을 막지 않도록 경고만 남기고 계속한다.
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    etf_markets = ("KR", "US", "AU", "CA", "HK", "EU", "IN", "JP", "TW")
    mks = [t.lower() for t in targets if t in etf_markets]
    if not mks:
        return
    import subprocess
    for mk in mks:
        print(f"\n=== StockTier ETF [{mk.upper()}] — etf_run --check → etf_tracker → etf_build ===")
        for cmd in ([sys.executable, "etf_run.py", "--market", mk, "--check"],
                    [sys.executable, "etf_tracker.py", "--update"],
                    [sys.executable, "etf_build.py"]):
            try:
                res = subprocess.run(cmd, cwd=ROOT)
                rc = res.returncode
            except Exception as exc:  # noqa: BLE001
                print(f"  [warn] ETF 스텝 실행 오류: {exc}")
                rc = 1
            if rc != 0:
                print(f"  [warn] ETF 스텝 실패(종료코드 {rc}) — 본 파이프라인은 계속 진행합니다: {' '.join(cmd[1:])}")
                break


def run_charttier_after_check(targets):
    """GitHub Actions 전용: US 파이프라인(--check ALL PASS) 뒤 ChartTier(/charttier/)를 갱신한다.

    - 문제 은행(data/charttier/quiz_data.json)이 build/generated 기준 7일 넘게 오래됐으면 최신 Yahoo 데이터로
      다시 빌드(212문제 고정 + 208문제 새로 채움 · 약 90초)하고, 매 실행마다 Daily Challenge(최신 거래일 기준
      10문제 · 날짜 해시와 동일한 결정론적 선택)와 정적 카드 날짜(rcDate)를 site/charttier/index.html 에 심는다.
    - 실패는 경고만 남기고 본 파이프라인을 막지 않는다(스텝 실패 시 기존 페이지 유지).
    """
    if os.environ.get("GITHUB_ACTIONS") != "true":
        return
    if "US" not in [str(t).upper() for t in targets]:
        return
    script = os.path.join(ROOT, "scripts", "charttier_refresh.py")
    if not os.path.exists(script):
        print("\n  [warn] scripts/charttier_refresh.py 없음 — ChartTier 갱신을 건너뜁니다.")
        return
    import subprocess
    print("\n=== ChartTier — Daily Challenge·문제 은행 갱신 (/charttier/) ===")
    try:
        res = subprocess.run([sys.executable, script, "--if-stale-days", "7", "--quiet"], cwd=ROOT, timeout=900)
        rc = res.returncode
    except Exception as exc:  # noqa: BLE001
        print(f"  [warn] ChartTier 갱신 실행 오류: {exc}")
        return
    if rc != 0:
        print(f"  [warn] ChartTier 갱신 실패(종료코드 {rc}) — 기존 페이지를 유지합니다.")
    else:
        print("  [OK] ChartTier 문제 은행·Daily Challenge 갱신 완료")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--market", default="kr", choices=["kr", "us", "jp", "hk", "tw", "in", "ca", "au", "eu", "id", "all"])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cfg = load_yaml("config/scoring.yaml")
    targets = MARKET_ORDER if args.market == "all" else [args.market.upper()]
    outs = {}
    all_ok = True
    for key in targets:
        market_cfg = load_yaml(f"config/markets/{key.lower()}.yaml")
        out = build_kr(cfg, market_cfg) if key == "KR" else build_overseas(cfg, market_cfg, key)
        p = write_market(out, key)
        outs[key] = (out, market_cfg, p)
        print_summary(out, key)
        print(f"\n  저장: {os.path.relpath(p, os.path.dirname(ROOT))}")

    gpath = write_global(cfg)
    print(f"  저장: {os.path.relpath(gpath, os.path.dirname(ROOT))}")

    import build_site
    build_site.build(gpath)

    def run_seo():
        import build_seo
        return build_seo.build(gpath)

    if args.check:
        for key in targets:
            out, market_cfg, _ = outs[key]
            ok, checks = run_check(out, cfg, market_cfg, key)
            print(f"\n=== --check 자동 검증 [{key}] ===")
            for name, passed, detail, warn in checks:
                tag = "PASS" if passed else ("WARN" if warn else "FAIL")
                print(f"  [{tag}] {name}: {detail}")
            print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
            all_ok &= ok
        if all_ok:
            # --check 통과 후에만 SEO 정적 페이지(sitemap·robots 포함)를 생성·검증한다.
            run_seo()
            # GitHub Actions에서는 이어서 지지선 신호 트래커 정산·포착(상태 + track_record.json 갱신).
            run_signal_tracker_after_check()
            # 같은 Actions 실행에서 KR·US 시장이면 ETF 파이프라인(/etf/)도 갱신한다.
            run_etf_after_check(targets)
            # US 마감 후 실행이면 ChartTier(/charttier/) 문제 은행(7일 주기)·Daily Challenge 를 갱신한다.
            run_charttier_after_check(targets)
        else:
            print("\n  --check 실패로 build_seo.py 실행을 건너뜁니다.")
            sys.exit(1)
        sys.exit(0 if all_ok else 1)

    run_seo()


if __name__ == "__main__":
    main()
