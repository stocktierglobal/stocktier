#!/usr/bin/env python3
"""Stocktier ETF 정적 사이트 빌더 — /etf/ · /etf/us/{TICKER}/ · /etf/kr/{CODE}/ · /etf/track-record/.

  python3 etf_build.py            # 빌드 + 검증
입력: site/etf/data/us_latest.json · kr_latest.json · track_record.json
출력: site/etf/index.html · site/etf/{us,kr}/{ticker}/index.html (350) · site/etf/track-record/index.html · site/etf/data/etf_pages.json
"""
from __future__ import annotations

import datetime as dt
import html as H
import json
import math
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import etf_universe as U  # noqa: E402

SITE = os.path.join(ROOT, "site")
ETF = os.path.join(SITE, "etf")
DATA = os.path.join(ETF, "data")
DOMAIN = "https://stocktierglobal.com"
GA4 = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-6FMZCMGSNY"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-6FMZCMGSNY');
</script>"""
LANGS = ("ko", "en", "ja", "zh", "id")


def esc(s):
    return H.escape(str("" if s is None else s), quote=True)


def _load(p, default=None):
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 정적 페이지용 5개국어 문구
# ---------------------------------------------------------------------------
PY = {
    "nav_board": {"ko": "ETF 티어", "en": "ETF Tiers", "ja": "ETFティア", "zh": "ETF分级", "id": "Tieri ETF"},
    "nav_track": {"ko": "성적표", "en": "Track Record", "ja": "実績", "zh": "战绩", "id": "Rekam Jejak"},
    "nav_main": {"ko": "본 사이트 ↗", "en": "Main site ↗", "ja": "本サイト ↗", "zh": "主站 ↗", "id": "Situs utama ↗"},
    "back": {"ko": "ETF 티어보드", "en": "ETF tier board", "ja": "ETFティアボード", "zh": "ETF分级看板", "id": "Papan tieri ETF"},
    "asof": {"ko": "기준일 {d}", "en": "As of {d}", "ja": "基準日 {d}", "zh": "基准日 {d}", "id": "Per {d}"},
    "sec_unified": {"ko": "5대 통합 점수", "en": "Five unified scores", "ja": "5大統合スコア", "zh": "五大综合评分", "id": "Lima skor terpadu"},
    "sec_unified_note": {"ko": "TrendFlow 95% + 보조 3축 5%", "en": "TrendFlow 95% + 3 auxiliary axes 5%", "ja": "TrendFlow 95% + 補助3軸 5%", "zh": "TrendFlow 95% + 辅助3轴 5%", "id": "TrendFlow 95% + 3 sumbu tambahan 5%"},
    "sec_points": {"ko": "핵심 포인트", "en": "Key points", "ja": "主なポイント", "zh": "核心要点", "id": "Poin utama"},
    "sec_metrics": {"ko": "주요 지표", "en": "Key metrics", "ja": "主要指標", "zh": "主要指标", "id": "Metrik utama"},
    "sec_related": {"ko": "같은 자산군 상위 ETF", "en": "Top ETFs in the same asset class", "ja": "同じ資産クラスの上位ETF", "zh": "同资产类别领先ETF", "id": "ETF teratas di kelas aset sama"},
    "sec_basis": {"ko": "산출 근거", "en": "How it is calculated", "ja": "算出根拠", "zh": "计算依据", "id": "Dasar perhitungan"},
    "u_trend": {"ko": "장기 추세 위치", "en": "Long-term trend position", "ja": "長期トレンド位置", "zh": "长期趋势位置", "id": "Posisi tren jangka panjang"},
    "u_trend_sub": {"ko": "200일선 · 250일 위치 · 50>200", "en": "200D MA · 250D range · 50>200", "ja": "200日線 · 250日位置 · 50>200", "zh": "200日线 · 250日区间位置 · 50>200", "id": "MA 200 hari · rentang 250 hari · 50>200"},
    "u_flow": {"ko": "거래량·대금 흐름", "en": "Volume & turnover flow", "ja": "出来高・売買代金の流れ", "zh": "成交量·成交额流向", "id": "Arus volume & nilai transaksi"},
    "u_flow_sub": {"ko": "5/20일 거래량 · 거래대금 추세 · 당일 거래량", "en": "5d/20d volume · turnover trend · today's volume", "ja": "5/20日出来高 · 売買代金トレンド · 当日出来高", "zh": "5/20日成交量 · 成交额趋势 · 当日成交量", "id": "Volume 5/20 hari · tren nilai · volume hari ini"},
    "u_rs": {"ko": "상대강도 (지수 대비)", "en": "Relative strength (vs index)", "ja": "相対強度（指数比）", "zh": "相对强度（对比指数）", "id": "Kekuatan relatif (vs indeks)"},
    "u_rs_sub": {"ko": "지수 대비 10일 {a}%p · 20일 {b}%p", "en": "vs index 10d {a}pp · 20d {b}pp", "ja": "指数比 10日 {a}%p · 20日 {b}%p", "zh": "对比指数 10日 {a}%p · 20日 {b}%p", "id": "vs indeks 10h {a}%p · 20h {b}%p"},
    "u_mom": {"ko": "모멘텀 (RSI·추세)", "en": "Momentum (RSI·trend)", "ja": "モメンタム（RSI・トレンド）", "zh": "动量（RSI·趋势）", "id": "Momentum (RSI·tren)"},
    "u_mom_sub": {"ko": "RSI(14) {rsi}", "en": "RSI(14) {rsi}", "ja": "RSI(14) {rsi}", "zh": "RSI(14) {rsi}", "id": "RSI(14) {rsi}"},
    "u_val": {"ko": "가치 (보수율·배당률)", "en": "Value (fee · dividend)", "ja": "バリュー（信託報酬・配当）", "zh": "估值（费率·股息率）", "id": "Valuasi (rasio biaya·dividen)"},
    "u_val_sub": {"ko": "보수율 {fee} · 배당률 {dy}", "en": "Expense ratio {fee} · dividend yield {dy}", "ja": "信託報酬 {fee} · 配当利回り {dy}", "zh": "费率 {fee} · 股息率 {dy}", "id": "Rasio biaya {fee} · imbal hasil {dy}"},
    "m_fee": {"ko": "보수율", "en": "Expense ratio", "ja": "信託報酬", "zh": "费率", "id": "Rasio biaya"},
    "m_div": {"ko": "배당률", "en": "Dividend yield", "ja": "配当利回り", "zh": "股息率", "id": "Imbal hasil dividen"},
    "m_aum": {"ko": "순자산", "en": "Net assets", "ja": "純資産", "zh": "净资产", "id": "Aset bersih"},
    "m_pos250": {"ko": "250일 범위 위치", "en": "250D range position", "ja": "250日レンジ内位置", "zh": "250日区间位置", "id": "Posisi rentang 250 hari"},
    "m_rsi": {"ko": "RSI(14)", "en": "RSI(14)", "ja": "RSI(14)", "zh": "RSI(14)", "id": "RSI(14)"},
    "m_atr": {"ko": "ATR(14)", "en": "ATR(14)", "ja": "ATR(14)", "zh": "ATR(14)", "id": "ATR(14)"},
    "m_volratio": {"ko": "거래량 비율", "en": "Volume ratio", "ja": "出来高比率", "zh": "成交量比", "id": "Rasio volume"},
    "m_ma200": {"ko": "200일선", "en": "200D MA", "ja": "200日線", "zh": "200日线", "id": "MA 200 hari"},
    "m_of20": {"ko": "20일 평균 대비", "en": "vs 20D average", "ja": "20日平均比", "zh": "相对20日均量", "id": "vs rata-rata 20 hari"},
    "m_above": {"ko": "200일선 위", "en": "above 200D", "ja": "200日線上", "zh": "200日线上方", "id": "di atas 200 hari"},
    "m_below": {"ko": "200일선 아래", "en": "below 200D", "ja": "200日線下", "zh": "200日线下方", "id": "di bawah 200 hari"},
    "abv_above": {"ko": "위", "en": "above", "ja": "上", "zh": "上方", "id": "di atas"},
    "abv_below": {"ko": "아래", "en": "below", "ja": "下", "zh": "下方", "id": "di bawah"},
    "rb_title": {"ko": "참고 구간", "en": "Reference range", "ja": "参考レンジ", "zh": "参考区间", "id": "Rentang referensi"},
    "rb_kick": {"ko": "REFERENCE RANGE", "en": "REFERENCE RANGE", "ja": "REFERENCE RANGE", "zh": "REFERENCE RANGE", "id": "REFERENCE RANGE"},
    "rb_note": {"ko": "±2×ATR(14)% · 표시용", "en": "±2×ATR(14)% · visual only", "ja": "±2×ATR(14)% · 表示用", "zh": "±2×ATR(14)% · 仅作参考", "id": "±2×ATR(14)% · visual saja"},
    "rb_exit": {"ko": "하방 이탈", "en": "Exit", "ja": "下値離脱", "zh": "下行离场", "id": "Exit"},
    "rb_sup": {"ko": "지지 참고대", "en": "Support zone", "ja": "サポート参考帯", "zh": "支撑参考区", "id": "Zona support"},
    "rb_now": {"ko": "현재가", "en": "Now", "ja": "現在値", "zh": "现价", "id": "Harga"},
    "rb_res": {"ko": "상단 저항", "en": "Resistance", "ja": "上値抵抗", "zh": "上方阻力", "id": "Resistance"},
    "rb_base": {"ko": "기준", "en": "Base", "ja": "基準", "zh": "基准", "id": "Dasar"},
    "rb_avg": {"ko": "평균 {v}", "en": "Avg {v}", "ja": "平均 {v}", "zh": "均值 {v}", "id": "Rata-rata {v}"},
    "rb_info": {"ko": "하방 이탈·상단 저항 = 종가 ±clip(2×ATR(14)%, 2%, 12%) · 지지 참고대 = 20일 최저 ~ 볼린저 하단. 레인지 바는 표시용 참고선이며 성적표 정산에는 쓰지 않습니다.",
                "en": "Exit / resistance = close ± clip(2×ATR(14)%, 2%, 12%) · support zone = 20-day low to lower Bollinger band. The range bar is a visual reference only and is not used to settle the track record.",
                "ja": "下値離脱・上値抵抗 = 終値 ±clip(2×ATR(14)%, 2%, 12%) · サポート参考帯 = 20日安値〜ボリンジャー下限。レンジバーは表示用の参考線で、実績の精算には使いません。",
                "zh": "下行离场·上方阻力 = 收盘价 ±clip(2×ATR(14)%, 2%, 12%) · 支撑参考区 = 20日最低价至布林带下轨。区间条仅为展示参考，不用于战绩结算。",
                "id": "Exit / resistance = penutupan ± clip(2×ATR(14)%, 2%, 12%) · zona support = terendah 20 hari hingga lower Bollinger. Bilah rentang hanya referensi visual dan tidak dipakai untuk penyelesaian rekam jejak."},
    "save_png": {"ko": "스코어카드 PNG 저장", "en": "Save scorecard PNG", "ja": "スコアカードPNG保存", "zh": "保存记分卡PNG", "id": "Simpan PNG kartu skor"},
    "share_x": {"ko": "X에 공유", "en": "Share on X", "ja": "Xでシェア", "zh": "分享到X", "id": "Bagikan di X"},
    "copy_link": {"ko": "링크 복사", "en": "Copy link", "ja": "リンクをコピー", "zh": "复制链接", "id": "Salin tautan"},
    "nl_eyebrow": {"ko": "STOCKTIER DAILY", "en": "STOCKTIER DAILY", "ja": "STOCKTIER DAILY", "zh": "STOCKTIER DAILY", "id": "STOCKTIER DAILY"},
    "nl_title": {"ko": "매일 아침 ETF 티어를 메일로", "en": "ETF tiers in your inbox every morning", "ja": "毎朝、ETFティアをメールで", "zh": "每天早上把ETF分级发到邮箱", "id": "Tieri ETF di email setiap pagi"},
    "nl_desc": {"ko": "S등급 상향·하향과 자산군별 상위 ETF 요약을 무료로 보내드립니다.", "en": "Free daily digest of tier upgrades, downgrades and top ETFs by asset class.", "ja": "Sティアの昇格・降格と資産クラス別トップETFを無料でお届けします。", "zh": "免费发送S级升降级与各资产类别领先ETF摘要。", "id": "Ringkasan gratis kenaikan/penurunan tieri dan ETF teratas per kelas aset."},
    "nl_btn": {"ko": "무료 구독", "en": "Subscribe free", "ja": "無料購読", "zh": "免费订阅", "id": "Langganan gratis"},
    "nl_ph": {"ko": "이메일 주소", "en": "Email address", "ja": "メールアドレス", "zh": "邮箱地址", "id": "Alamat email"},
    "nl_note": {"ko": "Buttondown으로 발송하며 언제든 구독을 해지할 수 있습니다.", "en": "Delivered via Buttondown. Unsubscribe at any time.", "ja": "Buttondownで配信します。いつでも解除できます。", "zh": "通过Buttondown发送，可随时退订。", "id": "Dikirim via Buttondown. Berhenti berlangganan kapan saja."},
    "disclaimer": {"ko": "모든 점수·등급·참고선은 공개 시세 기반의 정량 참고치이며 매매 추천·투자 자문이 아닙니다. ETF 등급은 자산군 내 상대 위치이고 과거 성과가 미래 수익을 보장하지 않습니다. 레버리지·인버스 ETF는 변동성 감쇠로 장기 보유 시 손실이 커질 수 있습니다.",
                   "en": "All scores, tiers and reference lines are quantitative references based on public price data, not trading recommendations or investment advice. ETF tiers are relative positions inside an asset class and past results do not guarantee future returns. Leveraged and inverse ETFs can suffer large losses from volatility decay.",
                   "ja": "すべてのスコア・ティア・参考線は公開相場に基づく定量参考値であり、売買推奨・投資助言ではありません。ETFティアは資産クラス内の相対位置であり、過去の成果は将来の利益を保証しません。レバレッジ・インバースETFは変動性減価により長期保有で損失が拡大することがあります。",
                   "zh": "本页所有分数、分级与参考线均为基于公开行情的量化参考，不构成买卖建议或投资咨询。ETF分级是资产类别内的相对位置，过往表现不代表未来收益。杠杆及反向ETF可能因波动损耗在长期持有时扩大损失。",
                   "id": "Semua skor, tieri, dan garis referensi adalah acuan kuantitatif berbasis data harga publik, bukan rekomendasi jual-beli atau nasihat investasi. Tieri ETF adalah posisi relatif dalam kelas aset dan kinerja masa lalu tidak menjamin hasil di masa depan. ETF leverage dan inverse dapat merugi besar akibat peluruhan volatilitas."},
    "foot_data": {"ko": "데이터: Yahoo Finance 일봉 · Yahoo info (US 보수율·배당률) · Naver 통합 API (KR totalFee·dividendYieldTtm)",
                  "en": "Data: Yahoo Finance daily bars · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)",
                  "ja": "データ: Yahoo Finance 日足 · Yahoo info (US netExpenseRatio・dividendYield) · Naver統合API (KR totalFee・dividendYieldTtm)",
                  "zh": "数据: Yahoo Finance 日线 · Yahoo info (US netExpenseRatio·dividendYield) · Naver 综合API (KR totalFee·dividendYieldTtm)",
                  "id": "Data: Yahoo Finance harian · Yahoo info (US netExpenseRatio & dividendYield) · Naver integration API (KR totalFee & dividendYieldTtm)"},
    "basis_text": {"ko": "v8 TrendFlow 변형 A(95:5): 장기 추세 3지표(200일선 위 · 250일 고저 위치 · 50>200)와 거래량·대금 3지표(5/20일 거래량 비 · 거래대금 추세 · 당일 거래량 비)의 z점수 평균을 100·sigmoid(2.2·z̄)로 점수화하고(200일선 아래 & 250일 위치 30~60%면 −8), 보조 3축(지수 대비 상대강도 · RSI 모멘텀 · 보수율·배당률 가치)을 5% 섞습니다. 등급 경계는 자산군별 Train 분위수로 고정했고, 레버리지·인버스는 최대 B등급입니다. 거래량 3지표는 그룹 일별 중앙값으로 정규화합니다.",
                   "en": "v8 TrendFlow variant A (95:5): the mean z-score of three long-term trend features (above 200D MA · position in the 250D range · 50>200) and three volume/turnover features (5d/20d volume ratio · turnover trend · today's volume ratio) is mapped by 100·sigmoid(2.2·z̄), −8 below the 200D MA in the 30–60% zone, plus 5% auxiliary (relative strength vs index, RSI momentum, fee/dividend value). Tier cut-offs are frozen per asset class from the training period; leveraged and inverse ETFs are capped at tier B. The three volume features are normalised by the group's daily median.",
                   "ja": "v8 TrendFlow 変形A(95:5)：長期トレンド3指標（200日線上・250日高安位置・50>200）と出来高・売買代金3指標（5/20日出来高比・売買代金トレンド・当日出来高比）のzスコア平均を 100·sigmoid(2.2·z̄) で採点し（200日線下かつ250日位置30〜60%は−8）、補助3軸（指数比相対強度・RSIモメンタム・信託報酬・配当のバリュー）を5%混ぜます。ティア境界は資産クラス別の訓練分位で固定、レバレッジ・インバースは上限Bです。出来高3指標はグループの日次中央値で正規化します。",
                   "zh": "v8 TrendFlow 变体A(95:5)：三大长期趋势指标（200日线上方·250日高低位置·50>200）与三大成交量·成交额指标（5/20日量比·成交额趋势·当日量比）的z分均值经 100·sigmoid(2.2·z̄) 映射（200日线下方且250日位置30~60%扣−8），再混入5%辅助三轴（相对指数强度·RSI动量·费率与股息估值）。分级边界按资产类别训练期分位数固定，杠杆与反向ETF最高B级。三个成交量指标按组内当日中位数归一。",
                   "id": "v8 TrendFlow varian A (95:5): rata-rata z dari tiga fitur tren jangka panjang (di atas MA 200 · posisi rentang 250 hari · 50>200) dan tiga fitur volume/nilai (rasio volume 5/20 hari · tren nilai transaksi · rasio volume hari ini) dipetakan dengan 100·sigmoid(2.2·z̄), −8 saat di bawah MA 200 di zona 30–60%, ditambah 5% tambahan (kekuatan relatif, momentum RSI, valuasi biaya/dividen). Batas tieri dibekukan per kelas aset dari periode latih; ETF leverage & inverse dibatasi tieri B. Tiga fitur volume dinormalkan dengan median harian grup."},
    # 핵심 포인트 템플릿
    "p_tier": {"ko": "{group} {gn}종목 중 {grank}위(상위 {pct}%) · v8 TrendFlow 95:5 통합 점수 {score}점 → {grade}티어.",
               "en": "Ranks #{grank} of {gn} in {group} (top {pct}%) · v8 TrendFlow 95:5 score {score} → {grade} tier.",
               "ja": "{group} {gn}銘柄中 {grank}位（上位{pct}%）· v8 TrendFlow 95:5 スコア {score}点 → {grade}ティア。",
               "zh": "{group} {gn}只中第{grank}位（前{pct}%）· v8 TrendFlow 95:5 综合分 {score} → {grade}级。",
               "id": "Peringkat #{grank} dari {gn} di {group} (top {pct}%) · skor v8 TrendFlow 95:5 {score} → tieri {grade}."},
    "p_trend": {"ko": "장기 추세: 종가가 200일선 {abv} · 250일 고저 범위의 {pos}% 위치 · 50일선이 200일선 {a50txt} → 추세 점수 {trend}.",
                "en": "Long-term trend: close {abv} the 200-day MA · {pos}% of the 250-day range · 50-day MA {a50txt} the 200-day MA → trend score {trend}.",
                "ja": "長期トレンド：終値は200日線の{abv}・250日高安レンジの{pos}%位置・50日線は200日線の{a50txt} → トレンドスコア {trend}。",
                "zh": "长期趋势：收盘价位于200日线{abv} · 250日区间{pos}%位置 · 50日线位于200日线{a50txt} → 趋势分 {trend}。",
                "id": "Tren jangka panjang: penutupan {abv} MA 200 hari · posisi {pos}% rentang 250 hari · MA 50 {a50txt} MA 200 → skor tren {trend}."},
    "p_flow": {"ko": "거래량·대금 흐름: 5/20일 거래량 비 {vr5} · 거래대금 추세 {tvt} · 당일 거래량 비 {dayvol} (그룹 일별 중앙값 대비) → 흐름 점수 {flow}.",
               "en": "Volume & turnover flow: 5d/20d volume ratio {vr5} · turnover trend {tvt} · today's volume ratio {dayvol} (vs the group median) → flow score {flow}.",
               "ja": "出来高・売買代金の流れ：5/20日出来高比 {vr5}・売買代金トレンド {tvt}・当日出来高比 {dayvol}（グループ中央値比）→ 流れスコア {flow}。",
               "zh": "成交量·成交额流向：5/20日量比 {vr5} · 成交额趋势 {tvt} · 当日量比 {dayvol}（相对组内中位数）→ 流向分 {flow}。",
               "id": "Arus volume & nilai: rasio volume 5/20 hari {vr5} · tren nilai {tvt} · rasio volume hari ini {dayvol} (vs median grup) → skor arus {flow}."},
    "p_rs": {"ko": "지수({bench}) 대비 10일 {ex10}%p · 20일 {ex20}%p · RSI(14) {rsi} → 상대강도 {rs} · 모멘텀 {mom}.",
             "en": "Versus {bench}: 10-day {ex10}pp · 20-day {ex20}pp · RSI(14) {rsi} → relative strength {rs} · momentum {mom}.",
             "ja": "指数({bench})比 10日 {ex10}%p・20日 {ex20}%p・RSI(14) {rsi} → 相対強度 {rs}・モメンタム {mom}。",
             "zh": "对比{bench}：10日 {ex10}%p · 20日 {ex20}%p · RSI(14) {rsi} → 相对强度 {rs} · 动量 {mom}。",
             "id": "Vs {bench}: 10 hari {ex10}%p · 20 hari {ex20}%p · RSI(14) {rsi} → kekuatan relatif {rs} · momentum {mom}."},
    "p_val": {"ko": "보수율 {fee} · 배당률 {dy} → 가치 점수 {val} (같은 자산군 내 보수율·배당률 순위).",
              "en": "Expense ratio {fee} · dividend yield {dy} → value score {val} (fee & yield rank within the asset class).",
              "ja": "信託報酬 {fee}・配当利回り {dy} → バリュースコア {val}（同資産クラス内の報酬・配当順位）。",
              "zh": "费率 {fee} · 股息率 {dy} → 估值分 {val}（同资产类别内费率与股息排名）。",
              "id": "Rasio biaya {fee} · imbal hasil {dy} → skor valuasi {val} (peringkat biaya & dividen di kelas aset)."},
    "p_range": {"ko": "참고 범위: 하방 이탈 {low} ~ 상단 저항 {high} (±{band}%, 2×ATR 기준) · 지지 참고대 {slo}~{shi} (20일 최저~볼린저 하단).",
                "en": "Reference range: exit {low} — resistance {high} (±{band}%, 2×ATR) · support zone {slo}–{shi} (20-day low to lower Bollinger).",
                "ja": "参考レンジ：下値離脱 {low}〜上値抵抗 {high}（±{band}%, 2×ATR）・サポート参考帯 {slo}〜{shi}（20日安値〜ボリンジャー下限）。",
                "zh": "参考区间：下行离场 {low} ~ 上方阻力 {high}（±{band}%, 2×ATR）· 支撑参考区 {slo}~{shi}（20日最低至布林带下轨）。",
                "id": "Rentang referensi: exit {low} — resistance {high} (±{band}%, 2×ATR) · zona support {slo}–{shi} (terendah 20 hari hingga lower Bollinger)."},
    "p_bond": {"ko": "채권형 내 상대 등급: 금리 방향과 신용 스프레드에 민감해 다른 자산군과 수익률 절대 수준이 다릅니다.",
               "en": "Asset-class relative: bond ETFs are driven by rate direction and credit spreads, so their absolute return level differs from equity ETFs.",
               "ja": "債券内の相対評価：金利方向と信用スプレッドに敏感で、他資産クラスとはリターンの絶対水準が異なります。",
               "zh": "债券内相对评级：受利率方向与信用利差影响，绝对收益水平与其他资产类别不同。",
               "id": "Peringkat relatif kelas aset: ETF obligasi dipengaruhi arah suku bunga dan spread kredit sehingga level return absolutnya berbeda dari ETF saham."},
    "p_commodity": {"ko": "원자재형: 변동성과 꼬리손실이 커서(과거 하위 10% 손실 −30~−50%) 비중 관리가 중요합니다.",
                    "en": "Commodities: high volatility and fat tails (historical bottom-10% losses of −30% to −50%) make position sizing important.",
                    "ja": "コモディティ：変動性とテールリスクが大きく（過去の下位10%損失 −30〜−50%）、配分管理が重要です。",
                    "zh": "商品型：波动性与尾部损失较大（历史后10%损失 −30~−50%），仓位管理尤为重要。",
                    "id": "Komoditas: volatilitas dan ekor risiko besar (kerugian 10% terbawah historis −30% hingga −50%) sehingga ukuran posisi penting."},
    "p_leverage": {"ko": "레버리지·인버스: 변동성 감쇠로 장기 보유 시 손실이 커질 수 있어 등급은 최대 B이며 60거래일 성적표로만 검증합니다.",
                   "en": "Leveraged · inverse: volatility decay can deepen losses over time, so the tier is capped at B and the track record only uses the 60-day horizon.",
                   "ja": "レバレッジ・インバース：変動性減価で長期保有の損失が拡大し得るため、ティアは上限Bで60取引日の実績のみで検証します。",
                   "zh": "杠杆·反向：波动损耗可能在长期持有时放大损失，因此分级最高B级并仅以60交易日战绩检验。",
                   "id": "Leverage · inverse: peluruhan volatilitas dapat memperbesar kerugian, sehingga tieri dibatasi B dan rekam jejak hanya memakai horizon 60 hari."},
    # 성적표
    "captured": {"ko": "B상한 적용", "en": "B cap applied", "ja": "B上限適用", "zh": "应用B上限", "id": "Batas B diterapkan"},
    "tr_kicker": {"ko": "TRACK RECORD", "en": "TRACK RECORD", "ja": "TRACK RECORD", "zh": "TRACK RECORD", "id": "TRACK RECORD"},
    "tr_title": {"ko": "ETF 성적표", "en": "ETF Track Record", "ja": "ETF実績", "zh": "ETF战绩", "id": "Rekam Jejak ETF"},
    "tr_lead": {"ko": "등급 스냅샷을 매 거래일 기록하고, 일반 ETF는 120거래일·레버리지·인버스는 60거래일 단순 보유(만료 정산)로 검증합니다. 수익률은 배당 재투자 조정 종가 기준입니다.",
                "en": "Tier snapshots are recorded every trading day and settled as a simple hold: 120 trading days for standard ETFs and 60 trading days for leveraged/inverse ETFs. Returns use dividend-reinvested adjusted closes.",
                "ja": "毎取引日にティアのスナップショットを記録し、一般ETFは120取引日・レバレッジ/インバースは60取引日の単純保有（満了精算）で検証します。リターンは配当再投資の調整終値基準です。",
                "zh": "每个交易日记录分级快照，普通ETF按120个交易日、杠杆/反向按60个交易日简单持有（到期结算）检验。收益按股息再投资调整收盘价计算。",
                "id": "Snapshot tieri dicatat setiap hari bursa dan diselesaikan sebagai hold sederhana: 120 hari bursa untuk ETF biasa dan 60 hari bursa untuk leverage/inverse. Return memakai penutupan disesuaikan."},
    "tr_since": {"ko": "시드 {d}부터 · 스냅샷 {n}일", "en": "Seed from {d} · {n} snapshot days", "ja": "シード {d}から · スナップショット {n}日", "zh": "种子自 {d} · 快照 {n}日", "id": "Seed sejak {d} · {n} hari snapshot"},
    "tr_update": {"ko": "갱신 {t}", "en": "Updated {t}", "ja": "更新 {t}", "zh": "更新 {t}", "id": "Diperbarui {t}"},
    "tr_rules_title": {"ko": "트래킹 규칙", "en": "Tracking rules", "ja": "トラッキングルール", "zh": "追踪规则", "id": "Aturan pelacakan"},
    "tr_rule_1": {"ko": "신호: 매 거래일 종가 기준 전 종목 등급 스냅샷(진입가 = 해당 종가).", "en": "Signal: every trading day's close, a tier snapshot for every ETF (entry = that close).", "ja": "シグナル：毎取引日の終値で全銘柄のティアをスナップショット（エントリー＝その終値）。", "zh": "信号：每个交易日收盘，全部ETF的分级快照（入场价=该收盘价）。", "id": "Sinyal: setiap penutupan hari bursa, snapshot tieri semua ETF (entri = penutupan itu)."},
    "tr_rule_2": {"ko": "정산: 일반 ETF는 진입 후 120거래일, 레버리지·인버스는 60거래일째 조정 종가로 단순 보유 만료 정산.", "en": "Settlement: simple hold to the adjusted close 120 trading days later (60 for leveraged/inverse).", "ja": "精算：一般ETFは120取引日後、レバレッジ・インバースは60取引日後の調整終値で単純保有として満了精算。", "zh": "结算：普通ETF为入场后第120个交易日、杠杆/反向为第60个交易日的调整收盘价，简单持有到期结算。", "id": "Penyelesaian: hold sederhana ke penutupan disesuaikan 120 hari bursa kemudian (60 untuk leverage/inverse)."},
    "tr_rule_3": {"ko": "수익률 = (만기 조정 종가 ÷ 진입 조정 종가 − 1) × 100 · 승률 = 수익률 > 0 비중.", "en": "Return = (exit adjusted close ÷ entry adjusted close − 1) × 100 · win rate = share of observations with return > 0.", "ja": "リターン =（満了調整終値 ÷ エントリー調整終値 − 1）× 100 · 勝率 = リターン > 0 の割合。", "zh": "收益 =（到期调整收盘价 ÷ 入场调整收盘价 − 1）× 100 · 胜率 = 收益 > 0 的占比。", "id": "Return = (penutupan disesuaikan akhir ÷ penutupan disesuaikan awal − 1) × 100 · win rate = porsi return > 0."},
    "tr_rule_4": {"ko": "레버리지·인버스는 최대 B등급 상한 · 매일 스냅샷이 겹쳐(중첩) 있어 통계적 독립성은 없습니다.", "en": "Leveraged/inverse ETFs are capped at tier B · overlapping daily snapshots are not statistically independent.", "ja": "レバレッジ・インバースは上限B · 毎日のスナップショットは重複しており統計的に独立ではありません。", "zh": "杠杆·反向最高B级 · 每日快照相互重叠，不具统计独立性。", "id": "ETF leverage/inverse dibatasi tieri B · snapshot harian saling tumpang tindih, tidak independen secara statistik."},
    "tr_kpi_total": {"ko": "누적 관측", "en": "Observations", "ja": "累積観測", "zh": "累计观测", "id": "Observasi"},
    "tr_kpi_closed": {"ko": "만기 정산", "en": "Settled", "ja": "満了精算", "zh": "到期结算", "id": "Selesai"},
    "tr_kpi_open": {"ko": "진행 중", "en": "Open", "ja": "進行中", "zh": "进行中", "id": "Terbuka"},
    "tr_kpi_avg": {"ko": "만기 평균 수익률", "en": "Avg settled return", "ja": "満了平均リターン", "zh": "到期平均收益", "id": "Rata-rata return selesai"},
    "tr_kpi_win": {"ko": "만기 승률", "en": "Settled win rate", "ja": "満了勝率", "zh": "到期胜率", "id": "Win rate selesai"},
    "tr_tab_grades": {"ko": "등급별 성과", "en": "By tier", "ja": "ティア別成果", "zh": "按分级", "id": "Per tieri"},
    "tr_tab_group": {"ko": "자산군별 성과", "en": "By asset class", "ja": "資産クラス別成果", "zh": "按资产类别", "id": "Per kelas aset"},
    "tr_tab_open": {"ko": "진행 중(OPEN)", "en": "Open", "ja": "進行中(OPEN)", "zh": "进行中(OPEN)", "id": "Terbuka (OPEN)"},
    "tr_tab_closed": {"ko": "만기 완료", "en": "Settled", "ja": "満了完了", "zh": "到期完成", "id": "Selesai"},
    "tr_col_grade": {"ko": "등급", "en": "Tier", "ja": "ティア", "zh": "分级", "id": "Tieri"},
    "tr_col_group": {"ko": "자산군", "en": "Asset class", "ja": "資産クラス", "zh": "资产类别", "id": "Kelas aset"},
    "tr_col_market": {"ko": "시장", "en": "Market", "ja": "市場", "zh": "市场", "id": "Pasar"},
    "tr_col_n": {"ko": "관측", "en": "Obs.", "ja": "観測", "zh": "观测", "id": "Obs."},
    "tr_col_avg": {"ko": "평균 수익률", "en": "Avg return", "ja": "平均リターン", "zh": "平均收益", "id": "Rata-rata return"},
    "tr_col_win": {"ko": "승률", "en": "Win rate", "ja": "勝率", "zh": "胜率", "id": "Win rate"},
    "tr_col_tail": {"ko": "하위 10% 평균", "en": "Bottom 10% avg", "ja": "下位10%平均", "zh": "后10%均值", "id": "Rata-rata 10% bawah"},
    "tr_col_open_avg": {"ko": "진행 평가", "en": "Open avg", "ja": "進行評価", "zh": "进行中估值", "id": "Rata-rata terbuka"},
    "tr_note": {"ko": "진행 중 수익률은 최신 종가 기준 평가손익(참고)입니다. 등급표의 관측은 매일 스냅샷이 겹쳐 있어 서로 독립이 아닙니다. 레버리지·인버스는 60거래일 기준만 집계합니다.",
                "en": "Open returns are mark-to-market against the latest close (reference only). Daily snapshots overlap and are not independent. Leveraged/inverse ETFs are counted on the 60-day rule only.",
                "ja": "進行中のリターンは最新終値基準の評価損益（参考）です。ティア表の観測は毎日のスナップショットが重複しており独立ではありません。レバレッジ・インバースは60取引日基準のみ集計します。",
                "zh": "进行中收益为按最新收盘价计算的浮动盈亏（参考）。分级表观测为每日重叠快照，不独立。杠杆·反向仅按60交易日口径统计。",
                "id": "Return terbuka adalah mark-to-market terhadap penutupan terbaru (referensi). Snapshot harian saling tumpang tindih. ETF leverage/inverse dihitung hanya dengan aturan 60 hari."},
    "tr_both": {"ko": "전체 시장", "en": "All markets", "ja": "全市場", "zh": "全部市场", "id": "Semua pasar"},
    "tr_mkt_us": {"ko": "미국", "en": "US", "ja": "米国", "zh": "美国", "id": "AS"},
    "tr_mkt_kr": {"ko": "한국", "en": "KR", "ja": "韓国", "zh": "韩国", "id": "Korea"},
}


def sp(key, vars=None, tag=None):
    """5개국어 <span data-lang> 묶음."""
    out = []
    for lg in LANGS:
        v = PY[key][lg]
        if vars:
            for k, x in vars.items():
                v = v.replace("{" + k + "}", str(x))
        out.append(f'<span data-lang="{lg}">{esc(v)}</span>')
    return "".join(out)


def lbl(key, vars=None):
    """5개국어 <span data-lang> (span 내부 전용)."""
    return sp(key, vars)


# ---------------------------------------------------------------------------
# 포맷
# ---------------------------------------------------------------------------
def fmt_num(v, dec=2):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "—"
    return f"{float(v):,.{dec}f}"


def fmt_price(v, cur, dec):
    if v is None:
        return "—"
    if cur == "KRW":
        return f"{float(v):,.0f}원"
    return "$" + f"{float(v):,.{dec}f}"


def fmt_pct(v, dec=2):
    if v is None:
        return "—"
    n = float(v)
    return ("+" if n > 0 else "") + f"{n:.{dec}f}%"


def fmt_fee(v):
    if v is None:
        return "—"
    n = float(v)
    d = 4 if n < 0.01 else (3 if n < 0.1 else 2)
    s = f"{n:.{d}f}".rstrip("0").rstrip(".")
    return s + "%"


def fmt_aum(v, market):
    if v is None or not v:
        return "—"
    n = float(v)
    if market == "KR":
        if n >= 1e12:
            return f"{n / 1e12:.1f}조"
        return f"{round(n / 1e8):,.0f}억"
    if n >= 1e12:
        return f"${n / 1e12:.2f}T"
    if n >= 1e9:
        return f"${n / 1e9:.1f}B"
    if n >= 1e6:
        return f"${n / 1e6:.0f}M"
    return f"${n:,.0f}"


# ---------------------------------------------------------------------------
# 공통 HTML 조각
# ---------------------------------------------------------------------------
def head_html(title, desc, canonical, boot, og_title=None, og_desc=None, page_type="website", og_type=None):
    boot_json = json.dumps(boot, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    ogt = esc(og_title or title)
    ogd = esc(og_desc or desc)
    return f"""<!DOCTYPE html>
