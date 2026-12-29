#!/usr/bin/env python3
"""Stocktier ETF — 유니버스 정의 (미국 120 + 한국 60 + 7개국 355 = 535종목 · 정예 엄선).

자산군 분류:
  US: us_equity(미국주식) · foreign_equity(해외주식) · bond(채권) · commodity(원자재) · us_leverage(레버리지·인버스)
  KR: kr_equity(한국주식) · kr_bond(채권·파킹) · kr_commodity(원자재) · kr_leverage(레버리지·인버스)
  7개국(AU·CA·HK·EU·IN·JP·TW): <mk>_equity(국가 주식) · <mk>_bond(채권형) · <mk>_commodity(원자재형) · <mk>_leverage(레버리지·인버스, 최대 B)
      → 로컬 유니버스는 config/etf_meta_global.json (2026-12-29 스캔 권장 정예: AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60).
        보수율은 src_fee(AU reviewetf · JP JPX · TW CMoney · IN etfbees)＋수동 보완 16종목, 순자산은 src_aum(CA stockanalysis · IN etfbees · TW CMoney · AU reviewetf)또는
        Yahoo totalAssets 단위 정규화(현지 통화 → aum_currency)로 채운다. IN은 배당률 원천 공백(표시 —).

등급은 각 자산군(그룹) 내부에서 v8 TrendFlow 변형 A(95:5) 점수(z 통계·경계는 백테스트 Train 동결값)로 매긴다.
  - 채권형(bond·kr_bond): '채권형 내 상대 등급(Asset-class relative)'
  - 원자재형(commodity·kr_commodity): 변동성/꼬리손실 주의
  - 레버리지·인버스(us_leverage·kr_leverage): 최대 B등급 상한 + '고위험 레버리지 · 감쇠 주의'
kr_commodity(5종목)는 백테스트 Train 표본이 작아 같은 기초자산군인 US commodity의 동결 z 통계·경계를 공용한다.

2026-12-29 정예 180 선별: 순자산(AUM)과 20거래일 평균 거래대금(종가×거래량)의 로그 z점수 평균(각 50%)
+ 카테고리 균형 쿼터(지수·배당·팩터·섹터·테마·해외·채권·원자재·레버리지) + 대표성(대표 지수·배당성장/커버드콜·
AI/반도체/빅테크·미 국채/회사채·금/은/원유·대표 레버리지/인버스) 보정으로 250+100 → 120+60으로 압축했다.
벤치마크(SPY·ACWI·AGG·DBC / 069500·114260·411060)는 유니버스에 포함된다.

`python3 etf_universe.py --check` 로 그룹별 개수(120/60)를 확인한다.
"""
import json
import os


