# -*- coding: utf-8 -*-
"""StockTier ETF — /etf/glossary/ 용어사전 (5개국어 · 28개 용어)."""

# (id, 용어, 영문명, 태그, 본문 HTML)
T_KO = [
 ("etf", "ETF (상장지수펀드)", "Exchange-Traded Fund", ["기초"], "<p>거래소에 상장되어 주식처럼 주문·체결되는 펀드입니다. 기초지수를 추종하는 인덱스형, 배당·섹터·테마형, 채권·원자재형, 레버리지·인버스형까지 상품 구조가 다양합니다. StockTier ETF는 상장 ETF 중 대표 535종목을 다룹니다.</p>"),
 ("aum", "순자산 (AUM)", "Assets Under Management", ["규모", "유동성"], "<p>펀드가 실제로 운용하고 있는 순자산 총액입니다. 클수록 호가 스프레드가 좁고 상장폐지·청산 위험이 낮으며 추적오차도 안정적입니다. StockTier ETF는 순자산을 기본 정렬 기준으로 쓰고, 유니버스 선별에서도 0.5 × z(log AUM) 가중치를 줍니다.</p>"),
 ("nav", "순자산가치 (NAV)", "Net Asset Value", ["가격"], "<p>ETF가 보유한 자산의 순가치를 좌수로 나눈 값입니다. 시장 가격과 NAV가 벌어지면 괴리율이 생기며, 설정·환매(AP) 제도가 이 차이를 좁히는 역할을 합니다.</p>"),
 ("premium", "괴리율 (프리미엄·디스카운트)", "Premium / Discount", ["가격", "거래"], "<p>시장 가격이 NAV보다 얼마나 높은지(프리미엄) 또는 낮은지(디스카운트)를 백분율로 나타낸 값입니다. 장 마감 후나 해외 기초자산의 거래 시간대가 다를 때, 수급이 한쪽으로 몰릴 때 커집니다. 거래 전 증권사 호가와 운용사 공시를 확인하세요.</p>"),
 ("tracking", "추적오차 · 추적차이", "Tracking Difference", ["가격", "비용"], "<p>기초지수 수익률과 ETF 수익률의 차이입니다. 보수율, 리밸런싱 거래비용, 환헤지 비용, 배당 과세 등이 누적된 결과로, 장기 보유에서 실제 부담을 보여 줍니다. 분배금 재투자를 가정한 총수익 기준으로 비교해야 정확합니다.</p>"),
 ("fee", "보수율 (총보수·TER)", "Expense Ratio / Total Expense Ratio", ["비용", "가치"], "<p>운용사가 매년 운용·보관·지수 사용료 명목으로 떼 가는 비율입니다. 펀드 자산에서 차감되므로 통장에 별도 청구서로 나타나지 않습니다. StockTier ETF에서는 가치 축(전체 1.66%)의 절반을 보수율 순위로 채점합니다.</p>"),
 ("divyield", "배당률 (분배율)", "Dividend Yield", ["현금흐름", "가치"], "<p>최근 12개월 분배금을 현재가로 나눈 비율입니다. 채권형·배당형은 높고 성장주·TR·금현물 ETF는 0~1%대입니다. 커버드콜 ETF처럼 12%를 넘는 경우도 있으나, 그 대가로 상승 여력 일부를 포기하므로 총수익과 함께 봐야 합니다.</p>"),
 ("benchmark", "기초지수 · 벤치마크", "Underlying Index / Benchmark", ["기초"], "<p>ETF가 추종하는 지수이자, StockTier ETF가 상대강도를 계산할 때 쓰는 기준입니다. 미국주식 SPY · 해외주식 ACWI · 채권 AGG · 원자재 DBC · 미국 레버리지 SPY, 한국주식·레버리지 KODEX 200 · 채권 KODEX 국고채3년 · 원자재 ACE KRX금현물입니다.</p>"),
 ("rs", "상대강도 (RS)", "Relative Strength", ["보조축"], "<p>ETF 수익률이 같은 자산군 벤치마크보다 최근 10일·20일 동안 얼마나 더 올랐는지를 %p로 잰 지표입니다. 공식은 clip(50 + ((ex10+ex20)/2) × 5, 0, 100)이며, 지수 대비 +2%p면 60점입니다. 보조 3축의 하나로 전체 비중은 1.67%입니다.</p>"),
 ("rsi", "RSI (14일 상대강도지수)", "Relative Strength Index (14)", ["모멘텀", "보조축"], "<p>최근 14일 상승폭과 하락폭의 비율로 과매수·과매도를 재는 0~100 지표입니다. 70 이상은 과열, 30 이하는 과매도로 보는 것이 일반적입니다. StockTier ETF는 조정 종가 기준 RSI(14)를 그대로 0~100 모멘텀 점수(mom)로 씁니다.</p>"),
 ("atr", "ATR (14일 평균 실변동폭)", "Average True Range (14)", ["변동성"], "<p>최근 14일의 고가·저가·전일 종가를 반영한 실제 변동폭의 평균입니다. 카드에서는 종가 대비 백분율(ATR%)로 표시하며, 3% 미만 저변동성 · 3~6% 중변동성 · 6% 이상 고변동성 배지가 붙습니다. 참고 구간의 폭(±clip(2×ATR%, 2%, 12%))도 ATR에서 나옵니다.</p>"),
 ("ma200", "200일 이동평균", "200-day Moving Average", ["추세"], "<p>최근 200거래일 종가의 평균입니다. 종가가 이 선 위에 있으면 장기 추세가 살아 있다고 봅니다(피처 abv200 = 1). 추세 3지표 중 하나이며, 200일선 아래이면서 250일 위치 30~60% 구간에는 −8점 페널티가 붙습니다.</p>"),
 ("pos250", "250일 범위 위치 (pos250)", "250-day Range Position", ["추세"], "<p>최근 250거래일(약 1년) 최저~최고 범위에서 현재 종가가 차지하는 위치를 0~100으로 나타낸 값입니다. 100에 가까울수록 고점 부근, 0에 가까울수록 저점 부근입니다. 250일선(연간) 고점 돌파 흐름을 보는 지표로 추세 축의 한 피처입니다.</p>"),
 ("a50", "50일선 &gt; 200일선 (a50)", "50D MA above 200D MA", ["추세"], "<p>중기(50일) 이동평균이 장기(200일) 이동평균 위에 있으면 1, 아니면 0입니다. 추세의 방향 전환을 확인하는 대표적 신호(골든크로스 상태)로 쓰입니다.</p>"),
 ("vr5", "5/20일 거래량 비율 (vr5)", "5d/20d Volume Ratio", ["흐름"], "<p>최근 5일 평균 거래량 ÷ 최근 20일 평균 거래량입니다. 1을 넘으면 최근 거래가 평소보다 활발하다는 뜻입니다. 자산군별로 절대 수준이 달라 먼저 그날 그룹 중앙값으로 나눈 뒤 z점수를 냅니다.</p>"),
 ("tvt", "거래대금 추세 (tvt)", "Turnover Trend", ["흐름"], "<p>최근 5일 평균 거래대금(종가×거래량) ÷ 그 직전 20일 평균 거래대금입니다. 가격이 아닌 자금의 유입 강도를 보는 지표로, 1보다 크면 최근 자금이 평소보다 활발히 들어오고 있다는 뜻입니다.</p>"),
 ("dayvol", "당일 거래량 비율 (dayvol)", "Today's Volume Ratio", ["흐름"], "<p>당일 거래량 ÷ 직전 20일 평균 거래량입니다. 당일 거래가 평소의 몇 배인지 보여 주며, 돌발 재료나 수급 변화를 잡는 데 쓰입니다.</p>"),
 ("z", "z점수 (표준점수)", "z-score", ["엔진"], "<p>(값 − 평균) ÷ 표준편차로, 해당 값이 평균에서 표준편차 몇 배 떨어져 있는지를 나타냅니다. StockTier ETF는 자산군별 학습 기간(2016~2021) 평균·표준편차를 고정해 쓰며, ±2.5로 상하한을 자릅니다.</p>"),
 ("sigmoid", "시그모이드", "Sigmoid Function", ["엔진"], "<p>어떤 값을 0과 1 사이로 압축하는 S자 곡선 함수 1/(1+e^(−x))입니다. StockTier ETF는 z점수 평균을 100 × sigmoid(2.2 × z̄)로 0~100점으로 바꿉니다. z̄가 0이면 50점, 1이면 약 90점, −1이면 약 10점입니다.</p>"),
 ("trendflow", "v8 TrendFlow 95:5", "v8 TrendFlow 95:5", ["엔진"], "<p>주식 티어보드와 ETF가 함께 쓰는 점수 엔진입니다. 추세 3지표 + 거래량·대금 3지표의 z점수 평균을 시그모이드로 점수화한 뒤(95%), 보조 3축(상대강도·RSI·가치)을 5% 섞습니다. ETF용이 변형 A(95:5)입니다.</p>"),
 ("tier", "티어 (S·A·B·C)", "Tier", ["등급"], "<p>최종 점수를 자산군별 고정 경계와 비교해 매기는 네 등급입니다. 경계는 학습 기간 분포에서 정하고 다시 적합하지 않습니다. 티어는 같은 자산군 안의 상대 위치이므로 다른 자산군의 티어와 비교하면 안 됩니다.</p>"),
 ("levcap", "최대 B등급 상한", "Tier-B Leverage Cap", ["레버리지", "등급"], "<p>레버리지·인버스 ETF는 원점수가 S·A여도 표시 등급을 최대 B로 제한하는 규칙입니다. 변동성 감쇠로 장기 손실이 커지고, 60거래일 기준 하위 10% 손실이 −33~−51%에 달했기 때문입니다. 상한이 발동된 종목에는 “B상한 적용” 배지가 붙습니다.</p>"),
 ("decay", "변동성 감쇠", "Volatility Decay", ["레버리지"], "<p>레버리지 ETF가 매일 일정 배수를 재조정하면서 횡보·등락장에서 가치가 서서히 깎이는 현상입니다. 지수가 +10% 뒤 −9.09%로 제자리여도 3배 ETF는 (1.3)×(0.727)=0.945로 −5.5%가 됩니다.</p>"),
 ("lev", "레버리지·인버스 ETF", "Leveraged / Inverse ETF", ["레버리지"], "<p>지수의 일간 변동을 2~3배(레버리지) 또는 반대로(인버스) 따라가도록 설계된 ETF입니다. 단기 트레이딩 도구이며 장기 보유 시 변동성 감쇠로 손실이 커질 수 있습니다. StockTier ETF는 22종목을 별도 자산군으로 채점하고 최대 B등급 제한과 60일 정산을 적용합니다.</p>"),
 ("coveredcall", "커버드콜 ETF", "Covered-Call ETF", ["배당", "구조"], "<p>기초자산을 보유하면서 콜옵션을 매도해 옵션 프리미엄을 분배금으로 지급하는 ETF입니다. 배당률이 10%를 넘는 경우가 많지만 그만큼 상승 폭이 제한됩니다. 예: JEPQ(배당률 12.73%, 2026-12-28).</p>"),
 ("tr", "TR ETF (총수익형)", "Total Return ETF", ["배당", "구조"], "<p>배당·분배를 현금으로 지급하지 않고 내부에서 재투자하는 ETF입니다. 국내 상장 해외 지수 ETF에서 흔하며, 과세 이연 측면에서 유리할 수 있습니다. 배당률이 0%대로 보일 수 있습니다.</p>"),
 ("adjclose", "조정 종가", "Adjusted Close", ["가격", "데이터"], "<p>배당·분할을 반영해 과거 가격을 조정한 종가입니다. StockTier ETF는 추세·수익률·RSI·검증 기록 정산에 모두 조정 종가(배당 재투자 기준)를 씁니다.</p>"),
 ("rangebar", "참고 구간 (레인지 바)", "Reference Range Bar", ["가격", "표시"], "<p>현재가를 중심으로 변동성을 시각화한 보조 지표입니다. 하방 이탈·상단 저항 = 종가 ± clip(2×ATR(14)%, 2%, 12%) (지지 참고대 하단이 그보다 아래면 하방 이탈은 지지 참고대 하단 × (1 − 같은 폭)), 지지 참고대 = 20일 최저 ~ 볼린저 하단. 검증 기록 정산에는 쓰지 않는 표시용 참고선입니다.</p>"),
 ("trackrecord", "검증 기록 · 만기 정산", "Track Record / Settlement", ["검증"], "<p>매 거래일 종가에 전 종목 등급을 기록한 스냅샷을, 일반 ETF는 120거래일 뒤, 레버리지·인버스는 60거래일 뒤 조정 종가로 정산하는 공개 기록입니다. 승률 = 수익률 &gt; 0 비중, 하위 10% = 가장 나쁜 10% 관측의 평균입니다. 매일 스냅샷은 서로 겹쳐(중첩) 통계적으로 독립이 아닙니다.</p>"),
 ("spread", "스프레드 · 슬리피지", "Bid-Ask Spread / Slippage", ["거래"], "<p>스프레드는 매수·매도 호가 차이, 슬리피지는 주문 가격과 실제 체결 가격의 차이입니다. 거래량이 적거나 장 시작·마감 무렵에 커집니다. 순자산과 평균 거래대금이 큰 ETF가 유리합니다.</p>"),
 ("assetclass", "자산군 분류 (미국주식·해외주식·채권·원자재·레버리지)", "Asset Class", ["분류"], "<p>StockTier ETF는 미국시장을 미국주식·해외주식·채권형·원자재형·레버리지·인버스 5개, 한국시장을 한국주식형·채권·파킹·원자재·레버리지·인버스 4개로 나눠 각각 안에서 채점합니다. 등급은 이 자산군 내 상대 위치입니다.</p>"),
 ("universe", "유니버스 (커버리지)", "Universe", ["분류"], "<p>티어보드가 채점 대상으로 삼는 ETF 목록입니다. 9개국 535개(미국 120 · 한국 60 · 호주 50 · 캐나다 50 · 홍콩 30 · 유럽 60 · 인도 45 · 일본 60 · 대만 60) 정예 535개로, 순자산(AUM)·평균 거래대금·카테고리 균형·대표성을 기준으로 선별하며 0.5 × z(log AUM) + 0.5 × z(log 20일 거래대금) 점수로 후보를 추립니다.</p>"),
 ("excess", "초과수익 (excess return)", "Excess Return", ["보조축", "데이터"], "<p>ETF 수익률에서 같은 자산군 벤치마크 수익률을 뺀 값입니다. 10일(ex10)·20일(ex20) 초과수익 평균을 상대강도(RS)로 바꾸고, 보조 3축의 한 부분(전체 1.67%)으로 씁니다.</p>"),
]

