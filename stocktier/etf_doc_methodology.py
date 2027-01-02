# -*- coding: utf-8 -*-
"""StockTier ETF — /etf/methodology/ 본문 (5개국어 전체 섹션)."""

METHODOLOGY = {
    "title": {
        "ko": "ETF 티어 산출 방법론 — v8 TrendFlow 변형 A(95:5)와 자산군별 상대 등급",
        "en": "ETF Tier Methodology — v8 TrendFlow Variant A (95:5) and Asset-Class Relative Grades",
        "ja": "ETFティア算出方法論 — v8 TrendFlow 変形A(95:5) と資産クラス内相対評価",
        "zh": "ETF 分级计算方法 — v8 TrendFlow 变体A(95:5) 与资产类别内相对评级",
        "id": "Metodologi Tier ETF — v8 TrendFlow Varian A (95:5) dan Peringkat Relatif Kelas Aset",
    },
    "desc": {
        "ko": "StockTier ETF가 535개 ETF(9개국 535개(미국 120·한국 60·호주 50·캐나다 50·홍콩 30·유럽 60·인도 45·일본 60·대만 60))를 자산군 안에서 채점하는 방식을 전부 공개합니다: 6대 TrendFlow 피처의 z-표준화 시그모이드 점수식, −8점 페널티, 보조 3축(상대강도·RSI·보수율·배당률) 5%, 자산군별 고정 등급 경계, 레버리지 B등급 상한, 참고 구간 산식, 120거래일(레버리지 60거래일) 단순 보유 검증 기록, Train·OOS 백테스트 검증 결과와 한계.",
        "en": "The full method behind StockTier ETF's scores for 535 ETFs across nine markets (120 US, 60 Korean, 50 Australian, 50 Canadian, 30 Hong Kong, 60 European, 45 Indian, 60 Japanese, 60 Taiwanese), graded inside each asset class: the six TrendFlow features, z-score sigmoid formula and −8 penalty, the 5% auxiliary layer (relative strength, RSI, expense ratio and dividend yield), frozen asset-class grade thresholds, the tier-B leverage cap, the reference range bar, the 120-day (60-day for leverage) simple-hold track record, train/out-of-sample backtest evidence and its limits.",
        "ja": "StockTier ETF が535本のETF（9か国535本（米国120・韓国60・豪州50・カナダ50・香港30・欧州60・インド45・日本60・台湾60））を資産クラス内で採点する方法をすべて公開：6つの TrendFlow ファクターの z 標準化シグモイド式、−8点ペナルティ、補助3軸（相対強度・RSI・信託報酬・配当利回り）5%、資産クラス別固定のティア境界、レバレッジの上限B、参考レンジの式、120取引日（レバレッジは60取引日）の単純保有実績、Train・OOS バックテストの検証と限界。",
        "zh": "全面公开 StockTier ETF 为 535 只 ETF（九国 535 只（美国 120、韩国 60、澳大利亚 50、加拿大 50、香港 30、欧洲 60、印度 45、日本 60、台湾 60））在各自资产类别内打分的方法：六大 TrendFlow 因子的 z 标准化 sigmoid 公式与 −8 分罚分、5% 辅助三轴（相对强度、RSI、费率与股息率）、按资产类别冻结的分级门槛、杠杆最高 B 级上限、参考区间公式、120 个交易日（杠杆 60 日）简单持有战绩，以及训练/样本外回测证据与局限。",
        "id": "Metode lengkap di balik skor StockTier ETF untuk 535 ETF (535 ETF di sembilan pasar (120 AS, 60 Korea, 50 Australia, 50 Kanada, 30 Hong Kong, 60 Eropa, 45 India, 60 Jepang, 60 Taiwan)) yang dinilai di dalam kelas asetnya: enam fitur TrendFlow, rumus sigmoid z-score dan penalti −8, lapisan tambahan 5% (kekuatan relatif, RSI, rasio biaya, imbal hasil dividen), batas tier tetap per kelas aset, batas tier B untuk leverage, bilah rentang referensi, rekam jejak hold sederhana 120 hari (60 hari leverage), bukti backtest train/out-of-sample, dan keterbatasannya.",
    },
    "ld": {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "StockTier ETF 티어 산출 방법론 — v8 TrendFlow 변형 A(95:5)",
        "description": "535개 ETF를 자산군 내 상대평가로 채점하는 v8 TrendFlow 변형 A(95:5) 방식과 등급 경계, 레버리지 상한, 검증 기록 정산, 백테스트 검증.",
        "inLanguage": "ko",
        "mainEntityOfPage": "https://stocktierglobal.com/etf/methodology/",
        "publisher": {"@type": "Organization", "name": "StockTier Global", "url": "https://stocktierglobal.com/"},
    },
    "body": {},
}

_KICK = "METHODOLOGY · 산출 방법론"
_CRUMB = '<a class="doc-crumb" href="/etf/">‹ ETF 티어보드</a>'

# ===========================================================================
# KO
# ===========================================================================
METHODOLOGY["body"]["ko"] = _CRUMB + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">METHODOLOGY · 산출 방법론</div>
  <h1>ETF 티어 산출 방법론</h1>
  <p class="doc-lead">StockTier ETF는 9개국 535개 ETF(미국 120 · 한국 60 · 호주 50 · 캐나다 50 · 홍콩 30 · 유럽 60 · 인도 45 · 일본 60 · 대만 60)를 매 거래일 <b>같은 자산군 안에서</b> 같은 규칙으로 채점해 S·A·B·C 등급을 매깁니다. 이 페이지는 점수식의 구성 요소부터 등급 경계, 레버리지 상한, 검증 기록 정산 규칙, 백테스트 검증 결과와 한계까지 전부 공개합니다.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>v8 TrendFlow 변형 A · 95:5</b></span>
    <span class="pill">9 markets · 535</span>
    <span class="pill">등급: 자산군 내 상대 · 고정 경계</span>
    <span class="pill">정리 <b>2026-12-29</b></span>
  </div>
</div>

<div class="toc">
  <div class="toc-title">On this page</div>
  <ol>
    <li><a href="#why">왜 자산군 안에서 따로 채점하나</a></li>
    <li><a href="#engine">6대 핵심 지표와 점수식</a></li>
    <li><a href="#aux">보조 3축(5%) — 상대강도·모멘텀·가치</a></li>
    <li><a href="#grades">등급 경계와 오늘의 분포</a></li>
    <li><a href="#leverage">레버리지·인버스 최대 B등급 상한</a></li>
    <li><a href="#range">참고 구간(레인지 바) 산식</a></li>
    <li><a href="#track">검증 기록 — 120거래일 단순 보유</a></li>
    <li><a href="#backtest">백테스트 검증 근거</a></li>
    <li><a href="#universe">유니버스 — 9 markets · 535 선별 기준</a></li>
    <li><a href="#data">데이터 출처와 갱신</a></li>
    <li><a href="#limits">한계와 유의사항</a></li>
    <li><a href="#faq">자주 묻는 질문</a></li>
  </ol>
</div>

<h2 id="why">1. 왜 자산군 안에서 따로 채점하나</h2>
<p>주식은 기업의 이익 성장과 밸류에이션(P/E·P/B)을 근거로 등급을 매길 수 있습니다. ETF는 상품 구조가 다릅니다. 같은 ETF라도 미국 주식 ETF, 채권 ETF, 금·원유 ETF, 그리고 레버리지 ETF는 수익의 원천과 변동성의 크기가 근본적으로 다릅니다. 채권 ETF를 미국 주식 ETF와 한 줄에 세워 점수를 내면 어떻게 될까요? 채권형·단기 국채형 ETF는 강세장에서도 주식형보다 수익률이 낮아 <b>구조적으로 계속 C등급</b>이 됩니다. 원자재 ETF도 마찬가지로, 주식형과 섞으면 변동성만 크고 순위는 낮게 나옵니다. 이렇게 섞은 등급은 "그 ETF가 좋은가"가 아니라 "자산군이 무엇인가"를 말해 줄 뿐입니다.</p>
<p>그래서 StockTier ETF는 <b>9개 자산군</b>을 나눠 채점합니다. 미국 시장은 미국주식(64)·해외주식(16)·채권형(16)·원자재형(10)·레버리지·인버스(14), 한국 시장은 한국주식형(39)·채권·파킹(8)·원자재(5)·레버리지·인버스(8)입니다. 점수는 같은 자산군 안의 ETF들과 비교해 계산하고, 등급도 그 자산군 안의 상대 위치로만 해석합니다. 채권형 ETF의 S등급은 "채권형 안에서 가장 강한 추세와 흐름"이라는 뜻이지, 미국 주식 ETF의 S등급과 같은 수익을 기대할 수 있다는 뜻이 아닙니다. 카드에도 <b>채권형 내 상대 등급</b>, <b>원자재 변동성 주의</b> 같은 배지로 이를 명시합니다.</p>
<div class="callout warn"><b>자산군 간 등급 비교는 하지 마세요.</b> 채권형 A가 미국주식 A보다 안전하거나 낫다는 뜻이 아니고, 미국주식 C가 채권형 S보다 나쁘다는 뜻도 아닙니다. 등급은 각자 자기 자산군 안의 서열일 뿐입니다.</div>
<p>각 자산군은 비교 기준(벤치마크)도 따로 둡니다. 미국주식은 SPY, 해외주식은 ACWI, 채권형은 AGG, 원자재형은 DBC, 미국 레버리지·인버스는 SPY입니다. 한국은 한국주식형·레버리지가 KODEX 200(069500), 채권·파킹이 KODEX 국고채3년(114260), 원자재가 ACE KRX금현물(411060)을 기준으로 상대강도를 계산합니다.</p>

<h2 id="engine">2. 핵심 엔진 — v8 TrendFlow 변형 A(95:5), 6대 지표와 점수식</h2>
<p>주식 티어보드(StockTier Global)와 같은 <b>v8 TrendFlow</b> 엔진을 ETF에 맞게 조정한 <b>변형 A(95:5)</b>를 씁니다. 점수의 95%는 가격 추세 3지표와 거래량·거래대금 3지표가 결정하고, 나머지 5%는 상대강도·모멘텀·가치(보수율·배당률)가 보조합니다. 10년 검증에서 상대강도·추세·흐름이 수익률의 대부분을 설명했고, 보조 지표를 5%만 섞을 때 승률과 수익률이 가장 안정적이었습니다.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>구분</th><th>피처</th><th>정의</th></tr></thead>
  <tbody>
    <tr><td>추세<br>(trend)</td><td><b>abv200</b></td><td>조정 종가가 200일 이동평균 위인지 (1 또는 0)</td></tr>
    <tr><td></td><td><b>pos250</b></td><td>최근 250일 최저~최고 범위에서 종가의 위치 (0~100)</td></tr>
    <tr><td></td><td><b>a50</b></td><td>50일 이동평균이 200일 이동평균 위인지 (1 또는 0)</td></tr>
    <tr><td>흐름<br>(flow)</td><td><b>vr5</b></td><td>5일 평균 거래량 ÷ 20일 평균 거래량</td></tr>
    <tr><td></td><td><b>tvt</b></td><td>최근 5일 평균 거래대금(종가×거래량) ÷ 그 직전 20일 평균 거래대금</td></tr>
    <tr><td></td><td><b>dayvol</b></td><td>당일 거래량 ÷ 직전 20일 평균 거래량</td></tr>
  </tbody>
</table></div>
<p>각 피처는 자산군별로 <b>학습 기간(2016~2021)에 고정한 평균·표준편차</b>로 z점수를 만듭니다. 거래량 3지표(vr5·tvt·dayvol)는 자산군 크기와 시장 상황에 따라 절대 수준이 크게 달라지므로, 먼저 <b>그날 그 자산군의 중앙값</b>으로 나눠 정규화한 뒤 z점수를 계산합니다.</p>
<div class="formula">z_f = clip( (x_f − μ_f) / σ_f , −2.5 , +2.5 )          (f = 6개 피처, μ·σ는 자산군별 Train 고정값)
z̄   = (z_abv200 + z_pos250 + z_a50 + z_vr5 + z_tvt + z_dayvol) / 6
base = 100 × sigmoid(2.2 × z̄) = 100 / (1 + e^(−2.2·z̄))
penalty = 8   (200일선 아래이고 250일 위치가 30% 이상 60% 미만일 때만)
TrendFlow = clip(base − penalty, 0, 100)</div>
<p>왜 200일선 아래이면서 250일 범위의 30~60% 구간에 <b>−8점 페널티</b>가 붙을까요? 이 구간은 "하락 추세는 아니지만 아직 회복 신호도 없는 공백 지대"입니다. 백테스트에서 이 자리에 있는 ETF가 이후 120일 동안 평균 이하로 부진했기 때문에, 반등 초입을 무조건 낮게 보지 않으면서도 애매한 약세 구간을 구분하도록 넣은 장치입니다.</p>
<p>티어보드 카드의 <b>5대 통합 점수</b> 막대는 이 구조를 눈에 보이게 펼친 것입니다. 장기 추세 위치(47.5%)와 거래량·대금 흐름(47.5%)이 실질 점수의 대부분을 차지하고, 상대강도(1.67%)·모멘텀(1.67%)·가치(1.66%) 세 막대는 각각 0~100점으로 동일한 크기로 표시됩니다. 다섯 막대를 더하면 하나의 최종 점수가 되고, 그 점수를 자산군별 고정 경계와 비교해 S·A·B·C가 정해집니다.</p>

<h2 id="aux">3. 보조 3축(5%) — 상대강도·모멘텀·가치</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>축</th><th>산식</th><th>의미</th></tr></thead>
  <tbody>
    <tr><td><b>상대강도</b> (rs)</td><td>clip(50 + ((ex10 + ex20) / 2) × 5, 0, 100)<br><span class="quiet">ex10·ex20 = ETF 수익률 − 벤치마크 수익률(%p, 조정 종가 기준 10일·20일)</span></td><td>같은 자산군 벤치마크보다 최근 10·20거래일 동안 얼마나 더 올랐는가. 지수 대비 +2%p면 60점.</td></tr>
    <tr><td><b>모멘텀</b> (mom)</td><td>clip(RSI(14), 0, 100)</td><td>14일 상대강도지수(조정 종가 기준)를 그대로 0~100점으로 씁니다.</td></tr>
    <tr><td><b>가치</b> (val)</td><td>0.5 × 보수율 순위점수 + 0.5 × 배당률 순위점수<br><span class="quiet">같은 자산군 안에서 보수율은 낮을수록, 배당률은 높을수록 높은 점수</span></td><td>비용이 싸고 분배가 꾸준한 ETF일수록 높게 평가합니다.</td></tr>
  </tbody>
</table></div>
<div class="formula">aux = (rs + mom + val) / 3
최종 점수 = clip(0.95 × TrendFlow + 0.05 × aux, 0, 100)     → 소수 첫째 자리 반올림</div>
<p>ETF에는 주식의 PER·PBR 같은 밸류에이션이 없습니다. 대신 투자자가 실제로 내는 비용과 받는 현금흐름이 핵심 정보입니다. 보수율이 0.09%인 ETF와 0.75%인 ETF가 같은 수익률을 낸다면 전자가 연 0.66%p 더 많이 남깁니다. 그래서 가치는 같은 자산군 안에서 보수율 순위와 배당률 순위를 절반씩 합쳐 0~100점으로 만듭니다. 보조 3축 전체의 비중은 5%이므로, 이 축들이 등급을 뒤집을 수는 없지만 동점 근처에서 방향을 가르고 카드에 근거를 보여 주는 역할을 합니다.</p>

