#!/usr/bin/env python3
"""Stocktier ETF — 유니버스 정의 (미국 250 + 한국 100 = 350종목).

자산군 분류:
  US: us_equity(미국주식) · foreign_equity(해외주식) · bond(채권) · commodity(원자재) · us_leverage(레버리지·인버스)
  KR: kr_equity(한국주식) · kr_bond(채권·파킹) · kr_commodity(원자재) · kr_leverage(레버리지·인버스)

등급은 각 자산군(그룹) 내부에서 v8 TrendFlow 변형 A(95:5) 점수(z 통계·경계는 백테스트 Train 동결값)로 매긴다.
  - 채권형(bond·kr_bond): '채권형 내 상대 등급(Asset-class relative)'
  - 원자재형(commodity·kr_commodity): 변동성/꼬리손실 주의
  - 레버리지·인버스(us_leverage·kr_leverage): 최대 B등급 상한 + '고위험 레버리지 · 감쇠 주의'
kr_commodity(6종목)는 백테스트 Train 표본이 작아 같은 기초자산군인 US commodity의 동결 z 통계·경계를 공용한다.

`python3 etf_universe.py --check` 로 그룹별 개수(250/100)를 확인한다.
"""

US_ETFS = [
    {"ticker": 'SPY', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR S&P 500 ETF Trust'},
    {"ticker": 'VOO', "group": 'us_equity', "cat": 'index', "name": 'Vanguard S&P 500 ETF'},
    {"ticker": 'IVV', "group": 'us_equity', "cat": 'index', "name": 'iShares Core S&P 500 ETF'},
    {"ticker": 'VTI', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Total Stock Market ETF'},
    {"ticker": 'QQQ', "group": 'us_equity', "cat": 'index', "name": 'Invesco QQQ Trust'},
    {"ticker": 'QQQM', "group": 'us_equity', "cat": 'index', "name": 'Invesco NASDAQ 100 ETF'},
    {"ticker": 'IWM', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 2000 ETF'},
    {"ticker": 'IWN', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 2000 Value ETF'},
    {"ticker": 'IWO', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 2000 Growth ETF'},
    {"ticker": 'DIA', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR Dow Jones Industrial Average ETF Trust'},
    {"ticker": 'MDY', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR S&P MIDCAP 400 ETF Trust'},
    {"ticker": 'RSP', "group": 'us_equity', "cat": 'index', "name": 'Invesco S&P 500 Equal Weight ETF'},
    {"ticker": 'VTV', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Value ETF'},
    {"ticker": 'VUG', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Growth ETF'},
    {"ticker": 'IWF', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 1000 Growth ETF'},
    {"ticker": 'IWD', "group": 'us_equity', "cat": 'index', "name": 'iShares Russell 1000 Value ETF'},
    {"ticker": 'VV', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Large-Cap ETF'},
    {"ticker": 'VO', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Mid-Cap ETF'},
    {"ticker": 'VB', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Small-Cap ETF'},
    {"ticker": 'VBR', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Morningstar Small-Cap Value ETF'},
    {"ticker": 'VXF', "group": 'us_equity', "cat": 'index', "name": 'Vanguard Extended Market Index Fund ETF Shares'},
    {"ticker": 'SCHX', "group": 'us_equity', "cat": 'index', "name": 'Schwab U.S. Large-Cap ETF'},
    {"ticker": 'SPTM', "group": 'us_equity', "cat": 'index', "name": 'State Street SPDR Portfolio S&P 1500 Composite Stock Market ETF'},
    {"ticker": 'ITOT', "group": 'us_equity', "cat": 'index', "name": 'iShares Core S&P Total U.S. Stock Market ETF'},
    {"ticker": 'SCHB', "group": 'us_equity', "cat": 'index', "name": 'Schwab U.S. Broad Market ETF'},
    {"ticker": 'OEF', "group": 'us_equity', "cat": 'index', "name": 'iShares S&P 100 ETF'},
    {"ticker": 'SCHD', "group": 'us_equity', "cat": 'dividend', "name": 'Schwab U.S. Dividend Equity ETF'},
    {"ticker": 'VIG', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard Dividend Appreciation Index Fund ETF Shares'},
    {"ticker": 'VYM', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard High Dividend Yield Index Fund ETF Shares'},
    {"ticker": 'DVY', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Select Dividend ETF'},
    {"ticker": 'DGRO', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Core Dividend Growth ETF'},
    {"ticker": 'JEPI', "group": 'us_equity', "cat": 'dividend', "name": 'JPMorgan Equity Premium Income ETF'},
    {"ticker": 'JEPQ', "group": 'us_equity', "cat": 'dividend', "name": 'JPMorgan Nasdaq Equity Premium Income ETF'},
    {"ticker": 'SPHD', "group": 'us_equity', "cat": 'dividend', "name": 'Invesco S&P 500 High Dividend Low Volatility ETF'},
    {"ticker": 'SDY', "group": 'us_equity', "cat": 'dividend', "name": 'State Street SPDR S&P Dividend ETF'},
    {"ticker": 'NOBL', "group": 'us_equity', "cat": 'dividend', "name": 'ProShares S&P 500 Dividend Aristocrats ETF'},
    {"ticker": 'DGRW', "group": 'us_equity', "cat": 'dividend', "name": 'WisdomTree U.S. Quality Dividend Growth Fund'},
    {"ticker": 'VYMI', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard International High Dividend Yield Index Fund ETF Shares'},
    {"ticker": 'VIGI', "group": 'us_equity', "cat": 'dividend', "name": 'Vanguard International Dividend Appreciation Index Fund ETF Shares'},
    {"ticker": 'SCHY', "group": 'us_equity', "cat": 'dividend', "name": 'Schwab International Dividend Equity ETF'},
    {"ticker": 'HDV', "group": 'us_equity', "cat": 'dividend', "name": 'iShares Core High Dividend ETF'},
    {"ticker": 'FDL', "group": 'us_equity', "cat": 'dividend', "name": 'First Trust Morningstar Dividend Leaders Index Fund'},
    {"ticker": 'FDVV', "group": 'us_equity', "cat": 'dividend', "name": 'Fidelity High Dividend ETF'},
    {"ticker": 'DIVO', "group": 'us_equity', "cat": 'dividend', "name": 'Amplify CWP Enhanced Dividend Income ETF'},
    {"ticker": 'QYLD', "group": 'us_equity', "cat": 'dividend', "name": 'Global X NASDAQ 100 Covered Call ETF'},
    {"ticker": 'XYLD', "group": 'us_equity', "cat": 'dividend', "name": 'Global X S&P 500 Covered Call ETF'},
    {"ticker": 'RYLD', "group": 'us_equity', "cat": 'dividend', "name": 'Global X Russell 2000 Covered Call ETF'},
    {"ticker": 'SPYI', "group": 'us_equity', "cat": 'dividend', "name": 'Neos S&P 500(R) High Income ETF'},
    {"ticker": 'QQQI', "group": 'us_equity', "cat": 'dividend', "name": 'NEOS NASDAQ-100(R) High Income ETF'},
    {"ticker": 'GPIQ', "group": 'us_equity', "cat": 'dividend', "name": 'Goldman Sachs Nasdaq-100 Premiu'},
    {"ticker": 'GPIX', "group": 'us_equity', "cat": 'dividend', "name": 'Goldman Sachs S&P 500 Premium Income ETF'},
    {"ticker": 'SPYD', "group": 'us_equity', "cat": 'dividend', "name": 'State Street SPDR Portfolio S&P 500 High Dividend ETF'},
    {"ticker": 'KNG', "group": 'us_equity', "cat": 'dividend', "name": 'FT Cboe Vest S&P 500 Dividend Aristocrats Target Income ETF'},
    {"ticker": 'RDVY', "group": 'us_equity', "cat": 'dividend', "name": 'First Trust Rising Dividend Achievers ETF'},
    {"ticker": 'DGRS', "group": 'us_equity', "cat": 'dividend', "name": 'WisdomTree U.S. SmallCap Quality Dividend Growth Fund'},
    {"ticker": 'SPGP', "group": 'us_equity', "cat": 'dividend', "name": 'Invesco S&P 500 GARP ETF'},
    {"ticker": 'MTUM', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Momentum Factor ETF'},
    {"ticker": 'QUAL', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Quality Factor ETF'},
    {"ticker": 'USMV', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Min Vol Factor ETF'},
    {"ticker": 'SPLV', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P 500 Low Volatility ETF'},
    {"ticker": 'VLUE', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Value Factor ETF'},
    {"ticker": 'SIZE', "group": 'us_equity', "cat": 'factor', "name": 'iShares MSCI USA Size Factor ETF'},
    {"ticker": 'COWZ', "group": 'us_equity', "cat": 'factor', "name": 'Pacer US Cash Cows 100 ETF'},
    {"ticker": 'CALF', "group": 'us_equity', "cat": 'factor', "name": 'Pacer US Small Cap Cash Cows 100 ETF'},
    {"ticker": 'MOAT', "group": 'us_equity', "cat": 'factor', "name": 'VanEck Morningstar Wide Moat ETF'},
    {"ticker": 'SCHG', "group": 'us_equity', "cat": 'factor', "name": 'Schwab U.S. Large-Cap Growth ETF'},
    {"ticker": 'SCHV', "group": 'us_equity', "cat": 'factor', "name": 'Schwab U.S. Large-Cap Value ETF'},
    {"ticker": 'RPG', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P 500 Pure Growth ETF'},
    {"ticker": 'SPMO', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P 500 Momentum ETF'},
    {"ticker": 'SPHQ', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P 500 Quality ETF'},
    {"ticker": 'EPS', "group": 'us_equity', "cat": 'factor', "name": 'WisdomTree U.S. LargeCap Fund'},
    {"ticker": 'IJR', "group": 'us_equity', "cat": 'factor', "name": 'iShares Core S&P Small-Cap ETF'},
    {"ticker": 'IJH', "group": 'us_equity', "cat": 'factor', "name": 'iShares Core S&P Mid-Cap ETF'},
    {"ticker": 'XSVM', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P SmallCap Value with Momentum ETF'},
    {"ticker": 'RWJ', "group": 'us_equity', "cat": 'factor', "name": 'Invesco S&P SmallCap 600 Revenue ETF'},
    {"ticker": 'JQUA', "group": 'us_equity', "cat": 'factor', "name": 'JPMorgan U.S. Quality Factor ETF'},
    {"ticker": 'LRGF', "group": 'us_equity', "cat": 'factor', "name": 'iShares U.S. Equity Factor ETF'},
    {"ticker": 'QMOM', "group": 'us_equity', "cat": 'factor', "name": 'Alpha Architect U.S. Quantitative Momentum ETF'},
    {"ticker": 'IMCG', "group": 'us_equity', "cat": 'factor', "name": 'iShares Morningstar Mid-Cap Growth ETF'},
    {"ticker": 'FNDX', "group": 'us_equity', "cat": 'factor', "name": 'Schwab Fundamental U.S. Large Company ETF'},
    {"ticker": 'XLK', "group": 'us_equity', "cat": 'sector', "name": 'State Street Technology Select Sector SPDR ETF'},
    {"ticker": 'XLF', "group": 'us_equity', "cat": 'sector', "name": 'State Street Financial Select Sector SPDR ETF'},
    {"ticker": 'XLE', "group": 'us_equity', "cat": 'sector', "name": 'State Street Energy Select Sector SPDR ETF'},
    {"ticker": 'XLV', "group": 'us_equity', "cat": 'sector', "name": 'State Street Health Care Select Sector SPDR ETF'},
    {"ticker": 'XLI', "group": 'us_equity', "cat": 'sector', "name": 'State Street Industrial Select Sector SPDR ETF'},
    {"ticker": 'XLY', "group": 'us_equity', "cat": 'sector', "name": 'State Street Consumer Discretionary Select Sector SPDR ETF'},
    {"ticker": 'XLP', "group": 'us_equity', "cat": 'sector', "name": 'State Street Consumer Staples Select Sector SPDR ETF'},
    {"ticker": 'XLU', "group": 'us_equity', "cat": 'sector', "name": 'State Street Utilities Select Sector SPDR ETF'},
    {"ticker": 'XLRE', "group": 'us_equity', "cat": 'sector', "name": 'State Street Real Estate Select Sector SPDR ETF'},
    {"ticker": 'XLB', "group": 'us_equity', "cat": 'sector', "name": 'State Street Materials Select Sector SPDR ETF'},
    {"ticker": 'XLC', "group": 'us_equity', "cat": 'sector', "name": 'State Street Communication Services Select Sector SPDR ETF'},
    {"ticker": 'SMH', "group": 'us_equity', "cat": 'sector', "name": 'VanEck Semiconductor ETF'},
    {"ticker": 'SOXX', "group": 'us_equity', "cat": 'sector', "name": 'iShares Semiconductor ETF'},
    {"ticker": 'IGV', "group": 'us_equity', "cat": 'sector', "name": 'iShares Expanded Tech-Software Sector ETF'},
    {"ticker": 'XBI', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Biotech ETF'},
    {"ticker": 'KRE', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Regional Banking ETF'},
    {"ticker": 'XOP', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Oil & Gas Exploration & Production ETF'},
    {"ticker": 'VNQ', "group": 'us_equity', "cat": 'sector', "name": 'Vanguard Real Estate Index Fund ETF Shares'},
    {"ticker": 'XRT', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Retail ETF'},
    {"ticker": 'XHB', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Homebuilders ETF'},
    {"ticker": 'XME', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Metals & Mining ETF'},
    {"ticker": 'IYT', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Transportation ETF'},
    {"ticker": 'JETS', "group": 'us_equity', "cat": 'sector', "name": 'U.S. Global Jets ETF'},
    {"ticker": 'ITA', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Aerospace & Defense ETF'},
    {"ticker": 'XAR', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Aerospace & Defense ETF'},
    {"ticker": 'IBB', "group": 'us_equity', "cat": 'sector', "name": 'iShares Biotechnology ETF'},
    {"ticker": 'IHI', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Medical Devices ETF'},
    {"ticker": 'XPH', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Pharmaceuticals ETF'},
    {"ticker": 'KBE', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Bank ETF'},
    {"ticker": 'KCE', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Capital Markets ETF'},
    {"ticker": 'IAI', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Broker-Dealers & Securities Exchanges ETF'},
    {"ticker": 'XSD', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Semiconductor ETF'},
    {"ticker": 'PSI', "group": 'us_equity', "cat": 'sector', "name": 'Invesco Semiconductors ETF'},
    {"ticker": 'XSW', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Software & Services ETF'},
    {"ticker": 'KBWB', "group": 'us_equity', "cat": 'sector', "name": 'Invesco KBW Bank ETF'},
    {"ticker": 'FNCL', "group": 'us_equity', "cat": 'sector', "name": 'Fidelity MSCI Financials Index ETF'},
    {"ticker": 'VOX', "group": 'us_equity', "cat": 'sector', "name": 'Vanguard Communication Services Index Fund ETF Shares'},
    {"ticker": 'IYR', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Real Estate ETF'},
    {"ticker": 'ITB', "group": 'us_equity', "cat": 'sector', "name": 'iShares U.S. Home Construction ETF'},
    {"ticker": 'XTL', "group": 'us_equity', "cat": 'sector', "name": 'State Street SPDR S&P Telecom ETF'},
    {"ticker": 'CIBR', "group": 'us_equity', "cat": 'theme', "name": 'First Trust NASDAQ Cybersecurity ETF'},
    {"ticker": 'PAVE', "group": 'us_equity', "cat": 'theme', "name": 'Global X U.S. Infrastructure Development ETF'},
    {"ticker": 'BAI', "group": 'us_equity', "cat": 'theme', "name": 'iShares A.I. Innovation and Tech Active ETF'},
    {"ticker": 'AIQ', "group": 'us_equity', "cat": 'theme', "name": 'Global X Artificial Intelligence & Technology ETF'},
    {"ticker": 'ARKK', "group": 'us_equity', "cat": 'theme', "name": 'ARK Innovation ETF'},
    {"ticker": 'URA', "group": 'us_equity', "cat": 'theme', "name": 'Global X Uranium ETF'},
    {"ticker": 'IFRA', "group": 'us_equity', "cat": 'theme', "name": 'iShares U.S. Infrastructure ETF'},
    {"ticker": 'HACK', "group": 'us_equity', "cat": 'theme', "name": 'Amplify Cybersecurity ETF'},
    {"ticker": 'SKYY', "group": 'us_equity', "cat": 'theme', "name": 'First Trust Cloud Computing ETF'},
    {"ticker": 'BOTZ', "group": 'us_equity', "cat": 'theme', "name": 'Global X Robotics & Artificial Intelligence ETF'},
    {"ticker": 'VXUS', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard Total International Stock Index Fund ETF Shares'},
    {"ticker": 'VEA', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Developed Markets Index Fund ETF Shares'},
    {"ticker": 'IEFA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Core MSCI EAFE ETF'},
    {"ticker": 'VWO', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Emerging Markets Index Fund ETF Shares'},
    {"ticker": 'IEMG', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Core MSCI Emerging Markets ETF'},
    {"ticker": 'VEU', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE All-World ex-US Index Fund ETF Shares'},
    {"ticker": 'EFA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI EAFE ETF'},
    {"ticker": 'VGK', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Europe ETF'},
    {"ticker": 'ACWI', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI ACWI ETF'},
    {"ticker": 'EEM', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Emerging Markets ETF'},
    {"ticker": 'EWJ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Japan ETF'},
    {"ticker": 'EWY', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI South Korea ETF'},
    {"ticker": 'VSS', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE All-World ex-US Small-Cap Index Fund ETF Shares'},
    {"ticker": 'SCZ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI EAFE Small-Cap ETF'},
    {"ticker": 'VPL', "group": 'foreign_equity', "cat": 'intl', "name": 'Vanguard FTSE Pacific Index Fund ETF Shares'},
    {"ticker": 'IEUR', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Core MSCI Europe ETF'},
    {"ticker": 'EWZ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Brazil ETF'},
    {"ticker": 'EWT', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Taiwan ETF'},
    {"ticker": 'INDA', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI India ETF'},
    {"ticker": 'EWC', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Canada ETF'},
    {"ticker": 'MCHI', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI China ETF'},
    {"ticker": 'KWEB', "group": 'foreign_equity', "cat": 'intl', "name": 'KraneShares CSI China Internet ETF'},
    {"ticker": 'FXI', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares China Large-Cap ETF'},
    {"ticker": 'EWU', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI United Kingdom ETF'},
    {"ticker": 'AAXJ', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI All Country Asia ex Japan ETF'},
    {"ticker": 'ILF', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Latin America 40 ETF'},
    {"ticker": 'EWL', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Switzerland ETF'},
    {"ticker": 'EWG', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Germany ETF'},
    {"ticker": 'EWP', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Spain ETF'},
    {"ticker": 'CQQQ', "group": 'foreign_equity', "cat": 'intl', "name": 'Invesco China Technology ETF'},
    {"ticker": 'IEV', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares Europe ETF'},
    {"ticker": 'EWW', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Mexico ETF'},
    {"ticker": 'EWD', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Sweden ETF'},
    {"ticker": 'EWH', "group": 'foreign_equity', "cat": 'intl', "name": 'iShares MSCI Hong Kong ETF'},
    {"ticker": 'ASHR', "group": 'foreign_equity', "cat": 'intl', "name": 'Xtrackers Harvest CSI 300 China A-Shares ETF'},
    {"ticker": 'BND', "group": 'bond', "cat": 'bond', "name": 'Vanguard Total Bond Market Index Fund ETF Shares'},
    {"ticker": 'AGG', "group": 'bond', "cat": 'bond', "name": 'iShares Core U.S. Aggregate Bond ETF'},
    {"ticker": 'BNDX', "group": 'bond', "cat": 'bond', "name": 'Vanguard Total International Bond Index Fund ETF Shares'},
    {"ticker": 'SGOV', "group": 'bond', "cat": 'bond', "name": 'iShares 0-3 Month Treasury Bond ETF'},
    {"ticker": 'VTIP', "group": 'bond', "cat": 'bond', "name": 'Vanguard Short-Term Inflation-Protected Securities Index Fund ETF Shares'},
    {"ticker": 'VCIT', "group": 'bond', "cat": 'bond', "name": 'Vanguard Intermediate-Term Corporate Bond Index Fund ETF Shares'},
    {"ticker": 'VTEB', "group": 'bond', "cat": 'bond', "name": 'Vanguard Tax-Exempt Bond Index Fund ETF Shares'},
    {"ticker": 'MUB', "group": 'bond', "cat": 'bond', "name": 'iShares National Muni Bond ETF'},
    {"ticker": 'VCSH', "group": 'bond', "cat": 'bond', "name": 'Vanguard Short-Term Corporate Bond Index Fund ETF Shares'},
    {"ticker": 'BIL', "group": 'bond', "cat": 'bond', "name": 'State Street SPDR Bloomberg 1-3 Month T-Bill ETF'},
    {"ticker": 'BIV', "group": 'bond', "cat": 'bond', "name": 'Vanguard Intermediate-Term Bond Index Fund ETF Shares'},
    {"ticker": 'VGIT', "group": 'bond', "cat": 'bond', "name": 'Vanguard Intermediate-Term Treasury Index Fund ETF Shares'},
    {"ticker": 'IUSB', "group": 'bond', "cat": 'bond', "name": 'iShares Core Universal USD Bond ETF'},
    {"ticker": 'TLT', "group": 'bond', "cat": 'bond', "name": 'iShares 20+ Year Treasury Bond ETF'},
    {"ticker": 'IEF', "group": 'bond', "cat": 'bond', "name": 'iShares 7-10 Year Treasury Bond ETF'},
    {"ticker": 'JPST', "group": 'bond', "cat": 'bond', "name": 'JPMorgan Ultra-Short Income ETF'},
    {"ticker": 'VGSH', "group": 'bond', "cat": 'bond', "name": 'Vanguard Short-Term Treasury Index Fund ETF Shares'},
    {"ticker": 'GOVT', "group": 'bond', "cat": 'bond', "name": 'iShares U.S. Treasury Bond ETF'},
    {"ticker": 'LQD', "group": 'bond', "cat": 'bond', "name": 'iShares iBoxx $ Investment Grade Corporate Bond ETF'},
    {"ticker": 'USHY', "group": 'bond', "cat": 'bond', "name": 'iShares Broad USD High Yield Corporate Bond ETF'},
    {"ticker": 'SHY', "group": 'bond', "cat": 'bond', "name": 'iShares 1-3 Year Treasury Bond ETF'},
    {"ticker": 'USFR', "group": 'bond', "cat": 'bond', "name": 'WisdomTree Floating Rate Treasury Fund'},
    {"ticker": 'SHV', "group": 'bond', "cat": 'bond', "name": 'iShares 0–1 Year Treasury Bond ETF'},
    {"ticker": 'PULS', "group": 'bond', "cat": 'bond', "name": 'PGIM Ultra Short Bond ETF'},
    {"ticker": 'MINT', "group": 'bond', "cat": 'bond', "name": 'PIMCO Enhanced Short Maturity Active Exchange-Traded Fund'},
    {"ticker": 'SCHP', "group": 'bond', "cat": 'bond', "name": 'Schwab U.S. TIPS ETF'},
    {"ticker": 'IEI', "group": 'bond', "cat": 'bond', "name": 'iShares 3-7 Year Treasury Bond ETF'},
    {"ticker": 'HYG', "group": 'bond', "cat": 'bond', "name": 'iShares iBoxx $ High Yield Corporate Bond ETF'},
    {"ticker": 'STIP', "group": 'bond', "cat": 'bond', "name": 'iShares 0-5 Year TIPS Bond ETF'},
    {"ticker": 'VGLT', "group": 'bond', "cat": 'bond', "name": 'Vanguard Long-Term Treasury Index Fund ETF Shares'},
    {"ticker": 'TLH', "group": 'bond', "cat": 'bond', "name": 'iShares 10-20 Year Treasury Bond ETF'},
    {"ticker": 'TIP', "group": 'bond', "cat": 'bond', "name": 'iShares TIPS Bond ETF'},
    {"ticker": 'EMB', "group": 'bond', "cat": 'bond', "name": 'iShares J.P. Morgan USD Emerging Markets Bond ETF'},
    {"ticker": 'IAGG', "group": 'bond', "cat": 'bond', "name": 'iShares Core International Aggregate Bond ETF'},
    {"ticker": 'SPTL', "group": 'bond', "cat": 'bond', "name": 'State Street SPDR Portfolio Long Term Treasury Index ETF'},
    {"ticker": 'GLD', "group": 'commodity', "cat": 'commodity', "name": 'SPDR Gold Shares'},
    {"ticker": 'IAU', "group": 'commodity', "cat": 'commodity', "name": 'iShares Gold Trust'},
    {"ticker": 'GLDM', "group": 'commodity', "cat": 'commodity', "name": 'SPDR Gold MiniShares'},
    {"ticker": 'GDX', "group": 'commodity', "cat": 'commodity', "name": 'VanEck Gold Miners ETF'},
    {"ticker": 'SLV', "group": 'commodity', "cat": 'commodity', "name": 'iShares Silver Trust'},
    {"ticker": 'PDBC', "group": 'commodity', "cat": 'commodity', "name": 'Invesco Optimum Yield Diversified Commodity Strategy No K-1 ETF'},
    {"ticker": 'GDXJ', "group": 'commodity', "cat": 'commodity', "name": 'VanEck Junior Gold Miners ETF'},
    {"ticker": 'SGOL', "group": 'commodity', "cat": 'commodity', "name": 'abrdn Physical Gold Shares ETF'},
    {"ticker": 'COPX', "group": 'commodity', "cat": 'commodity', "name": 'Global X Copper Miners ETF'},
    {"ticker": 'SIL', "group": 'commodity', "cat": 'commodity', "name": 'Global X Silver Miners ETF'},
    {"ticker": 'SIVR', "group": 'commodity', "cat": 'commodity', "name": 'abrdn Physical Silver Shares ETF'},
    {"ticker": 'SILJ', "group": 'commodity', "cat": 'commodity', "name": 'Amplify Junior Silver Miners ETF'},
    {"ticker": 'USO', "group": 'commodity', "cat": 'commodity', "name": 'United States Oil Fund, LP'},
    {"ticker": 'DBC', "group": 'commodity', "cat": 'commodity', "name": 'Invesco DB Commodity Index Tracking Fund'},
    {"ticker": 'PPLT', "group": 'commodity', "cat": 'commodity', "name": 'abrdn Physical Platinum Shares ETF'},
    {"ticker": 'DBA', "group": 'commodity', "cat": 'commodity', "name": 'Invesco DB Agriculture Fund'},
    {"ticker": 'GSG', "group": 'commodity', "cat": 'commodity', "name": 'iShares S&P GSCI Commodity-Indexed Trust'},
    {"ticker": 'BNO', "group": 'commodity', "cat": 'commodity', "name": 'United States Brent Oil Fund, LP'},
    {"ticker": 'CPER', "group": 'commodity', "cat": 'commodity', "name": 'United States Copper Index Fund, LP'},
    {"ticker": 'PALL', "group": 'commodity', "cat": 'commodity', "name": 'abrdn Physical Palladium Shares ETF'},
    {"ticker": 'TQQQ', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro QQQ'},
    {"ticker": 'SOXL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Semiconductor Bull 3X Shares'},
    {"ticker": 'QLD', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra QQQ'},
    {"ticker": 'SSO', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra S&P500'},
    {"ticker": 'SPXL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily S&P500 Bull 3X Shares'},
    {"ticker": 'UPRO', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro S&P500'},
    {"ticker": 'TECL', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Technology Bull 3X Shares'},
    {"ticker": 'FAS', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Financial Bull 3X Shares'},
    {"ticker": 'TMF', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily 20+ Year Treasury Bull 3X Shares'},
    {"ticker": 'BULZ', "group": 'us_leverage', "cat": 'leverage', "name": 'MicroSectors Solactive FANG Innovation 3X Leveraged ETNs'},
    {"ticker": 'SQQQ', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro Short QQQ'},
    {"ticker": 'TNA', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Small Cap Bull 3X Shares'},
    {"ticker": 'ROM', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra Technology'},
    {"ticker": 'SOXS', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Semiconductor Bear 3X Shares'},
    {"ticker": 'NUGT', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Gold Miners Index Bull 2X Shares'},
    {"ticker": 'UDOW', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro Dow30'},
    {"ticker": 'LABU', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily S&P Biotech Bull 3X Shares'},
    {"ticker": 'YINN', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily FTSE China Bull 3X Shares'},
    {"ticker": 'DDM', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Ultra Dow30'},
    {"ticker": 'JNUG', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Junior Gold Miners Index Bull 2X Shares'},
    {"ticker": 'SPXU', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraPro Short S&P500'},
    {"ticker": 'VXX', "group": 'us_leverage', "cat": 'leverage', "name": 'iPath Series B S&P 500 VIX Short-Term Futures ETN'},
    {"ticker": 'TBT', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraShort 20+ Year Treasury'},
    {"ticker": 'SVXY', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares Short VIX Short-Term Futures ETF'},
    {"ticker": 'SPXS', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily S&P 500 Bear 3X Shares'},
    {"ticker": 'ERX', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Energy Bull 2X Shares'},
    {"ticker": 'QID', "group": 'us_leverage', "cat": 'leverage', "name": 'ProShares UltraShort QQQ'},
    {"ticker": 'TMV', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily 20+ Year Treasury Bear 3X Shares'},
    {"ticker": 'TZA', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily Small Cap Bear 3X Shares'},
    {"ticker": 'GUSH', "group": 'us_leverage', "cat": 'leverage', "name": 'Direxion Daily S&P Oil & Gas Exp. & Prod. Bull 2X Shares'},
]

KR_ETFS = [
    {"code": '069500', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 200'},
    {"code": '102110', "group": 'kr_equity', "cat": 'kr_index', "name": 'TIGER 200'},
    {"code": '148020', "group": 'kr_equity', "cat": 'kr_index', "name": 'RISE 200'},
    {"code": '229200', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 코스닥150'},
    {"code": '232080', "group": 'kr_equity', "cat": 'kr_index', "name": 'TIGER 코스닥150'},
    {"code": '278530', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 200TR'},
    {"code": '152100', "group": 'kr_equity', "cat": 'kr_index', "name": 'PLUS 200'},
    {"code": '105190', "group": 'kr_equity', "cat": 'kr_index', "name": 'ACE 200'},
    {"code": '226490', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 코스피'},
    {"code": '237350', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX 코스피100'},
    {"code": '278540', "group": 'kr_equity', "cat": 'kr_index', "name": 'KODEX MSCI Korea TR'},
    {"code": '294400', "group": 'kr_equity', "cat": 'kr_index', "name": 'KIWOOM 200TR'},
    {"code": '295040', "group": 'kr_equity', "cat": 'kr_index', "name": 'SOL 200TR'},
    {"code": '161510', "group": 'kr_equity', "cat": 'kr_index', "name": 'PLUS 고배당주'},
    {"code": '441800', "group": 'kr_equity', "cat": 'kr_index', "name": 'TIME Korea플러스배당액티브'},
    {"code": '360750', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국S&P500'},
    {"code": '133690', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국나스닥100'},
    {"code": '379800', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국S&P500'},
    {"code": '379810', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국나스닥100'},
    {"code": '381180', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국필라델피아반도체나스닥'},
    {"code": '458730', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국배당다우존스'},
    {"code": '360200', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국S&P500'},
    {"code": '381170', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국테크TOP10 INDXX'},
    {"code": '367380', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국나스닥100'},
    {"code": '486290', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIGER 미국나스닥100타겟데일리커버드콜'},
    {"code": '426030', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIME 미국나스닥100액티브'},
    {"code": '368590', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'RISE 미국나스닥100'},
    {"code": '379780', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'RISE 미국S&P500'},
    {"code": '456600', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'TIME 글로벌AI인공지능액티브'},
    {"code": '465580', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국빅테크TOP7 Plus'},
    {"code": '449180', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국S&P500(H)'},
    {"code": '446770', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 글로벌반도체TOP4 Plus'},
    {"code": '446720', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'SOL 미국배당다우존스'},
    {"code": '487230', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국AI전력핵심인프라'},
    {"code": '442580', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'PLUS 글로벌HBM반도체'},
    {"code": '402970', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'ACE 미국배당다우존스'},
    {"code": '390390', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국반도체'},
    {"code": '489250', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국배당다우존스'},
    {"code": '314250', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국빅테크10(H)'},
    {"code": '441640', "group": 'kr_equity', "cat": 'kr_overseas', "name": 'KODEX 미국배당커버드콜액티브'},
    {"code": '396500', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 반도체TOP10'},
    {"code": '091160', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 반도체'},
    {"code": '395160', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX AI반도체TOP2플러스'},
    {"code": '487240', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX AI전력핵심설비'},
    {"code": '395270', "group": 'kr_equity', "cat": 'kr_sector', "name": 'HANARO Fn K-반도체'},
    {"code": '305720', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 2차전지산업'},
    {"code": '329200', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 리츠부동산인프라'},
    {"code": '445290', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 로봇액티브'},
    {"code": '466920', "group": 'kr_equity', "cat": 'kr_sector', "name": 'SOL 조선TOP3플러스'},
    {"code": '455850', "group": 'kr_equity', "cat": 'kr_sector', "name": 'SOL AI반도체소부장'},
    {"code": '091230', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 반도체'},
    {"code": '305540', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 2차전지테마'},
    {"code": '0080G0', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 방산TOP10'},
    {"code": '0117V0', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 코리아AI전력기기TOP3플러스'},
    {"code": '466940', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 은행고배당플러스TOP10'},
    {"code": '469150', "group": 'kr_equity', "cat": 'kr_sector', "name": 'ACE AI반도체TOP3+'},
    {"code": '449450', "group": 'kr_equity', "cat": 'kr_sector', "name": 'PLUS K방산'},
    {"code": '364980', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 2차전지TOP10'},
    {"code": '0091P0', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 코리아원자력'},
    {"code": '434730', "group": 'kr_equity', "cat": 'kr_sector', "name": 'HANARO 원자력iSelect'},
    {"code": '476800', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 한국부동산리츠인프라'},
    {"code": '471990', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX AI반도체핵심장비'},
    {"code": '463250', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER K방산&우주'},
    {"code": '469070', "group": 'kr_equity', "cat": 'kr_sector', "name": 'RISE AI&로봇'},
    {"code": '494670', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 조선TOP10'},
    {"code": '091180', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 자동차'},
    {"code": '462900', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KoAct 바이오헬스케어액티브'},
    {"code": '421320', "group": 'kr_equity', "cat": 'kr_sector', "name": 'PLUS 우주항공'},
    {"code": '364970', "group": 'kr_equity', "cat": 'kr_sector', "name": 'TIGER 바이오TOP10'},
    {"code": '091170', "group": 'kr_equity', "cat": 'kr_sector', "name": 'KODEX 은행'},
    {"code": '488770', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 머니마켓액티브'},
    {"code": '459580', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX CD금리액티브(합성)'},
    {"code": '423160', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX KOFR금리액티브(합성)'},
    {"code": '357870', "group": 'kr_bond', "cat": 'kr_bond', "name": 'TIGER CD금리투자KIS(합성)'},
    {"code": '273130', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 종합채권(AA-이상)액티브'},
    {"code": '449170', "group": 'kr_bond', "cat": 'kr_bond', "name": 'TIGER KOFR금리액티브(합성)'},
    {"code": '214980', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 단기채권PLUS'},
    {"code": '114260', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 국고채3년'},
    {"code": '153130', "group": 'kr_bond', "cat": 'kr_bond', "name": 'KODEX 단기채권'},
    {"code": '453850', "group": 'kr_bond', "cat": 'kr_bond', "name": 'ACE 미국30년국채액티브(H)'},
    {"code": '385540', "group": 'kr_bond', "cat": 'kr_bond', "name": 'RISE 종합채권(A-이상)액티브'},
    {"code": '272580', "group": 'kr_bond', "cat": 'kr_bond', "name": 'TIGER 단기채권액티브'},
    {"code": '411060', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'ACE KRX금현물'},
    {"code": '0072R0', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'TIGER KRX금현물'},
    {"code": '144600', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'KODEX 은선물(H)'},
    {"code": '160580', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'TIGER 구리실물'},
    {"code": '139320', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'TIGER 금은선물(H)'},
    {"code": '261220', "group": 'kr_commodity', "cat": 'kr_commodity', "name": 'KODEX WTI원유선물(H)'},
    {"code": '122630', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 레버리지'},
    {"code": '233740', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 코스닥150레버리지'},
    {"code": '114800', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 인버스'},
    {"code": '252670', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 200선물인버스2X'},
    {"code": '418660', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 미국나스닥100레버리지(합성)'},
    {"code": '462330', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 2차전지산업레버리지'},
    {"code": '494310', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 반도체레버리지'},
    {"code": '488080', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 반도체TOP10레버리지'},
    {"code": '423920', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 미국필라델피아반도체레버리지(합성)'},
    {"code": '251340', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 코스닥150선물인버스'},
    {"code": '225040', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'TIGER 미국S&P500레버리지(합성 H)'},
    {"code": '409820', "group": 'kr_leverage', "cat": 'kr_leverage', "name": 'KODEX 미국나스닥100레버리지(합성 H)'},
]

US_GROUPS = ["us_equity", "foreign_equity", "bond", "commodity", "us_leverage"]
KR_GROUPS = ["kr_equity", "kr_bond", "kr_commodity", "kr_leverage"]
ALL_GROUPS = US_GROUPS + KR_GROUPS
LEVERAGE_GROUPS = {"us_leverage", "kr_leverage"}
BOND_GROUPS = {"bond", "kr_bond"}
COMMODITY_GROUPS = {"commodity", "kr_commodity"}

# 그룹별 벤치마크(상대강도 RS 보조축 기준)
BENCH_US = {"us_equity": "SPY", "foreign_equity": "ACWI", "bond": "AGG", "commodity": "DBC", "us_leverage": "SPY"}
BENCH_KR = {"kr_equity": "069500", "kr_bond": "114260", "kr_commodity": "411060", "kr_leverage": "069500"}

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

# 10개국 탭 배치(본 사이트와 동일) — US·KR만 활성, 나머지 8개국은 '준비 중'
MARKET_TABS = ["US", "KR", "JP", "HK", "TW", "IN", "CA", "AU", "EU", "ID"]
ACTIVE_MARKETS = ["US", "KR"]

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
}

# 자산군별 v8 TrendFlow 변형 A(95:5) 동결 파라미터 — 백테스트 Train(2016~2021) z 통계·등급 경계(Q 85/60/35%)
#   thr = [S, A, B] 경계, stats = {feature: [mean, std]} (변형 A: 거래량 3피처는 그룹 일별 중앙값으로 나눈 뒤 표준화)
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
    return us_universe() if str(market).upper() == "US" else kr_universe()


def ids_of(market):
    m = str(market).upper()
    return [e["ticker"] for e in US_ETFS] if m == "US" else [e["code"] for e in KR_ETFS]


if __name__ == "__main__":
    import sys
    if "--check" in sys.argv:
        ok = True
        print("US %d종목: " % len(US_ETFS) + " · ".join("%s %d" % (g, sum(1 for e in US_ETFS if e["group"] == g)) for g in US_GROUPS))
        print("KR %d종목: " % len(KR_ETFS) + " · ".join("%s %d" % (g, sum(1 for e in KR_ETFS if e["group"] == g)) for g in KR_GROUPS))
        if len(US_ETFS) != 250 or len(KR_ETFS) != 100:
            ok = False
            print("  [FAIL] 목표 US 250 / KR 100 불일치")
        for mk, lst, key in (("US", US_ETFS, "ticker"), ("KR", KR_ETFS, "code")):
            ids = [e[key] for e in lst]
            if len(ids) != len(set(ids)):
                ok = False
                print("  [FAIL] %s 중복 티커" % mk)
            for e in lst:
                if e["group"] not in GROUP_PARAMS:
                    ok = False
                    print("  [FAIL] %s %s 그룹 파라미터 없음: %s" % (mk, e[key], e["group"]))
                if e["cat"] not in CATEGORY_LABELS:
                    ok = False
                    print("  [FAIL] %s %s 카테고리 라벨 없음: %s" % (mk, e[key], e["cat"]))
        print("결과:", "ALL PASS" if ok else "FAIL")
        sys.exit(0 if ok else 1)
    else:
        print("US", len(US_ETFS), "KR", len(KR_ETFS))