T_EN = [
 ("etf", "ETF", "Exchange-Traded Fund", ["Basics"], "<p>A fund listed on an exchange and bought and sold like a stock. Structures range from index trackers to dividend, sector and theme funds, bond and commodity funds, and leveraged or inverse products. StockTier ETF covers 535 representative listed ETFs.</p>"),
 ("aum", "Net Assets (AUM)", "Assets Under Management", ["Size", "Liquidity"], "<p>The total net assets a fund manages. Larger funds tend to have tighter spreads, lower delisting or closure risk and steadier tracking. StockTier ETF uses AUM as its default sort and gives it 0.5 × z(log AUM) weight in universe selection.</p>"),
 ("nav", "Net Asset Value (NAV)", "Net Asset Value", ["Price"], "<p>The net value of the fund's holdings divided by shares outstanding. When the market price drifts from NAV a premium or discount appears; the creation and redemption mechanism keeps the gap in check.</p>"),
 ("premium", "Premium / Discount", "Premium / Discount", ["Price", "Trading"], "<p>How far the market price sits above (premium) or below (discount) NAV, in percent. It widens after the close, when the underlying market trades in another time zone, or when flow rushes to one side. Check broker quotes and issuer disclosures before trading.</p>"),
 ("tracking", "Tracking Difference", "Tracking Difference", ["Price", "Cost"], "<p>The gap between the underlying index return and the ETF return — the cumulative effect of fees, rebalancing costs, currency hedging and dividend taxes. Compare on a total-return basis assuming distributions are reinvested.</p>"),
 ("fee", "Expense Ratio (TER)", "Expense Ratio / Total Expense Ratio", ["Cost", "Value"], "<p>The annual percentage an issuer deducts for management, custody and index licensing. It comes out of fund assets, so no bill ever arrives. In StockTier ETF, half of the value axis (1.66% of the total) is the expense-ratio rank.</p>"),
 ("divyield", "Dividend Yield", "Dividend Yield", ["Cash flow", "Value"], "<p>Trailing 12-month distributions divided by the current price. High for bonds and dividend funds; 0–1% for growth, TR and gold ETFs. Covered-call funds can top 12%, but give up part of the upside, so read total return alongside.</p>"),
 ("benchmark", "Underlying Index / Benchmark", "Underlying Index / Benchmark", ["Basics"], "<p>The index an ETF tracks, and the reference for relative strength here: SPY for US equity, ACWI for international equity, AGG for bonds, DBC for commodities, SPY for US leverage; in Korea KODEX 200 for equity and leverage, KODEX Treasury 3Y for bonds and ACE KRX Gold for commodities.</p>"),
 ("rs", "Relative Strength (RS)", "Relative Strength", ["Aux axis"], "<p>How much more the ETF gained than its asset-class benchmark over the last 10 and 20 sessions, in percentage points. clip(50 + ((ex10+ex20)/2) × 5, 0, 100); +2%p over the index gives 60. One of the three auxiliary axes weighing 1.67%.</p>"),
 ("rsi", "RSI (14-day)", "Relative Strength Index (14)", ["Momentum", "Aux axis"], "<p>A 0–100 gauge of recent gains versus losses over 14 sessions; above 70 is usually called overbought and below 30 oversold. StockTier ETF uses the adjusted-close RSI(14) directly as the 0–100 momentum score (mom).</p>"),
 ("atr", "ATR (14-day)", "Average True Range (14)", ["Volatility"], "<p>The average true range over 14 sessions, accounting for highs, lows and the previous close. Shown on cards as ATR% of price, driving the low (&lt;3%), medium (3–6%) and high (≥6%) volatility badges. The reference range width (±clip(2×ATR%, 2%, 12%)) also comes from ATR.</p>"),
 ("ma200", "200-day Moving Average", "200-day Moving Average", ["Trend"], "<p>The average close of the last 200 sessions. A close above it signals a live long-term trend (feature abv200 = 1). One of the three trend features; below this line with a 250-day position of 30–60% incurs the −8 penalty.</p>"),
 ("pos250", "250-day Range Position (pos250)", "250-day Range Position", ["Trend"], "<p>Where the close sits within the last 250 sessions' (about one year) low–high range, 0–100. Near 100 is close to the high, near 0 close to the low. One of the trend features.</p>"),
 ("a50", "50D MA above 200D MA (a50)", "50D MA above 200D MA", ["Trend"], "<p>1 when the 50-day moving average is above the 200-day average, otherwise 0. The classic golden-cross state that confirms a change of trend direction.</p>"),
 ("vr5", "5d/20d Volume Ratio (vr5)", "5d/20d Volume Ratio", ["Flow"], "<p>5-day average volume ÷ 20-day average volume. Above 1 means trading is busier than usual. Because levels differ across asset classes, it is first divided by that day's group median before z-scoring.</p>"),
 ("tvt", "Turnover Trend (tvt)", "Turnover Trend", ["Flow"], "<p>Last 5-day average turnover (close × volume) ÷ the prior 20-day average turnover. Measures the strength of money inflow rather than price; above 1 means fresher money than usual.</p>"),
 ("dayvol", "Today's Volume Ratio (dayvol)", "Today's Volume Ratio", ["Flow"], "<p>Today's volume ÷ the prior 20-day average volume. Shows how many times normal today's trading is, catching news-driven or flow shocks.</p>"),
 ("z", "z-score", "z-score", ["Engine"], "<p>(value − mean) ÷ standard deviation: how many standard deviations a value sits from the mean. StockTier ETF freezes each asset class's training-period (2016–2021) mean and standard deviation and clips z at ±2.5.</p>"),
 ("sigmoid", "Sigmoid", "Sigmoid Function", ["Engine"], "<p>The S-shaped function 1/(1+e^(−x)) that squeezes any value between 0 and 1. StockTier ETF maps the mean z-score to 0–100 via 100 × sigmoid(2.2 × z̄): 50 at z̄ = 0, about 90 at 1, about 10 at −1.</p>"),
 ("trendflow", "v8 TrendFlow 95:5", "v8 TrendFlow 95:5", ["Engine"], "<p>The scoring engine shared by the stock board and ETFs: the mean z-score of three trend and three volume/turnover features mapped through a sigmoid (95%), plus 5% of three auxiliary axes (relative strength, RSI, value). The ETF version is variant A (95:5).</p>"),
 ("tier", "Tier (S·A·B·C)", "Tier", ["Grade"], "<p>The four grades a final score earns against its asset class's frozen thresholds. Thresholds come from the training distribution and are never re-fitted. A tier is a relative position inside its asset class — never compare tiers across asset classes.</p>"),
 ("levcap", "Tier-B Leverage Cap", "Tier-B Leverage Cap", ["Leverage", "Grade"], "<p>The rule that caps leveraged and inverse ETFs at tier B even when the raw score is S or A — because of volatility decay and bottom-10% losses of −33% to −51% over 60 days. Capped funds carry the “B cap applied” badge.</p>"),
 ("decay", "Volatility Decay", "Volatility Decay", ["Leverage"], "<p>The erosion of a leveraged fund's value in choppy or sideways markets as it rebalances daily exposure. With the index +10% then −9.09% (back to flat), a 3x fund goes (1.3)×(0.727)=0.945, or −5.5%.</p>"),
 ("lev", "Leveraged / Inverse ETF", "Leveraged / Inverse ETF", ["Leverage"], "<p>Funds built to follow 2–3 times (leverage) or the opposite (inverse) of an index's daily move. Short-term trading tools; long holds can lose heavily through volatility decay. StockTier ETF grades 22 such funds in separate asset classes with the B cap and 60-day settlement.</p>"),
 ("coveredcall", "Covered-Call ETF", "Covered-Call ETF", ["Dividend", "Structure"], "<p>An ETF that holds the underlying and sells call options, passing option premium on as distributions. Yields often exceed 10%, but upside is capped accordingly. Example: JEPQ (yield 12.73%, 2026-12-28).</p>"),
 ("tr", "TR ETF (Total Return)", "Total Return ETF", ["Dividend", "Structure"], "<p>An ETF that reinvests distributions internally instead of paying cash, common for Korean-listed overseas index funds and potentially favourable for tax deferral. Its displayed dividend yield can look like 0%.</p>"),
 ("adjclose", "Adjusted Close", "Adjusted Close", ["Price", "Data"], "<p>A close adjusted for dividends and splits. StockTier ETF uses dividend-reinvested adjusted closes for trend, returns, RSI and track-record settlement.</p>"),
 ("rangebar", "Reference Range Bar", "Reference Range Bar", ["Price", "Display"], "<p>A visual volatility guide around the current price: downside reference/resistance = close ± clip(2×ATR(14)%, 2%, 12%) (if the support-zone low is below the downside reference line, the downside reference = support-zone low × (1 − same band)), support zone = 20-day low to lower Bollinger band. Display only — not used to settle the track record.</p>"),
 ("trackrecord", "Track Record · Settlement", "Track Record / Settlement", ["Validation"], "<p>The public record of daily tier snapshots settled as a simple hold: 120 trading days for standard ETFs, 60 for leveraged/inverse, at the adjusted close. Win rate = share of positive returns; bottom 10% = average of the weakest 10% of observations. Daily snapshots overlap and are not independent.</p>"),
 ("spread", "Spread · Slippage", "Bid-Ask Spread / Slippage", ["Trading"], "<p>Spread is the gap between bid and ask; slippage is the gap between order price and fill price. Both widen when volume is thin or near the open and close. Larger AUM and turnover funds are better off.</p>"),
 ("assetclass", "Asset Class (US equity · international · bonds · commodities · leverage)", "Asset Class", ["Classification"], "<p>StockTier ETF grades five US classes (US equity, international equity, bonds, commodities, leveraged/inverse) and four Korean classes (Korea equity, bonds &amp; cash, commodities, leveraged/inverse) separately. A tier is the relative position within that class.</p>"),
 ("universe", "Universe", "Universe", ["Classification"], "<p>The list of ETFs the board grades: an elite 535 (535 ETFs across nine markets (120 US, 60 Korean, 50 Australian, 50 Canadian, 30 Hong Kong, 60 European, 45 Indian, 60 Japanese, 60 Taiwanese)) selected for AUM, average turnover, category balance and recognisability, scored as 0.5 × z(log AUM) + 0.5 × z(log 20-day turnover).</p>"),
 ("excess", "Excess Return", "Excess Return", ["Aux axis", "Data"], "<p>ETF return minus its asset-class benchmark return. The average of 10-day (ex10) and 20-day (ex20) excess returns becomes relative strength (RS), part of the three auxiliary axes (1.67% of the total).</p>"),
]