<h2 id="grades">4. 등급 경계 — 자산군별 고정 분위수</h2>
<p>등급은 자산군별로 <b>학습 기간(2016~2021)의 분위수</b>로 정해 두고 다시 적합하지 않은 고정 경계(s·a·b)와 비교합니다. 최종 점수가 세 경계 중 S 이상이면 S, A 이상이면 A, B 이상이면 B, 그 아래는 C입니다. 경계를 매일 다시 계산하지 않는 이유는, 오늘 시장이 약하다고 어제 A였던 ETF가 B로 내려가거나 그 반대가 되는 경계 드리프트를 막기 위해서입니다.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>자산군</th><th class="num">S 이상</th><th class="num">A 이상</th><th class="num">B 이상</th><th>벤치마크</th></tr></thead>
  <tbody>
    <tr><td>미국주식 (us_equity)</td><td class="num">71.77</td><td class="num">59.44</td><td class="num">46.84</td><td>SPY</td></tr>
    <tr><td>해외주식 (foreign_equity)</td><td class="num">75.77</td><td class="num">59.75</td><td class="num">39.64</td><td>ACWI</td></tr>
    <tr><td>채권형 (bond)</td><td class="num">74.40</td><td class="num">59.60</td><td class="num">42.21</td><td>AGG</td></tr>
    <tr><td>원자재형 (commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>DBC</td></tr>
    <tr><td>미국 레버리지·인버스</td><td class="num">78.58</td><td class="num">59.94</td><td class="num">32.25</td><td>SPY</td></tr>
    <tr><td>한국주식형 (kr_equity)</td><td class="num">72.04</td><td class="num">62.89</td><td class="num">38.64</td><td>KODEX 200</td></tr>
    <tr><td>한국 채권·파킹 (kr_bond)</td><td class="num">65.84</td><td class="num">57.16</td><td class="num">50.79</td><td>KODEX 국고채3년</td></tr>
    <tr><td>한국 원자재 (kr_commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>ACE KRX금현물</td></tr>
    <tr><td>한국 레버리지·인버스</td><td class="num">77.34</td><td class="num">56.76</td><td class="num">30.18</td><td>KODEX 200</td></tr>
  </tbody>
</table></div>
<div class="callout info"><b>고정 경계라서 오늘의 분포는 달라질 수 있습니다.</b> 경계는 학습 기간 분포의 15·35·65백분위에서 뽑아 한 번 고정한 절대 점수 컷오프이며, 오늘의 상위 15%를 다시 뽑는 방식이 아닙니다. 그래서 시장이 약하면 S·A를 받는 ETF가 크게 줄고 C가 가장 큰 등급이 됩니다 — 추세와 거래량이 전반적으로 약한 날에는 한 시장의 60~80%가 C인 경우도 흔합니다. 이는 오류가 아니라 설계대로 동작한 결과이며, 등급이 "오늘 이 ETF의 추세가 지난 수년의 기준선에 비해 어디에 있는가"를 말해 주는 이유입니다. 또한 자산군마다 컷오프가 달라 자산군 간 등급은 직접 비교할 수 없습니다. 오늘의 등급 분포와 전일 대비 변동은 <a href="/etf/">ETF 티어보드</a>에서 확인할 수 있습니다.</div>

<h2 id="leverage">5. 레버리지·인버스 — 변동성 감쇠와 최대 B등급 상한</h2>
<p>레버리지·인버스 ETF는 지수의 일간 변동을 2~3배로 따라가도록 설계되어 있어, 추세가 강할 때 점수는 높게 나옵니다. 그러나 방향이 한 번 꺾이면 <b>변동성 감쇠(volatility decay)</b>로 원금 손실이 지수 손실보다 훨씬 커집니다. 예를 들어 3배 레버리지 ETF는 지수가 하루 +10% 뒤 −9.09%로 제자리(100)에 돌아와도, (1+0.30)×(1−0.273) = 0.945로 <b>−5.5%</b>가 됩니다. 2배 레버리지도 같은 조건에서 (1+0.2)×(1−0.1818)=0.9818로 <b>−1.8%</b>입니다. 횡보장이 길어질수록 이런 손실이 누적됩니다.</p>
<div class="formula">3배 ETF 예시:  지수 100 → +10% = 110 → −9.09% = 100   (제자리)
                 3x ETF 100 → +30% = 130 → −27.3% = 94.5 (−5.5%)
2배 ETF 예시:  100 → +20% = 120 → −18.18% = 98.2   (−1.8%)</div>
<p>백테스트에서도 레버리지 ETF는 60거래일 기준 S등급의 하위 10% 손실이 −33~−51%에 달했습니다. 그래서 StockTier ETF는 레버리지·인버스(총 22종목)에 두 가지 장치를 둡니다. 첫째, 원점수로 S·A에 해당해도 <b>등급은 최대 B</b>로 제한하고(최대 B등급 상한 · B상한 적용 배지) 원점수는 등급 산정에만 쓰이지 표시 등급을 넘지 않습니다. 둘째, 검증 기록 정산 기간을 일반 ETF의 120거래일 대신 <b>60거래일</b>로 따로 운영합니다.</p>

<h2 id="range">6. 참고 구간(레인지 바) 산식</h2>
<p>상세 카드와 스코어카드 PNG의 <b>참고 구간</b>은 가격의 변동성을 시각화한 보조 지표입니다. 현재가를 중심으로 한 하방 이탈·상단 저항은 ATR로, 지지 참고대는 최근 20일 최저가와 볼린저 하단으로 계산합니다.</p>
<div class="formula">band%   = clip(2 × ATR(14)% , 2% , 12%)
하방 이탈 = 종가 × (1 − band%)        상단 저항 = 종가 × (1 + band%)
          ↳ 지지 참고대 하단이 하방 이탈보다 아래면 하방 이탈 = 지지 참고대 하단 × (1 − band%)
지지 참고대 = 최근 20일 최저가 ~ 볼린저 밴드 하단(20일)
NOW 핀 = 현재 종가의 구간 내 위치</div>
<p>레인지 바는 <b>표시용 참고선</b>이며 검증 기록 정산에는 쓰지 않습니다. 백테스트에서 고정 ±10% 장벽이나 ±8% 장벽, ATR 배수 장벽은 주식형의 수익을 60~86% 깎아냈고, 채권형에서는 83~90%가 만료로 끝나 사실상 의미가 없었습니다. 그래서 목표·손절 규칙이 아닌 "지금 가격이 변동성의 어느 자리에 있는가"를 읽는 지도로만 씁니다.</p>

<h2 id="track">7. 검증 기록 — 120거래일 단순 보유·레버리지 60거래일</h2>
<p>검증 기록(Track Record)는 매 거래일 종가에 전 종목 등급 스냅샷을 기록하고, 이를 <b>단순 보유(만료 정산)</b>로 검증하는 공개 포워드 기록입니다. 일반 ETF는 관찰 시작 종가에서 120거래일 뒤의 조정 종가까지, 레버리지·인버스는 60거래일 뒤 조정 종가까지 보유한다고 가정합니다.</p>
<div class="formula">수익률(%) = (만기 조정 종가 ÷ 관찰 시작 조정 종가 − 1) × 100
승률      = 만기 수익률 > 0 인 관측의 비중
하위 10%  = 만기 수익률 하위 10% 관측의 평균</div>
<p>조정 종가(배당 재투자 기준)를 쓰기 때문에 배당·분배가 수익률에 자동으로 포함되고, 기준가와 만기 가격을 같은 날 종가로 맞춰 편의를 줄입니다. 매일의 스냅샷은 만기가 서로 겹치므로(중첩 관측) 통계적으로 독립이 아니라는 점을 검증 기록 페이지에도 명시합니다. 진행 중인 관측은 최신 종가 기준 평가손익으로 참고만 합니다.</p>
<div class="callout warn"><b>현재 검증 기록을 있는 그대로 읽어 주세요.</b> 2026-06-26 시드 이후 2026-12-28까지의 누적 관측은 22,500건(만기 정산 2,220건 · 진행 20,280건)입니다. 만기 정산 기준 평균 수익률은 −11.24%, 승률 29.8%로, 시드 이후 기간이 전반적인 조정 국면이었음을 보여 줍니다. 등급별 만기 평균은 S −4.44% · A −12.70% · B −17.13% · C +0.39%이고, 6개월 남짓의 짧은 기록이라 아직 통계적 결론을 내리기에는 이릅니다. 기록은 고치지 않고 그대로 공개하며, 기간이 길어질수록 의미가 커집니다.</div>

<h2 id="backtest">8. 백테스트 검증 — Train과 OOS를 분리한 결과</h2>
<p>엔진은 미국·한국 ETF의 장기 일봉(미국 2015~2026 · 한국 ~2026-12, 조정 종가)으로 <b>Train(2016~2021)</b>과 <b>OOS(2022~2026, 2022 하락장 포함)</b>를 나눠 검증했습니다. 등급 경계와 z통계량은 Train에서만 정하고, OOS에서는 다시 적합하지 않았습니다. 120일 전방 수익률의 자산군별 결과는 다음과 같습니다.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>자산군 (OOS 120일)</th><th class="num">S 등급</th><th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">S−C (%p)</th></tr></thead>
  <tbody>
    <tr><td>미국주식</td><td class="num">6.27%</td><td class="num">7.18%</td><td class="num">6.76%</td><td class="num">6.25%</td><td class="num">+0.02</td></tr>
    <tr><td>해외주식</td><td class="num">7.75%</td><td class="num">6.63%</td><td class="num">6.19%</td><td class="num">3.99%</td><td class="num">+3.77</td></tr>
    <tr><td>채권형</td><td class="num">1.59%</td><td class="num">1.69%</td><td class="num">1.52%</td><td class="num">−0.18%</td><td class="num">+1.77</td></tr>
    <tr><td>원자재형</td><td class="num">9.91%</td><td class="num">7.24%</td><td class="num">3.44%</td><td class="num">9.75%</td><td class="num">+0.16</td></tr>
    <tr><td>한국주식</td><td class="num">22.01%</td><td class="num">19.69%</td><td class="num">16.35%</td><td class="num">7.67%</td><td class="num">+14.35</td></tr>
  </tbody>
</table></div>
<p>정직하게 말하면 <b>다섯 자산군 모두에서 S&gt;A&gt;B&gt;C가 완벽하게 성립한 것은 아닙니다.</b> 해외주식과 한국주식은 OOS에서 S부터 C까지 순서가 단조롭게 유지됐지만, 미국주식(+0.02%p)과 원자재(+0.16%p)는 사실상 차이가 없었고, 채권형은 C만 확실히 낮고 S·A·B가 촘촘합니다. 같은 검증에서 다른 후보 모델(상대강도 32%·거래량 24%·추세 24%·모멘텀 10%·가치 10%의 5축 모델)의 OOS 평균 S−C는 +2.87%p로, v8 TrendFlow 변형 A(+4.01%p)가 더 안정적이었습니다.</p>
<div class="callout info"><b>레버리지 검증.</b> 60거래일 기준 OOS에서 미국 레버리지는 S 3.56%(하위 10% −37.8%) · A 5.17% · B −2.56% · C −3.86%로 S가 A보다 낮았고, 한국 레버리지는 S 22.86% &gt; A 9.32% &gt; B −4.52% &gt; C −5.43%로 서열이 유지됐습니다. 이 결과가 레버리지에 B등급 상한과 60일 정산을 따로 둔 근거입니다.</div>
<p>검증의 한계도 함께 공개합니다. ① 가치 축의 보수율·배당률 메타데이터는 2026-12-29 시점 값이라 과거 구간에 후향 편향이 있을 수 있고, ② 전방수익이 120일씩 겹치는(중첩) 표본이라 유효 표본이 작아 통계적 유의성 검정은 하지 않았으며, ③ 미국·한국 주식이 모두 강세장일 때 나온 것이라 약세장에서의 서열은 달라질 수 있고, ④ 한국은 Train 구간의 유효 종목 수가 적어 단조성이 더 쉽게 깨집니다. 이 모든 한계를 감안해 StockTier ETF는 등급을 <b>"정량적 참고 위치"</b>로만 제시합니다.</p>

<h2 id="universe">9. 유니버스 — 9 markets · 535 선별 기준</h2>
<p>모든 ETF를 다 넣으면 찾기도 비교하기도 어렵습니다. 그래서 실제로 개인·기관이 가장 많이 찾고 거래하는 <b>정예 535종목</b>만 남겼습니다. 순자산(AUM)이 크고 일평균 거래대금이 많은 ETF를 중심으로, 카테고리 균형과 대중적 대표성을 함께 반영했습니다.</p>
<ul>
  <li><b>정량 점수</b>: 시장별로 0.5 × z(log AUM) + 0.5 × z(log 20거래일 평균 거래대금)을 계산해 상위 후보를 고릅니다.</li>
  <li><b>카테고리 쿼터</b>: 지수·배당·팩터·섹터·테마·해외지수·채권·원자재·레버리지를 균형 있게 채우고, 같은 기초지수·테마 중복은 상한을 둡니다.</li>
  <li><b>대표성 보정</b>: SPY·VOO·QQQ·SCHD·JEPQ·TLT·GLD·TQQQ 같은 대표 상품, 미 국채·회사채·금·원유, 그리고 한국의 KODEX 200·TIGER 미국S&P500·TIGER 미국나스닥100·TIGER 미국배당다우존스 등은 사실상 자동 포함했습니다.</li>
  <li><b>커버리지</b>: 미국 120종목은 기존 250종목의 순자산 91.0%·20일 거래대금 92.4%를 덮고, 한국 60종목은 기존 100종목의 순자산 87.5%·거래대금 96.5%를 덮습니다.</li>
</ul>
<div class="tiles">
  <div class="dtile"><div class="t-k">US 120</div><div class="t-v">120</div><div class="t-s">미국주식 64 · 해외주식 16 · 채권 16 · 원자재 10 · 레버리지 14</div></div>
  <div class="dtile"><div class="t-k">KR 60</div><div class="t-v">60</div><div class="t-s">한국주식형 39 · 채권·파킹 8 · 원자재 5 · 레버리지 8</div></div>
</div>
<p>미국·한국·호주·캐나다·홍콩·유럽·인도·일본·대만 9개국 535개 ETF를 활성화했습니다. 인도네시아(ID) ETF는 일평균 거래대금이 매우 작아(최상위 ETF도 하루 $1천 미만) 유동성 부족으로 국가 탭에 "준비 중"으로만 둡니다.</p>

<h2 id="data">10. 데이터 출처와 갱신</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>항목</th><th>출처</th></tr></thead>
  <tbody>
    <tr><td>미국 ETF 일봉(OHLCV)</td><td>Yahoo Finance Chart API 일봉 — 250거래일 이상, 조정 종가·거래량</td></tr>
    <tr><td>미국 보수율·배당률</td><td>Yahoo Finance info — netExpenseRatio · dividendYield</td></tr>
    <tr><td>한국 ETF 일봉·보수율·배당률</td><td>NAVER 증권 통합 API — 일봉 차트 · totalFee · dividendYieldTtm</td></tr>
    <tr><td>시장 지수</td><td>S&amp;P 500(^GSPC) · NASDAQ 100(^NDX) · Dow Jones(^DJI) · Russell 2000(^RUT) · PHLX 반도체(^SOX) · 코스피 · 코스닥</td></tr>
    <tr><td>기준일</td><td>각 시장의 최신 정규장 종가. 휴장일에는 직전 최신 종가일을 유지합니다.</td></tr>
    <tr><td>갱신</td><td>장 마감 후 배치(batch)로 스코어링·검증 기록 스냅샷을 갱신합니다. 화면의 "갱신" 시각은 배치 완료 시각입니다.</td></tr>
  </tbody>
</table></div>
<p>거래량 3지표는 실제 거래량과 <code>종가 × 거래량</code>으로 계산하고, 추세·수익률·RSI·변동성은 배당 재투자 조정 종가 계열로 계산합니다. 지수 등급은 같은 3추세 지표(200일선 위치·250일 위치·50&gt;200)에 같은 시그모이드 점수식을 적용해 산출하며, 시장 전체의 방향을 읽는 참고용입니다.</p>

<h2 id="limits">11. 한계와 유의사항</h2>
<ul>
  <li><b>절대 수익 예측이 아닙니다.</b> 등급은 같은 자산군 안의 상대 위치이며, 미래 수익률이나 가격 방향을 약속하지 않습니다.</li>
  <li><b>과거 성과는 미래를 보장하지 않습니다.</b> 백테스트와 검증 기록의 모든 수치는 과거 데이터로 계산한 참고치입니다.</li>
  <li><b>데이터 지연·오류 가능성.</b> 공개 API를 자동 수집하므로 일시적인 지연·누락이 있을 수 있습니다. 투자 판단 전 거래소·운용사 공식 자료를 확인하세요.</li>
  <li><b>레버리지·인버스는 고위험입니다.</b> 변동성 감쇠로 장기 보유 시 손실이 커질 수 있고, 등급이 최대 B로 제한되어 있어도 원금 전액 손실 가능성이 있습니다.</li>
  <li><b>추천이 아닙니다.</b> StockTier ETF는 비자문(non-advisory) 연구·정보 서비스이며 매매 추천, 투자 자문, 세무·법률 자문이 아닙니다.</li>
</ul>

<h2 id="faq">12. 자주 묻는 질문</h2>
<div class="faq">
  <details><summary>왜 채권형 ETF는 S등급이 거의 없나요?</summary><div class="faq-a">채권형 경계(S 65.84)는 채권형끼리 비교한 학습 기간 분포의 15백분위에서 나온 고정 절대 점수 컷오프입니다. 채권 ETF는 변동폭이 작아 점수 분포가 한곳에 몰리고, 고정 경계를 넘는 ETF만 S가 됩니다. 2026-12-28 기준 한국 채권·파킹에는 S가 없고 A가 3개 있습니다. 채권형 S는 "채권형 안에서 가장 강하다"는 뜻일 뿐, 주식형 S와 같은 수익을 기대할 수 없습니다.</div></details>
  <details><summary>오늘 점수와 어제 등급이 왜 다른가요?</summary><div class="faq-a">거래일이 바뀌면 종가·거래량이 바뀌고, 그러면 6개 피처의 z점수와 최종 점수가 함께 바뀝니다. 등급 경계 자체는 고정이지만 점수가 경계를 넘나들 때 등급이 바뀌며, 티어보드의 "등급 변동"은 전일 종가 대비 등급이 바뀐 ETF를 보여 줍니다.</div></details>
  <details><summary>보수율이 낮은 ETF가 무조건 유리한가요?</summary><div class="faq-a">보수율은 가치 축(전체의 1.66%)과 비용 관리에 중요하지만, 등급의 대부분은 추세와 거래량 흐름이 결정합니다. 비용이 싸도 추세가 무너진 ETF는 C가 되고, 비용이 조금 높아도 추세와 흐름이 강하면 높은 등급을 받습니다.</div></details>
  <details><summary>레버리지 ETF는 왜 S·A를 받지 못하나요?</summary><div class="faq-a">레버리지·인버스는 원점수로 S·A에 해당할 수 있지만 변동성 감쇠와 60거래일 기준 −33~−51%의 하위 10% 손실 때문에 표시 등급을 최대 B로 제한합니다. 원점수와 상한 적용 여부는 카드의 "최대 B등급 상한 · B상한 적용" 배지와 지표에서 확인할 수 있습니다.</div></details>
  <details><summary>ETF 등급과 주식 등급(StockTier Global)을 비교해도 되나요?</summary><div class="faq-a">아니요. 점수 계보는 같은 v8 TrendFlow 계열이지만, ETF 등급은 자산군별로 따로 고정한 경계와 z통계량을 쓰는 상대 위치입니다. 주식 티어보드는 <a href="/">StockTier Global</a>에서, 주식 산출 방법론은 <a href="/methodology/">본 사이트 방법론</a>에서 확인할 수 있습니다.</div></details>
  <details><summary>검증 기록 관측 수가 매일 증가하는 이유는?</summary><div class="faq-a">매 거래일 535개 ETF 전부의 등급 스냅샷을 기록하기 때문에 관측이 하루 535건씩 늘어납니다. 일반 ETF는 120거래일 뒤, 레버리지는 60거래일 뒤에 만기 정산되므로, 만기 정산 수는 관측 수보다 훨씬 천천히 늘어납니다.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETF 티어보드 보기</a>
  <a href="/etf/track-record/">검증 기록 추적중</a>
  <a href="/etf/guides/">ETF 가이드</a>
  <a href="/etf/glossary/">용어사전</a>
</div>
<p class="doc-foot-note">이 문서는 StockTier ETF의 산출 방식을 설명하는 정보·교육 자료이며 매매 추천이나 투자 자문이 아닙니다. 수식·경계값은 2026-12-29 기준 엔진(v8-trendflow-1.2-etf-A) 설정입니다.</p>
"""

# ===========================================================================
# EN
# ===========================================================================
METHODOLOGY["body"]["en"] = '<a class="doc-crumb" href="/etf/">‹ ETF tier board</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">METHODOLOGY</div>
  <h1>ETF Tier Methodology</h1>
  <p class="doc-lead">StockTier ETF scores 535 exchange-traded funds — 535 ETFs across nine markets (120 US, 60 Korean, 50 Australian, 50 Canadian, 30 Hong Kong, 60 European, 45 Indian, 60 Japanese, 60 Taiwanese) — every trading day with the same rule set <b>inside each asset class</b>, and assigns S, A, B or C tiers. This page opens up the whole method: the score formula, the auxiliary layer, frozen grade thresholds, the leverage cap, the reference range bar, how the track record settles, and the train/out-of-sample backtest evidence together with its limits.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>v8 TrendFlow variant A · 95:5</b></span>
    <span class="pill">9 markets · 535</span>
    <span class="pill">Tier: asset-class relative · frozen thresholds</span>
    <span class="pill">Updated <b>2026-12-29</b></span>
  </div>
</div>

<div class="toc">
  <div class="toc-title">On this page</div>
  <ol>
    <li><a href="#why">Why grade inside each asset class</a></li>
    <li><a href="#engine">Six core features and the score formula</a></li>
    <li><a href="#aux">The 5% auxiliary layer: RS, momentum, value</a></li>
    <li><a href="#grades">Grade thresholds and today's distribution</a></li>
    <li><a href="#leverage">Leveraged and inverse ETFs: tier-B cap</a></li>
    <li><a href="#range">The reference range bar</a></li>
    <li><a href="#track">Track record: 120-day simple hold</a></li>
    <li><a href="#backtest">Backtest evidence</a></li>
    <li><a href="#universe">The universe: how US 120 and KR 60 were chosen</a></li>
    <li><a href="#data">Data sources and updates</a></li>
    <li><a href="#limits">Limits and cautions</a></li>
    <li><a href="#faq">Frequently asked questions</a></li>
  </ol>
</div>

<h2 id="why">1. Why grade ETFs inside their asset class</h2>
<p>Stocks can be graded on earnings growth and valuation (P/E, P/B). ETFs work differently. A US equity ETF, a bond ETF, a gold or oil ETF and a leveraged ETF earn their returns from fundamentally different sources and with very different volatility. Put a bond ETF on the same line as a US equity ETF and what happens? Bond and Treasury-bill ETFs earn less than equity ETFs even in a bull market, so they become <b>structurally permanent C grades</b>. Commodity ETFs behave the same way: mixed with equities they look volatile but rank low. Such a grade would describe the asset class, not the fund.</p>
<p>That is why StockTier ETF grades <b>nine asset classes</b> separately: US market — US equity (64), international equity (16), bonds (16), commodities (10), leveraged &amp; inverse (14); Korean market — Korea equity (39), bonds &amp; cash (8), commodities (5), leveraged &amp; inverse (8). The score compares an ETF with the other funds in its own class, and the tier is read only as a relative position inside that class. An S for a bond ETF means “the strongest trend and flow among bond ETFs”, not that it may be expected to earn what an S-rated US equity ETF earns. Cards state this with badges such as <b>Asset-class relative</b> and <b>Commodity volatility</b>.</p>
<div class="callout warn"><b>Never compare tiers across asset classes.</b> A bond A is not “safer or better” than an equity A, and an equity C is not worse than a bond S. A tier is an ordering within its own class only.</div>
<p>Each asset class also has its own benchmark: SPY for US equity, ACWI for international equity, AGG for bonds, DBC for commodities, and SPY for US leveraged &amp; inverse. In Korea, Korea equity and leverage use KODEX 200 (069500), bonds &amp; cash use KODEX Treasury 3Y (114260), and commodities use ACE KRX Gold (411060) for the relative-strength calculation.</p>

<h2 id="engine">2. The engine — v8 TrendFlow variant A (95:5): six features and the formula</h2>
<p>We use the same <b>v8 TrendFlow</b> engine as the stock tier board (StockTier Global), adapted to ETFs as <b>variant A (95:5)</b>. Ninety-five percent of the score is decided by three price-trend features and three volume/turnover features; the remaining 5% comes from relative strength, momentum and value (expense ratio and dividend yield). In the multi-year validation, relative strength, trend and flow explained most of the return spread, and mixing the auxiliary axes at just 5% gave the steadiest win rate and return.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Group</th><th>Feature</th><th>Definition</th></tr></thead>
  <tbody>
    <tr><td>Trend<br>(trend)</td><td><b>abv200</b></td><td>Is the adjusted close above the 200-day moving average? (1 or 0)</td></tr>
    <tr><td></td><td><b>pos250</b></td><td>Position of the close within the last 250-day low–high range (0–100)</td></tr>
    <tr><td></td><td><b>a50</b></td><td>Is the 50-day moving average above the 200-day moving average? (1 or 0)</td></tr>
    <tr><td>Flow<br>(flow)</td><td><b>vr5</b></td><td>5-day average volume ÷ 20-day average volume</td></tr>
    <tr><td></td><td><b>tvt</b></td><td>Last 5-day average turnover (close × volume) ÷ the prior 20-day average turnover</td></tr>
    <tr><td></td><td><b>dayvol</b></td><td>Today's volume ÷ average volume of the prior 20 days</td></tr>
  </tbody>
</table></div>
<p>Each feature is turned into a z-score using the mean and standard deviation <b>frozen on the training period (2016–2021)</b> for that asset class. The three volume features (vr5, tvt, dayvol) vary widely in absolute level with asset-class size and market conditions, so they are first normalised by <b>that day's median in the same asset class</b> before z-scoring.</p>
<div class="formula">z_f = clip( (x_f − μ_f) / σ_f , −2.5 , +2.5 )          (f = six features; μ, σ frozen per asset class from Train)
z̄   = (z_abv200 + z_pos250 + z_a50 + z_vr5 + z_tvt + z_dayvol) / 6
base = 100 × sigmoid(2.2 × z̄) = 100 / (1 + e^(−2.2·z̄))
penalty = 8   (only when below the 200-day MA and the 250-day position is 30% or more and below 60%)
TrendFlow = clip(base − penalty, 0, 100)</div>
<p>Why an <b>8-point penalty</b> below the 200-day line with a 250-day position of 30–60%? That zone is the “no-man's-land” where the trend has not broken but no recovery signal has appeared either. In the backtest, ETFs sitting there underperformed over the following 120 days, so the penalty separates an ambiguous weak phase without simply marking every early rebound low.</p>
<p>The <b>five unified score</b> bars on every card are this structure made visible. Long-term trend position (47.5%) and volume/turnover flow (47.5%) carry almost all of the score, while relative strength (1.67%), momentum (1.67%) and value (1.66%) are each shown as an equal-sized 0–100 bar. Together the five bars produce one final score, which is compared with the asset class's frozen thresholds to assign S, A, B or C.</p>

<h2 id="aux">3. The 5% auxiliary layer — relative strength, momentum, value</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>Axis</th><th>Formula</th><th>Meaning</th></tr></thead>
  <tbody>
    <tr><td><b>Relative strength</b> (rs)</td><td>clip(50 + ((ex10 + ex20) / 2) × 5, 0, 100)<br><span class="quiet">ex10, ex20 = ETF return − benchmark return (%p, adjusted close, 10 and 20 trading days)</span></td><td>How much the ETF outgained its asset-class benchmark over the last 10 and 20 sessions. +2%p versus the index gives 60.</td></tr>
    <tr><td><b>Momentum</b> (mom)</td><td>clip(RSI(14), 0, 100)</td><td>The 14-day Relative Strength Index (adjusted close), used directly as a 0–100 score.</td></tr>
    <tr><td><b>Value</b> (val)</td><td>0.5 × expense-ratio rank score + 0.5 × dividend-yield rank score<br><span class="quiet">within the asset class: lower expense ratio and higher dividend yield score higher</span></td><td>Cheaper funds with steadier distributions rank higher.</td></tr>
  </tbody>
</table></div>
<div class="formula">aux = (rs + mom + val) / 3
final score = clip(0.95 × TrendFlow + 0.05 × aux, 0, 100)     → rounded to one decimal</div>
<p>An ETF has no P/E or P/B valuation. What an investor actually pays in fees and receives in cash flow is the real information. If an ETF with a 0.09% expense ratio and one with 0.75% earn the same gross return, the cheaper one keeps 0.66%p more every year. So value blends the expense-ratio rank and the dividend-yield rank within the asset class, half each, into a 0–100 score. The three auxiliary axes weigh 5% in total: they cannot overturn a tier alone, but they break near-ties and show the reasoning on the card.</p>

<h2 id="grades">4. Grade thresholds — frozen percentiles per asset class</h2>
<p>Tiers compare the final score with fixed thresholds (s·a·b) set from each asset class's <b>training-period (2016–2021) percentiles</b> and never re-fitted. A score at or above S is S, at or above A is A, at or above B is B, below that is C. The thresholds are not recalculated daily, so a weak day does not push yesterday's A to B, and a strong day does not do the reverse.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Asset class</th><th class="num">S ≥</th><th class="num">A ≥</th><th class="num">B ≥</th><th>Benchmark</th></tr></thead>
  <tbody>
    <tr><td>US Equity (us_equity)</td><td class="num">71.77</td><td class="num">59.44</td><td class="num">46.84</td><td>SPY</td></tr>
    <tr><td>International Equity (foreign_equity)</td><td class="num">75.77</td><td class="num">59.75</td><td class="num">39.64</td><td>ACWI</td></tr>
    <tr><td>Bonds (bond)</td><td class="num">74.40</td><td class="num">59.60</td><td class="num">42.21</td><td>AGG</td></tr>
    <tr><td>Commodities (commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>DBC</td></tr>
    <tr><td>US Leveraged · Inverse</td><td class="num">78.58</td><td class="num">59.94</td><td class="num">32.25</td><td>SPY</td></tr>
    <tr><td>Korea Equity (kr_equity)</td><td class="num">72.04</td><td class="num">62.89</td><td class="num">38.64</td><td>KODEX 200</td></tr>
    <tr><td>Korea Bonds · Cash (kr_bond)</td><td class="num">65.84</td><td class="num">57.16</td><td class="num">50.79</td><td>KODEX Treasury 3Y</td></tr>
    <tr><td>Korea Commodities (kr_commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>ACE KRX Gold</td></tr>
    <tr><td>Korea Leveraged · Inverse</td><td class="num">77.34</td><td class="num">56.76</td><td class="num">30.18</td><td>KODEX 200</td></tr>
  </tbody>
</table></div>
<div class="callout info"><b>Fixed thresholds mean today's distribution can shift.</b> The cut-offs are fixed absolute score thresholds taken from the training distribution (15th / 35th / 65th percentile), but when the market is weak, far fewer ETFs reach S and A and C becomes the largest tier — 60–80% of a market in C is normal when trend and volume are broadly weak. That is the rule working as designed, not a data error, and it is why the tier says where an ETF's trend sits today relative to a multi-year baseline. Because each asset class has its own cut-off, grades are not directly comparable across asset classes. Today's distribution and tier movers are on the <a href="/etf/">ETF tier board</a>.</div>

<h2 id="leverage">5. Leveraged and inverse ETFs — volatility decay and the tier-B cap</h2>
<p>Leveraged and inverse ETFs are built to follow 2–3 times the index's daily move, so their scores can look high while a trend runs. But once direction turns, <b>volatility decay</b> makes the loss far larger than the index's. A 3x fund whose index gains 10% one day and loses 9.09% the next ends flat (100), while the fund goes (1+0.30)×(1−0.273) = 0.945, a <b>−5.5%</b> loss. A 2x fund under the same path is (1+0.2)×(1−0.1818) = 0.9818, <b>−1.8%</b>. The longer the sideways market, the more this compounds.</p>
<div class="formula">3x example:  index 100 → +10% = 110 → −9.09% = 100  (back to where it started)
              3x ETF 100 → +30% = 130 → −27.3% = 94.5  (−5.5%)
2x example:  100 → +20% = 120 → −18.18% = 98.2  (−1.8%)</div>
<p>In the backtest, the bottom-10% loss of S-rated leveraged ETFs over 60 trading days reached −33% to −51%. StockTier ETF therefore applies two rules to the 22 leveraged/inverse funds. First, even when the raw score lands in S or A, <b>the displayed tier is capped at B</b> (badges “Capped at tier B · B cap applied”); second, the track-record settlement horizon is <b>60 trading days</b> instead of the 120 used for standard ETFs.</p>

<h2 id="range">6. The reference range bar</h2>
<p>The <b>reference range</b> on detail cards and the 1080×1350 scorecard PNG is a visual volatility guide. The downside reference and resistance boundaries are set by ATR around the current close; the support zone uses the 20-day low and the lower Bollinger band.</p>
<div class="formula">band%   = clip(2 × ATR(14)% , 2% , 12%)
lower ref = close × (1 − band%)     resistance = close × (1 + band%)
          ↳ if the support-zone low is below the downside reference line, the lower ref = support-zone low × (1 − band%)
support = 20-day low ~ lower Bollinger band (20-day)
NOW pin = where the close sits inside the range</div>
<p>The range bar is a <b>visual reference only</b> and is never used to settle the track record. In the backtest, fixed ±10% barriers, ±8% barriers and ATR-multiple barriers cut equity returns by 60–86%, while 83–90% of bond cases simply expired — effectively meaningless. So the bar is a map of where price sits inside its own volatility, not a target or stop rule.</p>

<h2 id="track">7. Track record — 120-day simple hold (60 days for leverage)</h2>
<p>The Track Record is a public forward record: every trading day's close takes a tier snapshot for every ETF and settles it as a <b>simple hold to expiry</b>. Standard ETFs are held from the study-start close to the adjusted close 120 trading days later; leveraged and inverse ETFs to the adjusted close 60 trading days later.</p>
<div class="formula">return (%) = (settlement adjusted close ÷ start adjusted close − 1) × 100
win rate   = share of observations with a positive settled return
bottom 10% = average of the weakest 10% of settled returns</div>
<p>Adjusted closes (dividend reinvested) mean distributions are included automatically, and start and settlement prices both use the same close convention. Because daily snapshots overlap in time, observations are not statistically independent — the track-record page says so explicitly. Open observations are shown as mark-to-market against the latest close for reference only.</p>
<div class="callout warn"><b>Read the current track record as it is.</b> From the 2026-06-26 seed to 2026-12-28 there are 22,500 observations (2,220 settled · 20,280 open). Settled average return is −11.24% with a 29.8% win rate, showing that the seeded period was broadly a correction. Settled averages by tier are S −4.44% · A −12.70% · B −17.13% · C +0.39% — six months is far too short for a statistical verdict. The record is published without edits, and it becomes more informative as it lengthens.</div>

<h2 id="backtest">8. Backtest evidence — train and out-of-sample kept apart</h2>
<p>The engine was validated on long daily histories of US and Korean ETFs (US 2015–2026, Korea to 2026-12, adjusted closes), split into <b>Train (2016–2021)</b> and <b>OOS (2022–2026, including the 2022 drawdown)</b>. Thresholds and z-statistics were set on Train only and never re-fitted on OOS. Forward 120-day returns by asset class:</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Asset class (OOS, 120 days)</th><th class="num">S tier</th><th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">S−C (%p)</th></tr></thead>
  <tbody>
    <tr><td>US Equity</td><td class="num">6.27%</td><td class="num">7.18%</td><td class="num">6.76%</td><td class="num">6.25%</td><td class="num">+0.02</td></tr>
    <tr><td>International Equity</td><td class="num">7.75%</td><td class="num">6.63%</td><td class="num">6.19%</td><td class="num">3.99%</td><td class="num">+3.77</td></tr>
    <tr><td>Bonds</td><td class="num">1.59%</td><td class="num">1.69%</td><td class="num">1.52%</td><td class="num">−0.18%</td><td class="num">+1.77</td></tr>
    <tr><td>Commodities</td><td class="num">9.91%</td><td class="num">7.24%</td><td class="num">3.44%</td><td class="num">9.75%</td><td class="num">+0.16</td></tr>
    <tr><td>Korea Equity</td><td class="num">22.01%</td><td class="num">19.69%</td><td class="num">16.35%</td><td class="num">7.67%</td><td class="num">+14.35</td></tr>
  </tbody>
</table></div>
<p>To be plain: <b>S &gt; A &gt; B &gt; C did not hold perfectly in all five asset classes.</b> International and Korea equity stayed monotonic from S to C out of sample; US equity (+0.02%p) and commodities (+0.16%p) showed essentially no difference; bonds have a clearly weak C with S, A and B packed together. In the same test, a competing five-axis model (relative strength 32%, volume 24%, trend 24%, momentum 10%, value 10%) had an OOS average S−C of +2.87%p against +4.01%p for v8 TrendFlow variant A, which is why variant A was kept.</p>
<div class="callout info"><b>Leverage validation.</b> On the 60-day OOS horizon, US leveraged ETFs gave S 3.56% (bottom 10% −37.8%) · A 5.17% · B −2.56% · C −3.86% — S below A — while Korean leverage held order: S 22.86% &gt; A 9.32% &gt; B −4.52% &gt; C −5.43%. This is why leverage carries a tier-B cap and a separate 60-day settlement.</div>
<p>The limits are disclosed too: ① expense-ratio and dividend-yield metadata are as of 2026-12-29, so the value axis can carry look-ahead bias in historical tests; ② forward 120-day returns overlap, so the effective sample is small and no significance test was run; ③ both US and Korean equities spent most of the test in bull phases, so the ordering may differ in a bear market; ④ Korea has few valid names in Train, so monotonicity breaks more easily. With all of this, StockTier ETF presents tiers as a <b>quantitative reference position</b> only.</p>

<h2 id="universe">9. The universe — how US 120 and KR 60 were selected</h2>
<p>Scoring every listed ETF would make the board hard to search and compare. We kept an <b>elite 535</b> — the funds individual and institutional investors actually look for and trade most. Large net assets (AUM) and high average dollar volume led the screen, balanced by category quotas and recognisability.</p>
<ul>
  <li><b>Quantitative score</b>: per market, 0.5 × z(log AUM) + 0.5 × z(log 20-day average turnover) selects top candidates.</li>
  <li><b>Category quotas</b>: index, dividend, factor, sector, theme, international, bond, commodity and leverage are filled in balance, with caps on duplicate underlying indices or themes.</li>
  <li><b>Representativeness</b>: bellwethers such as SPY, VOO, QQQ, SCHD, JEPQ, TLT, GLD and TQQQ; Treasuries, corporate bonds, gold and oil; and Korea's KODEX 200, TIGER US S&amp;P 500, TIGER US Nasdaq 100 and TIGER US Dividend Dow Jones were effectively automatic inclusions.</li>
  <li><b>Coverage</b>: the 120 US funds cover 91.0% of the previous 250-name universe's AUM and 92.4% of its 20-day turnover; the 60 Korean funds cover 87.5% of AUM and 96.5% of turnover of the previous 100.</li>
</ul>
<div class="tiles">
  <div class="dtile"><div class="t-k">US 120</div><div class="t-v">120</div><div class="t-s">US equity 64 · international 16 · bonds 16 · commodities 10 · leverage 14</div></div>
  <div class="dtile"><div class="t-k">KR 60</div><div class="t-v">60</div><div class="t-s">Korea equity 39 · bonds &amp; cash 8 · commodities 5 · leverage 8</div></div>
</div>
<p>Nine markets are live — the US, Korea, Australia, Canada, Hong Kong, Europe, India, Japan and Taiwan (535 ETFs). Indonesia (ID) stays “soon” only because its ETF turnover is too small (even the top fund trades under US$1,000 a day).</p>

<h2 id="data">10. Data sources and updates</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>Item</th><th>Source</th></tr></thead>
  <tbody>
    <tr><td>US ETF daily OHLCV</td><td>Yahoo Finance Chart API daily bars — 250+ sessions, adjusted close and volume</td></tr>
    <tr><td>US expense ratio &amp; dividend yield</td><td>Yahoo Finance info — netExpenseRatio · dividendYield</td></tr>
    <tr><td>Korean ETF daily data, fee, yield</td><td>NAVER Finance integration API — daily chart · totalFee · dividendYieldTtm</td></tr>
    <tr><td>Market indices</td><td>S&amp;P 500 (^GSPC) · NASDAQ 100 (^NDX) · Dow Jones (^DJI) · Russell 2000 (^RUT) · PHLX Semiconductor (^SOX) · KOSPI · KOSDAQ</td></tr>
    <tr><td>Base date</td><td>The latest regular-session close in each market; on holidays the previous close date is kept.</td></tr>
    <tr><td>Update</td><td>After the close, a batch refreshes scores and track-record snapshots. The “updated” time on screen is when the batch finished.</td></tr>
  </tbody>
</table></div>
<p>The three volume features use actual volume and <code>close × volume</code>; trend, returns, RSI and volatility use the dividend-reinvested adjusted close series. Index grades apply the same three trend features (200-day position, 250-day position, 50&gt;200) and the same sigmoid to read the market's overall direction.</p>

<h2 id="limits">11. Limits and cautions</h2>
<ul>
  <li><b>Not a return forecast.</b> A tier is a relative position inside its asset class and promises nothing about future returns or price direction.</li>
  <li><b>Past performance does not guarantee future results.</b> Every number in the backtest and track record is a reference computed from past data.</li>
  <li><b>Data can lag or err.</b> Public APIs are collected automatically, so temporary delays or gaps are possible. Check exchange or issuer data before acting.</li>
  <li><b>Leveraged and inverse funds are high risk.</b> Volatility decay can deepen losses over time, and even a B-capped tier does not rule out losing the full investment.</li>
  <li><b>Not advice.</b> StockTier ETF is a non-advisory research and information service — not trading advice, investment advice, or tax or legal advice.</li>
</ul>

<h2 id="faq">12. Frequently asked questions</h2>
<div class="faq">
  <details><summary>Why do bond ETFs rarely get an S?</summary><div class="faq-a">The bond thresholds (S 65.84) are fixed absolute score cut-offs taken from the 15th percentile of the bond ETFs compared only with each other. Bond funds move little, so scores cluster and only the top 15% reach S. As of 2026-12-28 Korea bonds &amp; cash had no S and three A grades. A bond S means “strongest among bond ETFs”, not equity-like returns.</div></details>
  <details><summary>Why did a score change from yesterday?</summary><div class="faq-a">A new trading day brings new closes and volumes, which change the six feature z-scores and the final score. Thresholds stay fixed, but a score crossing a threshold changes the tier — the board's “tier movers” list shows exactly which ETFs moved versus the previous close.</div></details>
  <details><summary>Is a cheaper ETF always better?</summary><div class="faq-a">Expense ratio matters for cost and feeds the value axis (1.66% of the total), but trend and flow decide most of the score. A cheap ETF with a broken trend is C; a slightly pricier one with a strong trend and flow can rank high.</div></details>
  <details><summary>Why can't leveraged ETFs get S or A?</summary><div class="faq-a">Leveraged and inverse funds can score in S/A on the raw formula, but volatility decay and bottom-10% losses of −33% to −51% over 60 days cap the displayed tier at B. The raw grade and the cap are visible in the “Capped at tier B · B cap applied” badges.</div></details>
  <details><summary>Can I compare ETF tiers with stock tiers (StockTier Global)?</summary><div class="faq-a">No. The scoring lineage is the same v8 TrendFlow family, but ETF tiers use asset-class-specific frozen thresholds and z-statistics. Stock tiers are on <a href="/">StockTier Global</a>; the stock methodology is on the <a href="/methodology/">main site methodology</a>.</div></details>
  <details><summary>Why do track-record observations grow every day?</summary><div class="faq-a">Every trading day takes a snapshot for all 535 ETFs, adding 535 observations. Standard ETFs settle 120 trading days later and leverage after 60, so settled counts grow much more slowly than observations.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">Open the ETF tier board</a>
  <a href="/etf/track-record/">Track Record TRACKING</a>
  <a href="/etf/guides/">ETF Guides</a>
  <a href="/etf/glossary/">Glossary</a>
</div>
<p class="doc-foot-note">This document explains how StockTier ETF calculates its scores for information and education. It is not trading or investment advice. Formulas and thresholds reflect engine v8-trendflow-1.2-etf-A as of 2026-12-29.</p>
"""

# ===========================================================================
# JA
# ===========================================================================
METHODOLOGY["body"]["ja"] = '<a class="doc-crumb" href="/etf/">‹ ETFティアボード</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">METHODOLOGY</div>
  <h1>ETFティア算出方法論</h1>
  <p class="doc-lead">StockTier ETF は9か国535本のETF（9か国535本（米国120・韓国60・豪州50・カナダ50・香港30・欧州60・インド45・日本60・台湾60）・豪州50・カナダ50・香港30・欧州60・インド45・日本60・台湾60）を毎取引日、<b>同じ資産クラスの中で</b>同じルールで採点し S・A・B・C のティアを付けます。このページでは6つの TrendFlow ファクターの式から、補助3軸、資産クラス別の固定ティア境界、レバレッジの上限B、参考レンジ、実績の精算ルール、Train／OOS のバックテスト検証と限界までを公開します。</p>
  <div class="doc-meta">
    <span class="pill gold"><b>v8 TrendFlow 変形A · 95:5</b></span>
    <span class="pill">9 markets · 535</span>
    <span class="pill">ティア: 資産クラス内相対・固定境界</span>
    <span class="pill">更新 <b>2026-12-29</b></span>
  </div>
</div>
<div class="toc">
  <div class="toc-title">このページの内容</div>
  <ol>
    <li><a href="#why">なぜ資産クラスごとに採点するのか</a></li>
    <li><a href="#engine">6つのコア指標とスコア式</a></li>
    <li><a href="#aux">補助3軸（5%）— 相対強度・モメンタム・バリュー</a></li>
    <li><a href="#grades">ティア境界と本日の分布</a></li>
    <li><a href="#leverage">レバレッジ・インバースの上限B</a></li>
    <li><a href="#range">参考レンジの計算式</a></li>
    <li><a href="#track">実績 — 120取引日の単純保有</a></li>
    <li><a href="#backtest">バックテスト検証の根拠</a></li>
    <li><a href="#universe">ユニバース — US 120・KR 60 の選定基準</a></li>
    <li><a href="#data">データ出典と更新</a></li>
    <li><a href="#limits">限界と注意事項</a></li>
    <li><a href="#faq">よくある質問</a></li>
  </ol>
</div>

<h2 id="why">1. なぜ資産クラスの中で別々に採点するのか</h2>
<p>株式は利益成長やバリュエーション（P/E・P/B）で評価できますが、ETF は構造が違います。米国株ETF、債券ETF、金・原油ETF、レバレッジETF は収益の源泉も変動幅も根本的に異なります。債券ETFを米国株ETFと同じ列に並べて採点すると、債券型や短期国債型は強気相場でも株式型よりリターンが低く、<b>構造的にずっと C 評価</b>になります。原資産も同じで、株式と混ぜれば変動だけが大きく順位は低くなります。それでは「そのETFが良いか」ではなく「どの資産クラスか」を語っているだけです。</p>
<p>そこで StockTier ETF は<b>9つの資産クラス</b>に分けて採点します。米国は米国株（64）・海外株（16）・債券（16）・コモディティ（10）・レバレッジ/インバース（14）、韓国は韓国株（39）・債券/待機資金（8）・コモディティ（5）・レバレッジ/インバース（8）です。スコアは同じ資産クラスのETFと比較して計算し、ティアもそのクラス内の相対位置としてのみ読みます。「債券内の相対評価」「コモディティ変動性注意」などのバッジで明示します。</p>
<div class="callout warn"><b>資産クラスをまたいでティアを比べないでください。</b>債券の A が株式の A より安全・優秀という意味ではなく、株式の C が債券の S より劣るという意味でもありません。</div>
<p>各資産クラスにはベンチマークも別に置きます。米国株は SPY、海外株は ACWI、債券は AGG、コモディティは DBC、米国レバレッジは SPY。韓国は韓国株・レバレッジが KODEX 200（069500）、債券・待機が KODEX 国庫債3年（114260）、コモディティが ACE KRX金現物（411060）を基準に相対強度を計算します。</p>

<h2 id="engine">2. エンジン — v8 TrendFlow 変形A（95:5）の6指標とスコア式</h2>
<p>株式ティアボード（StockTier Global）と同じ <b>v8 TrendFlow</b> を ETF 向けに調整した<b>変形A（95:5）</b>を使います。スコアの95%は価格トレンド3指標と出来高・売買代金3指標が決め、残りの5%を相対強度・モメンタム・バリュー（信託報酬・配当利回り）が補います。10年検証で相対強度・トレンド・フローがリターンの大半を説明し、補助軸を5%だけ混ぜたときに勝率とリターンが最も安定しました。</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>区分</th><th>ファクター</th><th>定義</th></tr></thead>
  <tbody>
    <tr><td>トレンド</td><td><b>abv200</b></td><td>調整終値が200日移動平均の上か（1 または 0）</td></tr>
    <tr><td></td><td><b>pos250</b></td><td>直近250日の安値〜高値レンジ内での終値の位置（0〜100）</td></tr>
    <tr><td></td><td><b>a50</b></td><td>50日線が200日線の上か（1 または 0）</td></tr>
    <tr><td>フロー</td><td><b>vr5</b></td><td>5日平均出来高 ÷ 20日平均出来高</td></tr>
    <tr><td></td><td><b>tvt</b></td><td>直近5日平均売買代金（終値×出来高）÷ その前の20日平均売買代金</td></tr>
    <tr><td></td><td><b>dayvol</b></td><td>当日出来高 ÷ 直前20日平均出来高</td></tr>
  </tbody>
</table></div>
<p>各ファクターは資産クラスごとに<b>学習期間（2016〜2021）で固定した平均・標準偏差</b>で z スコア化します。出来高3指標は資産クラスの規模や相場で水準が大きく変わるため、まず<b>その日の同グループ中央値</b>で正規化してから z 化します。</p>
<div class="formula">z_f = clip( (x_f − μ_f) / σ_f , −2.5 , +2.5 )     (f = 6ファクター、μ・σ は資産クラス別 Train 固定値)
z̄   = 6つの z の平均
base = 100 × sigmoid(2.2 × z̄)
penalty = 8   (200日線の下 かつ 250日位置 30%以上60%未満のときのみ)
TrendFlow = clip(base − penalty, 0, 100)</div>
<p>200日線の下で250日位置が30〜60%の「空白地帯」に <b>−8点</b>が付くのは、トレンドは崩れていないが回復信号も出ていない曖昧な弱さを切り分けるためです。バックテストでこの位置のETFは以後120日間、平均を下回りました。</p>
<p>カードの<b>5大統合スコア</b>のバーはこの構造を可視化したものです。長期トレンド位置（47.5%）と出来高・売買代金の流れ（47.5%）が実質的なスコアの大半を占め、相対強度（1.67%）・モメンタム（1.67%）・バリュー（1.66%）は同じ大きさの0〜100点バーで表示されます。</p>

<h2 id="aux">3. 補助3軸（5%）— 相対強度・モメンタム・バリュー</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>軸</th><th>式</th><th>意味</th></tr></thead>
  <tbody>
    <tr><td><b>相対強度</b> (rs)</td><td>clip(50 + ((ex10 + ex20)/2) × 5, 0, 100)</td><td>同資産クラスのベンチマーク比、10日・20日リターンの超過（%p、調整終値）。+2%pで60点。</td></tr>
    <tr><td><b>モメンタム</b> (mom)</td><td>clip(RSI(14), 0, 100)</td><td>14日 RSI をそのまま0〜100点に使用。</td></tr>
    <tr><td><b>バリュー</b> (val)</td><td>0.5 × 信託報酬順位 + 0.5 × 配当利回り順位</td><td>同クラス内で信託報酬は安いほど、配当利回りは高いほど高得点。</td></tr>
  </tbody>
</table></div>
<div class="formula">aux = (rs + mom + val) / 3
最終スコア = clip(0.95 × TrendFlow + 0.05 × aux, 0, 100)   → 小数第1位に四捨五入</div>
<p>ETF には PER・PBR がありません。代わりに実際に払うコストと受け取る分配金が重要な情報です。信託報酬0.09%と0.75%のETFが同じリターンなら、前者は年0.66%p多く残ります。補助3軸全体の重みは5%なので、ティアを覆すことはなくても、僅差の方向を決め根拠をカードに示します。</p>

<h2 id="grades">4. ティア境界 — 資産クラス別の固定分位</h2>
<p>ティアは学習期間（2016〜2021）の分位から定めた固定境界と最終スコアを比べます。S以上なら S、A以上なら A、B以上なら B、それ未満は C です。境界を毎日再計算しないので、弱い日に昨日の A が B に落ちるドリフトは起きません。</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>資産クラス</th><th class="num">S以上</th><th class="num">A以上</th><th class="num">B以上</th><th>ベンチマーク</th></tr></thead>
  <tbody>
    <tr><td>米国株</td><td class="num">71.77</td><td class="num">59.44</td><td class="num">46.84</td><td>SPY</td></tr>
    <tr><td>海外株</td><td class="num">75.77</td><td class="num">59.75</td><td class="num">39.64</td><td>ACWI</td></tr>
    <tr><td>債券</td><td class="num">74.40</td><td class="num">59.60</td><td class="num">42.21</td><td>AGG</td></tr>
    <tr><td>コモディティ</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>DBC</td></tr>
    <tr><td>米国レバレッジ・インバース</td><td class="num">78.58</td><td class="num">59.94</td><td class="num">32.25</td><td>SPY</td></tr>
    <tr><td>韓国株</td><td class="num">72.04</td><td class="num">62.89</td><td class="num">38.64</td><td>KODEX 200</td></tr>
    <tr><td>韓国債券・待機</td><td class="num">65.84</td><td class="num">57.16</td><td class="num">50.79</td><td>KODEX 国庫債3年</td></tr>
    <tr><td>韓国コモディティ</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>ACE KRX金現物</td></tr>
    <tr><td>韓国レバレッジ・インバース</td><td class="num">77.34</td><td class="num">56.76</td><td class="num">30.18</td><td>KODEX 200</td></tr>
  </tbody>
</table></div>
<div class="callout info"><b>固定境界のため本日の分布は変わります。</b>境界は学習期間分布の15・35・65パーセンタイルから一度だけ定めた絶対スコアのカットオフで、本日の上位15%を選び直す方式ではありません。相場が弱い日は S・A に届く ETF が大きく減り C が最大の層になります — トレンドと出来高が全体に弱いとき、市場の60〜80%が C になるのは珍しくなく、不具合ではなく設計どおりの動作です。本日の分布と前日比の変動は<a href="/etf/">ETFティアボード</a>で確認できます。</div>

<h2 id="leverage">5. レバレッジ・インバース — 変動性減価と上限B</h2>
<p>レバレッジ・インバースETFは指数の日次変動を2〜3倍で追う設計のため、強いトレンドではスコアが高く出ます。しかし方向が転じると<b>変動性減価</b>で損失が指数を大きく上回ります。3倍ETFは指数が +10% の後 −9.09% で元(100)に戻っても、(1+0.30)×(1−0.273)=0.945 で <b>−5.5%</b>。2倍も (1+0.2)×(1−0.1818)=0.9818 で <b>−1.8%</b>です。レンジ相場が長引くほど累積します。</p>
<div class="formula">3倍の例: 指数 100 → +10% = 110 → −9.09% = 100 (元へ)
          3x ETF 100 → +30% = 130 → −27.3% = 94.5 (−5.5%)
2倍の例: 100 → +20% = 120 → −18.18% = 98.2 (−1.8%)</div>
<p>バックテストでもレバレッジの S 評価の下位10%損失は60取引日で −33〜−51% に達しました。そこで StockTier ETF はレバレッジ・インバース22本に二つのルールを置きます。①元スコアが S・A でも<b>表示ティアは最大 B</b>（「上限B評価・B上限適用」バッジ）、②実績の精算期間は一般ETFの120取引日ではなく<b>60取引日</b>です。</p>

<h2 id="range">6. 参考レンジ（レンジバー）の計算式</h2>
<p>詳細カードとスコアカードPNGの<b>参考レンジ</b>はボラティリティを可視化する補助指標です。下値参考・上値抵抗は ATR から、サポート参考帯は直近20日安値とボリンジャー下限から計算します。</p>
<div class="formula">band% = clip(2 × ATR(14)%, 2%, 12%)
下値参考 = 終値 × (1 − band%)    上値抵抗 = 終値 × (1 + band%)
          ↳ サポート参考帯の下限が下値参考より下にある場合、下値参考 = サポート参考帯の下限 × (1 − band%)
サポート帯 = 20日安値 〜 ボリンジャー下限（20日）
NOW ピン = レンジ内の現在値位置</div>
<p>レンジバーは<b>表示用の参考線</b>であり、実績の精算には使いません。固定 ±10%・±8% や ATR 倍率のバリアは株式型のリターンを60〜86%削り、債券型では83〜90%が満了で終わって実質意味がありませんでした。</p>

<h2 id="track">7. 実績 — 120取引日の単純保有（レバレッジ60日）</h2>
<p>実績（Track Record）は毎取引日の終値で全銘柄のティアを記録し、<b>単純保有（満了精算）</b>で検証する公開フォワード記録です。一般ETFは観察開始終値から120取引日後の調整終値まで、レバレッジ・インバースは60取引日後まで保有したと仮定します。</p>
<div class="formula">リターン(%) = (満了調整終値 ÷ 観察開始調整終値 − 1) × 100
勝率 = 満了リターン &gt; 0 の割合 / 下位10% = 下位10%観測の平均</div>
<p>調整終値（配当再投資）を使うため分配金が自動で含まれ、毎日のスナップショットは満期が重なる（重複観測）ため統計的に独立ではないことを実績ページに明記しています。進行中の観測は最新終値基準の評価損益を参考として表示します。</p>
<div class="callout warn"><b>現在の実績をそのまま読んでください。</b>2026-06-26 のシードから 2026-12-28 までの累積観測は 22,500件（満了 2,220件・進行 20,280件）。満了平均リターンは −11.24%、勝率 29.8% で、シード以降が調整局面だったことを示します。ティア別の満了平均は S −4.44%・A −12.70%・B −17.13%・C +0.39% で、半年ほどでは統計的な結論には早すぎます。記録は修正せず公開します。</div>

<h2 id="backtest">8. バックテスト検証 — Train と OOS の分離</h2>
<p>米国・韓国ETFの長期日足（米国 2015〜2026・韓国 〜2026-12、調整終値）で <b>Train（2016〜2021）</b>と <b>OOS（2022〜2026、2022年の下落相場を含む）</b>を分けて検証しました。境界と z 統計量は Train のみで決め、OOS で再適合はしていません。120日先のリターン（OOS）は次のとおりです。</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>資産クラス（OOS 120日）</th><th class="num">S</th><th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">S−C (%p)</th></tr></thead>
  <tbody>
    <tr><td>米国株</td><td class="num">6.27%</td><td class="num">7.18%</td><td class="num">6.76%</td><td class="num">6.25%</td><td class="num">+0.02</td></tr>
    <tr><td>海外株</td><td class="num">7.75%</td><td class="num">6.63%</td><td class="num">6.19%</td><td class="num">3.99%</td><td class="num">+3.77</td></tr>
    <tr><td>債券</td><td class="num">1.59%</td><td class="num">1.69%</td><td class="num">1.52%</td><td class="num">−0.18%</td><td class="num">+1.77</td></tr>
    <tr><td>コモディティ</td><td class="num">9.91%</td><td class="num">7.24%</td><td class="num">3.44%</td><td class="num">9.75%</td><td class="num">+0.16</td></tr>
    <tr><td>韓国株</td><td class="num">22.01%</td><td class="num">19.69%</td><td class="num">16.35%</td><td class="num">7.67%</td><td class="num">+14.35</td></tr>
  </tbody>
</table></div>
<p>正直に言えば<b>5つの資産クラスすべてで S&gt;A&gt;B&gt;C が完全に成立したわけではありません。</b>海外株と韓国株は OOS で単調を保ちましたが、米国株（+0.02%p）とコモディティ（+0.16%p）は実質差がなく、債券は C だけ明確に低く S・A・B が密集しています。同じ検証で5軸モデルの OOS 平均 S−C は +2.87%p、v8 TrendFlow 変形A は +4.01%p でした。</p>
<div class="callout info"><b>レバレッジの検証。</b>60日 OOS で米国レバレッジは S 3.56%（下位10% −37.8%）・A 5.17%・B −2.56%・C −3.86% と S が A を下回り、韓国レバレッジは S 22.86% &gt; A 9.32% &gt; B −4.52% &gt; C −5.43% でした。これが上限Bと60日精算を別に置く根拠です。</div>
<p>限界も公開します。①信託報酬・配当のメタは 2026-12-29 時点値で過去検証に後読みバイアスがあり得る、②120日先リターンが重複するため有効標本が小さく有意性検定は未実施、③米国・韓国とも検証期間の多くが強気相場で、弱気相場では順序が変わり得る、④韓国は Train の有効銘柄が少なく単調性が崩れやすい。</p>

<h2 id="universe">9. ユニバース — US 120・KR 60 の選定基準</h2>
<p>上場ETFをすべて載せると探しにくく比べにくくなります。そこで個人・機関が実際に最も探し取引する<b>精鋭535本</b>だけを残しました。純資産（AUM）が大きく平均売買代金が多いETFを中心に、カテゴリの均衡と代表性を加味しています。</p>
<ul>
  <li><b>定量スコア</b>: 市場別に 0.5 × z(log AUM) + 0.5 × z(log 20日平均売買代金) で上位候補を選びます。</li>
  <li><b>カテゴリ枠</b>: 指数・配当・ファクター・セクター・テーマ・海外指数・債券・コモディティ・レバレッジを均衡させ、同じ指数・テーマの重複に上限を置きます。</li>
  <li><b>代表性</b>: SPY・VOO・QQQ・SCHD・JEPQ・TLT・GLD・TQQQ など、韓国の KODEX 200・TIGER 米国S&amp;P500・TIGER 米国ナスダック100・TIGER 米国配当ダウジョーンズなどは実質自動的に含めました。</li>
  <li><b>カバレッジ</b>: 米国120本は従来250本の純資産91.0%・売買代金92.4%、韓国60本は従来100本の純資産87.5%・売買代金96.5%をカバーします。</li>
</ul>
<div class="tiles">
  <div class="dtile"><div class="t-k">US 120</div><div class="t-v">120</div><div class="t-s">米国株 64 · 海外株 16 · 債券 16 · コモディティ 10 · レバレッジ 14</div></div>
  <div class="dtile"><div class="t-k">KR 60</div><div class="t-v">60</div><div class="t-s">韓国株 39 · 債券・待機 8 · コモディティ 5 · レバレッジ 8</div></div>
</div>
<p>米国・韓国・豪州・カナダ・香港・欧州・インド・日本・台湾の9か国535本を有効化しました。インドネシア（ID）のみ流動性不足のため国タブに「準備中」として表示しています。</p>

<h2 id="data">10. データ出典と更新</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>項目</th><th>出典</th></tr></thead>
  <tbody>
    <tr><td>米国ETF 日足（OHLCV）</td><td>Yahoo Finance Chart API 日足 — 250取引日以上、調整終値・出来高</td></tr>
    <tr><td>米国 信託報酬・配当利回り</td><td>Yahoo Finance info — netExpenseRatio · dividendYield</td></tr>
    <tr><td>韓国ETF 日足・信託報酬・配当</td><td>NAVER 証券 統合API — 日足チャート · totalFee · dividendYieldTtm</td></tr>
    <tr><td>市場指数</td><td>S&amp;P 500・NASDAQ 100・Dow Jones・Russell 2000・PHLX 半導体・KOSPI・KOSDAQ</td></tr>
    <tr><td>基準日</td><td>各市場の最新通常取引終値。休場日は直前の終値日を維持します。</td></tr>
    <tr><td>更新</td><td>取引終了後のバッチでスコアと実績スナップショットを更新。画面の「更新」時刻はバッチ完了時刻です。</td></tr>
  </tbody>
</table></div>
<p>出来高3指標は実出来高と <code>終値 × 出来高</code>、トレンド・リターン・RSI・ボラティリティは配当再投資の調整終値系列で計算します。指数ティアは同じ3つのトレンド指標に同じシグモイド式を適用しています。</p>

<h2 id="limits">11. 限界と注意事項</h2>
<ul>
  <li><b>絶対リターンの予測ではありません。</b>ティアは同じ資産クラス内の相対位置であり、将来のリターンや価格の方向を約束しません。</li>
  <li><b>過去の成果は将来を保証しません。</b>バックテスト・実績の数値はすべて過去データによる参考値です。</li>
  <li><b>データの遅延・誤り。</b>公開APIを自動収集するため一時的な遅延や欠損があり得ます。判断前に取引所・運用会社の公式情報を確認してください。</li>
  <li><b>レバレッジ・インバースは高リスク。</b>変動性減価で長期保有の損失が拡大し、上限Bでも元本全額を失う可能性があります。</li>
  <li><b>助言ではありません。</b>StockTier ETF は非助言の研究・情報サービスであり、売買推奨・投資助言・税務・法務助言ではありません。</li>
</ul>

<h2 id="faq">12. よくある質問</h2>
<div class="faq">
  <details><summary>債券ETFに S がほとんどないのはなぜ？</summary><div class="faq-a">債券の境界（S 65.84）は債券同士の学習分布から出た値です。債券は変動が小さくスコアが一か所に集まり、上位15%だけが S になります。2026-12-28 の韓国債券・待機は S なし・A 3本でした。債券の S は「債券内で最も強い」という意味です。</div></details>
  <details><summary>昨日とスコアが変わるのはなぜ？</summary><div class="faq-a">取引日が変わると終値・出来高が変わり、6指標の z スコアと最終スコアが変わります。境界自体は固定ですが、スコアが境界をまたぐとティアが変わります。「ティア変動」は前日終値比で変わったETFを示します。</div></details>
  <details><summary>信託報酬が安いETFが常に有利？</summary><div class="faq-a">信託報酬はバリュー軸（全体の1.66%）とコスト管理に重要ですが、ティアの大半はトレンドと出来高の流れが決めます。安くてもトレンドが崩れたETFは C、やや高くても流れが強ければ高いティアになります。</div></details>
  <details><summary>レバレッジETFが S・A になれない理由は？</summary><div class="faq-a">元スコアでは S・A に届いても、変動性減価と60日基準の下位10%損失 −33〜−51% のため表示ティアを最大 B に制限します。元評価と上限制限は「上限B評価・B上限適用」バッジで確認できます。</div></details>
  <details><summary>株式のティア（StockTier Global）と比べられますか？</summary><div class="faq-a">いいえ。点数系列は同じ v8 TrendFlow 系ですが、ETF のティアは資産クラス別に固定した境界と z 統計量を使う相対位置です。株式は<a href="/">StockTier Global</a>、株式の方法論は<a href="/methodology/">本サイトの方法論</a>をご覧ください。</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETFティアボードを見る</a>
  <a href="/etf/track-record/">実績 追跡中</a>
  <a href="/etf/guides/">ETFガイド</a>
  <a href="/etf/glossary/">用語集</a>
</div>
<p class="doc-foot-note">本ドキュメントは StockTier ETF の算出方法を説明する情報・教育資料であり、売買推奨・投資助言ではありません。数式・境界値は 2026-12-29 時点のエンジン（v8-trendflow-1.2-etf-A）設定です。</p>
"""

# ===========================================================================
# ZH
# ===========================================================================
METHODOLOGY["body"]["zh"] = '<a class="doc-crumb" href="/etf/">‹ ETF分级看板</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">METHODOLOGY</div>
  <h1>ETF 分级计算方法</h1>
  <p class="doc-lead">StockTier ETF 每个交易日用同一套规则，在<b>各自资产类别内部</b>为 535 只 ETF（九国 535 只（美国 120、韩国 60、澳大利亚 50、加拿大 50、香港 30、欧洲 60、印度 45、日本 60、台湾 60））打分并给出 S·A·B·C 分级。本页公开完整方法：六大 TrendFlow 因子与评分公式、5% 辅助三轴、按资产类别冻结的分级门槛、杠杆最高 B 级上限、参考区间公式、战绩结算规则，以及训练/样本外回测证据与局限。</p>
  <div class="doc-meta">
    <span class="pill gold"><b>v8 TrendFlow 变体A · 95:5</b></span>
    <span class="pill">9 markets · 535</span>
    <span class="pill">分级：资产类别内相对 · 固定门槛</span>
    <span class="pill">更新 <b>2026-12-29</b></span>
  </div>
</div>
<div class="toc">
  <div class="toc-title">本页内容</div>
  <ol>
    <li><a href="#why">为何按资产类别分别打分</a></li>
    <li><a href="#engine">六大核心因子与评分公式</a></li>
    <li><a href="#aux">5% 辅助三轴：相对强度·动量·估值</a></li>
    <li><a href="#grades">分级门槛与今日分布</a></li>
    <li><a href="#leverage">杠杆·反向 ETF 的 B 级上限</a></li>
    <li><a href="#range">参考区间公式</a></li>
    <li><a href="#track">战绩 — 120 个交易日简单持有</a></li>
    <li><a href="#backtest">回测验证证据</a></li>
    <li><a href="#universe">标的池 — 9 markets · 535 筛选标准</a></li>
    <li><a href="#data">数据来源与更新</a></li>
    <li><a href="#limits">局限与注意事项</a></li>
    <li><a href="#faq">常见问题</a></li>
  </ol>
</div>

<h2 id="why">1. 为何按资产类别分别打分</h2>
<p>股票可以用盈利增长和估值（P/E、P/B）评级，ETF 的结构完全不同。美股 ETF、债券 ETF、黄金原油 ETF 与杠杆 ETF 的收益来源和波动幅度根本不同。把债券 ETF 和美国股票 ETF 放在同一行打分会怎样？债券型和短债型即使在大牛市中收益也低于股票型，会<b>结构性地长期成为 C 级</b>。商品型同样如此，与股票混排只会显得波动大而排名低。这样的分级描述的是“属于哪个资产类别”，而不是“这只 ETF 好不好”。</p>
<p>因此 StockTier ETF 将 <b>9 个资产类别</b>分开打分：美国市场为美国股票（64）、海外股票（16）、债券（16）、商品（10）、杠杆·反向（14）；韩国市场为韩国股票（39）、债券·现金（8）、商品（5）、杠杆·反向（8）。评分只与同一资产类别的 ETF 比较，分级也只解读为该类别内部的相对位置。卡片上用“债券内相对评级”“商品波动注意”等标签明确提示。</p>
<div class="callout warn"><b>不要跨资产类别比较分级。</b>债券 A 并不意味着比股票 A 更安全或更好，股票 C 也不意味着不如债券 S。分级只是各自类别内部的排序。</div>
<p>每个资产类别还有各自的基准：美国股票用 SPY，海外股票用 ACWI，债券用 AGG，商品用 DBC，美国杠杆用 SPY。韩国股票与杠杆以 KODEX 200（069500）、债券·现金以 KODEX 国库券3年（114260）、商品以 ACE KRX 金现货（411060）作为相对强度的基准。</p>

<h2 id="engine">2. 引擎 — v8 TrendFlow 变体A（95:5）六大指标与公式</h2>
<p>采用与股票看板（StockTier Global）相同的 <b>v8 TrendFlow</b> 引擎，并按 ETF 调整为<b>变体A（95:5）</b>。评分的 95% 由三个价格趋势因子和三个成交量·成交额因子决定，其余 5% 由相对强度、动量与估值（费率、股息率）补充。十年验证中，相对强度、趋势与量能解释了大部分收益差异，辅助轴只混入 5% 时胜率与收益最稳定。</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>类别</th><th>因子</th><th>定义</th></tr></thead>
  <tbody>
    <tr><td>趋势</td><td><b>abv200</b></td><td>调整收盘价是否位于 200 日均线上方（1 或 0）</td></tr>
    <tr><td></td><td><b>pos250</b></td><td>收盘价在最近 250 日高低区间中的位置（0~100）</td></tr>
    <tr><td></td><td><b>a50</b></td><td>50 日均线是否位于 200 日均线上方（1 或 0）</td></tr>
    <tr><td>量能</td><td><b>vr5</b></td><td>5 日平均成交量 ÷ 20 日平均成交量</td></tr>
    <tr><td></td><td><b>tvt</b></td><td>最近 5 日平均成交额（收盘价×成交量）÷ 此前 20 日平均成交额</td></tr>
    <tr><td></td><td><b>dayvol</b></td><td>当日成交量 ÷ 前 20 日平均成交量</td></tr>
  </tbody>
</table></div>
<p>每个因子用该资产类别<b>在训练期（2016–2021）冻结的均值与标准差</b>换算为 z 分。三个成交量因子在不同资产类别和行情下绝对水平差异很大，因此先除以<b>当日同组中位数</b>归一化，再计算 z 分。</p>
<div class="formula">z_f = clip( (x_f − μ_f) / σ_f , −2.5 , +2.5 )     (f = 六个因子，μ·σ 为各类别 Train 冻结值)
z̄   = 六个 z 的平均
base = 100 × sigmoid(2.2 × z̄)
penalty = 8   (仅在 200 日线下方且 250 日位置 ≥30% 且 &lt;60% 时)
TrendFlow = clip(base − penalty, 0, 100)</div>
<p>为何在 200 日线下方且 250 日区间位置 30~60% 时扣 <b>−8 分</b>？这是趋势尚未跌破、又未出现恢复信号的“空白地带”。回测中处于该位置的 ETF 随后 120 日表现低于平均，因此设立该罚分来区分模糊的弱势区间。</p>
<p>卡片上的<b>五大综合评分</b>条把这一结构可视化：长期趋势位置（47.5%）与成交量·成交额流向（47.5%）占实质评分的大部分，相对强度（1.67%）、动量（1.67%）、估值（1.66%）以同样大小的 0~100 分条显示。五条合一得到最终分数，再与各类别固定门槛比较得出 S·A·B·C。</p>

<h2 id="aux">3. 5% 辅助三轴 — 相对强度、动量、估值</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>轴</th><th>公式</th><th>含义</th></tr></thead>
  <tbody>
    <tr><td><b>相对强度</b> (rs)</td><td>clip(50 + ((ex10 + ex20)/2) × 5, 0, 100)</td><td>相对同类基准的 10 日、20 日超额收益（%p，调整收盘价）。超额 +2%p 得 60 分。</td></tr>
    <tr><td><b>动量</b> (mom)</td><td>clip(RSI(14), 0, 100)</td><td>14 日 RSI 直接作为 0~100 分。</td></tr>
    <tr><td><b>估值</b> (val)</td><td>0.5 × 费率排名分 + 0.5 × 股息率排名分</td><td>同类中费率越低、股息率越高得分越高。</td></tr>
  </tbody>
</table></div>
<div class="formula">aux = (rs + mom + val) / 3
最终分数 = clip(0.95 × TrendFlow + 0.05 × aux, 0, 100)   → 四舍五入至一位小数</div>
<p>ETF 没有 P/E、P/B。投资者真正支付的费用与收到的现金分配才是关键信息。费率 0.09% 与 0.75% 的两只 ETF 若总收益相同，前者每年多留 0.66%p。辅助三轴合计权重 5%，无法单独推翻分级，但能决定接近门槛时的方向并在卡片展示依据。</p>

<h2 id="grades">4. 分级门槛 — 按资产类别冻结的分位数</h2>
<p>分级把最终分数与按各类别<b>训练期（2016–2021）分位数</b>设定的固定门槛比较：不低于 S 门槛为 S，不低于 A 为 A，不低于 B 为 B，否则为 C。门槛每天不重新计算，避免行情弱一天就把昨日 A 降为 B 的门槛漂移。</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>资产类别</th><th class="num">S ≥</th><th class="num">A ≥</th><th class="num">B ≥</th><th>基准</th></tr></thead>
  <tbody>
    <tr><td>美国股票</td><td class="num">71.77</td><td class="num">59.44</td><td class="num">46.84</td><td>SPY</td></tr>
    <tr><td>海外股票</td><td class="num">75.77</td><td class="num">59.75</td><td class="num">39.64</td><td>ACWI</td></tr>
    <tr><td>债券</td><td class="num">74.40</td><td class="num">59.60</td><td class="num">42.21</td><td>AGG</td></tr>
    <tr><td>商品</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>DBC</td></tr>
    <tr><td>美国杠杆·反向</td><td class="num">78.58</td><td class="num">59.94</td><td class="num">32.25</td><td>SPY</td></tr>
    <tr><td>韩国股票</td><td class="num">72.04</td><td class="num">62.89</td><td class="num">38.64</td><td>KODEX 200</td></tr>
    <tr><td>韩国债券·现金</td><td class="num">65.84</td><td class="num">57.16</td><td class="num">50.79</td><td>KODEX 国库券3年</td></tr>
    <tr><td>韩国商品</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>ACE KRX 金现货</td></tr>
    <tr><td>韩国杠杆·反向</td><td class="num">77.34</td><td class="num">56.76</td><td class="num">30.18</td><td>KODEX 200</td></tr>
  </tbody>
</table></div>
<div class="callout info"><b>门槛固定，因此当日分布会变化。</b>门槛取自训练期分布的 15·35·65 百分位并一次固定，并非每天重选当日前 15%。行情走弱时达到 S·A 门槛的 ETF 大幅减少，C 成为最大的一组——趋势与成交量普遍偏弱时，市场有 60–80% 为 C 并不罕见，这是规则按设计运行，而非数据错误。各级门槛按资产类别分别设定，跨资产类别不可直接比较。今日分布与前日变动见<a href="/etf/">ETF 分级看板</a>。</div>

<h2 id="leverage">5. 杠杆·反向 ETF — 波动损耗与 B 级上限</h2>
<p>杠杆·反向 ETF 旨在追踪指数日涨跌的 2~3 倍，趋势强时分数会很高。但方向一旦转向，<b>波动损耗</b>会让亏损远大于指数。3 倍 ETF 在指数先 +10% 再 −9.09% 回到原点（100）时，净值为 (1+0.30)×(1−0.273)=0.945，即 <b>−5.5%</b>；2 倍为 (1+0.2)×(1−0.1818)=0.9818，即 <b>−1.8%</b>。横盘越久，损耗累积越多。</p>
<div class="formula">3 倍示例：指数 100 → +10% = 110 → −9.09% = 100（回到原点）
            3x ETF 100 → +30% = 130 → −27.3% = 94.5（−5.5%）
2 倍示例：100 → +20% = 120 → −18.18% = 98.2（−1.8%）</div>
<p>回测中，杠杆 ETF 的 S 级在 60 个交易日的后 10% 平均亏损达 −33%~−51%。因此 StockTier ETF 对 22 只杠杆·反向基金设置两条规则：①原始分数即便达到 S·A，<b>显示分级最高为 B</b>（“最高B级上限 · 应用B上限”标签）；②战绩结算期改为 <b>60 个交易日</b>，而非普通 ETF 的 120 日。</p>

<h2 id="range">6. 参考区间公式</h2>
<p>详情卡片与 1080×1350 记分卡 PNG 上的<b>参考区间</b>是波动率的可视化辅助。下行参考与上方阻力由 ATR 计算，支撑参考区取最近 20 日最低价与布林带下轨。</p>
<div class="formula">band% = clip(2 × ATR(14)%, 2%, 12%)
下行参考 = 收盘价 × (1 − band%)    上方阻力 = 收盘价 × (1 + band%)
          ↳ 若支撑参考区下沿低于下行参考线，下行参考 = 支撑参考区下沿 × (1 − band%)
支撑参考区 = 20 日最低价 ~ 布林带下轨（20 日）
NOW 指针 = 收盘价在区间内的位置</div>
<p>区间条只是<b>展示参考</b>，不用于战绩结算。回测中固定 ±10%、±8% 或 ATR 倍数屏障把股票类收益削减了 60%~86%，债券类 83%~90% 直接到期，几乎失去意义。</p>

<h2 id="track">7. 战绩 — 120 个交易日简单持有（杠杆 60 日）</h2>
<p>战绩（Track Record）是公开的前瞻记录：每个交易日收盘为全部 ETF 记录分级快照，并以<b>简单持有到期结算</b>验证。普通 ETF 从观察起点收盘持有 120 个交易日至调整收盘价，杠杆·反向持有 60 个交易日。</p>
<div class="formula">收益(%) = (到期调整收盘价 ÷ 观察起点调整收盘价 − 1) × 100
胜率 = 到期收益 &gt; 0 的占比 / 后 10% = 最弱 10% 观测的平均</div>
<p>调整收盘价已计入股息再投资，观察起点与到期价格采用同一收盘口径。每日快照的到期日相互重叠，统计上不独立，战绩页面已明确说明。进行中的观测以最新收盘价浮动盈亏作参考。</p>
<div class="callout warn"><b>请如实解读当前战绩。</b>种子日 2026-06-26 至 2026-12-28 累计观测 22,500 条（到期 2,220 · 进行 20,280）。到期平均收益 −11.24%，胜率 29.8%，说明种子期整体处于调整阶段。各级到期平均：S −4.44%、A −12.70%、B −17.13%、C +0.39%——半年时间尚不足以得统计结论。记录不做修改，原样公开。</div>

<h2 id="backtest">8. 回测验证 — 训练与样本外分离</h2>
<p>使用美国与韩国 ETF 的长期日线（美国 2015–2026、韩国至 2026-12，调整收盘价），划分为 <b>Train（2016–2021）</b>与 <b>OOS（2022–2026，含 2022 年下跌）</b>。门槛与 z 统计量只在 Train 确定，在 OOS 不再拟合。OOS 120 日前瞻收益如下：</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>资产类别（OOS 120 日）</th><th class="num">S</th><th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">S−C (%p)</th></tr></thead>
  <tbody>
    <tr><td>美国股票</td><td class="num">6.27%</td><td class="num">7.18%</td><td class="num">6.76%</td><td class="num">6.25%</td><td class="num">+0.02</td></tr>
    <tr><td>海外股票</td><td class="num">7.75%</td><td class="num">6.63%</td><td class="num">6.19%</td><td class="num">3.99%</td><td class="num">+3.77</td></tr>
    <tr><td>债券</td><td class="num">1.59%</td><td class="num">1.69%</td><td class="num">1.52%</td><td class="num">−0.18%</td><td class="num">+1.77</td></tr>
    <tr><td>商品</td><td class="num">9.91%</td><td class="num">7.24%</td><td class="num">3.44%</td><td class="num">9.75%</td><td class="num">+0.16</td></tr>
    <tr><td>韩国股票</td><td class="num">22.01%</td><td class="num">19.69%</td><td class="num">16.35%</td><td class="num">7.67%</td><td class="num">+14.35</td></tr>
  </tbody>
</table></div>
<p>坦率地说，<b>五个资产类别并非全部满足 S&gt;A&gt;B&gt;C。</b>海外股票与韩国股票在 OOS 保持单调；美国股票（+0.02%p）与商品（+0.16%p）几乎没有差异；债券只有 C 明显偏低，S·A·B 挤在一起。同一测试中，五轴模型的 OOS 平均 S−C 为 +2.87%p，v8 TrendFlow 变体A 为 +4.01%p。</p>
<div class="callout info"><b>杠杆验证。</b>60 日 OOS 中，美国杠杆 S 3.56%（后 10% −37.8%）· A 5.17% · B −2.56% · C −3.86%，S 低于 A；韩国杠杆 S 22.86% &gt; A 9.32% &gt; B −4.52% &gt; C −5.43%。这正是对杠杆设置 B 级上限与 60 日结算的依据。</div>
<p>局限同样公开：①费率与股息元数据为 2026-12-29 时点值，历史检验可能存在前视偏差；②120 日前瞻收益重叠导致有效样本小，未做显著性检验；③美韩验证期多为牛市，熊市排序可能不同；④韩国 Train 有效标的小，单调性更易打破。</p>

<h2 id="universe">9. 标的池 — 9 markets · 535 筛选标准</h2>
<p>把全部上市 ETF 都放进来会难以查找与比较，因此只保留个人与机构实际最常查找和交易的<b>精选 535 只</b>。以净资产（AUM）大、日均成交额高的 ETF 为主，兼顾类别均衡与代表性。</p>
<ul>
  <li><b>定量评分</b>：按市场计算 0.5 × z(log AUM) + 0.5 × z(log 20 日平均成交额) 选出候选。</li>
  <li><b>类别配额</b>：指数、股息、因子、行业、主题、海外指数、债券、商品、杠杆均衡配置，对重复底层指数或主题设置上限。</li>
  <li><b>代表性</b>：SPY、VOO、QQQ、SCHD、JEPQ、TLT、GLD、TQQQ 等，以及韩国 KODEX 200、TIGER 美国S&amp;P500、TIGER 美国纳斯达克100、TIGER 美国股息道琼斯等基本自动纳入。</li>
  <li><b>覆盖率</b>：美国 120 只覆盖原 250 只净资产的 91.0%、成交额的 92.4%；韩国 60 只覆盖原 100 只净资产的 87.5%、成交额的 96.5%。</li>
</ul>
<div class="tiles">
  <div class="dtile"><div class="t-k">US 120</div><div class="t-v">120</div><div class="t-s">美国股票 64 · 海外股票 16 · 债券 16 · 商品 10 · 杠杆 14</div></div>
  <div class="dtile"><div class="t-k">KR 60</div><div class="t-v">60</div><div class="t-s">韩国股票 39 · 债券·现金 8 · 商品 5 · 杠杆 8</div></div>
</div>
<p>美国、韩国、澳大利亚、加拿大、香港、欧洲、印度、日本、台湾九个市场共 535 只 ETF 已启用；仅印度尼西亚（ID）因流动性不足在国家标签中保留“即将上线”。</p>

<h2 id="data">10. 数据来源与更新</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>项目</th><th>来源</th></tr></thead>
  <tbody>
    <tr><td>美国 ETF 日线（OHLCV）</td><td>Yahoo Finance Chart API 日线 — 250 个交易日以上，调整收盘价与成交量</td></tr>
    <tr><td>美国费率·股息率</td><td>Yahoo Finance info — netExpenseRatio · dividendYield</td></tr>
    <tr><td>韩国 ETF 日线·费率·股息</td><td>NAVER 证券综合 API — 日线图 · totalFee · dividendYieldTtm</td></tr>
    <tr><td>市场指数</td><td>S&amp;P 500 · NASDAQ 100 · Dow Jones · Russell 2000 · PHLX 半导体 · KOSPI · KOSDAQ</td></tr>
    <tr><td>基准日</td><td>各市场最新常规交易收盘价；休市日沿用前一收盘日。</td></tr>
    <tr><td>更新</td><td>收盘后批处理刷新评分与战绩快照；画面上的“更新”时刻为批处理完成时间。</td></tr>
  </tbody>
</table></div>
<p>三个成交量指标使用实际成交量与 <code>收盘价 × 成交量</code>；趋势、收益、RSI 与波动率使用股息再投资的调整收盘价序列。指数分级同样采用三个趋势指标与同一 sigmoid 公式。</p>

<h2 id="limits">11. 局限与注意事项</h2>
<ul>
  <li><b>不是绝对收益预测。</b>分级是同一资产类别内的相对位置，不承诺未来收益或价格方向。</li>
  <li><b>过往表现不代表未来。</b>回测与战绩数字均为基于历史数据的参考值。</li>
  <li><b>数据可能延迟或出错。</b>公开 API 自动采集，可能出现临时延迟或缺失；决策前请核对交易所或发行方官方资料。</li>
  <li><b>杠杆·反向风险高。</b>波动损耗会扩大长期损失，即使最高 B 级也不排除本金全部损失的可能。</li>
  <li><b>不构成建议。</b>StockTier ETF 是非顾问型研究与信息服务，不构成买卖建议、投资建议或税务、法律建议。</li>
</ul>

<h2 id="faq">12. 常见问题</h2>
<div class="faq">
  <details><summary>为何债券 ETF 几乎拿不到 S？</summary><div class="faq-a">债券门槛（S 65.84）来自债券类内部训练分布。债券波动小、分数集中，只有前 15% 达到 S。截至 2026-12-28 韩国债券·现金无 S、有 3 只 A。债券 S 只意味着“债券类中最强”。</div></details>
  <details><summary>为何昨天的分数会变？</summary><div class="faq-a">交易日变化带来新的收盘价与成交量，六个因子的 z 分与最终分数随之变化。门槛本身固定，分数穿越门槛时分级改变；看板的“分级变动”显示较前收盘时分級变化的 ETF。</div></details>
  <details><summary>费率越低越有利吗？</summary><div class="faq-a">费率影响估值轴（占 1.66%）与成本管理，但分级主要由趋势与量能决定。费率高一点但趋势强的 ETF 仍可获高分，费率低但趋势破位的 ETF 会成为 C。</div></details>
  <details><summary>杠杆 ETF 为何拿不到 S·A？</summary><div class="faq-a">原始分数可能达到 S·A，但波动损耗与 60 日后 10% 的 −33%~−51% 损失使显示分级最高为 B。原始评级与是否应用上限可在“最高B级上限·应用B上限”标签中查看。</div></details>
  <details><summary>可以和股票分级（StockTier Global）比较吗？</summary><div class="faq-a">不可以。评分同属 v8 TrendFlow 系列，但 ETF 分级使用按资产类别固定的门槛与 z 统计量。股票看板见 <a href="/">StockTier Global</a>，股票方法论见<a href="/methodology/">主站方法论</a>。</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">查看 ETF 分级看板</a>
  <a href="/etf/track-record/">战绩 追踪中</a>
  <a href="/etf/guides/">ETF 指南</a>
  <a href="/etf/glossary/">词典</a>
</div>
<p class="doc-foot-note">本文档用于说明 StockTier ETF 的计算方式，仅供信息与教育参考，不构成买卖建议或投资建议。公式与门槛值为 2026-12-29 引擎（v8-trendflow-1.2-etf-A）设定。</p>
"""

# ===========================================================================
# ID
# ===========================================================================
METHODOLOGY["body"]["id"] = '<a class="doc-crumb" href="/etf/">‹ Papan tier ETF</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">METHODOLOGY</div>
  <h1>Metodologi Tier ETF</h1>
  <p class="doc-lead">StockTier ETF menilai 535 ETF — 535 ETF di sembilan pasar (120 AS, 60 Korea, 50 Australia, 50 Kanada, 30 Hong Kong, 60 Eropa, 45 India, 60 Jepang, 60 Taiwan) — setiap hari bursa dengan aturan yang sama <b>di dalam kelas asetnya masing-masing</b>, lalu memberi tier S, A, B, atau C. Halaman ini membuka seluruh metodenya: rumus skor enam fitur TrendFlow, lapisan tambahan 5%, batas tier tetap per kelas aset, batas B untuk leverage, bilah rentang referensi, penyelesaian rekam jejak, serta bukti backtest train/out-of-sample beserta keterbatasannya.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>v8 TrendFlow varian A · 95:5</b></span>
    <span class="pill">9 markets · 535</span>
    <span class="pill">Tier: relatif kelas aset · batas tetap</span>
    <span class="pill">Diperbarui <b>2026-12-29</b></span>
  </div>
</div>
<div class="toc">
  <div class="toc-title">Di halaman ini</div>
  <ol>
    <li><a href="#why">Mengapa dinilai di dalam kelas aset</a></li>
    <li><a href="#engine">Enam fitur inti dan rumus skor</a></li>
    <li><a href="#aux">Lapisan tambahan 5%: RS, momentum, valuasi</a></li>
    <li><a href="#grades">Batas tier dan distribusi hari ini</a></li>
    <li><a href="#leverage">ETF leverage &amp; inverse: batas tier B</a></li>
    <li><a href="#range">Bilah rentang referensi</a></li>
    <li><a href="#track">Rekam jejak: hold sederhana 120 hari</a></li>
    <li><a href="#backtest">Bukti backtest</a></li>
    <li><a href="#universe">Universe: cara US 120 dan KR 60 dipilih</a></li>
    <li><a href="#data">Sumber data dan pembaruan</a></li>
    <li><a href="#limits">Keterbatasan dan peringatan</a></li>
    <li><a href="#faq">Pertanyaan umum</a></li>
  </ol>
</div>

<h2 id="why">1. Mengapa ETF dinilai terpisah di dalam kelas asetnya</h2>
<p>Saham dapat dinilai dari pertumbuhan laba dan valuasi (P/E, P/B). ETF strukturnya berbeda: ETF saham AS, ETF obligasi, ETF emas atau minyak, dan ETF leverage memperoleh return dari sumber yang fundamental berbeda dengan volatilitas yang jauh berbeda. Jika ETF obligasi disejajarkan dengan ETF saham AS, apa yang terjadi? ETF obligasi dan surat utang jangka pendek tetap lebih rendah return-nya bahkan di pasar naik, sehingga <b>secara struktural selalu menjadi tier C</b>. ETF komoditas pun begitu: dicampur dengan saham hanya tampak volatil tanpa peringkat bagus. Tier seperti itu menjelaskan kelas asetnya, bukan kualitas dananya.</p>
<p>Karena itu StockTier ETF menilai <b>sembilan kelas aset</b> terpisah: pasar AS — saham AS (64), saham internasional (16), obligasi (16), komoditas (10), leverage &amp; inverse (14); pasar Korea — saham Korea (39), obligasi &amp; kas (8), komoditas (5), leverage &amp; inverse (8). Skor dibandingkan dengan ETF lain di kelas yang sama, dan tier hanya dibaca sebagai posisi relatif di kelas itu. Kartu menandainya dengan lencana seperti <b>Relatif kelas aset</b> dan <b>Risiko komoditas</b>.</p>
<div class="callout warn"><b>Jangan membandingkan tier lintas kelas aset.</b> Obligasi A bukan berarti lebih aman atau lebih baik daripada saham A, dan saham C bukan berarti lebih buruk daripada obligasi S. Tier hanyalah urutan di dalam kelasnya sendiri.</div>
<p>Setiap kelas aset juga punya benchmark sendiri: SPY untuk saham AS, ACWI untuk saham internasional, AGG untuk obligasi, DBC untuk komoditas, SPY untuk leverage AS. Di Korea, saham dan leverage memakai KODEX 200 (069500), obligasi &amp; kas memakai KODEX Treasury 3Y (114260), dan komoditas memakai ACE KRX Gold (411060) untuk kekuatan relatif.</p>

<h2 id="engine">2. Mesin — v8 TrendFlow varian A (95:5): enam fitur dan rumus</h2>
<p>Kami memakai mesin <b>v8 TrendFlow</b> yang sama dengan papan tier saham (StockTier Global), disesuaikan untuk ETF menjadi <b>varian A (95:5)</b>. Sembilan puluh lima persen skor ditentukan tiga fitur tren harga dan tiga fitur volume/nilai transaksi; lima persen sisanya berasal dari kekuatan relatif, momentum, dan valuasi (rasio biaya dan imbal hasil dividen). Dalam validasi bertahun-tahun, kekuatan relatif, tren, dan arus menjelaskan sebagian besar selisih return, dan mencampur sumbu tambahan hanya 5% memberi win rate dan return paling stabil.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Kelompok</th><th>Fitur</th><th>Definisi</th></tr></thead>
  <tbody>
    <tr><td>Tren</td><td><b>abv200</b></td><td>Apakah penutupan disesuaikan di atas MA 200 hari? (1 atau 0)</td></tr>
    <tr><td></td><td><b>pos250</b></td><td>Posisi penutupan di rentang terendah–tertinggi 250 hari (0–100)</td></tr>
    <tr><td></td><td><b>a50</b></td><td>Apakah MA 50 hari di atas MA 200 hari? (1 atau 0)</td></tr>
    <tr><td>Arus</td><td><b>vr5</b></td><td>Volume rata-rata 5 hari ÷ volume rata-rata 20 hari</td></tr>
    <tr><td></td><td><b>tvt</b></td><td>Nilai transaksi rata-rata 5 hari (penutupan × volume) ÷ rata-rata 20 hari sebelumnya</td></tr>
    <tr><td></td><td><b>dayvol</b></td><td>Volume hari ini ÷ volume rata-rata 20 hari sebelumnya</td></tr>
  </tbody>
</table></div>
<p>Setiap fitur diubah menjadi z-score memakai rata-rata dan simpangan baku <b>yang dibekukan pada periode latih (2016–2021)</b> per kelas aset. Tiga fitur volume (vr5, tvt, dayvol) sangat berbeda level absolutnya menurut ukuran kelas dan kondisi pasar, jadi lebih dulu dinormalkan dengan <b>median kelas itu pada hari tersebut</b> sebelum di-z-kan.</p>
<div class="formula">z_f = clip( (x_f − μ_f) / σ_f , −2.5 , +2.5 )     (f = enam fitur; μ, σ beku per kelas aset dari Train)
z̄   = rata-rata enam z
base = 100 × sigmoid(2.2 × z̄) = 100 / (1 + e^(−2.2·z̄))
penalty = 8   (hanya bila di bawah MA 200 dan posisi 250 hari ≥30% dan &lt;60%)
TrendFlow = clip(base − penalty, 0, 100)</div>
<p>Mengapa ada <b>penalti 8 poin</b> di bawah garis 200 hari dengan posisi 250 hari 30–60%? Zona itu adalah “tanah tak bertuan” — tren belum rusak tetapi sinyal pemulihan juga belum muncul. Dalam backtest, ETF di posisi ini berkinerja di bawah rata-rata selama 120 hari berikutnya, sehingga penalti memisahkan fase lemah yang ambigu.</p>
<p>Lima batang <b>skor terpadu</b> di setiap kartu memperlihatkan struktur ini. Posisi tren jangka panjang (47.5%) dan arus volume/nilai (47.5%) memuat hampir seluruh skor, sedangkan kekuatan relatif (1.67%), momentum (1.67%), dan valuasi (1.66%) ditampilkan sebagai batang 0–100 berukuran sama. Kelimanya menghasilkan satu skor akhir yang dibandingkan dengan batas tetap kelas aset untuk memberi S, A, B, atau C.</p>

<h2 id="aux">3. Lapisan tambahan 5% — kekuatan relatif, momentum, valuasi</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>Sumbu</th><th>Rumus</th><th>Arti</th></tr></thead>
  <tbody>
    <tr><td><b>Kekuatan relatif</b> (rs)</td><td>clip(50 + ((ex10 + ex20)/2) × 5, 0, 100)</td><td>Kelebihan return 10 &amp; 20 hari atas benchmark kelas aset (%p, penutupan disesuaikan). +2%p memberi 60.</td></tr>
    <tr><td><b>Momentum</b> (mom)</td><td>clip(RSI(14), 0, 100)</td><td>RSI 14 hari langsung dipakai sebagai skor 0–100.</td></tr>
    <tr><td><b>Valuasi</b> (val)</td><td>0.5 × peringkat rasio biaya + 0.5 × peringkat imbal hasil dividen</td><td>Di dalam kelas yang sama: biaya lebih rendah dan dividen lebih tinggi bernilai lebih tinggi.</td></tr>
  </tbody>
</table></div>
<div class="formula">aux = (rs + mom + val) / 3
skor akhir = clip(0.95 × TrendFlow + 0.05 × aux, 0, 100)     → dibulatkan satu desimal</div>
<p>ETF tidak punya P/E atau P/B. Informasi pentingnya adalah biaya yang benar-benar dibayar dan distribusi yang diterima. Jika ETF berbiaya 0.09% dan 0.75% menghasilkan return sama, yang murah menyisakan 0.66%p lebih banyak setiap tahun. Sumbu tambahan berbobot 5% total: tidak bisa membalik tier sendiri, tetapi memutus seri tipis dan menunjukkan alasan di kartu.</p>

<h2 id="grades">4. Batas tier — persentil beku per kelas aset</h2>
<p>Tier membandingkan skor akhir dengan ambang tetap yang ditetapkan dari <b>persentil periode latih (2016–2021)</b> tiap kelas aset dan tidak pernah difit ulang. Skor ≥ S menjadi S, ≥ A menjadi A, ≥ B menjadi B, di bawahnya C. Ambang tidak dihitung ulang tiap hari, sehingga hari lemah tidak menjatuhkan A kemarin menjadi B.</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Kelas aset</th><th class="num">S ≥</th><th class="num">A ≥</th><th class="num">B ≥</th><th>Benchmark</th></tr></thead>
  <tbody>
    <tr><td>Saham AS (us_equity)</td><td class="num">71.77</td><td class="num">59.44</td><td class="num">46.84</td><td>SPY</td></tr>
    <tr><td>Saham internasional (foreign_equity)</td><td class="num">75.77</td><td class="num">59.75</td><td class="num">39.64</td><td>ACWI</td></tr>
    <tr><td>Obligasi (bond)</td><td class="num">74.40</td><td class="num">59.60</td><td class="num">42.21</td><td>AGG</td></tr>
    <tr><td>Komoditas (commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>DBC</td></tr>
    <tr><td>Leverage · inverse AS</td><td class="num">78.58</td><td class="num">59.94</td><td class="num">32.25</td><td>SPY</td></tr>
    <tr><td>Saham Korea (kr_equity)</td><td class="num">72.04</td><td class="num">62.89</td><td class="num">38.64</td><td>KODEX 200</td></tr>
    <tr><td>Obligasi · kas Korea (kr_bond)</td><td class="num">65.84</td><td class="num">57.16</td><td class="num">50.79</td><td>KODEX Treasury 3Y</td></tr>
    <tr><td>Komoditas Korea (kr_commodity)</td><td class="num">76.44</td><td class="num">58.80</td><td class="num">30.90</td><td>ACE KRX Gold</td></tr>
    <tr><td>Leverage · inverse Korea</td><td class="num">77.34</td><td class="num">56.76</td><td class="num">30.18</td><td>KODEX 200</td></tr>
  </tbody>
</table></div>
<div class="callout info"><b>Karena ambang tetap, distribusi hari ini bisa bergeser.</b>Ambang adalah batas skor absolut dari persentil 15·35·65 distribusi latih yang ditetapkan sekali dan tidak dihitung ulang tiap hari. Saat pasar lemah, jauh lebih sedikit ETF yang mencapai S dan A sehingga C menjadi kelompok terbesar — 60–80% pasar dalam C adalah hal biasa ketika tren dan volume lemah secara luas. Itu aturan yang bekerja sesuai rancangan, bukan kesalahan data. Ambang tiap kelas aset berbeda, jadi tier antar kelas aset tidak bisa dibandingkan langsung. Distribusi dan pergerakan tier ada di <a href="/etf/">papan tier ETF</a>.</div>

<h2 id="leverage">5. ETF leverage &amp; inverse — peluruhan volatilitas dan batas B</h2>
<p>ETF leverage dan inverse dirancang mengikuti 2–3 kali gerak harian indeks, sehingga skornya bisa tinggi saat tren kuat. Namun begitu arah berbalik, <b>peluruhan volatilitas</b> membuat kerugian jauh lebih besar dari indeks. ETF 3x yang indeksnya naik +10% lalu turun −9,09% kembali ke 100 menjadi (1+0,30)×(1−0,273) = 0,945, yaitu <b>−5,5%</b>. ETF 2x pada jalur sama menjadi 0,9818, <b>−1,8%</b>. Semakin lama pasar sideways, semakin menumpuk.</p>
<div class="formula">Contoh 3x: indeks 100 → +10% = 110 → −9,09% = 100 (kembali ke awal)
            ETF 3x 100 → +30% = 130 → −27,3% = 94,5 (−5,5%)
Contoh 2x: 100 → +20% = 120 → −18,18% = 98,2 (−1,8%)</div>
<p>Dalam backtest, kerugian 10% terbawah ETF leverage ber-tier S selama 60 hari mencapai −33% hingga −51%. Karena itu StockTier ETF menerapkan dua aturan untuk 22 dana leverage/inverse: pertama, walau skor mentah masuk S atau A, <b>tier yang ditampilkan dibatasi B</b> (lencana “Batas tier B · Batas B”); kedua, horizon penyelesaian rekam jejak <b>60 hari bursa</b>, bukan 120.</p>

<h2 id="range">6. Rumus bilah rentang referensi</h2>
<p><b>Rentang referensi</b> di kartu detail dan PNG kartu skor 1080×1350 adalah panduan volatilitas visual. Batas referensi bawah dan resistance dihitung dari ATR di sekitar penutupan; zona support dari terendah 20 hari dan lower Bollinger band.</p>
<div class="formula">band% = clip(2 × ATR(14)%, 2%, 12%)
referensi bawah = penutupan × (1 − band%)      resistance = penutupan × (1 + band%)
          ↳ jika batas bawah zona support berada di bawah garis referensi bawah, referensi bawah = batas bawah zona support × (1 − band%)
support = terendah 20 hari ~ lower Bollinger band (20 hari)
pin NOW = posisi penutupan di dalam rentang</div>
<p>Bilah rentang hanya <b>referensi visual</b> dan tidak dipakai menyelesaikan rekam jejak. Dalam backtest, barrier ±10%, ±8%, dan kelipatan ATR memotong return saham 60–86%, sedangkan 83–90% kasus obligasi hanya kedaluwarsa — hampir tanpa makna.</p>

<h2 id="track">7. Rekam jejak — hold sederhana 120 hari (leverage 60 hari)</h2>
<p>Track Record adalah catatan forward publik: setiap penutupan hari bursa menyimpan snapshot tier semua ETF dan menyelesaikannya sebagai <b>hold sederhana hingga jatuh tempo</b>. ETF biasa dipegang dari penutupan masuk hingga penutupan disesuaikan 120 hari bursa kemudian; leverage dan inverse 60 hari bursa kemudian.</p>
<div class="formula">return (%) = (penutupan disesuaikan akhir ÷ penutupan disesuaikan awal − 1) × 100
win rate = porsi observasi dengan return &gt; 0 / 10% terbawah = rata-rata 10% terlemah</div>
<p>Penutupan disesuaikan (dividen diinvestasikan ulang) memasukkan distribusi secara otomatis, dan harga masuk serta keluar memakai konvensi penutupan yang sama. Snapshot harian saling tumpang tindih sehingga tidak independen secara statistik — halaman rekam jejak menyatakannya. Observasi terbuka hanya ditampilkan sebagai mark-to-market terhadap penutupan terbaru.</p>
<div class="callout warn"><b>Bacalah rekam jejak saat ini apa adanya.</b>Dari seed 2026-06-26 hingga 2026-12-28 ada 22.500 observasi (2.220 selesai · 20.280 terbuka). Rata-rata return selesai −11,24% dengan win rate 29,8%, menunjukkan periode seed umumnya koreksi. Rata-rata selesai per tier: S −4,44% · A −12,70% · B −17,13% · C +0,39% — enam bulan terlalu singkat untuk kesimpulan statistik. Catatan diterbitkan tanpa suntingan dan makin bermakna seiring waktu.</div>

<h2 id="backtest">8. Bukti backtest — Train dan out-of-sample dipisah</h2>
<p>Mesin divalidasi dengan data harian panjang ETF AS dan Korea (AS 2015–2026, Korea hingga 2026-12, penutupan disesuaikan), dibagi <b>Train (2016–2021)</b> dan <b>OOS (2022–2026, termasuk penurunan 2022)</b>. Ambang dan z-statistik hanya ditetapkan di Train dan tidak difit ulang di OOS. Return 120 hari ke depan per kelas aset:</p>
<div class="tbl-wrap"><table>
  <thead><tr><th>Kelas aset (OOS 120 hari)</th><th class="num">S</th><th class="num">A</th><th class="num">B</th><th class="num">C</th><th class="num">S−C (%p)</th></tr></thead>
  <tbody>
    <tr><td>Saham AS</td><td class="num">6,27%</td><td class="num">7,18%</td><td class="num">6,76%</td><td class="num">6,25%</td><td class="num">+0,02</td></tr>
    <tr><td>Saham internasional</td><td class="num">7,75%</td><td class="num">6,63%</td><td class="num">6,19%</td><td class="num">3,99%</td><td class="num">+3,77</td></tr>
    <tr><td>Obligasi</td><td class="num">1,59%</td><td class="num">1,69%</td><td class="num">1,52%</td><td class="num">−0,18%</td><td class="num">+1,77</td></tr>
    <tr><td>Komoditas</td><td class="num">9,91%</td><td class="num">7,24%</td><td class="num">3,44%</td><td class="num">9,75%</td><td class="num">+0,16</td></tr>
    <tr><td>Saham Korea</td><td class="num">22,01%</td><td class="num">19,69%</td><td class="num">16,35%</td><td class="num">7,67%</td><td class="num">+14,35</td></tr>
  </tbody>
</table></div>
<p>Jujur saja: <b>S &gt; A &gt; B &gt; C tidak berlaku sempurna di kelima kelas aset.</b> Saham internasional dan Korea tetap monoton di OOS; saham AS (+0,02%p) dan komoditas (+0,16%p) nyaris tak berbeda; obligasi hanya C yang jelas rendah sedangkan S, A, B rapat. Dalam uji yang sama, model lima sumbu pesaing memberi rata-rata OOS S−C +2,87%p dibanding +4,01%p untuk v8 TrendFlow varian A.</p>
<div class="callout info"><b>Validasi leverage.</b> Pada horizon OOS 60 hari, leverage AS memberi S 3,56% (10% terbawah −37,8%) · A 5,17% · B −2,56% · C −3,86% — S di bawah A — sedangkan leverage Korea menjaga urutan: S 22,86% &gt; A 9,32% &gt; B −4,52% &gt; C −5,43%. Itulah dasar batas tier B dan penyelesaian 60 hari.</div>
<p>Keterbatasan juga diumumkan: ① metadata rasio biaya dan dividen bertanggal 2026-12-29 sehingga sumbu valuasi dapat mengandung bias pandang-depan dalam uji historis; ② return 120 hari ke depan tumpang tindih sehingga sampel efektif kecil dan uji signifikansi tidak dilakukan; ③ pasar AS dan Korea sebagian besar berada di fase naik sehingga urutan bisa berbeda saat bear market; ④ Korea punya sedikit nama valid di Train sehingga monotonisitas lebih mudah pecah.</p>

<h2 id="universe">9. Universe — cara US 120 dan KR 60 dipilih</h2>
<p>Menyertakan semua ETF yang tercatat akan membuat papan sulit dicari dan dibandingkan. Kami menyimpan <b>535 dana pilihan</b> — yang paling sering dicari dan diperdagangkan investor ritel maupun institusi. Aset bersih (AUM) besar dan nilai transaksi harian tinggi memimpin seleksi, diseimbangkan dengan kuota kategori dan keterkenalan.</p>
<ul>
  <li><b>Skor kuantitatif</b>: per pasar, 0,5 × z(log AUM) + 0,5 × z(log nilai transaksi rata-rata 20 hari) memilih kandidat teratas.</li>
  <li><b>Kuota kategori</b>: indeks, dividen, faktor, sektor, tema, internasional, obligasi, komoditas, dan leverage diisi berimbang, dengan batas untuk duplikasi indeks atau tema yang sama.</li>
  <li><b>Keterwakilan</b>: SPY, VOO, QQQ, SCHD, JEPQ, TLT, GLD, TQQQ; obligasi pemerintah dan korporasi, emas, minyak; serta KODEX 200, TIGER US S&amp;P 500, TIGER US Nasdaq 100, TIGER US Dividend Dow Jones praktis otomatis masuk.</li>
  <li><b>Cakupan</b>: 120 dana AS mencakup 91,0% AUM dan 92,4% nilai transaksi dari 250 sebelumnya; 60 dana Korea mencakup 87,5% AUM dan 96,5% nilai transaksi dari 100 sebelumnya.</li>
</ul>
<div class="tiles">
  <div class="dtile"><div class="t-k">US 120</div><div class="t-v">120</div><div class="t-s">Saham AS 64 · internasional 16 · obligasi 16 · komoditas 10 · leverage 14</div></div>
  <div class="dtile"><div class="t-k">KR 60</div><div class="t-v">60</div><div class="t-s">Saham Korea 39 · obligasi &amp; kas 8 · komoditas 5 · leverage 8</div></div>
</div>
<p>Sembilan pasar — AS, Korea, Australia, Kanada, Hong Kong, Eropa, India, Jepang, dan Taiwan (535 ETF) — sudah aktif. Hanya Indonesia (ID) yang tetap bertanda “segera” karena likuiditasnya terlalu kecil.</p>

<h2 id="data">10. Sumber data dan pembaruan</h2>
<div class="tbl-wrap"><table>
  <thead><tr><th>Item</th><th>Sumber</th></tr></thead>
  <tbody>
    <tr><td>OHLCV harian ETF AS</td><td>Yahoo Finance Chart API harian — 250+ sesi, penutupan disesuaikan dan volume</td></tr>
    <tr><td>Rasio biaya &amp; dividen AS</td><td>Yahoo Finance info — netExpenseRatio · dividendYield</td></tr>
    <tr><td>Data harian, biaya, dividen ETF Korea</td><td>NAVER Finance integration API — grafik harian · totalFee · dividendYieldTtm</td></tr>
    <tr><td>Indeks pasar</td><td>S&amp;P 500 · NASDAQ 100 · Dow Jones · Russell 2000 · PHLX Semiconductor · KOSPI · KOSDAQ</td></tr>
    <tr><td>Tanggal dasar</td><td>Penutupan sesi reguler terbaru tiap pasar; pada hari libur memakai tanggal penutupan sebelumnya.</td></tr>
    <tr><td>Pembaruan</td><td>Setelah penutupan, batch memperbarui skor dan snapshot rekam jejak. Waktu “diperbarui” di layar adalah saat batch selesai.</td></tr>
  </tbody>
</table></div>
<p>Tiga fitur volume memakai volume aktual dan <code>penutupan × volume</code>; tren, return, RSI, dan volatilitas memakai seri penutupan disesuaikan dengan dividen diinvestasikan ulang. Tier indeks menerapkan tiga fitur tren yang sama dan sigmoid yang sama.</p>

<h2 id="limits">11. Keterbatasan dan peringatan</h2>
<ul>
  <li><b>Bukan ramalan return absolut.</b> Tier adalah posisi relatif di dalam kelas asetnya dan tidak menjanjikan arah harga atau return masa depan.</li>
  <li><b>Kinerja masa lalu tidak menjamin hasil.</b> Semua angka backtest dan rekam jejak adalah referensi dari data historis.</li>
  <li><b>Data bisa tertunda atau salah.</b> API publik dikumpulkan otomatis sehingga keterlambatan atau celah sementara mungkin terjadi. Periksa data resmi bursa atau penerbit sebelum bertindak.</li>
  <li><b>Leverage dan inverse berisiko tinggi.</b> Peluruhan volatilitas dapat memperbesar kerugian, dan tier yang dibatasi B tidak menghapus kemungkinan kehilangan seluruh modal.</li>
  <li><b>Bukan nasihat.</b> StockTier ETF adalah layanan riset dan informasi non-advisory — bukan rekomendasi jual-beli, nasihat investasi, pajak, atau hukum.</li>
</ul>

<h2 id="faq">12. Pertanyaan umum</h2>
<div class="faq">
  <details><summary>Mengapa ETF obligasi hampir tidak pernah S?</summary><div class="faq-a">Ambang obligasi (S 65,84) berasal dari distribusi Train sesama ETF obligasi. Pergerakannya kecil sehingga skor mengelompok dan hanya 15% teratas mencapai S. Per 2026-12-28 obligasi &amp; kas Korea tidak punya S dan punya tiga A. S untuk obligasi berarti “terkuat di antara ETF obligasi”.</div></details>
  <details><summary>Mengapa skor berubah dari kemarin?</summary><div class="faq-a">Hari bursa baru membawa penutupan dan volume baru, mengubah z-score enam fitur dan skor akhir. Ambangnya tetap, tetapi tier berubah saat skor melewati ambang. “Pergerakan tier” menunjukkan ETF yang berubah dibanding penutupan sebelumnya.</div></details>
  <details><summary>Apakah ETF berbiaya rendah selalu lebih baik?</summary><div class="faq-a">Rasio biaya penting untuk biaya dan sumbu valuasi (1,66% total), tetapi tren dan arus menentukan sebagian besar skor. ETF murah dengan tren rusak menjadi C; yang agak lebih mahal tetapi trennya kuat bisa berperingkat tinggi.</div></details>
  <details><summary>Mengapa ETF leverage tidak bisa S atau A?</summary><div class="faq-a">Skor mentah bisa masuk S/A, tetapi peluruhan volatilitas dan kerugian 10% terbawah −33% hingga −51% dalam 60 hari membatasi tier tampil di B. Grade mentah dan penerapan batas terlihat di lencana “Batas tier B · Batas B”.</div></details>
  <details><summary>Bisakah membandingkan tier ETF dengan tier saham?</summary><div class="faq-a">Tidak. Silsilah skornya sama-sama v8 TrendFlow, tetapi tier ETF memakai ambang dan z-statistik beku per kelas aset. Tier saham ada di <a href="/">StockTier Global</a>, metodologinya di <a href="/methodology/">metodologi situs utama</a>.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">Buka papan tier ETF</a>
  <a href="/etf/track-record/">Rekam Jejak Melacak</a>
  <a href="/etf/guides/">Panduan ETF</a>
  <a href="/etf/glossary/">Glosarium</a>
</div>
<p class="doc-foot-note">Dokumen ini menjelaskan cara StockTier ETF menghitung skor untuk informasi dan edukasi, bukan rekomendasi jual-beli atau nasihat investasi. Rumus dan ambang mencerminkan mesin v8-trendflow-1.2-etf-A per 2026-12-29.</p>
"""
