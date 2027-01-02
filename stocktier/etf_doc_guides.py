# -*- coding: utf-8 -*-
"""StockTier ETF — /etf/guides/ 본문 (5개국어 전체 섹션)."""

GUIDES = {
    "title": {
        "ko": "ETF 가이드 — 티어 읽기·비용·레버리지·검증 기록·절세 계좌 완전 정리",
        "en": "ETF Guides — Reading Tiers, Costs, Leverage, Track Record and Tax-Sheltered Accounts",
        "ja": "ETFガイド — ティアの読み方・コスト・レバレッジ・実績・節税口座",
        "zh": "ETF 指南 — 读懂分级、成本、杠杆、战绩与节税账户",
        "id": "Panduan ETF — Membaca Tier, Biaya, Leverage, Rekam Jejak, dan Akun Hemat Pajak",
    },
    "desc": {
        "ko": "StockTier ETF 티어를 제대로 읽는 7편의 심층 가이드: 자산군 내 상대 등급과 C가 기준선인 이유, v8 TrendFlow 95:5 점수 계산 실례, 보수율·배당률·괴리율·추적오차, 레버리지 변동성 감쇠와 60일 정산, 검증 기록 읽는 법, ISA·연금저축·IRP·Roth IRA 절세 계좌 기초, 자산군별 ETF 선택 체크리스트.",
        "en": "Seven in-depth guides to reading StockTier ETF tiers properly: asset-class relative grades and why C is the baseline, a worked v8 TrendFlow 95:5 score example, expense ratios, dividend yields, premium/discount and tracking difference, leveraged ETF volatility decay and 60-day settlement, how to read the track record, ISA/pension/IRP/Roth IRA basics, and a selection checklist by asset class.",
        "ja": "StockTier ETF のティアを正しく読むための7つの詳細ガイド：資産クラス内の相対評価と C が基準線である理由、v8 TrendFlow 95:5 の計算実例、信託報酬・配当利回り・乖離率・追跡誤差、レバレッジの変動性減価と60日精算、実績の読み方、ISA・年金貯蓄・IRP・Roth IRA の節税口座、資産クラス別の選定チェックリスト。",
        "zh": "七篇深度指南，教你正确解读 StockTier ETF 分级：资产类别内相对评级与 C 为何是基准线、v8 TrendFlow 95:5 评分算例、费率·股息率·折溢价·跟踪误差、杠杆 ETF 波动损耗与 60 日结算、如何解读战绩、ISA·养老金·IRP·Roth IRA 节税账户基础，以及按资产类别的 ETF 筛选清单。",
        "id": "Tujuh panduan mendalam untuk membaca tier StockTier ETF dengan benar: peringkat relatif kelas aset dan mengapa C adalah garis dasar, contoh perhitungan v8 TrendFlow 95:5, rasio biaya, dividen, premium/diskon, tracking difference, peluruhan volatilitas ETF leverage dan penyelesaian 60 hari, cara membaca rekam jejak, dasar akun hemat pajak ISA/pensiun/IRP/Roth IRA, dan daftar periksa per kelas aset.",
    },
    "ld": {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "StockTier ETF 가이드",
        "description": "StockTier ETF 티어·비용·레버리지·검증 기록·절세 계좌를 해설하는 심층 가이드 모음.",
        "inLanguage": "ko",
        "url": "https://stocktierglobal.com/etf/guides/",
        "publisher": {"@type": "Organization", "name": "StockTier Global", "url": "https://stocktierglobal.com/"},
    },
    "body": {},
}

# ===========================================================================
# KO
# ===========================================================================
GUIDES["body"]["ko"] = '<a class="doc-crumb" href="/etf/">‹ ETF 티어보드</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">ETF GUIDES · ETF 가이드</div>
  <h1>ETF 티어 읽기 — 심층 가이드</h1>
  <p class="doc-lead">등급 배지와 점수 뒤에 무엇이 있는지, 보수율·배당률·레버리지·검증 기록을 어떻게 읽어야 하는지, 그리고 절세 계좌에서 ETF를 어떻게 활용하는지까지 — StockTier ETF를 제대로 쓰기 위한 일곱 편의 가이드입니다. 각 편은 실제 데이터와 계산 예시로 바로 이어집니다.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>7편 심층 가이드</b></span>
    <span class="pill">실제 2026-12-28 데이터 예시</span>
    <span class="pill">정리 <b>2026-12-29</b></span>
  </div>
</div>

<div class="gcards">
  <a class="gcard" href="#g-tiers"><span class="g-eyebrow">01 · TIER BASICS</span><span class="g-title">S·A·B·C 등급 읽는 법 — C는 기준선이다</span><span class="g-ex">자산군 내 상대 위치, 고정 경계, 오늘 등급이 바뀐 이유</span><span class="g-meta">5분</span></a>
  <a class="gcard" href="#g-engine"><span class="g-eyebrow">02 · SCORE ENGINE</span><span class="g-title">v8 TrendFlow 95:5 점수는 이렇게 계산된다</span><span class="g-ex">VIG 90.7점·SPY 48.4점의 실제 계산을 따라가 보기</span><span class="g-meta">6분</span></a>
  <a class="gcard" href="#g-costs"><span class="g-eyebrow">03 · COSTS</span><span class="g-title">보수율·배당률·괴리율·추적오차 — ETF 고유 비용 읽기</span><span class="g-ex">0.03%와 0.75%의 차이, 20년 뒤 얼마가 남는가</span><span class="g-meta">5분</span></a>
  <a class="gcard" href="#g-leverage"><span class="g-eyebrow">04 · LEVERAGE</span><span class="g-title">레버리지·인버스 ETF — 변동성 감쇠와 60일 정산</span><span class="g-ex">3배 ETF는 왜 지수가 제자리여도 −5.5%인가</span><span class="g-meta">5분</span></a>
  <a class="gcard" href="#g-track"><span class="g-eyebrow">05 · TRACK RECORD</span><span class="g-title">검증 기록을 사후 편향 없이 읽는 법</span><span class="g-ex">관측·만기·승률·하위 10%, 그리고 오늘의 기록을 읽는 태도</span><span class="g-meta">5분</span></a>
  <a class="gcard" href="#g-tax"><span class="g-eyebrow">06 · TAX</span><span class="g-title">ETF 절세 계좌 기초 — ISA·연금저축·IRP·Roth IRA</span><span class="g-ex">일반계좌 15.4% vs 절세 계좌, 한도와 과세 시점</span><span class="g-meta">6분</span></a>
  <a class="gcard" href="#g-pick"><span class="g-eyebrow">07 · CHECKLIST</span><span class="g-title">자산군별 ETF 고르는 체크리스트</span><span class="g-ex">미국주식·해외주식·채권·원자재·레버리지 5종</span><span class="g-meta">4분</span></a>
  <a class="gcard" href="/etf/methodology/"><span class="g-eyebrow">REFERENCE</span><span class="g-title">전체 산출 방법론 보기</span><span class="g-ex">수식·등급 경계·백테스트·유니버스 기준 전문</span><span class="g-meta">방법론 →</span></a>
</div>

<div class="guide-block" id="g-tiers">
  <div class="g-kick">01 · TIER BASICS</div>
  <h2>S·A·B·C 등급 읽는 법 — C는 기준선이다</h2>
  <p>StockTier ETF의 등급은 “이 ETF가 좋은가 나쁜가”를 절대적으로 말하지 않습니다. <b>같은 자산군 안에서 지금의 추세와 흐름이 어디에 있는가</b>를 S·A·B·C 네 칸으로 나타낸 상대 위치입니다. 그래서 카드 첫 줄에는 항상 “미국주식”, “채권형”, “레버리지·인버스”처럼 어느 자산군 기준인지가 함께 적혀 있습니다.</p>
  <h3>C가 가장 흔한 이유</h3>
  <p>등급 경계는 학습 기간(2016~2021) 분포의 15·35·65백분위에서 뽑아 한 번 고정한 절대 점수 컷오프이며, 다시 적합하지 않습니다. 오늘의 상위 15%를 다시 뽑는 방식이 아니고, 자산군마다 컷오프가 달라 자산군 간 등급은 직접 비교할 수 없습니다. 경계는 할당량이 아닙니다: 학습 구간 분포에서 한 번 고정했을 뿐, 시장이 약한 날에는 S·A 경계를 넘는 ETF가 크게 줄고 C가 가장 큰 등급이 됩니다 — 추세와 거래량이 전반적으로 약하면 시장의 60~80%가 C인 날도 흔합니다. C가 많다는 것은 대부분의 ETF가 자기 자산군의 200일선과 거래량 기준선 아래에 있다는 뜻이고, 그 자체로 시장 전체의 체온을 보여 주는 것이며 데이터 오류가 아닙니다.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>등급</th><th>의미</th><th>일반적인 특징</th></tr></thead>
    <tbody>
      <tr><td><b>S</b></td><td>자산군별 고정 절대 점수 컷오프 이상</td><td>200일선 위 · 250일 범위 상단 · 거래량·대금 흐름 동반 강세</td></tr>
      <tr><td><b>A</b></td><td>그 아래, 상위권</td><td>추세는 살아 있으나 흐름이나 상대강도가 약간 부족</td></tr>
      <tr><td><b>B</b></td><td>중간</td><td>추세와 흐름이 엇갈리거나, 레버리지 상한이 적용된 자리</td></tr>
      <tr><td><b>C</b></td><td>기준 이하</td><td>200일선 아래 또는 거래량·대금 부진. 약세 구간의 기본값</td></tr>
    </tbody>
  </table></div>
  <h3>같은 S라도 다르다</h3>
  <p>채권형 S와 미국주식 S는 같은 글자지만 뜻이 다릅니다. 채권형 S는 “채권 ETF 중에서 가장 강하다”, 미국주식 S는 “미국 주식 ETF 중에서 가장 강하다”입니다. <b>자산군을 넘어 등급을 비교하면 안 됩니다.</b> 레버리지·인버스는 원점수가 S·A여도 표시 등급이 최대 B로 제한되므로, “B인데 점수는 80점” 같은 경우가 생깁니다. 이때 카드의 “최대 B등급 상한 · B상한 적용” 배지가 그 이유를 알려 줍니다.</p>
  <h3>등급 변동(Tier Movers)은 이렇게 본다</h3>
  <ul>
    <li><b>A → S</b>처럼 상향된 종목은 전일 종가 대비 점수가 경계를 넘어선 것입니다. 점수 변화폭(예: +23.7)이 클수록 흐름이 급하게 바뀌었다는 뜻입니다.</li>
    <li>하향은 반대로, 추세가 꺾이거나 거래량이 식으면서 경계 아래로 내려간 경우입니다.</li>
    <li>등급 변동은 “지금 무슨 일이 일어나고 있나”를 보는 단서이고, 등급 자체는 “이 ETF가 자기 자산군에서 어디에 있나”를 보는 지도입니다. 둘을 함께 봐야 합니다.</li>
  </ul>
  <div class="callout brand"><b>읽는 순서 추천</b> — ① 자산군 칩으로 관심 있는 동네를 좁히고 → ② 순자산·점수·등락률로 정렬해 상위 후보를 보고 → ③ 카드 상세에서 5대 통합 점수와 참고 구간으로 근거를 확인 → ④ 검증 기록에서 같은 등급이 실제로 어떻게 정산됐는지 확인합니다.</div>
</div>

<div class="guide-block" id="g-engine">
  <div class="g-kick">02 · SCORE ENGINE</div>
  <h2>v8 TrendFlow 95:5 점수는 이렇게 계산된다</h2>
  <p>점수는 여섯 개의 핵심 지표의 z점수 평균을 시그모이드에 넣어 0~100으로 바꾸고, 8점 페널티를 조건부로 뺀 뒤, 보조 3축을 5%만 섞는 구조입니다. 말로만 들으면 복잡하니 실제 ETF 두 개로 따라가 봅시다. 수치는 2026-12-28 종가 기준입니다.</p>
  <h3>예시 1 — VIG, S등급 90.7점</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>피처</th><th class="num">원값</th><th class="num">그룹 중앙값 보정</th><th class="num">z점수</th></tr></thead>
    <tbody>
      <tr><td>abv200 (200일선 위)</td><td class="num">1</td><td class="num">—</td><td class="num">+0.47</td></tr>
      <tr><td>pos250 (250일 위치)</td><td class="num">83.9%</td><td class="num">—</td><td class="num">+0.20</td></tr>
      <tr><td>a50 (50&gt;200)</td><td class="num">1</td><td class="num">—</td><td class="num">+0.48</td></tr>
      <tr><td>vr5 (5/20일 거래량)</td><td class="num">1.29</td><td class="num">÷ 0.786 = 1.64</td><td class="num">+2.50</td></tr>
      <tr><td>tvt (거래대금 추세)</td><td class="num">1.49</td><td class="num">÷ 0.700 = 2.14</td><td class="num">+2.50</td></tr>
      <tr><td>dayvol (당일 거래량)</td><td class="num">1.10</td><td class="num">÷ 0.716 = 1.54</td><td class="num">+0.66</td></tr>
    </tbody>
  </table></div>
  <div class="formula">z̄   = (0.47 + 0.20 + 0.48 + 2.50 + 2.50 + 0.66) / 6 = 1.135
base = 100 × sigmoid(2.2 × 1.135) = 92.39
penalty = 0 (200일선 위이므로)                   → TrendFlow = 92.39
aux  = (RS 41.57 + RSI 58.1 + 가치 76.98) / 3 = 58.88
최종 = 0.95 × 92.39 + 0.05 × 58.88 = 90.71 → 90.7점 → 미국주식 S (≥71.77)</div>
  <p>흥미로운 점은 VIG의 상대강도(41.57)가 오히려 약하다는 것입니다. VIG는 배당성장 ETF로 시장 지수(SPY)보다 최근 10·20일 상승폭이 작았습니다. 그러나 200일선 위, 거래량·거래대금 급증(z 2.5 상한)이 추세 점수를 끌어올려 90.7점이 됐습니다. <b>점수의 95%를 추세와 흐름이 쥐고 있다는 사실이 이 한 종목에서 그대로 보입니다.</b></p>
  <h3>예시 2 — SPY, B등급 48.4점</h3>
  <div class="formula">z̄ = −0.031 → base = 100 × sigmoid(−0.068) = 48.31, penalty 0 → TrendFlow 48.31
aux = (RS 50.0 + RSI 56.58 + 가치 46.03) / 3 = 50.87
최종 = 0.95 × 48.31 + 0.05 × 50.87 = 48.44 → 48.4점 → 미국주식 B (46.84 이상 59.44 미만)
같은 날 VOO(보수율 0.03%)는 59.13 + 보조 58.57 → 59.1점 B, QQQ는 10.9점 C.</div>
  <p>SPY의 상대강도가 정확히 50.0인 것은 SPY가 자기 자산군(미국주식)의 벤치마크이기 때문입니다. 초과수익이 0이므로 RS는 중립 50이 됩니다. 같은 S&amp;P 500을 추종해도 VOO는 보수율 0.03%로 가치 점수 69.05, SPY는 0.0945%로 46.03을 받아 최종 점수에서 10점 가까이 벌어집니다. 비용 차이가 여러 해 누적된다는 점을 생각하면, “같은 지수 ETF는 싼 쪽이 낫다”는 직관과 점수가 같은 방향을 가리키는 셈입니다.</p>
  <h3>페널티 −8점이 붙는 자리</h3>
  <p>TQQQ는 2026-12-28 기준 base 27.09에서 <b>−8점 페널티</b>가 적용되어 TrendFlow가 19.09가 됐습니다. 200일선 아래이면서 250일 위치가 30~60% 구간에 있었기 때문입니다. 같은 날 TQQQ의 상대강도는 100.0(10·20일 초과수익이 컸음)이었지만 보조 3축의 비중은 5%뿐이라 최종 점수는 22.0점 C였습니다. “짧게 튀는 반등보다 200일선과 거래량의 회복이 더 중요하다”는 엔진의 판단이 그대로 드러난 예입니다.</p>
</div>