<html lang="ko" data-lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F8FAFC">
{GA4}
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{page_type}">
<meta property="og:site_name" content="Stocktier ETF">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{ogd}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{DOMAIN}/og-cover.png">
<meta property="og:locale" content="ko_KR">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:locale:alternate" content="ja_JP">
<meta property="og:locale:alternate" content="zh_CN">
<meta property="og:locale:alternate" content="id_ID">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Stocktierglobal">
<meta name="twitter:title" content="{ogt}">
<meta name="twitter:description" content="{ogd}">
<meta name="twitter:image" content="{DOMAIN}/og-cover.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/etf/assets/etf.css">
<script defer src="/etf/assets/etf.js"></script>
<script id="etf-boot" type="application/json">{boot_json}</script>
</head>
<body>"""


def boot_obj():
    return {
        "labels": {
            "group": U.GROUP_LABELS,
            "cat": U.CATEGORY_LABELS,
            "badge": {
                "bond_relative": U.BADGE_BOND,
                "commodity_risk": U.BADGE_COMMODITY,
                "leverage_risk": U.BADGE_LEVERAGE,
                "leverage_cap": U.BADGE_LEVERAGE_CAP,
                "captured": PY["captured"],
            },
        },
        "tabs": U.MARKET_TABS,
        "active": U.ACTIVE_MARKETS,
    }


def header_html(active=None, spans=True):
    def nav_a(href, key, slug, cls=""):
        cur = ' aria-current="page"' if active == slug else ""
        inner = sp(key) if spans else f'<span id="nav{slug.title()}">{esc(PY[key]["ko"])}</span>'
        return f'<a href="{href}"{cur}{(" class=\"" + cls + "\"") if cls else ""}>{inner}</a>'
    lang_btns = "".join(f'<button type="button" data-set-lang="{lg}" aria-pressed="{"true" if lg == "ko" else "false"}">{lg.upper()}</button>' for lg in ("en", "ko", "ja", "zh", "id"))
    return f"""<header class="site-head"><div class="wrap head-row">
  <a class="brand" href="/etf/" aria-label="Stocktier ETF"><img src="/favicon-96x96.png" alt=""><span class="wm">STOCKTIER</span><span class="etf-tag">ETF</span></a>
  <nav class="site-nav" aria-label="Site menu">
    {nav_a('/etf/', 'nav_board', 'board')}
    {nav_a('/etf/track-record/', 'nav_track', 'track')}
    {nav_a('/', 'nav_main', 'main', 'ext')}
  </nav>
  <div class="lang-switch" role="group" aria-label="Language">{lang_btns}</div>
