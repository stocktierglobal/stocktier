# -*- coding: utf-8 -*-
"""StockTier Global — 심층 가이드 콘텐츠 1/2 (가이드 1~5).

각 가이드: slug · category_en · topic_en · title_en/ko/ja/zh · short_en/ko ·
desc_en/ko/ja/zh · card_en/ko · read_min · date · related · body_en · body_ko
수치는 모두 공개 방법론(v8-trendflow-1.2, 2026년 12월 기준일)에서 인용.
"""

GUIDES_A = [
    {
        "slug": "how-to-read-quant-tiers",
        "category_en": "Tier basics",
        "topic_en": "Reading StockTier Global S, A, B and C tiers",
        "title_en": "How to Read S, A, B, and C Quant Tiers (Why C Grades Are the Baseline)",
        "title_ko": "S·A·B·C 정량 등급 읽는 법 — C등급은 왜 기준선인가",
        "title_ja": "S・A・B・C 定量ティアの読み方（なぜ C が基準線なのか）",
        "title_zh": "如何解读 S、A、B、C 量化分级（为何 C 级是基准线）",
        "short_en": "How to Read S, A, B, and C Quant Tiers",
        "short_ko": "S·A·B·C 정량 등급 읽는 법",
        "desc_en": "What an S, A, B or C tier really means: fixed percentile floors, why C is usually the largest tier when trend is weak, which six features move a stock between tiers, and the caps that override them.",
        "desc_ko": "S·A·B·C 등급의 실제 의미 — 고정 백분위 하한, 추세가 약할 때 C가 가장 큰 등급이 되는 이유, 등급을 움직이는 6개 피처와 이를 덮어쓰는 상한 규칙.",
        "desc_ja": "S・A・B・C ティアの実際の意味：固定パーセンタイル下限、トレンドが弱いときに C が最大の層になる理由、6つのファクターと上限ルール。",
        "desc_zh": "S、A、B、C 分级的真实含义：固定百分位下限、为何趋势走弱时 C 级通常占比最大、左右分级的六大因子与上限规则。",
        "card_en": "Fixed percentile floors, why C is usually the biggest tier when trend is weak, and the six features that actually move a stock between tiers.",
        "card_ko": "고정 백분위 하한, 추세가 약할 때 C가 가장 큰 등급이 되는 이유, 등급을 실제로 움직이는 6개 피처.",
        "read_min": 8,
        "date": "2026-12-28",
        "related": ["200-day-moving-average-and-volume", "atr-support-band-explained", "relative-strength-momentum-valuation"],
        "body_en": """
<p>Every StockTier Global stock page carries one letter and one number: an S, A, B or C tier and a score out of 100. The letter is not an analyst rating and it is not a verdict on the company. It is a position — where the stock's v8 TrendFlow score sits inside the distribution of scores in its own market, measured against cut-offs that were fixed once on a training window and have not moved since. Understanding that single idea removes most of the confusion around tiers.</p>

<h2>Four tiers, four fixed percentile bands</h2>
<p>The cut-offs are <b>fixed absolute score thresholds</b> taken from the 15th, 35th and 65th percentiles of the 95:5 unified score in each market's training window: a score at or above the 15th-percentile threshold is S, at or above the 35th-percentile threshold A, at or above the 65th-percentile threshold B, and below it C. They are not a daily re-ranking of today's top 15% — the thresholds never move, so in a strong market more than 15% of names can be S and in a weak one far fewer. Those floors were frozen before the out-of-sample test windows were opened and are the same ones used in production today.</p>
<div class="table-wrap"><table>
<thead><tr><th>Tier</th><th class="num">Korea floor</th><th class="num">Other 9 markets floor</th><th>Training-period share (not today’s ranking)</th><th>Plain reading</th></tr></thead>
<tbody>
<tr><td><b>S</b></td><td class="num">77.33</td><td class="num">72.42</td><td>≥ 15th-pct threshold</td><td>Strongest combination of long-term uptrend and expanding participation</td></tr>
<tr><td><b>A</b></td><td class="num">50.57</td><td class="num">64.42</td><td>≥ 35th-pct threshold</td><td>Above the market's typical trend-and-flow state</td></tr>
<tr><td><b>B</b></td><td class="num">31.73</td><td class="num">33.87</td><td>≥ 65th-pct threshold</td><td>Mixed or average: some trend evidence, often weak volume</td></tr>
<tr><td><b>C</b></td><td class="num">below 31.73</td><td class="num">below 33.87</td><td>below threshold</td><td>The baseline — no confirmed uptrend with supporting turnover</td></tr>
</tbody></table></div>
<p class="table-note">Cut-offs: 15 / 35 / 65th percentiles of the training window — Korea 2022–2024, other nine markets 2017–2023. Test windows (Korea 2025–2026, others 2024–2026) were never used to set them. Because Korea and the other nine markets use different absolute cut-offs (Korea S ≥ 77.33 vs S ≥ 72.42 elsewhere), a grade is not directly comparable across markets — read a stock against its own market’s thresholds.</p>

<p>Two details matter more than they look. First, Korea has its own cut-offs because its feature distributions differ: Korean stocks spend less time above their 200-day average (training mean 0.354 versus 0.569 elsewhere) and sit lower in their 250-day range (mean 35.3 versus 55.1). A score of 60 in Korea and a score of 60 in the US therefore do not represent the same percentile, and ranking raw scores across markets is a category error. Second, the bands are not quotas. They are absolute score floors derived from percentiles; in a weak market a day may pass with no S-tier names at all, and that is the correct output rather than a bug.</p>

<h2>Why C is the baseline, not an insult</h2>
<p>The floors are absolute score cut-offs, not quotas. They were fixed from a training-period distribution, but today's share is not fixed: when trend and turnover weaken across a market, fewer stocks clear the S and A floors and C becomes the largest tier — 60% or more of a market is common on a weak day — while in a strong market S and A expand. (On the 2026-12-31 close, 60% of the US board and 71% of the Indonesia board were C.) In practice a C means one or more of the following: the close is below the 200-day moving average, the 50-day MA is below the 200-day MA, the 250-day range position is low, or volume and turnover are contracting. Many excellent companies spend months in C while they base or correct. That is information about trend and participation — timing information — not about quality.</p>
<p>Equally, an S does not mean cheap, safe or about to rise. It means its score sits above its market's fixed S cut-off — set once from the training-period 15th percentile — on the same six measures, not that it ranks in today's top 15%. At a December 2026 snapshot close, NVIDIA printed <b>C 20.2</b> and Microsoft printed <b>B 62.2</b>; Eli Lilly printed <b>A 67.4</b>. NVIDIA's trend bar was 6.6 — price below its 200-day average, 50-day below 200-day, and only 19% of the 250-day range below the close. Microsoft's trend bar was 74.4 on the same day. The gap between the two scores is almost entirely one question: where price sits relative to its long-term trend.</p>

<h2>What actually moves a stock between tiers</h2>
<p>The score begins with six universal features. Three describe long-term trend position — above the 200-day MA, position inside the 250-day high-low range, and whether the 50-day MA is above the 200-day MA. Three describe volume and turnover flow — the 5-day/20-day average volume ratio, the 5-day versus prior-20-day turnover trend, and today's volume relative to its 20-day average. Each feature is standardized with frozen training means and standard deviations, clipped to ±2.5, averaged into a single z-score, mapped to 0–100 through <code>100 × sigmoid(2.2 × z-bar)</code>, and reduced by an 8-point penalty when the close is at or below the 200-day MA while the 250-day range position is between 30% and 60%.</p>
<p>The final number is <code>0.95 × TrendFlow score + 0.05 × auxiliary score</code>, where the auxiliary 5% averages relative strength versus the index, RSI-based momentum and sector-relative valuation. Because the identical engine is run on yesterday's close (T-1) and today's close (T), the Tier Movers list shows a grade change the moment it happens: a move from B to A is simply the same six features recomputed one day later.</p>

<h2>Read the tier with the other blocks on the card</h2>
<ul>
<li><b>The five unified bars</b> show whether the score comes from trend, flow or the 5% auxiliary layer. A high trend bar with a weak flow bar is a stock advancing without participation.</li>
<li><b>Support, resistance and downside reference lines</b> are mechanical: resistance is the close +10%, the downside reference is the close −10%, and the support zone is a 5-day/20-day moving-average band whose width is tied to ATR(14). They are study levels, not forecasts.</li>
<li><b>Gates and caps</b> can hold a stock below its raw score. A bearish moving-average alignment, a lower Bollinger-band touch, or a leveraged/inverse product caps the grade (leveraged products at B); a poor risk/reward ratio triggers a downgrade; a daily surge is flagged. If a badge is present, read the score with it.</li>
<li><b>ATR and volatility</b> tell you how wide the band is. High-volatility names get wider support zones, which changes the risk/reward arithmetic even when the score is identical.</li>
</ul>

<h2>Five ways people misread tiers</h2>
<ol>
<li><b>"S means buy."</b> No. The tier is one input; the study entry condition is a close inside the support zone, and even that is a reference observation, not a trading signal.</li>
<li><b>"C means a bad company."</b> C is the weakest trend-and-flow tier today, not a verdict on the business. Great franchises live there during consolidations.</li>
<li><b>Comparing raw scores across markets.</b> Korea and the other nine markets use different floors and different z-statistics. Compare within a market, or compare the tier letter against that market's floor.</li>
<li><b>Ignoring the caps.</b> A 70-point stock with a bearish alignment cap is not the same as a 70-point stock without one.</li>
<li><b>Reading one day in isolation.</b> The tier is a snapshot of six moving averages and volume ratios. Track it across days through Tier Movers; a grade that flips from C to B on a single high-volume day is a different event from a steady climb.</li>
</ol>

<h2>What the tiers have delivered historically</h2>
<p>In the validation study — entries when a common stock closed inside its support zone, settlement fixed at a study upper bound of +10%, lower bound of −10% and a 60-trading-day maximum observation window — S-tier names produced the best full-period results in both markets; in the US the S &gt; A &gt; B &gt; C ordering also held out of sample, while in Korea only the S lead is confirmed (the A·B·C order remains statistically unstable). Korea (2022–2026, 5 years): S tier 1,032 trades, reach rate 57.2%, average +2.35%, profit factor 1.49, and in the out-of-sample test window 58.8%, +2.98%, PF 1.62. United States (2017–2026, 10 years): S tier 1,860 trades, reach rate 60.5%, average +2.30%, PF 1.63, test window 58.1%, +2.05%, PF 1.48. All-market averages were 54.4% (Korea) and 54.5% (US). These are backtests on past daily bars, they do not include commissions or taxes, and they do not guarantee future returns.</p>

<div class="callout warn"><b>Reference figures, not advice.</b> Scores, tiers and price lines are quantitative reference values calculated from public market data. They are not investment advice or a recommendation to buy or sell any security.</div>

<p>Next, read <a href="../200-day-moving-average-and-volume/">why trend position and volume drive 95% of the TrendFlow score</a>, or see how the <a href="../atr-support-band-explained/">ATR-linked support band</a> turns volatility into price levels. The full rule set lives on the <a href="../../methodology/">Methodology</a> page, and live outcomes are published on the <a href="../../track-record/">Track Record</a>.</p>
""",
        "body_ko": """
<p>스톡티어 글로벌의 모든 종목 페이지에는 문자 하나와 숫자 하나가 붙습니다. S·A·B·C 등급과 100점 만점의 점수입니다. 이 문자는 애널리스트의 투자의견도, 기업에 대한 판정도 아닙니다. <b>위치</b>입니다. 해당 종목의 v8 TrendFlow 점수가 자기 시장의 점수 분포 안에서 어디에 있는지, 학습 구간에서 한 번 고정해 그 뒤로 움직이지 않은 컷오프 기준으로 나타낸 것입니다. 이 한 가지를 이해하면 등급을 둘러싼 혼란의 대부분이 사라집니다.</p>

<h2>네 등급, 고정된 네 개의 백분위 구간</h2>
<p>컷오프는 각 시장 학습 구간에서 95:5 통합 점수의 15·35·65번째 백분위입니다. 15백분위 컷오프 이상이 S, 35백분위 컷오프 이상이 A, 65백분위 컷오프 이상이 B, 그 미만이 C입니다. 오늘의 상위 15%를 매일 다시 뽑는 방식이 아니라 절대 점수 컷오프이므로, 시장이 강한 날에는 S가 15%를 넘고 약한 날에는 훨씬 적어집니다. 이 하한은 아웃오브샘플 검증 구간을 열기 전에 고정됐고, 지금 운영에도 같은 값이 쓰입니다.</p>
<div class="table-wrap"><table>
<thead><tr><th>등급</th><th class="num">한국 하한</th><th class="num">나머지 9개 시장 하한</th><th>학습 구간 비중(오늘 순위 아님)</th><th>뜻</th></tr></thead>
<tbody>
<tr><td><b>S</b></td><td class="num">77.33</td><td class="num">72.42</td><td>15백분위 컷 이상</td><td>장기 상승 추세와 거래 참여 확대가 가장 잘 결합</td></tr>
<tr><td><b>A</b></td><td class="num">50.57</td><td class="num">64.42</td><td>35백분위 컷 이상</td><td>시장의 일반적 추세·수급 상태보다 위</td></tr>
<tr><td><b>B</b></td><td class="num">31.73</td><td class="num">33.87</td><td>65백분위 컷 이상</td><td>혼합·평균 — 추세 근거는 있으나 거래량이 약한 경우가 많음</td></tr>
<tr><td><b>C</b></td><td class="num">31.73 미만</td><td class="num">33.87 미만</td><td>컷 미만</td><td>기준선 — 거래대금이 받쳐 주는 확인된 상승 추세가 없음</td></tr>
</tbody></table></div>
<p class="table-note">컷오프: 학습 구간(한국 2022~2024년, 나머지 9개 시장 2017~2023년)의 15·35·65번째 백분위. 검증 구간(한국 2025~2026년, 나머지 2024~2026년)은 컷 설정에 쓰지 않았습니다. 한국과 나머지 9개 시장은 절대 점수 컷오프가 달라(한국 S ≥ 77.33, 그 외 S ≥ 72.42) 시장 간 등급을 직접 비교할 수 없으므로, 각 종목은 자기 시장 컷오프 기준으로 읽어야 합니다.</p>

<p>두 가지가 생각보다 중요합니다. 첫째, 한국은 컷오프가 따로 있습니다. 피처 분포가 다르기 때문입니다. 한국 주식은 200일선 위에 있는 기간이 더 짧고(학습 평균 0.354 대 0.569), 250일 범위 내 위치도 더 낮습니다(평균 35.3 대 55.1). 그래서 한국의 60점과 미국의 60점은 같은 백분위가 아니며, 시장을 넘나들며 원점수를 비교하는 것은 범주 오류입니다. 둘째, 등급은 할당량이 아닙니다. 백분위에서 나온 절대 점수 하한이므로, 시장이 약한 날은 S등급이 하나도 없는 날이 있을 수 있고, 그것이 정상 출력입니다.</p>

<h2>C는 모욕이 아니라 기준선</h2>
<p>컷오프는 할당량이 아니라 절대 점수 하한입니다. 학습 구간 분포에서 한 번 고정했을 뿐, 오늘의 비중은 고정되어 있지 않습니다. 시장 전체의 추세와 거래대금이 약해지면 S·A 하한을 넘는 종목이 줄고 C가 가장 큰 등급이 됩니다 — 약세장에서는 한 시장의 60% 이상이 C인 날도 흔합니다 — 반대로 강한 시장에서는 S·A가 늘어납니다. (2026-12-31 종가 기준 미국 보드의 60%, 인도네시아 보드의 71%가 C였습니다.) 실제로 C는 다음 중 하나 이상을 뜻합니다: 종가가 200일선 아래, 50일선이 200일선 아래, 250일 범위 내 위치가 낮음, 거래량·거래대금 위축. 우량 기업도 횡보·조정 기간에 몇 달씩 C에 머뭅니다. 이는 기업의 질이 아니라 추세와 참여도, 즉 타이밍에 관한 정보입니다.</p>
<p>반대로 S가 싸다거나 안전하다거나 곧 오른다는 뜻도 아닙니다. 같은 여섯 지표에서 점수가 시장의 고정 S 컷오프(학습 구간 15백분위로 한 번 고정) 이상이라는 뜻일 뿐, 오늘의 상위 15%라는 뜻은 아닙니다. 2026년 12월 말 스냅샷 종가 기준으로 엔비디아는 <b>C 20.2점</b>, 마이크로소프트는 <b>B 62.2점</b>, 일라이 릴리는 <b>A 67.4점</b>이었습니다. 엔비디아의 추세 바는 6.6이었습니다. 가격이 200일선 아래, 50일선이 200일선 아래, 250일 범위 내 위치가 19%에 그쳤기 때문입니다. 같은 날 마이크로소프트의 추세 바는 74.4였습니다. 두 점수의 차이는 거의 전부 "가격이 장기 추세 대비 어디에 있나"라는 한 가지 질문입니다.</p>

<h2>등급을 움직이는 것</h2>
<p>점수는 여섯 개의 보편 피처에서 시작합니다. 셋은 장기 추세 위치(200일선 위 여부, 250일 고가·저가 범위 내 위치, 50일선&gt;200일선 여부)이고, 셋은 거래량·거래대금 흐름(5일/20일 평균 거래량 비율, 최근 5일 대 이전 20일 거래대금 추세, 당일 거래량의 20일 평균 대비 비율)입니다. 각 피처는 고정된 학습 평균·표준편차로 표준화하고 ±2.5로 자른 뒤 평균내어 하나의 z점수로 만들고, <code>100 × sigmoid(2.2 × z-bar)</code>로 0~100에 매핑하며, 종가가 200일선 이하이면서 250일 범위 위치가 30~60% 구간일 때 8점을 뺍니다.</p>
<p>최종 점수는 <code>0.95 × TrendFlow 점수 + 0.05 × 보조 점수</code>입니다. 보조 5%는 지수 대비 상대강도, RSI 모멘텀, 업종 상대 밸류에이션의 평균입니다. 같은 엔진을 전일 종가(T-1)와 당일 종가(T)에 똑같이 돌리기 때문에, 등급 변동(Tier Movers)은 등급이 바뀐 순간을 그대로 보여 줍니다. B→A 이동은 같은 여섯 피처를 하루 뒤 다시 계산한 결과일 뿐입니다.</p>

<h2>등급은 카드의 다른 블록과 함께 읽습니다</h2>
<ul>
<li><b>5개 통합 바</b> — 점수가 추세에서 왔는지, 수급에서 왔는지, 5% 보조 레이어에서 왔는지 보여 줍니다. 추세 바는 높은데 수급 바가 약하면 참여 없이 오르는 종목입니다.</li>
<li><b>지지·저항·이탈 참고선</b> — 저항은 종가 +10%, 이탈은 종가 −10%로 기계적이며, 지지 참고대는 폭을 ATR(14)에 연동한 5일·20일 이동평균 밴드입니다. 예측이 아니라 연구용 참고선입니다.</li>
<li><b>게이트·상한</b> — 원점수보다 등급을 낮게 묶을 수 있습니다. 역배열, 볼린저 하단 터치, 레버리지·인버스(최대 B)는 등급 상한이고, 손익비가 나쁘면 강등되며, 당일 급등은 표시됩니다. 배지가 있으면 점수를 그와 함께 읽어야 합니다.</li>
<li><b>ATR·변동성</b> — 밴드 폭이 얼마나 넓은지 알려 줍니다. 변동성이 큰 종목은 지지대가 넓어져, 점수가 같아도 손익비 계산이 달라집니다.</li>
</ul>

<h2>흔한 오해 다섯 가지</h2>
<ol>
<li><b>"S는 매수 신호"</b> — 아닙니다. 등급은 입력값 하나이고, 연구 관찰 조건은 지지 참고대 안에 종가가 들어오는 것이며, 그것조차 매매 신호가 아닌 공개 검증용 참고 기록입니다.</li>
<li><b>"C는 나쁜 기업"</b> — C는 오늘의 추세·수급이 가장 약한 등급일 뿐, 기업의 평가가 아닙니다. 훌륭한 기업도 조정기에 오래 머뭅니다.</li>
<li><b>시장 간 원점수 비교</b> — 한국과 나머지 9개 시장은 하한과 z통계량이 다릅니다. 시장 안에서 비교하거나, 해당 시장 하한 대비 등급 문자로 비교하세요.</li>
<li><b>상한 무시</b> — 역배열 상한이 걸린 70점 종목과 그렇지 않은 70점 종목은 다릅니다.</li>
<li><b>하루치만 보기</b> — 등급은 이동평균과 거래량 비율의 스냅샷입니다. Tier Movers로 며칠 흐름을 보세요. 하루 거래량 급증으로 C→B가 된 것과 꾸준히 올라온 것은 다른 사건입니다.</li>
</ol>

<h2>등급이 역사적으로 보여 준 것</h2>
<p>일반 주식의 종가가 지지 참고대 안에 들어오면 관찰을 시작하고 +10% 연구 기준 상단·−10% 하단·최대 60거래일 관찰로 정산한 검증 연구에서, S등급이 두 시장 모두에서 전체 기간 기준 가장 좋은 결과를 냈고, 미국은 아웃오브샘플에서도 S&gt;A&gt;B&gt;C 순서가 유지됐으며 한국은 S등급 우위만 확인됩니다(A·B·C 순서는 통계적으로 불안정). 한국(2022~2026년, 5년): S등급 1,032건, 상단 도달률 57.2%, 평균 +2.35%, 손익비(PF) 1.49, 아웃오브샘플 검증 구간 58.8%·+2.98%·PF 1.62. 미국(2017~2026년, 10년): S등급 1,860건, 상단 도달률 60.5%, 평균 +2.30%, PF 1.63, 검증 구간 58.1%·+2.05%·PF 1.48. 전체 평균 상단 도달률은 한국 54.4%, 미국 54.5%였습니다. 과거 일봉 백테스트이며 수수료·세금은 반영하지 않았고, 미래 수익을 보장하지 않습니다.</p>

<div class="callout warn"><b>참고치이며 투자 자문이 아닙니다.</b> 점수·등급·가격선은 공개 시세로 계산한 정량 참고치이며, 매매 추천이나 투자 자문이 아닙니다.</div>

<p>다음으로 <a href="../200-day-moving-average-and-volume/">추세 위치와 거래량이 TrendFlow 95%를 책임지는 이유</a>, 또는 <a href="../atr-support-band-explained/">ATR 연동 지지 밴드</a>를 읽어 보세요. 전체 규칙은 <a href="../../methodology/">산출 방법론</a>, 사후에 손대지 않은 라이브 결과는 <a href="../../track-record/">검증 기록</a>에 있습니다.</p>
""",
    },
    {
        "slug": "200-day-moving-average-and-volume",
        "category_en": "Score engine",
        "topic_en": "v8 TrendFlow 95:5 score composition",
        "title_en": "Why Trend Position + Volume/Turnover Drive 95% of TrendFlow",
        "title_ko": "TrendFlow 점수의 95%를 추세 위치와 거래량·거래대금이 차지하는 이유",
        "title_ja": "TrendFlow スコアの95%をトレンド位置と出来高・売買代金が占める理由",
        "title_zh": "为何趋势位置与成交量/成交额决定 TrendFlow 的 95%",
        "short_en": "Why Trend Position + Volume Drive 95% of TrendFlow",
        "short_ko": "TrendFlow 95%를 차지하는 추세·거래량",
        "desc_en": "A walk through the six TrendFlow features — 200-day MA, 250-day range position, 50>200, 5d/20d volume ratio, turnover trend and today's volume — and the sigmoid that maps them to a score.",
        "desc_ko": "6개 TrendFlow 피처(200일선, 250일 범위 위치, 50&gt;200, 5/20일 거래량 비율, 거래대금 추세, 당일 거래량)와 이를 점수로 바꾸는 시그모이드를 풀어 씁니다.",
        "desc_ja": "TrendFlow の6ファクター（200日線、250日レンジ位置、50>200、5/20日出来高比、売買代金トレンド、当日出来高）とスコア化の仕組み。",
        "desc_zh": "解析 TrendFlow 六大因子（200日均线、250日区间位置、50>200、5/20日成交量比、成交额趋势、当日成交量）及其评分映射。",
        "card_en": "The six features behind 95% of the score, the frozen z-statistics, the 8-point penalty and why 95:5 beat 90:10.",
        "card_ko": "점수의 95%를 만드는 6개 피처, 고정 z통계량, 8점 감점, 95:5가 90:10을 이긴 이유.",
        "read_min": 9,
        "date": "2026-12-28",
        "related": ["how-to-read-quant-tiers", "relative-strength-momentum-valuation", "avoiding-overfitting-in-stock-scoring"],
        "body_en": """
<p>StockTier Global's headline score is called <b>v8 TrendFlow 95:5</b>. The name is literal: 95% of the score comes from TrendFlow, which averages six features describing long-term trend position and volume/turnover behaviour, and 5% comes from a separate auxiliary score built from relative strength, momentum and valuation. This guide explains each of the six features, how they are combined, and why such a lopsided weighting was chosen over the more balanced models that look better on paper.</p>

<h2>The six features</h2>
<div class="table-wrap"><table>
<thead><tr><th>Feature</th><th>Calculation</th><th>What it captures</th></tr></thead>
<tbody>
<tr><td><b>Above 200-day MA</b></td><td>1 if close &gt; 200-day SMA, else 0</td><td>Whether the long-term trend is up at all</td></tr>
<tr><td><b>250-day range position</b></td><td>(close − 250-day low) ÷ (250-day high − 250-day low) × 100</td><td>Where price sits inside the past year's range</td></tr>
<tr><td><b>50-day MA &gt; 200-day MA</b></td><td>1 if the 50-day SMA is above the 200-day SMA, else 0</td><td>Medium-term trend confirming the long-term one</td></tr>
<tr><td><b>5d/20d volume ratio</b></td><td>5-day average volume ÷ 20-day average volume (including today)</td><td>Whether trading activity is picking up or fading</td></tr>
<tr><td><b>5d/20d turnover trend</b></td><td>Last 5-day average turnover ÷ prior 20-day average turnover</td><td>Money flow, weighted by price — volume alone can flatter cheap stocks</td></tr>
<tr><td><b>Today's volume ratio</b></td><td>Today's volume ÷ prior 20-day average volume</td><td>Same-day participation spike or apathy</td></tr>
</tbody></table></div>
<p>Three features measure the same underlying idea — a durable uptrend — from three angles: the binary hurdle (above the 200-day), the continuous position (where in the 250-day range), and the crossover state (50-day above 200-day). Three more measure participation from volume and turnover. Nothing here uses revenue, earnings estimates, news or valuation. That is deliberate: the score is a trend-and-participation instrument, not a fundamental quality score.</p>

<h2>Standardize, average, sigmoid</h2>
<p>Raw features live on different scales, so each is standardized against means and standard deviations frozen from the training cross-section: Korea uses Korean statistics, and the other nine markets share the US statistics.</p>
<div class="table-wrap"><table>
<thead><tr><th>Feature</th><th class="num">Korea mean μ</th><th class="num">Korea σ</th><th class="num">Other 9 μ</th><th class="num">Other 9 σ</th></tr></thead>
<tbody>
<tr><td>Above 200-day MA</td><td class="num">0.3544</td><td class="num">0.4783</td><td class="num">0.5694</td><td class="num">0.4952</td></tr>
<tr><td>250-day range position (%)</td><td class="num">35.28</td><td class="num">25.45</td><td class="num">55.13</td><td class="num">30.65</td></tr>
<tr><td>50-day MA &gt; 200-day MA</td><td class="num">0.4299</td><td class="num">0.4951</td><td class="num">0.6240</td><td class="num">0.4844</td></tr>
<tr><td>5d/20d volume ratio</td><td class="num">0.9207</td><td class="num">0.3505</td><td class="num">0.9982</td><td class="num">0.3047</td></tr>
<tr><td>5d/20d turnover trend</td><td class="num">0.9581</td><td class="num">1.7881</td><td class="num">1.0618</td><td class="num">3.9045</td></tr>
<tr><td>Today's volume ratio</td><td class="num">0.8585</td><td class="num">1.2815</td><td class="num">1.0286</td><td class="num">3.8058</td></tr>
</tbody></table></div>
<p class="table-note">Frozen training windows: Korea 2022–2024, other nine markets 2017–2023. For ETFs and instruments without a 200-day history the missing feature is treated as z = 0.</p>
<p>Each z-score is clipped to ±2.5 so one extreme day cannot dominate, then averaged: <code>z̄ = (z₁ + z₂ + z₃ + z₄ + z₅ + z₆) ÷ 6</code>. The TrendFlow score is <code>100 × sigmoid(2.2 × z̄)</code>: a stock at the training-average trend state scores about 50, one a standard deviation above averages around 77, and one below averages in the 20s. One adjustment is applied after the sigmoid: an <b>8-point penalty</b> when the close is at or below the 200-day MA <i>and</i> the 250-day range position sits between 30% and 60%. That is the "stuck in the middle, below the long-term line" zone — neither a clear base nor a clear uptrend — and the penalty pushes it down without treating it as a downtrend.</p>

<h2>Why 95:5, not a "balanced" model</h2>
<p>An obvious instinct is to give fundamental and momentum signals more room — 90:10, for instance. That was tested. In the US training window, a 90:10 blend <b>inverted the S &gt; A ordering</b>: top-tier names stopped outperforming the next tier. The 95:5 split is the highest auxiliary weight at which the tier ordering held in training, and it was then confirmed unchanged on the test windows. The lesson generalizes: extra inputs only help if they add information the core features do not already contain. Momentum and relative strength overlap heavily with a trend-and-volume score, and valuation is slow-moving; giving them 10% added noise rather than signal.</p>

<h2>Worked example: two megacaps, one day</h2>
<p>At a December 2026 snapshot close, Microsoft (MSFT) scored <b>B 62.2</b>. Its trend bar — the average contribution of the three trend features — was 74.4 and its flow bar 46.2. NVIDIA (NVDA) scored <b>C 20.2</b>, with a trend bar of 6.6 and a flow bar of 43.2. The flow bars are close; the difference is entirely the trend block. NVIDIA's card read: below the 200-day MA, 50-day MA below 200-day MA, and price at 19% of its 250-day range. Note that the 8-point penalty only applies in the 30–60% zone — at 19% the stock is in a clear low-range state and is simply scored low by the continuous features rather than penalized.</p>

<h2>What the 95% does and does not see</h2>
<ul>
<li><b>It sees</b> the long-term direction of price, where price sits within a year's range, and whether money is actually flowing in through volume and turnover.</li>
<li><b>It does not see</b> earnings quality, balance-sheet risk, news events, upcoming earnings dates, dividends or your own portfolio. Those arrive only through the 5% valuation/RS/momentum guardrail, and only softly.</li>
<li><b>Turnover matters as much as volume</b> because for many Asian markets, and for low-priced shares anywhere, raw share volume inflates without money actually increasing. Turnover = volume × price, so a 5-day turnover trend catches flow that a volume ratio misses.</li>
</ul>

<div class="callout info"><b>Check it on the card.</b> Every stock page shows the five unified bars — long-term trend position (47.5%), volume and value flow (47.5%), relative strength (1.67%), momentum (1.67%) and valuation (1.66%) — so you can see exactly where a stock's score came from.</div>

<p>Continue with <a href="../atr-support-band-explained/">how the ATR-linked support band turns volatility into price levels</a>, or see the full formulas on the <a href="../../methodology/">Methodology</a> page. For how these weights were validated, read <a href="../avoiding-overfitting-in-stock-scoring/">out-of-sample testing explained</a>.</p>
""",
        "body_ko": """
<p>스톡티어 글로벌의 대표 점수는 <b>v8 TrendFlow 95:5</b>입니다. 이름 그대로입니다. 점수의 95%는 장기 추세 위치와 거래량·거래대금 흐름을 나타내는 6개 피처를 평균한 TrendFlow에서 나오고, 5%는 상대강도·모멘텀·가치로 만든 별도의 보조 점수에서 나옵니다. 이 글은 6개 피처와 결합 방식, 그리고 종이 위에서 더 좋아 보이는 "균형 잡힌" 모델 대신 이렇게 치우친 가중치를 고른 이유를 설명합니다.</p>

<h2>여섯 개의 피처</h2>
<div class="table-wrap"><table>
<thead><tr><th>피처</th><th>계산</th><th>포착하는 것</th></tr></thead>
<tbody>
<tr><td><b>200일선 위 여부</b></td><td>종가 &gt; 200일 SMA면 1, 아니면 0</td><td>장기 추세가 상승인지 자체</td></tr>
<tr><td><b>250일 범위 내 위치</b></td><td>(종가 − 250일 최저) ÷ (250일 최고 − 250일 최저) × 100</td><td>1년 범위 안에서 가격이 어디인지</td></tr>
<tr><td><b>50일선 &gt; 200일선</b></td><td>50일 SMA가 200일 SMA 위면 1</td><td>중기 추세가 장기 추세를 확인하는지</td></tr>
<tr><td><b>5/20일 거래량 비율</b></td><td>5일 평균 거래량 ÷ 20일 평균 거래량(당일 포함)</td><td>거래 참여가 늘고 있는지 꺼지고 있는지</td></tr>
<tr><td><b>5/20일 거래대금 추세</b></td><td>최근 5일 평균 거래대금 ÷ 이전 20일 평균 거래대금</td><td>가격을 곱한 자금 흐름 — 거래량만 보면 저가주가 과대평가됨</td></tr>
<tr><td><b>당일 거래량 비율</b></td><td>당일 거래량 ÷ 이전 20일 평균 거래량</td><td>당일 참여 급증 또는 무관심</td></tr>
</tbody></table></div>
<p>셋은 같은 생각 — 지속되는 상승 추세 — 을 세 각도에서 봅니다: 이분법 관문(200일선 위), 연속적 위치(250일 범위 내), 배열 상태(50일선&gt;200일선). 나머지 셋은 거래량과 거래대금으로 참여도를 봅니다. 매출, 이익 추정, 뉴스, 밸류에이션은 전혀 쓰지 않습니다. 의도된 설계입니다. 이 점수는 추세·참여도 도구이며 펀더멘털 품질 점수가 아닙니다.</p>

<h2>표준화 → 평균 → 시그모이드</h2>
<p>원시 피처는 단위가 달라 각각 학습 교차표의 평균·표준편차로 표준화합니다. 한국은 한국 통계량, 나머지 9개 시장은 미국 통계량을 함께 씁니다.</p>
<div class="table-wrap"><table>
<thead><tr><th>피처</th><th class="num">한국 μ</th><th class="num">한국 σ</th><th class="num">기타 9개 μ</th><th class="num">기타 9개 σ</th></tr></thead>
<tbody>
<tr><td>200일선 위</td><td class="num">0.3544</td><td class="num">0.4783</td><td class="num">0.5694</td><td class="num">0.4952</td></tr>
<tr><td>250일 범위 위치(%)</td><td class="num">35.28</td><td class="num">25.45</td><td class="num">55.13</td><td class="num">30.65</td></tr>
<tr><td>50일선 &gt; 200일선</td><td class="num">0.4299</td><td class="num">0.4951</td><td class="num">0.6240</td><td class="num">0.4844</td></tr>
<tr><td>5/20일 거래량 비율</td><td class="num">0.9207</td><td class="num">0.3505</td><td class="num">0.9982</td><td class="num">0.3047</td></tr>
<tr><td>5/20일 거래대금 추세</td><td class="num">0.9581</td><td class="num">1.7881</td><td class="num">1.0618</td><td class="num">3.9045</td></tr>
<tr><td>당일 거래량 비율</td><td class="num">0.8585</td><td class="num">1.2815</td><td class="num">1.0286</td><td class="num">3.8058</td></tr>
</tbody></table></div>
<p class="table-note">고정 학습 구간: 한국 2022~2024년, 나머지 9개 시장 2017~2023년. 200일 이력이 없는 ETF 등은 결측 피처를 z=0으로 처리합니다.</p>
<p>각 z점수는 ±2.5로 잘라 하루의 극단값이 지배하지 못하게 한 뒤 평균냅니다: <code>z̄ = (z₁+…+z₆) ÷ 6</code>. TrendFlow 점수는 <code>100 × sigmoid(2.2 × z̄)</code>입니다. 학습 평균 수준의 종목은 약 50점, 1표준편차 위는 약 77점, 아래는 20점대가 됩니다. 시그모이드 뒤에 한 가지 보정이 있습니다. 종가가 200일선 이하이면서 250일 범위 위치가 30~60% 사이일 때 <b>8점 감점</b>입니다. 이 구간은 "장기선 아래에서 중간에 끼인" 상태로, 명확한 바닥도 명확한 상승도 아닙니다.</p>

<h2>왜 95:5인가 — "균형 잡힌" 모델이 아니라</h2>
<p>펀더멘털·모멘텀에 더 많은 비중을 주고 싶은 유혹이 자연스럽습니다(예: 90:10). 검증해 봤습니다. 미국 학습 구간에서 90:10 혼합은 <b>S &gt; A 순서를 뒤집었습니다</b>. 최상위 등급이 다음 등급을 앞서지 못하게 된 것입니다. 95:5는 학습 구간에서 등급 서열이 유지되는 가장 높은 보조 가중치였고, 그대로 검증 구간에서 확인됐습니다. 교훈은 일반적입니다. 추가 입력은 핵심 피처가 담지 못한 정보를 줄 때만 도움이 됩니다. 모멘텀·상대강도는 추세·거래량 점수와 많이 겹치고, 가치는 천천히 움직입니다. 10%를 주면 신호가 아니라 잡음이 늘어납니다.</p>

<h2>예시: 같은 날 두 대형주</h2>
<p>2026년 12월 말 스냅샷 종가 기준 마이크로소프트(MSFT)는 <b>B 62.2점</b>. 추세 바(추세 3개 피처의 평균 기여)는 74.4, 수급 바는 46.2였습니다. 엔비디아(NVDA)는 <b>C 20.2점</b>, 추세 바 6.6, 수급 바 43.2였습니다. 수급 바는 비슷하고 차이는 전부 추세 블록입니다. 엔비디아 카드에는 200일선 아래, 50일선 &lt; 200일선, 250일 범위 19% 위치가 적혀 있었습니다. 8점 감점은 30~60% 구간에만 적용된다는 점도 눈여겨보세요. 19%는 명확한 저구간 상태이므로 감점이 아니라 연속 피처에서 낮은 점수를 받습니다.</p>

<h2>95%가 보는 것과 못 보는 것</h2>
<ul>
<li><b>본다</b> — 가격의 장기 방향, 1년 범위 안의 위치, 거래량·거래대금으로 실제 돈이 들어오는지.</li>
<li><b>못 본다</b> — 이익의 질, 재무 위험, 뉴스, 실적 발표일, 배당, 여러분의 포트폴리오. 이들은 5% 가치·상대강도·모멘텀 가드레일을 통해서만, 그것도 약하게 반영됩니다.</li>
<li><b>거래대금이 거래량만큼 중요한 이유</b> — 아시아 여러 시장과 저가주에서는 거래량(주식 수)만 부풀어도 실제 자금은 늘지 않습니다. 거래대금 = 거래량 × 가격이므로 5일 거래대금 추세가 거래량 비율이 놓치는 흐름을 잡습니다.</li>
</ul>

<div class="callout info"><b>카드에서 확인하세요.</b> 모든 종목 페이지에 5개 통합 바 — 장기 추세 위치(47.5%), 거래량·대금 흐름(47.5%), 상대강도(1.67%), 모멘텀(1.67%), 가치(1.66%) — 가 표시되어 점수가 어디서 왔는지 바로 볼 수 있습니다.</div>

<p>이어서 <a href="../atr-support-band-explained/">ATR 연동 지지 밴드가 변동성을 가격으로 바꾸는 방식</a>을 보거나, 전체 수식은 <a href="../../methodology/">산출 방법론</a>에서 확인하세요. 가중치 검증 과정은 <a href="../avoiding-overfitting-in-stock-scoring/">아웃오브샘플 검증 해설</a>에 있습니다.</p>
""",
    },
    {
        "slug": "atr-support-band-explained",
        "category_en": "Price levels",
        "topic_en": "ATR-linked support bands and fixed ±10% levels",
        "title_en": "How ATR-Linked Support Bands Adapt to High vs. Low Volatility Stocks",
        "title_ko": "ATR 연동 지지 밴드는 변동성이 큰 종목과 작은 종목에 어떻게 적응하는가",
        "title_ja": "ATR 連動サポート帯は高ボラティリティ銘柄と低ボラティリティ銘柄にどう適応するか",
        "title_zh": "ATR 联动支撑区如何适应高波动与低波动股票",
        "short_en": "How ATR-Linked Support Bands Adapt to Volatility",
        "short_ko": "ATR 연동 지지 밴드와 변동성",
        "desc_en": "The support zone formula: band width = clamp(0.8 × ATR(14)/close, 2.0%, 3.5%), why it sits on the 5/20-day MA and Bollinger bands, and how it interacts with the fixed +10%/−10% levels.",
        "desc_ko": "지지 참고대 공식 — 밴드 폭 = clamp(0.8 × ATR(14)/종가, 2.0%, 3.5%), 5/20일선·볼린저 밴드와의 관계, 고정 ±10% 선과의 상호작용.",
        "desc_ja": "サポート帯の式：帯幅 = clamp(0.8 × ATR(14)/終値, 2.0%, 3.5%)、5/20日線・ボリンジャー・バンドとの関係、固定 ±10% 線との連動。",
        "desc_zh": "支撑区公式：带宽 = clamp(0.8 × ATR(14)/收盘价, 2.0%, 3.5%)，与 5/20 日均线、布林带及固定 ±10% 价位的关系。",
        "card_en": "Band width = 0.8 × ATR(14) clamped to 2.0–3.5% — with real examples from NVIDIA, Microsoft and Eli Lilly.",
        "card_ko": "밴드 폭 = 0.8 × ATR(14), 2.0~3.5%로 제한 — 엔비디아·MS·릴리 실제 수치 예시.",
        "read_min": 8,
        "date": "2026-12-28",
        "related": ["how-to-read-quant-tiers", "why-60-day-expiry-matters", "reading-forward-track-record"],
        "body_en": """
<p>Under the score, every StockTier Global card shows three price lines: a support zone, a resistance line and a downside reference line. Two of them are mechanically fixed — resistance is the latest close +10%, the downside reference is the close −10% — and the third, the support zone, is the adaptive one. It is a 5-day/20-day moving-average band whose width is tied to the stock's own volatility, measured by the 14-day Average True Range (ATR). This guide explains the formula and what it means for stocks that move 1% a day versus stocks that move 6%.</p>

<h2>The formula in one line</h2>
<p class="formula">band width = clamp(0.8 × ATR(14) ÷ close, 2.0%, 3.5%)</p>
<p>ATR(14) is the 14-session average of true range — roughly how far the stock travels in a day, gaps included. Dividing by the close turns it into a percentage. Multiplying by 0.8 makes the band a fraction of one normal day's move; the clamp keeps it between 2.0% and 3.5% so that neither a sleepy utility nor a volatile growth stock ends up with a nonsensical band. The band then has one of two constructions, depending on where the close is relative to the 20-day moving average.</p>

<h3>When the close is at or above the 20-day MA</h3>
<ul>
<li><b>Support bottom</b> = max(Bollinger midline, close − 0.8 × ATR(14)) — the higher of the 20-day average and a one-standard excursion below the close.</li>
<li><b>Support top</b> = min(close, 5-day MA), capped so that the band never exceeds the clamp width.</li>
</ul>
<h3>When the close is below the 20-day MA</h3>
<ul>
<li><b>Support bottom</b> = max(Bollinger lower band, 20-day low) — the stronger of the two potential floors.</li>
<li><b>Support top</b> = bottom × (1 + band width).</li>
</ul>
<p>The <b>support average</b> shown in the middle of the card is simply (bottom + top) ÷ 2. Notice what the formula does: in an uptrend it hugs the short-term moving averages from below, and in a pullback it steps down to the Bollinger lower band or the 20-day low instead of guessing. The zone never enters the score. It is reference information only.</p>

<h2>High volatility vs low volatility, with real numbers</h2>
<div class="table-wrap"><table>
<thead><tr><th>Stock (Dec 2026 snapshot)</th><th class="num">ATR(14)</th><th class="num">0.8 × ATR</th><th class="num">Band width used</th><th>Support zone</th></tr></thead>
<tbody>
<tr><td><b>NVIDIA</b> (NVDA) · $141.83</td><td class="num">6.1%</td><td class="num">4.9%</td><td class="num">3.5% (cap)</td><td>$137.58 – $140.05</td></tr>
<tr><td><b>Microsoft</b> (MSFT) · $466.63</td><td class="num">2.9%</td><td class="num">2.3%</td><td class="num">2.3%</td><td>$456.63 – $459.33</td></tr>
<tr><td><b>Eli Lilly</b> (LLY) · $1,349.81</td><td class="num">2.4%</td><td class="num">1.9%</td><td class="num">2.0% (floor)</td><td>$1,294.03 – $1,319.91</td></tr>
<tr><td><b>Samsung Electronics</b> (005930) · ₩183,900</td><td class="num">5.1%</td><td class="num">4.1%</td><td class="num">3.5% (cap)</td><td>₩169,864 – ₩175,809</td></tr>
</tbody></table></div>
<p>NVIDIA moves 6.1% on an average day, so 0.8 × ATR would be 4.9% — wide enough that the clamp pulls it back to 3.5%. Eli Lilly's 2.4% ATR gives 1.9%, just under the floor, so its band is set to 2.0%. Microsoft sits in the middle at 2.3%. The purpose of the clamp is to stop the band from becoming either meaningless (a 0.8% support zone for a stock that swings 1.5% before lunch) or a trap (a 6% zone for a stock that frequently gaps). For Samsung Electronics the zone is 169,864–175,809 won below a 183,900 close — about 4.4% below the close at its midpoint, reflecting a 5.1% ATR and the below-20-day construction.</p>

<h2>Why ATR-linked, not a fixed percentage</h2>
<p>A fixed "buy within 3% of the close" rule treats a utility and a semiconductor stock the same. In practice a 3% dip is a routine day for one and a major event for the other. Linking the width to ATR means the support zone asks the same question of every stock: <i>has price pulled back by a normal fraction of its own daily range into a technically supported area?</i> The 2.0–3.5% clamp exists because the raw ATR relationship breaks at the extremes, and because the study's entry rule needs zones that are comparable across markets and regimes.</p>

<h2>The fixed ±10% lines and the risk/reward arithmetic</h2>
<p>Resistance (+10% from close) and the downside reference (−10% from close) are constants for every instrument. They define the study's reference range — study upper +10%, study lower −10%, maximum observation 60 trading days — which keeps reward/risk at exactly 1.00 from the close by construction. The card also prints the initial risk/reward <b>from the support average</b>: (study upper − support average) ÷ (support average − study lower). Because the study lower bound is 10% below the close and the support zone sits below the close, the R/R from support is always lower than 1.00, and it falls further as the support zone sits deeper. That is the honest trade-off of waiting for a pullback: a better entry price into a support zone buys less room to the study lower bound.</p>
<div class="callout brand"><b>Example.</b> Microsoft, December 2026 snapshot: support average $457.98, study upper bound $513.29 (+10% from $466.63), study lower bound $419.97 (−10%). From the close the R/R is 1.00. From the support average it is (513.29 − 457.98) ÷ (457.98 − 419.97) = 1.45 — because the entry is 1.85% below the close, the study upper bound is now 12.1% away and the study lower bound only 8.3% away. NVIDIA on the same day had support average $138.81, so the R/R from support was 1.26 and the study upper bound only 12.4% above it.</div>

<h2>How the support zone is used in the study</h2>
<p>When a common stock listed for at least 120 sessions closes inside its support zone (support_min to support_max), the public Support-Zone Study records an observation, with the entry price set to that day's close and the fixed +10% / −10% / 60-day bracket applied from there. It is a reference observation for open verification, not a trading signal. New listings under 120 sessions, leveraged and inverse products, and ETFs do not enter the study. Results are published daily on the <a href="../../track-record/">Track Record</a> page, using all tiers (S, A, B and C) and all 10 markets.</p>
<p>Two cautions are worth repeating. First, the zone is derived from moving averages and ATR — it knows nothing about earnings dates or support/resistance from older price structure. Second, a close inside the zone is a pullback into a mechanically defined area, not a prediction that price will bounce.</p>

<div class="callout warn"><b>Reference levels, not advice.</b> Support, resistance and downside reference lines are calculated reference values and are not investment advice.</div>

<p>Read next: <a href="../why-60-day-expiry-matters/">why a 60-trading-day horizon matters</a>, or <a href="../reading-forward-track-record/">how to read the forward-tested track record</a> without hindsight bias.</p>
""",
        "body_ko": """
<p>스톡티어 글로벌 카드의 점수 아래에는 세 개의 가격선이 있습니다. 지지 참고대, 상단 저항 참고선, 하방 이탈 참고선입니다. 이 중 둘은 기계적으로 고정입니다. 저항은 최근 종가 +10%, 이탈은 종가 −10%입니다. 셋째인 지지 참고대가 적응형입니다. 5일·20일 이동평균 밴드이고, 폭은 14일 평균진폭(ATR)으로 측정한 그 종목의 변동성에 연동됩니다. 이 글은 공식과, 하루에 1%씩 움직이는 종목과 6%씩 움직이는 종목에서 그것이 무엇을 뜻하는지 설명합니다.</p>

<h2>한 줄 공식</h2>
<p class="formula">밴드 폭 = clamp(0.8 × ATR(14) ÷ 종가, 2.0%, 3.5%)</p>
<p>ATR(14)는 14거래일 평균 실제 범위(갭 포함)로, 그 종목이 하루에 대략 얼마나 움직이는지를 나타냅니다. 종가로 나누면 백분율이 됩니다. 0.8을 곱하는 것은 보통 하루 변동의 일부 분량만 밴드로 쓰겠다는 뜻이고, 2.0~3.5% 제한은 변동성이 아주 작은 종목이나 아주 큰 종목에서 터무니없는 밴드가 생기지 않게 합니다. 밴드 구조는 종가가 20일선 위인지 아래인지에 따라 둘 중 하나입니다.</p>
<ul>
<li><b>종가 ≥ 20일선</b> — 하단 = max(볼린저 중심선, 종가 − 0.8 × ATR), 상단 = min(종가, 5일선)을 밴드 폭 상한 안에서 제한.</li>
<li><b>종가 &lt; 20일선</b> — 하단 = max(볼린저 하단, 20일 최저가), 상단 = 하단 × (1 + 밴드 폭).</li>
</ul>
<p>카드 가운데 표시되는 <b>지지 참고대 평균</b>은 (하단 + 상단) ÷ 2입니다. 상승 추세에서는 단기 이동평균 아래를 받치고, 조정에서는 볼린저 하단이나 20일 최저가로 내려가 지지선을 추정합니다. 이 구간은 점수에 들어가지 않는 참고 정보입니다.</p>

<h2>고변동성과 저변동성 — 실제 수치</h2>
<div class="table-wrap"><table>
<thead><tr><th>종목(2026년 12월 스냅샷)</th><th class="num">ATR(14)</th><th class="num">0.8 × ATR</th><th class="num">적용 폭</th><th>지지 참고대</th></tr></thead>
<tbody>
<tr><td><b>엔비디아</b> (NVDA) · $141.83</td><td class="num">6.1%</td><td class="num">4.9%</td><td class="num">3.5% (상한)</td><td>$137.58 – $140.05</td></tr>
<tr><td><b>마이크로소프트</b> (MSFT) · $466.63</td><td class="num">2.9%</td><td class="num">2.3%</td><td class="num">2.3%</td><td>$456.63 – $459.33</td></tr>
<tr><td><b>일라이 릴리</b> (LLY) · $1,349.81</td><td class="num">2.4%</td><td class="num">1.9%</td><td class="num">2.0% (하한)</td><td>$1,294.03 – $1,319.91</td></tr>
<tr><td><b>삼성전자</b> (005930) · ₩183,900</td><td class="num">5.1%</td><td class="num">4.1%</td><td class="num">3.5% (상한)</td><td>₩169,864 – ₩175,809</td></tr>
</tbody></table></div>
<p>엔비디아는 평균 하루 변동이 6.1%여서 0.8×ATR가 4.9%가 되지만, 상한에 걸려 3.5%로 줄어듭니다. 일라이 릴리는 2.4% ATR에서 1.9%가 나와 하한 2.0%로 올라갑니다. 마이크로소프트는 그 중간 2.3%입니다. 제한을 두는 이유는 밴드가 너무 좁아 의미가 없어지거나(하루 1.5%씩 움직이는 종목에 0.8% 지지대) 너무 넓어 함정이 되는(자주 갭이 나는 종목에 6% 구간) 것을 막기 위해서입니다.</p>

<h2>고정 비율이 아니라 ATR에 연동하는 이유</h2>
<p>"종가 3% 이내 매수" 같은 고정 규칙은 유틸리티주와 반도체주를 똑같이 취급합니다. 현실에서 3% 하락은 한쪽에는 평범한 하루, 다른 쪽에는 큰 사건입니다. 폭을 ATR에 연동하면 지지대는 모든 종목에 같은 질문을 던집니다. <i>가격이 자기 하루 변동폭의 보통 분량만큼 되돌려져 기술적 지지 구역에 들어왔는가?</i> 2.0~3.5% 제한은 원시 관계가 극단에서 깨지기 때문에, 그리고 시장·국면을 넘나들며 비교 가능한 구간이 필요하기 때문에 둡니다.</p>

<h2>고정 ±10% 선과 손익비</h2>
<p>저항(종가 +10%)과 이탈(종가 −10%)은 모든 종목에 동일한 상수입니다. 연구의 정산 규칙 — 연구 기준 상단 +10%, 하단 −10%, 최대 관찰 60거래일 — 을 정의하며, 종가 기준 손익비를 구조적으로 1.00으로 만듭니다. 카드에는 <b>지지 평균 기준</b> 초기 손익비도 표시합니다: (연구 기준 상단 − 지지평균) ÷ (지지평균 − 연구 기준 하단). 연구 기준 하단은 종가보다 10% 아래, 지지대는 종가 아래에 있으므로 지지 기준 손익비는 항상 1.00보다 낮고, 지지대가 깊을수록 더 낮아집니다. 이는 지지대까지 기다리는 것의 정직한 대가입니다. 진입가가 낮아지면 연구 기준 하단까지의 여유가 줄어듭니다.</p>
<div class="callout brand"><b>예시.</b> 마이크로소프트, 2026년 12월 스냅샷: 지지 평균 $457.98, 연구 기준 상단 $513.29, 하단 $419.97. 종가 기준 손익비 1.00, 지지 평균 기준 (513.29−457.98)÷(457.98−419.97) = 1.45. 진입가가 종가보다 1.85% 낮아 연구 기준 상단까지 12.1%, 하단까지 8.3%가 됐기 때문입니다. 같은 날 엔비디아는 지지 평균 $138.81로 지지 기준 손익비 1.26이었습니다.</div>

<h2>연구에서 지지 참고대를 쓰는 방식</h2>
<p>상장 120거래일 이상인 일반 주식의 종가가 지지 참고대(support_min~support_max) 안에 들어오면 공개 지지 참고대 연구(Support-Zone Study)가 관찰을 기록합니다. 기준가는 그날 종가이며 거기서부터 +10%/−10%/60일 규칙을 적용합니다. 매매 신호가 아닌 공개 검증용 관찰입니다. 120거래일 미만 신규 상장, 레버리지·인버스, ETF는 연구 대상에서 빠집니다. 결과는 <a href="../../track-record/">검증 기록</a>에 매일 모든 등급(S·A·B·C)·10개국 기준으로 공개됩니다.</p>
<p>지지대는 이동평균과 ATR에서 나온 값이므로 실적 발표일이나 오래된 가격 구조의 지지·저항은 알지 못합니다. 또 지지대 안에 종가가 들어온 것은 기계적으로 정의된 구역으로의 되돌림이지 반등 예측이 아닙니다.</p>

<div class="callout warn"><b>참고 가격선이며 투자 자문이 아닙니다.</b> 지지·저항·이탈 선은 계산된 참고치입니다.</div>

<p>다음으로 <a href="../why-60-day-expiry-matters/">60거래일 만료가 중요한 이유</a>, 또는 <a href="../reading-forward-track-record/">검증 기록을 사후 편향 없이 읽는 법</a>을 읽어 보세요.</p>
""",
    },
    {
        "slug": "ten-year-backtest-lessons",
        "category_en": "Evidence",
        "topic_en": "US 10-year and Korean 5-year backtest results",
        "title_en": "What 10 Years of US & 5 Years of Korean Backtesting Taught Us (Why Simple Beats Overfitting)",
        "title_ko": "미국 10년·한국 5년 백테스트에서 배운 것 — 단순한 모델이 과최적화를 이기는 이유",
        "title_ja": "米国10年・韓国5年のバックテストから学んだこと（単純さが過剰最適化に勝つ理由）",
        "title_zh": "美国十年与韩国五年回测的启示（为何简单胜过过度拟合）",
        "short_en": "What 10 Years of US & 5 Years of Korean Backtesting Taught Us",
        "short_ko": "미국 10년·한국 5년 백테스트의 교훈",
        "desc_en": "The full validation study: 12,791 US and 4,186 Korean entries, train vs out-of-sample results by tier, and the three add-ons that were tested and rejected — including the 90:10 weighting.",
        "desc_ko": "전체 검증 연구 — 미국 12,791건·한국 4,186건, 등급별 학습·검증 결과, 그리고 기각된 세 가지 아이디어(90:10 가중 포함).",
        "desc_ja": "検証研究の全体像：米国12,791件・韓国4,186件、学習と検証のティア別結果、そして却下された3つのアイデア（90:10 の重み付けを含む）。",
        "desc_zh": "完整验证研究：美国 12,791 笔、韩国 4,186 笔，各级别训练与样本外结果，以及被否决的三个附加设想（含 90:10 权重）。",
        "card_en": "12,791 US trades, 4,186 Korean trades, and three ideas that were tested and thrown out — index filter, flow bonus, 90:10 weights.",
        "card_ko": "미국 12,791건·한국 4,186건, 그리고 테스트 후 버린 세 아이디어 — 지수 필터, 수급 보너스, 90:10 가중.",
        "read_min": 10,
        "date": "2026-12-28",
        "related": ["avoiding-overfitting-in-stock-scoring", "how-to-read-quant-tiers", "reading-forward-track-record"],
        "body_en": """
<p>StockTier Global's rules were not chosen because they sounded sensible. Each major design decision — the six features, the 95:5 weighting, the percentile cut-offs, the +10% / −10% / 60-day bracket and the add-ons that were left out — came from a validation study on daily bars covering ten years of US data (2017–2026) and five years of Korean data (2022–2026). The study splits each market into a training window and an untouched test window. This guide walks through what it showed and the lessons that generalize beyond this one model.</p>

<h2>The study design</h2>
<ul>
<li><b>Entry</b> — a common stock listed for at least 120 sessions closes inside its 5-day/20-day ATR-linked support zone (this rule was applied consistently across the study; the tracker now records the same zones daily).</li>
<li><b>Settlement</b> — first of: study upper +10%, study lower −10%, or the close of the 60th trading day after entry.</li>
<li><b>Windows</b> — Korea: train 2022–2024, out-of-sample test 2025–2026. United States: train 2017–2023, out-of-sample test 2024–2026. Feature means and standard deviations, and grade cut-offs, were frozen on the training window and never recomputed on the test window.</li>
<li><b>Metrics</b> — reach rate = WIN ÷ (WIN + LOSS), average closed return across WIN, LOSS and EXPIRED, and profit factor (PF) = gross gains ÷ gross losses.</li>
</ul>

<h2>The headline numbers</h2>
<div class="table-wrap"><table>
<thead><tr><th>Window</th><th class="num">Entries n</th><th class="num">Reach rate</th><th class="num">Avg closed return</th><th class="num">Profit factor</th></tr></thead>
<tbody>
<tr><td><b>Korea — full (2022–2026, 5y)</b></td><td class="num">4,186</td><td class="num">54.4%</td><td class="num">+1.56%</td><td class="num">1.30</td></tr>
<tr><td>Korea — train (2022–2024)</td><td class="num">2,248</td><td class="num">52.0%</td><td class="num">+0.78%</td><td class="num">1.15</td></tr>
<tr><td>Korea — test (2025–2026, out-of-sample)</td><td class="num">1,938</td><td class="num">56.8%</td><td class="num">+2.49%</td><td class="num">1.48</td></tr>
<tr><td><b>US — full (2017–2026, 10y)</b></td><td class="num">12,791</td><td class="num">54.5%</td><td class="num">+1.47%</td><td class="num">1.29</td></tr>
<tr><td>US — train (2017–2023)</td><td class="num">7,860</td><td class="num">55.0%</td><td class="num">+1.51%</td><td class="num">1.31</td></tr>
<tr><td>US — test (2024–2026, out-of-sample)</td><td class="num">4,931</td><td class="num">53.8%</td><td class="num">+1.41%</td><td class="num">1.26</td></tr>
</tbody></table></div>
<p class="table-note">Backtests on past daily bars. No commissions, taxes or slippage are modelled. Past performance does not guarantee future results.</p>

<p>Two observations stand out. First, the out-of-sample results are close to the training results in the US (53.8% vs 55.0% reach rate; +1.41% vs +1.51% average; PF 1.26 vs 1.31) — a modest decay, which is exactly what an honest out-of-sample test should show. In Korea the test window was actually stronger than training (56.8% vs 52.0%, +2.49% vs +0.78%), which is better than expected and should be read with caution: a strong test period does not mean the rule has been "proven", only that it survived one unseen window.</p>

<h2>Does the tier ordering survive out of sample?</h2>
<div class="table-wrap"><table>
<thead><tr><th>S tier (95:5 unified)</th><th class="num">Trades</th><th class="num">Reach rate</th><th class="num">Avg return</th><th class="num">PF</th><th>Test window</th></tr></thead>
<tbody>
<tr><td>Korea — full</td><td class="num">1,032</td><td class="num">57.2%</td><td class="num">+2.35%</td><td class="num">1.49</td><td>58.8% · +2.98% · PF 1.62</td></tr>
<tr><td>US — full</td><td class="num">1,860</td><td class="num">60.5%</td><td class="num">+2.30%</td><td class="num">1.63</td><td>58.1% · +2.05% · PF 1.48</td></tr>
</tbody></table></div>
<p>The S tier was the strongest tier over the full periods in both markets (US 60.5% reach rate and +2.30% average against an all-market 54.5% and +1.47%; Korea 57.2% and +2.35% against 54.4% and +1.56%). In the US the S &gt; A &gt; B &gt; C ordering also held in the unseen test window (S 58.1% · +2.05% · PF 1.48 vs all-market 53.8% · +1.41%). In Korea only the S-tier lead is confirmed (full period 57.2% · +2.35% · PF 1.49; test window 58.8% · +2.98% · PF 1.62) — the A·B·C order remains statistically unstable, as stated on the Methodology page. This is the property that matters for a tier system: if S did not beat A over the full period, the grade letter would be decoration. The spread is meaningful but not enormous — roughly 3–6 percentage points of reach rate between S and the market average — which is what a robust, simple signal looks like over thousands of trades.</p>

<h2>What was tested and thrown out</h2>
<p>The most useful part of any backtest is what it rejects. Three add-ons were tried and left out of production:</p>
<ol>
<li><b>A 90:10 weighting (more relative strength, momentum and valuation).</b> In the US training window it inverted the S &gt; A ordering. The 95:5 split was the highest auxiliary weight that preserved the order, so it became the rule.</li>
<li><b>An index 200-day MA filter.</b> The idea: only take entries when the broad index is above its own 200-day average. On paper it feels like risk control. In the test windows it cut average returns — Korea from 2.49% to 1.99%, US from 1.41% to 1.07% — because many of the best recovery entries happen while the index is still repairing. Rejected.</li>
<li><b>A Korean foreign/institutional flow bonus.</b> Adding net buying by foreign and institutional investors as an extra feature was not statistically significant (p ≈ 0.36–0.39). A feature that could be noise is not worth the overfitting risk. Rejected.</li>
</ol>

<h2>Why simple beats overfitting</h2>
<p>Every extra parameter is a chance to fit history rather than signal. Each new threshold, filter or bonus weight gives the model one more degree of freedom to explain the training window, and the training window always has noise in it. A model with too many degrees of freedom will look excellent on training data and average on the test data — the definition of overfitting. Three habits kept this model on the simple side:</p>
<ul>
<li><b>Freeze early, test once.</b> Means, standard deviations and percentile cut-offs are locked on the training window. Nothing is tuned after the test window is opened.</li>
<li><b>Prefer fewer, orthogonal features.</b> Three trend features measure different faces of the same idea; three flow features measure volume, turnover and a volume spike. Adding correlated features raises precision only marginally and degrades stability.</li>
<li><b>Demand a visible decision when adding something.</b> An add-on stays only if it improves the test windows without breaking the tier ordering. If it merely fits training, it is dropped — even when it feels like a good idea.</li>
</ul>

<h2>Lessons for reading any quant score</h2>
<ul>
<li><b>A shrinking edge out of sample is normal.</b> Be suspicious of models whose test results are wildly better than training.</li>
<li><b>Ask how many parameters were chosen after seeing the test data.</b> The answer should be zero.</li>
<li><b>Check the ordering, not just the average.</b> A model whose top tier does not beat its second tier has lost its reason to exist.</li>
<li><b>Remember what is not modelled.</b> Fees, taxes and slippage are real; the study excludes them, so an edge of a couple of percent per trade can shrink significantly in live execution.</li>
</ul>

<div class="callout warn"><b>Past performance.</b> All figures are historical backtests, not forecasts. Live, forward-tracking outcomes are published on the <a href="../../track-record/">Track Record</a> page so you can compare the two.</div>

<p>Read next: <a href="../avoiding-overfitting-in-stock-scoring/">out-of-sample testing explained</a> for the mechanics behind these choices, or <a href="../reading-forward-track-record/">how to read a forward-tested track record</a> without hindsight bias.</p>
""",
        "body_ko": """
<p>스톡티어 글로벌의 규칙은 "말이 되기 때문에" 고른 것이 아닙니다. 6개 피처, 95:5 가중, 백분위 컷오프, +10%/−10%/60일 규칙, 그리고 빼 둔 여러 아이디어까지 — 모든 주요 설계 결정은 미국 10년(2017~2026년)과 한국 5년(2022~2026년) 일봉 데이터의 검증 연구에서 나왔습니다. 연구는 각 시장을 학습 구간과 손대지 않은 검증 구간으로 나눕니다. 이 글은 그 결과와 교훈을 정리합니다.</p>

<h2>연구 설계</h2>
<ul>
<li><b>진입</b> — 상장 120거래일 이상인 일반 주식의 종가가 5일·20일 ATR 연동 지지 참고대 안에 들어오는 경우.</li>
<li><b>정산</b> — 연구 기준 상단 +10%, 연구 기준 하단 −10%, 관찰 시작 후 60번째 거래일 종가 중 먼저 도달하는 것.</li>
<li><b>구간</b> — 한국은 학습 2022~2024년·검증 2025~2026년, 미국은 학습 2017~2023년·검증 2024~2026년. 피처 평균·표준편차와 등급 컷오프는 학습 구간에서 고정했고 검증 구간에서 다시 계산하지 않았습니다.</li>
<li><b>지표</b> — 상단 도달률 = WIN ÷ (WIN+LOSS), 평균 수익률 = WIN·LOSS·EXPIRED 평균, 손익비(PF) = 총이익 ÷ 총손실.</li>
</ul>

<h2>핵심 수치</h2>
<div class="table-wrap"><table>
<thead><tr><th>구간</th><th class="num">관찰 n</th><th class="num">상단 도달률</th><th class="num">평균 수익률</th><th class="num">PF</th></tr></thead>
<tbody>
<tr><td><b>한국 — 전체(2022~2026, 5년)</b></td><td class="num">4,186</td><td class="num">54.4%</td><td class="num">+1.56%</td><td class="num">1.30</td></tr>
<tr><td>한국 — 학습(2022~2024)</td><td class="num">2,248</td><td class="num">52.0%</td><td class="num">+0.78%</td><td class="num">1.15</td></tr>
<tr><td>한국 — 검증(2025~2026, 아웃오브샘플)</td><td class="num">1,938</td><td class="num">56.8%</td><td class="num">+2.49%</td><td class="num">1.48</td></tr>
<tr><td><b>미국 — 전체(2017~2026, 10년)</b></td><td class="num">12,791</td><td class="num">54.5%</td><td class="num">+1.47%</td><td class="num">1.29</td></tr>
<tr><td>미국 — 학습(2017~2023)</td><td class="num">7,860</td><td class="num">55.0%</td><td class="num">+1.51%</td><td class="num">1.31</td></tr>
<tr><td>미국 — 검증(2024~2026, 아웃오브샘플)</td><td class="num">4,931</td><td class="num">53.8%</td><td class="num">+1.41%</td><td class="num">1.26</td></tr>
</tbody></table></div>
<p class="table-note">과거 일봉 백테스트. 수수료·세금·슬리피지는 반영하지 않았습니다. 과거 성과는 미래 수익을 보장하지 않습니다.</p>

<p>두 가지가 눈에 띕니다. 첫째, 미국 검증 결과는 학습과 비슷합니다(상단 도달률 53.8% 대 55.0%, 평균 +1.41% 대 +1.51%, PF 1.26 대 1.31). 정직한 아웃오브샘플 검증이라면 당연한 소폭 감소입니다. 한국은 검증 구간이 학습보다 오히려 좋았습니다(56.8% 대 52.0%, +2.49% 대 +0.78%). 이는 기대보다 좋은 결과이므로 조심해서 읽어야 합니다. 좋은 검증 기간이 한 번 왔다고 규칙이 "증명됐다"는 뜻은 아닙니다.</p>

<h2>등급 서열은 아웃오브샘플에서도 유지되는가</h2>
<div class="table-wrap"><table>
<thead><tr><th>S등급(95:5 통합)</th><th class="num">관찰</th><th class="num">상단 도달률</th><th class="num">평균</th><th class="num">PF</th><th>검증 구간</th></tr></thead>
<tbody>
<tr><td>한국 — 전체</td><td class="num">1,032</td><td class="num">57.2%</td><td class="num">+2.35%</td><td class="num">1.49</td><td>58.8% · +2.98% · PF 1.62</td></tr>
<tr><td>미국 — 전체</td><td class="num">1,860</td><td class="num">60.5%</td><td class="num">+2.30%</td><td class="num">1.63</td><td>58.1% · +2.05% · PF 1.48</td></tr>
</tbody></table></div>
<p>S등급은 두 시장 모두 전체 기간 기준 가장 앞선 등급이었습니다(미국 도달률 60.5%·평균 +2.30% 대 전체 평균 54.5%·+1.47%, 한국 57.2%·+2.35% 대 54.4%·+1.56%). 미국은 검증 구간에서도 S&gt;A&gt;B&gt;C 순서가 유지됐습니다(검증 구간 S 58.1%·+2.05%·PF 1.48, 전체 평균 53.8%·+1.41%). 한국은 S등급 우위만 확인됐습니다(전체 57.2%·+2.35%·PF 1.49, 검증 구간 58.8%·+2.98%·PF 1.62). A·B·C 순서는 통계적으로 불안정하며, 산출 방법론 페이지에 그대로 적혀 있습니다. 등급제에서 중요한 성질입니다. 전체 기간에 S가 A를 앞서지 못하면 등급 문자는 장식이 됩니다. 차이는 의미 있지만 거대하지는 않습니다. S와 시장 평균의 상단 도달률 차이가 대략 3~5%포인트 수준이며, 수천 건을 거친 견고하고 단순한 신호의 전형적인 모습입니다.</p>

<h2>테스트하고 버린 것</h2>
<ol>
<li><b>90:10 가중(상대강도·모멘텀·가치 확대)</b> — 미국 학습 구간에서 S&gt;A 순서가 뒤집혔습니다. 95:5가 순서를 유지하는 최대 보조 가중치여서 규칙이 됐습니다.</li>
<li><b>지수 200일선 필터</b> — 광범위 지수가 200일선 위일 때만 진입한다는 아이디어는 위험 관리처럼 들리지만, 검증 구간에서 평균 수익률을 깎았습니다(한국 2.49%→1.99%, 미국 1.41%→1.07%). 좋은 회복 진입이 지수가 회복 중일 때 많이 나오기 때문입니다.</li>
<li><b>한국 외국인·기관 수급 보너스</b> — 통계적으로 유의하지 않았습니다(p≈0.36~0.39). 잡음일 수 있는 피처는 과최적화 위험을 감수할 값이 없습니다.</li>
</ol>

<h2>단순함이 과최적화를 이기는 이유</h2>
<p>추가 파라미터는 하나하나가 신호가 아니라 역사를 외우게 될 기회입니다. 임계값·필터·보너스 가중치를 하나 더할 때마다 모델은 학습 구간의 잡음을 설명할 자유도를 하나씩 얻고, 학습 데이터에서는 훌륭하지만 검증 데이터에서는 평범해집니다. 이것이 과최적화의 정의입니다. 단순함을 지킨 세 습관은 다음과 같습니다. 학습 구간에서 조기 고정하고 한 번만 검증하기, 서로 겹치지 않는 적은 피처 선호하기, 무언가를 더할 때는 검증 구간 개선과 등급 서열 유지라는 가시적 조건을 요구하기.</p>

<h2>어떤 정량 점수를 읽을 때의 교훈</h2>
<ul>
<li>아웃오브샘플에서 성과가 줄어드는 것은 정상입니다. 검증이 학습보다 훨씬 좋으면 의심하세요.</li>
<li>검증 데이터를 본 뒤 파라미터를 몇 개나 손댔는지 물어보세요. 답은 0이어야 합니다.</li>
<li>평균만이 아니라 등급 순서를 확인하세요.</li>
<li>모델링하지 않은 것(수수료·세금·슬리피지)을 기억하세요. 거래당 몇 %의 우위는 실제 체결에서 크게 줄어들 수 있습니다.</li>
</ul>

<div class="callout warn"><b>과거 성과.</b> 수치는 모두 과거 백테스트이며 예측이 아닙니다. 사후에 손대지 않은 라이브 추적 결과가 <a href="../../track-record/">검증 기록</a>에 매일 공개되므로 둘을 비교해 볼 수 있습니다.</div>

<p>다음으로 <a href="../avoiding-overfitting-in-stock-scoring/">아웃오브샘플 검증 해설</a>, 또는 <a href="../reading-forward-track-record/">검증 기록을 사후 편향 없이 읽는 법</a>을 읽어 보세요.</p>
""",
    },
    {
        "slug": "relative-strength-momentum-valuation",
        "category_en": "Score engine",
        "topic_en": "The 5% auxiliary layer — RS, momentum and valuation",
        "title_en": "The 5% Auxiliary Layer: Relative Strength, Momentum, and Valuation Guardrails",
        "title_ko": "5% 보조 레이어 — 상대강도·모멘텀·가치는 가드레일로 어떻게 작동하는가",
        "title_ja": "5% の補助レイヤー：相対強度・モメンタム・バリュエーションというガードレール",
        "title_zh": "5% 辅助层：相对强度、动量与估值护栏",
        "short_en": "The 5% Auxiliary Layer: RS, Momentum, and Valuation",
        "short_ko": "5% 보조 레이어 — 상대강도·모멘텀·가치",
        "desc_en": "How relative strength (index excess return), momentum (RSI 14) and valuation (sector-relative P/E and P/B) are scored 0–100, and why they weigh only 1.67% each.",
        "desc_ko": "상대강도(지수 대비 초과수익), 모멘텀(RSI 14), 가치(업종 상대 P/E·P/B)를 0~100으로 점수화하는 방식과 각각 1.67%만 반영하는 이유.",
        "desc_ja": "相対強度（指数比超過リターン）、モメンタム（RSI 14）、バリュエーション（業種相対 P/E・P/B）の 0–100 スコア化と、各 1.67% の重みの理由。",
        "desc_zh": "相对强度（相对指数超额收益）、动量（RSI 14）与估值（行业相对 P/E、P/B）如何换算为 0–100 分，以及为何各仅占 1.67%。",
        "card_en": "RS = 50 + excess return × 5, MOM = RSI(14), VAL = (2.2 − relative P/E·P/B) × 50 floored at 15 — with worked examples.",
        "card_ko": "RS = 50 + 초과수익 × 5, MOM = RSI(14), VAL = (2.2 − 상대 P/E·P/B) × 50, 하한 15 — 실제 예시 포함.",
        "read_min": 8,
        "date": "2026-12-28",
        "related": ["pe-pb-sector-comparison", "200-day-moving-average-and-volume", "how-to-read-quant-tiers"],
        "body_en": """
<p>Five percent does not sound like much, and in a 100-point score it is not: the auxiliary layer shifts a total score by at most five points. Yet it is the only part of the StockTier Global score that looks at the index, at short-term momentum or at valuation, and it acts as a set of guardrails around the trend-and-volume engine. This guide explains the three components, their formulas, and what they are — and are not — meant to catch.</p>

<h2>The three components</h2>
<div class="table-wrap"><table>
<thead><tr><th>Component</th><th>Formula (0–100)</th><th>What it measures</th><th class="num">Weight</th></tr></thead>
<tbody>
<tr><td><b>Relative strength (RS)</b></td><td>clamp(50 + average 10-day / 20-day excess return vs the market index in %p × 5, 0, 100)</td><td>Is the stock beating its benchmark over the last two weeks and month?</td><td class="num">1.67%</td></tr>
<tr><td><b>Momentum (MOM)</b></td><td>clamp(RSI(14), 0, 100)</td><td>Short-term buying pressure — neither exhausted nor oversold</td><td class="num">1.67%</td></tr>
<tr><td><b>Valuation (VAL)</b></td><td>clamp((2.2 − rel) × 50, 15, 95), rel = (P/E ÷ industry P/E + P/B ÷ industry P/B) ÷ 2</td><td>Is the stock cheap or expensive relative to its sector peers?</td><td class="num">1.66%</td></tr>
</tbody></table></div>
<p>The auxiliary score is the simple average of the three, and enters the final score as <code>0.95 × TrendFlow + 0.05 × Aux</code>.</p>

<h2>Relative strength: excess return against the benchmark</h2>
<p>RS starts from a neutral 50. If a stock's 10-day and 20-day returns, averaged and compared with the benchmark index (NASDAQ Composite for US stocks, KOSPI for Korean stocks, the corresponding local index elsewhere), come in 4 percentage points ahead, RS = 50 + 4 × 5 = 70. Lagging by 4 points gives 30. The scale is symmetric and clipped at 0 and 100, so a runaway short-term move cannot dominate.</p>
<p>Why weight it so lightly? Because a stock in a strong trend (high TrendFlow) usually already has positive RS — the two are correlated. RS does add something in one situation: when a stock's trend features are mixed but it is clearly outperforming its index, the gauge flags that leadership is emerging.</p>

<h2>Momentum: RSI(14) as a pressure gauge</h2>
<p>Momentum is simply the 14-day Relative Strength Index, already on a 0–100 scale. A reading of 50 is neutral; 70 shows strong recent buying pressure; 20 shows heavy selling. Because RSI is bounded, it fits the score without another transformation. Its role is gentler than it looks: a stock that has just surged can carry a high RSI, which adds a point or two at most, while a stock in an orderly uptrend typically sits in the 50–65 range. The trend engine, not RSI, decides the tier.</p>

<h2>Valuation: a guardrail, not a driver</h2>
<p>Valuation compares the stock's P/E and P/B with its sector peers. The relative multiple <code>rel</code> is the average of (P/E ÷ industry P/E) and (P/B ÷ industry P/B). A stock trading exactly in line with peers has rel = 1.0 and scores 60. The mapping is linear with slope −50:</p>
<div class="table-wrap"><table>
<thead><tr><th class="num">rel</th><th class="num">VAL score</th><th>Meaning</th></tr></thead>
<tbody>
<tr><td class="num">0.5</td><td class="num">85</td><td>Trading at half its peers' multiples — cheap</td></tr>
<tr><td class="num">1.0</td><td class="num">60</td><td>In line with peers</td></tr>
<tr><td class="num">1.5</td><td class="num">35</td><td>50% above peers — expensive</td></tr>
<tr><td class="num">≥ 1.9</td><td class="num">15 (floor)</td><td>Extreme premium — floored, never zero</td></tr>
</tbody></table></div>
<p>The floor at 15 matters. Earlier versions let valuation fall to zero for premium stocks, which meant a single metric — one that is often high precisely because the market expects faster growth — could erase a large chunk of the score. The floor keeps valuation as a soft pull rather than a veto. ETFs, loss-making companies and stocks without usable peer data receive a neutral 50.</p>

<h2>Worked examples from a December 2026 snapshot</h2>
<ul>
<li><b>NVIDIA (NVDA)</b> — P/E 15.23 versus a Technology sector average of 22.69 (0.67×), P/B 12.80 versus 11.03 (1.16×); rel = (0.671 + 1.161) ÷ 2 = 0.916 → VAL = (2.2 − 0.916) × 50 = <b>64.2</b>, labelled "Fair". RS 33.0, MOM 47.4. Combined with a weak trend block (6.6), the total score was C 20.2.</li>
<li><b>Microsoft (MSFT)</b> — rel = (1.073 + 0.668) ÷ 2 = 0.871 → VAL = <b>66.5</b>, "Fair". Its TrendFlow block was strong (trend bar 74.4), giving B 62.2.</li>
<li><b>Eli Lilly (LLY)</b> — P/E 43.81 versus Healthcare peers at 32.79, P/B 29.87 versus 6.81: rel = 2.86, far above the 1.9 floor, so VAL = <b>15.0</b>, "Overvalued". Yet its trend bar was 85.8, and the total still came out A 67.4. A five-point layer cannot sink a stock whose trend is that strong — which is the design working as intended.</li>
<li><b>Samsung Electronics (005930)</b> — rel = (1.170 + 0.908) ÷ 2 = 1.039 → VAL = <b>58.0</b>, "Fair" (Korean industry peer average: top 15 semiconductor names).</li>
</ul>

<h2>Why only 5%</h2>
<p>When the auxiliary weight was raised to 10% (a 90:10 split), the US training window showed the S &gt; A ordering inverting: the top tier stopped beating the second tier. The likely reason is that momentum and relative strength overlap with the trend features, while valuation is a slow, mean-reverting measure that cuts against strong trends. In a strong uptrend, the best stocks are often expensive; penalising that with a large valuation weight shrinks the very signal that produces the tier spread. Five percent keeps the guardrail without letting it steer.</p>

<h2>How to use the gauges on the card</h2>
<p>The card's reference gauge row shows RS, momentum, valuation and flow beside the score. Read them as context, not as reasons to override the tier:</p>
<ul>
<li><b>High valuation score (cheap) with weak trend</b> is a value trap candidate — cheap for a reason.</li>
<li><b>Low valuation score (expensive) with strong trend</b> is the normal profile of a leading stock, as with Eli Lilly above.</li>
<li><b>High RS with average trend</b> suggests leadership is starting; watch whether volume and the 200-day features follow.</li>
<li><b>RSI above 80</b> is a reminder of short-term overextension, not a sell signal.</li>
</ul>

<div class="callout warn"><b>Not advice.</b> Gauge scores are quantitative references from public market data and sector averages; they are not investment advice.</div>

<p>Next: <a href="../pe-pb-sector-comparison/">why P/E and P/B only make sense relative to sector peers</a>, or revisit <a href="../200-day-moving-average-and-volume/">the six features behind 95% of the score</a>.</p>
""",
        "body_ko": """
<p>5%는 많아 보이지 않고, 100점에서 실제로 그렇습니다. 보조 레이어는 최종 점수를 최대 5점 움직일 뿐입니다. 그런데도 이 부분은 스톡티어 점수에서 지수, 단기 모멘텀, 밸류에이션을 들여다보는 유일한 곳이며, 추세·거래량 엔진을 둘러싼 가드레일 역할을 합니다. 이 글은 세 요소의 공식과, 무엇을 잡아내기 위한 것이고 무엇이 아닌지 설명합니다.</p>

<h2>세 가지 구성 요소</h2>
<div class="table-wrap"><table>
<thead><tr><th>요소</th><th>공식 (0~100)</th><th>측정 대상</th><th class="num">가중치</th></tr></thead>
<tbody>
<tr><td><b>상대강도(RS)</b></td><td>clamp(50 + 10일·20일 지수 대비 초과수익 평균(%p) × 5, 0, 100)</td><td>최근 2주·1개월 벤치마크를 앞섰는지</td><td class="num">1.67%</td></tr>
<tr><td><b>모멘텀(MOM)</b></td><td>clamp(RSI(14), 0, 100)</td><td>단기 매수 압력 — 과열도 과매도도 아닌 상태</td><td class="num">1.67%</td></tr>
<tr><td><b>가치(VAL)</b></td><td>clamp((2.2 − rel) × 50, 15, 95), rel = (P/E ÷ 업종 P/E + P/B ÷ 업종 P/B) ÷ 2</td><td>업종 동종 기업 대비 싼지 비싼지</td><td class="num">1.66%</td></tr>
</tbody></table></div>
<p>보조 점수는 세 값의 단순 평균이며 <code>0.95 × TrendFlow + 0.05 × 보조</code>로 최종 점수에 들어갑니다.</p>

<h2>상대강도: 벤치마크 대비 초과수익</h2>
<p>RS는 중립 50에서 시작합니다. 10일·20일 수익률을 평균해 벤치마크(미국은 나스닥 종합, 한국은 KOSPI, 그 외 시장은 해당 현지 지수)와 비교했을 때 4%포인트 앞서면 RS = 50 + 4×5 = 70, 4%포인트 뒤지면 30입니다. 대칭이며 0·100에서 잘리므로 단기 급등이 지배하지 못합니다. 왜 이렇게 가볍게 둘까요? 강한 추세의 종목은 RS도 대개 높아 두 지표가 서로 겹치기 때문입니다. RS가 의미를 갖는 경우는 하나입니다. 추세 피처는 엇갈리는데 지수 대비로는 분명히 앞서는 종목에서 주도력이 막 나타나고 있음을 알려 줍니다.</p>

<h2>모멘텀: 압력계로서의 RSI(14)</h2>
<p>모멘텀은 14일 상대강도지수(RSI) 그대로이며 이미 0~100 척도입니다. 50은 중립, 70은 강한 매수 압력, 20은 무거운 매도 압력입니다. RSI는 유계이므로 변환 없이 점수에 들어갑니다. 역할은 보이는 것보다 완만합니다. 막 급등한 종목은 RSI가 높아 최대 1~2점을 더할 뿐이고, 질서 있는 상승 추세의 종목은 보통 50~65에 머뭅니다. 등급을 정하는 것은 RSI가 아니라 추세 엔진입니다.</p>

<h2>가치: 주도가 아니라 가드레일</h2>
<p>가치는 P/E와 P/B를 업종 동종 기업과 비교합니다. 상대 배수 <code>rel</code>은 (P/E ÷ 업종 P/E)와 (P/B ÷ 업종 P/B)의 평균입니다. 동종 기업과 정확히 같은 배수면 rel = 1.0이고 60점입니다. 기울기 −50의 선형 매핑입니다.</p>
<div class="table-wrap"><table>
<thead><tr><th class="num">rel</th><th class="num">VAL 점수</th><th>의미</th></tr></thead>
<tbody>
<tr><td class="num">0.5</td><td class="num">85</td><td>동종 배수의 절반 — 저렴</td></tr>
<tr><td class="num">1.0</td><td class="num">60</td><td>동종과 비슷</td></tr>
<tr><td class="num">1.5</td><td class="num">35</td><td>동종보다 50% 비쌈</td></tr>
<tr><td class="num">≥ 1.9</td><td class="num">15 (하한)</td><td>극단적 프리미엄 — 0이 되지 않음</td></tr>
</tbody></table></div>
<p>하한 15는 중요합니다. 초기 버전에서는 프리미엄 종목의 가치 점수가 0까지 내려갔습니다. 시장이 성장을 더 빠르게 기대하기 때문에 오히려 높은 지표 하나로 점수가 크게 깎일 수 있었던 것입니다. 하한은 가치를 거부권이 아닌 부드러운 견인으로 만듭니다. ETF, 적자 기업, 비교할 동종 데이터가 없는 종목은 중립 50입니다.</p>

<h2>2026년 12월 말 스냅샷 종가 기준 실제 예시</h2>
<ul>
<li><b>엔비디아(NVDA)</b> — P/E 15.23 대 기술 섹터 평균 22.69(0.67배), P/B 12.80 대 11.03(1.16배) → rel 0.916 → VAL <b>64.2</b>("보통"). RS 33.0, MOM 47.4. 약한 추세 블록(6.6)과 함께 최종 C 20.2.</li>
<li><b>마이크로소프트(MSFT)</b> — rel 0.871 → VAL <b>66.5</b>. 추세 바 74.4의 강한 TrendFlow와 함께 B 62.2.</li>
<li><b>일라이 릴리(LLY)</b> — P/E 43.81 대 헬스케어 평균 32.79, P/B 29.87 대 6.81 → rel 2.86, 하한을 넘어 VAL <b>15.0</b>("고평가"). 그러나 추세 바가 85.8이어서 최종점수는 A 67.4였습니다. 5% 레이어가 그렇게 강한 추세를 가라앉히지 못하며, 이는 의도대로 작동하는 것입니다.</li>
<li><b>삼성전자(005930)</b> — rel 1.039 → VAL <b>58.0</b>("보통", 한국 반도체 업종 시총 상위 15종목 평균 기준).</li>
</ul>

<h2>왜 5%인가</h2>
<p>보조 가중치를 10%(90:10)로 올리자 미국 학습 구간에서 S&gt;A 순서가 뒤집혔습니다. 최상위 등급이 다음 등급을 앞서지 못하게 된 것입니다. 이유로 추정되는 것은 모멘텀·상대강도가 추세 피처와 겹치고, 가치는 강한 추세에 반하는 느린 평균회귀 지표라는 점입니다. 강한 상승 추세의 최고 종목은 대개 비쌉니다. 가치 가중치를 크게 두면 그 비싼 값 때문에 등급 간 차이를 만드는 신호 자체가 줄어듭니다. 5%는 가드레일을 유지하되 방향을 몰지 않습니다.</p>

<h2>카드의 게이지 읽기</h2>
<ul>
<li><b>가치 점수 높음(저렴) + 추세 약함</b> — 가치 함정 후보. 싼 데는 이유가 있습니다.</li>
<li><b>가치 점수 낮음(비쌈) + 추세 강함</b> — 위 일라이 릴리처럼 주도주의 정상적인 모습입니다.</li>
<li><b>RS 높음 + 추세 평균</b> — 주도력이 시작되는 신호일 수 있습니다. 거래량과 200일선 피처가 따라오는지 보세요.</li>
<li><b>RSI 80 이상</b> — 단기 과열 알림일 뿐 매도 신호가 아닙니다.</li>
</ul>

<div class="callout warn"><b>투자 자문이 아닙니다.</b> 게이지 점수는 공개 시세와 업종 평균으로 계산한 정량 참고치입니다.</div>

<p>다음으로 <a href="../pe-pb-sector-comparison/">P/E·P/B는 왜 업종 동종 기업과 비교해야만 의미가 있는가</a>를 읽거나, <a href="../200-day-moving-average-and-volume/">점수의 95%를 만드는 6개 피처</a>로 돌아가세요.</p>
""",
    },
]