<div class="guide-block" id="g-costs">
  <div class="g-kick">03 · COSTS</div>
  <h2>보수율·배당률·괴리율·추적오차 — ETF 고유 비용 읽기</h2>
  <p>ETF를 고를 때 주식에는 없는 네 가지 숫자를 먼저 봐야 합니다. 이 숫자들은 매년 조용히 수익률을 갉아먹거나(비용), 현금흐름을 만들어 주거나(분배), 가격과 실제 가치의 차이를 알려 줍니다(괴리·추적).</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>용어</th><th>정의</th><th>어디서 보나</th></tr></thead>
    <tbody>
      <tr><td><b>보수율</b> (총보수, TER)</td><td>운용사가 매년 운용·보관·지수 사용료로 떼 가는 비율. ETF 가격에는 이미 반영되어 보이지 않게 차감됩니다.</td><td>상세 카드 주요 지표 · 가치 축(1.66%)</td></tr>
      <tr><td><b>배당률</b> (분배율)</td><td>최근 12개월 분배금 ÷ 현재가. 채권형·배당형은 높고 성장주 ETF·TR·금현물은 0~1% 수준.</td><td>상세 카드 주요 지표 · 가치 축</td></tr>
      <tr><td><b>괴리율</b> (프리미엄/디스카운트)</td><td>시장 가격이 순자산가치(NAV)보다 얼마나 비싸거나 싼지. 폐장 후 또는 수급이 몰릴 때 벌어집니다.</td><td>거래 전 증권사 호가·운용사 공시 확인</td></tr>
      <tr><td><b>추적오차</b> (Tracking Difference)</td><td>기초지수 수익률과 ETF 수익률의 차이. 보수율·거래비용·환헤지 비용·배당 과세 등이 누적된 결과입니다.</td><td>운용사 반기·연간 보고서, 장기 수익률 비교</td></tr>
    </tbody>
  </table></div>
  <h3>0.03%와 0.75%는 20년 뒤 얼마나 차이 날까</h3>
  <p>1,000만 원을 연 7% 총수익률로 20년 굴린다고 가정해 봅시다. 보수율이 0%면 약 3,870만 원, 0.03%면 3,850만 원으로 거의 같습니다. 반면 0.75%(레버리지 ETF 수준)면 약 3,420만 원으로 <b>420만 원</b>이 덜 남습니다. 0.0945%인 SPY와 0.03%인 VOO의 차이도 20년이면 150만 원 이상 벌어집니다.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>보수율</th><th>20년 뒤 (1,000만 원, 연 7% 가정)</th><th>0% 대비 차이</th></tr></thead>
    <tbody>
      <tr><td>0% (수수료 없음 가정)</td><td class="num">3,870만 원</td><td class="num">—</td></tr>
      <tr><td>0.03% (VOO 수준)</td><td class="num">3,850만 원</td><td class="num">−20만 원</td></tr>
      <tr><td>0.09% (SPY 수준)</td><td class="num">3,800만 원</td><td class="num">−70만 원</td></tr>
      <tr><td>0.15% (KODEX 200 수준)</td><td class="num">3,760만 원</td><td class="num">−110만 원</td></tr>
      <tr><td>0.45%</td><td class="num">3,550만 원</td><td class="num">−320만 원</td></tr>
      <tr><td>0.75% (TQQQ 수준)</td><td class="num">3,420만 원</td><td class="num">−450만 원</td></tr>
    </tbody>
  </table></div>
  <p class="quiet">※ 단순 계산 예시(월별 복리 아님, 세금·배당 재투자 동일 가정). 실제 값은 운용사 공시 보수율과 수익률에 따라 달라집니다. 계산기는 <a href="/etf/calculator/">ETF 복리·절세 계산기</a>에서 직접 돌려 볼 수 있습니다.</p>
  <h3>한국 ETF를 볼 때의 함정</h3>
  <ul>
    <li><b>총보수와 실제 부담</b> — 국내 ETF는 기초지수 사용료·매매 중개수수료를 합친 “총보수”가 표시 보수율보다 높을 수 있습니다. 상세 페이지의 보수율은 NAVER 통합 API의 totalFee 기준입니다.</li>
    <li><b>분배금과 세금</b> — 국내 상장 해외 ETF의 분배금은 배당소득세 15.4% 대상이고, 금융소득이 연 2,000만 원을 넘으면 종합과세됩니다. 미국 직투와 과세 방식이 다르므로 계좌 선택이 중요합니다.</li>
    <li><b>환헤지(H)와 환노출</b> — 같은 S&amp;P 500 ETF라도 (H) 환헤지형은 금리차에 따른 헤지 비용으로 추적오차가 커질 수 있습니다. 카드의 “해외 지수·배당·테크” 같은 카테고리와 종목명을 함께 확인하세요.</li>
    <li><b>배당률이 12%인 ETF</b> — 커버드콜 ETF(JEPQ 등)는 배당률 12.73%로 보이지만, 그 대가로 상승 여력의 일부를 포기합니다. 높은 배당률이 높은 총수익을 뜻하지 않습니다.</li>
  </ul>
</div>

<div class="guide-block" id="g-leverage">
  <div class="g-kick">04 · LEVERAGE</div>
  <h2>레버리지·인버스 ETF — 변동성 감쇠와 60일 정산</h2>
  <p>레버리지 ETF는 “연 2배·3배”가 아니라 <b>매일의 변동을 2배·3배</b>로 따라가도록 설계되어 있습니다. 이 한 문장의 차이가 장기 보유 결과를 완전히 바꿉니다. 지수가 올라가고 내려가서 제자리로 돌아올 때, 레버리지 ETF는 제자리로 돌아오지 못합니다. 이것이 <b>변동성 감쇠(volatility decay)</b>입니다.</p>
  <h3>숫자로 보는 변동성 감쇠</h3>
  <div class="formula">지수: 100 → +10% → 110 → −9.09% → 100   (제자리)
3배 ETF: (1 + 0.30) × (1 − 0.2727) = 1.30 × 0.7273 = 0.945 → −5.5%
2배 ETF: (1 + 0.20) × (1 − 0.1818) = 1.20 × 0.8182 = 0.9818 → −1.8%

같은 논리로 3배 ETF가 4분기 연속 제자리인 시장이면:
(0.945)^4 ≈ 0.797 → 1년에 약 −20% (지수는 0%)</div>
  <p>반대로 한 방향으로 꾸준히 오르는 장에서는 레버리지가 유리합니다. 문제는 그 방향이 언제 꺾일지 아무도 모르고, 꺾이는 순간의 손실이 지수보다 훨씬 크다는 점입니다. 백테스트에서 레버리지 ETF의 S등급은 60거래일 기준 하위 10% 손실이 −33~−51%였습니다.</p>
  <h3>StockTier ETF의 두 가지 안전장치</h3>
  <ul>
    <li><b>최대 B등급 상한</b> — 원점수가 S·A여도 표시 등급은 B를 넘지 않습니다. 2026-12-28 기준 미국 14개·한국 8개 레버리지·인버스 ETF 모두 “고위험 레버리지·감쇠 주의”와 “최대 B등급 상한” 배지를 달고 있습니다(현재 점수상 상한이 발동된 종목은 한국 418660 1개).</li>
    <li><b>60거래일 정산</b> — 검증 기록에서 레버리지·인버스는 일반 ETF(120거래일)의 절반인 60거래일 뒤에 만기 정산됩니다.</li>
  </ul>
  <h3>레버리지 ETF를 볼 때의 체크리스트</h3>
  <ul class="checklist">
    <li>200일선과 250일 위치가 무너지지 않았는지 — 추세가 꺾이면 감쇠가 급격히 빨라집니다.</li>
    <li>변동성이 큰 종목(ATR 6% 이상이면 고변동성 배지)인지 — 카드의 참고 구간 폭(band%)이 넓을수록 위험이 큽니다.</li>
    <li>보수율이 0.5~1%대인 경우가 많아 장기 보유 비용이 크다는 점을 기억할 것.</li>
    <li>인버스 ETF는 하락장에서만 수익이 나고 상승장에서는 감쇠로 손실이 누적됩니다.</li>
    <li>단기 트레이딩 도구로만 쓰고, 적립식 장기 투자와는 섞지 않는 것이 원칙입니다.</li>
  </ul>
</div>

<div class="guide-block" id="g-track">
  <div class="g-kick">05 · TRACK RECORD</div>
  <h2>검증 기록을 사후 편향 없이 읽는 법</h2>
  <p>검증 기록(Track Record)는 StockTier ETF가 <b>미래를 미리 맞힌 척하지 않기 위해</b> 만든 장치입니다. 매 거래일 종가에 전 종목 등급을 기록해 두고, 일반 ETF는 120거래일 뒤, 레버리지·인버스는 60거래일 뒤 조정 종가로 정산합니다. 기록은 사후에 고치지 않습니다.</p>
  <h3>표의 네 숫자</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>지표</th><th>뜻</th><th>읽을 때 주의점</th></tr></thead>
    <tbody>
      <tr><td><b>관측</b></td><td>기록된 스냅샷 수. 매 거래일 535개 ETF 전부를 기록하므로 하루 535건씩 늘어납니다.</td><td>관측이 많다고 결과가 성숙한 것은 아닙니다. 만기 전 관측은 진행 중입니다.</td></tr>
      <tr><td><b>만기 정산</b></td><td>120거래일(레버리지 60거래일)이 지나 수익률이 확정된 관측.</td><td>진짜 성적은 이 칸으로 봅니다.</td></tr>
      <tr><td><b>평균 수익률·승률</b></td><td>만기 수익률 평균과 0 초과 비중.</td><td>승률이 높아도 평균이 낮으면 지고 이기는 폭이 다르다는 뜻입니다.</td></tr>
      <tr><td><b>하위 10% 평균</b></td><td>가장 나빴던 10% 관측의 평균.</td><td>레버리지·원자재에서 특히 커집니다.</td></tr>
    </tbody>
  </table></div>
  <h3>오늘의 검증 기록을 정직하게 읽기</h3>
  <p>2026-06-26 시드 이후 2026-12-28까지 누적 관측 22,500건 중 만기 정산은 2,220건, 진행 중은 20,280건입니다. 만기 정산 기준 평균 수익률은 <b>−11.24%</b>, 승률 29.8%였습니다. 등급별로는 S −4.44%(승률 48.0%) · A −12.70% · B −17.13% · C +0.39%였습니다. 시드 이후 기간이 전반적인 조정 국면이었고, 6개월 남짓의 기록으로 등급의 우열을 결론 내리기에는 아직 이릅니다. 기록을 숨기거나 좋은 구간만 골라 보여 주지 않는 것이 StockTier ETF의 원칙입니다.</p>
  <div class="callout warn"><b>중첩 관측을 기억하세요.</b> 매일의 스냅샷은 120일 만기가 서로 겹칩니다. 그래서 22,500건이 서로 독립된 22,500번의 시험이 아니라, 사실상 6개월간의 시장 흐름을 여러 번 겹쳐 본 것에 가깝습니다. 통계적 유의성은 기간이 길어질수록 올라갑니다.</div>
  <ul>
    <li><b>왜 120일인가</b> — ETF는 적립·장기 보유가 많고, 백테스트에서 120일이 승률과 수익의 균형점이었습니다. 주식 티어보드의 60일과 다른 이유입니다.</li>
    <li><b>왜 레버리지는 60일인가</b> — 변동성 감쇠 때문에 120일을 버티는 레버리지 ETF는 드물고, 60일이 트레이딩 수명과 맞습니다.</li>
    <li><b>진행 중 수익률은 참고</b> — 최신 종가 기준 평가손익일 뿐, 만기 전에는 확정이 아닙니다.</li>
  </ul>
</div>

<div class="guide-block" id="g-tax">
  <div class="g-kick">06 · TAX</div>
  <h2>ETF 절세 계좌 기초 — ISA·연금저축·IRP·Roth IRA</h2>
  <p>같은 ETF라도 어느 계좌에 담느냐에 따라 세후 수익이 크게 달라집니다. 아래는 2026년 기준 제도의 큰 틀을 요약한 참고용 정리이며, 세법·한도는 개인 소득과 시점에 따라 달라집니다. 구체적인 수치는 <a href="/etf/calculator/">ETF 복리·절세 계산기</a>에서 시뮬레이션할 수 있습니다.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>계좌 (한국)</th><th>납입 한도</th><th>과세·혜택</th><th>주의점</th></tr></thead>
    <tbody>
      <tr><td><b>일반계좌 · 국내상장 ETF</b></td><td>한도 없음</td><td>분배금·매매차익 15.4% (금융소득 2,000만 원 초과 시 종합과세)</td><td>해외ETF 직접투자처럼 양도소득세 신고가 필요 없음</td></tr>
      <tr><td><b>일반계좌 · 미국 직투 ETF</b></td><td>한도 없음</td><td>양도차익 22%(연 250만 원 공제) · 배당 15.4%</td><td>매년 5월 종합소득세 신고, 환율 변동</td></tr>
      <tr><td><b>중개형 ISA</b></td><td>연 2,000만 원 · 총 1억 원</td><td>순이익 200만 원(서민형 400만 원) 비과세, 초과분 9.9% 분리과세</td><td>의무가입 3년, 중도해지 시 추징</td></tr>
      <tr><td><b>연금저축펀드</b></td><td>연 600만 원 (IRP 합산 900만 원)</td><td>납입 세액공제 13.2~16.5% · 과세이연, 인출 시 3.3~5.5%</td><td>55세 이후 연금 수령, 중도인출 제한</td></tr>
      <tr><td><b>IRP</b></td><td>연 1,800만 원 (연금저축과 합산 세액공제 한도 900만 원)</td><td>세액공제 · 과세이연, 일부 위험자산 투자 제한</td><td>퇴직금 운용, 55세 이전 인출 제한</td></tr>
    </tbody>
  </table></div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>계좌 (미국)</th><th>한도 (2026)</th><th>과세</th><th>주의점</th></tr></thead>
    <tbody>
      <tr><td><b>Taxable</b></td><td>—</td><td>배당·양도 15% (보유 기간·소득에 따라)</td><td>한국 거주자는 미국 원천징수 + 국내 신고</td></tr>
      <tr><td><b>Roth IRA</b></td><td>$7,500 (+50세 이상 $1,100)</td><td>인출 시 비과세</td><td>소득 상한(phase-out) 존재</td></tr>
      <tr><td><b>Traditional IRA</b></td><td>$7,500</td><td>납입 공제 · 인출 시 소득세</td><td>세전 납입, 최소 인출(RMD)</td></tr>
      <tr><td><b>401(k)</b></td><td>$24,500 (+50세 이상 $8,000)</td><td>납입액 세전 · 인출 시 과세</td><td>회사 플랜 한도·매칭 확인</td></tr>
    </tbody>
  </table></div>
  <div class="callout info"><b>절세 계좌에서 ETF를 고를 때</b> — 과세이연 계좌에서는 배당·분배금이 재투자되어 세금 없이 복리로 쌓입니다. 배당형 ETF(SCHD·JEPQ 등)와 채권형 ETF를 우선 담는 것이 일반적인 순서입니다. 반대로 연금 계좌에서 레버리지 ETF는 위험자산 투자 한도와 변동성 감쇠 때문에 신중해야 합니다.</div>
  <p class="quiet">※ 세율·한도는 2026년 기준 참고치이며 개인 상황·거주지·세법 개정에 따라 달라집니다. 투자·세무 결정 전에 세무사, 증권사, 국세청·IRS 등 공식 안내를 확인하세요. 이 내용은 투자·세무 자문이 아닙니다.</p>
</div>

<div class="guide-block" id="g-pick">
  <div class="g-kick">07 · CHECKLIST</div>
  <h2>자산군별 ETF 고르는 체크리스트</h2>
  <p>등급은 좋은 출발점이지만 “왜 그 등급인가”를 확인하는 것이 더 중요합니다. 자산군마다 봐야 할 지점이 다릅니다.</p>
  <div class="two-col">
    <div class="mini-card"><b>미국주식 ETF (지수·배당·섹터)</b><p>같은 지수라면 보수율이 낮은 쪽(VOO 0.03% vs SPY 0.0945%). 배당형은 배당률보다 배당 성장률과 보수율을 함께. 섹터 ETF는 200일선·250일 위치와 거래대금 흐름을 상세 카드에서 확인.</p></div>
    <div class="mini-card"><b>해외주식 ETF (국제·신흥국)</b><p>벤치마크(ACWI) 대비 상대강도가 50을 꾸준히 웃도는지. 환헤지 여부, 지역 집중도, 거래량(유동성)을 함께 확인. OOS 백테스트에서 서열이 가장 잘 유지된 자산군.</p></div>
    <div class="mini-card"><b>채권형 · 파킹 ETF</b><p>주식형과 수익률 절대 수준이 다름을 이해할 것. 금리 방향에 민감하므로 200일선과 250일 위치를 중시. 중단기 국채·CD금리형은 변동이 작아 점수 분포가 좁고 S가 드묾.</p></div>
    <div class="mini-card"><b>원자재 ETF (금·원유·구리)</b><p>하위 10% 손실이 −20~−30%대로 큰 자산군. 250일 위치와 거래대금 추세, 참고 구간 폭(band%)을 확인. 금현물 ETF는 배당률 0%로 가치 점수가 낮게 나올 수 있음.</p></div>
    <div class="mini-card"><b>레버리지 · 인버스 ETF</b><p>최대 B등급 상한이 적용된 종목이므로 등급보다 원점수·추세·ATR을 볼 것. 60거래일 정산, 보수율 0.5~1%대, 변동성 감쇠를 항상 염두에 둘 것.</p></div>
    <div class="mini-card"><b>공통 체크 — 비용과 유동성</b><p>보수율, 순자산(AUM), 일평균 거래대금, 괴리율·스프레드. 순자산이 크고 거래대금이 꾸준한 ETF가 호가 차이와 추적오차 모두 유리합니다.</p></div>
  </div>
  <ul class="checklist">
    <li>자산군 칩으로 같은 동네 ETF와 비교했는가</li>
    <li>순자산·거래대금이 충분히 큰가</li>
    <li>보수율과 배당률을 확인했는가</li>
    <li>카드의 5대 통합 점수에서 어느 축이 강하고 약한지 봤는가</li>
    <li>참고 구간(하방 이탈·상단 저항·지지 참고대)과 현재가 위치를 확인했는가</li>
    <li>레버리지·인버스라면 B등급 상한과 60일 정산을 이해했는가</li>
  </ul>