</div></header>"""


def newsletter_html():
    return f"""<section class="nl" aria-label="StockTier Daily newsletter">
  <div class="eyebrow">{sp('nl_eyebrow')}</div>
  <h2>{sp('nl_title')}</h2>
  <p>{sp('nl_desc')}</p>
  <form action="https://buttondown.com/api/emails/embed-subscribe/stocktierdaily" method="post" target="popupwindow">
    <input type="email" name="email" required placeholder="{esc(PY['nl_ph']['ko'])}" aria-label="Email" autocomplete="email">
    <input type="hidden" value="1" name="embed">
    <button type="submit">{sp('nl_btn')}</button>
  </form>
  <p class="note">{sp('nl_note')}</p>
</section>"""


def disclaimer_html():
    return f"""<div class="disclaimer"><p style="margin:0">{sp('disclaimer')}</p><p style="margin:6px 0 0;opacity:.8">{sp('foot_data')}</p></div>"""


def footer_html():
    return f"""<footer class="site-foot"><div class="wrap">
  <div class="fn"><a href="/etf/">{sp('nav_board')}</a><a href="/etf/track-record/">{sp('nav_track')}</a><a href="/">{sp('nav_main')}</a><a href="https://x.com/Stocktierglobal" target="_blank" rel="noopener noreferrer">𝕏 @Stocktierglobal</a></div>
  <div class="copy">© 2026 Stocktier Global · Stocktier ETF · stocktierglobal.com/etf/</div>
