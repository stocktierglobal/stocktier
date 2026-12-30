# StockTier Global (stocktierglobal.com) — US 181 + KR 80 + JP 50 + HK 50 데일리 티어보드 (KO·EN·JA·ZH)

v6 기획서의 정량 스코어링 규칙을 미국 181종목/ETF + 한국 80종목 + 일본 50종목 + 홍콩/중국 50종목(총 361개) 실제 시세로 구현한 글로벌 데이터 파이프라인 + 웹 앱입니다. UI와 해석 문구는 한국어·영어·일본어·중국어(간체) 4개 언어를 지원하고, 헤더는 2줄(로고 / 국가·언어 전환) 구조입니다.
기준일: **US 2026-12-24(ET) · KR 2026-12-24(KST) · JP 2026-12-25(JST) · HK 2026-12-24(HKT)** (미국·홍콩 반일 거래일은 거래량을 정규장 기준으로 환산). 기본 첫 화면은 US + EN이며, URL 쿼리(?market=&lang=)나 사용자가 헤더에서 저장한 선택이 우선합니다.

## 폴더 구조

```
stocktier/
├── run.py                         # python3 stocktier/run.py --market kr|us|jp|hk|all --check
├── config/
│   ├── scoring.yaml               # 5축 + ETF 4축 + 레버리지 + 신규상장 규칙 전체 설정
│   ├── markets/kr.yaml, us.yaml, jp.yaml, hk.yaml   # 시장 설정(기준일·지수·벤치마크·유니버스 그룹·4개 언어명)
│   └── universe/
│       ├── kospi.csv, kosdaq.csv  # KR 80종목 (50 + 30)
│       ├── kr_names_en.csv        # KR 종목 영문명(한/영 전환용)
│       ├── us.csv                 # US 181종목/ETF (그룹·종류·거래소·벤치마크·invert·비고)
│       ├── jp.csv                 # JP 50종목 (.T 도쿄, name_ko/en/ja/zh·그룹·벤치마크 ^N225)
│       ├── hk.csv                 # HK 50종목 (.HK 홍콩, name_ko/en/ja/zh·그룹·벤치마크 ^HSI)
│       └── *_overrides.csv        # 신규상장·특수상품·조회 불가 기록 (fetch_us.py 가 실제 수집 결과로 갱신)
├── src/
│   ├── fetch_us.py                # --market us|jp|hk — 해당 시장 + 지수(US: ^GSPC·^IXIC·^DJI·^NDX·^SOX / JP: ^N225 / HK: ^HSI·^HSCE) 일괄 수집(Yahoo) + 섹터 피어 평균 + 반일장 마지막 봉·거래량 보정
│   ├── indicators.py              # MA·볼린저(20,2)·RSI(14)·ATR(14)
│   ├── scoring.py                 # 5축(주식) / 4축(ETF) / 레버리지 상한 / 신규상장 보정 / 한·영 판정
│   ├── phrases.py                 # #추세·#수급·#가치·#지표해석 4줄 문구 (ko/en)
│   ├── build_template.py          # site/_src/head.html + script.js → template.html 조립
│   ├── build_site.py              # template.html + global_latest.json → 사이트·미니앱 HTML/JSON
│   ├── build_seo.py               # 전체 종목 SEO 랜딩 페이지 · sitemap.xml · robots.txt 생성 + 자체 검증(종목 수 동적)
│   ├── test_global.py             # (개발용) Playwright 렌더링·로그인·투표·댓글·PNG 점검
│   └── test_backend.py            # (개발용) Flask 백엔드 API + 페이지 연동 점검
├── data/
│   ├── raw/                       # KR: 네이버 응답 원본(일봉·통합·기본·업종·지수)
│   ├── raw_us/                    # US: chart/{sym}.json, daily/, index/, fundamentals/, peers.json, session.json, fetch_report.json
│   └── processed/                 # kr_scored.json, us_scored.json
├── site/
│   ├── _src/head.html, script.js  # 프론트엔드 원본(스타일·마크업 / 스크립트)
│   ├── template.html              # 조립된 템플릿(__STOCKTIER_DATA__ 자리표시자)
│   ├── index.html                 # 정적 사이트(백엔드 없이 localStorage 폴백)
│   ├── assets/site.css, site.js   # 정적 가이드·정책·종목 페이지 공용 스타일/언어 전환
│   ├── methodology/ glossary/ about/ privacy/ terms/ disclaimer/  # 애드센스 승인용 정적 페이지(한/영)
│   ├── kr/{ticker}/, us/{ticker}/ # build_seo.py 가 생성하는 전체 종목 SEO 랜딩 페이지
│   ├── charttier/index.html      # ChartTier v3.2 공개 웹 이식 (10봉 트레이딩 리플레이 · 420문제 · 티어카드 PNG · EN 기본 + ?lang=ko|ja|zh)
│   ├── sitemap.xml, robots.txt    # build_seo.py 생성 (홈+가이드 6+ChartTier 1+Track Record 1+Guides 11+ETF 544+종목 643 = 1,208 URL)
│   └── data/                      # kr_latest.json, us_latest.json, global_latest.json
├── .github/workflows/update-stocktier.yml  # 매일 자동 갱신 워크플로우(리포 루트 .github/ 로 복사)
├── requirements.txt               # PyYAML
├── DEPLOY_GUIDE.md                # 도메인 · GitHub · Cloudflare Pages · Search Console · AdSense 체크리스트
├── logs/                          # 검증 스크린샷(shots/), v6 추출 텍스트
└── ../mini-apps/stocktier/        # 미니앱: index.html + app.py(Flask+SQLite) + *_latest.json
```