</div>

<div class="faq">
  <h2>자주 묻는 질문</h2>
  <details><summary>등급이 높은 ETF를 사면 무조건 이득인가요?</summary><div class="faq-a">아니요. 등급은 같은 자산군 안의 상대 위치이고 미래 수익을 보장하지 않습니다. 백테스트에서도 일부 자산군은 등급 간 차이가 통계적으로 뚜렷하지 않았고, 현재 검증 기록은 시드 이후 조정 국면을 그대로 보여 줍니다. 등급은 후보를 좁히는 출발점으로 쓰세요.</div></details>
  <details><summary>같은 S&amp;P 500 ETF 중 무엇을 고르나요?</summary><div class="faq-a">VOO(보수율 0.03%)와 SPY(0.0945%)는 같은 지수를 따르지만 비용 차이가 있습니다. 장기 적립이라면 비용이 낮은 쪽이 유리하고, 옵션·유동성·거래 시간대를 중시한다면 SPY를 봅니다. StockTier ETF 점수에서도 VOO가 59.1점 B, SPY가 48.4점 B로 가치 점수 차이 22점 가까이가 나타났습니다.</div></details>
  <details><summary>배당률이 높은 ETF가 무조건 좋은가요?</summary><div class="faq-a">아니요. 커버드콜 ETF는 배당률이 12%를 넘는 경우가 있지만 그 대가로 상승 여력 일부를 포기합니다. 배당률은 가치 축의 절반(전체의 약 0.83%)일 뿐이고, 총수익(가격+분배)과 비용·추세를 함께 봐야 합니다.</div></details>
  <details><summary>검증 기록에서 C가 S보다 수익률이 높았던 이유는?</summary><div class="faq-a">2026-06-26 시드 이후의 짧은 기간에는 시장이 조정을 겪으면서, 이미 많이 떨어진 C등급 ETF가 일부 반등한 경우가 많았습니다. 이는 “C가 좋다”는 뜻이 아니라 표본 기간이 짧고 국면이 한쪽으로 치우쳤다는 신호입니다. 기간이 길어지면 이런 편차가 줄어드는지 지켜보는 것이 검증 기록을 읽는 방법입니다.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETF 티어보드</a>
  <a href="/etf/methodology/">산출 방법론</a>
  <a href="/etf/glossary/">용어사전</a>
  <a href="/etf/calculator/">복리·절세 계산기</a>
</div>
<p class="doc-foot-note">이 가이드는 공개 시세 기반 정량 계산과 검증 방법을 설명하는 교육·정보 목적의 자료이며 매매 추천·투자 자문이 아닙니다. 예시 수치는 2026-12-28 종가 기준입니다.</p>
"""

# ===========================================================================
# EN
# ===========================================================================
GUIDES["body"]["en"] = '<a class="doc-crumb" href="/etf/">‹ ETF tier board</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">ETF GUIDES</div>
  <h1>ETF Guides — Reading Tiers, Costs, Leverage, Track Record and Tax-Sheltered Accounts</h1>
  <p class="doc-lead">What sits behind a tier badge and a score, how to read expense ratios, dividend yields, leverage and the track record, and how to use ETFs inside tax-sheltered accounts: seven guides that make StockTier ETF genuinely useful. Each one is anchored in real numbers and worked examples.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>7 in-depth guides</b></span>
    <span class="pill">Real data examples · 2026-12-28 close</span>
    <span class="pill">Updated <b>2026-12-29</b></span>
  </div>
</div>

<div class="gcards">
  <a class="gcard" href="#g-tiers"><span class="g-eyebrow">01 · TIER BASICS</span><span class="g-title">How to Read S, A, B and C — C is the baseline</span><span class="g-ex">Asset-class relative position, frozen thresholds, why a tier moved today</span><span class="g-meta">5 min</span></a>
  <a class="gcard" href="#g-engine"><span class="g-eyebrow">02 · SCORE ENGINE</span><span class="g-title">How the v8 TrendFlow 95:5 score is calculated</span><span class="g-ex">Walk through VIG at 90.7 and SPY at 48.4 with real inputs</span><span class="g-meta">6 min</span></a>
  <a class="gcard" href="#g-costs"><span class="g-eyebrow">03 · COSTS</span><span class="g-title">Expense ratio, dividend yield, premium/discount, tracking difference</span><span class="g-ex">What 0.03% vs 0.75% costs over 20 years</span><span class="g-meta">5 min</span></a>
  <a class="gcard" href="#g-leverage"><span class="g-eyebrow">04 · LEVERAGE</span><span class="g-title">Leveraged &amp; inverse ETFs — volatility decay and 60-day settlement</span><span class="g-ex">Why a 3x fund loses 5.5% when the index ends flat</span><span class="g-meta">5 min</span></a>
  <a class="gcard" href="#g-track"><span class="g-eyebrow">05 · TRACK RECORD</span><span class="g-title">How to read the track record without hindsight bias</span><span class="g-ex">Observations, settled, win rate, bottom 10% — and how to read a young record</span><span class="g-meta">5 min</span></a>
  <a class="gcard" href="#g-tax"><span class="g-eyebrow">06 · TAX</span><span class="g-title">Tax-sheltered ETF accounts — ISA, pension, IRP, Roth IRA</span><span class="g-ex">Taxable 15.4% vs sheltered accounts, limits and timing</span><span class="g-meta">6 min</span></a>
  <a class="gcard" href="#g-pick"><span class="g-eyebrow">07 · CHECKLIST</span><span class="g-title">An ETF selection checklist by asset class</span><span class="g-ex">US equity, international, bonds, commodities, leverage</span><span class="g-meta">4 min</span></a>
  <a class="gcard" href="/etf/methodology/"><span class="g-eyebrow">REFERENCE</span><span class="g-title">Full methodology</span><span class="g-ex">Formulas, thresholds, backtests and universe rules</span><span class="g-meta">Methodology →</span></a>
</div>

<div class="guide-block" id="g-tiers">
  <div class="g-kick">01 · TIER BASICS</div>
  <h2>How to read S, A, B and C — C is the baseline</h2>
  <p>A StockTier ETF tier does not say “this fund is good or bad” in absolute terms. It says <b>where this fund's trend and flow sit right now inside its own asset class</b>, in four slots: S, A, B, C. That is why the first line of every card always names the asset class — “US Equity”, “Bonds”, “Leveraged · Inverse”.</p>
  <h3>Why C is the most common grade</h3>
  <p>Thresholds are fixed absolute score cut-offs taken from the 15th / 35th / 65th percentiles of the training distribution (2016–2021) and never re-fitted — not a daily re-ranking of today's top 15%. Because each asset class has its own cut-off, grades are not directly comparable across asset classes. The floors are not quotas: they were fixed from a training-period distribution, but on a weak day far fewer ETFs clear the S and A floors and C becomes the largest tier — 60–80% of a market in C is normal when trend and volume are broadly weak. Many C grades mean most funds sit below their asset class's 200-day and volume baselines — a reading of the market's temperature in itself, not a missing-data error.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Tier</th><th>Meaning</th><th>Typical profile</th></tr></thead>
    <tbody>
      <tr><td><b>S</b></td><td>At or above the class's fixed absolute score cut-off</td><td>Above the 200-day MA · top of the 250-day range · volume and turnover confirming</td></tr>
      <tr><td><b>A</b></td><td>Below that, upper rank</td><td>Trend intact but flow or relative strength slightly short</td></tr>
      <tr><td><b>B</b></td><td>Middle</td><td>Trend and flow disagree, or a leverage cap is in effect</td></tr>
      <tr><td><b>C</b></td><td>Below the baseline</td><td>Below the 200-day MA, or weak volume/turnover. The weak-market default</td></tr>
    </tbody>
  </table></div>
  <h3>Same letter, different meaning</h3>
  <p>A bond S and a US equity S share a letter but not a meaning: bond S means “strongest among bond ETFs”, US equity S means “strongest among US equity ETFs”. <b>Never compare tiers across asset classes.</b> Leveraged and inverse funds are capped at B even when the raw score would be S or A, so a “B with an 80-point score” is normal; the “Capped at tier B · B cap applied” badges explain why.</p>
  <h3>Reading tier movers</h3>
  <ul>
    <li>An upgrade such as <b>A → S</b> means the score crossed a threshold versus the previous close. A large score change (e.g. +23.7) signals a sharp shift in flow.</li>
    <li>Downgrades are the mirror image: trend breaking or volume drying up pushed the score below a threshold.</li>
    <li>Tier movers tell you “what is happening now”; the tier itself is a map of “where this fund sits in its class”. Read both together.</li>
  </ul>
  <div class="callout brand"><b>Suggested reading order</b> — ① narrow the neighbourhood with the asset-class chips → ② sort by AUM, score or change to shortlist → ③ open the detail card for the five unified scores and the reference range → ④ check the track record for how the same tiers actually settled.</div>
</div>

<div class="guide-block" id="g-engine">
  <div class="g-kick">02 · SCORE ENGINE</div>
  <h2>How the v8 TrendFlow 95:5 score is calculated</h2>
  <p>The score takes the mean z-score of six core features, maps it through a sigmoid to 0–100, subtracts an 8-point penalty under one condition, and mixes in three auxiliary axes at 5%. That sounds heavy, so let us follow two real ETFs. Figures are as of the 2026-12-28 close.</p>
  <h3>Example 1 — VIG, S tier, 90.7 points</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Feature</th><th class="num">Raw</th><th class="num">Group-median adjusted</th><th class="num">z-score</th></tr></thead>
    <tbody>
      <tr><td>abv200 (above 200-day MA)</td><td class="num">1</td><td class="num">—</td><td class="num">+0.47</td></tr>
      <tr><td>pos250 (250-day position)</td><td class="num">83.9%</td><td class="num">—</td><td class="num">+0.20</td></tr>
      <tr><td>a50 (50&gt;200)</td><td class="num">1</td><td class="num">—</td><td class="num">+0.48</td></tr>
      <tr><td>vr5 (5/20-day volume)</td><td class="num">1.29</td><td class="num">÷ 0.786 = 1.64</td><td class="num">+2.50</td></tr>
      <tr><td>tvt (turnover trend)</td><td class="num">1.49</td><td class="num">÷ 0.700 = 2.14</td><td class="num">+2.50</td></tr>
      <tr><td>dayvol (today's volume)</td><td class="num">1.10</td><td class="num">÷ 0.716 = 1.54</td><td class="num">+0.66</td></tr>
    </tbody>
  </table></div>
  <div class="formula">z̄   = (0.47 + 0.20 + 0.48 + 2.50 + 2.50 + 0.66) / 6 = 1.135
base = 100 × sigmoid(2.2 × 1.135) = 92.39
penalty = 0 (above the 200-day MA)              → TrendFlow = 92.39
aux  = (RS 41.57 + RSI 58.1 + value 76.98) / 3 = 58.88
final = 0.95 × 92.39 + 0.05 × 58.88 = 90.71 → 90.7 → US Equity S (≥71.77)</div>
  <p>Notice that VIG's relative strength (41.57) is actually weak: as a dividend-growth fund it lagged the S&amp;P 500 over the last 10 and 20 sessions. But above the 200-day line, with volume and turnover surging (z capped at 2.5), the trend score lifted the fund to 90.7. <b>Here the 95% weight of trend and flow is visible in a single fund.</b></p>
  <h3>Example 2 — SPY, B tier, 48.4 points</h3>
  <div class="formula">z̄ = −0.031 → base = 100 × sigmoid(−0.068) = 48.31, penalty 0 → TrendFlow 48.31
aux = (RS 50.0 + RSI 56.58 + value 46.03) / 3 = 50.87
final = 0.95 × 48.31 + 0.05 × 50.87 = 48.44 → 48.4 → US Equity B (≥46.84, &lt;59.44)
Same day: VOO (fee 0.03%) 59.13 + aux 58.57 → 59.1 B; QQQ → 10.9 C.</div>
  <p>SPY's relative strength is exactly 50.0 because SPY is the benchmark of its own asset class (US equity): zero excess return means neutral 50. Both VOO and SPY track the S&amp;P 500, yet VOO's 0.03% fee earns a value score of 69.05 against SPY's 46.03 at 0.0945%, a gap of nearly 10 final points. The score agrees with the intuition that for the same index, the cheaper fund is the better one over the years.</p>
  <h3>Where the −8 penalty lands</h3>
  <p>On 2026-12-28 TQQQ's base of 27.09 took the <b>−8 penalty</b>, leaving TrendFlow at 19.09, because it was below the 200-day MA with a 250-day position in the 30–60% zone. Its relative strength was 100.0 that day (large 10/20-day excess return), but the auxiliary layer weighs only 5%, so the final score was 22.0 — C. Exactly the engine's judgement that recovery of the 200-day line and volume matters more than a short pop.</p>
</div>

<div class="guide-block" id="g-costs">
  <div class="g-kick">03 · COSTS</div>
  <h2>Expense ratio, dividend yield, premium/discount, tracking difference</h2>
  <p>Four numbers have no stock equivalent and should be checked first. They quietly eat returns (cost), create cash flow (distribution), or reveal the gap between price and value (premium/discount, tracking).</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Term</th><th>Definition</th><th>Where to see it</th></tr></thead>
    <tbody>
      <tr><td><b>Expense ratio</b> (TER)</td><td>The annual share the issuer deducts for management, custody and index licensing. It is taken from the fund's assets, so it never appears as a bill.</td><td>Detail card · value axis (1.66%)</td></tr>
      <tr><td><b>Dividend yield</b></td><td>Trailing 12-month distributions ÷ price. High for bonds and dividend funds; 0–1% for growth, TR and gold funds.</td><td>Detail card · value axis</td></tr>
      <tr><td><b>Premium / discount</b></td><td>How far the market price sits above or below net asset value (NAV). Widens after the close or when flow rushes in.</td><td>Broker quotes and issuer disclosures before trading</td></tr>
      <tr><td><b>Tracking difference</b></td><td>The gap between the index return and the ETF return — the cumulative effect of fees, trading costs, hedging costs and dividend taxes.</td><td>Issuer reports, long-run return comparisons</td></tr>
    </tbody>
  </table></div>
  <h3>What do 0.03% and 0.75% cost over 20 years?</h3>
  <p>Take 10,000,000 invested at a 7% gross annual return for 20 years. At 0% fees you end with about 38.7M; at 0.03%, 38.5M — almost the same. At 0.75% (a leveraged-ETF level) you end with about 34.2M, <b>4.2M less</b>. Even the gap between SPY's 0.0945% and VOO's 0.03% costs more than 1.5M over 20 years.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Expense ratio</th><th>After 20 years (10M at 7% assumed)</th><th>Difference vs 0%</th></tr></thead>
    <tbody>
      <tr><td>0% (no-fee assumption)</td><td class="num">38.7M</td><td class="num">—</td></tr>
      <tr><td>0.03% (VOO level)</td><td class="num">38.5M</td><td class="num">−0.2M</td></tr>
      <tr><td>0.09% (SPY level)</td><td class="num">38.0M</td><td class="num">−0.7M</td></tr>
      <tr><td>0.15% (KODEX 200 level)</td><td class="num">37.6M</td><td class="num">−1.1M</td></tr>
      <tr><td>0.45%</td><td class="num">35.5M</td><td class="num">−3.2M</td></tr>
      <tr><td>0.75% (TQQQ level)</td><td class="num">34.2M</td><td class="num">−4.5M</td></tr>
    </tbody>
  </table></div>
  <p class="quiet">Illustrative compounding only (KRW, annual, same tax and reinvestment assumptions). Actual results depend on disclosed fees and returns. Run your own numbers in the <a href="/etf/calculator/">ETF compound &amp; tax calculator</a>.</p>
  <h3>Traps when reading Korean ETFs</h3>
  <ul>
    <li><b>Total fee vs headline fee</b> — Korean ETFs include index licensing and brokerage costs in the “total fee”, which can exceed the headline ratio. The ratio on detail pages uses totalFee from the NAVER integration API.</li>
    <li><b>Distributions and tax</b> — Distributions from Korean-listed overseas ETFs face 15.4% dividend income tax; above ₩20M of financial income a year they join aggregate taxation. Direct US investing is taxed differently, so account choice matters.</li>
    <li><b>Hedged (H) vs unhedged</b> — Two S&amp;P 500 ETFs can differ: an (H) currency-hedged version can carry larger tracking difference from hedging costs. Check the category chip and the fund name together.</li>
    <li><b>A 12% yield ETF</b> — JEPQ-style covered-call funds show 12.73%, but give up part of the upside. A high yield is not a high total return.</li>
  </ul>
</div>

<div class="guide-block" id="g-leverage">
  <div class="g-kick">04 · LEVERAGE</div>
  <h2>Leveraged and inverse ETFs — volatility decay and 60-day settlement</h2>
  <p>A leveraged ETF does not deliver “2x or 3x per year”. It follows <b>2x or 3x of the daily move</b>. That single difference changes long-run results completely: when the index rises and falls back to where it started, the leveraged fund does not. That is <b>volatility decay</b>.</p>
  <h3>Volatility decay in numbers</h3>
  <div class="formula">Index: 100 → +10% → 110 → −9.09% → 100   (back to start)
3x ETF: (1 + 0.30) × (1 − 0.2727) = 1.30 × 0.7273 = 0.945 → −5.5%
2x ETF: (1 + 0.20) × (1 − 0.1818) = 1.20 × 0.8182 = 0.9818 → −1.8%

Four quarters of a flat market for a 3x fund:
(0.945)^4 ≈ 0.797 → about −20% in a year while the index is 0%</div>
  <p>In a steady one-way trend leverage helps. The problem is nobody knows when the direction turns, and the loss at the turn is far larger than the index's. In the backtest, bottom-10% losses for S-rated leveraged ETFs over 60 trading days reached −33% to −51%.</p>
  <h3>Two safety rails at StockTier ETF</h3>
  <ul>
    <li><b>Tier-B cap</b> — even when the raw score lands in S or A, the displayed tier stays at B or lower. As of 2026-12-28 all 14 US and 8 Korean leveraged/inverse funds carry the “High-risk leverage · decay warning” and “Capped at tier B” badges (one Korean fund, 418660, currently has the cap applied).</li>
    <li><b>60-day settlement</b> — the track record settles leveraged and inverse funds after 60 trading days, half the 120 used for standard ETFs.</li>
  </ul>
  <h3>Checklist for leveraged ETFs</h3>
  <ul class="checklist">
    <li>Is the 200-day MA and the 250-day position intact? Decay accelerates sharply once the trend breaks.</li>
    <li>Is volatility high (ATR ≥ 6% gets the high-volatility badge)? A wider reference range (band%) means more risk.</li>
    <li>Fees are often 0.5–1%; long holding costs are significant.</li>
    <li>Inverse ETFs earn only while the market falls; in rising markets decay compounds losses.</li>
    <li>Use them as short-term trading tools, not inside long-term regular investing.</li>
  </ul>
</div>

<div class="guide-block" id="g-track">
  <div class="g-kick">05 · TRACK RECORD</div>
  <h2>How to read the track record without hindsight bias</h2>
  <p>The Track Record exists so StockTier ETF <b>never pretends to have predicted the future</b>. Every trading day's close records a tier snapshot for every ETF; standard ETFs settle at the adjusted close 120 trading days later and leveraged/inverse funds after 60. Records are never edited afterwards.</p>
  <h3>The four numbers in the table</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Metric</th><th>Meaning</th><th>Caution when reading</th></tr></thead>
    <tbody>
      <tr><td><b>Observations</b></td><td>Recorded snapshots. All 535 ETFs every trading day means 535 new rows a day.</td><td>Many observations do not mean a mature result; unsettled ones are still open.</td></tr>
      <tr><td><b>Settled</b></td><td>Observations whose 120-day (leverage 60-day) return is final.</td><td>Judge performance by this column.</td></tr>
      <tr><td><b>Avg return · win rate</b></td><td>Mean settled return and the share above zero.</td><td>A high win rate with a low average means losses are bigger than gains.</td></tr>
      <tr><td><b>Bottom 10% avg</b></td><td>Average of the worst 10% of settled observations.</td><td>Largest for leverage and commodities.</td></tr>
    </tbody>
  </table></div>
  <h3>Reading today's record honestly</h3>
  <p>From the 2026-06-26 seed to 2026-12-28 there are 22,500 observations: 2,220 settled and 20,280 open. Settled average return is <b>−11.24%</b> with a 29.8% win rate. By tier: S −4.44% (win rate 48.0%) · A −12.70% · B −17.13% · C +0.39%. The seeded period was broadly a correction, and six months are too short to conclude which tier is better. Not hiding the record or cherry-picking the good stretch is a principle of StockTier ETF.</p>
  <div class="callout warn"><b>Remember overlapping observations.</b> Daily snapshots overlap across the 120-day horizon. The 22,500 rows are not 22,500 independent trials; they are closer to viewing six months of market movement many times over. Statistical confidence grows with the length of the record.</div>
  <ul>
    <li><b>Why 120 days</b> — ETFs are held for regular investing and the long run; 120 days was the balance point between win rate and return in the backtest (the stock board uses 60).</li>
    <li><b>Why 60 days for leverage</b> — volatility decay makes 120-day leveraged holds rare; 60 days matches a trading horizon.</li>
    <li><b>Open returns are reference only</b> — mark-to-market against the latest close, not final until expiry.</li>
  </ul>
</div>

<div class="guide-block" id="g-tax">
  <div class="g-kick">06 · TAX</div>
  <h2>Tax-sheltered ETF accounts — ISA, pension savings, IRP, Roth IRA</h2>
  <p>The same ETF can produce very different after-tax returns depending on which account holds it. Below is a 2026 reference summary of the main structures; tax rates and limits vary by income, residence and year. Model the numbers in the <a href="/etf/calculator/">ETF compound &amp; tax calculator</a>.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Account (Korea)</th><th>Contribution limit</th><th>Tax / benefit</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td><b>Taxable · KR-listed ETF</b></td><td>No limit</td><td>Distributions and gains 15.4% (aggregate above ₩20M financial income)</td><td>No capital-gains filing like direct US investing</td></tr>
      <tr><td><b>Taxable · US direct ETF</b></td><td>No limit</td><td>Capital gains 22% (₩2.5M annual credit) · dividends 15.4%</td><td>Annual May tax return; FX exposure</td></tr>
      <tr><td><b>Brokerage ISA</b></td><td>₩20M a year · ₩100M total</td><td>₩2M (₩4M for low-income) exempt; excess 9.9% separate tax</td><td>3-year lock-up, clawback on early exit</td></tr>
      <tr><td><b>Pension savings fund</b></td><td>₩6M a year (₩9M with IRP)</td><td>13.2–16.5% tax credit · tax-deferred, 3.3–5.5% on withdrawal</td><td>Annuity from 55; early withdrawal restricted</td></tr>
      <tr><td><b>IRP</b></td><td>₩18M a year (₩9M shared credit cap)</td><td>Tax credit · tax-deferred; some risky assets restricted</td><td>Severance funds; withdrawals before 55 restricted</td></tr>
    </tbody>
  </table></div>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Account (US)</th><th>Limit (2026)</th><th>Tax</th><th>Notes</th></tr></thead>
    <tbody>
      <tr><td><b>Taxable</b></td><td>—</td><td>Dividends and gains 15% (by holding period and income)</td><td>Korean residents also report in Korea</td></tr>
      <tr><td><b>Roth IRA</b></td><td>$7,500 (+$1,100 age 50+)</td><td>Tax-free withdrawals</td><td>Income phase-out applies</td></tr>
      <tr><td><b>Traditional IRA</b></td><td>$7,500</td><td>Deductible contributions · taxed on withdrawal</td><td>Pre-tax, RMDs apply</td></tr>
      <tr><td><b>401(k)</b></td><td>$24,500 (+$8,000 age 50+)</td><td>Pre-tax contributions · taxed on withdrawal</td><td>Check plan limits and matching</td></tr>
    </tbody>
  </table></div>
  <div class="callout info"><b>Choosing ETFs inside sheltered accounts</b> — inside tax-deferred accounts, distributions reinvest tax-free and compound. Dividend ETFs (SCHD, JEPQ) and bond ETFs are commonly placed first. Leveraged ETFs inside pension accounts deserve caution because of risky-asset limits and volatility decay.</div>
  <p class="quiet">Rates and limits are 2026 references and vary by individual circumstances, residence and tax law changes. Confirm with a tax adviser, broker or official guidance (NTS, IRS) before deciding. This is not investment or tax advice.</p>
</div>

<div class="guide-block" id="g-pick">
  <div class="g-kick">07 · CHECKLIST</div>
  <h2>An ETF selection checklist by asset class</h2>
  <p>A tier is a good starting point, but checking <i>why</i> it earned that tier matters more. Each asset class has its own points to inspect.</p>
  <div class="two-col">
    <div class="mini-card"><b>US equity ETFs (index · dividend · sector)</b><p>For the same index, pick the lower fee (VOO 0.03% vs SPY 0.0945%). For dividend funds, check dividend growth and fee alongside yield. For sector ETFs, read the 200-day line, 250-day position and turnover flow on the detail card.</p></div>
    <div class="mini-card"><b>International equity ETFs</b><p>Does relative strength versus the benchmark (ACWI) hold above 50? Check currency hedging, regional concentration and liquidity. This class kept its tier ordering best in the OOS backtest.</p></div>
    <div class="mini-card"><b>Bond · cash ETFs</b><p>Understand that absolute return levels differ from equity ETFs. Rate direction drives them, so weight the 200-day line and 250-day position. Short-dated Treasury and CD-rate funds move little, cluster tightly and rarely reach S.</p></div>
    <div class="mini-card"><b>Commodity ETFs (gold · oil · copper)</b><p>Bottom-10% losses reach −20% to −30%. Check the 250-day position, turnover trend and reference range width. Gold funds with a 0% yield score low on the value axis.</p></div>
    <div class="mini-card"><b>Leveraged · inverse ETFs</b><p>Because of the tier-B cap, read the raw score, trend and ATR rather than the tier. Keep 60-day settlement, 0.5–1% fees and volatility decay in mind at all times.</p></div>
    <div class="mini-card"><b>Shared checks — cost and liquidity</b><p>Expense ratio, AUM, average turnover, premium/discount and spread. Large, steadily traded funds win on both spread and tracking difference.</p></div>
  </div>
  <ul class="checklist">
    <li>Did you compare inside the same asset class using the chips?</li>
    <li>Are AUM and turnover large enough?</li>
    <li>Did you check the expense ratio and dividend yield?</li>
    <li>Did you see which of the five unified axes is strong and weak?</li>
    <li>Did you check the reference range (downside reference, resistance, support) against the price?</li>
    <li>If leveraged/inverse: do you understand the B cap and 60-day settlement?</li>
  </ul>
</div>

<div class="faq">
  <h2>Frequently asked questions</h2>
  <details><summary>Is buying a high-tier ETF guaranteed to make money?</summary><div class="faq-a">No. A tier is a relative position inside its asset class and does not guarantee future returns. Even in the backtest some classes showed no clear statistical gap between tiers, and the current track record shows the post-seed correction as it is. Use tiers as a way to shortlist, not as a signal to buy.</div></details>
  <details><summary>Which S&amp;P 500 ETF should I choose?</summary><div class="faq-a">VOO (0.03%) and SPY (0.0945%) track the same index but differ in cost. For long-term regular investing, the cheaper one wins; those who care about options, liquidity or trading hours look to SPY. In StockTier ETF's scores, VOO is 59.1 B and SPY 48.4 B, a value-score gap of about 22 points.</div></details>
  <details><summary>Is a higher dividend yield always better?</summary><div class="faq-a">No. Covered-call ETFs can yield over 12% but give up part of the upside. Yield is only half of the value axis (about 0.83% of the total); look at total return, cost and trend together.</div></details>
  <details><summary>Why did C beat S in the track record?</summary><div class="faq-a">In the short period since the 2026-06-26 seed the market corrected, and some already-beaten C funds bounced. That does not mean C is better; it signals a short, one-sided sample. Watching whether the gap narrows as the record lengthens is how to read the track record.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETF tier board</a>
  <a href="/etf/methodology/">Methodology</a>
  <a href="/etf/glossary/">Glossary</a>
  <a href="/etf/calculator/">Compound &amp; tax calculator</a>
</div>
<p class="doc-foot-note">These guides explain quantitative scoring and validation for educational and informational purposes and are not trading recommendations or investment advice. Example figures are as of the 2026-12-28 close.</p>
"""

