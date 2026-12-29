#!/usr/bin/env python3
"""StockTier — '심플 한줄평' (one-liner) 분류기 + 문구 풀 (주식 · ETF 공용).

한 곳(이 파일)에서 상태 분기 규칙과 5개국어 문구를 관리하고,
  · 본 사이트 정적 상세 페이지(build_seo.stock_page) → stock_one_liner()
  · ETF 정적 상세 페이지(etf_build.detail_page) → etf_one_liner()
  · 본 사이트 인터랙티브 상세 모달(site/_src/script.js) → build_template.py 가 js_snippet() 을 script.js 자리표시자에 주입
  · Compare 페이지(build_compare.py) → TEXTS · LABEL 그대로 boot JSON 에 주입
에 함께 쓴다.

구조
  · 티어(S/A/B/C)마다 세부 상태 조건(과열/지지 근접/등급 변동/수급(VF) 강·약/상대강도(RS) 주도·둔화/
    변동성(ATR) 낮음·높음/밸류(Val) 저평가/200일선 위·아래)으로 먼저 분기한다.
  · 같은 상태 안에서도 티커 문자열 해시(sum(ord(c)) % 변주 수)로 2~3종 문장이 안정적으로 바뀐다.
    JS(olHash)와 Python(ticker_hash)이 완전히 같은 함수를 쓰므로 키가 100% 일치한다.
  · POOLS[상태] = [5개국어 문장, ...] → TEXTS["상태__변주index"] 로 펼쳐진다.

톤 규칙
  · 숫자·지표 설명을 반복하지 않는 짧은 1줄 평가.
  · 금지어: entry signal · Entry Zone · BUY (매매 신호·주문 권유 표현 절대 금지).
"""
from __future__ import annotations

import json

LANGS5 = ("ko", "en", "ja", "zh", "id")

# 한줄평 라벨 (모달·상세 상단 캡션)
LABEL = {
    "ko": "한 줄평",
    "en": "One-liner",
    "ja": "ひとこと評価",
    "zh": "一句话点评",
    "id": "Ringkasan singkat",
}

# ---------------------------------------------------------------------------
# 분류 임계값 — 종목/ETF · 티어별 (script.js 의 OL_STOCK_TH / OL_ETF_TH 와 반드시 동일하게 유지)
#   flow · rs · val = unified 축 점수(0~100), atr = indicators.atr_pct
# ---------------------------------------------------------------------------
TH_STOCK = {
    "S": {"flow_hi": 70, "atr_lo": 1.9},
    "A": {"flow_hi": 60, "rs_hi": 80, "val_hi": 65},
    "B": {"rs_hi": 70, "val_hi": 65, "atr_lo": 2.0},
    "C": {"flow_hi": 60, "flow_lo": 40, "rs_lo": 25, "atr_hi": 6.0},
}
TH_ETF = {
    "S": {"flow_hi": 90, "atr_lo": 0.9},
    "A": {"flow_hi": 65, "rs_hi": 65, "val_hi": 68},
    "B": {"rs_hi": 65, "val_hi": 65, "atr_lo": 1.0},
    "C": {"flow_hi": 60, "flow_lo": 30, "rs_lo": 40, "atr_hi": 3.5},
}