T_JA = [
 ("etf", "ETF（上場投資信託）", "Exchange-Traded Fund", ["基礎"], "<p>取引所に上場し株式のように売買される投資信託です。指数連動型、配当・セクター・テーマ型、債券・コモディティ型、レバレッジ・インバース型まで構造は多様です。StockTier ETF は代表535本を扱います。</p>"),
 ("aum", "純資産（AUM）", "Assets Under Management", ["規模", "流動性"], "<p>ファンドが運用する純資産の総額。大きいほど売買スプレッドが狭く、上場廃止・清算リスクが低く、追跡誤差も安定します。StockTier ETF は純資産を既定の並び替えに使い、ユニバース選定でも 0.5 × z(log AUM) の重みを与えます。</p>"),
 ("nav", "純資産価値（NAV）", "Net Asset Value", ["価格"], "<p>保有資産の純価値を口数で割った値。市場価格と NAV が離れると乖離率が生じ、設定・解約の仕組みが差を縮めます。</p>"),
 ("premium", "乖離率（プレミアム・ディスカウント）", "Premium / Discount", ["価格", "取引"], "<p>市場価格が NAV より高い（プレミアム）か低い（ディスカウント）かを％で表した値。大引け後や原資産の取引時間帯が異なるとき、資金が片側に偏るときに広がります。取引前に証券会社の気配と開示を確認してください。</p>"),
 ("tracking", "追跡誤差・追跡差", "Tracking Difference", ["価格", "コスト"], "<p>指数リターンと ETF リターンの差。信託報酬、リバランス費用、為替ヘッジ費用、分配課税などの累積で、長期保有の実負担を示します。分配金再投資のトータルリターンで比較します。</p>"),
 ("fee", "信託報酬（TER）", "Expense Ratio / Total Expense Ratio", ["コスト", "バリュー"], "<p>運用会社が毎年差し引く管理・保管・指数使用料の割合。ファンド資産から控除されるため請求書として見えません。StockTier ETF ではバリュー軸（全体1.66%）の半分を信託報酬順位で採点します。</p>"),
 ("divyield", "配当利回り", "Dividend Yield", ["キャッシュフロー", "バリュー"], "<p>直近12か月の分配金 ÷ 現在価格。債券型・配当型は高く、成長・TR・金現物は0〜1%台。カバードコールは12%超もありますが上昇余地の一部を手放すため総リターンと併せて見ます。</p>"),
 ("benchmark", "指数・ベンチマーク", "Underlying Index / Benchmark", ["基礎"], "<p>ETF が追う指数であり、相対強度の基準です。米国株 SPY・海外株 ACWI・債券 AGG・コモディティ DBC・米国レバレッジ SPY、韓国株・レバレッジ KODEX 200・債券 KODEX 国庫債3年・コモディティ ACE KRX金現物。</p>"),
 ("rs", "相対強度（RS）", "Relative Strength", ["補助軸"], "<p>ETF のリターンが同じ資産クラスのベンチマークより直近10日・20日でどれだけ上回ったか（%p）。clip(50 + ((ex10+ex20)/2) × 5, 0, 100)、指数比 +2%p で60点。補助3軸の一つで全体の1.67%。</p>"),
 ("rsi", "RSI（14日）", "Relative Strength Index (14)", ["モメンタム", "補助軸"], "<p>直近14日の上昇幅と下落幅の比率で過熱・売られ過ぎを見る0〜100の指標。70以上は過熱、30以下は売られ過ぎが目安。調整終値の RSI(14) をそのまま 0〜100 のモメンタム点（mom）にします。</p>"),
 ("atr", "ATR（14日平均真の値幅）", "Average True Range (14)", ["ボラティリティ"], "<p>直近14日の高値・安値・前日終値を反映した変動幅の平均。カードでは対価格比（ATR%）で示し、3%未満は低、3〜6%は中、6%以上は高ボラティリティのバッジ。参考レンジ幅も ATR から算出します。</p>"),
 ("ma200", "200日移動平均", "200-day Moving Average", ["トレンド"], "<p>直近200取引日の終値平均。終値がこの線の上なら長期トレンドが生きていると見ます（abv200 = 1）。トレンド3指標の一つで、線の下かつ250日位置30〜60%では −8点ペナルティです。</p>"),
 ("pos250", "250日レンジ位置（pos250）", "250-day Range Position", ["トレンド"], "<p>直近250取引日（約1年）の安値〜高値レンジで終値が占める位置（0〜100）。100に近いほど高値圏、0に近いほど安値圏です。</p>"),
 ("a50", "50日線 &gt; 200日線（a50）", "50D MA above 200D MA", ["トレンド"], "<p>50日線が200日線の上なら1、そうでなければ0。トレンド転換を示すゴールデンクロス状態の確認に使います。</p>"),
 ("vr5", "5/20日出来高比（vr5）", "5d/20d Volume Ratio", ["フロー"], "<p>直近5日平均出来高 ÷ 20日平均出来高。1超は平常より活発という意味です。資産クラスごとに水準が違うため、その日のグループ中央値で割ってから z 化します。</p>"),
 ("tvt", "売買代金トレンド（tvt）", "Turnover Trend", ["フロー"], "<p>直近5日平均売買代金（終値×出来高）÷ その前20日平均。価格ではなく資金流入の強さを見る指標で、1超なら普段より資金が入っています。</p>"),
 ("dayvol", "当日出来高比（dayvol）", "Today's Volume Ratio", ["フロー"], "<p>当日出来高 ÷ 直前20日平均出来高。当日の取引が平常の何倍かを示し、突発材料や需給の変化を捉えます。</p>"),
 ("z", "zスコア", "z-score", ["エンジン"], "<p>(値 − 平均) ÷ 標準偏差。平均から標準偏差何個分離れているかを表します。StockTier ETF は資産クラス別の学習期間（2016〜2021）平均・標準偏差を固定し、±2.5 で上下限を切ります。</p>"),
 ("sigmoid", "シグモイド", "Sigmoid Function", ["エンジン"], "<p>値を0〜1に圧縮する S 字関数 1/(1+e^(−x))。z 平均を 100 × sigmoid(2.2 × z̄) で 0〜100 に変えます。z̄ = 0 で50、1 で約90、−1 で約10。</p>"),
 ("trendflow", "v8 TrendFlow 95:5", "v8 TrendFlow 95:5", ["エンジン"], "<p>株式ティアボードと ETF が共通で使うエンジン。トレンド3指標＋出来高・代金3指標の z 平均をシグモイドで点にし（95%）、補助3軸（相対強度・RSI・バリュー）を5%混ぜます。ETF 版が変形Aです。</p>"),
 ("tier", "ティア（S・A・B・C）", "Tier", ["グレード"], "<p>最終スコアを資産クラス別の固定境界と比べて付ける4段階。境界は学習分布から定め再適合しません。ティアは同じ資産クラス内の相対位置であり、クラスをまたいだ比較はできません。</p>"),
 ("levcap", "上限B評価", "Tier-B Leverage Cap", ["レバレッジ", "グレード"], "<p>レバレッジ・インバース ETF は元スコアが S・A でも表示ティアを最大 B に制限する規則。変動性減価と60日基準の下位10%損失 −33〜−51% のためです。発動時は「B上限適用」バッジが付きます。</p>"),
 ("decay", "変動性減価", "Volatility Decay", ["レバレッジ"], "<p>毎日の倍率を再調整するレバレッジ ETF が横ばい・乱高下市場で価値を少しずつ削られる現象。指数が +10% 後 −9.09% で元に戻っても、3倍 ETF は (1.3)×(0.727)=0.945 で −5.5% になります。</p>"),
 ("lev", "レバレッジ・インバース ETF", "Leveraged / Inverse ETF", ["レバレッジ"], "<p>指数の日次変動を2〜3倍（レバレッジ）または逆方向（インバース）で追うETF。短期トレーディングの道具で、長期保有では減価により損失が拡大し得ます。StockTier ETF は22本を別クラスで採点し上限Bと60日精算を適用します。</p>"),
 ("coveredcall", "カバードコール ETF", "Covered-Call ETF", ["配当", "構造"], "<p>原資産を保有しつつコールを売り、プレミアムを分配する ETF。利回りが10%超のことも多いが上昇余地は制限されます。例：JEPQ（配当利回り 12.73%、2026-12-28）。</p>"),
 ("tr", "TR ETF（トータルリターン型）", "Total Return ETF", ["配当", "構造"], "<p>分配を現金で払わず内部で再投資する ETF。国内上場の海外指数 ETF で多く、課税繰延の面で有利な場合があります。配当利回りは0%台に見えます。</p>"),
 ("adjclose", "調整終値", "Adjusted Close", ["価格", "データ"], "<p>配当・分割を反映して過去価格を調整した終値。StockTier ETF はトレンド・リターン・RSI・実績精算にすべて配当再投資の調整終値を使います。</p>"),
 ("rangebar", "参考レンジ（レンジバー）", "Reference Range Bar", ["価格", "表示"], "<p>現在値を中心に変動性を可視化した補助指標。下値参考・上値抵抗 = 終値 ± clip(2×ATR(14)%, 2%, 12%)（サポート参考帯の下限がその線より下にある場合、下値参考 = サポート参考帯の下限 × (1 − 同じ幅)）、サポート参考帯 = 20日安値〜ボリンジャー下限。実績精算には使わない表示用の参考線です。</p>"),
 ("trackrecord", "実績・満了精算", "Track Record / Settlement", ["検証"], "<p>毎取引日の終値で全銘柄のティアを記録し、一般 ETF は120取引日後、レバレッジ・インバースは60取引日後の調整終値で精算する公開記録。勝率 = リターン &gt; 0 の割合、下位10% = 最悪10%の平均。毎日のスナップショットは重複し統計的に独立ではありません。</p>"),
 ("spread", "スプレッド・スリッページ", "Bid-Ask Spread / Slippage", ["取引"], "<p>スプレッドは買値・売値の差、スリッページは注文価格と約定価格の差。出来高が薄いときや寄り付き・大引けに広がります。純資産と平均売買代金が大きい ETF が有利です。</p>"),
 ("assetclass", "資産クラス（米国株・海外株・債券・コモディティ・レバレッジ）", "Asset Class", ["分類"], "<p>StockTier ETF は米国を米国株・海外株・債券・コモディティ・レバレッジ・インバースの5つ、韓国を韓国株・債券・待機・コモディティ・レバレッジ・インバースの4つに分けて採点します。ティアはそのクラス内の相対位置です。</p>"),
 ("universe", "ユニバース（カバレッジ）", "Universe", ["分類"], "<p>ティアボードが採点する ETF の一覧です。9か国535本（米国120・韓国60・豪州50・カナダ50・香港30・欧州60・インド45・日本60・台湾60）の精鋭535本で、純資産・平均売買代金・カテゴリ均衡・代表性で選定し、0.5 × z(log AUM) + 0.5 × z(log 20日売買代金) で候補を絞ります。</p>"),
 ("excess", "超過リターン（excess return）", "Excess Return", ["補助軸", "データ"], "<p>ETF リターンから同じ資産クラスのベンチマークリターンを引いた値。10日・20日の平均を相対強度（RS）に変え、補助3軸の一部（全体の1.67%）として使います。</p>"),
]