# ===========================================================================
# JA
# ===========================================================================
GUIDES["body"]["ja"] = '<a class="doc-crumb" href="/etf/">‹ ETFティアボード</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">ETF GUIDES</div>
  <h1>ETFティアの読み方 — 詳細ガイド</h1>
  <p class="doc-lead">ティアバッジとスコアの裏にあるもの、信託報酬・配当利回り・レバレッジ・実績の読み方、そして節税口座でのETF活用まで。StockTier ETF をしっかり使うための7つのガイドです。各編は実際の数値と計算例につながっています。</p>
  <div class="doc-meta">
    <span class="pill gold"><b>7つの詳細ガイド</b></span>
    <span class="pill">2026-12-28 実データ例</span>
    <span class="pill">更新 <b>2026-12-29</b></span>
  </div>
</div>
<div class="gcards">
  <a class="gcard" href="#g-tiers"><span class="g-eyebrow">01 · TIER BASICS</span><span class="g-title">S・A・B・C の読み方 — C は基準線</span><span class="g-ex">資産クラス内の相対位置・固定境界・本日のティア変動</span><span class="g-meta">5分</span></a>
  <a class="gcard" href="#g-engine"><span class="g-eyebrow">02 · SCORE ENGINE</span><span class="g-title">v8 TrendFlow 95:5 はこう計算される</span><span class="g-ex">VIG 90.7点・SPY 48.4点の実際の計算</span><span class="g-meta">6分</span></a>
  <a class="gcard" href="#g-costs"><span class="g-eyebrow">03 · COSTS</span><span class="g-title">信託報酬・配当利回り・乖離率・追跡誤差</span><span class="g-ex">0.03% と 0.75% の20年後の差</span><span class="g-meta">5分</span></a>
  <a class="gcard" href="#g-leverage"><span class="g-eyebrow">04 · LEVERAGE</span><span class="g-title">レバレッジ・インバース — 変動性減価と60日精算</span><span class="g-ex">指数が元に戻っても3倍ETFは −5.5% の理由</span><span class="g-meta">5分</span></a>
  <a class="gcard" href="#g-track"><span class="g-eyebrow">05 · TRACK RECORD</span><span class="g-title">実績を先読みバイアスなしで読む</span><span class="g-ex">観測・満了・勝率・下位10%、若い記録の読み方</span><span class="g-meta">5分</span></a>
  <a class="gcard" href="#g-tax"><span class="g-eyebrow">06 · TAX</span><span class="g-title">ETF 節税口座の基礎 — ISA・年金貯蓄・IRP・Roth IRA</span><span class="g-ex">一般口座15.4%との差、限度額と課税時点</span><span class="g-meta">6分</span></a>
  <a class="gcard" href="#g-pick"><span class="g-eyebrow">07 · CHECKLIST</span><span class="g-title">資産クラス別 ETF 選びのチェックリスト</span><span class="g-ex">米国株・海外株・債券・コモディティ・レバレッジ</span><span class="g-meta">4分</span></a>
  <a class="gcard" href="/etf/methodology/"><span class="g-eyebrow">REFERENCE</span><span class="g-title">算出方法論の全文</span><span class="g-ex">数式・境界・バックテスト・ユニバース基準</span><span class="g-meta">方法論 →</span></a>
</div>

<div class="guide-block" id="g-tiers">
  <div class="g-kick">01 · TIER BASICS</div>
  <h2>S・A・B・C の読み方 — C は基準線</h2>
  <p>StockTier ETF のティアは「このETFは良い・悪い」を絶対的に言うものではありません。<b>同じ資産クラスの中で、いまのトレンドと流れがどこにあるか</b>を S・A・B・C の4枠で表した相対位置です。だからカードの最初の行には必ず「米国株」「債券」「レバレッジ・インバース」と資産クラスが書かれています。</p>
  <p>境界は学習期間（2016〜2021）の上位15%・35%・65%の位置で定め、再適合しません。境界は割り当てではなく、学習期間の分布から一度定めたものですが、相場が弱い日は S・A の下限を超える ETF が大きく減り C が最大の層になります — トレンドと出来高が全体に弱いとき、市場の60〜80%が C になるのは珍しくありません。C が多いのは、多くのETFが自分の資産クラスの200日線・出来高の基準線の下にあるという意味で、それ自体が市場の体温を示すもので、データ異常ではありません。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>ティア</th><th>意味</th><th>一般的な特徴</th></tr></thead>
    <tbody>
      <tr><td><b>S</b></td><td>資産クラス上位15%水準の固定境界以上</td><td>200日線の上・250日レンジ上位・出来高と売買代金の裏付け</td></tr>
      <tr><td><b>A</b></td><td>その下の上位</td><td>トレンドは生きているが流れや相対強度がやや不足</td></tr>
      <tr><td><b>B</b></td><td>中位</td><td>トレンドと流れが食い違う、またはレバレッジ上限が適用された位置</td></tr>
      <tr><td><b>C</b></td><td>基準以下</td><td>200日線の下、または出来高・代金が不振。弱い相場の既定値</td></tr>
    </tbody>
  </table></div>
  <p>同じ S でも意味は違います。債券の S は「債券ETFの中で最も強い」、米国株の S は「米国株ETFの中で最も強い」です。<b>資産クラスをまたいだ比較は禁物です。</b>レバレッジ・インバースは元スコアが S・A でも表示ティアが最大 B に制限されるため、「B なのにスコア80点」が起こります。そのとき「上限B評価・B上限適用」バッジが理由を教えてくれます。</p>
  <p><b>ティア変動（Tier Movers）の見方</b>：A → S のような上昇は前日終値比でスコアが境界を越えたという意味で、点数変化幅（例 +23.7）が大きいほど流れが急変したことを示します。下がる場合はトレンドが折れたか出来高が細った場合です。ティア変動は「いま何が起きているか」、ティアは「このETFが自分の資産クラスでどこにいるか」の地図。両方を一緒に見ます。</p>
  <div class="callout brand"><b>おすすめの読み順</b> — ①資産クラスのチップで範囲を絞る → ②純資産・スコア・騰落率で並べ替えて候補を出す → ③詳細カードで5大統合スコアと参考レンジを確認 → ④実績で同じティアが実際にどう精算されたかを見る。</div>