US_ETFS = [
    # us_equity · index (17)
    {"ticker": 'SPY', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR S&P 500 ETF Trust'},
    {"ticker": 'VOO', "group": 'us_equity', "cat": 'index', "name": 'Vanguard S&P 500 ETF'},
    {"ticker": 'IVV', "group": 'us_equity', "cat": 'index', "name": 'iShares Core S&P 500 ETF'},
    {"ticker": 'VTI', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Total Stock Market ETF'},
    {"ticker": 'QQQ', "group": 'us_equity', "cat": 'index', "name": 'Invesco QQQ Trust'},
    {"ticker": 'QQQM', "group": 'us_equity', "cat": 'index', "name": 'Invesco NASDAQ 100 ETF'},
    {"ticker": 'IWM', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 2000 ETF'},
    {"ticker": 'DIA', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR Dow Jones Industrial Average ETF Trust'},
    {"ticker": 'RSP', "group": 'us_equity', "cat": 'index', "name": 'Invesco S&P 500 Equal Weight ETF'},
    {"ticker": 'VTV', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Value ETF'},
    {"ticker": 'VUG', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Growth ETF'},
    {"ticker": 'IWF', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 1000 Growth ETF'},
    {"ticker": 'IWD', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 1000 Value ETF'},
    {"ticker": 'VO', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Mid-Cap ETF'},
    {"ticker": 'VB', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Small-Cap ETF'},
    {"ticker": 'ITOT', "group": 'us_equity', "cat": 'index', "name": 'iShares Core S&P Total U.S. Stock Market ETF'},
    {"ticker": 'SCHX', "group": 'us_equity', "cat": 'index', "name": 'Schwab U.S. Large-Cap ETF'},
    # us_equity · dividend (17)
    {"ticker": 'SCHD', "group": 'us_equity', "cat": 'dividend', "name": 'Schwab U.S. Dividend Equity ETF'},
    {"ticker": 'VIG', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard Dividend Appreciation Index Fund ETF Shares'},
    {"ticker": 'VYM', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard High Dividend Yield Index Fund ETF Shares'},
    {"ticker": 'JEPQ', "group": 'us_equity', "cat": 'dividend', "name": 'JPMorgan Nasdaq Equity Premium Income ETF'},
    {"ticker": 'JEPI', "group": 'us_equity', "cat": 'dividend', "name": 'JPMorgan Equity Premium Income ETF'},
    {"ticker": 'DGRO', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Core Dividend Growth ETF'},
    {"ticker": 'QQQI', "group": 'us_equity', "cat": 'dividend', "name": 'NEOS NASDAQ-100(R) High Income ETF'},
    {"ticker": 'HDV', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Core High Dividend ETF'},
    {"ticker": 'VYMI', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard International High Dividend Yield Index Fund ETF Shares'},
    {"ticker": 'RDVY', "group": 'us_equity', "cat": 'dividend', "name": 'First Trust Rising Dividend Achievers ETF'},
    {"ticker": 'SPYI', "group": 'us_equity', "cat": 'dividend', "name": 'Neos S&P 500(R) High Income ETF'},
    {"ticker": 'DVY', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Select Dividend ETF'},
    {"ticker": 'NOBL', "group": 'us_equity', "cat": 'dividend', "name": 'ProShares S&P 500 Dividend Aristocrats ETF'},
    {"ticker": 'DGRW', "group": 'us_equity', "cat": 'dividend', "name": 'WisdomTree U.S. Quality Dividend Growth Fund'},
    {"ticker": 'SDY', "group": 'us_equity', "cat": 'dividend', "name": 'State Street SPDR S&P Dividend ETF'},
    {"ticker": 'GPIQ', "group": 'us_equity', "cat": 'dividend', "name": 'Goldman Sachs Nasdaq-100 Premiu'},
    {"ticker": 'QYLD', "group": 'us_equity', "cat": 'dividend', "name": 'Global X NASDAQ 100 Covered Call ETF'},
    # us_equity · factor (8)
    {"ticker": 'IJH', "group": 'us_equity', "cat": 'factor', "name": 'iShares Core S&P Mid-Cap ETF'},
    {"ticker": 'IJR', "group": 'us_equity', "cat": 'factor', "name": 'iShares Core S&P Small-Cap ETF'},
    {"ticker": 'SCHG', "group": 'us_equity', "cat": 'factor', "name": 'Schwab U.S. Large-Cap Growth ETF'},
    {"ticker": 'QUAL', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Quality Factor ETF'},
    {"ticker": 'USMV', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Min Vol Factor ETF'},
    {"ticker": 'MTUM', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Momentum Factor ETF'},
    {"ticker": 'FNDX', "group": 'us_equity', "cat": 'factor', "name": 'Schwab Fundamental U.S. Large Company ETF'},
    {"ticker": 'SPMO', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P 500 Momentum ETF'},
    # us_equity · sector (17)
    {"ticker": 'SMH', "group": 'us_equity', "cat": 'sector', "name": 'VanEck Semiconductor ETF'},
    {"ticker": 'XLK', "group": 'us_equity', "cat": 'sector', "name": 'State Street Technology Select Sector SPDR ETF'},
    {"ticker": 'SOXX', "group": 'us_equity', "cat": 'sector', "name": 'iShares Semiconductor ETF'},
    {"ticker": 'XLF', "group": 'us_equity', "cat": 'sector', "name": 'State Street Financial Select Sector SPDR ETF'},
    {"ticker": 'XLV', "group": 'us_equity', "cat": 'sector', "name": 'State Street Health Care Select Sector SPDR ETF'},
    {"ticker": 'XLE', "group": 'us_equity', "cat": 'sector', "name": 'State Street Energy Select Sector SPDR ETF'},
    {"ticker": 'XLI', "group": 'us_equity', "cat": 'sector', "name": 'State Street Industrial Select Sector SPDR ETF'},
    {"ticker": 'XLP', "group": 'us_equity', "cat": 'sector', "name": 'State Street Consumer Staples Select Sector SPDR ETF'},
    {"ticker": 'VNQ', "group": 'us_equity', "cat": 'sector', "name": 'Vanguard Real Estate Index Fund ETF Shares'},
    {"ticker": 'XLU', "group": 'us_equity', "cat": 'sector', "name": 'State Street Utilities Select Sector SPDR ETF'},
    {"ticker": 'XLY', "group": 'us_equity', "cat": 'sector', "name": 'State Street Consumer Discretionary Select Sector SPDR ETF'},
    {"ticker": 'XLC', "group": 'us_equity', "cat": 'sector', "name": 'State Street Communication Services Select Sector SPDR ETF'},
    {"ticker": 'XBI', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Biotech ETF'},
    {"ticker": 'IGV', "group": 'us_equity', "cat": 'sector', "name": 'iShares Expanded Tech-Software Sector ETF'},
    {"ticker": 'IBB', "group": 'us_equity', "cat": 'sector', "name": 'iShares Biotechnology ETF'},
    {"ticker": 'XLB', "group": 'us_equity', "cat": 'sector', "name": 'State Street Materials Select Sector SPDR ETF'},
    {"ticker": 'XLRE', "group": 'us_equity', "cat": 'sector', "name": 'State Street Real Estate Select Sector SPDR ETF'},
    # us_equity · theme (5)
    {"ticker": 'CIBR', "group": 'us_equity', "cat": 'theme', "name": 'First Trust NASDAQ Cybersecurity ETF'},
    {"ticker": 'BAI', "group": 'us_equity', "cat": 'theme', "name": 'iShares A.I. Innovation and Tech Active ETF'},
    {"ticker": 'ARKK', "group": 'us_equity', "cat": 'theme', "name": 'ARK Innovation ETF'},
    {"ticker": 'PAVE', "group": 'us_equity', "cat": 'theme', "name": 'Global X U.S. Infrastructure Development ETF'},
    {"ticker": 'AIQ', "group": 'us_equity', "cat": 'theme', "name": 'Global X Artificial Intelligence & Technology ETF'},
    # foreign_equity · intl (16)
    {"ticker": 'VXUS', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard Total International Stock Index Fund ETF Shares'},
    {"ticker": 'VEA', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Developed Markets Index Fund ETF Shares'},
    {"ticker": 'IEFA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Core MSCI EAFE ETF'},
    {"ticker": 'IEMG', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Core MSCI Emerging Markets ETF'},
    {"ticker": 'EFA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI EAFE ETF'},
    {"ticker": 'VWO', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Emerging Markets Index Fund ETF Shares'},
    {"ticker": 'EEM', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Emerging Markets ETF'},
    {"ticker": 'EWY', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI South Korea ETF'},
    {"ticker": 'VEU', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE All-World ex-US Index Fund ETF Shares'},
    {"ticker": 'ACWI', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI ACWI ETF'},
    {"ticker": 'EWZ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Brazil ETF'},
    {"ticker": 'EWJ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Japan ETF'},
    {"ticker": 'VGK', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Europe ETF'},
    {"ticker": 'EWT', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Taiwan ETF'},
    {"ticker": 'INDA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI India ETF'},
    {"ticker": 'FXI', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares China Large-Cap ETF'},
    # bond · bond (16)
    {"ticker": 'SGOV', "group": 'bond', "cat": 'bond', "name": 'iShares 0-3 Month Treasury Bond ETF'},
    {"ticker": 'BND', "group": 'bond', "cat": 'bond', "name": 'Vanguard Total Bond Market Index Fund ETF Shares'},
    {"ticker": 'AGG', "group": 'bond', "cat": 'bond', "name": 'iShares Core U.S. Aggregate Bond ETF'},
    {"ticker": 'TLT', "group": 'bond', "cat": 'bond', "name": 'iShares 20+ Year Treasury Bond ETF'},
    {"ticker": 'LQD', "group": 'bond', "cat": 'bond', "name": 'iShares iBoxx $ Investment Grade Corporate Bond ETF'},
    {"ticker": 'MUB', "group": 'bond', "cat": 'bond', "name": 'iShares National Muni Bond ETF'},
    {"ticker": 'VTEB', "group": 'bond', "cat": 'bond', "name": 'Vanguard Tax-Exempt Bond Index Fund ETF Shares'},
    {"ticker": 'BIL', "group": 'bond', "cat": 'bond', "name": 'State Street SPDR Bloomberg 1-3 Month T-Bill ETF'},
    {"ticker": 'VCIT', "group": 'bond', "cat": 'bond', "name": 'Vanguard Intermediate-Term Corporate Bond Index Fund ETF Shares'},
    {"ticker": 'HYG', "group": 'bond', "cat": 'bond', "name": 'iShares iBoxx $ High Yield Corporate Bond ETF'},
    {"ticker": 'IEF', "group": 'bond', "cat": 'bond', "name": 'iShares 7-10 Year Treasury Bond ETF'},
    {"ticker": 'BNDX', "group": 'bond', "cat": 'bond', "name": 'Vanguard Total International Bond Index Fund ETF Shares'},
    {"ticker": 'VCSH', "group": 'bond', "cat": 'bond', "name": 'Vanguard Short-Term Corporate Bond Index Fund ETF Shares'},
    {"ticker": 'VGIT', "group": 'bond', "cat": 'bond', "name": 'Vanguard Intermediate-Term Treasury Index Fund ETF Shares'},
    {"ticker": 'USHY', "group": 'bond', "cat": 'bond', "name": 'iShares Broad USD High Yield Corporate Bond ETF'},
    {"ticker": 'JPST', "group": 'bond', "cat": 'bond', "name": 'JPMorgan Ultra-Short Income ETF'},
    # commodity · commodity (10)
    {"ticker": 'GLD', "group": 'commodity', "cat": 'commodity', "name": 'SPDR Gold Shares'},
    {"ticker": 'GDX', "group": 'commodity', "cat": 'commodity', "name": 'VanEck Gold Miners ETF'},
    {"ticker": 'IAU', "group": 'commodity', "cat": 'commodity', "name": 'iShares Gold Trust'},
    {"ticker": 'SLV', "group": 'commodity', "cat": 'commodity', "name": 'iShares Silver Trust'},
    {"ticker": 'GLDM', "group": 'commodity', "cat": 'commodity', "name": 'SPDR Gold MiniShares'},
    {"ticker": 'GDXJ', "group": 'commodity', "cat": 'commodity', "name": 'VanEck Junior Gold Miners ETF'},
    {"ticker": 'PDBC', "group": 'commodity', "cat": 'commodity', "name": 'Invesco Optimum Yield Diversified Commodity Strategy No K-1 ETF'},
    {"ticker": 'COPX', "group": 'commodity', "cat": 'commodity', "name": 'Global X Copper Miners ETF'},
    {"ticker": 'USO', "group": 'commodity', "cat": 'commodity', "name": 'United States Oil Fund, LP'},
    {"ticker": 'DBC', "group": 'commodity', "cat": 'commodity', "name": 'Invesco DB Commodity Index Tracking Fund'},
    # us_leverage · leverage (14)
    {"ticker": 'SOXL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Semiconductor Bull 3X Shares'},
    {"ticker": 'TQQQ', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro QQQ'},
    {"ticker": 'QLD', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra QQQ'},
    {"ticker": 'SOXS', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Semiconductor Bear 3X Shares'},
    {"ticker": 'SQQQ', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro Short QQQ'},
    {"ticker": 'SPXL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily S&P500 Bull 3X Shares'},
    {"ticker": 'UPRO', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro S&P500'},
    {"ticker": 'SSO', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra S&P500'},
    {"ticker": 'TECL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Technology Bull 3X Shares'},
    {"ticker": 'TMF', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily 20+ Year Treasury Bull 3X Shares'},
    {"ticker": 'TNA', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Small Cap Bull 3X Shares'},
    {"ticker": 'SPXU', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro Short S&P500'},
    {"ticker": 'VXX', "group": 'us_leverage', "cat": 'leverage', "name": 'iPath Series B S&P 500 VIX Short-Term Futures ETN'},
    {"ticker": 'FAS', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Financial Bull 3X Shares'},
]

KR_ETFS = [
    # kr_equity · kr_index (10)
    {"code": '069500', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 200'},
    {"code": '102110', "group": 'kr_equity', "cat": 'kr_index', "name": 'TIGER 200'},
    {"code": '229200', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 코스닥150'},
    {"code": '148020', "group": 'kr_equity', "cat": 'kr_index', "name": 'RISE 200'},
    {"code": '278530', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 200TR'},
    {"code": '232080', "group": 'kr_equity', "cat": 'kr_index', "name": 'TIGER 코스닥150'},
    {"code": '161510', "group": 'kr_equity', "cat": 'kr_index', "name": 'PLUS 고배당주'},
    {"code": '105190', "group": 'kr_equity', "cat": 'kr_index', "name": 'ACE 200'},
    {"code": '152100', "group": 'kr_equity', "cat": 'kr_index', "name": 'PLUS 200'},
    {"code": '226490', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 코스피'},
    # kr_equity · kr_overseas (16)
    {"code": '360750', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국S&P500'},
    {"code": '133690', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국나스닥100'},
    {"code": '379800', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국S&P500'},
    {"code": '379810', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국나스닥100'},
    {"code": '381180', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국필라델피아반도체나스닥'},
    {"code": '458730', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국배당다우존스'},
    {"code": '360200', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국S&P500'},
    {"code": '381170', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국테크TOP10 INDXX'},
    {"code": '367380', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국나스닥100'},
    {"code": '426030', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIME 미국나스닥100액티브'},
    {"code": '486290', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국나스닥100타겟데일리커버드콜'},
    {"code": '390390', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국반도체'},
    {"code": '442580', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'PLUS 글로벌HBM반도체'},
    {"code": '487230', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국AI전력핵심인프라'},
    {"code": '465580', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국빅테크TOP7 Plus'},
    {"code": '446720', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'SOL 미국배당다우존스'},
    # kr_equity · kr_sector (13)
    {"code": '396500', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 반도체TOP10'},
    {"code": '091160', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 반도체'},
    {"code": '395160', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX AI반도체TOP2플러스'},
    {"code": '487240', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX AI전력핵심설비'},
    {"code": '395270', "group": 'kr_equity', "cat": 'kr_sector', "name": 'HANARO Fn K-반도체'},
    {"code": '305720', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 2차전지산업'},
    {"code": '455850', "group": 'kr_equity', "cat": 'kr_sector', "name": 'SOL AI반도체소부장'},
    {"code": '445290', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 로봇액티브'},
    {"code": '466920', "group": 'kr_equity', "cat": 'kr_sector', "name": 'SOL 조선TOP3플러스'},
    {"code": '0117V0', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 코리아AI전력기기TOP3플러스'},
    {"code": '364980', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 2차전지TOP10'},
    {"code": '329200', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 리츠부동산인프라'},
    {"code": '466940', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 은행고배당플러스TOP10'},
    # kr_bond · kr_bond (8)
    {"code": '459580', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX CD금리액티브(합성)'},
    {"code": '488770', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 머니마켓액티브'},
    {"code": '423160', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX KOFR금리액티브(합성)'},
    {"code": '357870', "group": 'kr_bond', "cat": 'kr_bond', "name": 'TIGER CD금리투자KIS(합성)'},
    {"code": '449170', "group": 'kr_bond', "cat": 'kr_bond', "name": 'TIGER KOFR금리액티브(합성)'},
    {"code": '273130', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 종합채권(AA-이상)액티브'},
    {"code": '214980', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 단기채권PLUS'},
    {"code": '114260', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 국고채3년'},
    # kr_commodity · kr_commodity (5)
    {"code": '411060', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'ACE KRX금현물'},
    {"code": '0072R0', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'TIGER KRX금현물'},
    {"code": '144600', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'KODEX 은선물(H)'},
    {"code": '261220', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'KODEX WTI원유선물(H)'},
    {"code": '160580', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'TIGER 구리실물'},
    # kr_leverage · kr_leverage (8)
    {"code": '122630', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 레버리지'},
    {"code": '233740', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 코스닥150레버리지'},
    {"code": '114800', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 인버스'},
    {"code": '252670', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 200선물인버스2X'},
    {"code": '418660', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 미국나스닥100레버리지(합성)'},
    {"code": '462330', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 2차전지산업레버리지'},
    {"code": '494310', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 반도체레버리지'},
    {"code": '488080', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 반도체TOP10레버리지'},
]

US_GROUPS = ["us_equity", "foreign_equity", "bond", "commodity", "us_leverage"]
KR_GROUPS = ["kr_equity", "kr_bond", "kr_commodity", "kr_leverage"]

# ---------------------------------------------------------------------------
# 7개국( AU·CA·HK·EU·IN·JP·TW ) — config/etf_meta_global.json (2026-12-29 스캔 권장 정예 355종목)
# ---------------------------------------------------------------------------
_GLOBAL_META_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "etf_meta_global.json")
GLOBAL_ORDER = ["AU", "CA", "HK", "EU", "IN", "JP", "TW"]
GLOBAL_TARGETS = {"AU": 50, "CA": 50, "HK": 30, "EU": 60, "IN": 45, "JP": 60, "TW": 60}
GLOBAL_CURRENCY = {"AU": "AUD", "CA": "CAD", "HK": "HKD", "EU": "USD", "IN": "INR", "JP": "JPY", "TW": "TWD"}
GLOBAL_MARKET_NAME = {
    "AU": "Australia ETF", "CA": "Canada ETF", "HK": "Hong Kong ETF", "EU": "Europe ETF",
    "IN": "India ETF", "JP": "Japan ETF", "TW": "Taiwan ETF",
}


def _load_global_meta():
    if not os.path.exists(_GLOBAL_META_PATH):
        return {}
    with open(_GLOBAL_META_PATH, encoding="utf-8") as f:
        return (json.load(f) or {}).get("markets") or {}


GLOBAL_ETFS = _load_global_meta()
GLOBAL_MARKETS = [mk for mk in GLOBAL_ORDER if GLOBAL_ETFS.get(mk)]


def _global_groups(mk):
    out = []
    for suffix in ("equity", "bond", "commodity", "leverage"):
        g = f"{mk.lower()}_{suffix}"
        if any(e.get("group") == g for e in GLOBAL_ETFS.get(mk, [])):
            out.append(g)
    return out


GLOBAL_GROUPS = {mk: _global_groups(mk) for mk in GLOBAL_MARKETS}
ALL_GROUPS = US_GROUPS + KR_GROUPS + [g for mk in GLOBAL_MARKETS for g in GLOBAL_GROUPS[mk]]
LEVERAGE_GROUPS = {"us_leverage", "kr_leverage"} | {f"{mk.lower()}_leverage" for mk in GLOBAL_MARKETS}
BOND_GROUPS = {"bond", "kr_bond"} | {f"{mk.lower()}_bond" for mk in GLOBAL_MARKETS}
COMMODITY_GROUPS = {"commodity", "kr_commodity"} | {f"{mk.lower()}_commodity" for mk in GLOBAL_MARKETS}

# 그룹별 벤치마크(상대강도 RS 보조축 기준) — 7개국: 시장 대표 지수 + 채권·원자재는 글로벌 프록시(AGG · DBC)
BENCH_US = {"us_equity": "SPY", "foreign_equity": "ACWI", "bond": "AGG", "commodity": "DBC", "us_leverage": "SPY"}
BENCH_KR = {"kr_equity": "069500", "kr_bond": "114260", "kr_commodity": "411060", "kr_leverage": "069500"}
BENCH_GLOBAL = {
    "AU": {"au_equity": "^AXJO", "au_bond": "AGG", "au_commodity": "DBC", "au_leverage": "^AXJO"},
    "CA": {"ca_equity": "^GSPTSE", "ca_bond": "AGG", "ca_commodity": "DBC", "ca_leverage": "^GSPTSE"},
    "HK": {"hk_equity": "^HSI", "hk_bond": "AGG", "hk_commodity": "DBC"},
    "EU": {"eu_equity": "^STOXX50E", "eu_bond": "AGG", "eu_commodity": "DBC"},
    "IN": {"in_equity": "^NSEI", "in_bond": "AGG", "in_commodity": "DBC"},
    "JP": {"jp_equity": "^N225", "jp_bond": "AGG", "jp_commodity": "DBC"},
    "TW": {"tw_equity": "^TWII", "tw_bond": "AGG", "tw_leverage": "^TWII"},
}

US_INDICES = [
    {"symbol": "^GSPC", "name": "S&P 500", "name_ko": "S&P 500"},
    {"symbol": "^NDX", "name": "NASDAQ 100", "name_ko": "나스닥 100"},
    {"symbol": "^DJI", "name": "Dow Jones", "name_ko": "다우존스"},
    {"symbol": "^RUT", "name": "Russell 2000", "name_ko": "러셀 2000"},
    {"symbol": "^SOX", "name": "PHLX Semiconductor", "name_ko": "필라델피아 반도체"},
]
KR_INDICES = [
    {"symbol": "^KS11", "name": "KOSPI", "name_ko": "코스피"},
    {"symbol": "^KQ11", "name": "KOSDAQ", "name_ko": "코스닥"},
]
GLOBAL_INDICES = {
    "AU": [{"symbol": "^AXJO", "name": "S&P/ASX 200", "name_ko": "S&P/ASX 200"}],
    "CA": [{"symbol": "^GSPTSE", "name": "S&P/TSX Composite", "name_ko": "S&P/TSX 종합"}],
    "HK": [{"symbol": "^HSI", "name": "Hang Seng", "name_ko": "항셍"}],
    "EU": [
        {"symbol": "^STOXX50E", "name": "EURO STOXX 50", "name_ko": "유로 스톡스 50"},
        {"symbol": "^FTSE", "name": "FTSE 100", "name_ko": "FTSE 100"},
        {"symbol": "^GDAXI", "name": "DAX", "name_ko": "DAX"},
    ],
    "IN": [
        {"symbol": "^NSEI", "name": "NIFTY 50", "name_ko": "니프티 50"},
        {"symbol": "^BSESN", "name": "BSE SENSEX", "name_ko": "센섹스"},
    ],
    "JP": [{"symbol": "^N225", "name": "Nikkei 225", "name_ko": "닛케이 225"}],
    "TW": [{"symbol": "^TWII", "name": "TAIEX", "name_ko": "대만 가권지수"}],
}

# 시장별 메타 — name · 보유 종목 수 target · 기본 통화 · 벤치마크 · 지수 · 키(ticker/code)
MARKET_INFO = {
    "US": {"name": "US ETF", "target": 120, "currency": "USD", "decimals": 2, "key": "ticker", "groups": US_GROUPS, "bench": BENCH_US, "indices": US_INDICES},
    "KR": {"name": "KR ETF", "target": 60, "currency": "KRW", "decimals": 0, "key": "code", "groups": KR_GROUPS, "bench": BENCH_KR, "indices": KR_INDICES},
}
for _mk in GLOBAL_MARKETS:
    MARKET_INFO[_mk] = {
        "name": GLOBAL_MARKET_NAME.get(_mk, f"{_mk} ETF"), "target": GLOBAL_TARGETS.get(_mk, 0),
        "currency": GLOBAL_CURRENCY.get(_mk, "USD"), "decimals": 2, "key": "ticker",
        "groups": GLOBAL_GROUPS[_mk], "bench": BENCH_GLOBAL.get(_mk, {}), "indices": GLOBAL_INDICES.get(_mk, []),
    }

# 10개국 탭 배치 — 본 사이트 site/_src/script.js 의 COUNTRY_ORDER 와 100% 동일
# (US 먼저, 나머지는 표시 라벨 알파벳순: AU · CA · CN/HK · EU · ID · IN · JP · KR · TW). ID만 준비 중.
MARKET_TABS = ["US", "AU", "CA", "HK", "EU", "ID", "IN", "JP", "KR", "TW"]
ACTIVE_MARKETS = [t for t in MARKET_TABS if t != "ID"]

GROUP_LABELS = {
    "us_equity": {"ko": "미국주식", "en": "US Equity", "ja": "米国株式", "zh": "美国股票", "id": "Saham AS"},
    "foreign_equity": {"ko": "해외주식", "en": "International Equity", "ja": "海外株式", "zh": "海外股票", "id": "Saham Internasional"},
    "bond": {"ko": "채권형", "en": "Bonds", "ja": "債券", "zh": "债券", "id": "Obligasi"},
    "commodity": {"ko": "원자재형", "en": "Commodities", "ja": "コモディティ", "zh": "商品", "id": "Komoditas"},
    "us_leverage": {"ko": "레버리지·인버스", "en": "Leveraged · Inverse", "ja": "レバレッジ・インバース", "zh": "杠杆·反向", "id": "Leveraged · Inverse"},
    "kr_equity": {"ko": "한국주식형", "en": "Korea Equity", "ja": "韓国株式", "zh": "韩国股票", "id": "Saham Korea"},
    "kr_bond": {"ko": "채권·파킹", "en": "Bonds · Cash", "ja": "債券・待機", "zh": "债券·现金", "id": "Obligasi · Tunai"},
    "kr_commodity": {"ko": "원자재", "en": "Commodities", "ja": "コモディティ", "zh": "商品", "id": "Komoditas"},
    "kr_leverage": {"ko": "레버리지·인버스", "en": "Leveraged · Inverse", "ja": "レバレッジ・インバース", "zh": "杠杆·反向", "id": "Leveraged · Inverse"},
}

_COUNTRY_EQUITY_LABELS = {
    "AU": {"ko": "호주주식", "en": "Australian Equity", "ja": "オーストラリア株式", "zh": "澳大利亚股票", "id": "Saham Australia"},
    "CA": {"ko": "캐나다주식", "en": "Canadian Equity", "ja": "カナダ株式", "zh": "加拿大股票", "id": "Saham Kanada"},
    "HK": {"ko": "홍콩주식", "en": "Hong Kong Equity", "ja": "香港株式", "zh": "香港股票", "id": "Saham Hong Kong"},
    "EU": {"ko": "유럽주식", "en": "European Equity", "ja": "欧州株式", "zh": "欧洲股票", "id": "Saham Eropa"},
    "IN": {"ko": "인도주식", "en": "Indian Equity", "ja": "インド株式", "zh": "印度股票", "id": "Saham India"},
    "JP": {"ko": "일본주식", "en": "Japanese Equity", "ja": "日本株式", "zh": "日本股票", "id": "Saham Jepang"},
    "TW": {"ko": "대만주식", "en": "Taiwanese Equity", "ja": "台湾株式", "zh": "台湾股票", "id": "Saham Taiwan"},
}
for _mk in GLOBAL_MARKETS:
    GROUP_LABELS[f"{_mk.lower()}_equity"] = _COUNTRY_EQUITY_LABELS.get(_mk, {"ko": f"{_mk}주식", "en": f"{_mk} Equity", "ja": f"{_mk}株式", "zh": f"{_mk}股票", "id": f"Saham {_mk}"})
    GROUP_LABELS[f"{_mk.lower()}_bond"] = {"ko": "채권형", "en": "Bonds", "ja": "債券", "zh": "债券", "id": "Obligasi"}
    GROUP_LABELS[f"{_mk.lower()}_commodity"] = {"ko": "원자재형", "en": "Commodities", "ja": "コモディティ", "zh": "商品", "id": "Komoditas"}
    GROUP_LABELS[f"{_mk.lower()}_leverage"] = {"ko": "레버리지·인버스", "en": "Leveraged · Inverse", "ja": "レバレッジ・インバース", "zh": "杠杆·反向", "id": "Leveraged · Inverse"}

CATEGORY_LABELS = {
    "index": {"ko": "지수", "en": "Index", "ja": "指数", "zh": "指数", "id": "Indeks"},
    "dividend": {"ko": "배당", "en": "Dividend", "ja": "配当", "zh": "股息", "id": "Dividen"},
    "factor": {"ko": "팩터", "en": "Factor", "ja": "ファクター", "zh": "因子", "id": "Faktor"},
    "sector": {"ko": "섹터", "en": "Sector", "ja": "セクター", "zh": "行业", "id": "Sektor"},
    "theme": {"ko": "테마", "en": "Theme", "ja": "テーマ", "zh": "主题", "id": "Tema"},
    "intl": {"ko": "해외지수", "en": "International", "ja": "海外指数", "zh": "海外指数", "id": "Internasional"},
    "bond": {"ko": "채권", "en": "Bond", "ja": "債券", "zh": "债券", "id": "Obligasi"},
    "commodity": {"ko": "원자재", "en": "Commodity", "ja": "コモディティ", "zh": "商品", "id": "Komoditas"},
    "leverage": {"ko": "레버리지·인버스", "en": "Leveraged · Inverse", "ja": "レバレッジ・インバース", "zh": "杠杆·反向", "id": "Leveraged · Inverse"},
    "kr_index": {"ko": "국내 지수·배당", "en": "Korea Index · Dividend", "ja": "韓国指数・配当", "zh": "韩国指数·股息", "id": "Indeks · Dividen Korea"},
    "kr_overseas": {"ko": "해외 지수·배당·테크", "en": "Global Index · Dividend · Tech", "ja": "海外指数・配当・テック", "zh": "海外指数·股息·科技", "id": "Indeks Global · Dividen · Teknologi"},
    "kr_sector": {"ko": "섹터·테마", "en": "Sector · Theme", "ja": "セクター・テーマ", "zh": "行业·主题", "id": "Sektor · Tema"},
    "kr_bond": {"ko": "채권·파킹", "en": "Bond · Cash", "ja": "債券・待機", "zh": "债券·现金", "id": "Obligasi · Tunai"},
    "kr_commodity": {"ko": "원자재", "en": "Commodity", "ja": "コモディティ", "zh": "商品", "id": "Komoditas"},
    "kr_leverage": {"ko": "레버리지·인버스", "en": "Leveraged · Inverse", "ja": "レバレッジ・インバース", "zh": "杠杆·反向", "id": "Leveraged · Inverse"},
    # 7개국 — 주식 지역 태그
    "au": {"ko": "호주", "en": "Australia", "ja": "オーストラリア", "zh": "澳大利亚", "id": "Australia"},
    "ca": {"ko": "캐나다", "en": "Canada", "ja": "カナダ", "zh": "加拿大", "id": "Kanada"},
    "hk": {"ko": "홍콩", "en": "Hong Kong", "ja": "香港", "zh": "香港", "id": "Hong Kong"},
    "china": {"ko": "중국", "en": "China", "ja": "中国", "zh": "中国", "id": "Tiongkok"},
    "jp": {"ko": "일본", "en": "Japan", "ja": "日本", "zh": "日本", "id": "Jepang"},
    "tw": {"ko": "대만", "en": "Taiwan", "ja": "台湾", "zh": "台湾", "id": "Taiwan"},
    "in": {"ko": "인도", "en": "India", "ja": "インド", "zh": "印度", "id": "India"},
    "us": {"ko": "미국", "en": "United States", "ja": "米国", "zh": "美国", "id": "Amerika Serikat"},
    "europe": {"ko": "유럽", "en": "Europe", "ja": "欧州", "zh": "欧洲", "id": "Eropa"},
    "uk": {"ko": "영국", "en": "United Kingdom", "ja": "英国", "zh": "英国", "id": "Inggris"},
    "asia": {"ko": "아시아", "en": "Asia", "ja": "アジア", "zh": "亚洲", "id": "Asia"},
    "world": {"ko": "글로벌", "en": "Global", "ja": "グローバル", "zh": "全球", "id": "Global"},
    "em": {"ko": "신흥국", "en": "Emerging Markets", "ja": "新興国", "zh": "新兴市场", "id": "Pasar Berkembang"},
    "other": {"ko": "기타 지역", "en": "Other", "ja": "その他", "zh": "其他", "id": "Lainnya"},
    # 7개국 — 비주식 세부 유형
    "cash": {"ko": "현금·파킹", "en": "Cash · Money Market", "ja": "現金・待機", "zh": "现金·货币市场", "id": "Tunai · Pasar Uang"},
    "bond_gov": {"ko": "국채", "en": "Government Bond", "ja": "国債", "zh": "国债", "id": "Obligasi Negara"},
    "bond_corp": {"ko": "회사채", "en": "Corporate Bond", "ja": "社債", "zh": "公司债", "id": "Obligasi Korporasi"},
    "bond_hybrid": {"ko": "하이브리드 채권", "en": "Hybrid Bond", "ja": "ハイブリッド債", "zh": "混合债券", "id": "Obligasi Hibrida"},
    "reit": {"ko": "리츠·부동산", "en": "REITs · Real Estate", "ja": "REIT・不動産", "zh": "REITs·房地产", "id": "REIT · Properti"},
    "multi_asset": {"ko": "멀티에셋(올인원)", "en": "Multi-Asset (All-in-One)", "ja": "マルチアセット（オールインワン）", "zh": "多资产（一站式）", "id": "Multi-Aset (All-in-One)"},
    "crypto": {"ko": "크립토", "en": "Crypto", "ja": "クリプト", "zh": "加密资产", "id": "Kripto"},
    "miners": {"ko": "광업·금광", "en": "Miners", "ja": "鉱業・金鉱", "zh": "矿业·金矿", "id": "Pertambangan"},
    "inverse": {"ko": "인버스", "en": "Inverse", "ja": "インバース", "zh": "反向", "id": "Inverse"},
}

# 자산군별 v8 TrendFlow 변형 A(95:5) 동결 파라미터 — 백테스트 Train(2016~2021) z 통계·등급 경계(Q 85/60/35%)
#   thr = [S, A, B] 경계, stats = {feature: [mean, std]} (변형 A: 거래량 3피처는 그룹 일별 중앙값으로 나눈 뒤 표준화)
#   7개국 그룹은 같은 자산군의 동결 파라미터를 공용한다: 주식=foreign_equity · 채권=bond · 원자재=commodity · 레버리지=us_leverage.
GROUP_PARAMS = {
    'us_equity': {"thr": [71.77, 59.44, 46.84], "stats": {"vr5":[1.0172,0.1876],"tvt":[1.0436,0.3649],"dayvol":[1.0812,0.7018],"abv200":[0.8196,0.3845],"pos250":[79.3098,22.9099],"a50":[0.8112,0.3914]}},
    'foreign_equity': {"thr": [75.77, 59.75, 39.64], "stats": {"vr5":[1.0173,0.1827],"tvt":[1.0391,0.2659],"dayvol":[1.0785,0.444],"abv200":[0.6899,0.4625],"pos250":[67.5264,28.6206],"a50":[0.6858,0.4642]}},
    'bond': {"thr": [74.4, 59.6, 42.21], "stats": {"vr5":[1.0162,0.2028],"tvt":[1.0415,0.3117],"dayvol":[1.0875,0.5236],"abv200":[0.7448,0.436],"pos250":[74.0367,26.281],"a50":[0.7379,0.4398]}},
    'commodity': {"thr": [76.44, 58.8, 30.9], "stats": {"vr5":[1.0251,0.2549],"tvt":[1.0731,0.4807],"dayvol":[1.1128,0.6643],"abv200":[0.5226,0.4995],"pos250":[51.0118,29.5938],"a50":[0.5147,0.4998]}},
    'us_leverage': {"thr": [78.58, 59.94, 32.25], "stats": {"vr5":[1.0099,0.1567],"tvt":[1.0259,0.2424],"dayvol":[1.0393,0.3199],"abv200":[0.4684,0.499],"pos250":[43.8488,37.9515],"a50":[0.4678,0.499]}},
    'kr_equity': {"thr": [72.04, 62.89, 38.64], "stats": {"vr5":[1.0549,0.4445],"tvt":[1.2585,2.9813],"dayvol":[1.3773,7.8366],"abv200":[0.6444,0.4787],"pos250":[65.2015,29.5993],"a50":[0.634,0.4817]}},
    'kr_bond': {"thr": [65.84, 57.16, 50.79], "stats": {"vr5":[1.1033,0.6317],"tvt":[1.4924,4.0222],"dayvol":[1.7796,6.8153],"abv200":[0.9127,0.2823],"pos250":[84.0737,28.2185],"a50":[0.9096,0.2868]}},
    'kr_leverage': {"thr": [77.34, 56.76, 30.18], "stats": {"vr5":[1.0145,0.1831],"tvt":[1.0444,0.3699],"dayvol":[1.0433,0.3863],"abv200":[0.4182,0.4933],"pos250":[39.6845,33.2381],"a50":[0.4326,0.4954]}},
    'kr_commodity': {"thr": [76.44, 58.8, 30.9], "stats": {"vr5":[1.0251,0.2549],"tvt":[1.0731,0.4807],"dayvol":[1.1128,0.6643],"abv200":[0.5226,0.4995],"pos250":[51.0118,29.5938],"a50":[0.5147,0.4998]}},
}
for _mk in GLOBAL_MARKETS:
    GROUP_PARAMS[f"{_mk.lower()}_equity"] = GROUP_PARAMS["foreign_equity"]
    GROUP_PARAMS[f"{_mk.lower()}_bond"] = GROUP_PARAMS["bond"]
    GROUP_PARAMS[f"{_mk.lower()}_commodity"] = GROUP_PARAMS["commodity"]
    GROUP_PARAMS[f"{_mk.lower()}_leverage"] = GROUP_PARAMS["us_leverage"]

GRADE_RANK = {"S": 0, "A": 1, "B": 2, "C": 3}
V8_FEATURES = ("abv200", "pos250", "a50", "vr5", "tvt", "dayvol")
VOLUME_FEATURES = ("vr5", "tvt", "dayvol")
HORIZON_DEFAULT = 120   # 일반 ETF 단순 보유 (거래일)
HORIZON_LEVERAGE = 60   # 레버리지·인버스 단순 보유 (거래일)

# 특수 자산군 배지 문구 (5개국어)
BADGE_BOND = {"ko": "채권형 내 상대 등급", "en": "Asset-class relative", "ja": "債券内の相対評価", "zh": "债券内相对评级", "id": "Peringkat relatif kelas aset"}
BADGE_COMMODITY = {"ko": "원자재 변동성 · 꼬리손실 주의", "en": "Commodity volatility · tail-loss caution", "ja": "コモディティ変動性・テールリスク注意", "zh": "商品波动·尾部损失注意", "id": "Komoditas volatil · kerugian ekstrem"}
BADGE_LEVERAGE = {"ko": "고위험 레버리지 · 감쇠 주의", "en": "High-risk leverage · decay warning", "ja": "高リスク・レバレッジ減価注意", "zh": "高风险杠杆·损耗注意", "id": "Leverage risiko tinggi · perhatian peluruhan"}
BADGE_LEVERAGE_CAP = {"ko": "최대 B등급 상한", "en": "Capped at tier B", "ja": "上限B評価", "zh": "最高B级上限", "id": "Batas tieri B"}


def us_universe():
    return list(US_ETFS)


def kr_universe():
    return list(KR_ETFS)


def market_universe(market):
    m = str(market).upper()
    if m == "US":
        return list(US_ETFS)
    if m == "KR":
        return list(KR_ETFS)
    return [dict(e) for e in GLOBAL_ETFS.get(m, [])]


def market_meta(market):
    """7개국 유니버스 메타 {ticker: {fee, dividend_yield, aum, aum_currency, currency}} (US·KR은 빈 dict → 런타임 메타)."""
    m = str(market).upper()
    if m in ("US", "KR"):
        return {}
    return {e["ticker"]: e for e in GLOBAL_ETFS.get(m, [])}


def ids_of(market):
    m = str(market).upper()
    if m == "US":
        return [e["ticker"] for e in US_ETFS]
    if m == "KR":
        return [e["code"] for e in KR_ETFS]
    return [e["ticker"] for e in GLOBAL_ETFS.get(m, [])]


def groups_of(market):
    return list(MARKET_INFO.get(str(market).upper(), {}).get("groups") or [])


def total_expected():
    return sum(MARKET_INFO[mk]["target"] for mk in ACTIVE_MARKETS)


if __name__ == "__main__":
    import sys
    if "--check" in sys.argv:
        ok = True
        total = 0
        for mk in ACTIVE_MARKETS:
            info = MARKET_INFO[mk]
            lst = market_universe(mk)
            key = info["key"]
            ids = [e[key] for e in lst]
            total += len(lst)
            gc = " · ".join("%s %d" % (g, sum(1 for e in lst if e["group"] == g)) for g in info["groups"])
            extra = ""
            if mk not in ("US", "KR"):
                nf = sum(1 for e in lst if e.get("fee") is None)
                nd = sum(1 for e in lst if e.get("dividend_yield") is None)
                na = sum(1 for e in lst if not e.get("aum"))
                extra = " · 보수율 %d/%d · 배당 %d/%d · 순자산 %d/%d" % (len(lst) - nf, len(lst), len(lst) - nd, len(lst), len(lst) - na, len(lst))
                if nf:
                    ok = False
                    print("  [FAIL] %s 보수율 누락 %d" % (mk, nf))
            print("%s %d종목: %s%s" % (mk, len(lst), gc, extra))
            if len(lst) != info["target"]:
                ok = False
                print("  [FAIL] %s 목표 %d종목 불일치 (%d)" % (mk, info["target"], len(lst)))
            if len(ids) != len(set(ids)):
                ok = False
                print("  [FAIL] %s 중복 티커" % mk)
            for e in lst:
                if e["group"] not in GROUP_PARAMS:
                    ok = False
                    print("  [FAIL] %s %s 그룹 파라미터 없음: %s" % (mk, e[key], e["group"]))
                if e["group"] not in info["bench"]:
                    ok = False
                    print("  [FAIL] %s %s 벤치마크 없음: %s" % (mk, e[key], e["group"]))
                if e["cat"] not in CATEGORY_LABELS:
                    ok = False
                    print("  [FAIL] %s %s 카테고리 라벨 없음: %s" % (mk, e[key], e["cat"]))
                if e["group"] not in GROUP_LABELS:
                    ok = False
                    print("  [FAIL] %s %s 그룹 라벨 없음: %s" % (mk, e[key], e["group"]))
        print("합계: %d종목 (목표 %d)" % (total, total_expected()))
        if total != total_expected() or total != 535:
            ok = False
            print("  [FAIL] 전체 535종목 불일치")
        print("활성 시장:", ",".join(ACTIVE_MARKETS), "· 준비 중:", ",".join(t for t in MARKET_TABS if t not in ACTIVE_MARKETS))
        print("결과:", "ALL PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    else:
        print("US", len(US_ETFS), "KR", len(KR_ETFS), "global", {mk: len(GLOBAL_ETFS.get(mk, [])) for mk in GLOBAL_MARKETS})