# ---------------------------------------------------------------------------
# 상태별 문구 풀 — 상태마다 2~3종 변주 (5개국어). 티어별 풀 12종 이상.
#   S 7상태 15종 · A 8상태 17종 · B 8상태 16종 · C 10상태 21종 · ETF 전용 6상태 12종 · new_listing 1종 = 40상태 82종
# ---------------------------------------------------------------------------
POOLS = {
    # ---- 공통 ----
    "new_listing": [
        {
            "ko": "상장 이력이 짧은 종목, 추세가 자리 잡을 시간을 조금 더 두고 볼 구간",
            "en": "Short trading history — give the trend a bit more time to settle",
            "ja": "上場からの期間が短く、トレンドが固まるまで少し時間を見たい局面",
            "zh": "上市时间尚短，先给趋势多一点站稳的时间",
            "id": "Riwayat perdagangan masih singkat — beri waktu trennya mapan dulu",
        },
    ],

    # ---- 등급 변동 (티어별) ----
    "s_jump": [
        {
            "ko": "거래량 붙으며 S티어로 치고 올라온 흐름, 단기 숨 고르기만 체크",
            "en": "Shot up into S-tier on volume — just watch for a brief breather",
            "ja": "出来高を伴ってSティアへ駆け上がった流れ、短期的な一服だけ確認を",
            "zh": "放量冲进S级，只需留意短线喘口气",
            "id": "Melonjak ke tier S dengan volume — cukup perhatikan jeda singkat",
        },
        {
            "ko": "한 번에 최상위로 올라선 만큼, 과열이 식은 뒤 지지 확인이 다음 관전 포인트",
            "en": "Jumped straight to the top tier — next, watch whether support holds after the heat cools",
            "ja": "一気に最上位へ上がっただけに、過熱が冷めた後のサポート確認が次の注目点",
            "zh": "一口气冲上最高级，接下来看降温后支撑能否守住",
            "id": "Langsung melompat ke tier teratas — berikutnya perhatikan apakah support bertahan setelah panasnya reda",
        },
    ],
    "a_jump": [
        {
            "ko": "등급이 A로 올라선 흐름, 거래가 붙는지 한 번 더 보면 좋은 자리",
            "en": "Upgraded to A — worth one more look at whether volume follows",
            "ja": "Aティアへ上がった流れ、出来高が付いてくるかもう一度見たい局面",
            "zh": "等级升到A，值得再看成交量是否跟上",
            "id": "Naik ke tier A — layak cek lagi apakah volumenya menyusul",
        },
        {
            "ko": "한 계단 올라온 건 좋은데, 추세가 이어지는지 확인이 먼저인 구간",
            "en": "Moving up a tier is a good start — first confirm the trend can hold",
            "ja": "一段上がったのは良いが、トレンドが続くか確認が先の局面",
            "zh": "升上一档是好事，先确认趋势能否延续",
            "id": "Naik satu tingkat itu bagus — pastikan dulu trennya bisa bertahan",
        },
    ],
    "a_down": [
        {
            "ko": "S에서 A로 한 칸 내려앉은 흐름, 추세 회복 전엔 속도 조절이 필요해 보임",
            "en": "Slipped from S to A — pace yourself until the trend shows recovery",
            "ja": "SからAへ一段下がった流れ、トレンド回復まで速度調整が必要そう",
            "zh": "从S级滑到A级，趋势恢复前需要放慢节奏",
            "id": "Turun dari S ke A — perlu hati-hati sampai trennya pulih kembali",
        },
        {
            "ko": "최상위 자리는 내줬지만 아직 상위권, 반등이 와도 추세 회복부터 확인",
            "en": "Lost the top spot but still upper tier — even on a bounce, confirm the trend first",
            "ja": "最上位は譲ったがまだ上位圏、反発してもトレンド回復の確認が先",
            "zh": "让出了最高位但仍在高级区间，即便反弹也要先确认趋势恢复",
            "id": "Kehilangan posisi teratas tapi masih di kelompok atas — meski memantul, pastikan trennya pulih dulu",
        },
    ],
    "b_down": [
        {
            "ko": "등급이 B로 내려앉은 흐름, 반등이 나와도 추세 회복부터 확인이 먼저",
            "en": "Dropped to B — even on a bounce, check that the trend has recovered first",
            "ja": "Bティアへ下がった流れ、反発してもトレンド回復の確認が先",
            "zh": "等级降到B，即便反弹也要先确认趋势是否恢复",
            "id": "Turun ke tier B — meski memantul, pastikan dulu trennya pulih",
        },
        {
            "ko": "상위권에서 밀려난 자리, 방향이 잡힐 때까지는 조급해할 구간 아님",
            "en": "Pushed out of the upper tiers — no need to rush until direction becomes clear",
            "ja": "上位圏から押し出された位置、方向が定まるまでは焦る局面ではない",
            "zh": "被挤出高级区间，方向明朗前不必着急",
            "id": "Tergeser dari kelompok atas — tak perlu terburu-buru sebelum arahnya jelas",
        },
    ],
    "c_down": [
        {
            "ko": "C까지 내려온 흐름, 바닥을 다지는 신호가 보일 때까지는 지켜보는 쪽",
            "en": "Down to C — better to watch until there is a sign of a base forming",
            "ja": "Cまで下がった流れ、底固めの兆しが見えるまでは様子見が無難",
            "zh": "已跌到C级，见到筑底信号前先观望更稳妥",
            "id": "Turun ke C — lebih baik menunggu sampai ada tanda pembentukan dasar",
        },
        {
            "ko": "등급이 한참 내려앉은 만큼, 회복 신호 확인 전엔 관망이 무난",
            "en": "With the grade fallen this far, patience is the better play until recovery shows",
            "ja": "格付が大きく下がっただけに、回復の兆し確認までは様子見が無難",
            "zh": "等级已大幅下滑，确认回暖信号前观望更稳妥",
            "id": "Karena tiernya turun cukup jauh, sabar menunggu tanda pemulihan lebih aman",
        },
    ],

    # ---- S 티어 ----
    "s_ext_flow": [
        {
            "ko": "힘도 세고 거래도 붙었지만 이미 많이 올라서, 추격보다는 호흡을 보는 편이 낫겠음",
            "en": "Strong and backed by volume, but already high — better to wait for a breather than chase",
            "ja": "勢いも出来高もあるがすでに上がりすぎ、追うより一呼吸置きたい",
            "zh": "力度和成交量都在，但已涨了不少，比起追击更宜先缓一缓",
            "id": "Kuat dan didukung volume, tapi sudah tinggi — lebih baik menunggu jeda daripada mengejar",
        },
        {
            "ko": "수급까지 실린 상승이라 탄력은 좋은데, 단기 과열권이라 윗꼬리만 조심",
            "en": "Momentum with flow behind it — just be mindful of upper wicks in this overheated zone",
            "ja": "需給も伴った上昇で弾みは良いが、短期的な過熱圏なので上ヒゲだけ注意",
            "zh": "资金流也跟上的上涨有弹性，不过处在短线过热区，留意上影线",
            "id": "Momentum dengan arus yang ikut mendukung — hanya perlu waspada sumbu atas di zona panas ini",
        },
    ],
    "s_ext_calm": [
        {
            "ko": "조용하게 오르며 과열권에 들어선 흐름, 변동성은 낮아 흔들림은 덜한 편",
            "en": "Crept up quietly into an extended zone — low volatility keeps the wobble mild",
            "ja": "静かに上がって過熱圏に入った流れ、変動性が低く揺れは少なめ",
            "zh": "安静地爬升进入过热区，波动率低，震荡相对温和",
            "id": "Naik pelan-pelan hingga masuk zona panas — volatilitas rendah membuat gejolaknya ringan",
        },
        {
            "ko": "낮은 변동성으로 고점 부근까지 올라온 자리, 추세는 좋지만 추격 매력은 줄어든 구간",
            "en": "Reached near the highs with low volatility — trend is good, but the chase appeal has faded",
            "ja": "低い変動性で高値付近まで上がった位置、トレンドは良いが追う魅力は薄れている",
            "zh": "以低波动爬到高点附近，趋势不错但追高吸引力已减弱",
            "id": "Sampai dekat puncak dengan volatilitas rendah — tren bagus, tapi daya tarik mengejar sudah berkurang",
        },
    ],
    "s_ext": [
        {
            "ko": "힘은 센데 이미 많이 올라서 추격 시 윗꼬리 물리기 쉬움",
            "en": "Strong trend, but already extended — chasing here risks getting wicked",
            "ja": "勢いは強いがすでに上がりすぎ、追いかけると上ヒゲを食らいやすい",
            "zh": "力度很强但已涨了不少，追击容易吃到上影线",
            "id": "Tren kuat tapi sudah tinggi — mengejar di sini rawan kena sumbu atas",
        },
        {
            "ko": "추세는 최상위지만 단기 과열권, 새로 올라타기엔 부담스러운 높이",
            "en": "Top-tier trend but short-term overheated — an uncomfortable height to step in fresh",
            "ja": "トレンドは最上位だが短期的に過熱、新規で乗るには高すぎる水準",
            "zh": "趋势属顶级但短线过热，新进场的话位置偏高",
            "id": "Tren level teratas tapi jangka pendek panas — ketinggian yang kurang nyaman untuk masuk baru",
        },
        {
            "ko": "상승 탄력은 좋아도 고점 부근까지 와서, 지지 확인 전엔 조심스러운 자리",
            "en": "Good upward thrust, but near the highs — a cautious spot until support is confirmed",
            "ja": "上昇の弾みは良いが高値付近まで来ており、サポート確認前は慎重に",
            "zh": "上涨动能不错但已到高点附近，确认支撑前需谨慎",
            "id": "Dorongan naiknya bagus tapi sudah dekat puncak — perlu hati-hati sebelum support terkonfirmasi",
        },
    ],
    "s_sup": [
        {
            "ko": "큰 추세는 살아있고 지지 참고대 부근으로 눈길이 가는 구간",
            "en": "Primary trend intact and now testing its support zone — worth a close look",
            "ja": "大きなトレンドは維持、サポート参考帯付近で注目したい局面",
            "zh": "主趋势仍在，已到支撑参考区附近，值得重点留意",
            "id": "Tren utama masih hidup dan kini di sekitar zona support — layak dicermati",
        },
        {
            "ko": "상위 티어 흐름을 유지 중, 지지 참고대에서 버텨주는지가 관전 포인트",
            "en": "Still a top-tier trend — the question is whether it holds at the support zone",
            "ja": "上位ティアの流れを維持中、サポート参考帯で耐えられるかが注目点",
            "zh": "仍保持高级别走势，关键是支撑参考区能否守住",
            "id": "Masih tren tier atas — yang perlu dilihat apakah bertahan di zona support",
        },
    ],
    "s_flow": [
        {
            "ko": "거래가 실리며 힘이 붙는 S티어 흐름, 흐름이 이어지는지만 보면 좋음",
            "en": "S-tier momentum picking up volume — just watch whether the flow continues",
            "ja": "出来高が伴って勢いが増すSティアの流れ、続くかだけ見れば良い",
            "zh": "成交量跟上、动能增强的S级走势，看能否延续即可",
            "id": "Momentum tier S yang menguat dengan volume — cukup lihat apakah arusnya berlanjut",
        },
        {
            "ko": "수급이 받쳐주는 최상위권 자리, 거래가 끊기지 않는지가 핵심",
            "en": "Top-tier name with flow support — the key is whether volume keeps up",
            "ja": "需給に支えられた最上位圏、出来高が途切れないかが鍵",
            "zh": "有资金流支撑的最高区间，关键是成交量能否持续",
            "id": "Nama tier teratas dengan dukungan arus — kuncinya apakah volumenya bertahan",
        },
    ],
    "s_core": [
        {
            "ko": "추세와 수급이 모두 앞서가는 자리, 흔들림만 관리하면 되는 구간",
            "en": "Trend and flow both lead the pack — just manage the wobble from here",
            "ja": "トレンドも需給も先行する位置、揺れの管理だけ意識したい局面",
            "zh": "趋势与资金流都处于前列，只需管理好波动",
            "id": "Tren dan arus sama-sama terdepan — cukup kelola gejolaknya",
        },
        {
            "ko": "최상위 티어다운 흐름, 큰 고점 부담 없이 버티는 구간",
            "en": "A trend worthy of the top tier — holding up without much overhead burden",
            "ja": "最上位ティアらしい流れ、大きな上値の重さもなく底堅い局面",
            "zh": "有顶级水准的走势，没有太大高位压力，表现稳健",
            "id": "Tren yang pantas untuk tier teratas — bertahan tanpa banyak beban di atas",
        },
    ],

    # ---- A 티어 ----
    "a_ext": [
        {
            "ko": "흐름은 좋지만 단기 과열 기색, 추격보다 호흡을 보는 편이 낫겠음",
            "en": "Good trend but stretched short-term — better to catch your breath than chase",
            "ja": "流れは良いが短期的にやや過熱、追うより一呼吸置きたい",
            "zh": "走势不错但短线略过热，比起追击更宜先缓一缓",
            "id": "Tren bagus tapi jangka pendek agak panas — lebih baik menunggu napas",
        },
        {
            "ko": "상승세는 탄탄하지만 고점 부근까지 올라와, 지지 확인이 먼저인 구간",
            "en": "Solid climb, but near the highs — confirm support before anything else",
            "ja": "上昇は堅調だが高値付近まで来ており、サポート確認が先の局面",
            "zh": "涨势稳健但已到高点附近，先确认支撑",
            "id": "Kenaikan cukup solid tapi sudah dekat puncak — pastikan support dulu",
        },
        {
            "ko": "힘은 붙었는데 단기 과열권 진입, 윗꼬리 물리지 않게 조심할 자리",
            "en": "Momentum is there but it's entered an overheated zone — watch out for upper wicks",
            "ja": "勢いは付いたが短期的な過熱圏に入った、上ヒゲに注意したい位置",
            "zh": "动能有了但进入短线过热区，留意别吃到上影线",
            "id": "Momentum ada tapi sudah masuk zona panas — hati-hati agar tidak kena sumbu atas",
        },
    ],
    "a_sup": [
        {
            "ko": "상위권 흐름 유지 중 지지 참고대까지 내려온 자리, 방향 확인이 먼저",
            "en": "Still holding upper-tier form and back at the support zone — first check the direction",
            "ja": "上位圏の流れを維持しつつサポート参考帯まで下がった位置、方向確認が先",
            "zh": "仍保持高级别走势并回到支撑参考区，先确认方向",
            "id": "Masih bertahan di kelompok atas dan kembali ke zona support — pastikan arahnya dulu",
        },
        {
            "ko": "A티어답게 버티고 있지만, 지지선에서 힘을 보여줘야 반등이 이어짐",
            "en": "Holding up like an A-tier, but it needs to show strength at support for a bounce to follow",
            "ja": "Aティアらしく粘っているが、サポートで力を示してこそ反発が続く",
            "zh": "不愧为A级仍在坚守，但要在支撑处显出力量反弹才能延续",
            "id": "Bertahan seperti layaknya tier A, tapi harus menunjukkan kekuatan di support agar pantulannya berlanjut",
        },
    ],
    "a_flow": [
        {
            "ko": "수급이 붙으며 힘을 키우는 흐름, 거래가 유지되는지 확인하면 좋은 구간",
            "en": "Building strength as flow comes in — worth checking whether volume holds up",
            "ja": "需給が付いて勢いを増す流れ、出来高が維持されるか確認したい局面",
            "zh": "资金流跟上、动能增强，值得确认成交量能否维持",
            "id": "Kekuatannya bertambah seiring arus masuk — layak cek apakah volumenya bertahan",
        },
        {
            "ko": "거래량이 받쳐주는 A티어 흐름, 이 흐름이 이어질지가 관건",
            "en": "An A-tier move with volume behind it — the question is whether it lasts",
            "ja": "出来高に支えられたAティアの流れ、これが続くかが鍵",
            "zh": "有成交量支撑的A级走势，能否延续是关键",
            "id": "Gerakan tier A dengan dukungan volume — kuncinya apakah ini berlanjut",
        },
    ],
    "a_rs": [
        {
            "ko": "지수보다 앞서가는 상대강도가 눈에 띄는 자리, 추세가 이어질지 체크",
            "en": "Standout relative strength versus the index — check whether the trend carries on",
            "ja": "指数を上回る相対的な強さが目立つ位置、トレンドが続くかチェック",
            "zh": "相对指数的强势很显眼，留意趋势能否延续",
            "id": "Kekuatan relatif terhadap indeks menonjol — cek apakah trennya berlanjut",
        },
        {
            "ko": "시장 대비 힘이 남다른 흐름, 과열만 아니면 지켜볼 만한 구간",
            "en": "Stronger than the market — a spot worth following as long as it isn't overheated",
            "ja": "市場と比べて力が際立つ流れ、過熱でなければ追いたい局面",
            "zh": "相比市场更显强势，只要不过热就值得关注",
            "id": "Lebih kuat dari pasar — layak diikuti selama tidak kepanasan",
        },
    ],
    "a_val": [
        {
            "ko": "밸류 부담이 덜한 편, 흐름이 받쳐주면 매력이 있는 구간",
            "en": "Valuation isn't stretched — attractive if the trend holds up",
            "ja": "バリュエーションの負担が軽め、流れが支えれば魅力ある局面",
            "zh": "估值负担较轻，走势若撑住就有吸引力",
            "id": "Valuasi tidak memberatkan — menarik bila trennya bertahan",
        },
        {
            "ko": "저평가 매력이 남아 있는 흐름, 추세가 꺾이지 않는지가 관건",
            "en": "Still offers value appeal — the key is whether the trend stays intact",
            "ja": "割安魅力が残る流れ、トレンドが崩れないかが鍵",
            "zh": "仍留有低估值吸引力，趋势是否走坏是关键",
            "id": "Masih ada daya tarik valuasi — kuncinya apakah trennya tetap terjaga",
        },
    ],
    "a_core": [
        {
            "ko": "흐름은 양호하게 버티는 중, 거래량이 받쳐주는지 한 번 더 보면 좋은 구간",
            "en": "Holding up well — worth one more look at whether volume backs it up",
            "ja": "流れは良好に維持、出来高が支えているかもう一度確認したい局面",
            "zh": "走势保持良好，值得再确认成交量是否跟上",
            "id": "Bertahan dengan baik — layak cek lagi apakah volume ikut mendukung",
        },
        {
            "ko": "A티어 흐름 유지 중, 방향을 한 번 더 확인하면 좋은 자리",
            "en": "Holding its A-tier form — a good spot to double-check the direction",
            "ja": "Aティアの流れを維持中、方向をもう一度確認したい位置",
            "zh": "保持A级走势，值得再确认方向",
            "id": "Masih mempertahankan bentuk tier A — tempat yang baik untuk cek arah lagi",
        },
    ],

    # ---- B 티어 ----
    "b_ext": [
        {
            "ko": "최근 반등이 제법 강했지만, 추세 전환인지 과열인지 확인이 먼저",
            "en": "The recent bounce was strong — first work out whether it's a turnaround or just overheated",
            "ja": "直近の反発は強かったが、転換か過熱か確認が先",
            "zh": "近期反弹不弱，但先要看清是趋势反转还是短线过热",
            "id": "Pantulan terakhir cukup kuat — pastikan dulu ini pembalikan tren atau sekadar kepanasan",
        },
        {
            "ko": "짧게 확 오른 흐름, 윗꼬리 위험이 있어 추격은 조심스러운 구간",
            "en": "A quick spike — chasing here is risky with upper-wick potential",
            "ja": "短く急伸した流れ、上ヒゲのリスクがあり追うのは慎重に",
            "zh": "短时间急涨，存在上影线风险，追击需谨慎",
            "id": "Naik cepat dalam waktu singkat — mengejar di sini rawan sumbu atas",
        },
    ],
    "b_sup": [
        {
            "ko": "지지 참고대 부근까지 내려왔지만, 방향 확인 전엔 성급한 판단은 이르다",
            "en": "Back near the support zone, but too early to call it until direction clears up",
            "ja": "サポート参考帯付近まで下がったが、方向確認前に早計は禁物",
            "zh": "已回落到支撑参考区附近，方向确认前不宜操之过急",
            "id": "Sudah dekat zona support, tapi terlalu dini sebelum arahnya jelas",
        },
        {
            "ko": "지지 참고대에서 반등을 시도하는 자리, 버텨주는지가 관건",
            "en": "Testing for a bounce at the support zone — whether it holds is the key",
            "ja": "サポート参考帯で反発を試す位置、耐えられるかが鍵",
            "zh": "正在支撑参考区尝试反弹，能否守住是关键",
            "id": "Mencoba memantul di zona support — kuncinya apakah bertahan",
        },
    ],
    "b_below": [
        {
            "ko": "200일선 아래에 머무는 흐름, 추세가 돌아서려면 시간이 좀 더 필요해 보임",
            "en": "Stuck below the 200-day line — the trend needs more time to turn",
            "ja": "200日線の下に留まる流れ、トレンドが転じるにはまだ時間が要りそう",
            "zh": "仍停留在200日均线下方，趋势要扭转还需一些时间",
            "id": "Masih di bawah garis 200 hari — trennya butuh waktu lebih untuk berbalik",
        },
        {
            "ko": "아직 장기 추세는 아래쪽, 지지에서 버티는 힘부터 봐야 할 구간",
            "en": "Long-term trend is still down — first watch whether it can hold its support",
            "ja": "長期トレンドはまだ下向き、サポートで耐える力から見たい局面",
            "zh": "长期趋势仍向下，先看支撑处能否撑住",
            "id": "Tren jangka panjang masih turun — lihat dulu apakah mampu bertahan di support",
        },
    ],
    "b_rs": [
        {
            "ko": "지수 대비 강한 흐름이지만 아직은 지켜보는 게 어울리는 자리, 추세 전환 확인",
            "en": "Holding up better than the index, but still a watch-first spot until a turn is confirmed",
            "ja": "指数より粘っているがまだ様子見が似合う位置、転換の確認を",
            "zh": "相对指数偏强，但仍是先观望更合适的阶段，等趋势反转确认",
            "id": "Lebih bertahan dibanding indeks, tapi masih cocok untuk dipantau sampai pembalikan terkonfirmasi",
        },
        {
            "ko": "상대적으로 버티는 힘이 좋은 편, 흐름이 이어지는지 지켜볼 구간",
            "en": "Relative strength is decent — watch whether the move builds from here",
            "ja": "相対的な粘りは悪くない、流れが続くか見たい局面",
            "zh": "相对抗跌能力不错，看这股走势能否延续",
            "id": "Kekuatan relatifnya lumayan — lihat apakah gerakannya berlanjut",
        },
    ],
    "b_val": [
        {
            "ko": "가격 부담은 덜하지만 추세가 붙어야 의미가 생기는 구간",
            "en": "Valuation is reasonable, but it needs a trend to matter",
            "ja": "価格の負担は軽いが、トレンドが付いてこそ意味が出る局面",
            "zh": "价格负担不重，但要有趋势跟上才有意义",
            "id": "Harganya tidak memberatkan, tapi butuh tren agar berarti",
        },
        {
            "ko": "저평가 매력은 있으나 아직 흐름이 약해, 방향이 잡히길 기다리는 자리",
            "en": "Cheap for a reason — wait for direction to settle before giving it weight",
            "ja": "割安魅力はあるが流れがまだ弱く、方向が定まるのを待ちたい位置",
            "zh": "虽具低估值吸引力但走势仍弱，等待方向明朗",
            "id": "Ada daya tarik murahnya, tapi arusnya masih lemah — tunggu arahnya jelas",
        },
    ],
    "b_calm": [
        {
            "ko": "변동성은 낮게 잠잠하지만 방향이 아직 안 잡힌 구간, 거래가 붙는지 확인",
            "en": "Quiet and low-volatility, but direction hasn't emerged — watch whether volume picks up",
            "ja": "変動性は低く静かだが方向がまだ定まらない局面、出来高が付くか確認",
            "zh": "波动低、很安静，但方向尚未明朗，看成交量是否放大",
            "id": "Tenang dengan volatilitas rendah, tapi arahnya belum jelas — lihat apakah volumenya naik",
        },
        {
            "ko": "조용히 횡보 중, 수급이 한쪽으로 쏠리면 그때 봐도 늦지 않은 자리",
            "en": "Drifting sideways quietly — no rush to react until flow leans one way",
            "ja": "静かに横ばい中、需給がどちらかに寄ってから見ても遅くない位置",
            "zh": "安静横盘，等资金流偏向一边再看也不迟",
            "id": "Bergerak menyamping dengan tenang — tak perlu buru-buru sebelum arus condong ke satu sisi",
        },
    ],
    "b_core": [
        {
            "ko": "방향은 아직 반반, 수급이 한쪽으로 쏠리는지 확인이 먼저",
            "en": "Setup is still split — wait for flow to pick a side",
            "ja": "方向感はまだ半々、需給がどちらかに寄るか確認が先",
            "zh": "方向仍五五开，先看资金流往哪边靠拢",
            "id": "Arah masih imbang — tunggu arus memilih satu sisi dulu",
        },
        {
            "ko": "B티어 중간 흐름, 뚜렷한 방향이 나올 때까지는 지켜보는 편",
            "en": "Middle-of-the-pack B-tier — better to watch until a clear direction shows",
            "ja": "Bティア中位の流れ、はっきりした方向が出るまでは様子見が無難",
            "zh": "B级中游走势，方向明确前先观望更稳妥",
            "id": "Tier B kelas menengah — lebih baik menunggu sampai arahnya jelas",
        },
    ],

    # ---- C 티어 ----
    "c_ext_flow": [
        {
            "ko": "약세 구간에서 거래까지 붙어 반등한 자리, 추세 전환인지 확인이 먼저",
            "en": "Bouncing in a weak zone with volume behind it — first confirm whether the trend has turned",
            "ja": "弱い局面で出来高を伴い反発した位置、トレンド転換か確認が先",
            "zh": "弱势区间里放量反弹，先确认是否趋势反转",
            "id": "Memantul di zona lemah dengan dukungan volume — pastikan dulu apakah trennya berbalik",
        },
        {
            "ko": "거래량 실린 반등이지만 C티어 흐름, 과열 추격은 피하는 게 나음",
            "en": "A volume-backed bounce, but still a C-tier setup — avoid chasing the heat",
            "ja": "出来高を伴う反発だがCティアの流れ、過熱した追いかけは避けたい",
            "zh": "虽有成交量支撑反弹，但仍属C级走势，避免追高",
            "id": "Pantulan dengan volume, tapi masih tier C — hindari mengejar saat panas",
        },
    ],
    "c_ext": [
        {
            "ko": "약세 흐름 속 단기 과열 반등, 추격보다 지켜보는 편이 낫겠음",
            "en": "An overheated short-term bounce within a weak trend — better to watch than chase",
            "ja": "弱い流れの中の短期的な過熱反発、追うより様子見が良さそう",
            "zh": "弱势格局中的短线过热反弹，比起追击更宜观望",
            "id": "Pantulan jangka pendek yang kepanasan di tengah tren lemah — lebih baik memantau daripada mengejar",
        },
        {
            "ko": "잠깐 튀는 흐름이지만 추세는 아직 약세, 열기가 식으면 다시 눌릴 수 있음",
            "en": "A brief pop, but the trend is still weak — it could sag again once the heat fades",
            "ja": "一時的に跳ねたがトレンドはまだ弱く、熱が冷めれば再び押されうる",
            "zh": "虽然短线冒头，但趋势仍弱，热度退去后可能再度回落",
            "id": "Melonjak sebentar, tapi trennya masih lemah — bisa tertekan lagi setelah panasnya reda",
        },
        {
            "ko": "단기 반등이 제법 올라왔지만, 저점을 높이는지 확인 전엔 조심스러움",
            "en": "The bounce has come far for a short-term move — be careful until it proves higher lows",
            "ja": "短期反発がそれなりに上がったが、安値を切り上げるか確認前は慎重に",
            "zh": "短线反弹幅度不小，但确认能抬高底部之前需谨慎",
            "id": "Pantulannya sudah cukup tinggi untuk jangka pendek — hati-hati sampai terbukti membuat low lebih tinggi",
        },
    ],
    "c_sup_dry": [
        {
            "ko": "지지 부근까지 내려왔는데 거래도 마른 흐름, 반등 힘이 붙는지 봐야 함",
            "en": "Down at support but volume has dried up — wait to see if bounce strength appears",
            "ja": "サポート付近まで下がったが出来高も細っており、反発力が付くか見たい",
            "zh": "已跌到支撑附近但成交量也枯竭，要看反弹力量能否出现",
            "id": "Sudah turun ke support tapi volumenya mengering — lihat apakah tenaga pantulnya muncul",
        },
        {
            "ko": "거래가 실리지 않은 지지 자리, 이대로면 지지가 무너질 수도 있는 구간",
            "en": "Support without volume behind it — it could give way if nothing changes",
            "ja": "出来高の伴わないサポート位置、このままだと下抜けもありうる局面",
            "zh": "成交量跟不上的支撑位，照这样下去支撑也可能失守",
            "id": "Support tanpa dukungan volume — bisa jebol kalau tidak ada perubahan",
        },
    ],
    "c_sup": [
        {
            "ko": "약세 구간에서 지지 참고대까지 내려온 자리, 버텨주는지가 첫 관전 포인트",
            "en": "Back down at the support zone within a weak trend — whether it holds is the first thing to watch",
            "ja": "弱い局面でサポート参考帯まで下がった位置、耐えられるかが最初の注目点",
            "zh": "弱势格局中回落到支撑参考区，能否撑住是第一观察点",
            "id": "Kembali ke zona support dalam tren lemah — apakah bertahan jadi hal pertama yang dipantau",
        },
        {
            "ko": "약세지만 지지 참고대에서 버티는 중, 반등이 나올지 지켜보는 구간",
            "en": "Weak overall but holding at the support zone — watch whether a bounce shows up",
            "ja": "弱含みだがサポート参考帯で耐えている、反発が出るか見たい局面",
            "zh": "虽偏弱但在支撑参考区撑住了，看是否会出现反弹",
            "id": "Lemah tapi masih bertahan di zona support — lihat apakah muncul pantulan",
        },
    ],
    "c_below_wild": [
        {
            "ko": "변동성이 크고 200일선 아래에 머무는 흐름, 아직 흔들릴 자리가 많음",
            "en": "Volatile and stuck below the 200-day line — still plenty of room to swing",
            "ja": "変動性が大きく200日線の下に留まる流れ、まだ揺れやすい局面",
            "zh": "波动大且停留在200日均线下方，仍有不少震荡空间",
            "id": "Volatil dan masih di bawah garis 200 hari — masih banyak ruang untuk bergejolak",
        },
        {
            "ko": "출렁임이 큰 하락 추세, 바닥을 다질 때까지는 지켜보는 편",
            "en": "A choppy downtrend — better to watch until a base forms",
            "ja": "値動きの荒い下落トレンド、底固めまでは様子見が無難",
            "zh": "震荡剧烈的下行趋势，筑底完成前先观望更稳妥",
            "id": "Tren turun yang bergejolak — lebih baik menunggu sampai dasarnya terbentuk",
        },
    ],
    "c_below_dry": [
        {
            "ko": "약세 흐름에 거래까지 마른 자리, 회복 신호가 보일 때까지는 지켜보는 쪽",
            "en": "Weak trend with volume dried up — better to watch until a recovery sign shows",
            "ja": "弱い流れに出来高も細った局面、回復の兆しが見えるまで様子見が無難",
            "zh": "走势偏弱且成交量枯竭，见到回暖信号前先观望更稳妥",
            "id": "Tren lemah dengan volume mengering — lebih baik menunggu sampai tanda pemulihan muncul",
        },
        {
            "ko": "관심이 식어가는 흐름, 거래가 다시 붙는지가 첫 확인 포인트",
            "en": "Interest is fading — whether volume returns is the first thing to check",
            "ja": "関心が薄れていく流れ、出来高が戻るかが最初の確認ポイント",
            "zh": "关注度在下降，成交量是否回升是第一个确认点",
            "id": "Minatnya menyusut — apakah volume kembali menjadi poin cek pertama",
        },
    ],
    "c_below_lag": [
        {
            "ko": "지수보다도 못 가는 흐름, 힘이 돌아올 때까지는 지켜보는 편",
            "en": "Lagging even the index — better to watch until strength returns",
            "ja": "指数にも劣る流れ、力が戻るまで様子見が無難",
            "zh": "连指数都跑不过，等力量回来前先观望更稳妥",
            "id": "Tertinggal bahkan dari indeks — lebih baik memantau sampai kekuatannya kembali",
        },
        {
            "ko": "상대적으로도 뒤처진 자리, 추세가 돌아서는 신호가 아직 없음",
            "en": "Behind the market on relative strength too — no sign of a turnaround yet",
            "ja": "相対的にも見劣りする位置、転換の兆しはまだ見えない",
            "zh": "相对强弱也落后，尚未看到趋势反转信号",
            "id": "Tertinggal juga secara kekuatan relatif — belum ada tanda pembalikan",
        },
    ],
    "c_below": [
        {
            "ko": "이름값만 보고 들어가기엔 아직 바닥 다진 신호 부족",
            "en": "Big name alone isn't enough yet — no clear base or reversal footprint",
            "ja": "知名度だけで入るにはまだ底固めの兆しが足りない",
            "zh": "只看名气还太早，低位筑底信号仍不足",
            "id": "Nama besar saja belum cukup — belum ada jejak pembentukan dasar",
        },
        {
            "ko": "200일선 아래 약세 흐름, 서두르기보다 기다림이 어울리는 구간",
            "en": "Weak and below the 200-day line — patience suits this spot better than haste",
            "ja": "200日線の下で弱含む流れ、急ぐより待つ方が似合う局面",
            "zh": "200日均线下方走势偏弱，与其着急不如耐心等待",
            "id": "Lemah di bawah garis 200 hari — sabar lebih cocok di sini daripada terburu-buru",
        },
    ],
    "c_weak": [
        {
            "ko": "200일선은 간신히 버티고 있지만 힘이 빠진 흐름, 방향 확인이 먼저",
            "en": "Barely holding above the 200-day line with fading strength — first check the direction",
            "ja": "200日線はかろうじて維持しているが勢いが落ちた流れ、方向確認が先",
            "zh": "勉强守在200日均线上方但动能减弱的走势，先确认方向",
            "id": "Bertahan tipis di atas garis 200 hari tapi kekuatannya melemah — pastikan arahnya dulu",
        },
        {
            "ko": "겉으로는 버티는 듯해도 추세가 약한 자리, 반등 확신이 아직 부족",
            "en": "Looks steady on the surface, but the trend is weak — not enough conviction for a bounce yet",
            "ja": "見た目は耐えているがトレンドは弱い位置、反発への確信はまだ薄い",
            "zh": "表面看似撑住但趋势偏弱，对反弹的信心仍不足",
            "id": "Terlihat bertahan di permukaan, tapi trennya lemah — keyakinan pantulan masih kurang",
        },
    ],

    # ---- ETF 전용 ----
    "etf_leverage": [
        {
            "ko": "레버리지·인버스는 변동성 잠식이 커서 장기 보유와는 거리 있음",
            "en": "Leverage or inverse — volatility decay makes it a short-term tool at best",
            "ja": "レバレッジ・インバースは変動性の目減りが大きく、長期保有向きではない",
            "zh": "杠杆·反向产品波动损耗大，不适合长期持有",
            "id": "Leverage atau inverse — peluruhan volatilitas membuatnya hanya untuk jangka pendek",
        },
        {
            "ko": "지수 배수로 움직이는 상품, 짧게 보고 움직임을 관리해야 하는 성격",
            "en": "Moves at a multiple of the index — meant to be watched closely over short stretches",
            "ja": "指数の倍数で動く商品、短い期間で値動きを管理する性格",
            "zh": "按指数倍数波动的产品，适合短线盯盘管理",
            "id": "Bergerak dengan kelipatan indeks — ditujukan untuk dipantau dalam jangka pendek",
        },
    ],
    "etf_cash": [
        {
            "ko": "현금성·단기채라 변동성은 낮지만 자본 차익 성격과는 다름",
            "en": "Cash-like or short-term bond — low volatility, not built for capital gains",
            "ja": "現金・短期債タイプで変動は低いが、値上がり益向けの性格ではない",
            "zh": "现金类·短债品种波动低，但并非追求资本利得的产品",
            "id": "Seperti kas atau obligasi jangka pendek — volatilitas rendah, bukan untuk capital gain",
        },
        {
            "ko": "예금에 가까운 성격, 등급보다는 이자·파킹 용도로 보는 상품",
            "en": "Closer to a deposit — think of it as a parking spot for cash rather than a growth play",
            "ja": "預金に近い性格で、格付より利息・待避の用途で見る商品",
            "zh": "更接近存款性质，比起分级更适合当利息·停泊用途来看",
            "id": "Lebih mirip deposito — anggap sebagai tempat parkir dana, bukan untuk pertumbuhan",
        },
    ],
    "etf_bond_sa": [
        {
            "ko": "금리 흐름을 타는 채권형, 주식처럼 오르내리지 않는다는 점 참고",
            "en": "Driven by rates rather than equities — a different engine from stocks",
            "ja": "金利の流れに沿う債券型、株式とは値動きの理由が違う点に留意",
            "zh": "跟随利率走势的债券型，与股票涨跌逻辑不同需留意",
            "id": "Obligasi yang digerakkan suku bunga — mesinnya berbeda dari saham",
        },
        {
            "ko": "금리 방향이 성과를 가르는 채권형, 주식과 움직임이 다른 상품",
            "en": "For bond ETFs, the rate direction does the driving — different behavior from equities",
            "ja": "金利の方向が成果を分ける債券型、株式とは動きが異なる商品",
            "zh": "利率方向决定表现的债券型，走势与股票不同",
            "id": "Arah suku bunga menentukan kinerja obligasi — gerakannya berbeda dari saham",
        },
    ],
    "etf_bond_weak": [
        {
            "ko": "금리가 버텨주지 못한 채권형, 방향 확인 전엔 지켜보는 편",
            "en": "Rates aren't lending a hand — better to watch until the direction clears",
            "ja": "金利が追い風になっていない債券型、方向確認までは様子見が無難",
            "zh": "利率未能给力的债券型，方向确认前先观望更稳妥",
            "id": "Suku bunga belum menopang — lebih baik menunggu arahnya jelas",
        },
        {
            "ko": "금리 흐름이 우호적이지 않은 채권형, 서두를 이유가 적은 구간",
            "en": "Rate backdrop isn't friendly for bonds here — little reason to hurry",
            "ja": "金利環境が追い風でない債券型、急ぐ理由が少ない局面",
            "zh": "利率环境对债券不利，缺乏着急进场的理由",
            "id": "Latar suku bunga tidak bersahabat untuk obligasi — sedikit alasan untuk terburu-buru",
        },
    ],
    "etf_commodity": [
        {
            "ko": "원자재 가격에 그대로 얹혀가는 상품, 주식과 움직이는 이유가 다름",
            "en": "Moves with the commodity itself — a different driver from equities",
            "ja": "商品価格にそのまま連動する商品、株式とは動く理由が違う",
            "zh": "直接跟随商品价格的产品，与股票涨跌的驱动因素不同",
            "id": "Bergerak mengikuti harga komoditas — pemicunya berbeda dari saham",
        },
        {
            "ko": "상품 가격을 그대로 따라가는 ETF, 금리·달러에도 민감한 상품",
            "en": "Tracks the commodity price directly — sensitive to rates and the dollar too",
            "ja": "商品価格にそのまま連動するETF、金利・ドルにも敏感な商品",
            "zh": "直接跟踪商品价格的ETF，对利率和美元也敏感",
            "id": "Mengikuti harga komoditas secara langsung — juga peka terhadap suku bunga dan dolar",
        },
    ],
    "etf_dividend_sa": [
        {
            "ko": "배당·인컴 성격이 짙은 흐름, 시세 차익보다 꾸준함 쪽으로 보는 상품",
            "en": "Leans on dividends and income — judge it by consistency, not just price",
            "ja": "配当・インカムの性格が強い流れ、値上がりより安定感で見る商品",
            "zh": "股息·收益属性更明显，比起价差更看重持续性",
            "id": "Kental unsur dividen dan pendapatan — nilainya dari konsistensi, bukan sekadar harga",
        },
        {
            "ko": "꾸준히 배당을 쌓는 쪽, 가격 탄력보다 꾸준함에서 가치를 찾는 상품",
            "en": "Built to stack dividends steadily — its value is in consistency rather than price swings",
            "ja": "配当をコツコツ積むタイプ、値動きより安定感に価値を見る商品",
            "zh": "偏重稳定派息，价值在持续性而非价格弹性",
            "id": "Dirancang untuk mengumpulkan dividen secara stabil — nilainya pada konsistensi, bukan lonjakan harga",
        },
    ],
}