</div></footer>"""


def grade_badge(g, cls=""):
    return f'<span class="gb {cls} {esc(g)}">{esc(g)}</span>'


def badge_html(b):
    key = {"bond_relative": "bond_relative", "commodity_risk": "commodity_risk", "leverage_risk": "leverage_risk", "leverage_cap": "leverage_cap", "captured": "captured"}[b]
    labels = {"bond_relative": U.BADGE_BOND, "commodity_risk": U.BADGE_COMMODITY, "leverage_risk": U.BADGE_LEVERAGE, "leverage_cap": U.BADGE_LEVERAGE_CAP, "captured": PY["captured"]}[b]
    spans = "".join(f'<span data-lang="{lg}">{esc(labels[lg])}</span>' for lg in LANGS)
    return f'<span class="badge {key}">{spans}</span>'


def range_geom(item):
    rg = item["range"]
    dmin = min(rg["low"], rg["support_low"])
    dmax = max(rg["high"], rg["support_high"])
    if dmax <= dmin:
        dmax = dmin + 1.0
    p = lambda x: max(0.0, min(100.0, (x - dmin) / (dmax - dmin) * 100.0))
    return p(rg["low"]), p(rg["high"]), p(rg["now"]), p(rg["support_low"]), p(rg["support_high"])


def range_bar_html(item):
    rg = item["range"]; cur = item["currency"]; dec = item["decimals"]
    pE, pR, pN, pSL, pSH = range_geom(item)
    sup_mid = (rg["support_low"] + rg["support_high"]) / 2.0
    sup_val = f"{fmt_num(rg['support_low'], 0)}~{fmt_num(rg['support_high'], 0)}" if (cur == "KRW" and dec == 0) else f"{fmt_price(rg['support_low'], cur, dec)} ~ {fmt_price(rg['support_high'], cur, dec)}"
    def rel(x):
        return fmt_pct((x / rg["now"] - 1) * 100)
    return f"""<div class="rb" data-rb="1">
  <div class="rb-head"><span class="rb-kick">{sp('rb_kick')}</span><span class="rb-t">{sp('rb_title')}</span><span class="rb-note">{sp('rb_note')}</span></div>
  <div class="rb-shell">
    <div class="rb-track"></div>
    <div class="rb-zone" style="left:{pSL:.2f}%;width:{max(1.5, pSH - pSL):.2f}%"></div>
    <div class="rb-pin exit" style="left:{pE:.2f}%"></div>
    <div class="rb-pin res" style="left:{pR:.2f}%"></div>
    <div class="rb-pin now" style="left:{pN:.2f}%"></div>
    <div class="rb-lab exit" data-role="exit" data-anchor="{pE:.2f}" style="left:{pE:.2f}%"><span class="k">{sp('rb_exit')}</span><span class="v">{fmt_price(rg['low'], cur, dec)}</span><span class="s">{rel(rg['low'])}</span></div>
    <div class="rb-lab sup" data-role="sup" data-anchor="{(pSL + pSH) / 2:.2f}" style="left:{(pSL + pSH) / 2:.2f}%"><span class="k">{sp('rb_sup')}</span><span class="v">{esc(sup_val)}</span><span class="s">{sp('rb_avg', {'v': fmt_price(sup_mid, cur, dec)})}</span></div>
    <div class="rb-lab now" data-role="now" data-anchor="{pN:.2f}" style="left:{pN:.2f}%"><span class="k">{sp('rb_now')}</span><span class="v">{fmt_price(rg['now'], cur, dec)}</span><span class="s">{sp('rb_base')}</span></div>
    <div class="rb-lab res" data-role="res" data-anchor="{pR:.2f}" style="left:{pR:.2f}%"><span class="k">{sp('rb_res')}</span><span class="v">{fmt_price(rg['high'], cur, dec)}</span><span class="s">{rel(rg['high'])}</span></div>
  </div>
  <p class="rb-info" style="margin:8px 0 0;font-size:10.5px;color:var(--ink3);font-weight:600;line-height:1.5">{sp('rb_info')}</p>