## 실행

```bash
# (최초 1회) 미국 데이터 수집 — Yahoo chart + quoteSummary(쿠키/크럼) → raw_us, peers, overrides
python3 stocktier/src/fetch_us.py

# 스코어링 + 검증 + 글로벌 빌드(사이트·미니앱 HTML/JSON) — --check 통과 후 build_seo.py(전체 종목 페이지·sitemap·robots)도 실행·검증
python3 stocktier/run.py --market kr --check
python3 stocktier/run.py --market us --check
python3 stocktier/run.py --market jp --check
python3 stocktier/run.py --market hk --check
python3 stocktier/run.py --market all --check

# 일본·홍콩/중국 데이터 수집(각 50종목 + 지수 — Yahoo chart 1y + quoteSummary, 반일장 마지막 봉은 v7/quote 로 복원)
python3 stocktier/src/fetch_us.py --market jp --refresh
python3 stocktier/src/fetch_us.py --market hk --refresh

# SEO 페이지만 따로 다시 만들기(가이드 페이지 수정 후 등)
python3 stocktier/src/build_seo.py
```

### 자동 갱신 · 배포
- **KR**: 평일(월~금) 18:10 KST (`10 9 * * 1-5` UTC) / **US**: 화~토 07:30 KST (`30 22 * * 1-5` UTC) — `.github/workflows/update-stocktier.yml`
- 휴장일(새 거래일 없음)에는 기존 최신 종가일을 유지하고 커밋을 만들지 않습니다.
- 도메인 · GitHub · Cloudflare Pages(`stocktier/site`) · Search Console · AdSense 절차: [`DEPLOY_GUIDE.md`](DEPLOY_GUIDE.md)

`--check` 항목: 종목 수·유니버스 CSV 일치 / 종가 >0 / 기준일 일치 / 축 합계=총점·배점 이내 / 등급 분포 /
**등급 변동(T-1 vs T) 산출 일치** / 한·영 문구 완비 · (US) 레버리지 최대 B 상한·감쇠 경고, 신규 상장 결측 보정, ETF 4축, overrides 기록.

## 스코어링 요약 (v6)

### 일반 주식 5축 100점 (KR 80 · US 주식 26)
| 영역 | 배점 | 기준 |
|---|---|---|
| 추세·위치 | 25 | 정배열(현재가>20>60>120)+60일선 우상향 12 / 중기 우상향·20일선 지지 7 / 그 외 0 · 볼린저 중심선 위 상단 확장 13 / 하단 지지 후 양봉+거래량 8 / 중심선 위 8 / 중심선 아래 3 / 하단 이탈 음봉 0 |
| 지수 대비 상대강도 | 25 | 지수 하락 중 종목 상승 25 / +3%p 이상 아웃퍼폼 19 / ±2%p 동조 10 / 지수보다 더 하락 0 (10·20일 초과수익 평균, +7% 급등 1일차 10점 상한) |
| 수급·거래량 | 25 | **KR**: 최근 5거래일 외인·기관 동반 순매수 3일+ 15 / 단독 3일+ 9 / 그 외 0 + 거래량 140%+ 양봉 10 / 80~139% 5 · **US**: 거래대금 급증도 15(140%+ 양봉 15, 110%+ 9, 80%+ 5, 급감·음봉 0) + 5일 거래대금 추세 10(≥125% 10, ≥105% 6, ≥85% 3) |
| 모멘텀 | 15 | RSI(14) 50~68·30 이하 탈출 반등 15 / 35~49·69~74 8 / 75+·30~35·과매도 지속 3 (당일 +7% 급등 상한 11) |
| 가치 | 10 | (PER/피어PER + PBR/피어PBR)/2 ≤0.8 저평가 10 / ≥1.25 고평가 2 / 그 외 보통 6 / 적자·미산출 5 중립. KR=업종 평균(시총 상위 15, 시총 가중 조화평균), US=섹터 평균(구성 2종목 미만 섹터는 미국 전체 평균) |