# 상태별 변주 수
VARIANTS = {st: len(rows) for st, rows in POOLS.items()}


def _build_texts():
    out = {}
    for st, rows in POOLS.items():
        for i, row in enumerate(rows):
            out[f"{st}__{i}"] = row
    return out


# 펼친 문구 테이블 — 키 = "상태__변주index" (JS OL_DATA.texts · compare boot JSON 공용)
TEXTS = _build_texts()
DEFAULT_KEY = "c_below__0"

_RANK = {"S": 3, "A": 2, "B": 1, "C": 0}


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    return f


def _rank(g):
    return _RANK.get(str(g or "").upper(), -1)


def ticker_hash(ticker):
    """티커 문자열 해시 — JS olHash 와 동일: sum(ord(c))."""
    return sum(ord(c) for c in str(ticker or ""))


def _pick(state, ticker):
    """상태 + 티커 해시 변주 → 최종 문구 키("상태__index")."""
    n = VARIANTS.get(state, 1)
    return f"{state}__{ticker_hash(ticker) % n}"


def _is_extended(close, sup_avg, pos250, rsi, high250):
    """상단/고점 부근(과열) 판정 — 250일 위치 80%+ · RSI 70+ · 250일 고점 98%+ · 지지 평균 위 +7%."""
    if close is None:
        return False
    if pos250 is not None and pos250 >= 80:
        return True
    if rsi is not None and rsi >= 70:
        return True
    if high250 is not None and high250 > 0 and close >= high250 * 0.98:
        return True
    if sup_avg is not None and sup_avg > 0 and close >= sup_avg * 1.07:
        return True
    return False