T_ZH = [
 ("etf", "ETF（交易型开放式指数基金）", "Exchange-Traded Fund", ["基础"], "<p>在交易所上市、像股票一样买卖的基金。结构包括指数型、股息·行业·主题型、债券·商品型以及杠杆·反向型。StockTier ETF 覆盖 535 只代表性 ETF。</p>"),
 ("aum", "净资产（AUM）", "Assets Under Management", ["规模", "流动性"], "<p>基金实际管理的净资产总额。规模越大，买卖价差越窄、退市清算风险越低、跟踪误差越稳定。StockTier ETF 以净资产为默认排序，并在标的池筛选中赋予 0.5 × z(log AUM) 权重。</p>"),
 ("nav", "单位净值（NAV）", "Net Asset Value", ["价格"], "<p>基金持有资产的净值除以份额。市价与 NAV 偏离就产生折溢价，申购赎回机制使二者收敛。</p>"),
 ("premium", "折溢价（溢价·折价）", "Premium / Discount", ["价格", "交易"], "<p>市价高于 NAV（溢价）或低于 NAV（折价）的百分比。收盘后、基础市场交易时段不同或资金集中时扩大。交易前请查看券商报价与发行方公告。</p>"),
 ("tracking", "跟踪误差 · 跟踪差异", "Tracking Difference", ["价格", "成本"], "<p>标的指数收益与 ETF 收益之差，是费率、调仓交易成本、汇率对冲成本、股息税等的累积，反映长期持有的真实负担。应按股息再投资的总收益口径比较。</p>"),
 ("fee", "费率（总报酬 TER）", "Expense Ratio / Total Expense Ratio", ["成本", "估值"], "<p>发行方每年为管理、托管、指数许可扣除的比例。从基金资产中扣除，不会单独账单。StockTier ETF 以费率排名构成估值轴（占总 1.66%）的一半。</p>"),
 ("divyield", "股息率（分配率）", "Dividend Yield", ["现金流", "估值"], "<p>近 12 个月分配除以现价。债券型·股息型较高，成长·TR·黄金现货多为 0~1%。备兑看涨可超 12%，但代价是放弃部分上涨空间，需与总收益同看。</p>"),
 ("benchmark", "标的指数 · 基准", "Underlying Index / Benchmark", ["基础"], "<p>ETF 跟踪的指数，也是相对强度的基准：美股 SPY、海外股 ACWI、债券 AGG、商品 DBC、美国杠杆 SPY；韩国股票·杠杆 KODEX 200、债券 KODEX 国库券3年、商品 ACE KRX 金现货。</p>"),
 ("rs", "相对强度（RS）", "Relative Strength", ["辅助轴"], "<p>ETF 近 10 日、20 日收益相对同类基准的超额（%p）。clip(50 + ((ex10+ex20)/2) × 5, 0, 100)，超额 +2%p 得 60 分。辅助三轴之一，占总 1.67%。</p>"),
 ("rsi", "RSI（14 日）", "Relative Strength Index (14)", ["动量", "辅助轴"], "<p>以近 14 日涨跌幅比例衡量超买超卖的 0~100 指标，70 以上常被视为超买、30 以下超卖。StockTier ETF 直接以调整收盘价 RSI(14) 作为 0~100 的动量分（mom）。</p>"),
 ("atr", "ATR（14 日平均真实波幅）", "Average True Range (14)", ["波动率"], "<p>计入最高价、最低价与前收盘的近 14 日真实波幅均值。卡片以对价格百分比（ATR%）显示，3% 以下低波动、3~6% 中等、6% 以上高波动。参考区间宽度（±clip(2×ATR%, 2%, 12%)）也来自 ATR。</p>"),
 ("ma200", "200 日均线", "200-day Moving Average", ["趋势"], "<p>近 200 个交易日收盘均价。收盘在其上方表示长期趋势尚在（abv200 = 1）。趋势三指标之一；处于该线下方且 250 日位置 30~60% 时扣 −8 分。</p>"),
 ("pos250", "250 日区间位置（pos250）", "250-day Range Position", ["趋势"], "<p>收盘价在近 250 个交易日（约一年）高低区间中的位置，0~100。接近 100 位于高位，接近 0 位于低位。趋势轴特征之一。</p>"),
 ("a50", "50 日线 &gt; 200 日线（a50）", "50D MA above 200D MA", ["趋势"], "<p>50 日均线位于 200 日均线上方为 1，否则 0。确认趋势方向转变的经典金叉状态。</p>"),
 ("vr5", "5/20 日成交量比（vr5）", "5d/20d Volume Ratio", ["量能"], "<p>近 5 日平均成交量 ÷ 20 日平均成交量。大于 1 表示近期交易更活跃。各类别绝对水平不同，先除以当日组内中位数再计算 z 分。</p>"),
 ("tvt", "成交额趋势（tvt）", "Turnover Trend", ["量能"], "<p>近 5 日平均成交额（收盘价×成交量）÷ 此前 20 日平均。衡量资金流入强度而非价格，大于 1 表示近期资金更活跃。</p>"),
 ("dayvol", "当日成交量比（dayvol）", "Today's Volume Ratio", ["量能"], "<p>当日成交量 ÷ 前 20 日平均成交量。显示当日交易是平时的几倍，用于捕捉突发消息或资金变化。</p>"),
 ("z", "z 分（标准分）", "z-score", ["引擎"], "<p>（数值 − 平均）÷ 标准差，表示偏离平均几个标准差。StockTier ETF 冻结各资产类别训练期（2016~2021）的平均与标准差，并将 z 截断于 ±2.5。</p>"),
 ("sigmoid", "sigmoid 函数", "Sigmoid Function", ["引擎"], "<p>把任意值压缩到 0~1 的 S 形函数 1/(1+e^(−x))。StockTier ETF 用 100 × sigmoid(2.2 × z̄) 将 z 均值映射为 0~100：z̄=0 为 50，1 约 90，−1 约 10。</p>"),
 ("trendflow", "v8 TrendFlow 95:5", "v8 TrendFlow 95:5", ["引擎"], "<p>股票看板与 ETF 共用的评分引擎：趋势三指标与量能三指标的 z 均值经 sigmoid 映射（95%），再混入 5% 的辅助三轴（相对强度、RSI、估值）。ETF 版本为变体A。</p>"),
 ("tier", "分级（S·A·B·C）", "Tier", ["分级"], "<p>将最终分数与按资产类别冻结的门槛比较得出的四档。门槛取自训练分布且不再拟合。分级只是同一资产类别内的相对位置，不可跨类别比较。</p>"),
 ("levcap", "最高 B 级上限", "Tier-B Leverage Cap", ["杠杆", "分级"], "<p>杠杆·反向 ETF 即使原始分数为 S·A，显示分级也最高为 B 的规则——因为波动损耗与 60 个交易日口径后 10% 平均亏损 −33%~−51%。触发时显示“应用B上限”标签。</p>"),
 ("decay", "波动损耗", "Volatility Decay", ["杠杆"], "<p>杠杆 ETF 每日再平衡倍数，在震荡或横盘市场中价值被逐渐侵蚀的现象。指数 +10% 后 −9.09% 回到原点时，3 倍 ETF 为 (1.3)×(0.727)=0.945，即 −5.5%。</p>"),
 ("lev", "杠杆·反向 ETF", "Leveraged / Inverse ETF", ["杠杆"], "<p>按 2~3 倍（杠杆）或反向（反向）追踪指数日波动的基金。属短线工具，长期持有可能因波动损耗扩大损失。StockTier ETF 将 22 只列为独立类别，应用 B 级上限与 60 日结算。</p>"),
 ("coveredcall", "备兑看涨 ETF", "Covered-Call ETF", ["股息", "结构"], "<p>持有标的并卖出看涨期权，以权利金作为分配。股息率常超 10%，但上涨空间相应受限。例：JEPQ（股息率 12.73%，2026-12-28）。</p>"),
 ("tr", "TR ETF（总收益型）", "Total Return ETF", ["股息", "结构"], "<p>不派现而在基金内部再投资分配的 ETF，常见于韩国上市的海外指数基金，在税收递延上可能有利。其股息率可能显示为 0% 左右。</p>"),
 ("adjclose", "调整收盘价", "Adjusted Close", ["价格", "数据"], "<p>对股息与拆股调整后的收盘价。StockTier ETF 的趋势、收益、RSI 与战绩结算均采用股息再投资口径的调整收盘价。</p>"),
 ("rangebar", "参考区间（区间条）", "Reference Range Bar", ["价格", "展示"], "<p>以现价为中心可视化波动的辅助指标：下行参考·上方阻力 = 收盘价 ± clip(2×ATR(14)%, 2%, 12%)（若支撑参考区下沿低于下行参考线，下行参考 = 支撑参考区下沿 × (1 − 相同幅度)），支撑参考区 = 20 日最低至布林带下轨。仅作展示参考，不用于战绩结算。</p>"),
 ("trackrecord", "战绩 · 到期结算", "Track Record / Settlement", ["验证"], "<p>每个交易日收盘记录全部 ETF 分级快照，普通 ETF 120 个交易日后、杠杆·反向 60 个交易日后以调整收盘价结算的公开记录。胜率 = 收益 &gt; 0 的占比，后 10% = 最差 10% 观测均值。每日快照相互重叠，统计上不独立。</p>"),
 ("spread", "价差 · 滑点", "Bid-Ask Spread / Slippage", ["交易"], "<p>价差是买卖报价之差，滑点是委托价与成交价之差。成交稀薄或开盘收盘前后扩大。净资产与日均成交额大的 ETF 更有利。</p>"),
 ("assetclass", "资产类别（美国股票·海外股票·债券·商品·杠杆）", "Asset Class", ["分类"], "<p>StockTier ETF 将美国市场分为美国股票、海外股票、债券、商品、杠杆·反向五类，韩国市场分为韩国股票、债券·现金、商品、杠杆·反向四类分别打分。分级即该类内部的相对位置。</p>"),
 ("universe", "标的池（覆盖范围）", "Universe", ["分类"], "<p>看板打分的 ETF 清单：九国 535 只（美国 120、韩国 60、澳大利亚 50、加拿大 50、香港 30、欧洲 60、印度 45、日本 60、台湾 60），按净资产·日均成交额·类别均衡与代表性选出，以 0.5 × z(log AUM) + 0.5 × z(log 20 日成交额) 评分筛选。</p>"),
 ("excess", "超额收益（excess return）", "Excess Return", ["辅助轴", "数据"], "<p>ETF 收益减去同类基准收益。10 日与 20 日超额收益的平均转为相对强度（RS），作为辅助三轴的一部分（占总 1.67%）。</p>"),
]