</div>"""


# ---------------------------------------------------------------------------
# 홈 /etf/
# ---------------------------------------------------------------------------
def build_home(boot):
    title = "Stocktier ETF — 글로벌 ETF 정량 티어보드 (US 250 · KR 100)"
    desc = ("Stocktier ETF — 250 US and 100 Korean ETFs scored every day with the v8 TrendFlow 95:5 engine inside each asset class. "
            "S·A·B·C tiers, light-theme reference range bar, 5 unified scores, 1080×1350 scorecard PNG and a 120-day (leverage 60-day) track record. 5 languages.")
    canonical = DOMAIN + "/etf/"
    search_svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.2-3.2"></path></svg>'
    body = f"""{header_html(active=None, spans=False)}
<div class="wrap" id="home-app">
  <section class="hero">
    <div class="kicker" id="hKicker">STOCKTIER ETF · GLOBAL ETF TIER BOARD</div>
    <h1 id="hTitle">글로벌 ETF 정량 티어보드</h1>
    <p class="lead" id="hLead"></p>
    <div class="hero-meta" id="hMeta"></div>
  </section>
  <div class="mk-tabs" id="mkTabs" role="tablist" aria-label="Market"></div>
  <div class="idx-grid" id="idxGrid"></div>
  <div class="grp-chips" id="grpChips"></div>
  <div class="toolbar">
    <div class="search">{search_svg}<input id="etfQ" type="search" autocomplete="off" placeholder="티커·ETF 이름 검색" aria-label="Search"></div>
    <div class="seg" id="gradeSeg" role="group" aria-label="Tier filter"></div>
    <select id="etfSort" class="sort" aria-label="Sort"></select>
  </div>
  <div class="result-line" id="resultLine"></div>
  <div class="dist" id="distBox"></div>
  <div class="movers" id="moversBox"></div>
  <div class="grid" id="grid"><div class="loading">…</div></div>
  {newsletter_html()}
  <div class="disclaimer"><p style="margin:0"><span id="discTitle"></span></p><p style="margin:6px 0 0;opacity:.8"><span id="footData"></span></p></div>