등급: S ≥ 88(총점 88+·RS 20+·추세 20+·정배열) / A ≥ 70 / B ≥ 55 / C < 55.
게이트: **정배열 미충족 일반 주식(ETF 제외) 최대 B** (`gates.a_require_bullish_align`) · **당일 +7% 이상 급등 최대 B** (`gates.surge_cap_grade`) · RS ≤10 최대 A, 0 최대 B · 60·120일선 하락 역배열 최대 A · 볼린저 하단 터치 후 양봉 전환 없음 최대 B · 1차 손익비 <1.5 1단계 강등(단, 점수 70점 이상인데 위 B상한 게이트로 내려온 종목은 손익비가 1.5 미만이어도 B에서 정지 — C로 연쇄 강등 없음).
참고선: S·A 상단 저항은 `min(2R, max(볼린저 상단, 60일 고점))`이며 상한이 1.5R 미만이면 1.5R 목표를 사용(`levels.resistance_sa_min_r: 1.5`)해 손익비 1.5를 확보합니다. B·C는 `min(1.5R, 볼린저 중심선 또는 60일선)`.

### 일반 ETF 4축 100점 (SPY, VOO, QQQ, SCHD, SMH, SOXX, XLF, XLV)
추세·이평선 30 (구조 18 + 볼린저 12) + 기초지수 대비 상대강도 30 + 거래대금·자금유입 25 + RSI/변동성 모멘텀 15.
PER/PBR·투자자 수급 미적용(`breakdown.value = 0/0`, `model: "etf4"`), S 게이트는 RS 24+·추세 24+ 기준.

### 레버리지·인버스 ETF (TQQQ, SQQQ, SOXL, SOXS)
4축 모델 + **최대 B등급 상한** + **이탈폭 상한**(하방 이탈 참고선이 지지 평균 대비 −8%를 넘지 않도록 클램프, `levels.exit_capped`) +
**일간 수익률 감쇠 경고 문구**(카드·근거 모달·PNG 고정 표기). 인버스(SQQQ·SOXS)는 기초지수(^NDX·^SOX) 역방향을 기준으로 상대강도 계산.

### 신규 상장 (상장 이력 120거래일 미만)
- ANT 25거래일: 60·120일선 미산출 → 20일선 기준 단기 추세로 환산, 가치 5점 중립, "상장 초기 데이터로 일부 장기 지표 산출 제한" 안내 문구.
- SKHY 118거래일: 120일선만 미산출 → 120일선을 쓰는 판정(정배열·역배열)은 생략, 나머지는 가용 지표로 산출.
- `indicators.missing`, `flags.new_listing`, `notices`/`notices_en`으로 투명하게 기록.

### 등급 변동(Tier Movers)
최신 종가일(T)과 직전 거래일(T-1)을 **같은 엔진**으로 계산해 등급이 바뀐 종목을 `tier_movers`에 기록
(`prev_tier → tier`, `prev_score → score`, `score_delta`, `direction`, `prev_date`). 각 종목에도 `prev {date, grade, score, delta}`.
- KR T-1 수급: 최근 5거래일 스냅샷에서 당일을 제외한 4거래일 기준(네이버 응답이 5영업일만 제공), 밸류에이션은 최신 펀더멘털 동일 적용.
- US: 조기 폐장(정규장 3.5시간) 거래량을 6.5시간 기준으로 환산해 모든 지표·T-1 계산에 동일 적용.