def _near_sup(close, sup_max):
    return close is not None and sup_max is not None and close <= sup_max * 1.005


def _uni(s, key):
    for u in s.get("unified") or []:
        if isinstance(u, dict) and u.get("key") == key:
            return _num(u.get("score"))
    return None


def _ge(v, T, key):
    return v is not None and T.get(key) is not None and v >= T[key]


def _le(v, T, key):
    return v is not None and T.get(key) is not None and v <= T[key]


def _state_stock(s):
    """주식 1줄평 세부 상태 — 규칙 순서가 곧 우선순위다. (script.js olBaseStock 과 동일)"""
    g = str(s.get("grade") or "").upper()
    prev = s.get("prev") or {}
    pg = str(prev.get("grade") or "").upper()
    changed = bool(s.get("grade_changed"))
    lv = s.get("levels") or {}
    ind = s.get("indicators") or {}
    feat = ((s.get("v8") or {}).get("features")) or {}
    flags = s.get("flags") or {}
    if flags.get("new_listing"):
        return "new_listing"
    if changed and g == "S" and pg in ("B", "C"):
        return "s_jump"
    if changed and g == "A" and pg in ("B", "C"):
        return "a_jump"
    if changed and pg and g and _rank(pg) > _rank(g):
        return {"A": "a_down", "B": "b_down", "C": "c_down"}.get(g, "c_down")
    close = _num(s.get("close"))
    sup_avg = _num(lv.get("support_avg"))
    sup_max = _num(lv.get("support_max"))
    rsi = _num(ind.get("rsi"))
    pos250 = _num(feat.get("pos250"))
    high250 = _num(ind.get("high250"))
    atr = _num(ind.get("atr_pct"))
    abv = _num(feat.get("abv200"))
    ext = _is_extended(close, sup_avg, pos250, rsi, high250)
    ns = _near_sup(close, sup_max)
    T = TH_STOCK.get(g) or {}
    flow = _uni(s, "flow")
    rs = _uni(s, "rs")
    val = _uni(s, "val")
    if g == "S":
        if ext:
            if _ge(flow, T, "flow_hi"):
                return "s_ext_flow"
            if _le(atr, T, "atr_lo"):
                return "s_ext_calm"
            return "s_ext"
        if ns:
            return "s_sup"
        if _ge(flow, T, "flow_hi"):
            return "s_flow"
        return "s_core"
    if g == "A":
        if ext:
            return "a_ext"
        if ns:
            return "a_sup"
        if _ge(flow, T, "flow_hi"):
            return "a_flow"
        if _ge(rs, T, "rs_hi"):
            return "a_rs"
        if _ge(val, T, "val_hi"):
            return "a_val"
        return "a_core"
    if g == "B":
        if ext:
            return "b_ext"
        if ns:
            return "b_sup"
        if abv is not None and abv == 0:
            return "b_below"
        if _ge(rs, T, "rs_hi"):
            return "b_rs"
        if _ge(val, T, "val_hi"):
            return "b_val"
        if _le(atr, T, "atr_lo"):
            return "b_calm"
        return "b_core"
    # C 티어(및 그 외)
    if ext:
        if _ge(flow, T, "flow_hi"):
            return "c_ext_flow"
        return "c_ext"
    if ns:
        if _le(flow, T, "flow_lo"):
            return "c_sup_dry"
        return "c_sup"
    if abv is not None and abv == 0:
        if _ge(atr, T, "atr_hi"):
            return "c_below_wild"
        if _le(flow, T, "flow_lo"):
            return "c_below_dry"
        if _le(rs, T, "rs_lo"):
            return "c_below_lag"
        return "c_below"
    return "c_weak"