</div>
{footer_html()}
</body>
</html>"""
    os.makedirs(ETF, exist_ok=True)
    p = os.path.join(ETF, "index.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(head_html(title, desc, canonical, boot) + body)
    return p


# ---------------------------------------------------------------------------
# 상세 /etf/us/{TICKER}/ · /etf/kr/{CODE}/
# ---------------------------------------------------------------------------
AX_DEFS = [("trend", "u_trend", "u_trend_sub"), ("flow", "u_flow", "u_flow_sub"), ("rs", "u_rs", "u_rs_sub"), ("mom", "u_mom", "u_mom_sub"), ("val", "u_val", "u_val_sub")]


def point_texts(item, ctx):
    """핵심 포인트 — 5개국어 문장 목록 (dict lang -> text)."""
    f = item["v8"]["features"]; u = {x["key"]: x["score"] for x in item["unified"]}
    aux = item.get("aux") or {}
    ind = item.get("indicators") or {}
    rg = item["range"]; cur = item["currency"]; dec = item["decimals"]
    fee = fmt_fee(item.get("expense_ratio")); dy = item.get("dividend_yield")
    dy = "—" if dy is None else f"{float(dy):.2f}%"
    rsi = ind.get("rsi"); rsi_s = "—" if rsi is None else f"{float(rsi):.1f}"
    pos = f.get("pos250"); pos_s = "—" if pos is None else f"{float(pos):.0f}"
    fee_adj = (item["v8"].get("features_adj") or {})
    vr5, tvt, dayvol = fee_adj.get("vr5"), fee_adj.get("tvt"), fee_adj.get("dayvol")
    def n2(x):
        return "—" if x is None else f"{float(x):.2f}"
    bullets = []
    def add(key, vars_by_lang):
        bullets.append({lg: PY[key][lg].format(**vars_by_lang[lg]) for lg in LANGS})
    add("p_tier", {lg: {"group": U.GROUP_LABELS[item["group"]][lg], "gn": ctx["gn"], "grank": ctx["grank"], "pct": ctx["pct"], "score": item["score"], "grade": item["grade"]} for lg in LANGS})
    abv_key = "abv_above" if f.get("abv200") == 1 else "abv_below"
    a50_key = "abv_above" if f.get("a50") == 1 else "abv_below"
    add("p_trend", {lg: {"abv": PY[abv_key][lg], "pos": pos_s, "a50txt": PY[a50_key][lg], "trend": u.get("trend", "—")} for lg in LANGS})
    add("p_flow", {lg: {"vr5": n2(vr5), "tvt": n2(tvt), "dayvol": n2(dayvol), "flow": u.get("flow", "—")} for lg in LANGS})
    ex10 = aux.get("ex10"); ex20 = aux.get("ex20")
    add("p_rs", {lg: {"bench": item.get("benchmark", ""), "ex10": "—" if ex10 is None else f"{float(ex10):+.2f}", "ex20": "—" if ex20 is None else f"{float(ex20):+.2f}", "rsi": rsi_s, "rs": u.get("rs", "—"), "mom": u.get("mom", "—")} for lg in LANGS})
    add("p_val", {lg: {"fee": fee, "dy": dy, "val": u.get("val", "—")} for lg in LANGS})
    add("p_range", {lg: {"low": fmt_price(rg["low"], cur, dec), "high": fmt_price(rg["high"], cur, dec), "band": f"{rg['band_pct']:.1f}", "slo": fmt_price(rg["support_low"], cur, dec), "shi": fmt_price(rg["support_high"], cur, dec)} for lg in LANGS})
    if item["group"] in U.BOND_GROUPS:
        add("p_bond", {lg: {} for lg in LANGS})
    if item["group"] in U.COMMODITY_GROUPS:
        add("p_commodity", {lg: {} for lg in LANGS})
    if item["group"] in U.LEVERAGE_GROUPS:
        add("p_leverage", {lg: {} for lg in LANGS})
    return bullets


def detail_page(item, market_data, boot):
    mk = item["market"]; mkl = mk.lower(); tk = item["ticker"]
    url = f"{DOMAIN}/etf/{mkl}/{tk}/"
    name = item["name"]
    title = f"{tk} {name} — {item['grade']} Tier · {item['score']} pts | Stocktier ETF"
    desc = (f"{tk} ({name}) — v8 TrendFlow 95:5 score {item['score']}, {item['grade']} tier inside {U.GROUP_LABELS[item['group']]['en']}. "
            f"Expense ratio {fmt_fee(item.get('expense_ratio'))}, dividend yield {0 if item.get('dividend_yield') is None else item.get('dividend_yield')}%. "
            f"Reference range bar, five unified scores and the 120-day track record.")
    stocks = market_data["stocks"]
    group_list = [s for s in stocks if s["group"] == item["group"]]
    group_list.sort(key=lambda s: (-(s["score"] or 0), s["ticker"]))
    grank = next((i + 1 for i, s in enumerate(group_list) if s["ticker"] == tk), 1)
    gn = len(group_list)
    ctx = {"gn": gn, "grank": grank, "pct": round(grank / max(1, gn) * 100, 1)}
    bullets = point_texts(item, ctx)
    # score ring
    r = 42.0
    circ = 2 * math.pi * r
    off = circ * (1 - max(0.0, min(100.0, float(item["score"]))) / 100.0)
    gcol = {"S": "#C99A2E", "A": "#159577", "B": "#3E6BDE", "C": "#C94054"}.get(item["grade"], "#0F172A")
    ring = (f'<div class="ring"><svg width="104" height="104" viewBox="0 0 104 104" aria-hidden="true">'
            f'<circle cx="52" cy="52" r="{r:.0f}" fill="none" stroke="#EEF2F7" stroke-width="9"></circle>'
            f'<circle cx="52" cy="52" r="{r:.0f}" fill="none" stroke="{gcol}" stroke-width="9" stroke-linecap="round" stroke-dasharray="{circ:.2f}" stroke-dashoffset="{off:.2f}"></circle>'
            f'</svg><div class="num"><b>{item["score"]}</b><small>/ 100</small></div></div>')
    # unified bars
    def exfmt(x):
        return "—" if x is None else f"{float(x):+.2f}"
    rsi = (item.get("indicators") or {}).get("rsi")
    rsi_s = "—" if rsi is None else f"{float(rsi):.1f}"
    fee_s = fmt_fee(item.get("expense_ratio"))
    dy_s = "—" if item.get("dividend_yield") is None else f"{float(item['dividend_yield']):.2f}%"
    sub_by_key = {
        "trend": sp("u_trend_sub"),
        "flow": sp("u_flow_sub"),
        "rs": sp("u_rs_sub", {"a": exfmt((item.get("aux") or {}).get("ex10")), "b": exfmt((item.get("aux") or {}).get("ex20"))}),
        "mom": sp("u_mom_sub", {"rsi": rsi_s}),
        "val": sp("u_val_sub", {"fee": fee_s, "dy": dy_s}),
    }
    ubars = []
    for i, (k, lk, sk) in enumerate(AX_DEFS):
        u = next((x for x in item["unified"] if x["key"] == k), None)
        if not u:
            continue
        cls = " aux" if k in ("rs", "mom", "val") else ""
        ubars.append(f'<div class="ubar-row{cls}">'
                     f'<div class="ubar-top"><span>{sp(lk)}<span class="w">{u["weight"]}%</span></span><span class="sub">{sub_by_key[k]}</span></div>'
                     f'<div class="ubar-val">{float(u["score"]):.1f}</div>'
                     f'<div class="ubar-track"><div class="ubar-fill" style="width:{max(1.0, min(100.0, float(u["score"]))):.1f}%"></div></div></div>')
    # metrics
    ind = item.get("indicators") or {}
    f = item["v8"]["features"]
    def metric(kkey, v, s=""):
        return f'<div class="metric"><div class="k">{sp(kkey)}</div><div class="v">{esc(v)}</div><div class="s">{s}</div></div>'
    pos_v = f.get("pos250")
    pos_txt = "—" if pos_v is None else f"{float(pos_v):.0f}%"
    abv_lbl = sp("m_above") if f.get("abv200") == 1 else sp("m_below")
    ms = [
        metric("m_fee", fee_s),
        metric("m_div", dy_s),
        metric("m_aum", fmt_aum(item.get("aum"), mk)),
        metric("m_pos250", pos_txt, abv_lbl),
        metric("m_rsi", rsi_s),
        metric("m_atr", "—" if ind.get("atr_pct") is None else f"{float(ind['atr_pct']):.1f}%"),
        metric("m_volratio", "—" if ind.get("vol_ratio") is None else f"{float(ind['vol_ratio']):.2f}x", sp("m_of20")),
        metric("m_ma200", fmt_price(ind.get("ma200"), item["currency"], item["decimals"]), abv_lbl),
    ]
    # points html
    pts_html = []
    for b in bullets:
        lis = "".join(f'<li data-lang="{lg}">{esc(b[lg])}</li>' for lg in LANGS)
        pts_html.append(lis)
    # badges
    badges_html = "".join(badge_html(b) for b in item.get("badges", []))
    # related
    rel = [s for s in group_list if s["ticker"] != tk][:6]
    rel_html = "".join(
        f'<a class="rel" href="/etf/{mkl}/{s["ticker"]}/">{grade_badge(s["grade"])}<div style="min-width:0"><div class="rt">{esc(s["ticker"])}</div><div class="rn">{esc(s["name"])}</div></div><div class="rs">{float(s["score"]):.1f}</div></a>'
        for s in rel)
    cat_lbl = U.CATEGORY_LABELS[item["cat"]]
    grp_lbl = U.GROUP_LABELS[item["group"]]
    catsp = "".join(f'<span data-lang="{lg}">{esc(cat_lbl[lg])}</span>' for lg in LANGS)
    grpsp = "".join(f'<span data-lang="{lg}">{esc(grp_lbl[lg])}</span>' for lg in LANGS)
    item_json = json.dumps(item, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    pc = item.get("change_pct")
    pc_cls = "up" if (pc or 0) > 0 else ("down" if (pc or 0) < 0 else "flat")
    body = f"""{header_html(active=None)}