</div>

<div class="guide-block" id="g-engine">
  <div class="g-kick">02 · SCORE ENGINE</div>
  <h2>v8 TrendFlow 95:5 はこう計算される</h2>
  <p>6つのコア指標の z スコア平均をシグモイドで 0〜100 に変換し、条件付きで8点ペナルティを引き、補助3軸を5%だけ混ぜる構造です。実際のETF2本で追ってみます（2026-12-28終値基準）。</p>
  <h3>例1 — VIG、S評価 90.7点</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>ファクター</th><th class="num">元の値</th><th class="num">グループ中央値補正</th><th class="num">z</th></tr></thead>
    <tbody>
      <tr><td>abv200（200日線の上）</td><td class="num">1</td><td class="num">—</td><td class="num">+0.47</td></tr>
      <tr><td>pos250（250日位置）</td><td class="num">83.9%</td><td class="num">—</td><td class="num">+0.20</td></tr>
      <tr><td>a50（50&gt;200）</td><td class="num">1</td><td class="num">—</td><td class="num">+0.48</td></tr>
      <tr><td>vr5（5/20日出来高）</td><td class="num">1.29</td><td class="num">÷ 0.786 = 1.64</td><td class="num">+2.50</td></tr>
      <tr><td>tvt（売買代金トレンド）</td><td class="num">1.49</td><td class="num">÷ 0.700 = 2.14</td><td class="num">+2.50</td></tr>
      <tr><td>dayvol（当日出来高）</td><td class="num">1.10</td><td class="num">÷ 0.716 = 1.54</td><td class="num">+0.66</td></tr>
    </tbody>
  </table></div>
  <div class="formula">z̄ = 1.135 → base = 100 × sigmoid(2.2 × 1.135) = 92.39, penalty 0 → TrendFlow 92.39
aux = (RS 41.57 + RSI 58.1 + バリュー 76.98) / 3 = 58.88
最終 = 0.95 × 92.39 + 0.05 × 58.88 = 90.71 → 90.7 → 米国株 S（≥71.77）</div>
  <p>VIG の相対強度（41.57）はむしろ弱めです。配当成長ETFとして直近10・20日は S&amp;P 500 に劣後しました。しかし200日線の上、出来高・売買代金の急増（z は 2.5 で上限）がトレンド点を押し上げ 90.7 になりました。<b>点数の95%をトレンドと流れが握る</b>ことがそのまま見えます。</p>
  <h3>例2 — SPY、B評価 48.4点</h3>
  <div class="formula">z̄ = −0.031 → base = 48.31, penalty 0 → TrendFlow 48.31
aux = (RS 50.0 + RSI 56.58 + バリュー 46.03) / 3 = 50.87
最終 = 0.95 × 48.31 + 0.05 × 50.87 = 48.44 → 48.4 → 米国株 B（46.84以上59.44未満）
同日 VOO（信託報酬0.03%）59.13 + 補助58.57 → 59.1 B、QQQ は 10.9 C。</div>
  <p>SPY の相対強度がちょうど 50.0 なのは、SPY が米国株クラスのベンチマークそのものだからです。同じ S&amp;P 500 を追っても、VOO は信託報酬 0.03% でバリュー 69.05、SPY は 0.0945% で 46.03。最終点で10点近く差が付きます。</p>
  <p><b>−8点ペナルの位置</b>：同日の TQQQ は base 27.09 から −8 が引かれ TrendFlow 19.09 でした（200日線の下・250日位置30〜60%）。相対強度は 100.0 でも補助軸の重みは 5% のみで最終 22.0 の C。「短い反発より200日線と出来高の回復が重要」という判断が表れています。</p>
</div>

<div class="guide-block" id="g-costs">
  <div class="g-kick">03 · COSTS</div>
  <h2>信託報酬・配当利回り・乖離率・追跡誤差 — ETF 固有のコストを読む</h2>
  <p>株式にはない4つの数字をまず確認します。毎年静かにリターンを削るもの（コスト）、現金収入を作るもの（分配）、価格と実質価値の差を教えるもの（乖離・追跡）です。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>用語</th><th>定義</th><th>確認場所</th></tr></thead>
    <tbody>
      <tr><td><b>信託報酬</b>（TER）</td><td>運用会社が毎年差し引く管理・保管・指数使用料。価格に織り込まれ見えません。</td><td>詳細カード・バリュー軸（1.66%）</td></tr>
      <tr><td><b>配当利回り</b></td><td>直近12か月の分配金 ÷ 現在価格。債券型・配当型は高く、成長株ETF・TR・金現物は0〜1%台。</td><td>詳細カード・バリュー軸</td></tr>
      <tr><td><b>乖離率</b></td><td>市場価格が純資産価値（NAV）より高い/安い度合い。大引け後や資金流入が集中するとき開きます。</td><td>取引前に証券会社の気配・開示を確認</td></tr>
      <tr><td><b>追跡誤差</b></td><td>指数リターンとETFリターンの差。報酬・売買コスト・為替ヘッジ費用・分配課税の累積。</td><td>運用会社の報告書、長期リターン比較</td></tr>
    </tbody>
  </table></div>
  <h3>0.03% と 0.75% は20年でどれだけ違うか</h3>
  <p>1,000万ウォンを年7%で20年とすると、信託報酬0%なら約3,870万ウォン、0.03%なら3,850万ウォンでほぼ同じ。0.75%（レバレッジ水準）なら約3,420万ウォンで <b>450万ウォン</b>少なくなります。SPY の 0.0945% と VOO の 0.03% の差も20年で110万ウォン以上になります（単純計算の例示です）。詳しくは<a href="/etf/calculator/">複利・節税シミュレーター</a>で。</p>
  <div class="callout info"><b>韓国ETFを見るときの注意</b> — ①「総報酬」には指数使用料・取引手数料が含まれ表示の比率より高くなる場合があります。詳細ページは NAVER 統合APIの totalFee 基準。②韓国上場の海外ETFの分配金は配当所得税15.4%の対象で、金融所得が年2,000万ウォンを超えると総合課税。③(H) 為替ヘッジ型はヘッジ費用で追跡誤差が大きくなることがあります。④カバードコールETF（JEPQ など）は配当利回り12.73%でも上昇余地の一部を手放しています。高い配当利回りは高い総リターンを意味しません。</div>
</div>

<div class="guide-block" id="g-leverage">
  <div class="g-kick">04 · LEVERAGE</div>
  <h2>レバレッジ・インバース ETF — 変動性減価と60日精算</h2>
  <p>レバレッジETFは「年2倍・3倍」ではなく<b>毎日の変動を2倍・3倍</b>で追う設計です。この一文の違いが長期保有の結果を一変させます。指数が上がって下がって元に戻っても、レバレッジETFは元に戻れません。これが<b>変動性減価</b>です。</p>
  <div class="formula">指数: 100 → +10% → 110 → −9.09% → 100（元に戻る）
3倍ETF: (1 + 0.30) × (1 − 0.2727) = 0.945 → −5.5%
2倍ETF: (1 + 0.20) × (1 − 0.1818) = 0.9818 → −1.8%
4四半期ずっと横ばいなら (0.945)^4 ≈ 0.797 → 1年で約 −20%（指数は0%）</div>
  <p>一方向の強い相場ではレバレッジは有利です。問題は方向がいつ転ぶか誰も分からず、転んだ瞬間の損失が指数よりはるかに大きいことです。バックテストではレバレッジの S 評価の下位10%損失は60取引日で −33〜−51% でした。</p>
  <ul>
    <li><b>上限B</b> — 元スコアが S・A でも表示ティアは B 止まり。2026-12-28 の米国14本・韓国8本すべてに「高リスク・レバレッジ減価注意」「上限B評価」バッジ（現在上限が発動したのは韓国 418660 の1本）。</li>
    <li><b>60取引日精算</b> — 実績ではレバレッジ・インバースを一般ETFの120日ではなく60日で満了精算します。</li>
  </ul>
  <ul class="checklist">
    <li>200日線と250日位置が崩れていないか（崩れると減価が急速に進む）</li>
    <li>ATR 6%以上の高ボラティリティか、参考レンジの幅（band%）は広くないか</li>
    <li>信託報酬が0.5〜1%台のことが多く長期保有コストが大きい</li>
    <li>インバースは下落相場でしか利益を出せず、上昇相場では減価で損失が積み上がる</li>
    <li>短期トレーディングの道具としてのみ使い、積立・長期投資と混ぜない</li>
  </ul>
</div>

<div class="guide-block" id="g-track">
  <div class="g-kick">05 · TRACK RECORD</div>
  <h2>実績を先読みバイアスなしで読む法</h2>
  <p>実績（Track Record）は StockTier ETF が<b>未来を当てたふりをしないため</b>の仕組みです。毎取引日の終値で全銘柄のティアを記録し、一般ETFは120取引日後、レバレッジは60取引日後の調整終値で精算します。記録は後から書き換えません。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>指標</th><th>意味</th><th>読むときの注意</th></tr></thead>
    <tbody>
      <tr><td><b>観測</b></td><td>記録されたスナップショット数。毎日535本すべてなので1日535件増えます。</td><td>観測が多い＝成熟した結果ではありません。満了前は進行中です。</td></tr>
      <tr><td><b>満了精算</b></td><td>120取引日（レバレッジ60日）が経過しリターンが確定した観測。</td><td>本当の成績はこの列で見ます。</td></tr>
      <tr><td><b>平均リターン・勝率</b></td><td>満了リターンの平均と0超の割合。</td><td>勝率が高くても平均が低ければ、負けと勝ちの幅が違うという意味です。</td></tr>
      <tr><td><b>下位10%平均</b></td><td>最悪10%の平均。</td><td>レバレッジ・コモディティで特に大きくなります。</td></tr>
    </tbody>
  </table></div>
  <p><b>今日の実績を正直に読む</b> — 2026-06-26 のシードから 2026-12-28 まで累積観測 22,500件のうち満了 2,220件、進行 20,280件。満了平均リターンは <b>−11.24%</b>、勝率 29.8%。ティア別では S −4.44%（勝率48.0%）・A −12.70%・B −17.13%・C +0.39% でした。シード以降はおおむね調整局面で、半年ほどの記録で優劣を結論するには早すぎます。記録を隠さず良い期間だけ見せることをしないのが方針です。</p>
  <div class="callout warn"><b>重複観測を忘れないでください。</b>毎日のスナップショットは120日の満期が重なります。22,500件は独立した22,500回の試行ではなく、6か月の相場を何度も重ねて見たものに近いです。統計的な確信は記録が長くなるほど高まります。ETFに120日、レバレッジに60日を使うのは、ETFは積立・長期保有が多く、120日が勝率とリターンの均衡点だったためです。</div>
</div>

<div class="guide-block" id="g-tax">
  <div class="g-kick">06 · TAX</div>
  <h2>ETF 節税口座の基礎 — ISA・年金貯蓄・IRP・Roth IRA</h2>
  <p>同じETFでも口座によって税引後リターンは大きく変わります。以下は2026年基準の制度の大枠をまとめた参考であり、税率・限度額は所得や時点で変わります。数値は<a href="/etf/calculator/">ETF 複利・節税シミュレーター</a>で試せます。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>口座（韓国）</th><th>限度額</th><th>課税・特典</th><th>注意点</th></tr></thead>
    <tbody>
      <tr><td><b>一般口座・国内上場ETF</b></td><td>なし</td><td>分配金・売買差益 15.4%（金融所得2,000万ウォン超は総合課税）</td><td>米国直接投資のような譲渡所得税申告は不要</td></tr>
      <tr><td><b>一般口座・米国直接ETF</b></td><td>なし</td><td>譲渡益 22%（年250万ウォン控除）・配当 15.4%</td><td>毎年5月に総合所得税申告、為替変動</td></tr>
      <tr><td><b>仲介型 ISA</b></td><td>年2,000万・総1億ウォン</td><td>純利益200万ウォン（低所得400万）非課税、超過分 9.9% 分離課税</td><td>義務加入3年、中途解約で追徴</td></tr>
      <tr><td><b>年金貯蓄ファンド</b></td><td>年600万（IRP合算900万）</td><td>税額控除13.2〜16.5%・課税繰延、引出時3.3〜5.5%</td><td>55歳以降に年金受取、中途引出制限</td></tr>
      <tr><td><b>IRP</b></td><td>年1,800万（年金貯蓄と合算控除限度900万）</td><td>税額控除・課税繰延、一部リスク資産に制限</td><td>退職金運用、55歳前の引出制限</td></tr>
    </tbody>
  </table></div>
  <div class="callout info"><b>節税口座で ETF を選ぶとき</b> — 課税繰延口座では分配金・配当が非課税で再投資され複利で積み上がります。配当型ETF（SCHD・JEPQなど）と債券ETFを優先的に置くのが一般的です。逆に年金口座でのレバレッジETFはリスク資産の制限と変動性減価のため慎重に。</div>
  <p class="quiet">※ 税率・限度額は2026年基準の参考値で、個人の状況・居住地・税制改正で変わります。投資・税務の決定前に税理士・証券会社・国税庁・IRS の公式案内を確認してください。本内容は投資・税務助言ではありません。</p>
</div>

<div class="guide-block" id="g-pick">
  <div class="g-kick">07 · CHECKLIST</div>
  <h2>資産クラス別 ETF 選びのチェックリスト</h2>
  <div class="two-col">
    <div class="mini-card"><b>米国株 ETF（指数・配当・セクター）</b><p>同じ指数なら信託報酬の低い方（VOO 0.03% vs SPY 0.0945%）。配当型は利回りより増配と報酬を一緒に。セクターETFは詳細カードで200日線・250日位置・売買代金の流れを確認。</p></div>
    <div class="mini-card"><b>海外株 ETF（国際・新興国）</b><p>ベンチマーク（ACWI）比の相対強度が50を上回り続けるか。為替ヘッジの有無、地域集中、流動性も確認。OOS で順序が最も保たれたクラスです。</p></div>
    <div class="mini-card"><b>債券・待機 ETF</b><p>株式型と絶対リターンの水準が違うことを理解する。金利方向に敏感なので200日線と250日位置を重視。短期国債・CD金利型は変動が小さく S は稀。</p></div>
    <div class="mini-card"><b>コモディティ ETF（金・原油・銅）</b><p>下位10%損失が −20〜−30%台と大きい。250日位置、売買代金トレンド、参考レンジ幅（band%）を確認。金現物は配当0%でバリュー点が低く出ることがあります。</p></div>
    <div class="mini-card"><b>レバレッジ・インバース</b><p>上限Bがかかるのでティアより元スコア・トレンド・ATR を見ること。60日精算、報酬0.5〜1%台、変動性減価を常に念頭に。</p></div>
    <div class="mini-card"><b>共通 — コストと流動性</b><p>信託報酬、純資産（AUM）、平均売買代金、乖離率・スプレッド。大きく安定して売買されるETFが気配値と追跡誤差の両方で有利です。</p></div>
  </div>
  <ul class="checklist">
    <li>資産クラスのチップで同じ仲間と比べたか</li>
    <li>純資産・売買代金は十分か</li>
    <li>信託報酬と配当利回りを確認したか</li>
    <li>5大統合スコアでどの軸が強く弱いか見たか</li>
    <li>参考レンジ（下値参考・上値抵抗・サポート）と現在位置を確認したか</li>
    <li>レバレッジなら上限Bと60日精算を理解したか</li>
  </ul>
</div>