def _state_etf(it):
    """ETF 1줄평 세부 상태 — 자산군 특성(레버리지·현금성·원자재·채권)을 먼저 보고, 나머지는 티어 규칙. (script.js olBaseEtf 와 동일)"""
    g = str(it.get("grade") or "").upper()
    prev = it.get("prev") or {}
    pg = str(prev.get("grade") or "").upper()
    changed = bool(it.get("grade_changed"))
    flags = it.get("flags") or {}
    grp = str(it.get("group") or "")
    cat = str(it.get("cat") or "")
    lv = it.get("levels") or {}
    ind = it.get("indicators") or {}
    feat = ((it.get("v8") or {}).get("features")) or {}
    if flags.get("new_listing"):
        return "new_listing"
    if changed and g == "S" and pg in ("B", "C"):
        return "s_jump"
    if changed and g == "A" and pg in ("B", "C"):
        return "a_jump"
    if changed and pg and g and _rank(pg) > _rank(g):
        return {"A": "a_down", "B": "b_down", "C": "c_down"}.get(g, "c_down")
    if flags.get("leveraged") or cat == "inverse":
        return "etf_leverage"
    if cat == "cash":
        return "etf_cash"
    if flags.get("commodity") or "commodity" in grp or cat == "commodity":
        return "etf_commodity"
    if flags.get("bond") or "bond" in grp or "bond" in cat:
        return "etf_bond_sa" if g in ("S", "A") else "etf_bond_weak"
    close = _num(it.get("close"))
    sup_avg = _num(lv.get("support_avg"))
    sup_max = _num(lv.get("support_max"))
    rsi = _num(ind.get("rsi"))
    pos250 = _num(feat.get("pos250"))
    high250 = _num(ind.get("high250"))
    atr = _num(ind.get("atr_pct"))
    abv = _num(feat.get("abv200"))
    ext = _is_extended(close, sup_avg, pos250, rsi, high250)
    ns = _near_sup(close, sup_max)
    T = TH_ETF.get(g) or {}
    flow = _uni(it, "flow")
    rs = _uni(it, "rs")
    val = _uni(it, "val")
    if g == "S":
        if ext:
            if _ge(flow, T, "flow_hi"):
                return "s_ext_flow"
            if _le(atr, T, "atr_lo"):
                return "s_ext_calm"
            return "s_ext"
        if ns:
            return "s_sup"
        if cat == "dividend":
            return "etf_dividend_sa"
        if _ge(flow, T, "flow_hi"):
            return "s_flow"
        return "s_core"
    if g == "A":
        if ext:
            return "a_ext"
        if ns:
            return "a_sup"
        if cat == "dividend":
            return "etf_dividend_sa"
        if _ge(flow, T, "flow_hi"):
            return "a_flow"
        if _ge(rs, T, "rs_hi"):
            return "a_rs"
        if _ge(val, T, "val_hi"):
            return "a_val"
        return "a_core"
    if g == "B":
        if ext:
            return "b_ext"
        if ns:
            return "b_sup"
        if abv is not None and abv == 0:
            return "b_below"
        if _ge(rs, T, "rs_hi"):
            return "b_rs"
        if _ge(val, T, "val_hi"):
            return "b_val"
        if _le(atr, T, "atr_lo"):
            return "b_calm"
        return "b_core"
    if ext:
        if _ge(flow, T, "flow_hi"):
            return "c_ext_flow"
        return "c_ext"
    if ns:
        if _le(flow, T, "flow_lo"):
            return "c_sup_dry"
        return "c_sup"
    if abv is not None and abv == 0:
        if _ge(atr, T, "atr_hi"):
            return "c_below_wild"
        if _le(flow, T, "flow_lo"):
            return "c_below_dry"
        if _le(rs, T, "rs_lo"):
            return "c_below_lag"
        return "c_below"
    return "c_weak"