<div class="detail-wrap">
  <div class="crumb"><a href="/etf/">{sp('back')}</a><span>/</span><a href="/etf/?market={mkl}">{esc(mk)}</a><span>/</span><span>{esc(tk)}</span></div>
  <article class="dcard">
    <div class="dhead">
      {grade_badge(item['grade'], 'lg')}
      <div class="dtitles">
        <div class="tkline"><h1 class="tk">{esc(tk)}</h1><span class="badge">{catsp}</span></div>
        <div class="nm">{esc(name)}</div>
      </div>
      {ring}
    </div>
    <div class="price-row">
      <span class="px">{fmt_price(item['close'], item['currency'], item['decimals'])}</span>
      <span class="pc ch {pc_cls}">{fmt_pct(pc)}</span>
      <span class="asof">{sp('asof', {'d': item['base_date']})}</span>
    </div>
    <div class="dbadges"><span class="badge">{grpsp}</span>{badges_html}</div>
    <div id="rbHost">{range_bar_html(item)}</div>
    <div class="sec-h"><h3>{sp('sec_unified')}</h3><span>{sp('sec_unified_note')}</span></div>
    <div class="ubars">{''.join(ubars)}</div>
    <div class="sec-h"><h3>{sp('sec_metrics')}</h3></div>
    <div class="metrics">{''.join(ms)}</div>
    <div class="points"><h3>{sp('sec_points')}</h3><ul>{''.join(pts_html)}</ul></div>
    <div class="cta-row">
      <button type="button" class="btn gold" id="saveBtn">⬇ {sp('save_png')}</button>
      <button type="button" class="btn" id="shareBtn">𝕏 {sp('share_x')}</button>
      <button type="button" class="btn" id="copyBtn">🔗 {sp('copy_link')}</button>
    </div>
  </article>
  {newsletter_html()}
  {disclaimer_html()}
  <div class="sec-h"><h3>{sp('sec_related')}</h3></div>
  <div class="related">{rel_html}</div>
  <div class="sec-h"><h3>{sp('sec_basis')}</h3></div>
  <div class="rules">{sp('basis_text')}</div>
  <script id="etf-item" type="application/json">{item_json}</script>
</div>
{footer_html()}
</body>
</html>"""
    d = os.path.join(ETF, mkl, tk)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "index.html")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(head_html(title, desc, url, boot, og_type="article") + body)
    return p


# ---------------------------------------------------------------------------
# 성적표 /etf/track-record/
# ---------------------------------------------------------------------------
def _pct_cell(v):
    if v is None:
        return '<td class="num">—</td>'
    cls = "pos" if v >= 0 else "neg"
    return f'<td class="num ret {cls}">{fmt_pct(v)}</td>'


def track_page(tr, boot):
    url = DOMAIN + "/etf/track-record/"
    title = "ETF 성적표 — Track Record | Stocktier ETF"
    desc = ("Stocktier ETF forward track record: every trading day's tier snapshots settled as a simple hold (120 trading days; leveraged/inverse 60 days) "
            "with dividend-reinvested adjusted closes. Settled average return, win rate and tail loss by tier and asset class.")
    s = tr["summary"]
    def kpi(kkey, val, sub=""):
        return f'<div class="tr-kpi"><div class="k">{sp(kkey)}</div><div class="v">{esc(val)}</div><div class="s">{esc(sub)}</div></div>'
    kpis = "".join([
        kpi("tr_kpi_total", f'{s["total"]:,}'),
        kpi("tr_kpi_closed", f'{s["closed"]:,}'),
        kpi("tr_kpi_open", f'{s["open"]:,}'),
        kpi("tr_kpi_avg", "—" if s["avg_closed"] is None else fmt_pct(s["avg_closed"]), "120D / 60D hold"),
        kpi("tr_kpi_win", "—" if s["win_closed"] is None else f'{s["win_closed"]:.1f}%', "return > 0"),
    ])
    # by_grade table
    g_rows = []
    for r in tr["by_grade"]:
        g_rows.append(f'<tr><td>{grade_badge(r["grade"])}</td><td class="num">{r["n"]:,}</td>{_pct_cell(r["avg"])}<td class="num">{"—" if r["win"] is None else f"{r["win"]:.1f}%"}</td>{_pct_cell(r["tail10"])}<td class="num">{r["open_n"]:,}</td>{_pct_cell(r["open_avg"])}</tr>')
    g_head = "".join(f"<th>{sp(k)}</th>" for k in ("tr_col_grade", "tr_col_n", "tr_col_avg", "tr_col_win", "tr_col_tail", "tr_kpi_open", "tr_col_open_avg"))
    by_grade_html = f'<div class="tr-scroll"><table class="tr-table"><thead><tr>{g_head}</tr></thead><tbody>{"".join(g_rows)}</tbody></table></div>'
    # by_group table
    grp_rows = []
    for r in tr["by_group"]:
        gname = U.GROUP_LABELS[r["group"]]
        gsp = "".join(f'<span data-lang="{lg}">{esc(gname[lg])}</span>' for lg in LANGS)
        grp_rows.append(f'<tr><td>{r["market"]}</td><td>{gsp}</td><td class="num">{r["n"]:,}</td>{_pct_cell(r["avg"])}<td class="num">{"—" if r["win"] is None else f"{r["win"]:.1f}%"}</td>{_pct_cell(r["tail10"])}<td class="num">{r["open_n"]:,}</td>{_pct_cell(r["open_avg"])}</tr>')
    grp_head = "".join(f"<th>{sp(k)}</th>" for k in ("tr_col_market", "tr_col_group", "tr_col_n", "tr_col_avg", "tr_col_win", "tr_col_tail", "tr_kpi_open", "tr_col_open_avg"))
    by_group_html = f'<div class="tr-scroll"><table class="tr-table"><thead><tr>{grp_head}</tr></thead><tbody>{"".join(grp_rows)}</tbody></table></div>'
    tr_json = json.dumps({"open": tr["open"], "closed": tr["closed"]}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    mkt_opts = f'<option value="all">{sp("tr_both")}</option><option value="US">{sp("tr_mkt_us")}</option><option value="KR">{sp("tr_mkt_kr")}</option>'
    body = f"""{header_html(active='track')}
<div class="detail-wrap">
  <section class="hero" style="padding:8px 0 0">
    <div class="kicker">{sp('tr_kicker')}</div>
    <h1>{sp('tr_title')}</h1>
    <p class="lead">{sp('tr_lead')}</p>
    <div class="hero-meta">
      <span class="pill gold"><b>{sp('tr_update', {'t': tr['generated_label'].replace(' KST', '')})}</b></span>
      <span class="pill">{sp('tr_since', {'d': tr['seed_start'], 'n': tr['snapshots']})}</span>
      <span class="pill"><b>120D</b> · {sp('tr_mkt_us')}/{sp('tr_mkt_kr')} · <b>60D</b> leverage</span>
    </div>
  </section>
  <div class="tr-kpis">{kpis}</div>
  <div class="rules"><b>{sp('tr_rules_title')}</b><br>· {sp('tr_rule_1')}<br>· {sp('tr_rule_2')}<br>· {sp('tr_rule_3')}<br>· {sp('tr_rule_4')}</div>
  <div class="tr-tabs" id="trTabs"></div>
  <div id="trPanel-grades">{by_grade_html}</div>
  <div id="trPanel-group" hidden>{by_group_html}</div>
  <div id="trPanel-open" hidden></div>
  <div id="trPanel-closed" hidden></div>
  <div id="trListArea" hidden>
    <div style="display:flex;gap:10px;align-items:center;margin-top:12px;flex-wrap:wrap">
      <select id="trMarket" class="sort">{mkt_opts}</select>
      <span class="result-line" id="trListCount" style="margin:0"></span>
    </div>
    <div id="trListHost"></div>
    <div class="pager" id="trPager"></div>
  </div>
  <p class="rb-info" style="margin:12px 2px 0;font-size:11px;color:var(--ink3);font-weight:600;line-height:1.6">{sp('tr_note')}</p>
  {newsletter_html()}
  {disclaimer_html()}
  <script id="etf-tr" type="application/json">{tr_json}</script>
