# -*- coding: utf-8 -*-
"""StockTier Global — 심층 가이드 콘텐츠 2/2 (가이드 6~10)."""

GUIDES_B = [
    {
        "slug": "reading-forward-track-record",
        "category_en": "Evidence",
        "topic_en": "Reading the Support-Zone Study track record",
        "title_en": "How to Read a Forward-Tested Track Record Without Hindsight Bias",
        "title_ko": "검증 기록을 사후 편향 없이 읽는 법 — 포워드 테스트 기록 해석하기",
        "title_ja": "先読みバイアスなしでフォワードテスト実績を読む方法",
        "title_zh": "如何不带后见之明偏见地解读前瞻测试成绩单",
        "short_en": "How to Read a Forward-Tested Track Record",
        "short_ko": "검증 기록을 사후 편향 없이 읽는 법",
        "desc_en": "The Support-Zone Study records every close inside the support zone across 10 markets and settles it under fixed rules. How to read the live Track Record: what counts as a case, WIN/LOSS/EXPIRED, and why the first weeks mean little.",
        "desc_ko": "지지 참고대 연구는 10개국에서 지지대 안에 들어온 모든 종가를 고정 규칙으로 기록·정산합니다. 공개 검증 기록 읽는 법 — 관찰 건, WIN/LOSS/EXPIRED, 그리고 초기 몇 주가 왜 의미가 작은지.",
        "desc_ja": "サポート帯研究は10市場でサポート帯に入ったすべての終値を固定ルールで記録・決済します。公開実績ページの読み方：案件の数え方、WIN/LOSS/EXPIRED、初期数週間の限界。",
        "desc_zh": "支撑区研究以固定规则记录并结算 10 个市场中所有收于支撑区内的案例。如何解读公开成绩单：案例定义、WIN/LOSS/EXPIRED，以及为何最初几周意义有限。",
        "card_en": "What the live Support-Zone Study counts, how WIN/LOSS/EXPIRED settle at the close, and the traps of reading a young record.",
        "card_ko": "지지 참고대 연구가 무엇을 세는지, WIN/LOSS/EXPIRED 종가 정산, 초기 검증 기록을 읽을 때의 함정.",
        "read_min": 8,
        "date": "2026-12-28",
        "related": ["ten-year-backtest-lessons", "avoiding-overfitting-in-stock-scoring", "atr-support-band-explained"],
        "body_en": """
<p>A backtest is a story about the past, told by someone looking at the past. A forward-tested track record is different: the rules are written down first, the observations are recorded as they happen, and the results are published whether they look good or not. StockTier Global's public <a href="../../track-record/">Track Record</a> page is the second kind — a live, daily settlement of every stock whose close lands inside its support zone across all 10 markets. This guide explains what the page counts, how each case settles, and how to read a young record honestly.</p>

<h2>What the Support-Zone Study is</h2>
<ul>
<li><b>Universe</b> — all 643 stocks across 10 markets (the main board lists stocks only; ETFs are graded on the separate StockTier ETF board), excluding stocks listed for fewer than 120 sessions. Grades S, A, B and C are all included; the study records the tier but does not filter on it.</li>
<li><b>Rule</b> — when a stock's close falls inside its ATR-linked support zone (<code>support_min ≤ close ≤ support_max</code>), a case is opened with the entry price equal to that close.</li>
<li><b>Settlement</b> — close ≥ entry × 1.10 → WIN; close ≤ entry × 0.90 → LOSS; 60 days after entry without either → EXPIRED at the close. All at the close, and the entry day's own data never settles a case.</li>
<li><b>Dedupe</b> — no second case for the same market and ticker while one is open, or on the day a case closed.</li>
<li><b>Clock</b> — each market's cases advance on that market's own trading days (the page lists the latest completed session for every market).</li>
</ul>

<h2>Why this is a study, not a signal list</h2>
<p>The page deliberately calls each row a "case" or "study entry", not a trading signal. It is a reference observation published so that anyone can check whether the historical validation holds up in real time. It does not tell you to buy anything, and the tier letter on a case is descriptive — a C-tier name that closes in its support zone is recorded exactly like an S-tier one, because filtering on grade after the fact would be a form of hindsight editing.</p>

<h2>How to read the current record</h2>
<p>The study was restarted on 2026-12-28 when the support zones moved to the ATR-linked construction now on every card. On that day it opened 128 cases — S 4, A 13, B 33, C 78 — and all of them are OPEN. The page also shows how many cases have closed (WIN / LOSS / EXPIRED), the closed reach rate, average closed return, and the average mark-to-market return of OPEN cases to the latest close.</p>
<div class="table-wrap"><table>
<thead><tr><th>Metric</th><th>Formula</th><th>How to read it</th></tr></thead>
<tbody>
<tr><td><b>Reach rate</b></td><td>WIN ÷ (WIN + LOSS) × 100</td><td>Share of resolved cases that reached +10% before −10%. EXPIRED is excluded.</td></tr>
<tr><td><b>Average closed return</b></td><td>Mean realized return of WIN, LOSS and EXPIRED</td><td>Includes time-expired cases settled at whatever the close was.</td></tr>
<tr><td><b>Open evaluation return</b></td><td>Mean current return of OPEN cases</td><td>A snapshot, not a result — it moves every day.</td></tr>
<tr><td><b>Profit factor</b></td><td>Gross gains ÷ gross losses</td><td>Above 1.0 means total gains exceed total losses.</td></tr>
</tbody></table></div>

<h2>Five traps when reading a young track record</h2>
<ol>
<li><b>Small samples look dramatic.</b> With a few dozen closed cases, reach rate can swing wildly. The historical study needed thousands of cases (12,791 in the US, 4,186 in Korea) before its averages settled. Treat the first weeks as a progress report, not evidence.</li>
<li><b>Open returns are not results.</b> A page full of OPEN cases showing +3% average is mark-to-market noise. Only WIN, LOSS and EXPIRED are settled.</li>
<li><b>Selection bias is easy to introduce.</b> If a publisher dropped losing tickers, or started the record after a good month, the record would flatter. The safeguard is the fixed start date and the rule that every qualifying close is recorded — including C-tier cases.</li>
<li><b>Survivorship and changing universes.</b> If the universe changes over time (new listings, removed names), the record should say so. Here the universe is the published 643-stock board and every market's date is shown.</li>
<li><b>Confusing a reach rate with an edge.</b> A 55–60% reach rate with a fixed 1.00 reward/risk is only profitable if losses stay capped; gaps below the study lower bound can make realized losses larger than −10%. The study settles at the close, so a gap through the study lower bound is recorded at the gap price. That is realistic, and it means live results can be worse than a clean backtest assumption.</li>
</ol>

<h2>What would count as confirmation</h2>
<p>A fair benchmark for the live record is the historical out-of-sample study: around 54–57% reach rate and roughly +1.4% to +2.5% average per resolved case across all tiers, with S-tier cases higher (59–60% reach rate, +2.2% to +3.1%). If after several hundred closed cases the live numbers sit in that neighbourhood, the model is behaving as validated. If they sit far below for a sustained period, the honest conclusion is that the edge is smaller than the backtest suggested — not that the rules should be rewritten mid-stream.</p>

<h2>Why publish the record at all</h2>
<p>Most quantitative scorecard sites publish backtests and stop there. A forward record makes the model falsifiable: you can see when it fails. It also keeps the publisher honest, because the same rules, the same tiers and the same settlement prices apply to every case. The price is slower feedback — cases take up to 60 days to settle, so the record fills in gradually.</p>

<div class="callout warn"><b>Study record, not investment advice.</b> Each case is a reference observation from a quantitative study. Past results, whether backtested or forward-tracked, do not guarantee future outcomes.</div>

<p>Read next: <a href="../ten-year-backtest-lessons/">what 10 years of US and 5 years of Korean backtesting taught us</a>, or <a href="../atr-support-band-explained/">how the ATR-linked support band defines each entry</a>.</p>
""",
        "body_ko": """
<p>백테스트는 과거를 들여다보며 쓴 과거 이야기입니다. 포워드 테스트 검증 기록은 다릅니다. 규칙을 먼저 적어 두고, 관찰은 일어나는 대로 기록하고, 결과는 좋든 나쁘든 공개합니다. 스톡티어 글로벌의 공개 <a href="../../track-record/">검증 기록</a>가 후자입니다. 10개국에서 지지 참고대 안에 종가가 들어온 모든 종목을 매일 정산해 공개하는 라이브 기록입니다. 이 글은 무엇을 세는지, 각 관찰이 어떻게 정산되는지, 그리고 젊은 검증 기록을 정직하게 읽는 법을 설명합니다.</p>

<h2>지지 참고대 연구(Support-Zone Study)란</h2>
<ul>
<li><b>대상</b> — 10개국 643개 주식(본 보드는 주식만 다루며 ETF 535개는 별도 ETF 티어보드에서 평가) 중 상장 120거래일 미만 종목을 제외한 일반 주식. S·A·B·C 등급 모두 포함하며 등급으로 거르지 않습니다.</li>
<li><b>규칙</b> — 종가가 ATR 연동 지지 참고대(support_min ≤ 종가 ≤ support_max) 안에 들어오면 그 종가를 기준가로 관찰이 시작됩니다.</li>
<li><b>정산</b> — 종가 ≥ 기준가×1.10 → WIN, 종가 ≤ 기준가×0.90 → LOSS, 60일 경과에도 해당 없으면 EXPIRED(종가 정산). 모두 종가 기준이며 관찰 당일 데이터로는 정산하지 않습니다.</li>
<li><b>중복 방지</b> — 같은 시장·티커에 진행 중 관찰이 있거나 청산된 당일에는 재진입하지 않습니다.</li>
<li><b>시계</b> — 각 시장의 관찰은 그 시장의 거래일 기준으로 진행되며, 페이지에 시장별 최근 기준일이 표시됩니다.</li>
</ul>

<h2>왜 신호 목록이 아니라 연구인가</h2>
<p>페이지는 각 행을 "관찰 건" 또는 "연구 관찰"이라 부릅니다. 매매 신호가 아닙니다. 과거 검증이 실시간으로도 유지되는지 누구나 확인할 수 있도록 공개하는 참고 기록입니다. 무엇을 사라고 말하지 않으며, 관찰 건의 등급 문자는 설명용입니다. 지지대 안에 종가가 들어온 C등급 종목도 S등급과 똑같이 기록됩니다. 나중에 등급으로 거르면 사후 편집이 되기 때문입니다.</p>

<h2>현재 검증 기록 읽기</h2>
<p>연구는 지지대가 지금의 ATR 연동 방식으로 바뀐 2026-12-28에 다시 시작됐습니다. 그날 128건(S 4·A 13·B 33·C 78)이 열렸고 모두 OPEN입니다. 페이지에는 청산 건수(WIN/LOSS/EXPIRED), 청산 상단 도달률, 청산 평균 수익률, 진행 중 관찰의 최근 종가 기준 평가 수익률이 표시됩니다.</p>
<div class="table-wrap"><table>
<thead><tr><th>지표</th><th>공식</th><th>읽는 법</th></tr></thead>
<tbody>
<tr><td><b>상단 도달률</b></td><td>WIN ÷ (WIN+LOSS) × 100</td><td>−10%보다 +10%에 먼저 도달한 비율. EXPIRED 제외.</td></tr>
<tr><td><b>청산 평균 수익률</b></td><td>WIN·LOSS·EXPIRED 실현 수익률 평균</td><td>만료 정산도 포함합니다.</td></tr>
<tr><td><b>진행 중 평가 수익률</b></td><td>OPEN 관찰 현재 수익률 평균</td><td>결과가 아닌 스냅샷이며 매일 변합니다.</td></tr>
<tr><td><b>손익비(PF)</b></td><td>총이익 ÷ 총손실</td><td>1.0 초과면 총이익이 총손실보다 큼.</td></tr>
</tbody></table></div>

<h2>젊은 검증 기록을 읽을 때의 다섯 함정</h2>
<ol>
<li><b>작은 표본은 극적으로 보입니다.</b> 청산이 수십 건이면 상단 도달률은 크게 출렁입니다. 과거 연구도 수천 건(미국 12,791·한국 4,186)을 쌓고 나서야 평균이 안정됐습니다. 첫 몇 주는 진행 보고서이지 증거가 아닙니다.</li>
<li><b>평가 수익률은 결과가 아닙니다.</b> OPEN 건의 +3% 평균은 평가손익일 뿐입니다. WIN·LOSS·EXPIRED만 정산된 결과입니다.</li>
<li><b>선택 편향은 쉽게 생깁니다.</b> 손실 종목을 빼거나 좋은 달 이후에 기록을 시작하면 검증 기록이 좋아 보입니다. 시작일 고정과 모든 조건 충족 종가( C등급 포함) 기록이 안전장치입니다.</li>
<li><b>생존 편향·유니버스 변경.</b> 유니버스가 바뀌면 기록에 명시해야 합니다. 여기서는 공개된 643종목 보드이며 시장별 기준일이 표시됩니다.</li>
<li><b>상단 도달률과 우위를 혼동.</b> 손익비 1.00에서 상단 도달률 55~60%는 손실이 −10%로 제한될 때만 이익입니다. 연구 기준 하단 아래 갭이 나면 실현 손실은 −10%보다 커질 수 있습니다. 연구는 종가 정산이므로 하단을 갭으로 뚫으면 갭 가격으로 기록됩니다. 현실적이며, 라이브 결과가 매끈한 백테스트 가정보다 나빠질 수 있다는 뜻입니다.</li>
</ol>

<h2>무엇이 확인으로 볼 수 있는가</h2>
<p>라이브 기록의 공정한 벤치마크는 과거 아웃오브샘플 연구입니다. 전체 등급 상단 도달률 대략 54~57%, 관찰당 평균 +1.4~+2.5%, S등급은 더 높아(59~60%, +2.2~+3.1%). 청산이 수백 건 쌓인 뒤 라이브 수치가 그 근처라면 모델은 검증대로 작동하는 것입니다. 한동안 훨씬 낮다면 정직한 결론은 백테스트가 시사한 우위가 실제보다 작다는 것이지, 규칙을 중간에 고치는 것이 아닙니다.</p>

<h2>왜 기록을 공개하는가</h2>
<p>대부분의 정량 스코어 사이트는 백테스트를 내고 끝냅니다. 포워드 기록은 모델을 반증 가능하게 만듭니다. 언제 실패하는지 볼 수 있고, 같은 규칙·같은 등급·같은 정산 가격이 모든 관찰에 적용되므로 발행자도 정직해집니다. 대신 피드백이 느립니다. 관찰은 최대 60일이 걸려 정산되므로 기록은 천천히 채워집니다.</p>

<div class="callout warn"><b>연구 기록이며 투자 자문이 아닙니다.</b> 각 관찰은 정량 연구의 참고 기록입니다. 백테스트든 포워드든 과거 결과는 미래를 보장하지 않습니다.</div>

<p>다음으로 <a href="../ten-year-backtest-lessons/">미국 10년·한국 5년 백테스트의 교훈</a>, 또는 <a href="../atr-support-band-explained/">ATR 연동 지지 밴드가 진입 조건을 정의하는 방식</a>을 읽어 보세요.</p>
""",
    },
    {
        "slug": "us-vs-global-market-structure",
        "category_en": "Markets",
        "topic_en": "Comparing 10 global equity markets",
        "title_en": "Comparing 10 Global Equity Markets: US Tech vs. Asian Semiconductors & Financials",
        "title_ko": "10개 글로벌 주식시장 비교 — 미국 테크 vs 아시아 반도체·금융",
        "title_ja": "10の世界株式市場を比較：米国テック vs アジアの半導体・金融",
        "title_zh": "比较十大全球股市：美国科技 vs 亚洲半导体与金融",
        "short_en": "Comparing 10 Global Equity Markets",
        "short_ko": "10개 글로벌 주식시장 비교",
        "desc_en": "How the 643-stock StockTier universe is built across 10 markets — sector mix, benchmarks, currencies, and why Korea has its own z-statistics and grade floors while the other nine markets share the US ones.",
        "desc_ko": "10개국 643종목 유니버스의 구성 — 업종 비중, 벤치마크, 통화, 그리고 한국만 자체 z통계량·등급 컷을 쓰고 나머지 9개 시장이 미국 기준을 공유하는 이유.",
        "desc_ja": "10市場643銘柄のユニバース構成：業種構成、ベンチマーク、通貨、そして韓国のみ独自の z統計と評価境界を持ち、他の9市場が米国基準を共有する理由。",
        "desc_zh": "10 个市场 643 只标的的构成：行业分布、基准指数、货币，以及为何仅韩国有独立 z 统计与分级门槛而其余九市共享美国标准。",
        "card_en": "643 names, 10 markets, 10 benchmarks — the real sector mix from US Technology (55) to Taiwan semis and Indonesia coal.",
        "card_ko": "643종목, 10개 시장, 10개 벤치마크 — 미국 기술(55종목)부터 대만 반도체, 인도네시아 석탄까지 실제 업종 비중.",
        "read_min": 9,
        "date": "2026-12-28",
        "related": ["pe-pb-sector-comparison", "how-to-read-quant-tiers", "atr-support-band-explained"],
        "body_en": """
<p>StockTier Global applies one scoring rule set to 643 stocks in 10 markets: the United States, Korea, Japan, Hong Kong/China, Taiwan, India, Canada, Australia, Europe and Indonesia. One rule set does not mean the markets look alike. Their sector mixes, benchmark indices, currencies and volatility profiles are very different, and those differences explain much of what a reader sees on the tier board. This guide compares the markets and explains the two places where the rules are deliberately allowed to differ.</p>

<h2>The 643-stock universe by market</h2>
<div class="table-wrap"><table>
<thead><tr><th>Market</th><th class="num">Names</th><th>Benchmark index</th><th>Largest sector groups in the universe</th></tr></thead>
<tbody>
<tr><td><b>United States</b></td><td class="num">163</td><td>NASDAQ Composite (also NASDAQ-100, S&amp;P 500, PHLX Semiconductor for specific names)</td><td>Technology 55 (incl. 13 semiconductors), Financial Services 28</td></tr>
<tr><td><b>Korea</b></td><td class="num">89</td><td>KOSPI · KOSDAQ</td><td>Semiconductors &amp; equipment 6, Communications equipment 5, Electrical equipment 5, Auto parts 5, IT services 5</td></tr>
<tr><td><b>Japan</b></td><td class="num">57</td><td>Nikkei 225</td><td>Technology 12, Industrials 11, Financial Services 7</td></tr>
<tr><td><b>Hong Kong / China</b></td><td class="num">53</td><td>Hang Seng Index</td><td>Consumer Cyclical 15 (autos 5), Financial Services 10, Communication Services 7</td></tr>
<tr><td><b>Taiwan</b></td><td class="num">55</td><td>Taiwan Weighted Index</td><td>Technology 26 (10 semiconductors), Financial Services 14 (9 banks)</td></tr>
<tr><td><b>India</b></td><td class="num">54</td><td>Nifty 50</td><td>Financial Services 13 (7 banks), Consumer Cyclical 7, IT services 6</td></tr>
<tr><td><b>Canada</b></td><td class="num">40</td><td>S&amp;P/TSX Composite</td><td>Financial Services 10 (5 banks), Energy 9</td></tr>
<tr><td><b>Australia</b></td><td class="num">39</td><td>S&amp;P/ASX 200</td><td>Financial Services 10 (4 banks), Basic Materials 7 (6 metals &amp; mining), Healthcare 6</td></tr>
<tr><td><b>Europe</b></td><td class="num">55</td><td>STOXX Europe 600</td><td>Industrials 11, Financial Services 10, Healthcare 8 (6 drug makers), Aerospace &amp; Defense 5</td></tr>
<tr><td><b>Indonesia</b></td><td class="num">38</td><td>IDX Composite</td><td>Basic Materials 9 (4 thermal coal), Consumer Defensive 6, Regional Banks 6</td></tr>
</tbody></table></div>
<p class="table-note">Counts from the latest market snapshots in the live global data. The US count covers 163 common stocks only; its 29 ETFs were moved to the separate StockTier ETF board (535 ETFs across nine markets, 1,178 instruments across both boards).</p>

<h2>US: a technology-heavy benchmark market</h2>
<p>The US universe is the largest at 163 names, and Technology alone is 55 of them — more than a third — with semiconductors accounting for 13. The next cluster is financials with 28. The US board lists stocks only: its 29 ETFs (index, dividend, sector and leveraged funds) moved to the separate StockTier ETF board on 2026-12-29, where 535 ETFs from nine markets are graded inside their asset class. Because the benchmark is the NASDAQ Composite for most technology names, relative strength measures a stock against a benchmark that already contains the market's biggest technology companies. Beating it by 4 percentage points is a different achievement than beating the ASX 200 by 4 points.</p>

<h2>Asia: semiconductors, banks and cyclicals</h2>
<p>Taiwan is the most concentrated technology market in the set: 26 of 55 names are Technology and 10 are semiconductors, while 14 are financials — largely banks. Korea's board is built from industries rather than GICS sectors, and its largest groups are semiconductors and equipment (6), communications equipment (5), electrical equipment (5), auto parts (5) and IT services (5): an export-manufacturing economy from components to finished consumer electronics. Hong Kong/China leans to consumer cyclicals — five automakers — and financials; India to banks and IT services; Indonesia to basic materials including four thermal coal producers.</p>

<h2>Financials in Canada and Australia, industrials and healthcare in Europe</h2>
<p>Canada and Australia are financial-heavy markets (10 financial names each, five and four banks respectively) with a strong natural-resource second pillar: Energy 9 in Canada, basic materials and metals/mining 7 in Australia. Europe is the most diversified of the ten: Industrials 11, Financial Services 10, Healthcare 8 with six drug manufacturers, and five aerospace &amp; defense names. These mixes matter for scoring because the features behave differently: a bank's price can be above its 200-day average for months while volume stays thin, whereas a semiconductor stock can jump 6% in a day and hit the ATR band cap repeatedly.</p>

<h2>The two deliberate differences in the rules</h2>
<p>Everything else is shared, but the engine has two Korea-specific settings. First, <b>z-statistics</b>: Korean stocks use their own feature means and standard deviations (measured on 2022–2024), while the other nine markets use the US statistics (2017–2023). Second, <b>grade cut-offs</b>: Korea S ≥ 77.33, A ≥ 50.57, B ≥ 31.73; the other nine S ≥ 72.42, A ≥ 64.42, B ≥ 33.87. The reason is visible in the training data: Korean stocks spend less time above their 200-day average (mean 0.354 vs 0.569) and sit lower in their 250-day range (mean 35.3 vs 55.1), partly because the Korean market includes smaller, more volatile KOSDAQ names.</p>
<p><b>One more difference sits in the data shown, not in the score.</b> Korea (KR) is the only market where <b>foreign and institutional net buying over the last 5 sessions (investor flow)</b> is collected after the close and displayed in the flow reference area of each stock detail page. That data is a supplementary display only: it is <b>not included in the v8 TrendFlow 95:5 score or tier</b>. The other nine markets have limited daily investor-level flow data, so they use only the 5d/20d turnover trend feature and show no separate flow figure. In short: the scoring features and the 95:5 structure are common to all 10 markets, and Korea alone adds a post-close flow reference display.</p>

<h2>The distribution is not a quota</h2>
<p>Because the cut-offs are absolute score floors, the share of names above a floor moves with market conditions. On the latest snapshots (US 2026-12-28, Asia 2026-12-29), Korea had 18 S-tier names out of 89 (20.2%), the US 8 out of 163 (4.9%), Taiwan 4 out of 55, Europe 10 out of 55, Australia 6 out of 39 — and Indonesia had none. A market-wide pullback or a strong rally does not "fill" a tier. This is the correct behaviour of a percentile-frozen threshold, and it is why comparing the number of S-tier names between two markets tells you more about the market climate than about the scoring.</p>

<h2>The same rule set, seen through different volatility</h2>
<p>ATR-linked support band widths show the difference in a single number. A high-volatility semiconductor name regularly hits the 3.5% cap (NVIDIA at 6.1% ATR, SK hynix at 6.8%, Samsung Electronics at 5.1% on December 2026), while a large health-care or industrial name can land at the 2.0% floor (Eli Lilly at 2.4% ATR). The scoring formula is identical in Taipei, Toronto and Jakarta, but the price behaviour that feeds it is not — which is why reading a market's sector mix first is the fastest way to understand its tier board.</p>

<div class="callout warn"><b>Not advice.</b> Market descriptions are educational summaries of the StockTier Global universe and are not investment advice.</div>

<p>Read next: <a href="../pe-pb-sector-comparison/">why P/E and P/B only make sense relative to sector peers</a>, or <a href="../atr-support-band-explained/">how ATR-linked support bands adapt to volatility</a>.</p>
""",
        "body_ko": """
<p>스톡티어 글로벌은 미국, 한국, 일본, 홍콩/중국, 대만, 인도, 캐나다, 호주, 유럽, 인도네시아 10개 시장 643개 종목에 하나의 점수 규칙을 적용합니다. 규칙이 하나라고 해서 시장이 비슷한 것은 아닙니다. 업종 구성, 벤치마크 지수, 통화, 변동성 특성이 크게 다르고, 그 차이가 티어보드에서 보이는 것의 상당 부분을 설명합니다. 이 글은 시장들을 비교하고, 규칙이 의도적으로 달라지는 두 지점을 설명합니다.</p>

<h2>시장별 643종목 유니버스</h2>
<div class="table-wrap"><table>
<thead><tr><th>시장</th><th class="num">종목</th><th>벤치마크</th><th>유니버스 내 주요 업종</th></tr></thead>
<tbody>
<tr><td><b>미국</b></td><td class="num">163</td><td>NASDAQ 종합(일부는 NASDAQ-100·S&amp;P 500·PHLX 반도체)</td><td>기술 55(반도체 13), 금융 28</td></tr>
<tr><td><b>한국</b></td><td class="num">89</td><td>KOSPI · KOSDAQ</td><td>반도체·장비 6, 통신장비 5, 전기장비 5, 자동차부품 5, IT서비스 5</td></tr>
<tr><td><b>일본</b></td><td class="num">57</td><td>닛케이 225</td><td>기술 12, 산업재 11, 금융 7</td></tr>
<tr><td><b>홍콩/중국</b></td><td class="num">53</td><td>항셍</td><td>경기소비재 15(자동차 5), 금융 10, 커뮤니케이션 7</td></tr>
<tr><td><b>대만</b></td><td class="num">55</td><td>가권지수</td><td>기술 26(반도체 10), 금융 14(은행 9)</td></tr>
<tr><td><b>인도</b></td><td class="num">54</td><td>니프티 50</td><td>금융 13(은행 7), 경기소비재 7, IT서비스 6</td></tr>
<tr><td><b>캐나다</b></td><td class="num">40</td><td>S&amp;P/TSX 종합</td><td>금융 10(은행 5), 에너지 9</td></tr>
<tr><td><b>호주</b></td><td class="num">39</td><td>S&amp;P/ASX 200</td><td>금융 10(은행 4), 기초소재 7(광물·광업 6), 헬스케어 6</td></tr>
<tr><td><b>유럽</b></td><td class="num">55</td><td>STOXX Europe 600</td><td>산업재 11, 금융 10, 헬스케어 8(제약 6), 방산 5</td></tr>
<tr><td><b>인도네시아</b></td><td class="num">38</td><td>IDX 종합</td><td>기초소재 9(열탄 4), 필수소비재 6, 지방은행 6</td></tr>
</tbody></table></div>
<p class="table-note">최신 글로벌 데이터 스냅샷 기준. 미국 숫자는 일반 주식 163종목만 세며, 미국 ETF 29종목은 2026-12-29 별도 StockTier ETF 보드(9개국 535개 ETF)로 이관했습니다. 두 보드 합산 1,178종목입니다.</p>

<h2>미국: 기술 비중이 높은 대형주 시장</h2>
<p>미국 유니버스는 163종목으로 가장 크고, 기술만 55종목으로 3분의 1이 넘으며 반도체가 13종목입니다. 다음은 금융 28종목입니다. 미국 보드는 일반 주식만 다루며, 지수·배당·섹터·레버리지 ETF 29종목은 2026-12-29 별도 StockTier ETF 보드(9개국 535개 ETF를 자산군 내 상대평가)로 옮겼습니다. 대부분 기술주는 나스닥 종합을 벤치마크로 삼기 때문에, 상대강도는 이미 시장 최대 기술 기업들을 품은 지수와 비교하는 것입니다. 4%포인트 초과는 ASX 200 대비 4%포인트와 다른 의미입니다.</p>

<h2>아시아: 반도체, 은행, 경기소비재</h2>
<p>대만은 가장 기술 집중도가 높습니다(55종목 중 기술 26, 반도체 10, 금융 14). 한국 보드는 업종 기준이며 반도체·장비(6), 통신장비(5), 전기장비(5), 자동차부품(5), IT서비스(5)가 큰 축으로, 부품에서 완제품 소비자 가전까지 이어지는 수출 제조 경제를 보여 줍니다. 홍콩/중국은 경기소비재(자동차 5)와 금융, 인도는 은행과 IT서비스, 인도네시아는 열탄 4개를 포함한 기초소재 비중이 큽니다.</p>

<h2>캐나다·호주의 금융, 유럽의 산업재·헬스케어</h2>
<p>캐나다와 호주는 금융 비중이 높고(각각 10종목, 은행 5·4개) 천연자원이 두 번째 축입니다(캐나다 에너지 9, 호주 광물·광업 7). 유럽은 10개 시장 중 가장 다양합니다. 산업재 11, 금융 10, 헬스케어 8(제약 6), 방산 5. 이런 구성은 점수에 영향을 줍니다. 은행주는 거래량이 얇은 채로 몇 달씩 200일선 위에 머물 수 있고, 반도체주는 하루 6%씩 움직이며 ATR 밴드 상한에 자주 걸립니다.</p>

<h2>규칙이 의도적으로 다른 두 곳</h2>
<p>나머지는 모두 공유하지만, 한국에는 전용 설정이 둘 있습니다. 첫째 <b>z통계량</b> — 한국 주식은 자체 피처 평균·표준편차(2022~2024년)를, 나머지 9개 시장은 미국 통계량(2017~2023년)을 씁니다. 둘째 <b>등급 컷</b> — 한국 S≥77.33·A≥50.57·B≥31.73, 나머지 9개 시장 S≥72.42·A≥64.42·B≥33.87. 이유는 학습 데이터에 드러납니다. 한국 주식은 200일선 위에 있는 기간이 더 짧고(평균 0.354 대 0.569), 250일 범위 내 위치도 더 낮습니다(35.3 대 55.1). KOSDAQ 소형·변동성 종목이 포함된 영향입니다.</p>
<p><b>점수가 아니라 표시되는 데이터에서 다른 점이 하나 더 있습니다.</b> 한국(KR)은 장 마감 후 <b>최근 5거래일 외국인·기관 순매수(수급)</b>를 추가로 수집해 종목 상세의 수급 참고 영역에 표시하는 예외 시장입니다. 이 수급은 <b>보조 표시일 뿐 v8 TrendFlow 95:5 점수와 등급에는 포함되지 않습니다</b>. 나머지 9개 시장은 일별 투자자별 수급 데이터가 제한되어 5일/20일 거래대금 추세 지표만 쓰고 별도 수급 표시가 없습니다. 즉 “점수 피처와 95:5 구조는 10개 시장 공통, 한국만 장 마감 후 수급 참고 표시가 추가”입니다.</p>

<h2>등급은 할당량이 아닙니다</h2>
<p>컷이 절대 점수 하한이므로 하한을 넘는 종목 비중은 시장 상황에 따라 움직입니다. 최신 스냅샷(미국 2026-12-28·아시아 2026-12-29)에서 한국은 89종목 중 S 18개(20.2%), 미국은 163종목 중 8개(4.9%), 대만 4/55, 유럽 10/55, 호주 6/39였고 인도네시아는 없었습니다. 시장 전체가 조정이거나 강세라고 해서 등급이 "채워지지" 않습니다. 백분위 고정 임계값의 정상 작동이며, 두 시장의 S등급 개수를 비교하는 것은 점수보다 시장 분위기에 대해 더 많은 것을 알려 줍니다.</p>

<h2>같은 규칙, 다른 변동성</h2>
<p>ATR 연동 지지 밴드 폭이 그 차이를 한 숫자로 보여 줍니다. 변동성이 큰 반도체주는 3.5% 상한에 자주 걸리고(2026년 12월 엔비디아 ATR 6.1%, SK하이닉스 6.8%, 삼성전자 5.1%), 대형 헬스케어·산업재는 2.0% 하한에 닿을 수 있습니다(일라이 릴리 ATR 2.4%). 점수 공식은 타이베이·토론토·자카르타에서 같지만 그것에 들어가는 가격 행동은 다릅니다. 시장의 업종 구성을 먼저 보는 것이 티어보드를 이해하는 가장 빠른 길입니다.</p>

<div class="callout warn"><b>투자 자문이 아닙니다.</b> 시장 설명은 스톡티어 글로벌 유니버스에 대한 교육용 요약입니다.</div>

<p>다음으로 <a href="../pe-pb-sector-comparison/">P/E·P/B는 왜 업종 동종 기업과 비교해야만 의미가 있는가</a>, 또는 <a href="../atr-support-band-explained/">ATR 연동 지지 밴드</a>를 읽어 보세요.</p>
""",
    },
    {
        "slug": "pe-pb-sector-comparison",
        "category_en": "Valuation",
        "topic_en": "Sector-relative P/E and P/B",
        "title_en": "Why P/E and P/B Only Make Sense Relative to Sector Peers",
        "title_ko": "P/E와 P/B는 왜 업종 동종 기업과 비교할 때만 의미가 있는가",
        "title_ja": "P/E と P/B が業種の同業他社との比較でしか意味を持たない理由",
        "title_zh": "为何 P/E 与 P/B 只有相对行业同行比较才有意义",
        "short_en": "Why P/E and P/B Only Make Sense Relative to Sector Peers",
        "short_ko": "P/E·P/B와 업종 상대 비교",
        "desc_en": "How StockTier Global compares a stock's P/E and P/B with its sector or industry peer group, how that becomes a 0–100 valuation score floored at 15, and worked examples from NVIDIA, Lilly and Samsung.",
        "desc_ko": "스톡티어가 P/E·P/B를 업종 또는 산업 동종 기업과 비교하는 방식, 0~100 가치 점수(하한 15)로 바꾸는 식, 엔비디아·릴리·삼성전자 실제 예시.",
        "desc_ja": "StockTier が P/E・P/B を業種・産業の同業他社と比較する仕組み、0–100 のバリュエーションスコア（下限15）への変換、NVIDIA・リリー・サムスンの実例。",
        "desc_zh": "StockTier 如何将 P/E、P/B 与行业或产业同行比较，换算为 0–100 估值分（下限 15），以及英伟达、礼来、三星电子的实例。",
        "card_en": "rel = (P/E ÷ industry P/E + P/B ÷ industry P/B) ÷ 2 → VAL = (2.2 − rel) × 50, floored at 15. Real examples inside.",
        "card_ko": "rel = (P/E ÷ 업종 P/E + P/B ÷ 업종 P/B) ÷ 2 → VAL = (2.2 − rel) × 50, 하한 15. 실제 예시 포함.",
        "read_min": 9,
        "date": "2026-12-28",
        "related": ["relative-strength-momentum-valuation", "us-vs-global-market-structure", "how-to-read-quant-tiers"],
        "body_en": """
<p>A P/E of 15 sounds cheap and a P/E of 45 sounds expensive — until you learn that the first is a semiconductor company and the second is a pharmaceutical company whose sector average is 33. Valuation multiples are only meaningful inside a peer group, because margins, capital intensity, growth expectations and accounting conventions differ structurally between industries. StockTier Global therefore never compares a stock's P/E or P/B to the whole market. It compares both to the stock's own sector or industry peers, and turns the result into a 0–100 valuation gauge that carries 1.66% of the total score.</p>

<h2>The formula</h2>
<div class="formula">rel = (P/E ÷ industry P/E + P/B ÷ industry P/B) ÷ 2
VAL = clamp((2.2 − rel) × 50, 15, 95)</div>
<p>Each multiple is expressed relative to its peer average. If a stock trades at 0.67× the sector average P/E and 1.16× the sector average P/B, then rel = (0.67 + 1.16) ÷ 2 = 0.92. The score maps rel = 1.0 (in line with peers) to 60, rel = 0.5 to 85, rel = 1.5 to 35, and any rel ≥ 1.9 hits the floor of 15. It is clipped at 95 on the cheap side as well, so a deeply discounted stock cannot score 100.</p>
<div class="table-wrap"><table>
<thead><tr><th class="num">rel</th><th class="num">VAL</th><th>Label shown on the card</th></tr></thead>
<tbody>
<tr><td class="num">0.5</td><td class="num">85</td><td>Cheap — about half of peer multiples</td></tr>
<tr><td class="num">1.0</td><td class="num">60</td><td>Fair — in line with peers</td></tr>
<tr><td class="num">1.5</td><td class="num">35</td><td>Expensive — 50% premium to peers</td></tr>
<tr><td class="num">≥ 1.9</td><td class="num">15</td><td>Overvalued — floor; premium stocks never score 0</td></tr>
</tbody></table></div>

<h2>Which peer group is used</h2>
<p>The peer group depends on the market. For US stocks the comparison is against the <b>sector average</b> of the StockTier universe — for example, the Technology sector average across 55 stocks. For Korean stocks it is against the <b>industry average of the top 15 companies by market capitalisation</b> in that industry, such as Semiconductors &amp; Semiconductor Equipment. The card names the exact peer group used ("Technology sector average (55 stocks)", "Semiconductors &amp; Semiconductor Equipment industry average (top 15 by market cap)"), because a sector average of 55 companies is a different benchmark from an industry average of 15.</p>
<p>Why the difference? US market data give a clean sector classification across a broad set of names, while Korean listings are more concentrated in a few industries; matching Korean companies to their industry peers' top 15 by market cap produces a closer comparison group than a sector average dominated by unrelated businesses.</p>

<h2>Worked examples (December 2026 snapshot)</h2>
<div class="table-wrap"><table>
<thead><tr><th>Stock</th><th class="num">P/E vs peers</th><th class="num">P/B vs peers</th><th class="num">rel</th><th class="num">VAL</th><th>Label</th></tr></thead>
<tbody>
<tr><td><b>NVIDIA</b> (NVDA)</td><td class="num">15.23 vs 22.69 (0.67×)</td><td class="num">12.80 vs 11.03 (1.16×)</td><td class="num">0.916</td><td class="num">64.2</td><td>Fair</td></tr>
<tr><td><b>Microsoft</b> (MSFT)</td><td class="num">24.35 vs 22.69 (1.07×)</td><td class="num">7.37 vs 11.03 (0.67×)</td><td class="num">0.871</td><td class="num">66.5</td><td>Fair</td></tr>
<tr><td><b>Eli Lilly</b> (LLY)</td><td class="num">43.81 vs 32.79 (1.34×)</td><td class="num">29.87 vs 6.81 (4.39×)</td><td class="num">2.861</td><td class="num">15.0</td><td>Overvalued</td></tr>
<tr><td><b>Samsung Electronics</b> (005930)</td><td class="num">5.78 vs 4.94 (1.17×)</td><td class="num">1.98 vs 2.18 (0.91×)</td><td class="num">1.039</td><td class="num">58.0</td><td>Fair</td></tr>
<tr><td><b>SK hynix</b> (000660)</td><td class="num">4.49 vs 4.94 (0.91×)</td><td class="num">2.71 vs 2.18 (1.24×)</td><td class="num">1.076</td><td class="num">56.2</td><td>Fair</td></tr>
</tbody></table></div>
<p class="table-note">US peer groups: sector averages of the StockTier US universe. Korean peer groups: industry averages of the top 15 by market cap. Multiples are trailing figures from the market data feed.</p>
<p>Look at the Eli Lilly row. Its P/B is 4.4 times the healthcare peer average, so the blended rel reaches 2.86 and the valuation score lands at the 15-point floor. A naive whole-market comparison would be even harsher or, worse, misleading: a drug maker with a high return on equity naturally trades above book value, and comparing its P/B to a bank's would be meaningless. The sector-relative approach keeps that comparison within the group where book value means the same thing. Even so, the floor prevents a single expensive multiple from erasing the score — Lilly's trend bar was 85.8 and its total was still A 67.4.</p>

<h2>Why cross-sector comparison breaks down</h2>
<ul>
<li><b>P/B depends on what "book" contains.</b> Banks and insurers carry loans and securities at book, so P/B around 1 is normal. Software and pharmaceutical companies hold intangible assets — brands, patents, R&amp;D pipelines — that accounting writes off or never capitalises, so their P/B is structurally high (Microsoft 7.4×, Lilly 29.9×).</li>
<li><b>P/E reflects margins, capital intensity and growth.</b> Utilities and banks trade at low P/E because growth is low and capital is heavy; technology and healthcare trade higher because margins and expected growth are higher. A 12× P/E bank and a 12× software company are not equally cheap.</li>
<li><b>Cyclicality distorts trailing earnings.</b> A semiconductor maker at the top of its cycle can show a very low trailing P/E while earnings are about to fall; at the trough the P/E looks high or negative. Trailing multiples are a snapshot, not a forecast.</li>
<li><b>Accounting conventions vary by market.</b> Korean companies report under IFRS, US companies under US GAAP; treatment of research costs, leases and one-off items differs. Sector-relative comparison in the same market partly neutralises this.</li>
</ul>

<h2>Edge cases: loss-making companies, ETFs and missing data</h2>
<p>When earnings are negative the P/E is meaningless, and some names have no usable peer group. In those cases the valuation score is set to a neutral 50 — as it is for ETFs, whose valuation axis always stays neutral. A neutral value means the stock's total score is driven almost entirely by the 95% TrendFlow block, which is the intended behaviour: an ETF's job is to track a trend, and a loss-making growth company has no earnings multiple to judge.</p>

<h2>How much should valuation move a decision?</h2>
<p>Exactly 1.66% of the StockTier score — by design. The historical test showed that increasing the auxiliary valuation, relative-strength and momentum weight to 10% inverted the US S &gt; A ordering. Valuation is a guardrail: it nudges a stock's rank within its tier neighbourhood and shows up as a gauge on the card, but it does not decide the tier. If you want to use valuation as a primary filter, treat it as a separate screen alongside the tier, not as a reason to ignore the score.</p>

<div class="callout info"><b>Reading the gauge.</b> A low valuation score on a high-trend stock is normal for a market leader. A high valuation score on a low-trend stock is the classic value-trap profile. The gauge tells you which of the two you are looking at — not what to buy.</div>

<div class="callout warn"><b>Not advice.</b> Valuation scores are quantitative references calculated from public data and peer averages; they are not investment advice.</div>

<p>Next: <a href="../relative-strength-momentum-valuation/">the 5% auxiliary layer explained</a>, or <a href="../us-vs-global-market-structure/">comparing 10 global equity markets</a>.</p>
""",
        "body_ko": """
<p>P/E 15면 싸 보이고 45면 비싸 보입니다. 그런데 15가 반도체 기업이고 45가 업종 평균 33의 제약 기업이라면 얘기가 달라집니다. 밸류에이션 배수는 동종 기업 집단 안에서만 의미가 있습니다. 업종마다 마진, 자본 집약도, 성장 기대, 회계 관행이 구조적으로 다르기 때문입니다. 그래서 스톡티어 글로벌은 한 종목의 P/E·P/B를 시장 전체와 비교하지 않고, 그 종목이 속한 섹터 또는 산업의 동종 기업과 비교합니다. 결과는 전체 점수의 1.66%를 차지하는 0~100 가치 게이지로 바뀝니다.</p>

<h2>공식</h2>
<div class="formula">rel = (P/E ÷ 업종 P/E + P/B ÷ 업종 P/B) ÷ 2
VAL = clamp((2.2 − rel) × 50, 15, 95)</div>
<p>각 배수를 동종 평균 대비 배수로 나타냅니다. 어떤 종목이 업종 평균 P/E의 0.67배, 평균 P/B의 1.16배에 거래되면 rel = (0.67+1.16)÷2 = 0.92입니다. rel 1.0(동종과 같음)은 60점, 0.5는 85점, 1.5는 35점이며 1.9 이상은 하한 15점입니다. 저렴한 쪽도 95에서 잘리므로 깊게 할인된 종목이 100점을 받지는 못합니다.</p>
<div class="table-wrap"><table>
<thead><tr><th class="num">rel</th><th class="num">VAL</th><th>카드 표시</th></tr></thead>
<tbody>
<tr><td class="num">0.5</td><td class="num">85</td><td>저렴 — 동종 배수의 절반 수준</td></tr>
<tr><td class="num">1.0</td><td class="num">60</td><td>보통 — 동종과 비슷</td></tr>
<tr><td class="num">1.5</td><td class="num">35</td><td>비쌈 — 동종 대비 50% 프리미엄</td></tr>
<tr><td class="num">≥ 1.9</td><td class="num">15</td><td>고평가 — 하한. 프리미엄 종목도 0점은 없음</td></tr>
</tbody></table></div>

<h2>어떤 동종 집단을 쓰는가</h2>
<p>시장에 따라 다릅니다. 미국 주식은 스톡티어 유니버스의 <b>섹터 평균</b>(예: 기술 섹터 55종목 평균)과 비교합니다. 한국 주식은 해당 산업 <b>시가총액 상위 15종목의 산업 평균</b>(예: 반도체 및 반도체 장비)과 비교합니다. 카드에는 실제로 쓰인 동종 집단 이름이 적힙니다("기술 섹터(55종목) 평균", "반도체와반도체장비 업종 평균(시총 상위 15종목)"). 55종목 섹터 평균과 15종목 산업 평균은 다른 벤치마크이기 때문입니다.</p>
<p>왜 다를까요? 미국 시세 데이터는 넓은 종목군에 걸쳐 깔끔한 섹터 분류가 제공되고, 한국 상장사는 몇몇 산업에 집중돼 있습니다. 한국 기업은 업종 내 시총 상위 15종목과 맞추는 것이, 무관한 사업이 섞인 섹터 평균보다 더 가까운 비교 집단이 됩니다.</p>

<h2>실제 예시 (December 2026 종가)</h2>
<div class="table-wrap"><table>
<thead><tr><th>종목</th><th class="num">P/E vs 동종</th><th class="num">P/B vs 동종</th><th class="num">rel</th><th class="num">VAL</th><th>표시</th></tr></thead>
<tbody>
<tr><td><b>엔비디아</b> (NVDA)</td><td class="num">15.23 vs 22.69 (0.67×)</td><td class="num">12.80 vs 11.03 (1.16×)</td><td class="num">0.916</td><td class="num">64.2</td><td>보통</td></tr>
<tr><td><b>마이크로소프트</b> (MSFT)</td><td class="num">24.35 vs 22.69 (1.07×)</td><td class="num">7.37 vs 11.03 (0.67×)</td><td class="num">0.871</td><td class="num">66.5</td><td>보통</td></tr>
<tr><td><b>일라이 릴리</b> (LLY)</td><td class="num">43.81 vs 32.79 (1.34×)</td><td class="num">29.87 vs 6.81 (4.39×)</td><td class="num">2.861</td><td class="num">15.0</td><td>고평가</td></tr>
<tr><td><b>삼성전자</b> (005930)</td><td class="num">5.78 vs 4.94 (1.17×)</td><td class="num">1.98 vs 2.18 (0.91×)</td><td class="num">1.039</td><td class="num">58.0</td><td>보통</td></tr>
<tr><td><b>SK하이닉스</b> (000660)</td><td class="num">4.49 vs 4.94 (0.91×)</td><td class="num">2.71 vs 2.18 (1.24×)</td><td class="num">1.076</td><td class="num">56.2</td><td>보통</td></tr>
</tbody></table></div>
<p class="table-note">미국 동종 집단: 스톡티어 미국 유니버스 섹터 평균. 한국: 시총 상위 15종목 산업 평균. 배수는 시세 피드의 후행(trailing) 수치입니다.</p>
<p>일라이 릴리를 보세요. P/B가 헬스케어 동종 평균의 4.4배여서 혼합 rel이 2.86에 이르고 가치 점수는 하한 15점입니다. 시장 전체와 비교하면 더 가혹하거나, 더 나쁘게는 오해를 낳습니다. 자기자본이익률이 높은 제약사는 장부가치보다 높게 거래되는 것이 자연스럽고, P/B를 은행과 비교하는 것은 무의미합니다. 섹터 상대 비교는 장부가치의 의미가 같은 집단 안에서 비교하게 합니다. 그래도 하한이 있어 비싼 배수 하나가 점수를 지우지 못합니다. 릴리의 추세 바는 85.8이었고 최종점수는 A 67.4였습니다.</p>

<h2>업종 간 비교가 깨지는 이유</h2>
<ul>
<li><b>P/B는 "장부"의 내용에 달려 있습니다.</b> 은행·보험은 대출·증권을 장부가로 들고 있어 P/B 1 근처가 정상입니다. 소프트웨어·제약은 브랜드·특허·R&amp;D 파이프라인 같은 무형자산이 상각되거나 자산으로 잡히지 않아 P/B가 구조적으로 높습니다(MS 7.4배, 릴리 29.9배).</li>
<li><b>P/E는 마진·자본집약도·성장을 반영합니다.</b> 유틸리티·은행은 성장이 낮고 자본이 무거워 P/E가 낮고, 기술·헬스케어는 마진과 기대 성장이 높아 높습니다. P/E 12배 은행과 12배 소프트웨어는 똑같이 싼 것이 아닙니다.</li>
<li><b>경기 민감성은 후행 이익을 왜곡합니다.</b> 반도체 기업은 사이클 정점에서 이익이 곧 꺾일 때도 아주 낮은 후행 P/E를 보이고, 저점에서는 P/E가 높거나 음수가 됩니다.</li>
<li><b>회계 관행이 시장마다 다릅니다.</b> 한국은 IFRS, 미국은 US GAAP이며 연구비·리스·일회성 항목 처리가 다릅니다. 같은 시장 안 섹터 상대 비교가 이를 부분적으로 상쇄합니다.</li>
</ul>

<h2>예외: 적자 기업, ETF, 결측</h2>
<p>이익이 음수면 P/E는 무의미하고, 비교할 동종 집단이 없는 종목도 있습니다. 이때 가치 점수는 중립 50이며 ETF의 가치 축도 항상 중립 50입니다. 중립 값이라는 것은 점수가 거의 전부 95% TrendFlow 블록에서 나온다는 뜻이고, 의도된 동작입니다. ETF의 역할은 추세를 따라가는 것이고, 적자 성장 기업에는 판단할 이익 배수가 없습니다.</p>

<h2>밸류에이션이 판단을 얼마나 움직여야 하는가</h2>
<p>정확히 스톡티어 점수의 1.66%입니다. 과거 검증에서 보조 레이어(가치·상대강도·모멘텀) 가중치를 10%로 올리자 미국 학습 구간의 S&gt;A 순서가 뒤집혔습니다. 가치는 가드레일입니다. 등급 근처 순위를 완만하게 조정하고 카드의 게이지로 보이지만 등급을 결정하지는 않습니다. 밸류에이션을 주 필터로 쓰고 싶다면 등급과 별개의 스크린으로 다루세요.</p>

<div class="callout info"><b>게이지 읽기.</b> 추세가 강한 종목의 낮은 가치 점수는 시장 주도주의 정상 모습입니다. 추세가 약한 종목의 높은 가치 점수는 전형적인 가치 함정 프로필입니다.</div>
<div class="callout warn"><b>투자 자문이 아닙니다.</b> 가치 점수는 공개 데이터와 동종 평균으로 계산한 정량 참고치입니다.</div>

<p>다음으로 <a href="../relative-strength-momentum-valuation/">5% 보조 레이어 해설</a>, 또는 <a href="../us-vs-global-market-structure/">10개 글로벌 시장 비교</a>를 읽어 보세요.</p>
""",
    },
    {
        "slug": "why-60-day-expiry-matters",
        "category_en": "Method",
        "topic_en": "The 60-day time stop and fixed study range",
        "title_en": "Time Stops in Quantitative Studies: Why a 60-Trading-Day Horizon Matters",
        "title_ko": "정량 연구의 시간 청산 — 60거래일 보유 기한이 중요한 이유",
        "title_ja": "定量研究におけるタイムストップ：60営業日の保有期間が重要な理由",
        "title_zh": "量化研究中的时间窗口：为何 60 个交易日观察期至关重要",
        "short_en": "Time Stops in Quantitative Studies: Why a 60-Day Horizon Matters",
        "short_ko": "정량 연구의 시간 청산, 60거래일",
        "desc_en": "Why the validation study settles at the study upper +10%, lower −10% or 60 trading days: how a time-based settlement makes every case a settled outcome, how EXPIRED cases are counted, and why a wider upper bound lowered the reach rate into the 40s.",
        "desc_ko": "검증 연구가 +10%·−10%·60거래일에 청산하는 이유 — 시간 청산이 모든 관찰을 정산 결과로 만드는 방식, EXPIRED 처리, 기준 상단을 넓히면 상단 도달률이 40%대로 떨어지는 이유.",
        "desc_ja": "検証研究が +10%・−10%・60営業日で決済する理由：タイムストップがすべての案件を確定結果にする仕組み、EXPIRED の扱い、基準上限を広げると上端到達率が40%台に落ちる理由。",
        "desc_zh": "为何验证研究以研究基准上限 +10%、下限 −10% 或 60 个交易日结算：时间窗口如何让每个案例成为已结算结果、EXPIRED 如何计入，以及放宽基准上限为何令上界达成率降至四成。",
        "card_en": "Study range +10% / −10%, max observation 60 days: how the time stop turns a study into settled outcomes and why it was chosen over a wider upper bound.",
        "card_ko": "연구 기준 상단 +10% · 하단 −10% · 최대 관찰 60일 — 시간 청산이 연구를 정산된 결과로 만드는 방식과 더 넓은 상단 기준 대신 이것을 고른 이유.",
        "read_min": 8,
        "date": "2026-12-28",
        "related": ["atr-support-band-explained", "ten-year-backtest-lessons", "reading-forward-track-record"],
        "body_en": """
<p>Most discussions of a trading rule focus on the entry. StockTier Global's validation study is defined just as much by its settlement: a study upper bound of +10% from the entry close, a study lower bound of −10%, and a maximum observation window of 60 trading days. If neither price level is reached by then, the case is closed at the 60th-day close and labelled EXPIRED. This guide explains what a time stop does for a quantitative study, how those EXPIRED cases are counted, and why the 60-day bracket was chosen over wider or narrower alternatives.</p>

<h2>Why a study needs a time stop</h2>
<p>Without a maximum holding period, every case that does not reach the study upper or lower bound would sit open indefinitely. That creates three problems:</p>
<ul>
<li><b>Unsettled outcomes.</b> A case that drifts sideways for two years has no result. You could not compute a reach rate or an average return, only a growing pile of open marks.</li>
<li><b>Survivor-like distortion.</b> Cases that drift slowly upward would eventually reach the +10% study upper bound after months, while cases that drift down would stay open in hope. The win rate would creep up while the capital was tied up the whole time — hiding the real cost of opportunity.</li>
<li><b>Correlated, overlapping samples.</b> A weak signal would keep re-triggering the same trend for months, inflating the sample count while adding no independent information.</li>
</ul>
<p>A time stop closes every case at a fixed horizon. Each observation becomes exactly one of three settled outcomes — WIN, LOSS or EXPIRED — and every outcome enters the statistics at a known date.</p>

<h2>The bracket: +10% / −10% / 60 days</h2>
<div class="formula">study upper = entry close × 1.10  (+10%)
study lower = entry close × 0.90  (−10%)
max observation = 60 days from entry (settled at the 60th-day close)
reward / risk = (study upper − entry) ÷ (entry − study lower) = 1.00</div>
<p>The symmetric ±10% bracket makes the reward-to-risk ratio exactly 1.00 by construction, so the reach rate alone tells you whether the study made money before costs: anything above 50% has a positive expectancy. The 60-day horizon then limits how long a case may stay unresolved. In the backtest study the clock counts trading sessions; the live Support-Zone Study tracker counts 60 calendar days from the entry date on the daily session dates of each market. The difference is roughly 40 trading sessions versus 60; both keep the horizon to about one quarter.</p>

<h2>How EXPIRED cases are counted</h2>
<p>Expired cases are not thrown away and not treated as losses. The public Track Record uses these definitions:</p>
<div class="table-wrap"><table>
<thead><tr><th>Metric</th><th>Treatment of EXPIRED</th></tr></thead>
<tbody>
<tr><td><b>Reach rate</b></td><td>WIN ÷ (WIN + LOSS) × 100 — EXPIRED is excluded, because an expired case reached neither the study upper nor the lower bound</td></tr>
<tr><td><b>Average closed return</b></td><td>Includes EXPIRED at its realized return (the 60th-day close versus entry), together with WIN and LOSS</td></tr>
<tr><td><b>Profit factor</b></td><td>Exact wording on the page defines gains (WIN) over losses (LOSS); expired cases are reported separately in the return averages</td></tr>
</tbody></table></div>
<p>This split matters. Excluding EXPIRED from the reach rate keeps the ratio about what it claims to measure — how often a directional move reached +10% before −10% — while including it in the average return makes sure the opportunity cost of a flat position is not hidden.</p>

<h2>Why 60 days, and why not a wider study upper bound</h2>
<p>The validation study compared settlement brackets. A wider upper bound (for example +15% or +20%) produces larger average returns when it is reached, but the reach rate drops into the 40s and the spread between the S, A, B and C tiers compresses: the top tier no longer separates clearly from the rest. A narrower bound or shorter horizon produces a higher reach rate but tiny average returns that transaction costs would wipe out. The ±10% / 60-day bracket kept the highest reach rate (54–57% across the markets) and a consistent S &gt; A &gt; B &gt; C ordering in both training and test windows, so it was fixed for the public study.</p>

<h2>Why the horizon matters for reading the score</h2>
<p>A tier is a trend-and-flow reading, not a price forecast. The 60-day horizon is the window in which the study tests whether that reading had any observable follow-through at a fixed risk. When you look at a case on the <a href="../../track-record/">Track Record</a>, remember:</p>
<ul>
<li><b>Open marks are noise.</b> An OPEN case at +7% after two weeks is not a WIN yet; it can still turn into a LOSS or an EXPIRED.</li>
<li><b>Time is a cost.</b> A stream of EXPIRED cases with flat returns means capital was parked without compensation, even though the reach rate might look fine.</li>
<li><b>The bracket is symmetric, the market is not.</b> Gaps below the study lower bound can settle at less than −10%; the study records the close, so a gap is captured at the gap price rather than at the study lower bound.</li>
<li><b>Different horizons favour different signals.</b> Momentum and trend signals usually need weeks to work; very short horizons would produce mostly noise, while very long horizons let mean reversion and macro events dominate.</li>
</ul>

<h2>What a 60-day study at the close implies for costs</h2>
<p>Every number in the validation study is a close-to-close percentage return: study start at the close inside the support zone, settlement at the close of the day a level is met, or at the 60th-day close. Commissions, taxes and slippage are not modelled, and a 10% move in a low-priced share can be a single tick at the open. An average return of +1.4% to +2.5% per resolved case in the US and Korean studies is before those costs — which is one reason the study is presented as a reference, not a trading system.</p>

<div class="callout warn"><b>Study convention, not a forecast.</b> The ±10% and 60-day bracket is the fixed convention of a quantitative validation study. It is not investment advice or a prediction that any price will reach a level within that time.</div>

<p>Read next: <a href="../reading-forward-track-record/">how to read the forward-tested track record</a>, or <a href="../ten-year-backtest-lessons/">the ten-year and five-year backtest results</a>.</p>
""",
        "body_ko": """
<p>매매 규칙을 논할 때 대부분은 진입에 집중합니다. 스톡티어 글로벌의 검증 연구는 청산 규칙이 그만큼 중요한 부분을 차지합니다. 진입 종가 기준 연구 기준 상단 +10%, 하단 −10%, 최대 관찰 60거래일. 60일이 될 때까지 어느 가격에도 닿지 않으면 그날 종가로 청산하고 EXPIRED로 표시합니다. 이 글은 시간 청산이 정량 연구에서 하는 일, EXPIRED 관찰 건을 어떻게 세는지, 그리고 더 넓거나 좁은 기준 대신 이 구간을 고른 이유를 설명합니다.</p>

<h2>연구에 시간 청산이 필요한 이유</h2>
<p>최대 관찰 기간이 없으면 연구 기준 상단이나 하단에 닿지 못한 관찰은 영원히 열린 채 남습니다. 세 가지 문제가 생깁니다. 첫째, 정산되지 않은 결과입니다. 2년째 횡보하는 관찰은 결과가 없고 상단 도달률이나 평균 수익률을 낼 수 없습니다. 둘째, 생존 편향과 비슷한 왜곡입니다. 느리게 오르는 관찰은 몇 달 뒤 결국 +10%에 닿고, 느리게 빠지는 관찰은 희망을 갖고 열려 있습니다. 상단 도달률은 올라가 보이지만 자본은 내내 묶여 기회비용이 숨겨집니다. 셋째, 중첩 표본입니다. 약한 신호가 같은 추세를 몇 달씩 다시 잡으면 표본은 늘지만 독립 정보는 늘지 않습니다. 시간 청산은 모든 관찰을 정해진 시점에 WIN·LOSS·EXPIRED 셋 중 하나의 정산 결과로 닫습니다.</p>

<h2>구간: +10% / −10% / 60일</h2>
<div class="formula">연구 기준 상단 = 진입 종가 × 1.10 (+10%)
연구 기준 하단 = 진입 종가 × 0.90 (−10%)
최대 관찰 = 진입 후 60일 (60번째 종가로 정산)
손익비 = (연구 기준 상단 − 진입) ÷ (진입 − 연구 기준 하단) = 1.00</div>
<p>대칭 ±10% 구간은 손익비를 구조적으로 1.00으로 만들어, 비용 전 기준으로 상단 도달률이 50%를 넘으면 기대값이 양수가 됩니다. 60일 기한은 미결 관찰이 남을 수 있는 기간을 제한합니다. 백테스트 연구는 거래일로 세고, 라이브 지지 참고대 연구 트래커는 진입일로부터 60일(달력 기준)을 각 시장 거래일 기준일로 셉니다. 대략 40거래일과 60거래일 차이이며, 둘 다 한 분기 정도로 기간을 묶습니다.</p>

<h2>EXPIRED는 어떻게 세는가</h2>
<p>만료 관찰은 버리지도, 손실로 취급하지도 않습니다. 공개 검증 기록의 정의는 다음과 같습니다.</p>
<div class="table-wrap"><table>
<thead><tr><th>지표</th><th>EXPIRED 처리</th></tr></thead>
<tbody>
<tr><td><b>상단 도달률</b></td><td>WIN ÷ (WIN+LOSS) × 100 — EXPIRED 제외(연구 기준 상단에도 하단에도 닿지 않았으므로)</td></tr>
<tr><td><b>청산 평균 수익률</b></td><td>WIN·LOSS와 함께 EXPIRED의 실현 수익률(진입가 대비 60일째 종가) 포함</td></tr>
<tr><td><b>손익비(PF)</b></td><td>페이지 정의상 이익(WIN) 대비 손실(LOSS)이며, 만료 건은 수익률 평균에 따로 반영</td></tr>
</tbody></table></div>
<p>이 구분이 중요합니다. 상단 도달률에서 EXPIRED를 빼면 지표가 주장하는 것(+10%가 −10%보다 먼저 닿은 빈도)을 정확히 측정하고, 평균 수익률에 넣으면 횡보 포지션의 기회비용이 숨겨지지 않습니다.</p>

<h2>왜 60일이고, 왜 더 넓은 기준 상단이 아닌가</h2>
<p>검증 연구는 여러 청산 구간을 비교했습니다. 더 넓은 상단 기준(+15%, +20% 등)은 도달했을 때 평균 수익이 크지만 상단 도달률이 40%대로 떨어지고 S·A·B·C 등급 간 차이가 압축됩니다. 최상위 등급이 나머지와 분명히 갈라지지 않는 것입니다. 더 좁은 기준이나 짧은 기한은 상단 도달률이 높아지지만 평균 수익이 작아 거래 비용에 지워질 수 있습니다. ±10%·60일 구간이 두 시장 학습·검증에서 가장 높은 상단 도달률(54~57%)과 일관된 S&gt;A&gt;B&gt;C 순서를 지켰기에 공개 연구의 규칙으로 고정했습니다.</p>

<h2>검증 기록을 읽을 때 기한이 갖는 의미</h2>
<ul>
<li><b>진행 중 평가손익은 잡음입니다.</b> 두 주 뒤 +7%인 OPEN 관찰은 아직 WIN이 아니며 LOSS나 EXPIRED가 될 수 있습니다.</li>
<li><b>시간은 비용입니다.</b> 수익률 0 근처의 만료 건이 이어지면 상단 도달률은 괜찮아 보여도 자본이 보상 없이 묶였다는 뜻입니다.</li>
<li><b>구간은 대칭이지만 시장은 그렇지 않습니다.</b> 연구 기준 하단 아래 갭이 나면 −10%보다 더 나쁘게 정산될 수 있고, 연구는 종가로 기록하므로 갭 가격이 반영됩니다.</li>
<li><b>기한에 따라 유리한 신호가 다릅니다.</b> 추세·모멘텀 신호는 보통 몇 주가 필요하고, 아주 짧은 기한은 잡음만, 아주 긴 기한은 평균회귀와 거시 이벤트에 지배됩니다.</li>
</ul>

<h2>종가 기준 60일 연구가 비용에 대해 말하는 것</h2>
<p>검증 연구의 모든 수치는 종가 대 종가 수익률입니다. 지지대 안의 종가에 진입하고, 가격에 닿은 날 종가 또는 60일째 종가에 나옵니다. 수수료·세금·슬리피지는 반영되지 않으며, 저가주에서 10% 움직임은 개장 시 틱 하나일 수도 있습니다. 미국·한국 연구의 관찰당 평균 +1.4~+2.5%는 그 비용 전 수치라는 점이 이 연구를 매매 시스템이 아니라 참고 자료로 제시하는 이유 중 하나입니다.</p>

<div class="callout warn"><b>연구 규칙이며 예측이 아닙니다.</b> ±10%·60일 구간은 정량 검증 연구의 고정 규칙입니다. 투자 자문이나 어떤 가격이 기한 안에 그 선에 닿을 것이라는 예측이 아닙니다.</div>

<p>다음으로 <a href="../reading-forward-track-record/">검증 기록을 사후 편향 없이 읽는 법</a>, 또는 <a href="../ten-year-backtest-lessons/">10년·5년 백테스트 결과</a>를 읽어 보세요.</p>
""",
    },
    {
        "slug": "avoiding-overfitting-in-stock-scoring",
        "category_en": "Method",
        "topic_en": "Out-of-sample testing and curve-fitting",
        "title_en": "Out-of-Sample Testing Explained: Guarding Against Curve-Fitting in Stock Models",
        "title_ko": "아웃오브샘플 검증 해설 — 종목 모델의 곡선 맞추기(과최적화)를 막는 방법",
        "title_ja": "アウトオブサンプル検証の解説：株式モデルの過剰最適化を防ぐ",
        "title_zh": "样本外检验详解：防范股票模型中的曲线拟合",
        "short_en": "Out-of-Sample Testing Explained",
        "short_ko": "아웃오브샘플 검증과 과최적화",
        "desc_en": "What curve-fitting is, how StockTier Global freezes training statistics and percentile cut-offs, why look-ahead bias and data snooping creep in, and a checklist for judging any quant score.",
        "desc_ko": "곡선 맞추기란 무엇인지, 스톡티어가 학습 통계량과 백분위 컷을 고정하는 방식, 미래 정보 누출과 데이터 스누핑이 어디서 생기는지, 정량 점수를 판단하는 체크리스트.",
        "desc_ja": "カーブフィッティングとは何か、StockTier が学習統計量とパーセンタイル境界を固定する仕組み、先読みバイアスとデータスヌーピング、定量スコアを見極めるチェックリスト。",
        "desc_zh": "何为曲线拟合、StockTier 如何冻结训练统计量与百分位门槛、前视偏差与数据窥探从何而来，以及评判任何量化评分的清单。",
        "card_en": "Why 90:10 was rejected, how look-ahead bias is avoided, and a six-point checklist for judging any quant score.",
        "card_ko": "90:10이 기각된 이유, 미래 정보 누출을 피하는 법, 정량 점수를 판단하는 6가지 체크리스트.",
        "read_min": 9,
        "date": "2026-12-28",
        "related": ["ten-year-backtest-lessons", "how-to-read-quant-tiers", "reading-forward-track-record"],
        "body_en": """
<p>A stock model that cannot be wrong is not a good model — it is an overfitted one. Curve-fitting (overfitting) means tuning a model until it explains the past very well, including the noise that was never going to repeat. The result looks impressive in a backtest and fails quietly in the real world. This guide explains the main ways overfitting enters stock scoring and how StockTier Global's v8 TrendFlow engine is built to keep it out — and how to use the same checklist on any quantitative score you encounter.</p>

<h2>What overfitting looks like in a stock model</h2>
<ul>
<li><b>Too many parameters.</b> Each added threshold, filter, bonus weight or indicator gives the model one more degree of freedom to fit the past. With enough freedom, any dataset can be "explained".</li>
<li><b>Thresholds tuned on the whole history.</b> If the cut-off that defines an S grade is chosen after looking at the full ten years, the model is partly fitted to the test period it will later be judged on.</li>
<li><b>Data snooping.</b> Try 50 add-on rules, keep the one that looks best on the test data, and its apparent edge is mostly luck — with 50 tries, one strong result arrives by chance alone.</li>
<li><b>Look-ahead bias.</b> Features computed with information not available at the decision moment (today's close used to predict today's move, or a revised figure that was not known then).</li>
<li><b>Survivorship bias.</b> Testing only on companies that still exist today, silently removing the ones that were delisted or collapsed.</li>
<li><b>Fragile complexity.</b> A rule that works only when the market is trending in one specific way, or only in one sector — a condition that happened to be true in the sample.</li>
</ul>

<h2>How the v8 TrendFlow engine guards against it</h2>
<h3>1. Freeze, then test once</h3>
<p>All standardisation statistics (feature means and standard deviations) and all grade cut-offs were computed on training windows — Korea 2022–2024, the nine other markets 2017–2023 — and then locked. The feature values for the test window are scored with those frozen numbers; the cut-offs are not recalculated. Test windows (Korea 2025–2026, the others 2024–2026) were never used to set a single parameter.</p>

<h3>2. Few, distinct features</h3>
<p>The score uses six features: three on trend position (above the 200-day MA, 250-day range position, 50-day MA &gt; 200-day MA) and three on volume and turnover (5d/20d volume ratio, 5d/20d turnover trend, today's volume ratio). They are standardized, clipped at ±2.5, averaged into one z-score and mapped through a fixed sigmoid. Only one penalty exists — 8 points when price is below the 200-day MA inside the 30–60% range zone. The auxiliary 5% layer adds three bounded 0–100 gauges (relative strength, RSI momentum, valuation). There is no machine learning, no tuned decision tree, no per-sector threshold.</p>

<h3>3. Reject anything that only fits training</h3>
<p>Every add-on had to improve the out-of-sample test windows without breaking the S &gt; A &gt; B &gt; C ordering. Three were rejected: a 90:10 weighting (it inverted the US S &gt; A order in training and was replaced by 95:5), an index 200-day MA filter (it lowered test-window average returns from 2.49% to 1.99% in Korea and 1.41% to 1.07% in the US), and a Korean foreign/institutional net-buying bonus (not statistically significant, p ≈ 0.36–0.39).</p>

<h3>4. Define the outcome in advance</h3>
<p>The study range — upper +10%, lower −10%, maximum observation 60 days — was fixed before the test. A model cannot be made to look better by changing the settlement rule after seeing results. Hits are measured WIN ÷ (WIN + LOSS), with EXPIRED cases reported separately rather than silently dropped.</p>

<h3>5. Same engine for T and T-1</h3>
<p>The Tier Movers list compares today's score with yesterday's, computed by the identical engine on the identical data — no separate "optimised" formula for the historical comparison. All features use data up to the close being scored, so today's close is scored with today's close, not with future bars.</p>

<h2>Why the train / test split is not a p-hacking test</h2>
<p>An out-of-sample window is a strong check against direct fitting, but it is not foolproof: if you look at the test result, change the model, and look again, the test window has become another training set. The discipline is a single look — the cut-offs, weights and settlement bracket were locked and published before the test windows were opened. Where a result surprised (the Korean test window was stronger than training, 56.8% vs 52.0%), the honest response is to report it with caution rather than to adjust the model to make the numbers look tidier.</p>

<h2>A six-point checklist for any quant score</h2>
<ol>
<li><b>Are the cut-offs and weights frozen on a stated training window?</b> If not stated, assume they were tuned on everything.</li>
<li><b>Is there an out-of-sample result, and how close is it to training?</b> A modest decay is normal; a dramatic improvement is suspicious.</li>
<li><b>What was rejected, and why?</b> A model with no rejected ideas has probably not been tested hard enough.</li>
<li><b>How many parameters were touched after seeing test data?</b> The right answer is zero.</li>
<li><b>Is the top tier ordered over the next tier?</b> Check whether S beats A, not only whether the average is positive.</li>
<li><b>What is missing from the cost model?</b> Commissions, taxes, slippage and gaps settle at real prices; a backtest excludes them.</li>
</ol>

<h2>What simplicity costs and buys</h2>
<p>A simple model leaves accuracy on the table during periods when a complicated one happens to be right — and it is right for reasons nobody can state. In exchange, it is transparent, reproducible and far less likely to break silently. The validation results (reach rates around 54–57% at a 1.00 reward/risk, S tier leading at 59–60% in the test windows) are not spectacular. They are the realistic signature of a simple signal that survived an unseen period, and that is the point.</p>

<div class="callout warn"><b>Backtests are not guarantees.</b> Even a well-validated model can fail in live conditions. Scores and tiers are quantitative reference figures from public data, not investment advice.</div>

<p>Read next: <a href="../ten-year-backtest-lessons/">what ten years of US and five years of Korean backtesting taught us</a>, or see the live evidence on the <a href="../../track-record/">Track Record</a> page.</p>
""",
        "body_ko": """
<p>틀릴 수 없는 주식 모델은 좋은 모델이 아니라 과최적화된 모델입니다. 곡선 맞추기(curve-fitting, 과최적화)는 한 번도 반복되지 않을 잡음까지 포함해 과거를 아주 잘 설명할 때까지 모델을 맞추는 것입니다. 결과는 백테스트에서 훌륭해 보이고 현실에서는 조용히 실패합니다. 이 글은 주식 점수에 과최적화가 들어오는 주요 경로와, 스톡티어 글로벌의 v8 TrendFlow 엔진이 그것을 어떻게 막는지, 그리고 어떤 정량 점수에도 쓸 수 있는 체크리스트를 설명합니다.</p>

<h2>주식 모델의 과최적화는 이렇게 생긴다</h2>
<ul>
<li><b>너무 많은 파라미터</b> — 임계값·필터·보너스 가중치·지표를 하나 더할 때마다 과거를 외울 자유도가 하나 늘어납니다. 자유도가 충분하면 어떤 데이터든 "설명"됩니다.</li>
<li><b>전체 역사로 임계값 조정</b> — S등급 컷을 10년 전체를 보고 나서 정했다면 모델은 나중에 평가받을 검증 기간에 부분적으로 맞춰진 것입니다.</li>
<li><b>데이터 스누핑</b> — 추가 규칙 50개를 시험해 보고 검증 데이터에서 가장 좋아 보이는 것을 고르면 그 우위는 대부분 운입니다. 50번이면 하나쯤은 우연으로 좋게 나옵니다.</li>
<li><b>미래 정보 누출(look-ahead)</b> — 결정 시점에 알 수 없던 정보로 피처를 계산하는 것.</li>
<li><b>생존 편향</b> — 상장폐지·붕괴 기업을 조용히 빼고 현재 남은 기업으로만 검증하는 것.</li>
<li><b>취약한 복잡성</b> — 한 가지 특정 장세나 한 섹터에서만 맞는 규칙. 표본에서 우연히 참이었던 조건입니다.</li>
</ul>

<h2>v8 TrendFlow 엔진의 방어 장치</h2>
<h3>1. 고정한 뒤 한 번만 검증</h3>
<p>표준화 통계량(피처 평균·표준편차)과 등급 컷은 학습 구간(한국 2022~2024년, 나머지 9개 시장 2017~2023년)에서 계산해 잠금 상태입니다. 검증 구간의 피처도 고정된 숫자로 점수화하며 컷을 다시 계산하지 않습니다. 검증 구간(한국 2025~2026년, 나머지 2024~2026년)은 파라미터 하나도 정하는 데 쓰지 않았습니다.</p>

<h3>2. 적고 서로 다른 피처</h3>
<p>점수는 6개 피처 — 추세 위치 3개(200일선 위, 250일 범위 위치, 50일선&gt;200일선), 거래량·거래대금 3개(5/20일 거래량 비율, 5/20일 거래대금 추세, 당일 거래량 비율) — 를 씁니다. 표준화 후 ±2.5로 자르고 평균내 하나의 z점수로 만든 뒤 고정 시그모이드로 매핑합니다. 감점은 200일선 아래이면서 250일 범위 30~60% 구간일 때 8점 하나뿐입니다. 보조 5% 레이어는 0~100 유계 게이지 세 개(상대강도, RSI 모멘텀, 가치)를 더합니다. 머신러닝도, 튜닝된 결정트리도, 섹터별 임계값도 없습니다.</p>

<h3>3. 학습에만 맞는 것은 기각</h3>
<p>모든 추가 아이디어는 등급 서열을 깨지 않으면서 검증 구간을 개선해야 살아남습니다. 세 개가 기각됐습니다. 90:10 가중(미국 학습에서 S&gt;A 순서가 뒤집혀 95:5로 대체), 지수 200일선 필터(검증 구간 평균을 한국 2.49%→1.99%, 미국 1.41%→1.07%로 낮춤), 한국 외국인·기관 순매수 보너스(통계적으로 유의하지 않음, p≈0.36~0.39).</p>

<h3>4. 결과 정의를 미리 고정</h3>
<p>연구 기준 구간(상단 +10%, 하단 −10%, 최대 관찰 60일)은 검증 전에 고정했습니다. 결과를 보고 청산을 바꿔 모델을 좋게 만들 수 없습니다. 상단 도달률은 WIN ÷ (WIN+LOSS)로 측정하고 EXPIRED는 조용히 빠지지 않고 따로 보고합니다.</p>

<h3>5. T와 T-1에 같은 엔진</h3>
<p>등급 변동(Tier Movers)은 오늘 점수와 어제 점수를 동일한 엔진, 동일한 데이터로 계산해 비교합니다. 역사 비교용 "최적화된" 별도 공식은 없습니다. 모든 피처는 점수 대상 종가까지의 데이터만 사용합니다.</p>

<h2>학습/검증 분리가 왜 만능은 아닌가</h2>
<p>아웃오브샘플 구간은 직접적인 과적합에 대한 강한 검사이지만 완벽하지 않습니다. 검증 결과를 보고 모델을 바꾼 뒤 다시 보면 검증 구간은 또 다른 학습 세트가 됩니다. 규율은 한 번만 보기입니다. 컷·가중치·청산은 검증 구간을 열기 전에 잠그고 공개했습니다. 한국 검증 구간이 학습보다 강했던(56.8% 대 52.0%) 놀라운 결과는 숫자를 정돈하려 모델을 조정하는 대신 조심스럽게 보고합니다.</p>

<h2>어떤 정량 점수든 확인할 6가지</h2>
<ol>
<li><b>컷과 가중치가 명시된 학습 구간에 고정됐는가?</b> 명시가 없으면 전부 튜닝했다고 보세요.</li>
<li><b>아웃오브샘플 결과가 있고, 학습과 얼마나 가까운가?</b> 소폭 감소는 정상, 극적 개선은 의심.</li>
<li><b>무엇이 기각됐고 왜인가?</b> 기각한 아이디어가 없는 모델은 충분히 시험되지 않았을 가능성이 큽니다.</li>
<li><b>검증 데이터를 본 뒤 파라미터를 몇 개나 손댔는가?</b> 정답은 0.</li>
<li><b>최상위 등급이 다음 등급을 앞서는가?</b> 평균이 양수인지만이 아니라 S가 A를 이기는지 확인하세요.</li>
<li><b>비용 모델에서 빠진 것은?</b> 수수료·세금·슬리피지·갭은 실제 가격으로 정산됩니다. 백테스트는 이를 빼고 계산합니다.</li>
</ol>

<h2>단순함의 대가와 보상</h2>
<p>단순한 모델은 복잡한 모델이 우연히 맞는 기간에 정확도를 포기합니다. 그 대신 투명하고 재현 가능하며 조용히 무너질 가능성이 훨씬 낮습니다. 검증 결과(손익비 1.00에서 상단 도달률 54~57%, 검증 구간 S등급 59~60%)는 화려하지 않습니다. 보지 못한 기간을 버텨 낸 단순한 신호의 현실적인 모습이며, 그게 핵심입니다.</p>

<div class="callout warn"><b>백테스트는 보장이 아닙니다.</b> 잘 검증된 모델도 라이브에서 실패할 수 있습니다. 점수·등급은 공개 데이터 기반 정량 참고치이며 투자 자문이 아닙니다.</div>

<p>다음으로 <a href="../ten-year-backtest-lessons/">미국 10년·한국 5년 백테스트의 교훈</a>, 또는 <a href="../../track-record/">검증 기록</a>의 라이브 근거를 확인하세요.</p>
""",
    },
]