def classify_stock(s):
    """주식 1줄평 최종 키("상태__변주index") — 티커 해시 변주 포함."""
    return _pick(_state_stock(s), s.get("ticker"))


def classify_etf(it):
    """ETF 1줄평 최종 키("상태__변주index") — 티커 해시 변주 포함."""
    return _pick(_state_etf(it), it.get("ticker"))


def stock_one_liner(s):
    """(최종 키, {lang: 문구}) — 주식."""
    key = classify_stock(s)
    return key, TEXTS[key]


def etf_one_liner(it):
    """(최종 키, {lang: 문구}) — ETF."""
    key = classify_etf(it)
    return key, TEXTS[key]


def js_snippet():
    """template.html 인라인 스크립트에 주입할 JS — 문구·라벨·변주 수 테이블(단일 원천)."""
    data = {
        "label": LABEL,
        "texts": TEXTS,
        "counts": VARIANTS,
        "fallback": DEFAULT_KEY,
    }
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return (
        "/* oneliner.js — src/oneliner.py 에서 build_template.py 가 자동 주입 (직접 고치지 말 것) */\n"
        "  var OL_DATA = " + js + ";\n"
        "  function olLabel() { return (OL_DATA.label && (OL_DATA.label[state.lang] || OL_DATA.label.en)) || 'One-liner'; }\n"
        "  function olText(key) { var row = OL_DATA.texts[key] || OL_DATA.texts[OL_DATA.fallback]; return row ? (row[state.lang] || row.en) : ''; }\n"
    )


