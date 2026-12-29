# StockTier Global 배포 가이드 — 도메인 · GitHub · Cloudflare Pages · Search Console · AdSense

`stocktier/site/` 폴더가 곧 배포되는 정적 사이트입니다(빌드 단계 없음). 이 문서는 **도메인 연결 → GitHub 업로드 → Cloudflare Pages 배포 → 매일 자동 갱신 → Google Search Console 등록 → Google AdSense 신청** 순서를 한눈에 따라 할 수 있게 정리합니다.

---

## 0. 준비물

| 항목 | 필요한 것 | 비고 |
|---|---|---|
| 도메인 | `stocktierglobal.com` | 연 1만~2만 원대, Cloudflare Registrar 권장 |
| GitHub | 계정 1개, 리포지토리 1개 | Private도 무료 Actions 2,000분/월, Public은 무제한 |
| Cloudflare | 무료 계정 | Pages 무료 플랜(대역폭 무제한), DNS·SSL 포함 |
| Google | Search Console·AdSense용 Google 계정 | 사업용 계정 `stocktierglobal@gmail.com` 사용 |
| 결제/본인확인 | AdSense용 국내 주소·전화·세금 정보 | AdSense 승인 후 PIN 우편 수령 |

---

## 1. 도메인 구매 — `stocktierglobal.com`