</div>
{footer_html()}
</body>
</html>"""
    d = os.path.join(ETF, "track-record")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "index.html")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(head_html(title, desc, url, boot) + body)
    return p


# ---------------------------------------------------------------------------
# 빌드 + 검증
# ---------------------------------------------------------------------------
class _Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        for a in ("href", "src"):
            if d.get(a):
                self.hrefs.append((tag, a, d[a]))

    def handle_data(self, data):
        self.text.append(data)


def _parse(path):
    txt = open(path, encoding="utf-8").read()
    p = _Links()
    try:
        p.feed(txt)
    except Exception:  # noqa: BLE001
        pass
    return txt, p


def _url_to_file(u):
    if u.startswith(DOMAIN):
        u = u[len(DOMAIN):]
    if not u.startswith("/"):
        return None
    path = os.path.join(SITE, u.lstrip("/"))
    if u.endswith("/"):
        return os.path.join(path, "index.html")
    if os.path.isdir(path):
        return os.path.join(path, "index.html")
    return path


def build():
    boot = boot_obj()
    us = _load(os.path.join(DATA, "us_latest.json"))
    kr = _load(os.path.join(DATA, "kr_latest.json"))
    if not us or not kr:
        raise SystemExit("site/etf/data/{us,kr}_latest.json 이 없습니다. 먼저 etf_run.py --market all --check 를 실행하세요.")
    tr = _load(os.path.join(DATA, "track_record.json"))
    if not tr:
        raise SystemExit("site/etf/data/track_record.json 이 없습니다. 먼저 etf_tracker.py --update 를 실행하세요.")
    markets = {"US": us, "KR": kr}
    urls = [DOMAIN + "/etf/", DOMAIN + "/etf/track-record/"]
    pages = []
    for mk in ("US", "KR"):
        for s in markets[mk]["stocks"]:
            pages.append((mk, s))
    for mk, s in pages:
        detail_page(s, markets[mk], boot)
        urls.append(f"{DOMAIN}/etf/{mk.lower()}/{s['ticker']}/")
    build_home(boot)
    track_page(tr, boot)
    manifest = {"generated_at": dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%dT%H:%M:%S+09:00"), "urls": urls}
    with open(os.path.join(DATA, "etf_pages.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, separators=(",", ":"))
    print(f"  빌드: site/etf/index.html · site/etf/track-record/index.html · 상세 페이지 {len(pages)}개 · etf_pages.json {len(urls)} URL")
    ok, checks = validate(boot, markets, tr, urls)
    print("\n=== ETF 사이트 검증 ===")
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}: {detail}")
    print(f"  결과: {'ALL PASS' if ok else 'FAIL'}")
    if not ok:
        raise SystemExit(1)
    return {"pages": len(pages), "urls": len(urls), "ok": ok}


def validate(boot, markets, tr, urls):
    checks = []

    def add(name, ok, detail):
        checks.append((name, bool(ok), detail))

    total = sum(len(markets[mk]["stocks"]) for mk in ("US", "KR"))
    add("유니버스 데이터 (US 250 · KR 100)", len(markets["US"]["stocks"]) == 250 and len(markets["KR"]["stocks"]) == 100,
        f"US {len(markets['US']['stocks'])} · KR {len(markets['KR']['stocks'])}")

    missing, bad_canon, bad_ga, bad_title, bad_lang, bad_h1, bad_ubar, bad_rb, bad_cta, bad_nl, bad_item, bad_grade = [], [], [], [], [], [], [], [], [], [], [], []
    titles = {}
    for mk in ("US", "KR"):
        mkl = mk.lower()
        for s in markets[mk]["stocks"]:
            tk = s["ticker"]
            p = os.path.join(ETF, mkl, tk, "index.html")
            if not os.path.exists(p):
                missing.append(tk); continue
            txt, parsed = _parse(p)
            canon = f"{DOMAIN}/etf/{mkl}/{tk}/"
            if f'<link rel="canonical" href="{canon}">' not in txt:
                bad_canon.append(tk)
            if txt.count("googletagmanager.com/gtag/js?id=G-6FMZCMGSNY") != 1:
                bad_ga.append(tk)
            m = re.search(r"<title>(.*?)</title>", txt)
            if not m or len(m.group(1)) < 12:
                bad_title.append(tk)
            else:
                if m.group(1) in titles:
                    bad_title.append(tk)
                titles[m.group(1)] = tk
            if not all(f'data-lang="{lg}"' in txt for lg in LANGS):
                bad_lang.append(tk)
            if f'<h1 class="tk">{tk}</h1>' not in txt:
                bad_h1.append(tk)
            if txt.count('class="ubar-row') != 5 or txt.count("ubar-fill") != 5:
                bad_ubar.append(tk)
            if txt.count('class="rb-lab') != 4:
                bad_rb.append(tk)
            if 'id="saveBtn"' not in txt or 'id="shareBtn"' not in txt or 'id="copyBtn"' not in txt:
                bad_cta.append(tk)
            if "buttondown.com/api/emails/embed-subscribe/stocktierdaily" not in txt:
                bad_nl.append(tk)
            if f'class="gb lg {s["grade"]}"' not in txt:
                bad_grade.append(tk)
            mm = re.search(r'<script id="etf-item" type="application/json">(.*?)</script>', txt, re.S)
            if not mm:
                bad_item.append(tk)
            else:
                try:
                    it = json.loads(mm.group(1).replace("<\\/", "</"))
                    if it["ticker"] != tk or it["score"] != s["score"] or it["grade"] != s["grade"]:
                        bad_item.append(tk)
                except Exception:  # noqa: BLE001
                    bad_item.append(tk)
    add("상세 페이지 350개 생성(canonical)", not missing and not bad_canon, f"파일 {total - len(missing)}/{total} · canonical 이상 {len(bad_canon)}")
    add("GA4 단일 삽입(G-6FMZCMGSNY)", not bad_ga, f"{total - len(bad_ga)}/{total}")
    add("고유 title · meta description", not bad_title, f"title {len(titles)}종 · 이상 {len(bad_title)}")
    add("5개국어 정적 본문(ko·en·ja·zh·id data-lang)", not bad_lang, f"{total - len(bad_lang)}/{total}")
    add("H1 티커 · 등급 배지 · etf-item JSON 정합", not bad_h1 and not bad_grade and not bad_item,
        f"h1 {total - len(bad_h1)} · 등급 {total - len(bad_grade)} · JSON {total - len(bad_item)}")
    add("5대 통합 막대 5줄 · 감성 레인지 바 4라벨", not bad_ubar and not bad_rb, f"막대 {total - len(bad_ubar)}/{total} · 레인지 바 {total - len(bad_rb)}/{total}")
    add("CTA(스코어카드 PNG 저장·공유·복사) · Buttondown 구독 폼", not bad_cta and not bad_nl, f"CTA {total - len(bad_cta)}/{total} · 구독 폼 {total - len(bad_nl)}/{total}")

    # 홈
    hp = os.path.join(ETF, "index.html")
    htxt = open(hp, encoding="utf-8").read() if os.path.exists(hp) else ""
    h_ok = all(x in htxt for x in ('id="home-app"', 'id="etf-boot"', 'id="mkTabs"', 'id="grpChips"', 'id="gradeSeg"', 'id="etfQ"', 'id="distBox"', 'id="moversBox"', 'id="grid"',
                                   'id="etf-boot"', 'etf.js', 'etf.css', "googletagmanager.com/gtag/js?id=G-6FMZCMGSNY"))
    add("홈 /etf/ (밝은 테마 · 국가 탭 · 검색·필터 · 분포·변동 · GA4)", h_ok, f"{len(htxt) / 1024:.0f} KB")
    try:
        bm = re.search(r'<script id="etf-boot" type="application/json">(.*?)</script>', htxt, re.S)
        bj = json.loads(bm.group(1).replace("<\\/", "</"))
        boot_ok = bj.get("active") == ["US", "KR"] and len(bj.get("tabs", [])) == 10 and "group" in bj.get("labels", {})
    except Exception:  # noqa: BLE001
        boot_ok = False
    add("부트 데이터(10개국 탭 · US/KR 활성 · 5개국어 라벨)", boot_ok, "tabs 10 · active US,KR")

    # 성적표
    tp = os.path.join(ETF, "track-record", "index.html")
    ttxt = open(tp, encoding="utf-8").read() if os.path.exists(tp) else ""
    tr_ok = all(x in ttxt for x in ('id="etf-tr"', 'id="trTabs"', 'id="trPanel-grades"', 'id="trListArea"', 'id="trMarket"', "data-lang=\"id\""))
    try:
        tm = re.search(r'<script id="etf-tr" type="application/json">(.*?)</script>', ttxt, re.S)
        tj = json.loads(tm.group(1).replace("<\\/", "</"))
        tr_json_ok = len(tj.get("open", [])) >= 100 and "closed" in tj
    except Exception:  # noqa: BLE001
        tr_json_ok = False
    add("ETF 성적표 /etf/track-record/ (등급별·자산군별·진행 중·만기 완료)", tr_ok and tr_json_ok,
        f"스냅샷 {tr.get('snapshots')}일 · 관측 {tr['summary']['total']:,} (만기 {tr['summary']['closed']:,}) · open 목록 {len(tr.get('open', []))}건")

    # 내부 링크 무결성 (상세 350 + 홈 + 성적표)
    broken = []
    checked = 0
    files = [hp, tp] + [os.path.join(ETF, mk.lower(), s["ticker"], "index.html") for mk in ("US", "KR") for s in markets[mk]["stocks"]]
    for pf in files:
        if not os.path.exists(pf):
            continue
        txt, parsed = _parse(pf)
        for tag, attr, val in parsed.hrefs:
            if not val or val.startswith("#") or val.startswith("data:") or val.startswith("mailto:") or val.startswith("javascript:"):
                continue
            if val.startswith("http"):
                continue
            u = val if val.startswith("/") else "/" + os.path.relpath(os.path.normpath(os.path.join(os.path.dirname(pf), val)), SITE).replace(os.sep, "/")
            u = u.split("#")[0].split("?")[0]
            tgt = _url_to_file(u)
            if tgt is None:
                continue
            checked += 1
            if not os.path.exists(tgt):
                broken.append((os.path.relpath(pf, SITE), val))
    add("내부 링크 무결성(상세·홈·성적표)", not broken, f"{checked}개 확인 · 깨진 링크 {len(broken)}" + (f" (예: {broken[:3]})" if broken else ""))

    # sitemap 매니페스트
    mp = os.path.join(DATA, "etf_pages.json")
    try:
        mj = json.load(open(mp, encoding="utf-8"))
        man_ok = len(mj.get("urls", [])) == 352 and all(_url_to_file(u) and os.path.exists(_url_to_file(u)) for u in mj["urls"])
    except Exception:  # noqa: BLE001
        man_ok = False
    add("sitemap 매니페스트 etf_pages.json (352 URL · 파일 존재)", man_ok, "홈 1 + 성적표 1 + 상세 350")

    ok = all(c[1] for c in checks)
    return ok, checks


if __name__ == "__main__":
    build()