<div class="faq">
  <h2>よくある質問</h2>
  <details><summary>ティアが高いETFを買えば必ず儲かりますか？</summary><div class="faq-a">いいえ。ティアは資産クラス内の相対位置で、将来のリターンを保証しません。バックテストでも一部クラスはティア間に明確な統計差がなく、現在の実績はシード後の調整局面をそのまま示しています。候補を絞る出発点として使ってください。</div></details>
  <details><summary>同じ S&amp;P 500 ETF はどれを選ぶ？</summary><div class="faq-a">VOO（0.03%）と SPY（0.0945%）は同じ指数ですが費用が違います。長期積立なら安い方が有利で、オプション・流動性・取引時間を重視するなら SPY です。スコアでも VOO 59.1 B・SPY 48.4 B とバリュー差が約22点出ました。</div></details>
  <details><summary>配当利回りが高いETFは良いのですか？</summary><div class="faq-a">いいえ。カバードコールETFは利回り12%超でも上昇余地の一部を手放します。利回りはバリュー軸の半分（全体の約0.83%）にすぎず、総リターン・費用・トレンドを一緒に見る必要があります。</div></details>
  <details><summary>実績で C が S より良かった理由は？</summary><div class="faq-a">2026-06-26 シード以降の短い期間に調整があり、すでに下落した C が反発した例が多かったためです。「C が良い」ではなく、標本が短く局面が偏ったというシグナルです。期間が延びて差が縮むかを見守ります。</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETFティアボード</a>
  <a href="/etf/methodology/">算出方法論</a>
  <a href="/etf/glossary/">用語集</a>
  <a href="/etf/calculator/">複利・節税シミュレーター</a>
</div>
<p class="doc-foot-note">本ガイドは公開相場に基づく定量計算と検証方法を説明する教育・情報目的の資料であり、売買推奨・投資助言ではありません。例示数値は 2026-12-28 終値基準です。</p>
"""

# ===========================================================================
# ZH
# ===========================================================================
GUIDES["body"]["zh"] = '<a class="doc-crumb" href="/etf/">‹ ETF 分级看板</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">ETF GUIDES</div>
  <h1>ETF 分级阅读 — 深度指南</h1>
  <p class="doc-lead">分级标签与评分背后是什么、费率·股息率·杠杆·战绩该怎么读、如何在节税账户中使用 ETF —— 用好 StockTier ETF 的七篇指南。每篇都配有真实数据与计算示例。</p>
  <div class="doc-meta">
    <span class="pill gold"><b>7 篇深度指南</b></span>
    <span class="pill">2026-12-28 真实数据示例</span>
    <span class="pill">更新 <b>2026-12-29</b></span>
  </div>
</div>
<div class="gcards">
  <a class="gcard" href="#g-tiers"><span class="g-eyebrow">01 · TIER BASICS</span><span class="g-title">读懂 S·A·B·C —— C 是基准线</span><span class="g-ex">资产类别内相对位置、固定门槛、今日分级变动</span><span class="g-meta">5 分钟</span></a>
  <a class="gcard" href="#g-engine"><span class="g-eyebrow">02 · SCORE ENGINE</span><span class="g-title">v8 TrendFlow 95:5 是这样算出来的</span><span class="g-ex">用 VIG 90.7 分、SPY 48.4 分演算一遍</span><span class="g-meta">6 分钟</span></a>
  <a class="gcard" href="#g-costs"><span class="g-eyebrow">03 · COSTS</span><span class="g-title">费率·股息率·折溢价·跟踪误差</span><span class="g-ex">0.03% 与 0.75% 在 20 年后的差距</span><span class="g-meta">5 分钟</span></a>
  <a class="gcard" href="#g-leverage"><span class="g-eyebrow">04 · LEVERAGE</span><span class="g-title">杠杆·反向 ETF —— 波动损耗与 60 日结算</span><span class="g-ex">指数回到原点，3 倍 ETF 为何亏 5.5%</span><span class="g-meta">5 分钟</span></a>
  <a class="gcard" href="#g-track"><span class="g-eyebrow">05 · TRACK RECORD</span><span class="g-title">如何不带后见之明地解读战绩</span><span class="g-ex">观测·到期·胜率·后 10%，以及年轻记录的读法</span><span class="g-meta">5 分钟</span></a>
  <a class="gcard" href="#g-tax"><span class="g-eyebrow">06 · TAX</span><span class="g-title">ETF 节税账户基础 —— ISA·养老金·IRP·Roth IRA</span><span class="g-ex">普通账户 15.4% 与节税账户、额度与课税时点</span><span class="g-meta">6 分钟</span></a>
  <a class="gcard" href="#g-pick"><span class="g-eyebrow">07 · CHECKLIST</span><span class="g-title">按资产类别的 ETF 筛选清单</span><span class="g-ex">美股·海外股·债券·商品·杠杆五类</span><span class="g-meta">4 分钟</span></a>
  <a class="gcard" href="/etf/methodology/"><span class="g-eyebrow">REFERENCE</span><span class="g-title">查看完整计算方法</span><span class="g-ex">公式、门槛、回测与标的池规则全文</span><span class="g-meta">方法论 →</span></a>
</div>

<div class="guide-block" id="g-tiers">
  <div class="g-kick">01 · TIER BASICS</div>
  <h2>读懂 S·A·B·C —— C 是基准线</h2>
  <p>StockTier ETF 的分级不绝对地说“这只 ETF 好不好”，而是表示<b>在同类资产中，当下的趋势与量能处于什么位置</b>的四个格子。因此卡片第一行总写着“美国股票”“债券”“杠杆·反向”等所属资产类别。</p>
  <p>门槛设在训练期（2016–2021）分布的前 15%·35%·65% 处，并且不再拟合。门槛不是配额：它只在训练期分布上固定一次，但行情走弱时越过 S·A 门槛的 ETF 大幅减少，C 成为最大的一组——趋势与成交量普遍偏弱时，市场有 60–80% 为 C 并不罕见。C 多意味着多数 ETF 位于其类别的 200 日线与量能基线下方，本身就是市场温度计，而非数据异常。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>分级</th><th>含义</th><th>常见特征</th></tr></thead>
    <tbody>
      <tr><td><b>S</b></td><td>达到按类别前 15% 设定的固定门槛</td><td>200 日线上方 · 250 日区间上部 · 成交量与成交额配合</td></tr>
      <tr><td><b>A</b></td><td>其下的上位</td><td>趋势尚在，但量能或相对强度略欠缺</td></tr>
      <tr><td><b>B</b></td><td>中位</td><td>趋势与量能背离，或杠杆上限生效</td></tr>
      <tr><td><b>C</b></td><td>基准以下</td><td>200 日线下方或量能不济，弱市中的默认值</td></tr>
    </tbody>
  </table></div>
  <p>同样是 S，含义不同：债券 S 是“债券 ETF 中最强”，美股 S 是“美股 ETF 中最强”。<b>不要跨资产类别比较分级。</b>杠杆·反向即使原始得分达到 S·A，显示分级也最高为 B，因此会出现“B 级但 80 分”；“最高B级上限·应用B上限”标签会说明原因。</p>
  <p><b>分级变动（Tier Movers）</b>：A → S 的上调意味着相对前收盘分数跨过门槛，分数变化幅度（如 +23.7）越大说明量能变化越急；下调则相反。分级变动看“现在正在发生什么”，分级本身看“这只 ETF 站在自己类别何处”，两者要一起看。</p>
  <div class="callout brand"><b>推荐阅读顺序</b> — ①用资产类别标签缩小范围 → ②按净资产·分数·涨跌幅排序挑候选 → ③在详情卡看五大综合评分与参考区间 → ④到战绩页看同一分级实际如何结算。</div>
</div>

<div class="guide-block" id="g-engine">
  <div class="g-kick">02 · SCORE ENGINE</div>
  <h2>v8 TrendFlow 95:5 是这样算出来的</h2>
  <p>把六个核心因子的 z 分均值送入 sigmoid 映射为 0~100，按条件扣除 8 分罚分，再混入 5% 的辅助三轴。用两只真实 ETF 走一遍（2026-12-28 收盘）。</p>
  <h3>例 1 — VIG，S 级 90.7 分</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>因子</th><th class="num">原始值</th><th class="num">组中位数校正</th><th class="num">z 分</th></tr></thead>
    <tbody>
      <tr><td>abv200（200 日线上方）</td><td class="num">1</td><td class="num">—</td><td class="num">+0.47</td></tr>
      <tr><td>pos250（250 日位置）</td><td class="num">83.9%</td><td class="num">—</td><td class="num">+0.20</td></tr>
      <tr><td>a50（50&gt;200）</td><td class="num">1</td><td class="num">—</td><td class="num">+0.48</td></tr>
      <tr><td>vr5（5/20 日成交量）</td><td class="num">1.29</td><td class="num">÷ 0.786 = 1.64</td><td class="num">+2.50</td></tr>
      <tr><td>tvt（成交额趋势）</td><td class="num">1.49</td><td class="num">÷ 0.700 = 2.14</td><td class="num">+2.50</td></tr>
      <tr><td>dayvol（当日成交量）</td><td class="num">1.10</td><td class="num">÷ 0.716 = 1.54</td><td class="num">+0.66</td></tr>
    </tbody>
  </table></div>
  <div class="formula">z̄ = 1.135 → base = 100 × sigmoid(2.2 × 1.135) = 92.39，罚分 0 → TrendFlow 92.39
aux = (RS 41.57 + RSI 58.1 + 估值 76.98) / 3 = 58.88
最终 = 0.95 × 92.39 + 0.05 × 58.88 = 90.71 → 90.7 → 美国股票 S（≥71.77）</div>
  <p>VIG 的相对强度（41.57）偏弱：作为股息增长 ETF，近 10·20 日落后于 S&amp;P 500。但站上 200 日线、成交量与成交额激增（z 封顶 2.5）把趋势分推高到 90.7。<b>95% 的权重在趋势与量能，这一只就能看出来。</b></p>
  <h3>例 2 — SPY，B 级 48.4 分</h3>
  <div class="formula">z̄ = −0.031 → base = 48.31，罚分 0 → TrendFlow 48.31
aux = (RS 50.0 + RSI 56.58 + 估值 46.03) / 3 = 50.87
最终 = 0.95 × 48.31 + 0.05 × 50.87 = 48.44 → 48.4 → 美国股票 B（≥46.84，&lt;59.44）
同日 VOO（费率 0.03%）59.13 + 辅助 58.57 → 59.1 B；QQQ → 10.9 C。</div>
  <p>SPY 的相对强度恰为 50.0，因为它就是该资产类别的基准，超额收益为 0。同样跟踪 S&amp;P 500，VOO 费率 0.03% 得估值 69.05，SPY 0.0945% 得 46.03，最终分差近 10 分。</p>
  <p><b>−8 分罚分的位置</b>：同日 TQQQ 的基础分 27.09 扣减 −8，TrendFlow 19.09（处于 200 日线下方且 250 日位置 30~60%）。其相对强度为 100.0，但辅助轴仅占 5%，最终 22.0 为 C —— 引擎认为 200 日线与量能恢复比短线反弹更重要。</p>
</div>

<div class="guide-block" id="g-costs">
  <div class="g-kick">03 · COSTS</div>
  <h2>费率·股息率·折溢价·跟踪误差 —— 读懂 ETF 特有成本</h2>
  <div class="tbl-wrap"><table>
    <thead><tr><th>术语</th><th>定义</th><th>查看处</th></tr></thead>
    <tbody>
      <tr><td><b>费率</b>（TER）</td><td>管理·托管·指数许可费，按年从基金资产中扣除，价格里已反映。</td><td>详情卡 · 估值轴（1.66%）</td></tr>
      <tr><td><b>股息率</b></td><td>近 12 个月分配 ÷ 价格。债券型·股息型较高，成长·TR·黄金现货多为 0~1%。</td><td>详情卡 · 估值轴</td></tr>
      <tr><td><b>折溢价</b></td><td>市价高于或低于净值（NAV）的程度，收盘后或资金集中时扩大。</td><td>交易前看券商报价与发行方公告</td></tr>
      <tr><td><b>跟踪误差</b></td><td>指数收益与 ETF 收益之差：费率、交易成本、汇率对冲、股息税等累积。</td><td>发行方报告、长期收益对比</td></tr>
    </tbody>
  </table></div>
  <p><b>0.03% 与 0.75% 在 20 年后差多少</b>：1,000 万以年 7% 复利 20 年，0% 费率约 3,870 万，0.03% 约 3,850 万几乎相同；0.75%（杠杆水平）约 3,420 万，<b>少 450 万</b>。SPY 的 0.0945% 与 VOO 的 0.03% 在 20 年也差 110 万以上（简单示例，非逐月复利）。可在<a href="/etf/calculator/">复利与节税计算器</a>中自行计算。</p>
  <div class="callout info"><b>看韩国 ETF 的注意点</b> — ①“总报酬”包含指数使用与交易费用，可能高于标示比率；详情页按 NAVER 综合 API 的 totalFee。②韩国上市海外 ETF 的分配征收 15.4% 股息所得税，金融所得年超 2,000 万韩元综合课税。③(H) 汇率对冲型可能因对冲成本放大跟踪误差。④备兑看涨 ETF（如 JEPQ）股息率 12.73%，代价是放弃部分上涨空间，高股息率不等于高总收益。</div>
</div>

<div class="guide-block" id="g-leverage">
  <div class="g-kick">04 · LEVERAGE</div>
  <h2>杠杆·反向 ETF —— 波动损耗与 60 日结算</h2>
  <p>杠杆 ETF 并非“每年 2 倍·3 倍”，而是<b>追踪每日波动的 2 倍·3 倍</b>。这一句话的差别彻底改变长期结果：指数涨跌后回到原点，杠杆基金却回不去 —— 这就是<b>波动损耗</b>。</p>
  <div class="formula">指数：100 → +10% → 110 → −9.09% → 100（回到原点）
3 倍 ETF：(1 + 0.30) × (1 − 0.2727) = 0.945 → −5.5%
2 倍 ETF：(1 + 0.20) × (1 − 0.1818) = 0.9818 → −1.8%
连续四个季度横盘：(0.945)^4 ≈ 0.797 → 一年约 −20%（指数 0%）</div>
  <p>单边强势中杠杆有利，但没人知道方向何时反转，反转瞬间的亏损远大于指数。回测中杠杆 S 级的后 10% 亏损在 60 个交易日达 −33%~−51%。</p>
  <ul>
    <li><b>最高 B 级上限</b> —— 原始分数达 S·A 时显示分级仍为 B 或更低。2026-12-28 美国 14 只、韩国 8 只杠杆·反向全部带“高风险杠杆·损耗注意”“最高B级上限”标签（当前触发上限的为韩国 418660 一只）。</li>
    <li><b>60 日结算</b> —— 战绩按 60 个交易日结算，而非普通 ETF 的 120 日。</li>
  </ul>
  <ul class="checklist">
    <li>200 日线与 250 日位置是否完好（破位后损耗加剧）</li>
    <li>ATR ≥6% 的高波动、参考区间宽度（band%）是否过大</li>
    <li>费率常在 0.5~1%，长期持有成本高</li>
    <li>反向 ETF 只在下跌市中获利，上涨市中损耗累积</li>
    <li>只作短线工具，不与定投·长期投资混用</li>
  </ul>
</div>

<div class="guide-block" id="g-track">
  <div class="g-kick">05 · TRACK RECORD</div>
  <h2>如何不带后见之明地解读战绩</h2>
  <p>战绩（Track Record）是 StockTier ETF <b>不假装预测未来</b>的机制：每个交易日收盘记录全部 ETF 的分级快照，普通 ETF 在 120 个交易日后、杠杆在 60 个交易日后以调整收盘价结算，记录事后不改。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>指标</th><th>含义</th><th>阅读注意</th></tr></thead>
    <tbody>
      <tr><td><b>观测</b></td><td>已记录的快照，每天 535 只全部记录，每日增加 535 条。</td><td>观测多不等于结果成熟，未到期者仍在进行。</td></tr>
      <tr><td><b>到期结算</b></td><td>已过 120 日（杠杆 60 日）收益确定的观测。</td><td>真正的成绩看这一列。</td></tr>
      <tr><td><b>平均收益·胜率</b></td><td>到期收益均值与大于 0 的占比。</td><td>胜率高但均值低，说明赢亏幅度不同。</td></tr>
      <tr><td><b>后 10% 平均</b></td><td>最差 10% 的均值。</td><td>杠杆·商品尤为突出。</td></tr>
    </tbody>
  </table></div>
  <p><b>如实解读今日战绩</b> — 种子日 2026-06-26 至 2026-12-28 累计观测 22,500 条，其中到期 2,220、进行 20,280。到期平均收益 <b>−11.24%</b>，胜率 29.8%。按分级：S −4.44%（胜率 48.0%）· A −12.70% · B −17.13% · C +0.39%。种子期整体处于调整阶段，半年时间尚不足以判断优劣。不隐藏记录、不只展示好时段是原则。</p>
  <div class="callout warn"><b>记住观测是重叠的。</b>每日快照的 120 日到期日相互重叠，22,500 条并非 22,500 次独立试验，更接近把半年行情叠看很多遍。统计置信度随记录变长而提高。ETF 用 120 日、杠杆用 60 日，是因为 ETF 多用于定投和长期持有，120 日正是回测中胜率与收益的平衡点。</div>
</div>

<div class="guide-block" id="g-tax">
  <div class="g-kick">06 · TAX</div>
  <h2>ETF 节税账户基础 —— ISA·养老金·IRP·Roth IRA</h2>
  <p>同一只 ETF 放在不同账户，税后收益差别很大。以下为 2026 年制度大框架的参考摘要，税率与额度因收入与时点而异，可在<a href="/etf/calculator/">复利与节税计算器</a>中模拟。</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>账户（韩国）</th><th>额度</th><th>课税·优惠</th><th>注意</th></tr></thead>
    <tbody>
      <tr><td><b>普通账户 · 韩国上市 ETF</b></td><td>无上限</td><td>分配·差价 15.4%（金融所得超 2,000 万综合课税）</td><td>无需像美股直投那样申报资本利得</td></tr>
      <tr><td><b>普通账户 · 美股直投 ETF</b></td><td>无上限</td><td>差价 22%（年 250 万扣除）· 股息 15.4%</td><td>每年 5 月申报综合所得税，汇率风险</td></tr>
      <tr><td><b>券商型 ISA</b></td><td>年 2,000 万 · 总 1 亿</td><td>净利 200 万（低收入 400 万）免税，超额 9.9% 分离课税</td><td>强制 3 年，提前解约追缴</td></tr>
      <tr><td><b>养老金储蓄基金</b></td><td>年 600 万（与 IRP 合计 900 万）</td><td>税额扣除 13.2~16.5% · 递延课税，提取 3.3~5.5%</td><td>55 岁后领取年金，提前提取受限</td></tr>
      <tr><td><b>IRP</b></td><td>年 1,800 万（与养老金合计扣除限 900 万）</td><td>税额扣除 · 递延课税，部分风险资产受限</td><td>退职金运用，55 岁前提取受限</td></tr>
    </tbody>
  </table></div>
  <div class="callout info"><b>节税账户里选 ETF</b> — 递延课税账户中分配与股息免税再投资、复利累积，通常优先配置股息型（SCHD·JEPQ 等）与债券型 ETF。反之养老金账户中的杠杆 ETF 因风险资产限制与波动损耗须谨慎。</div>
  <p class="quiet">※ 税率·额度为 2026 年参考值，随个人情况·居住地·税法修订而变。投资·税务决定前请确认税务师、券商、国税厅或 IRS 官方指引。本内容不构成投资或税务建议。</p>
</div>

<div class="guide-block" id="g-pick">
  <div class="g-kick">07 · CHECKLIST</div>
  <h2>按资产类别的 ETF 筛选清单</h2>
  <div class="two-col">
    <div class="mini-card"><b>美股 ETF（指数·股息·行业）</b><p>同一指数选费率更低者（VOO 0.03% vs SPY 0.0945%）；股息型看股息增长与费率；行业 ETF 在详情卡看 200 日线、250 日位置与成交额趋势。</p></div>
    <div class="mini-card"><b>海外股 ETF（国际·新兴）</b><p>相对基准（ACWI）的相对强度是否持续高于 50；检查汇率对冲、地区集中与流动性。OOS 回测中排序保持最好的类别。</p></div>
    <div class="mini-card"><b>债券·现金 ETF</b><p>理解绝对收益水平与股票型不同；受利率方向驱动，重视 200 日线与 250 日位置；短期国债·CD 利率型波动小、S 罕见。</p></div>
    <div class="mini-card"><b>商品 ETF（黄金·原油·铜）</b><p>后 10% 亏损可达 −20%~−30%，检查 250 日位置、成交额趋势与参考区间宽度；黄金现货股息 0%，估值分可能偏低。</p></div>
    <div class="mini-card"><b>杠杆·反向 ETF</b><p>因 B 级上限，应看原始分、趋势与 ATR 而非分级；牢记 60 日结算、0.5~1% 费率与波动损耗。</p></div>
    <div class="mini-card"><b>共同检查 —— 成本与流动性</b><p>费率、净资产（AUM）、日均成交额、折溢价与价差。规模大且稳定成交的 ETF 在价差和跟踪误差上都有利。</p></div>
  </div>
  <ul class="checklist">
    <li>是否用资产类别标签在同类别内比较</li>
    <li>净资产与成交额是否充足</li>
    <li>是否确认了费率与股息率</li>
    <li>是否看过五大综合评分中哪一轴强、哪一轴弱</li>
    <li>是否确认参考区间（下行参考·上方阻力·支撑）与现价位置</li>
    <li>若是杠杆·反向，是否理解 B 级上限与 60 日结算</li>
  </ul>
</div>

<div class="faq">
  <h2>常见问题</h2>
  <details><summary>买高分级 ETF 一定赚钱吗？</summary><div class="faq-a">不是。分级是同一资产类别内的相对位置，不保证未来收益。回测中部分类别分级间无显著统计差异，当前战绩也如实显示种子后的调整阶段。分级是缩小候选范围的起点。</div></details>
  <details><summary>同一只 S&amp;P 500 ETF 该选哪只？</summary><div class="faq-a">VOO（0.03%）与 SPY（0.0945%）跟踪同一指数但成本不同。长期定投选便宜的更有利；重视期权、流动性、交易时段的看 SPY。评分中 VOO 59.1 B、SPY 48.4 B，估值分差约 22 分。</div></details>
  <details><summary>股息率越高越好吗？</summary><div class="faq-a">不是。备兑看涨 ETF 股息率可超 12%，代价是放弃部分上涨空间。股息率只是估值轴的一半（约占总 0.83%），需与总收益、成本、趋势一起看。</div></details>
  <details><summary>战绩中为何 C 比 S 收益高？</summary><div class="faq-a">2026-06-26 种子后短期内市场调整，已下跌较多的 C 级出现反弹。这不代表 C 更好，而是样本期短且局面偏一侧的信号。观察记录延长后差距是否收窄，才是解读战绩的方法。</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">ETF 分级看板</a>
  <a href="/etf/methodology/">计算方法</a>
  <a href="/etf/glossary/">词典</a>
  <a href="/etf/calculator/">复利与节税计算器</a>
</div>
<p class="doc-foot-note">本指南用于说明基于公开行情的量化计算与验证方法，仅供教育与信息参考，不构成买卖建议或投资建议。示例数值以 2026-12-28 收盘为准。</p>
"""