T_ID = [
 ("etf", "ETF (Exchange-Traded Fund)", "Exchange-Traded Fund", ["Dasar"], "<p>Dana yang tercatat di bursa dan diperdagangkan seperti saham. Strukturnya beragam: pelacak indeks, dana dividen, sektor dan tema, obligasi dan komoditas, hingga leverage dan inverse. StockTier ETF mencakup 535 ETF representatif.</p>"),
 ("aum", "Aset bersih (AUM)", "Assets Under Management", ["Ukuran", "Likuiditas"], "<p>Total aset bersih yang dikelola dana. Semakin besar, spread biasanya lebih sempit, risiko delisting/penutupan lebih rendah, dan pelacakan lebih stabil. StockTier ETF memakai AUM sebagai urutan default dan bobot 0,5 × z(log AUM) dalam seleksi universe.</p>"),
 ("nav", "Nilai aset bersih (NAV)", "Net Asset Value", ["Harga"], "<p>Nilai bersih aset dana dibagi jumlah unit. Saat harga pasar menjauh dari NAV muncul premium atau diskon; mekanisme creation/redemption menariknya kembali.</p>"),
 ("premium", "Premium / diskon", "Premium / Discount", ["Harga", "Transaksi"], "<p>Seberapa jauh harga pasar di atas (premium) atau di bawah (diskon) NAV dalam persen. Melebar setelah penutupan, saat pasar dasar beda zona waktu, atau arus membanjir ke satu sisi. Cek kuotasi broker dan keterbukaan penerbit sebelum bertransaksi.</p>"),
 ("tracking", "Tracking difference", "Tracking Difference", ["Harga", "Biaya"], "<p>Selisih return indeks dasar dan return ETF — akumulasi biaya, biaya rebalancing, biaya lindung nilai kurs, dan pajak dividen. Bandingkan dengan basis total return (dividen diinvestasikan ulang).</p>"),
 ("fee", "Rasio biaya (TER)", "Expense Ratio / Total Expense Ratio", ["Biaya", "Valuasi"], "<p>Persentase tahunan yang dipotong penerbit untuk pengelolaan, kustodian, lisensi indeks. Diambil dari aset dana sehingga tak pernah muncul sebagai tagihan. Di StockTier ETF, separuh sumbu valuasi (1,66% total) adalah peringkat rasio biaya.</p>"),
 ("divyield", "Imbal hasil dividen", "Dividend Yield", ["Arus kas", "Valuasi"], "<p>Distribusi 12 bulan terakhir dibagi harga saat ini. Tinggi untuk obligasi dan dana dividen; 0–1% untuk pertumbuhan, TR, dan emas. Covered-call bisa di atas 12% tetapi melepas sebagian potensi kenaikan, jadi baca bersama total return.</p>"),
 ("benchmark", "Indeks dasar / benchmark", "Underlying Index / Benchmark", ["Dasar"], "<p>Indeks yang dilacak ETF sekaligus acuan kekuatan relatif: SPY untuk saham AS, ACWI internasional, AGG obligasi, DBC komoditas, SPY leverage AS; di Korea KODEX 200 untuk saham &amp; leverage, KODEX Treasury 3Y obligasi, ACE KRX Gold komoditas.</p>"),
 ("rs", "Kekuatan relatif (RS)", "Relative Strength", ["Sumbu tambahan"], "<p>Seberapa lebih besar kenaikan ETF dibanding benchmark kelasnya dalam 10 dan 20 sesi terakhir (poin persen). clip(50 + ((ex10+ex20)/2) × 5, 0, 100); +2%p memberi 60. Salah satu dari tiga sumbu tambahan berbobot 1,67%.</p>"),
 ("rsi", "RSI (14 hari)", "Relative Strength Index (14)", ["Momentum", "Sumbu tambahan"], "<p>Indikator 0–100 atas perbandingan kenaikan dan penurunan 14 sesi; di atas 70 biasanya overbought, di bawah 30 oversold. StockTier ETF memakai RSI(14) penutupan disesuaikan langsung sebagai skor momentum (mom).</p>"),
 ("atr", "ATR (14 hari)", "Average True Range (14)", ["Volatilitas"], "<p>Rata-rata true range 14 sesi dengan high, low, dan penutupan sebelumnya. Ditampilkan sebagai ATR% harga dan menentukan lencana volatilitas rendah (&lt;3%), sedang (3–6%), tinggi (≥6%). Lebar rentang referensi juga dari ATR.</p>"),
 ("ma200", "MA 200 hari", "200-day Moving Average", ["Tren"], "<p>Rata-rata penutupan 200 sesi terakhir. Penutupan di atasnya menandakan tren jangka panjang hidup (fitur abv200 = 1). Salah satu dari tiga fitur tren; di bawah garis ini dengan posisi 250 hari 30–60% dikenai penalti −8.</p>"),
 ("pos250", "Posisi rentang 250 hari (pos250)", "250-day Range Position", ["Tren"], "<p>Posisi penutupan di rentang rendah–tinggi 250 sesi (sekitar satu tahun), 0–100. Mendekati 100 di dekat puncak, mendekati 0 di dekat dasar.</p>"),
 ("a50", "MA 50 &gt; MA 200 (a50)", "50D MA above 200D MA", ["Tren"], "<p>Bernilai 1 bila MA 50 hari di atas MA 200 hari, selain itu 0. Kondisi golden cross klasik yang mengonfirmasi perubahan arah tren.</p>"),
 ("vr5", "Rasio volume 5/20 hari (vr5)", "5d/20d Volume Ratio", ["Arus"], "<p>Volume rata-rata 5 hari ÷ volume rata-rata 20 hari. Di atas 1 berarti perdagangan lebih ramai dari biasa. Karena level berbeda antar kelas aset, dibagi dulu dengan median grup hari itu sebelum di-z-kan.</p>"),
 ("tvt", "Tren nilai transaksi (tvt)", "Turnover Trend", ["Arus"], "<p>Nilai transaksi rata-rata 5 hari (penutupan × volume) ÷ rata-rata 20 hari sebelumnya. Mengukur kekuatan arus uang, bukan harga; di atas 1 berarti uang lebih segar dari biasa.</p>"),
 ("dayvol", "Rasio volume hari ini (dayvol)", "Today's Volume Ratio", ["Arus"], "<p>Volume hari ini ÷ rata-rata volume 20 hari sebelumnya. Menunjukkan berapa kali lipat perdagangan normal hari ini, menangkap berita atau guncangan arus.</p>"),
 ("z", "z-score", "z-score", ["Mesin"], "<p>(nilai − rata-rata) ÷ simpangan baku: seberapa banyak simpangan baku suatu nilai dari rata-rata. StockTier ETF membekukan rata-rata dan simpangan baku periode latih (2016–2021) tiap kelas aset dan memotong z di ±2,5.</p>"),
 ("sigmoid", "Sigmoid", "Sigmoid Function", ["Mesin"], "<p>Fungsi berbentuk S 1/(1+e^(−x)) yang memampatkan nilai apa pun ke antara 0 dan 1. Rata-rata z dipetakan ke 0–100 lewat 100 × sigmoid(2,2 × z̄): 50 di z̄=0, sekitar 90 di 1, sekitar 10 di −1.</p>"),
 ("trendflow", "v8 TrendFlow 95:5", "v8 TrendFlow 95:5", ["Mesin"], "<p>Mesin skor bersama papan saham dan ETF: rata-rata z tiga fitur tren dan tiga fitur volume/nilai dipetakan sigmoid (95%), ditambah 5% tiga sumbu tambahan (kekuatan relatif, RSI, valuasi). Versi ETF adalah varian A.</p>"),
 ("tier", "Tier (S·A·B·C)", "Tier", ["Grade"], "<p>Empat tingkat yang diperoleh skor akhir terhadap ambang beku kelas asetnya. Ambang dari distribusi latih dan tak pernah difit ulang. Tier adalah posisi relatif di dalam kelas asetnya — jangan dibandingkan lintas kelas.</p>"),
 ("levcap", "Batas tier B", "Tier-B Leverage Cap", ["Leverage", "Grade"], "<p>Aturan yang membatasi ETF leverage dan inverse di tier B meski skor mentah S atau A — karena peluruhan volatilitas dan kerugian 10% terbawah −33% hingga −51% dalam 60 hari. Dana yang terkena batas membawa lencana “Batas B”.</p>"),
 ("decay", "Peluruhan volatilitas", "Volatility Decay", ["Leverage"], "<p>Pengikisan nilai dana leverage saat pasar berombak atau sideways karena rebalancing harian. Saat indeks +10% lalu −9,09% (kembali datar), dana 3x menjadi (1,3)×(0,727)=0,945 atau −5,5%.</p>"),
 ("lev", "ETF leverage / inverse", "Leveraged / Inverse ETF", ["Leverage"], "<p>Dana yang mengikuti 2–3 kali (leverage) atau berlawanan (inverse) gerak harian indeks. Alat trading jangka pendek; holding lama bisa rugi besar karena peluruhan volatilitas. StockTier ETF menilai 22 dana di kelas terpisah dengan batas B dan penyelesaian 60 hari.</p>"),
 ("coveredcall", "ETF covered-call", "Covered-Call ETF", ["Dividen", "Struktur"], "<p>ETF yang memegang aset dasar dan menjual call option, meneruskan premi sebagai distribusi. Imbal hasil sering di atas 10% tetapi potensi naik dibatasi. Contoh: JEPQ (imbal hasil 12,73%, 2026-12-28).</p>"),
 ("tr", "ETF TR (Total Return)", "Total Return ETF", ["Dividen", "Struktur"], "<p>ETF yang menginvestasikan ulang distribusi di dalam dana alih-alih membayar tunai, umum pada dana indeks luar negeri yang tercatat di Korea dan bisa menguntungkan untuk penundaan pajak. Imbal hasil dividen tampak 0%.</p>"),
 ("adjclose", "Penutupan disesuaikan", "Adjusted Close", ["Harga", "Data"], "<p>Harga penutupan yang disesuaikan untuk dividen dan split. StockTier ETF memakai penutupan disesuaikan (dividen diinvestasikan ulang) untuk tren, return, RSI, dan penyelesaian rekam jejak.</p>"),
 ("rangebar", "Bilah rentang referensi", "Reference Range Bar", ["Harga", "Tampilan"], "<p>Panduan volatilitas visual di sekitar harga: referensi bawah/resistance = penutupan ± clip(2×ATR(14)%, 2%, 12%) (jika batas bawah zona support berada di bawah garis referensi bawah, referensi bawah = batas bawah zona support × (1 − rentang yang sama)), zona support = terendah 20 hari hingga lower Bollinger band. Hanya tampilan — tidak dipakai menyelesaikan rekam jejak.</p>"),
 ("trackrecord", "Rekam jejak · penyelesaian", "Track Record / Settlement", ["Validasi"], "<p>Catatan publik snapshot tier harian yang diselesaikan sebagai hold sederhana: 120 hari bursa untuk ETF biasa, 60 untuk leverage/inverse, pada penutupan disesuaikan. Win rate = porsi return positif; 10% terbawah = rata-rata 10% observasi terlemah. Snapshot harian tumpang tindih dan tidak independen.</p>"),
 ("spread", "Spread · slippage", "Bid-Ask Spread / Slippage", ["Transaksi"], "<p>Spread adalah selisih bid–ask; slippage selisih harga order dan harga eksekusi. Keduanya melebar saat volume tipis atau dekat pembukaan/penutupan. Dana dengan AUM dan nilai transaksi besar lebih diuntungkan.</p>"),
 ("assetclass", "Kelas aset (saham AS · internasional · obligasi · komoditas · leverage)", "Asset Class", ["Klasifikasi"], "<p>StockTier ETF menilai lima kelas AS (saham AS, saham internasional, obligasi, komoditas, leverage/inverse) dan empat kelas Korea (saham Korea, obligasi &amp; kas, komoditas, leverage/inverse) secara terpisah. Tier adalah posisi relatif di dalam kelas itu.</p>"),
 ("universe", "Universe (cakupan)", "Universe", ["Klasifikasi"], "<p>Daftar ETF yang dinilai papan: 535 pilihan (535 ETF di sembilan pasar (120 AS, 60 Korea, 50 Australia, 50 Kanada, 30 Hong Kong, 60 Eropa, 45 India, 60 Jepang, 60 Taiwan)) yang dipilih berdasarkan AUM, nilai transaksi rata-rata, keseimbangan kategori, dan keterkenalan; skor seleksi 0,5 × z(log AUM) + 0,5 × z(log nilai transaksi 20 hari).</p>"),
 ("excess", "Excess return", "Excess Return", ["Sumbu tambahan", "Data"], "<p>Return ETF dikurangi return benchmark kelasnya. Rata-rata excess return 10 hari (ex10) dan 20 hari (ex20) menjadi kekuatan relatif (RS), bagian dari tiga sumbu tambahan (1,67% total).</p>"),
]