### 권장: Cloudflare Registrar
1. [dash.cloudflare.com](https://dash.cloudflare.com) 로그인 → 왼쪽 **Domain Registration → Register Domains**.
2. `stocktierglobal` 검색 → `.com` 선택 → 구매(원가 판매, 마진 없음 · WHOIS 개인정보 비공개 무료).
3. 구매하면 **DNS가 Cloudflare에 자동 연결**되어 3단계(Cloudflare Pages 커스텀 도메인)가 바로 됩니다.
4. (선택) **Email Routing**은 쓰지 않아도 됩니다. 도메인 이메일이 필요하면 나중에 추가.

### 다른 등록기관(가비아·Namecheap 등)에서 구매한 경우
1. 도메인 구매 후 **네임서버(ns)** 를 Cloudflare로 이전합니다.
   - Cloudflare 대시보드 → **Add a domain** → `stocktierglobal.com` 입력(Free 플랜) → 표시되는 네임서버 2개를 등록기관의 네임서버 설정에 입력.
   - 전파까지 수십 분~24시간.
2. `www.stocktierglobal.com` 도 함께 쓰려면 Cloudflare DNS에 `www` CNAME(→ `stocktier-global.pages.dev`) 또는 Pages의 커스텀 도메인으로 등록합니다.

> 참고: `https://stocktierglobal.com` 기준으로 canonical·sitemap·OG URL이 모두 생성되어 있습니다. 도메인을 바꾸면 `stocktier/src/build_seo.py`의 `DOMAIN`, 각 정적 페이지의 canonical/OG URL을 함께 수정해야 합니다.

---

## 2. GitHub 업로드

### 2.1 리포지토리 생성
1. GitHub → **New repository** → Owner `stocktierglobal` · 이름 `stocktier` → **Public** 선택 → **Create repository** (README 추가하지 않음).
   - 실제 리포지토리: `https://github.com/stocktierglobal/stocktier` (Public — Actions 무료 무제한, Cloudflare Pages 연동 용이)

### 2.2 폴더 구조 (중요)
리포지토리 **루트에 `stocktier/` 폴더가 그대로** 올라가야 워크플로우와 경로가 맞습니다.

```
stocktier/ (GitHub: stocktierglobal/stocktier)     ← GitHub 리포지토리 루트
├── .github/
│   └── workflows/
│       └── update-stocktier.yml                   ← stocktier/.github/workflows/update-stocktier.yml 을 복사해 이 위치에
└── stocktier/
    ├── run.py
    ├── requirements.txt
    ├── DEPLOY_GUIDE.md
    ├── README.md
    ├── config/                                    ← scoring.yaml, markets/kr.yaml·us.yaml·jp.yaml·hk.yaml, universe/*.csv
    ├── src/                                       ← fetch_data.py, fetch_us.py, scoring.py, build_seo.py ...
    ├── data/                                      ← raw/, raw_us/, processed/
    └── site/                                      ← ★ Cloudflare Pages가 배포할 정적 사이트
        ├── index.html
        ├── robots.txt
        ├── sitemap.xml
        ├── assets/ (site.css, site.js)
        ├── _src/ (head.html, script.js)           ← 원본(수정 후 run.py 로 재빌드)
        ├── methodology/ glossary/ about/ privacy/ terms/ disclaimer/
        ├── kr/{ticker}/index.html                 ← 80개
        ├── us/{ticker}/index.html                 ← 181개
        ├── jp/{ticker}/index.html                 ← 50개 (예: jp/7203.T/)
        ├── hk/{ticker}/index.html                 ← 50개 (예: hk/0700.HK/)
        └── data/ (global_latest.json 등)
```

- `mini-apps/stocktier/` 는 **사이트 배포에 필요 없습니다**. 업로드에 포함하지 않아도 되고, 포함하면 `run.py`가 미니앱 사본도 함께 갱신합니다.
- GitHub 웹 업로드는 한 번에 파일 수 제한(100개)이 있으므로 **GitHub Desktop 또는 git 명령**을 사용하세요.

### 2.3 업로드 명령 (로컬 PC 또는 작업 폴더에서)
```bash
# 1) 작업 폴더에 리포지토리 구조 만들기
mkdir stocktier-repo && cd stocktier-repo
mkdir -p .github/workflows
#    - stocktier 폴더 전체를 이 위치로 복사
#    - stocktier/.github/workflows/update-stocktier.yml 을 .github/workflows/ 로 복사

# 2) git 초기화 및 첫 푸시
git init -b main
git add .
git commit -m "feat(stocktier): initial launch (KR 80 + US 37, SEO pages)"
git remote add origin https://github.com/stocktierglobal/stocktier.git
git push -u origin main
```

### 2.4 Actions 권한 설정 (자동 커밋용)
1. 리포지토리 **Settings → Actions → General → Workflow permissions**.
2. **Read and write permissions** 선택 → Save.
3. **Actions** 탭 → `Update StockTier Global (data + SEO)` 워크플로우가 Disabled면 **Enable workflow**.

---

## 3. Cloudflare Pages 연결 (빌드 없이 `stocktier/site` 정적 배포)

1. Cloudflare 대시보드 → 왼쪽 **Workers & Pages → Create → Pages → Connect to Git**.
2. GitHub 계정 연동 → `stocktierglobal/stocktier` 리포지토리 선택 → **Begin setup**.
3. 설정값:

| 항목 | 값 |
|---|---|
| Project name | `stocktier-global` (주소: `stocktier-global.pages.dev`) |
| Production branch | `main` |
| Framework preset | **None** |
| Build command | **비워 둠** (빌드 없음) |
| Build output directory | `stocktier/site` |
| Root directory | 비워 둠 |

4. **Save and Deploy** → 1~2분 뒤 `https://stocktier-global.pages.dev` 열림.
5. **Custom domains → Set up a custom domain**:
   - `stocktierglobal.com` 입력 → Cloudflare DNS 자동으로 CNAME/레코드 생성 → 활성화(보통 몇 분).
   - `www.stocktierglobal.com` 도 추가하고, **Redirect Rules**에서 `www` → 루트(301) 또는 루트 → `www` 중 하나로 통일하는 것을 권장(현재 canonical은 `https://stocktierglobal.com/`).
6. HTTPS는 자동 발급(Cloudflare Universal SSL). **Always Use HTTPS** 켜기: SSL/TLS → Edge Certificates → Always Use HTTPS ON.
7. 페이지 확인:
   - `https://stocktierglobal.com/` — 티어보드
   - `https://stocktierglobal.com/methodology/` — 방법론
   - `https://stocktierglobal.com/glossary/` — 용어사전
   - `https://stocktierglobal.com/about/`, `/privacy/`, `/terms/`, `/disclaimer/`
   - `https://stocktierglobal.com/kr/005930/` 같은 종목 페이지 → **CTA 버튼을 누르면 티어보드에서 해당 종목 카드가 바로 열림** (`/?market=kr&stock=005930` → 앱이 `market`·`stock` 쿼리를 읽음)
   - `https://stocktierglobal.com/sitemap.xml` (268 URL), `https://stocktierglobal.com/robots.txt`

> 자동 배포: `main` 브랜치에 push가 생길 때마다 Cloudflare Pages가 `stocktier/site`를 자동 재배포합니다. 매일 자동 갱신 워크플로우의 커밋·푸시도 그대로 배포로 이어집니다.

---

## 4. 매일 자동 시세 갱신 워크플로우

파일: `.github/workflows/update-stocktier.yml` (원본: `stocktier/.github/workflows/update-stocktier.yml`)

### 4.1 실행 기준 시간 (2026-12-26 확정)

| 시장 | 실행 시각 (KST) | UTC cron | 근거 |
|---|---|---|---|
| **한국 (KR)** | **평일(월~금) 18:10 KST** · 하루 1회 | `10 9 * * 1-5` | 정규장(15:30) 종료 후 투자자별 수급(외국인·기관) 확정 여유 반영 |
| **미국 (US)** | **화~토 07:30 KST** · 하루 1회 | `30 22 * * 1-5` | 서머타임(05:00 KST 마감)과 동절기(06:00 KST 마감) 및 Yahoo 종가 정산 여유 반영 |

- GitHub Actions의 cron은 항상 **UTC** 기준이며, 실제 실행은 몇 분 지연될 수 있습니다.
- 같은 기준 시간이 `stocktier/config/markets/kr.yaml`·`us.yaml`의 `update_schedule`에도 기록되어 있습니다.

### 4.2 동작 순서

1. **KR 실행**: `python3 src/fetch_data.py --force` → `python3 run.py --market kr --check`
2. **US 실행**: `python3 src/fetch_us.py --refresh` → `python3 run.py --market us --check`
   - **JP / HK 수동 갱신**: `python3 src/fetch_us.py --market jp --refresh` → `python3 run.py --market jp --check` (HK는 `hk`) — 현재 자동 워크플로에는 KR·US만 예약되어 있습니다.
3. `run.py --check`가 **ALL PASS**일 때만 `build_seo.py`가 실행되어 전체 종목 페이지·`sitemap.xml`·`robots.txt`까지 다시 생성하고, SEO 검증까지 통과해야 커밋 단계로 넘어갑니다.
4. **휴장일 처리**: 생성된 기준일(`base_date`)이 커밋된 기준일과 같으면 “새 거래일 없음”으로 판단해 작업 트리를 되돌리고 **커밋·푸시를 하지 않습니다**. 기존 최신 종가일과 데이터가 그대로 유지됩니다.
5. 새 거래일이 있으면 `stocktier/site`, `stocktier/data/processed`, `stocktier/data/raw`, `stocktier/data/raw_us`, `stocktier/config/universe/us_overrides.csv`(있으면 `mini-apps/stocktier`도)를 커밋·푸시 → Cloudflare Pages 자동 배포.
6. 언제든 수동 실행: **Actions → Update StockTier Global (data + SEO) → Run workflow** → `all` / `kr` / `us` 선택.

### 4.3 주의 사항

- `run.py --check`가 실패하면 job이 그 자리에서 멈추므로 **검증 안 된 데이터가 사이트로 배포되지 않습니다.** Actions 로그에서 `[FAIL]` 항목을 확인하고 재실행하세요.
- 외부 데이터 소스(네이버 증권·Yahoo Finance)가 일시적으로 응답하지 않으면 수집 단계가 실패할 수 있습니다. 몇 분 뒤 **Re-run jobs** 하면 됩니다.
- Actions 무료 한도: Private 리포지토리 월 2,000분. 이 워크플로우는 실행당 약 5~10분(US 수집 포함)이면 충분합니다.
- 기준일은 이제 설정 파일의 고정값이 아니라 **실제 최신 봉 거래일에서 자동 계산**됩니다(`run.py`).

---

## 5. Google Search Console — `sitemap.xml` 제출

1. [search.google.com/search-console](https://search.google.com/search-console) → **속성 추가**.
2. **도메인** 속성 선택 → `stocktierglobal.com` 입력 → 표시되는 **TXT 레코드**를 Cloudflare DNS(DNS → Records → Add record → TXT, Name `@`)에 추가 → **확인**.
   - DNS 접근이 어렵다면 **URL 접두어** 속성으로 `https://stocktierglobal.com/` 을 추가하고 HTML 태그/파일 확인 방법을 써도 됩니다.
3. 속성 확인 후 왼쪽 **Sitemaps** → `sitemap.xml` 입력 → **제출** → 상태 “성공” 확인(URL 368개: 홈 1 + 가이드·정책 6 + 종목 361).
4. **URL 검사**로 대표 URL 4~5개를 색인 요청: `/`, `/methodology/`, `/glossary/`, `/kr/005930/`, `/us/AMZN/`.
5. **robots.txt** 확인: 도구에서 `robots.txt` 검사 → `Sitemap: https://stocktierglobal.com/sitemap.xml` 인식 확인.
6. 첫 색인까지 보통 며칠~2주. 워크플로우가 매일 `lastmod`를 갱신하므로 새 거래일마다 재크롤링됩니다.
7. (권장) Google Analytics·Cloudflare Web Analytics는 별도로 붙이지 않아도 됩니다. 사이트 자체 방문자 통계는 `api/stats`(미니앱 백엔드) 또는 기기 내 집계로 동작합니다.

---

## 6. Google AdSense 신청 체크리스트

### 6.1 신청 전 — 승인에 필요한 기반 (모두 완료된 상태)

- [x] **고유 콘텐츠 페이지 6종** (한/영 전환): 산출 방법론 `/methodology/`, 지표 용어사전 `/glossary/`, 소개 `/about/`, 개인정보처리방침 `/privacy/`, 이용약관 `/terms/`, 투자 유의·면책 `/disclaimer/`
- [x] **361개 종목 랜딩 페이지**: 고유 `<title>`·`meta description`·Open Graph·canonical, JS 없이 읽히는 점수·등급·지지/저항/이탈 참고선·4대 핵심 포인트
- [x] **`sitemap.xml`(268 URL) + `robots.txt`** — Search Console 제출 및 색인 진행
- [x] **모든 페이지 푸터/상단 내비게이션**으로 정책·가이드 페이지 접근 가능
- [x] **개인정보처리방침에 쿠키·방문 통계·Google AdSense 제3자 광고 고지** 및 맞춤형 광고 거부 방법 안내
- [x] **모바일 대응·다크 테마 통일·HTTPS** (Cloudflare 자동)
- [x] 사이트가 **`https://stocktierglobal.com`** 에서 정상 접속(리다이렉트 오류 없음)
- [ ] **소유권 확인 코드/ads.txt 준비** — AdSense가 안내하는 값으로 추가(아래 6.2)

### 6.2 신청 절차

1. [ads.google.com](https://ads.google.com) → **시작하기** → 사이트 URL에 `stocktierglobal.com` 입력.
2. **사이트 소유권 확인** — AdSense가 주는 방법 중 하나를 선택:
   - **사이트 코드(권장)**: `<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXX" crossorigin="anonymous"></script>` 를 모든 페이지 `<head>`에 넣기.
     - 메인 앱: `stocktier/site/_src/head.html`의 `</head>` 앞에 추가 → `python3 stocktier/run.py --market kr` 로 재빌드(또는 `--market all`).
     - 정적 가이드/종목 페이지: `build_seo.py`의 공통 `<head>` 템플릿과 6개 가이드 페이지 `<head>`에도 같은 스크립트를 추가해야 전체 페이지에 적용됩니다.
   - **ads.txt 스니펫**: 승인 전후로 안내되는 `google.com, pub-XXXXXXXX, DIRECT, f08c47fec0942fa0` 한 줄을 `stocktier/site/ads.txt` 파일로 저장 → `https://stocktierglobal.com/ads.txt` 에 게시.
   - AdSense 대시보드의 **사이트 → 소유권 확인** 버튼을 눌러 확인 완료.
3. **결제·세금·본인 확인 정보 입력**: 국가/통화(KRW), 이름·주소(국내 주소)·전화번호, 세금 정보(사업자 아님 → 개인), PIN 우편 수령 주소.
4. **검토 시작** → 보통 1~2주(길면 수개월). 결과는 이메일로 통지됩니다.

### 6.3 승인 거절 시 자주 나는 사유와 대응

| 사유 | 대응 |
|---|---|
| 콘텐츠 부족 / 가치 낮음 | 가이드 페이지 분량·고유성 유지, 종목 페이지 텍스트가 자동 생성 요약 이상으로 충실한지 확인(이미 261개 랜딩에 요약·참고선·축 점수 포함) |
| 정책 위반(불법·도박·성인·허위) | 커뮤니티 댓글 모니터링, 금지 행위 규정(`/terms/`) 준수 |
| 소유권 미확인 | AdSense 사이트 코드가 **모든 페이지**에 있는지, `ads.txt`가 루트에서 200으로 열리는지 확인 |
| 사이트 접속 불가/크롤링 차단 | Cloudflare Pages 상태·SSL·`robots.txt` 확인, Search Console 색인 오류 해결 |
| 방문자·콘텐츠 신뢰도 | Search Console 색인 후 2~4주 자연 유입이 생긴 뒤 재신청(거절 후 즉시 재신청은 비효율) |

### 6.4 승인 후 광고 게재

1. AdSense → **광고 → 광고 단위별** 에서 단위 생성 → 코드 복사.
2. 배치 위치 예: 메인 티어보드의 보드 상단/하단, 종목 상세 커뮤니티 아래, 정적 가이드 본문 중간. `stocktier/site/_src/head.html`(메인)과 `build_seo.py`·가이드 페이지(정적)에 코드 삽입 후 재빌드.
3. `stocktier/site/ads.txt`가 있다면 승인된 `pub-` ID로 최종 확인.
4. 광고와 점수·등급은 독립적이며(약관·면책에 명시), 광고 위치가 콘텐츠를 가리지 않게 합니다.

---

## 7. 배포 후 최종 확인 목록

- [ ] `https://stocktierglobal.com/` 메인 티어보드 정상, 국가(KR/US)·언어(KO/EN) 전환 정상
- [ ] 푸터의 6개 안내 링크(산출 방법론·지표 용어사전·소개·개인정보처리방침·이용약관·투자 유의·면책) 모두 열림
- [ ] 정적 페이지 KO/EN 전환, 모바일 표 레이아웃 정상
- [ ] 종목 페이지 예: `/kr/018260/`, `/us/AMZN/` → CTA 클릭 시 티어보드 해당 종목 상세가 바로 열림
- [ ] `sitemap.xml` 268 URL, `robots.txt` Sitemap 지정, Search Console 제출 완료
- [ ] Actions 수동 실행(workflow_dispatch) 1회 성공 → 휴장일에는 커밋이 생기지 않음
- [ ] Cloudflare Pages 최신 배포가 `main` 최신 커밋과 일치

---

## 8. 문제 해결 (Troubleshooting)

| 증상 | 확인 |
|---|---|
| Actions에서 push 권한 오류 | Settings → Actions → General → Workflow permissions = **Read and write** |
| 예약 실행이 안 됨 | Actions 탭에서 워크플로우 Enabled 여부, cron은 UTC 기준인지 확인. Private 리포의 일정 실행은 장기 미사용 시 비활성화될 수 있어 수동 실행으로 깨우기 |
| `--check` 실패 | 로그의 `[FAIL]` 항목 확인(기준일 불일치·일시 미수집 등). 다음 거래일 재실행 또는 `fetch` 재시도 |
| Yahoo/네이버 수집 오류 | 일시적 차단·레이트리밋. 몇 분 뒤 Re-run. `fetch_us.py --refresh`는 차트·펀더멘털을 새로 받음 |
| Cloudflare Pages 404 | Build output directory가 `stocktier/site`인지, Root directory를 비웠는지 확인 |
| 커스텀 도메인 연결 안 됨 | Cloudflare DNS에 레코드가 생겼는지, SSL/TLS 모드가 Full(자동)인지 확인 |
| 사이트가 이전 데이터 | Cloudflare Pages Deployments에서 최신 커밋 배포 상태 확인, Actions 커밋·푸시 성공 여부 확인 |
| SEO 페이지가 안 바뀜 | `build_seo.py`는 `run.py --check` 통과 후에만 실행됨. 단독 실행은 `python3 stocktier/src/build_seo.py` |