### 참고 가격대
- 지지 참고대: `close ≥ MA20` → `Supmax = min(close, MA5)`, `Supmin = max(BBmid, close − 0.8×ATR14)` / `close < MA20` → `Supmax = close`, `Supmin = max(BBlower, 20일 최저가)`.
- 하방 이탈: `min(Supmin, BBlower) − 1.0×ATR14` → 지지 평균 대비 −4%~−8% 클램프.
- 상단 저항: S·A `min(Supavg + 2R, max(BBupper, 60일 고점))` / B·C `min(Supavg + 1.5R, BBmid 또는 MA60(현재가 위 최근접))`.
- 손익비 = `(상단 저항 − 지지 평균) / (지지 평균 − 하방 이탈)`.

## 데이터 출처

- **KR**: 네이버 증권 모바일 API (`m.stock.naver.com`, `api.stock.naver.com/chart/...`) — 기존 파이프라인 그대로.
- **US**: Yahoo Finance `v8/finance/chart`(range=1y, 일봉 OHLCV·세션 길이) + `v10/finance/quoteSummary`(trailingPE·priceToBook·trailingEps·dividendYield·marketCap·sector, 쿠키+crumb).
  - 181종목 전부 조회 성공(조회 불가 0종목). 특수 상태는 `config/universe/us_overrides.csv`와 `data/raw_us/fetch_report.json`에 기록.
  - 섹터 평균: 유니버스 내 같은 섹터 주식의 시총 가중 조화평균(Σcap / Σ(cap/지표), 양수만). 구성 1종목 섹터(COST)는 미국 전체 평균으로 대체.
- **JP / HK**: US와 같은 Yahoo Finance `v8/finance/chart`(1년 일봉) + `v10/finance/quoteSummary`. `v7/finance/quote`로 반일 거래일(크리스마스 이브 등) 마지막 봉의 시가·고가·저가·종가·거래량을 복원하고 세션 길이로 거래량을 환산합니다.
  - JP 50종목: 1년 일봉 243거래일(2025-12-25~2026-12-25), 최신 거래일이 닛케이 225와 일치, 누락 0. 벤치마크 ^N225.
  - HK 50종목: 1년 일봉 247거래일(2025-12-24~2026-12-24), 최신 거래일이 항셍지수와 일치, 누락 0. 벤치마크 ^HSI. 상장 120거래일 미만·ETF(2800.HK·3033.HK 등)·거래정지 이력 종목은 제외.

## 웹 앱 / 미니앱