_TITLE = {
    "ko": "ETF 용어사전 — 티어·TrendFlow·보수율·레버리지·검증 기록 핵심 용어 33선",
    "en": "ETF Glossary — Tiers, TrendFlow, Fees, Leverage and Track Record Terms",
    "ja": "ETF用語集 — ティア・TrendFlow・信託報酬・レバレッジ・実績の重要用語",
    "zh": "ETF 词典 — 分级·TrendFlow·费率·杠杆·战绩核心术语",
    "id": "Glosarium ETF — Tier, TrendFlow, Biaya, Leverage, dan Rekam Jejak",
}
_DESC = {
    "ko": "StockTier ETF 티어보드를 읽는 데 필요한 33개 핵심 용어를 5개국어로 정리했습니다: ETF·순자산(AUM)·NAV·괴리율·추적오차·보수율·배당률·상대강도·RSI·ATR·200일선·z점수·시그모이드·v8 TrendFlow 95:5·티어·최대 B등급 상한·변동성 감쇠·레버리지·커버드콜·TR·조정 종가·참고 구간·검증 기록 정산·스프레드.",
    "en": "33 core terms for reading the StockTier ETF tier board, in five languages: ETF, AUM, NAV, premium/discount, tracking difference, expense ratio, dividend yield, relative strength, RSI, ATR, 200-day MA, z-score, sigmoid, v8 TrendFlow 95:5, tiers, tier-B cap, volatility decay, leverage, covered-call, TR, adjusted close, reference range, track-record settlement and spread.",
    "ja": "StockTier ETF のティアボードを読むための33の重要用語を5言語で整理：ETF・純資産・NAV・乖離率・追跡誤差・信託報酬・配当利回り・相対強度・RSI・ATR・200日線・zスコア・シグモイド・v8 TrendFlow 95:5・ティア・上限B・変動性減価・レバレッジ・カバードコール・TR・調整終値・参考レンジ・実績精算・スプレッド。",
    "zh": "读懂 StockTier ETF 分级看板所需的 33 个核心术语（五种语言）：ETF·净资产·NAV·折溢价·跟踪误差·费率·股息率·相对强度·RSI·ATR·200日均线·z分·sigmoid·v8 TrendFlow 95:5·分级·最高B级上限·波动损耗·杠杆·备兑看涨·TR·调整收盘价·参考区间·战绩结算·价差。",
    "id": "33 istilah inti untuk membaca papan tier StockTier ETF dalam lima bahasa: ETF, AUM, NAV, premium/diskon, tracking difference, rasio biaya, imbal hasil dividen, kekuatan relatif, RSI, ATR, MA 200 hari, z-score, sigmoid, v8 TrendFlow 95:5, tier, batas tier B, peluruhan volatilitas, leverage, covered-call, TR, penutupan disesuaikan, rentang referensi, penyelesaian rekam jejak, dan spread.",
}
_CRUMB = {
    "ko": ('<a class="doc-crumb" href="/etf/">‹ ETF 티어보드</a>', "GLOSSARY · 용어사전", "ETF 용어사전", "ETF 티어보드의 등급·점수·참고 구간·검증 기록을 읽을 때 나오는 핵심 용어 33개를 한곳에 정리했습니다. 각 용어는 계산식·기준값과 함께 카드와 티어보드의 어느 위치에서 보이는지 설명합니다."),
    "en": ('<a class="doc-crumb" href="/etf/">‹ ETF tier board</a>', "GLOSSARY", "ETF Glossary", "33 core terms you meet when reading tiers, scores, the reference range and the track record on the StockTier ETF board, with formulas, fixed values and where each appears on a card."),
    "ja": ('<a class="doc-crumb" href="/etf/">‹ ETFティアボード</a>', "GLOSSARY", "ETF用語集", "StockTier ETF のティア・スコア・参考レンジ・実績を読むときに現れる核心用語33語を一か所に整理しました。各語は計算式・基準値と、カードのどこで見えるかを説明します。"),
    "zh": ('<a class="doc-crumb" href="/etf/">‹ ETF 分级看板</a>', "GLOSSARY", "ETF 词典", "读懂 StockTier ETF 看板的分级、评分、参考区间与战绩时的 33 个核心术语集中整理，并注明公式、基准值与在卡片上的位置。"),
    "id": ('<a class="doc-crumb" href="/etf/">‹ Papan tier ETF</a>', "GLOSSARY", "Glosarium ETF", "33 istilah inti yang muncul saat membaca tier, skor, rentang referensi, dan rekam jejak di papan StockTier ETF, lengkap dengan rumus, nilai tetap, dan letaknya di kartu."),
}
_LABELS = {
    "ko": ("이 페이지의 용어", "용어 색인", "관련 문서", "방법론 전체 보기", "ETP 가이드 읽기"),
    "en": ("Terms on this page", "Index", "Related", "Full methodology", "Read the ETF guides"),
    "ja": ("このページの用語", "索引", "関連", "算出方法論の全文", "ETFガイドを読む"),
    "zh": ("本页术语", "索引", "相关", "完整计算方法", "阅读 ETF 指南"),
    "id": ("Istilah di halaman ini", "Indeks", "Terkait", "Metodologi lengkap", "Baca panduan ETF"),
}