if __name__ == "__main__":
    import os
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, os.path.join(root, "src"))
    import collections

    d = json.load(open(os.path.join(root, "site", "data", "global_latest.json"), encoding="utf-8"))
    cs = collections.Counter()
    tier_keys = collections.defaultdict(collections.Counter)
    for mk, m in d["markets"].items():
        for s in m.get("stocks") or []:
            k = classify_stock(s)
            cs[k.split("__")[0]] += 1
            tier_keys[str(s.get("grade") or "").upper()][k] += 1
    print("STOCK states:", dict(cs))
    ce = collections.Counter()
    etf_tier_keys = collections.defaultdict(collections.Counter)
    for mk in ("us", "kr", "au", "ca", "hk", "eu", "in", "jp", "tw"):
        p = os.path.join(root, "site", "etf", "data", f"{mk}_latest.json")
        if not os.path.exists(p):
            continue
        for s in json.load(open(p, encoding="utf-8")).get("stocks") or []:
            k = classify_etf(s)
            ce[k.split("__")[0]] += 1
            etf_tier_keys[str(s.get("grade") or "").upper()][k] += 1
    print("ETF states:", dict(ce))
    print("TEXTS keys:", len(TEXTS), "· states:", len(POOLS))
    for g in ("S", "A", "B", "C"):
        print(f"  tier {g}: stock distinct keys {len(tier_keys[g])} · stock+ETF distinct keys {len(set(tier_keys[g]) | set(etf_tier_keys[g]))}")
    used = set(cs) | set(ce)
    unused = [k for k in POOLS if k not in used]
    unused_variants = [k for k in TEXTS if k.split("__")[0] in used and k not in {kk for kk in TEXTS if False}]
    # 실제 선택된 변주 키
    picked = set()
    for mk, m in d["markets"].items():
        for s in m.get("stocks") or []:
            picked.add(classify_stock(s))
    for mk in ("us", "kr", "au", "ca", "hk", "eu", "in", "jp", "tw"):
        p = os.path.join(root, "site", "etf", "data", f"{mk}_latest.json")
        if not os.path.exists(p):
            continue
        for s in json.load(open(p, encoding="utf-8")).get("stocks") or []:
            picked.add(classify_etf(s))
    print("unused states:", unused)
    print("unused variant keys:", [k for k in TEXTS if k not in picked])
