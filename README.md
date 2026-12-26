# Stocktier Global — Global Quantitative Stock Tier Board

10개 시장 618종목(US 181 · KR 80 · JP 51 · HK/China 50 · TW 50 · IN 49 · CA 36 · AU 36 · EU 50 · ID 35)을 매일 같은 정량 규칙으로 평가해 **S · A · B · C** 티어와 근거 지표로 정리하는 무료 데일리 티어보드입니다. UI는 5개국어(EN · KO · JA · ZH · ID)를 제공합니다.

- **사이트**: https://stocktierglobal.com (정적 배포: Cloudflare Pages, 출력 폴더 `stocktier/site`)
- **운영**: 희맨(Hee-Man) · Stocktier Global
- **문의**: [stocktierglobal@gmail.com](mailto:stocktierglobal@gmail.com)

> 본 서비스의 모든 점수·등급·참고선은 공개 시세 기반 정량 계산 참고치이며 매매 추천·투자 자문이 아닙니다.

## 리포지토리 구조

```
.
├── .github/workflows/update-stocktier.yml   # 매일 자동 데이터 갱신 + 스코어링 + SEO 빌드/커밋
└── stocktier/                               # 파이프라인 + 사이트 전체
    ├── run.py                               # python3 stocktier/run.py --market all --check
    ├── config/                              # scoring.yaml, markets/, universe/
    ├── src/                                 # fetch_data.py, fetch_us.py, scoring.py, build_site.py, build_seo.py ...
    ├── data/                                # raw/ (KR), raw_us/ (US), processed/
    ├── site/                                # ★ 배포되는 정적 사이트 (홈, 종목 117, 가이드·정책 6, data/)
    ├── requirements.txt                     # PyYAML
    ├── README.md                            # 상세 스코어링·데이터 파이프라인 문서
    └── DEPLOY_GUIDE.md                      # 도메인 · GitHub · Cloudflare Pages · Search Console · AdSense 체크리스트
```

## 자동 갱신

GitHub Actions(`.github/workflows/update-stocktier.yml`)가 매일 자동으로 시세를 수집하고 스코어링·검증·정적 페이지 빌드 후 커밋합니다. cron은 UTC 기준입니다.

| 시장 | 실행 시각 (KST) | cron (UTC) | 동작 |
|---|---|---|---|
| 대만 (TW) | 평일 15:00 | `0 6 * * 1-5` | `src/fetch_us.py --market tw --refresh` → `run.py --market tw --check` |
| 호주 (AU) | 평일 15:10 | `10 6 * * 1-5` | `src/fetch_us.py --market au --refresh` → `run.py --market au --check` |
| 일본 (JP) | 평일 16:10 | `10 7 * * 1-5` | `src/fetch_us.py --market jp --refresh` → `run.py --market jp --check` |
| 인도네시아 (ID) | 평일 17:00 | `0 8 * * 1-5` | `src/fetch_us.py --market id --refresh` → `run.py --market id --check` |
| 홍콩/중국 (HK) | 평일 17:40 | `40 8 * * 1-5` | `src/fetch_us.py --market hk --refresh` → `run.py --market hk --check` |
| 인도 (IN) | 평일 18:00 | `0 9 * * 1-5` | `src/fetch_us.py --market in --refresh` → `run.py --market in --check` |
| 한국 (KR) | 평일 18:10 | `10 9 * * 1-5` | `src/fetch_data.py --force` → `run.py --market kr --check` |
| 미국 (US) | 화~토 07:30 | `30 22 * * 1-5` | `src/fetch_us.py --refresh` → `run.py --market us --check` |
| 캐나다 (CA) | 화~토 08:10 | `10 23 * * 1-5` | `src/fetch_us.py --market ca --refresh` → `run.py --market ca --check` |
| 유럽 (EU) | 화~토 08:20 | `20 23 * * 1-5` | `src/fetch_us.py --market eu --refresh` → `run.py --market eu --check` |

- `--check`가 **ALL PASS**일 때만 `build_seo.py`(종목 페이지 117개·`sitemap.xml`·`robots.txt`)까지 통과한 결과가 커밋됩니다.
- 휴장일(새 거래일 없음)에는 기존 최신 종가일을 유지하고 커밋을 만들지 않습니다.
- 수동 실행: **Actions → Update Stocktier Global (data + SEO) → Run workflow** (`all` / `kr` / `us`).

## 로컬 실행

```bash
pip install -r stocktier/requirements.txt
python3 stocktier/run.py --market all --check
```

## 배포 (Cloudflare Workers + D1)

| 항목 | 값 |
|---|---|
| Repository | `stocktierglobal/stocktier` |
| Production branch | `main` |
| 배포 | Cloudflare Workers Builds (`npx wrangler deploy`, 설정 `wrangler.jsonc`) |
| Worker | `worker.js` — `/api/*`는 D1 백엔드, 그 밖의 요청은 `ASSETS` 정적 자산으로 전달 |
| 정적 사이트 | `stocktier/site` (`assets.directory`) |
| D1 데이터베이스 | `stocktier-db` (binding `DB`) |
| Custom domain | `stocktierglobal.com` |

- `worker.js` API: `/api/stats` · `/api/community` · `/api/auth` · `/api/vote` · `/api/comment` · `/api/comment/edit` · `/api/comment/delete` · `/api/account/delete` · `/api/load`.
- 첫 API 요청에 D1 스키마가 자동 생성(`ensureSchema`)되므로 수동 SQL은 필요 없습니다.
- 미니앱용 Flask 백엔드(`mini-apps/stocktier/app.py`)와 같은 API 규약을 사용합니다.

도메인 구매·Search Console·AdSense 절차는 [`stocktier/DEPLOY_GUIDE.md`](stocktier/DEPLOY_GUIDE.md)를 참고하세요.
스코어링 규칙·데이터 파이프라인 상세는 [`stocktier/README.md`](stocktier/README.md)에 있습니다.