def _build(lang, terms):
    crumb, eyebrow, h1, lead = _CRUMB[lang]
    toc_label, idx_label, rel_label, l_method, l_guides = _LABELS[lang]
    n = len(terms)
    out = [crumb, '<div class="doc-hero">', f'<div class="doc-eyebrow">{eyebrow}</div>', f'<h1>{h1}</h1>',
           f'<p class="doc-lead">{lead}</p>',
           f'<div class="doc-meta"><span class="pill gold"><b>{n} terms</b></span><span class="pill">{idx_label}</span></div>', '</div>']
    out.append(f'<div class="toc"><div class="toc-title">{toc_label}</div><ol>')
    for tid, name, en, tags, _ in terms:
        out.append(f'<li><a href="#g-{tid}">{name}</a></li>')
    out.append('</ol></div>')
    out.append(f'<div class="gloss-index" aria-label="{idx_label}">')
    for tid, name, en, tags, _ in terms:
        short = name.split('(')[0].split('（')[0].strip()
        out.append(f'<a href="#g-{tid}">{short}</a>')
    out.append('</div>')
    for tid, name, en, tags, body in terms:
        tagrow = "".join(f'<span class="tag">{t}</span>' for t in tags)
        out.append(f'<div class="term" id="g-{tid}"><h2>{name}</h2><div class="en-name">{en}</div><div class="tag-row">{tagrow}</div>{body}</div>')
    out.append(f'<div class="doc-cta"><a class="primary" href="/etf/methodology/">{l_method}</a><a href="/etf/guides/">{l_guides}</a><a href="/etf/">ETF</a></div>')
    return "\n".join(out)


GLOSSARY = {
    "title": _TITLE,
    "desc": _DESC,
    "ld": {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "name": "StockTier ETF Glossary",
        "url": "https://stocktierglobal.com/etf/glossary/",
        "inLanguage": ["ko", "en", "ja", "zh", "id"],
    },
    "body": {
        "ko": _build("ko", T_KO),
        "en": _build("en", T_EN),
        "ja": _build("ja", T_JA),
        "zh": _build("zh", T_ZH),
        "id": _build("id", T_ID),
    },
}