- 테마: **OKX 스타일 딥 다크 고정**(OS 라이트 모드여도 유지) — 바탕 `#090A0D`, 카드 `#12141A`, 서브 서피스 `#1B1E28`, 보더 `#232734`, 텍스트 `#F8FAFC`/`#94A3B8`, 브랜드 포인트 `#FACC15`/`#F59E0B`.
- 헤더(1줄): STOCKTIER(화이트 볼드) + GLOBAL(옐로우 뱃지) 로고와 `stocktierglobal.com · 12-24 종가` 서브라인 · 국가 세그먼트(🇰🇷 KR | 🇺🇸 US) · 언어 세그먼트(KO | EN) · 기준일 배지.
- 접속 지역·언어 자동 감지: `sessionStorage`에 직접 선택 기록이 없으면 `navigator.language`가 `ko`로 시작하거나 시간대가 `Asia/Seoul`이면 **KR+한국어**, 그 외 해외 접속은 **US+영어**로 시작. 헤더에서 누르면 즉시 반영되고 `sessionStorage`에 저장.
- 홈: 헤더(국가 10개 · 언어 5개) · 지수 바 · 기준일·다음 자동 갱신 시각(시장 현지 시간 + 브라우저 시간대) · 1줄 가치 제안 + 면책 · 10개 시장 통합 검색(티커·영문명·현지명, 결과에 국기·시장 배지) · 관심종목 탭(☆/★, localStorage `stg_watch`, 가입 없음) · 티어 필터 · 정렬(점수/등락률/시가총액) · 초컴팩트 등급 변동 · 전체 티어 보드(S/A/B/C, 타일 ☆ 토글 44px) · C등급이 많은 이유 1줄 안내. 공개 방문자 수 뱃지는 UI에서 숨기고 `/api/stats` 집계만 유지.
- PWA: `site/manifest.webmanifest`(192·512·maskable 아이콘, standalone) + `site/sw.js`(HTML·JSON 네트워크 우선, `/api/*` 미가로채기) — 홈·가이드 6페이지·종목 643페이지에 `<link rel="manifest">`. 통합검색·관심종목용 경량 인덱스 `site/data/search_index.json`은 `build_site.py`가 생성.
- ChartTier(`/charttier/`): 공개 웹으로 이식한 10봉 트레이딩 리플레이 게임. 기본 `EN + 🟢🔴`(녹색 상승/빨간색 하락), `?lang=en|ko|ja|zh` 쿼리 지원, 상단 `← StockTier Global` 링크와 결과·요약·하단의 stocktierglobal.com 링크 3곳. GA4·AdSense·파비콘·manifest·OG/JSON-LD 포함. 홈·가이드 6·종목 672페이지 하단 내비에 `🎮 ChartTier` 링크.
- 상세: 프리미엄 스코어카드(좌측 정보 / 우측 메탈릭 등급 배지 + 원형 점수 게이지) → 5(4)대 축 판정 → "5대 축 판정 · 산출 근거 지표 보기" 모달 → 커뮤니티(동의/비동의 비율 바, 댓글, 간편로그인 모달).
- PNG: 1080×1350 Canvas 저장(`drawScorecard`) — 웹 카드와 같은 구성(메탈릭 배지·아크 게이지·참고선 박스·축 바·핵심 포인트·고지).
- 미니앱 백엔드 `mini-apps/stocktier/app.py`: `GET /api/load`(고정 메타, 방문자 수 없음) · `GET /api/stats` · `GET /api/community` · `POST /api/auth` · `POST /api/vote` · `POST /api/comment`, SQLite `DATA_DIR/stocktier.db`.
  정적 사이트(`stocktier/site/index.html`, file://)에서는 `localStorage` 폴백으로 동일 UI가 동작합니다.

## StockTier ETF (`/etf/`) — 밝은 화이트 톤 ETF 티어보드

`stocktierglobal.com/etf/` — 9개국 **535개 ETF**(US 120 · KR 60 · AU 50 · CA 50 · HK 30 · EU 60 · IN 45 · JP 60 · TW 60)를 **자산군 내 상대평가**로 매일 S·A·B·C 등급화하는 ETF 전용 보드 (본 사이트와 분리된 라이트 테마 · ID는 유동성 부족으로 준비 중).

- **엔진** `etf_run.py` + **유니버스** `etf_universe.py`
  - 그룹: US `us_equity(64) · foreign_equity(16) · bond(16) · commodity(10) · us_leverage(14)` / KR `kr_equity(39) · kr_bond(8) · kr_commodity(5) · kr_leverage(8)` / 7개국 `<mk>_equity · <mk>_bond · <mk>_commodity · <mk>_leverage` (AU 33/9/4/4 · CA 40/7/2/1 · HK 26/2/2 · EU 49/7/4 · IN 17/8/20 · JP 50/3/7 · TW 36/13/0/11) — 같은 자산군의 동결 파라미터 공용(주식 foreign_equity · 채권 bond · 원자재 commodity · 레버리지 us_leverage).
  - 점수: **v8 TrendFlow 변형 A(95:5)**를 그룹 내부에서 — 추세 3지표(`abv200 · pos250 · a50`, 배당 재투자 조정 계열) + 거래량·대금 3지표(`vr5 · tvt · dayvol`, 그룹 일별 중앙값 정규화) z평균 → `100·sigmoid(2.2·z̄) − 8·penalty`, 보조 3축 5%(RS=지수 대비 초과수익·RSI·가치=보수율·배당률 그룹 순위). z 통계·등급 경계는 백테스트 Train(2016~2021) 동결값(`etf_universe.GROUP_PARAMS`). `kr_commodity`는 US commodity 통계 공용.
  - 특수 규칙: **채권형**(`bond·kr_bond`) `채권형 내 상대 등급` 배지 · **원자재**(`commodity·kr_commodity`) 변동성·꼬리손실 주의 · **레버리지·인버스**(`us_leverage·kr_leverage`) **최대 B등급 상한** + `고위험 레버리지 · 감쇠 주의`(상한이 실제 적용되면 `B상한 적용` 배지).
  - 데이터: Yahoo Finance(yfinance) 일봉 2015~ · US `netExpenseRatio`/`dividendYield`(Yahoo info) · KR `totalFee`/`dividendYieldTtm`(Naver 통합 API) · 7개국은 `config/etf_meta_global.json`(2026-12-29 스캔 권장 정예 355종목: 보수율 src_fee 보완 AU reviewetf·JP JPX·TW CMoney·IN etfbees + 수동 보완, 순자산 단위 정규화 AUM, IN 배당률 공백은 —). 런던 ETF 펜스(GBp)는 GBP로 환산(×0.01).
  - 레인지 바: 하방 이탈·상단 저항 = 종가 ± `clip(2×ATR(14)%, 2%, 12%)`(표시용 참고선) · 지지 참고대 = 20일 최저 ~ 볼린저 하단. 지지 참고대 하단이 기준선보다 아래면 하방 이탈 = 지지 참고대 하단 × (1 − 같은 폭)(하방 이탈 < 지지 참고대 하단 보장). 지지 참고대·볼린저 하단이 0 이하인 이상 데이터는 20일 최저로 대체.
  - 실행: `python3 etf_run.py --market {us,kr,au,ca,hk,eu,in,jp,tw} --check` 또는 `--market all --check` (535/535 ALL PASS). KR 장중(15:35 KST 이전)에는 당일 미확정 봉을 제외 · Yahoo 0거래량 스케일 이상 행 보정 · 기준일은 7일 이내 이전 봉 허용.
- **검증 기록** `etf_tracker.py` → `/etf/track-record/`: 본 사이트 `signal_tracker/tracker.py` 와 같은 **지지 참고대 진입 정량 검증 기록(Support-Zone Study)**. 각 시장 최신 종가가 지지 참고대(`support_min <= close <= support_max`)에 들어온 ETF만 OPEN 으로 신규 등록(진입가=그날 종가), 목표 상단 +10% → WIN · 하방 이탈 −10% → LOSS · 일반 ETF 120일/레버리지·인버스 60일 경과 → EXPIRED. 과거 전수 시드(스냅샷 125거래일) 방식은 폐기. 상태 `data/processed/etf_tracker_signals.json` · 공개 `site/etf/data/track_record.json` · 홈 배너/🎯 배지용 `site/etf/data/tr_new.json`.
- **빌드** `etf_build.py`: `site/etf/index.html`(국가 탭 10개국 중 9개국 활성 · ID만 `준비 중` · 지수 요약 · 자산군 칩 · 검색·필터·정렬 · 등급 분포 · 검증 기록 배너 · 등급 변동 → 종목 리스트(S·A·B·C 티어 섹션)) · 상세 `site/etf/{market}/{ticker}/index.html` 535개 · `site/etf/track-record/index.html` · `site/etf/calculator/index.html` · `site/etf/data/etf_pages.json`(sitemap용 544 URL). 정적 자산 `site/etf/assets/etf.{css,js}` (라이트 테마 · 5개국어 ko/en/ja/zh/id · 통화별 가격/순자산 표기 · 1080×1350 스코어카드 PNG · Buttondown `stocktierdaily` · GA4 `G-6FMZCMGSNY`).
- **계산기·절세 가이드** `etf_calc.py` → `/etf/calculator/`: 적립식 복리·배당 재투자 시뮬레이터(초기·월 적립·기간 1~40년·수익률·배당률·보수율 → 계좌 유형별 세후 자산·연간 분배금·보수율 차감·SVG 누적 곡선) + 한국(ISA·연금저축·IRP·일반계좌)·미국(Roth IRA·Traditional IRA·401(k)·Taxable)·일본(NISA)·캐나다(TFSA·RRSP) 절세 계좌 비교 가이드. 대표 ETF 프리셋 SPY·VOO·SCHD·KODEX 미국S&P500·TQQQ. 로직 `site/etf/assets/calculator.js` · 스타일 `site/etf/assets/calculator.css` · 5개국어.
- **본 사이트 연결**: 홈 상단 메뉴(`script.js renderTopNav`)와 정적 페이지 헤더(`build_seo.header_html`)에 `ETF 티어` 링크 1개, `build_seo` sitemap에 ETF 352 URL 포함.
- **자동 갱신**: GitHub Actions에서 `run.py --market {mk} --check` ALL PASS 직후 `run_etf_after_check()`가 `etf_run.py --market {mk} --check → etf_tracker.py --update → etf_build.py`를 실행한다 — 9개국(KR·US + AU·CA·HK·EU·IN·JP·TW) 크론에 붙음(워크플로 파일 수정 없음 · ETF 스텝 실패는 경고만 남기고 본 파이프라인은 계속).