# ===========================================================================
# ID
# ===========================================================================
GUIDES["body"]["id"] = '<a class="doc-crumb" href="/etf/">‹ Papan tier ETF</a>' + r"""
<div class="doc-hero">
  <div class="doc-eyebrow">ETF GUIDES</div>
  <h1>Panduan ETF — Membaca Tier, Biaya, Leverage, Rekam Jejak, dan Akun Hemat Pajak</h1>
  <p class="doc-lead">Apa yang ada di balik lencana tier dan skor, cara membaca rasio biaya, imbal hasil dividen, leverage, dan rekam jejak, serta cara memakai ETF di akun hemat pajak: tujuh panduan agar StockTier ETF benar-benar berguna. Setiap panduan memakai angka dan contoh nyata.</p>
  <div class="doc-meta">
    <span class="pill gold"><b>7 panduan mendalam</b></span>
    <span class="pill">Contoh data nyata · penutupan 2026-12-28</span>
    <span class="pill">Diperbarui <b>2026-12-29</b></span>
  </div>
</div>
<div class="gcards">
  <a class="gcard" href="#g-tiers"><span class="g-eyebrow">01 · TIER BASICS</span><span class="g-title">Membaca S, A, B, C — C adalah garis dasar</span><span class="g-ex">Posisi relatif kelas aset, batas tetap, mengapa tier berubah hari ini</span><span class="g-meta">5 mnt</span></a>
  <a class="gcard" href="#g-engine"><span class="g-eyebrow">02 · SCORE ENGINE</span><span class="g-title">Cara skor v8 TrendFlow 95:5 dihitung</span><span class="g-ex">Ikuti perhitungan VIG 90,7 dan SPY 48,4</span><span class="g-meta">6 mnt</span></a>
  <a class="gcard" href="#g-costs"><span class="g-eyebrow">03 · COSTS</span><span class="g-title">Rasio biaya, dividen, premium/diskon, tracking difference</span><span class="g-ex">Beda 0,03% vs 0,75% setelah 20 tahun</span><span class="g-meta">5 mnt</span></a>
  <a class="gcard" href="#g-leverage"><span class="g-eyebrow">04 · LEVERAGE</span><span class="g-title">ETF leverage &amp; inverse — peluruhan volatilitas dan penyelesaian 60 hari</span><span class="g-ex">Mengapa ETF 3x rugi 5,5% saat indeks kembali datar</span><span class="g-meta">5 mnt</span></a>
  <a class="gcard" href="#g-track"><span class="g-eyebrow">05 · TRACK RECORD</span><span class="g-title">Membaca rekam jejak tanpa bias pandang-belakang</span><span class="g-ex">Observasi, selesai, win rate, 10% terbawah — dan rekam jejak muda</span><span class="g-meta">5 mnt</span></a>
  <a class="gcard" href="#g-tax"><span class="g-eyebrow">06 · TAX</span><span class="g-title">Akun ETF hemat pajak — ISA, pensiun, IRP, Roth IRA</span><span class="g-ex">Kena pajak 15,4% vs akun bebas pajak, batas dan waktu</span><span class="g-meta">6 mnt</span></a>
  <a class="gcard" href="#g-pick"><span class="g-eyebrow">07 · CHECKLIST</span><span class="g-title">Daftar periksa memilih ETF per kelas aset</span><span class="g-ex">Saham AS, internasional, obligasi, komoditas, leverage</span><span class="g-meta">4 mnt</span></a>
  <a class="gcard" href="/etf/methodology/"><span class="g-eyebrow">REFERENCE</span><span class="g-title">Metodologi lengkap</span><span class="g-ex">Rumus, ambang, backtest, dan aturan universe</span><span class="g-meta">Metodologi →</span></a>
</div>

<div class="guide-block" id="g-tiers">
  <div class="g-kick">01 · TIER BASICS</div>
  <h2>Membaca S, A, B, C — C adalah garis dasar</h2>
  <p>Tier StockTier ETF tidak berkata “dana ini bagus atau buruk” secara absolut. Tier mengatakan <b>di mana tren dan arus dana ini berada sekarang di dalam kelas asetnya sendiri</b> dalam empat kotak S, A, B, C. Karena itu baris pertama setiap kartu selalu menyebut kelas asetnya — “Saham AS”, “Obligasi”, “Leverage · Inverse”.</p>
  <p>Ambang ditetapkan pada titik 15% / 35% / 65% teratas dari distribusi latih (2016–2021) dan tidak difit ulang. Ambang bukan kuota: ambang ditetapkan sekali dari distribusi periode latih, tetapi pada hari lemah jauh lebih sedikit ETF yang melewati ambang S dan A sehingga C menjadi kelompok terbesar — 60–80% pasar dalam C adalah hal biasa saat tren dan volume lemah secara luas. Banyak C berarti sebagian besar dana berada di bawah garis dasar 200 hari dan volume kelasnya — pembacaan suhu pasar itu sendiri, bukan kesalahan data.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Tier</th><th>Arti</th><th>Ciri umum</th></tr></thead>
    <tbody>
      <tr><td><b>S</b></td><td>Mencapai ambang tetap di sekitar 15% teratas kelas</td><td>Di atas MA 200 hari · atas rentang 250 hari · volume dan nilai mendukung</td></tr>
      <tr><td><b>A</b></td><td>Di bawahnya, peringkat atas</td><td>Tren utuh tetapi arus atau kekuatan relatif sedikit kurang</td></tr>
      <tr><td><b>B</b></td><td>Menengah</td><td>Tren dan arus bertentangan, atau batas leverage berlaku</td></tr>
      <tr><td><b>C</b></td><td>Di bawah garis dasar</td><td>Di bawah MA 200 hari, atau volume/nilai lemah. Default pasar lemah</td></tr>
    </tbody>
  </table></div>
  <p>Huruf sama, arti berbeda: obligasi S berarti “terkuat di antara ETF obligasi”, saham AS S berarti “terkuat di antara ETF saham AS”. <b>Jangan membandingkan tier lintas kelas aset.</b> Leverage dan inverse dibatasi B meski skor mentah S atau A, jadi “B dengan skor 80” itu normal; lencana “Batas tier B · Batas B” menjelaskan alasannya.</p>
  <p><b>Membaca pergerakan tier</b>: peningkatan seperti A → S berarti skor melewati ambang dibanding penutupan sebelumnya; perubahan skor besar (mis. +23,7) menandakan arus bergeser tajam. Penurunan sebaliknya: tren patah atau volume mengering. Pergerakan tier menunjukkan “apa yang sedang terjadi”; tier sendiri adalah peta “di mana dana ini berdiri di kelasnya”. Bacalah keduanya bersama.</p>
  <div class="callout brand"><b>Urutan membaca yang disarankan</b> — ① sempitkan dengan chip kelas aset → ② urutkan menurut AUM, skor, atau perubahan untuk daftar pendek → ③ buka kartu detail untuk lima skor terpadu dan rentang referensi → ④ periksa rekam jejak bagaimana tier yang sama benar-benar diselesaikan.</div>
</div>

<div class="guide-block" id="g-engine">
  <div class="g-kick">02 · SCORE ENGINE</div>
  <h2>Cara skor v8 TrendFlow 95:5 dihitung</h2>
  <p>Skor mengambil rata-rata z-score enam fitur inti, memetakannya lewat sigmoid ke 0–100, mengurangi penalti 8 poin pada satu kondisi, lalu mencampur tiga sumbu tambahan sebesar 5%. Mari ikuti dua ETF nyata (penutupan 2026-12-28).</p>
  <h3>Contoh 1 — VIG, tier S, 90,7 poin</h3>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Fitur</th><th class="num">Mentah</th><th class="num">Dikoreksi median grup</th><th class="num">z-score</th></tr></thead>
    <tbody>
      <tr><td>abv200 (di atas MA 200)</td><td class="num">1</td><td class="num">—</td><td class="num">+0,47</td></tr>
      <tr><td>pos250 (posisi 250 hari)</td><td class="num">83,9%</td><td class="num">—</td><td class="num">+0,20</td></tr>
      <tr><td>a50 (50&gt;200)</td><td class="num">1</td><td class="num">—</td><td class="num">+0,48</td></tr>
      <tr><td>vr5 (volume 5/20 hari)</td><td class="num">1,29</td><td class="num">÷ 0,786 = 1,64</td><td class="num">+2,50</td></tr>
      <tr><td>tvt (tren nilai transaksi)</td><td class="num">1,49</td><td class="num">÷ 0,700 = 2,14</td><td class="num">+2,50</td></tr>
      <tr><td>dayvol (volume hari ini)</td><td class="num">1,10</td><td class="num">÷ 0,716 = 1,54</td><td class="num">+0,66</td></tr>
    </tbody>
  </table></div>
  <div class="formula">z̄ = 1,135 → base = 100 × sigmoid(2,2 × 1,135) = 92,39, penalti 0 → TrendFlow 92,39
aux = (RS 41,57 + RSI 58,1 + valuasi 76,98) / 3 = 58,88
akhir = 0,95 × 92,39 + 0,05 × 58,88 = 90,71 → 90,7 → Saham AS S (≥71,77)</div>
  <p>Kekuatan relatif VIG (41,57) justru lemah: sebagai ETF pertumbuhan dividen, ia tertinggal dari S&amp;P 500 dalam 10 dan 20 hari terakhir. Namun di atas garis 200 hari dengan lonjakan volume dan nilai (z dibatasi 2,5), skor tren mengangkat dana ke 90,7. <b>Di sini bobot 95% tren dan arus terlihat pada satu dana.</b></p>
  <h3>Contoh 2 — SPY, tier B, 48,4 poin</h3>
  <div class="formula">z̄ = −0,031 → base = 48,31, penalti 0 → TrendFlow 48,31
aux = (RS 50,0 + RSI 56,58 + valuasi 46,03) / 3 = 50,87
akhir = 0,95 × 48,31 + 0,05 × 50,87 = 48,44 → 48,4 → Saham AS B (≥46,84, &lt;59,44)
Hari sama: VOO (biaya 0,03%) 59,13 + aux 58,57 → 59,1 B; QQQ → 10,9 C.</div>
  <p>Kekuatan relatif SPY tepat 50,0 karena SPY adalah benchmark kelasnya sendiri: return lebih nol berarti netral 50. VOO dan SPY sama-sama melacak S&amp;P 500, tetapi biaya VOO 0,03% memberi skor valuasi 69,05 sedangkan SPY 0,0945% memberi 46,03 — selisih hampir 10 poin akhir.</p>
  <p><b>Di mana penalti −8 jatuh</b>: pada 2026-12-28, base TQQQ 27,09 dikurangi <b>−8</b> menjadi TrendFlow 19,09 karena di bawah MA 200 dan posisi 250 hari di zona 30–60%. Kekuatan relatifnya 100,0 hari itu, tetapi lapisan tambahan hanya 5%, sehingga skor akhir 22,0 — C. Itulah penilaian mesin bahwa pemulihan garis 200 hari dan volume lebih penting daripada lonjakan pendek.</p>
</div>

<div class="guide-block" id="g-costs">
  <div class="g-kick">03 · COSTS</div>
  <h2>Rasio biaya, dividen, premium/diskon, tracking difference</h2>
  <p>Empat angka yang tidak ada padanannya di saham dan perlu dicek lebih dulu: biaya yang diam-diam menggerus return, distribusi yang menciptakan arus kas, dan selisih harga terhadap nilai (premium/diskon, pelacakan).</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Istilah</th><th>Definisi</th><th>Di mana melihatnya</th></tr></thead>
    <tbody>
      <tr><td><b>Rasio biaya</b> (TER)</td><td>Bagian tahunan yang dipotong penerbit untuk pengelolaan, kustodian, lisensi indeks. Diambil dari aset dana sehingga tak tampak sebagai tagihan.</td><td>Kartu detail · sumbu valuasi (1,66%)</td></tr>
      <tr><td><b>Imbal hasil dividen</b></td><td>Distribusi 12 bulan terakhir ÷ harga. Tinggi untuk obligasi dan dana dividen; 0–1% untuk pertumbuhan, TR, emas.</td><td>Kartu detail · sumbu valuasi</td></tr>
      <tr><td><b>Premium / diskon</b></td><td>Seberapa jauh harga pasar di atas atau di bawah nilai aset bersih (NAV). Melebar setelah penutupan atau saat arus membanjir.</td><td>Cek kuotasi broker dan keterbukaan penerbit sebelum bertransaksi</td></tr>
      <tr><td><b>Tracking difference</b></td><td>Selisih return indeks dan return ETF — akumulasi biaya, biaya transaksi, biaya lindung nilai, pajak dividen.</td><td>Laporan penerbit, perbandingan return jangka panjang</td></tr>
    </tbody>
  </table></div>
  <p><b>Berapa biaya 0,03% dan 0,75% setelah 20 tahun?</b> Dengan 10.000.000 pada return kotor 7% per tahun selama 20 tahun: biaya 0% menghasilkan sekitar 38,7 jt; 0,03% → 38,5 jt (hampir sama); 0,75% (tingkat ETF leverage) → sekitar 34,2 jt, <b>4,2 jt lebih sedikit</b>. Bahkan selisih SPY 0,0945% dan VOO 0,03% bernilai lebih dari 1,5 jt dalam 20 tahun (ilustrasi sederhana tahunan). Hitung sendiri di <a href="/etf/calculator/">kalkulator bunga majemuk &amp; pajak</a>.</p>
  <div class="callout info"><b>Catatan untuk ETF Korea</b> — ① “total fee” mencakup biaya lisensi indeks dan transaksi sehingga bisa lebih tinggi dari rasio kepala; halaman detail memakai totalFee dari API integrasi NAVER. ② Distribusi ETF luar negeri yang tercatat di Korea kena pajak dividen 15,4%; pendapatan finansial di atas ₩20 jt/tahun digabung. ③ Versi lindung nilai (H) bisa memiliki tracking difference lebih besar karena biaya hedging. ④ ETF covered-call (JEPQ dll.) berimbal hasil 12,73% tetapi melepas sebagian potensi kenaikan — imbal hasil tinggi bukan berarti total return tinggi.</div>
</div>

<div class="guide-block" id="g-leverage">
  <div class="g-kick">04 · LEVERAGE</div>
  <h2>ETF leverage &amp; inverse — peluruhan volatilitas dan penyelesaian 60 hari</h2>
  <p>ETF leverage bukan “2x atau 3x per tahun”, melainkan mengikuti <b>2x atau 3x gerak harian</b>. Satu perbedaan ini mengubah hasil jangka panjang sepenuhnya: saat indeks naik lalu kembali ke titik awal, dana leverage tidak kembali. Itulah <b>peluruhan volatilitas</b>.</p>
  <div class="formula">Indeks: 100 → +10% → 110 → −9,09% → 100 (kembali ke awal)
ETF 3x: (1 + 0,30) × (1 − 0,2727) = 0,945 → −5,5%
ETF 2x: (1 + 0,20) × (1 − 0,1818) = 0,9818 → −1,8%
Empat kuartal sideways untuk dana 3x: (0,945)^4 ≈ 0,797 → sekitar −20% dalam setahun (indeks 0%)</div>
  <p>Dalam tren satu arah yang kuat leverage membantu, tetapi tak ada yang tahu kapan arah berbalik dan kerugian saat berbalik jauh lebih besar dari indeks. Dalam backtest, kerugian 10% terbawah ETF leverage ber-tier S selama 60 hari mencapai −33% hingga −51%.</p>
  <ul>
    <li><b>Batas tier B</b> — meski skor mentah S atau A, tier tampil tetap B atau lebih rendah. Per 2026-12-28 semua 14 dana AS dan 8 dana Korea membawa lencana “Risiko leverage · perhatian peluruhan” dan “Batas tier B” (satu dana Korea, 418660, sedang kena batas).</li>
    <li><b>Penyelesaian 60 hari</b> — rekam jejak menyelesaikan leverage/inverse setelah 60 hari bursa, separuh dari 120 untuk ETF biasa.</li>
  </ul>
  <ul class="checklist">
    <li>Apakah MA 200 hari dan posisi 250 hari masih utuh? Peluruhan mempercepat saat tren patah</li>
    <li>Apakah volatilitas tinggi (ATR ≥6%)? Semakin lebar rentang referensi (band%) semakin besar risikonya</li>
    <li>Biaya sering 0,5–1%; biaya memegang jangka panjang signifikan</li>
    <li>ETF inverse hanya untung saat pasar turun; di pasar naik kerugian peluruhan menumpuk</li>
    <li>Pakai sebagai alat trading jangka pendek, jangan dicampur dengan investasi rutin jangka panjang</li>
  </ul>
</div>

<div class="guide-block" id="g-track">
  <div class="g-kick">05 · TRACK RECORD</div>
  <h2>Membaca rekam jejak tanpa bias pandang-belakang</h2>
  <p>Track Record ada agar StockTier ETF <b>tidak pernah berpura-pura meramalkan masa depan</b>. Setiap penutupan hari bursa mencatat snapshot tier semua ETF; ETF biasa diselesaikan pada penutupan disesuaikan 120 hari bursa kemudian, leverage/inverse setelah 60 hari. Catatan tidak pernah diedit belakangan.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Metrik</th><th>Arti</th><th>Perhatian saat membaca</th></tr></thead>
    <tbody>
      <tr><td><b>Observasi</b></td><td>Snapshot tercatat. Semua 535 ETF tiap hari bursa → 535 baris baru sehari.</td><td>Banyak observasi bukan berarti hasil matang; yang belum jatuh tempo masih terbuka.</td></tr>
      <tr><td><b>Selesai</b></td><td>Observasi yang return 120 hari (leverage 60 hari) sudah final.</td><td>Nilai kinerja dari kolom ini.</td></tr>
      <tr><td><b>Rata-rata · win rate</b></td><td>Rata-rata return selesai dan porsi di atas nol.</td><td>Win rate tinggi dengan rata-rata rendah berarti rugi lebih besar dari untung.</td></tr>
      <tr><td><b>Rata-rata 10% terbawah</b></td><td>Rata-rata 10% observasi terburuk.</td><td>Terbesar pada leverage dan komoditas.</td></tr>
    </tbody>
  </table></div>
  <p><b>Membaca rekam jejak hari ini dengan jujur</b> — dari seed 2026-06-26 hingga 2026-12-28 ada 22.500 observasi: 2.220 selesai dan 20.280 terbuka. Rata-rata selesai <b>−11,24%</b> dengan win rate 29,8%. Per tier: S −4,44% (win rate 48,0%) · A −12,70% · B −17,13% · C +0,39%. Periode seed umumnya koreksi, dan enam bulan terlalu singkat untuk menyimpulkan tier mana lebih baik. Tidak menyembunyikan catatan atau memilih periode bagus saja adalah prinsip StockTier ETF.</p>
  <div class="callout warn"><b>Ingat observasi tumpang tindih.</b> Snapshot harian saling tumpang tindih selama horizon 120 hari. 22.500 baris bukan 22.500 percobaan independen, lebih mirip melihat pergerakan enam bulan berkali-kali. Kepercayaan statistik naik seiring panjang catatan. ETF memakai 120 hari dan leverage 60 hari karena 120 hari adalah titik seimbang win rate dan return dalam backtest.</div>
</div>

<div class="guide-block" id="g-tax">
  <div class="g-kick">06 · TAX</div>
  <h2>Akun ETF hemat pajak — ISA, pensiun, IRP, Roth IRA</h2>
  <p>ETF yang sama bisa memberi hasil setelah pajak sangat berbeda tergantung akunnya. Berikut ringkasan kerangka 2026; tarif dan batas berbeda menurut penghasilan, domisili, dan tahun. Simulasikan di <a href="/etf/calculator/">kalkulator bunga majemuk &amp; pajak</a>.</p>
  <div class="tbl-wrap"><table>
    <thead><tr><th>Akun (Korea)</th><th>Batas setoran</th><th>Pajak / manfaat</th><th>Catatan</th></tr></thead>
    <tbody>
      <tr><td><b>Kena pajak · ETF listed KR</b></td><td>Tanpa batas</td><td>Distribusi &amp; keuntungan 15,4% (digabung di atas ₩20 jt pendapatan finansial)</td><td>Tidak perlu lapor capital gain seperti investasi AS langsung</td></tr>
      <tr><td><b>Kena pajak · ETF AS langsung</b></td><td>Tanpa batas</td><td>Keuntungan 22% (potongan tahunan ₩2,5 jt) · dividen 15,4%</td><td>Lapor pajak setiap Mei; risiko kurs</td></tr>
      <tr><td><b>ISA broker</b></td><td>₩20 jt/thn · total ₩100 jt</td><td>Laba bersih ₩2 jt (₩4 jt berpenghasilan rendah) bebas pajak; kelebihan 9,9% pajak terpisah</td><td>Kunci 3 tahun, penarikan dini kena tagihan balik</td></tr>
      <tr><td><b>Dana pensiun (연금저축)</b></td><td>₩6 jt/thn (dengan IRP ₩9 jt)</td><td>Kredit pajak 13,2–16,5% · penundaan pajak, penarikan 3,3–5,5%</td><td>Anuitas mulai 55 tahun; penarikan dini terbatas</td></tr>
      <tr><td><b>IRP</b></td><td>₩18 jt/thn (batas kredit gabungan ₩9 jt)</td><td>Kredit pajak · penundaan pajak; sebagian aset berisiko dibatasi</td><td>Dana pesangon; penarikan sebelum 55 dibatasi</td></tr>
    </tbody>
  </table></div>
  <div class="callout info"><b>Memilih ETF di akun hemat pajak</b> — di akun penundaan pajak, distribusi dan dividen diinvestasikan ulang tanpa pajak dan berbunga majemuk. ETF dividen (SCHD, JEPQ) dan ETF obligasi umumnya diutamakan. Sebaliknya ETF leverage di akun pensiun perlu hati-hati karena batas aset berisiko dan peluruhan volatilitas.</div>
  <p class="quiet">Tarif dan batas adalah referensi 2026 dan berbeda menurut kondisi pribadi, domisili, dan perubahan undang-undang. Konfirmasikan dengan konsultan pajak, broker, atau panduan resmi (NTS, IRS) sebelum memutuskan. Ini bukan nasihat investasi atau pajak.</p>
</div>

<div class="guide-block" id="g-pick">
  <div class="g-kick">07 · CHECKLIST</div>
  <h2>Daftar periksa memilih ETF per kelas aset</h2>
  <div class="two-col">
    <div class="mini-card"><b>ETF saham AS (indeks · dividen · sektor)</b><p>Untuk indeks yang sama pilih biaya lebih rendah (VOO 0,03% vs SPY 0,0945%). Untuk dana dividen, cek pertumbuhan dividen dan biaya bersama imbal hasil. Untuk ETF sektor, baca garis 200 hari, posisi 250 hari, dan arus nilai di kartu detail.</p></div>
    <div class="mini-card"><b>ETF saham internasional</b><p>Apakah kekuatan relatif terhadap benchmark (ACWI) bertahan di atas 50? Cek lindung nilai kurs, konsentrasi wilayah, dan likuiditas. Kelas ini paling baik menjaga urutan tier di backtest OOS.</p></div>
    <div class="mini-card"><b>ETF obligasi · kas</b><p>Pahami bahwa level return absolutnya berbeda dari ETF saham. Sensitif arah suku bunga, jadi utamakan garis 200 hari dan posisi 250 hari. Dana Treasury jangka pendek dan CD-rate bergerak kecil dan jarang S.</p></div>
    <div class="mini-card"><b>ETF komoditas (emas · minyak · tembaga)</b><p>Kerugian 10% terbawah mencapai −20% hingga −30%. Cek posisi 250 hari, tren nilai, dan lebar rentang referensi. Dana emas dengan dividen 0% bisa berskor valuasi rendah.</p></div>
    <div class="mini-card"><b>ETF leverage · inverse</b><p>Karena batas tier B, bacalah skor mentah, tren, dan ATR daripada tiernya. Ingat penyelesaian 60 hari, biaya 0,5–1%, dan peluruhan volatilitas.</p></div>
    <div class="mini-card"><b>Pemeriksaan bersama — biaya dan likuiditas</b><p>Rasio biaya, AUM, nilai transaksi rata-rata, premium/diskon, dan spread. Dana besar yang diperdagangkan stabil unggul di spread dan tracking difference.</p></div>
  </div>
  <ul class="checklist">
    <li>Apakah membandingkan di dalam kelas aset yang sama lewat chip?</li>
    <li>Apakah AUM dan nilai transaksi cukup besar?</li>
    <li>Apakah rasio biaya dan imbal hasil dividen sudah dicek?</li>
    <li>Apakah melihat sumbu mana yang kuat dan lemah di lima skor terpadu?</li>
    <li>Apakah cek rentang referensi (referensi bawah, resistance, support) terhadap harga?</li>
    <li>Jika leverage/inverse: apakah paham batas B dan penyelesaian 60 hari?</li>
  </ul>
</div>

<div class="faq">
  <h2>Pertanyaan umum</h2>
  <details><summary>Apakah membeli ETF bertier tinggi pasti untung?</summary><div class="faq-a">Tidak. Tier adalah posisi relatif di dalam kelas asetnya dan tidak menjamin return masa depan. Di backtest pun sebagian kelas tak menunjukkan selisih statistik jelas antar tier, dan rekam jejak saat ini menunjukkan koreksi pasca-seed apa adanya. Pakai tier sebagai cara membuat daftar pendek, bukan sinyal beli.</div></details>
  <details><summary>ETF S&amp;P 500 mana yang sebaiknya dipilih?</summary><div class="faq-a">VOO (0,03%) dan SPY (0,0945%) melacak indeks sama tetapi biaya berbeda. Untuk investasi rutin jangka panjang yang murah lebih unggul; yang peduli opsi, likuiditas, atau jam transaksi memilih SPY. Di skor StockTier, VOO 59,1 B dan SPY 48,4 B — selisih skor valuasi sekitar 22 poin.</div></details>
  <details><summary>Apakah imbal hasil dividen tinggi selalu baik?</summary><div class="faq-a">Tidak. ETF covered-call bisa berimbal hasil di atas 12% tetapi melepas sebagian potensi kenaikan. Imbal hasil hanya separuh sumbu valuasi (sekitar 0,83% total); lihat total return, biaya, dan tren bersama.</div></details>
  <details><summary>Mengapa C mengalahkan S di rekam jejak?</summary><div class="faq-a">Dalam periode pendek sejak seed 2026-06-26 pasar mengalami koreksi dan sebagian dana C yang sudah turun banyak memantul. Itu bukan berarti C lebih baik; itu sinyal sampel pendek dan satu arah. Mengamati apakah selisih mengecil saat catatan bertambah panjang adalah cara membaca rekam jejak.</div></details>
</div>

<div class="doc-cta">
  <a class="primary" href="/etf/">Papan tier ETF</a>
  <a href="/etf/methodology/">Metodologi</a>
  <a href="/etf/glossary/">Glosarium</a>
  <a href="/etf/calculator/">Kalkulator bunga majemuk &amp; pajak</a>
</div>
<p class="doc-foot-note">Panduan ini menjelaskan perhitungan kuantitatif dan validasi berbasis data harga publik untuk edukasi dan informasi, bukan rekomendasi jual-beli atau nasihat investasi. Angka contoh per penutupan 2026-12-28.</p>
"""
