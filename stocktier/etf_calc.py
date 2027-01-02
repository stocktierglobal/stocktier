#!/usr/bin/env python3
"""StockTier ETF 계산기·절세 가이드 빌더 — /etf/calculator/.

  etf_build.py build() 가 가장 마지막에 build_calculator(boot) 를 호출한다.
출력: site/etf/calculator/index.html (정적 · 5개국어 data-lang spans · GA4)
로직: site/etf/assets/calculator.js · 스타일: site/etf/assets/calculator.css
"""
from __future__ import annotations

import html as H
import json
import os
import re

import etf_build as B

LANGS = B.LANGS
ETF = B.ETF
DOMAIN = B.DOMAIN
CALC_URL = DOMAIN + "/etf/calculator/"


# ---------------------------------------------------------------------------
# 5개국어 헬퍼
# ---------------------------------------------------------------------------
def _t5(ko, en, ja, zh, id_):
    return {"ko": ko, "en": en, "ja": ja, "zh": zh, "id": id_}


def L(ko, en, ja, zh, id_):
    """5개국어 <span data-lang> 묶음 (HTML 이스케이프)."""
    return Ld(_t5(ko, en, ja, zh, id_))


def Ld(d):
    return "".join(
        f'<span data-lang="{lg}">{H.escape(str(d.get(lg, d.get("en", ""))), quote=True)}</span>'
        for lg in LANGS
    )


def _flag(mk):
    """etf.js 의 인라인 SVG 국기 FLAGS 맵에서 재사용."""
    p = os.path.join(ETF, "assets", "etf.js")
    try:
        js = open(p, encoding="utf-8").read()
        m = re.search(r"var FLAGS = (\{.*?\});\n", js, re.S)
        d = json.loads(m.group(1))
        return d[mk].replace('class="flag-ic"', 'class="flag-ic" style="width:18px;height:12px;display:inline-block"')
    except Exception:  # noqa: BLE001
        return ""


# ---------------------------------------------------------------------------
# 계좌 유형 텍스트 (버튼 · 설명 · JS 이름)
# ---------------------------------------------------------------------------
ACC_TEXT = {
    "kr_general": {
        "name": _t5("일반계좌 · 국내상장 ETF", "Taxable · KR-listed ETF", "一般口座・国内上場ETF", "普通账户·韩国上市ETF", "Kena pajak · ETF listed KR"),
        "tag": _t5("15.4%", "15.4%", "15.4%", "15.4%", "15,4%"),
        "desc": _t5(
            "국내 상장 해외ETF를 일반계좌에서 운용합니다. 분배금과 매매차익에 15.4% 배당소득세(지방세 포함), 금융소득이 연 2,000만원을 넘으면 종합과세됩니다.",
            "A KR-listed overseas ETF held in a regular taxable account. Distributions and gains are taxed at 15.4% dividend income tax (incl. local tax); financial income above ₩20M a year is aggregated.",
            "国内上場の海外ETFを一般口座で保有します。分配金・譲渡益に15.4%の配当所得税（地方税込）、金融所得が年2,000万ウォンを超えると総合課税になります。",
            "在普通账户持有韩国上市的海外ETF。分配金及差价收益征收15.4%股息所得税（含地方税），金融所得超过年2,000万韩元时综合课税。",
            "ETF luar negeri yang listed di KR di akun kena pajak biasa. Distribusi & keuntungan kena pajak dividen 15,4% (termasuk pajak daerah); pendapatan finansial > ₩20jt/thn dikenai pajak agregat.",
        ),
    },
    "kr_us": {
        "name": _t5("일반계좌 · 미국 직투", "Taxable · US direct", "一般口座・米国株直接", "普通账户·美股直投", "Kena pajak · saham AS langsung"),
        "tag": _t5("22% · 250만 공제", "22% · ₩2.5M credit", "22%・250万控除", "22% · 扣除250万", "22% · bebas ₩2,5jt"),
        "desc": _t5(
            "미국 주식에 직접 투자하는 일반계좌입니다. 양도차익 22%(지방세 포함, 연 250만원 기본공제), 배당 15.4% 과세이며 매년 5월 종합소득세 신고가 필요합니다.",
            "A regular account holding US stocks directly. Capital gains are taxed at 22% (incl. local tax) after a ₩2.5M annual deduction; dividends at 15.4%. An annual tax return is due each May.",
            "米国株に直接投資する一般口座です。譲渡益22%（地方税込・年250万ウォン基礎控除）、配当15.4%課税で、毎年5月に総合所得税の申告が必要です。",
            "直接持有美股的一般账户。资本利得税22%（含地方税，每年250万韩元基本扣除），股息15.4%，每年5月需申报综合所得税。",
            "Akun biasa untuk saham AS langsung. Keuntungan kena pajak 22% (termasuk pajak daerah, potongan tahunan ₩2,5jt), dividen 15,4%, dan wajib lapor pajak setiap Mei.",
        ),
    },
    "kr_isa": {
        "name": _t5("중개형 ISA", "Brokerage ISA", "仲介型ISA", "中介型ISA", "ISA broker"),
        "tag": _t5("9.9% · 200만 비과세", "9.9% · ₩2M exempt", "9.9%・200万非課税", "9.9% · 200万免税", "9,9% · bebas ₩2jt"),
        "desc": _t5(
            "중개형 ISA. 순이익 200만원(서민형·농어민형 400만원)까지 비과세, 초과분은 9.9% 분리과세. 의무가입 3년, 연 2,000만원·총 1억원 한도입니다.",
            "Brokerage ISA. Net gains up to ₩2M (₩4M for low-income/farming types) are tax-free; the excess is taxed at 9.9%. Three-year lock, ₩20M a year and ₩100M in total.",
            "仲介型ISA。純益200万ウォン（低所得・農漁民型は400万）まで非課税、超過分は9.9%分離課税。義務3年、年2,000万ウォン・総1億ウォンが限度です。",
            "中介型ISA。净收益200万韩元（低收入·农渔型400万）以内免税，超出部分9.9%分离课税。义务期3年，年缴存2,000万韩元、总额1亿韩元。",
            "ISA broker. Laba bersih hingga ₩2jt (₩4jt tipe berpenghasilan rendah) bebas pajak, lebihnya 9,9%. Wajib 3 tahun, batas ₩20jt/thn dan total ₩100jt.",
        ),
    },
    "kr_pension": {
        "name": _t5("연금저축 · IRP", "Pension savings · IRP", "年金貯蓄・IRP", "养老金储蓄·IRP", "Tabungan pensiun · IRP"),
        "tag": _t5("3.3~5.5% 과세이연", "3.3–5.5% deferred", "3.3~5.5% 課税繰延", "3.3~5.5% 延税", "3,3–5,5% ditunda"),
        "desc": _t5(
            "연금저축펀드·IRP. 운용 수익은 과세이연되고 인출 시 연금소득세 3.3~5.5%. 납입액은 연 600만원(IRP 합산 900만원)까지 13.2~16.5% 세액공제. 55세 이전 해지 시 기타소득세 16.5%.",
            "Pension savings fund · IRP. Returns are tax-deferred and withdrawals face 3.3–5.5% pension income tax. Contributions get a 13.2–16.5% tax credit up to ₩6M a year (₩9M incl. IRP). Cashing out before 55 triggers 16.5% other-income tax.",
            "年金貯蓄ファンド・IRP。運用益は課税繰延、引出時は年金所得税3.3~5.5%。拠出額は年600万ウォン（IRP合算900万）まで13.2~16.5%の税額控除。55歳前の解約はその他所得税16.5%。",
            "养老金储蓄基金·IRP。收益延税，领取时缴3.3~5.5%年金所得税。年缴存600万韩元（含IRP合计900万）可享13.2~16.5%税额抵免。55岁前解约征16.5%其他所得税。",
            "Dana tabungan pensiun · IRP. Hasil ditunda pajaknya, saat penarikan 3,3–5,5%. Setoran mendapat kredit pajak 13,2–16,5% hingga ₩6jt/thn (₩9jt termasuk IRP). Cair sebelum 55 thn kena pajak penghasilan lain 16,5%.",
        ),
    },
    "us_taxable": {
        "name": _t5("Taxable account", "Taxable account", "課税口座", "应税账户", "Akun kena pajak"),
        "tag": _t5("15%", "15%", "15%", "15%", "15%"),
        "desc": _t5(
            "일반 과세 계좌. 배당·장기 양도차익에 15%를 가정합니다(소득 구간에 따라 0/15/20%).",
            "Regular taxable brokerage account. Assumes 15% on dividends and long-term gains (0/15/20% depending on income).",
            "一般課税口座。配当・長期譲渡益に15%を仮定（所得に応じ0/15/20%）。",
            "普通应税账户。股息和长期资本利得按15%假设（视收入为0/15/20%）。",
            "Akun kena pajak biasa. Mengasumsikan 15% untuk dividen & keuntungan jangka panjang (0/15/20% tergantung penghasilan).",
        ),
    },
    "us_roth": {
        "name": _t5("Roth IRA", "Roth IRA", "Roth IRA", "Roth IRA", "Roth IRA"),
        "tag": _t5("0% · 세후", "0% · after-tax", "0%・税引後", "0% · 税后", "0% · setelah pajak"),
        "desc": _t5(
            "Roth IRA. 세후 납입하고 요건을 갖춘 인출(59½세·5년 규칙)은 원금과 수익 모두 비과세입니다. 2026년 한도 $7,500(50세 이상 +$1,100), 단독 $153k~$168k·부부 $242k~$252k 소득 구간에서 한도가 줄어듭니다.",
            "Roth IRA. Funded with after-tax dollars; qualified withdrawals (age 59½, 5-year rule) of contributions and growth are tax-free. 2026 limit $7,500 (+$1,100 age 50+); phase-out at $153k–$168k single, $242k–$252k MFJ.",
            "Roth IRA。税引後拠出で、要件を満たす引出（59歳6か月・5年ルール）は元本・運用益とも非課税。2026年限度$7,500（50歳以上+$1,100）、単身$153k〜$168k・夫婦$242k〜$252kで枠縮小。",
            "Roth IRA。税后缴存，符合条件（59½岁·5年规则）的取款本金与收益均免税。2026年限额$7,500（50岁以上+$1,100），单身$153k~$168k、已婚$242k~$252k区间递减。",
            "Roth IRA. Disetor setelah pajak; penarikan memenuhi syarat (usia 59½, aturan 5 tahun) bebas pajak untuk pokok & hasil. Batas 2026 $7,500 (+$1,100 usia 50+); phase-out $153k–$168k lajang, $242k–$252k menikah.",
        ),
    },
    "us_trad_ira": {
        "name": _t5("Traditional IRA", "Traditional IRA", "Traditional IRA", "Traditional IRA", "Traditional IRA"),
        "tag": _t5("22% · 인출", "22% · withdrawal", "22%・引出時", "22% · 取款时", "22% · penarikan"),
        "desc": _t5(
            "Traditional IRA. 세전 납입을 가정하고 인출 시 일반소득세 22%를 가정합니다. 2026년 한도 $7,500, 직장 연금이 있으면 소득 구간(단독 $81k~$91k·부부 $129k~$149k)에 따라 공제가 줄어듭니다.",
            "Traditional IRA. Assumes pre-tax contributions and 22% ordinary income tax at withdrawal. 2026 limit $7,500; the deduction phases out if a workplace plan covers you ($81k–$91k single, $129k–$149k MFJ).",
            "Traditional IRA。税引前拠出とし、引出時に普通所得税22%を仮定。2026年限度$7,500、勤務先プランがある場合は所得（単身$81k〜$91k・夫婦$129k〜$149k）で控除が縮小。",
            "Traditional IRA。按税前缴存、领取时普通所得税22%假设。2026年限额$7,500；有雇主退休计划时，扣除随收入递减（单身$81k~$91k、已婚$129k~$149k）。",
            "Traditional IRA. Mengasumsikan setoran sebelum pajak dan pajak penghasilan biasa 22% saat penarikan. Batas 2026 $7,500; pengurangan menurun jika punya rencana kerja ($81k–$91k lajang, $129k–$149k menikah).",
        ),
    },
    "us_401k": {
        "name": _t5("Traditional 401(k)", "Traditional 401(k)", "Traditional 401(k)", "Traditional 401(k)", "Traditional 401(k)"),
        "tag": _t5("22% · 인출", "22% · withdrawal", "22%・引出時", "22% · 取款时", "22% · penarikan"),
        "desc": _t5(
            "Traditional 401(k). 세전 납입으로 과세이연하고 인출 시 일반소득세 22%를 가정합니다. 2026년 납입한도 $24,500(50세 이상 +$8,000, 60~63세 +$11,250), 고용주 매칭은 즉시 100% 수익입니다.",
            "Traditional 401(k). Pre-tax contributions grow tax-deferred; 22% ordinary income tax is assumed at withdrawal. 2026 deferral limit $24,500 (+$8,000 age 50+, +$11,250 ages 60–63); an employer match is an immediate 100% return.",
            "Traditional 401(k)。税引前拠出で課税繰延、引出時に普通所得税22%を仮定。2026年拠出限度$24,500（50歳以上+$8,000、60〜63歳+$11,250）、会社のマッチングは即時100%の利益。",
            "Traditional 401(k)。税前缴存延税，领取时按普通所得税22%假设。2026年缴存限额$24,500（50岁以上+$8,000，60~63岁+$11,250）；雇主匹配即100%收益。",
            "Traditional 401(k). Setoran sebelum pajak ditunda pajaknya; diasumsikan pajak penghasilan biasa 22% saat penarikan. Batas 2026 $24,500 (+$8,000 usia 50+, +$11,250 usia 60–63); match pemberi kerja = untung 100% langsung.",
        ),
    },
}

ACC_ORDER = {
    "kr": ["kr_general", "kr_us", "kr_isa", "kr_pension"],
    "us": ["us_taxable", "us_roth", "us_trad_ira", "us_401k"],
}


# ---------------------------------------------------------------------------
# JS 동적 문구 (5개국어 JSON 으로 페이지에 심음)
# ---------------------------------------------------------------------------
I18N_JS = {
    "unit_krw": _t5("원", "KRW", "ウォン", "韩元", "KRW"),
    "unit_usd": _t5("$", "$", "$", "$", "$"),
    "res_sub": _t5("{years}년 후 · {acc} · 세후", "After {years} years · {acc} · after tax", "{years}年後・{acc}・税引後", "{years}年后 · {acc} · 税后", "Setelah {years} tahun · {acc} · setelah pajak"),
    "warn_isa_annual": _t5(
        "첫 해 납입액(초기 투자금 + 12개월 적립)이 ISA 연 한도(2,000만원)를 초과합니다. 한도 초과분은 세제 혜택을 받지 못할 수 있습니다.",
        "Your first-year contribution (initial amount + 12 months of deposits) exceeds the ISA annual limit (₩20M). The excess may not qualify for the tax benefit.",
        "初年度の拠出額（初期投資額＋12か月の積立）がISAの年間限度（2,000万ウォン）を超えています。超過分は税制優遇の対象外となる場合があります。",
        "首年缴存额（初始投资额 + 12个月定投）超过ISA年度限额（2,000万韩元），超出部分可能无法享受税收优惠。",
        "Setoran tahun pertama (modal awal + 12 bulan setoran) melebihi batas tahunan ISA (₩20jt/thn). Kelebihannya mungkin tidak mendapat fasilitas pajak.",
    ),
    "warn_isa_total": _t5(
        "총 납입액이 ISA 총한도(1억원)를 초과합니다.",
        "Your total contributions exceed the ISA lifetime limit (₩100M).",
        "総拠出額がISAの総限度（1億ウォン）を超えています。",
        "总缴存额超过ISA总额度（1亿韩元）。",
        "Total setoran melebihi batas seumur hidup ISA (₩100jt).",
    ),
    "warn_pension": _t5(
        "첫 해 납입액(초기 투자금 + 12개월 적립)이 세액공제 한도(연금저축 600만원·IRP 합산 900만원)를 초과합니다. 초과분은 세액공제 대상이 아닙니다.",
        "Your first-year contribution (initial amount + 12 months of deposits) exceeds the tax-credit cap (₩6M pension savings; ₩9M including IRP). The excess gets no credit.",
        "初年度の拠出額（初期投資額＋12か月の積立）が税額控除の限度（年金貯蓄600万・IRP合算900万ウォン）を超えています。超過分は控除対象外です。",
        "首年缴存额（初始投资额 + 12个月定投）超过税额抵免限额（养老金储蓄600万韩元、含IRP合计900万韩元），超出部分不抵税。",
        "Setoran tahun pertama (modal awal + 12 bulan setoran) melebihi batas kredit pajak (₩6jt tabungan pensiun; ₩9jt termasuk IRP). Kelebihannya tanpa kredit.",
    ),
    "warn_roth": _t5(
        "첫 해 납입액(초기 투자금 + 12개월 적립)이 2026년 IRA 한도($7,500, 50세 이상 $8,600)를 초과합니다. 소득에 따라 납입 자격이 제한될 수 있습니다.",
        "Your first-year contribution (initial amount + 12 months of deposits) exceeds the 2026 IRA limit ($7,500; $8,600 age 50+). Eligibility may also be limited by income.",
        "初年度の拠出額（初期投資額＋12か月の積立）が2026年のIRA限度（$7,500、50歳以上$8,600）を超えています。所得により拠出資格が制限される場合があります。",
        "首年缴存额（初始投资额 + 12个月定投）超过2026年IRA限额（$7,500，50岁以上$8,600）。收入较高时缴存资格可能受限。",
        "Setoran tahun pertama (modal awal + 12 bulan setoran) melebihi batas IRA 2026 ($7,500; $8,600 usia 50+). Kelayakan juga bisa dibatasi penghasilan.",
    ),
    "warn_trad_ira": _t5(
        "첫 해 납입액(초기 투자금 + 12개월 적립)이 2026년 IRA 한도($7,500)를 초과합니다.",
        "Your first-year contribution (initial amount + 12 months of deposits) exceeds the 2026 IRA limit ($7,500).",
        "初年度の拠出額（初期投資額＋12か月の積立）が2026年のIRA限度（$7,500）を超えています。",
        "首年缴存额（初始投资额 + 12个月定投）超过2026年IRA限额（$7,500）。",
        "Setoran tahun pertama (modal awal + 12 bulan setoran) melebihi batas IRA 2026 ($7,500).",
    ),
    "warn_401k": _t5(
        "첫 해 납입액(초기 투자금 + 12개월 적립)이 2026년 401(k) 한도($24,500, 50세 이상 +$8,000)를 초과합니다.",
        "Your first-year contribution (initial amount + 12 months of deposits) exceeds the 2026 401(k) limit ($24,500; +$8,000 age 50+).",
        "初年度の拠出額（初期投資額＋12か月の積立）が2026年の401(k)限度（$24,500、50歳以上+$8,000）を超えています。",
        "首年缴存额（初始投资额 + 12个月定投）超过2026年401(k)限额（$24,500，50岁以上+$8,000）。",
        "Setoran tahun pertama (modal awal + 12 bulan setoran) melebihi batas 401(k) 2026 ($24,500; +$8,000 usia 50+).",
    ),
    "warn_fee": _t5(
        "보수율이 수익률과 같거나 높으면 자산이 늘지 않습니다.",
        "If the expense ratio is equal to or higher than the return, the balance will not grow.",
        "信託報酬がリターン以上だと資産は増えません。",
        "若费率等于或高于收益率，资产不会增长。",
        "Jika rasio biaya sama atau lebih tinggi dari return, saldo tidak bertambah.",
    ),
    "warn_bad": _t5("숫자를 확인해 주세요.", "Please check the numbers.", "数値をご確認ください。", "请检查输入数值。", "Periksa kembali angka."),
    "formula_saved": _t5(
        "절세 효과 = 선택 계좌 세후 자산 − 일반계좌(과세) 세후 자산",
        "Tax saved = selected account after-tax balance − taxable account after-tax balance",
        "節税効果 = 選択口座の税引後資産 − 課税口座の税引後資産",
        "节税效果 = 所选账户税后资产 − 应税账户税后资产",
        "Hemat pajak = saldo setelah pajak akun dipilih − saldo setelah pajak akun kena pajak",
    ),
    "preset_applied": _t5(
        "{ticker} 프리셋 적용 — 연 수익률 {r}% · 배당률 {d}% · 보수율 {f}%",
        "{ticker} preset applied — return {r}% · dividend {d}% · fee {f}%",
        "{ticker}プリセット適用 — リターン{r}%・配当{d}%・信託報酬{f}%",
        "{ticker}预设已应用 — 收益率{r}% · 股息{d}% · 费率{f}%",
        "Preset {ticker} diterapkan — return {r}% · dividen {d}% · biaya {f}%",
    ),
    "fee_zero": _t5("보수 0%", "Fee 0%", "信託報酬 0%", "费率0%", "Biaya 0%"),
    "fee_low": _t5("보수 0.03% (저보수 ETF)", "Fee 0.03% (low-cost ETF)", "信託報酬 0.03%（低コストETF）", "费率0.03%（低费率ETF）", "Biaya 0,03% (ETF murah)"),
    "fee_high": _t5("보수 0.78% (레버리지 예시)", "Fee 0.78% (leveraged example)", "信託報酬 0.78%（レバレッジ例）", "费率0.78%（杠杆示例）", "Biaya 0,78% (contoh leverage)"),
    "fee_sel": _t5("선택 보수 {f}%", "Selected fee {f}%", "選択報酬 {f}%", "所选费率 {f}%", "Biaya dipilih {f}%"),
    "fee_diff": _t5("0% 대비 {x} 차감", "{x} less than 0% fee", "0%比 {x} 減", "较0%少 {x}", "{x} lebih rendah dari 0%"),
    "note_pretax": _t5(
        "세전 납입 계좌입니다. 인출 시 잔액 전체에 과세되므로, 납입 시 세액공제(한계세율)까지 함께 보면 실질 절세 효과는 더 커집니다.",
        "Pre-tax account. The whole balance is taxed at withdrawal, so include the upfront deduction at your marginal rate to see the full benefit.",
        "税引前拠出の口座です。引出時に残高全体へ課税されるため、拠出時の所得控除（限界税率）も合わせて見ると実質的な節税効果は大きくなります。",
        "税前缴存账户。领取时按余额全额课税，结合缴存时的税额抵免（边际税率）看，实际节税效果更大。",
        "Akun sebelum pajak. Seluruh saldo dikenai pajak saat penarikan; sertakan pengurangan pajak saat setoran (tarif marginal) untuk melihat manfaat penuhnya.",
    ),
    "credit_line": _t5(
        "세액공제 환급 추정(13.2% 기준 · 총급여 5,500만원 이하 16.5%): 연 {a} · {years}년 단순 누적 {b} (재투자 전)",
        "Estimated tax credit (13.2%; 16.5% if salary ≤ ₩55M): {a}/yr · {b} over {years} years (before reinvesting)",
        "税額控除の還付推定（13.2%基準・総給与5,500万ウォン以下は16.5%）: 年{a}・{years}年単純累計{b}（再投資前）",
        "税额抵免退税估算（按13.2% · 总工资5,500万韩元以下16.5%）：每年{a} · {years}年简单累计{b}（再投资前）",
        "Estimasi kredit pajak (13,2%; 16,5% jika gaji ≤ ₩55jt): {a}/thn · {b} selama {years} thn (sebelum reinvestasi)",
    ),
}
for _k, _v in ACC_TEXT.items():
    I18N_JS["acc_" + _k] = _v["name"]


# ---------------------------------------------------------------------------
# 프리셋 (보수율·배당률은 site/etf/data 최신 JSON 에서 읽고, 없으면 기본값)
# ---------------------------------------------------------------------------
def _etf_row(fname, ticker):
    p = os.path.join(ETF, "data", fname)
    try:
        d = json.load(open(p, encoding="utf-8"))
        for s in d.get("stocks", []):
            if s.get("ticker") == ticker:
                return s
    except Exception:  # noqa: BLE001
        pass
    return {}


def _presets():
    us_spy = _etf_row("us_latest.json", "SPY")
    us_voo = _etf_row("us_latest.json", "VOO")
    us_schd = _etf_row("us_latest.json", "SCHD")
    us_tqqq = _etf_row("us_latest.json", "TQQQ")
    kr_kodex = _etf_row("kr_latest.json", "379800")

    def dy(row, dflt):
        try:
            return round(float(row.get("dividend_yield")), 2)
        except Exception:  # noqa: BLE001
            return dflt

    return [
        {"key": "spy", "ticker": "SPY", "ret": 8.0, "div": dy(us_spy, 1.03), "fee": 0.09,
         "sub": _t5("S&P 500 · 보수 0.09%", "S&P 500 · fee 0.09%", "S&P 500・信託報酬 0.09%", "S&P 500 · 费率0.09%", "S&P 500 · biaya 0,09%")},
        {"key": "voo", "ticker": "VOO", "ret": 8.0, "div": dy(us_voo, 1.10), "fee": 0.03,
         "sub": _t5("S&P 500 · 보수 0.03%", "S&P 500 · fee 0.03%", "S&P 500・信託報酬 0.03%", "S&P 500 · 费率0.03%", "S&P 500 · biaya 0,03%")},
        {"key": "schd", "ticker": "SCHD", "ret": 7.5, "div": dy(us_schd, 2.98), "fee": 0.06,
         "sub": _t5("배당 성장 · 보수 0.06%", "Dividend growth · fee 0.06%", "配当成長・信託報酬 0.06%", "股息成长 · 费率0.06%", "Pertumbuhan dividen · biaya 0,06%")},
        {"key": "kodex", "ticker": "KODEX 미국S&P500", "ret": 8.0, "div": dy(kr_kodex, 2.18), "fee": 0.006,
         "sub": _t5("국내상장 S&P 500 · 보수 0.006%", "KR-listed S&P 500 · fee 0.006%", "国内上場S&P 500・信託報酬 0.006%", "韩国上市 S&P 500 · 费率0.006%", "S&P 500 listed KR · biaya 0,006%")},
        {"key": "tqqq", "ticker": "TQQQ", "ret": 10.0, "div": dy(us_tqqq, 0.96), "fee": 0.78,
         "sub": _t5("3배 레버리지 · 보수 0.78%", "3x leveraged · fee 0.78%", "3倍レバレッジ・信託報酬 0.78%", "3倍杠杆 · 费率0.78%", "Leverage 3x · biaya 0,78%")},
    ]


# ---------------------------------------------------------------------------
# HTML 조각
# ---------------------------------------------------------------------------
def _field(label_html, iid, input_html, hint_html="", unit_id="", unit_txt=""):
    unit = f'<span class="unit" id="{unit_id}">{unit_txt}</span>' if unit_id else ""
    hint = f'<div class="hint">{hint_html}</div>' if hint_html else ""
    return f'<div class="field"><label for="{iid}">{label_html}</label><div class="inp-wrap">{input_html}{unit}</div>{hint}</div>'


def _presets_html(presets):
    btns = []
    for p in presets:
        btns.append(
            f'<button type="button" class="preset" data-preset="{p["key"]}" data-ticker="{H.escape(p["ticker"], quote=True)}" '
            f'data-ret="{p["ret"]}" data-div="{p["div"]}" data-fee="{p["fee"]}">'
            f'<b>{H.escape(p["ticker"], quote=True)}</b><small>{Ld(p["sub"])}</small></button>'
        )
    return "".join(btns)


def _accounts_html():
    out = []
    # US first (default: US / Roth IRA) — Korea is one click away
    for fam in ("us", "kr"):
        btns = []
        for key in ACC_ORDER[fam]:
            tx = ACC_TEXT[key]
            checked = "true" if key == "us_roth" else "false"
            btns.append(
                f'<button type="button" class="acc-btn" role="radio" aria-checked="{checked}" data-acc="{key}">'
                f'<span class="acc-nm">{Ld(tx["name"])}</span><span class="acc-tag">{Ld(tx["tag"])}</span></button>'
            )
        hid = "" if fam == "us" else " hidden"
        out.append(f'<div class="acc-group" data-family="{fam}"{hid}>{"".join(btns)}</div>')
    descs = []
    for key in ACC_ORDER["us"] + ACC_ORDER["kr"]:
        hid = "" if key == "us_roth" else " hidden"
        descs.append(f'<p class="acc-desc" data-acc="{key}"{hid}>{Ld(ACC_TEXT[key]["desc"])}</p>')
    return f'<div class="acc-grid" id="accGrid" role="radiogroup">{"".join(out)}</div><div id="accDescBox">{"".join(descs)}</div>'


def _table(cols, rows, cls=""):
    thead = "".join(f"<th>{c}</th>" for c in cols)
    trs = []
    for r in rows:
        trs.append("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>")
    return f'<div class="g-table-scroll"><table class="g-table {cls}"><thead><tr>{thead}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def _notes(items):
    return '<ul class="g-notes">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


# ---------------------------------------------------------------------------
# 나라별 절세 가이드
# ---------------------------------------------------------------------------
def _guide_kr():
    cols = [
        L("계좌", "Account", "口座", "账户", "Akun"),
        L("연간 납입·공제 한도", "Annual limit", "年間拠出・控除限度", "年度缴存·扣除限额", "Batas tahunan"),
        L("세제 혜택·세율", "Tax treatment", "税制優遇・税率", "税收优惠·税率", "Perlakuan pajak"),
        L("중도인출·의무기간", "Early withdrawal · lock-up", "中途引出・義務期間", "提前支取·义务期", "Penarikan dini · masa kunci"),
    ]
    rows = [
        [
            "<strong>" + L("연금저축펀드", "Pension savings fund", "年金貯蓄ファンド", "养老金储蓄基金", "Dana tabungan pensiun") + "</strong>",
            L("납입 연 1,800만원(연금저축·IRP 합산) · 세액공제 한도 600만원",
              "₩18M/yr contribution (combined with IRP) · tax credit on up to ₩6M",
              "拠出 年1,800万ウォン（IRPと合算）・税額控除限度 600万ウォン",
              "年缴存1,800万韩元（与IRP合计）· 税额抵免限额600万韩元",
              "Setoran ₩18jt/thn (gabungan IRP) · kredit pajak hingga ₩6jt"),
            L("세액공제 13.2~16.5% · 운용 수익 과세이연",
              "13.2–16.5% tax credit · returns tax-deferred",
              "税額控除13.2~16.5%・運用益は課税繰延",
              "税额抵免13.2~16.5% · 收益延税",
              "Kredit pajak 13,2–16,5% · hasil ditunda pajaknya"),
            L("의무가입 5년 · 55세 이전 해지 시 기타소득세 16.5% · 연금 수령 시 3.3~5.5%",
              "5-year lock · 16.5% other-income tax if cashed before 55 · 3.3–5.5% pension income tax on withdrawal",
              "義務5年・55歳前解約はその他所得16.5%・年金受取時3.3~5.5%",
              "5年义务期 · 55岁前解约16.5%其他所得税 · 年金领取时3.3~5.5%",
              "Wajib 5 thn · cair sebelum 55 thn kena pajak penghasilan lain 16,5% · saat pensiun 3,3–5,5%"),
        ],
        [
            "<strong>IRP</strong>",
            L("세액공제 합산 900만원(연금저축 600 + IRP 300)",
              "Tax credit combined ₩9M (₩6M pension savings + ₩3M IRP)",
              "税額控除 合算900万ウォン（年金貯蓄600＋IRP 300）",
              "税额抵免合计900万韩元（养老金储蓄600＋IRP 300）",
              "Kredit pajak gabungan ₩9jt (tabungan pensiun ₩6jt + IRP ₩3jt)"),
            L("세액공제 13.2~16.5% · 과세이연",
              "13.2–16.5% tax credit · tax-deferred",
              "税額控除13.2~16.5%・課税繰延",
              "税额抵免13.2~16.5% · 延税",
              "Kredit pajak 13,2–16,5% · ditunda"),
            L("의무가입 5년 · 중도인출은 법정 사유만(6개월 이상 요양·무주택자 주택구입 등) · 인출 시 3.3~5.5%",
              "5-year lock · early withdrawal only for statutory reasons (6+ months medical care, first-home purchase, etc.) · 3.3–5.5% at withdrawal",
              "義務5年・中途引出は法定事由のみ（6か月以上の療養・無住宅者の住宅購入など）・引出時3.3~5.5%",
              "5年义务期 · 仅法定事由可提前支取（6个月以上疗养、无房者购房等）· 领取时3.3~5.5%",
              "Wajib 5 thn · penarikan dini hanya alasan undang-undang (perawatan 6+ bln, beli rumah pertama, dll.) · 3,3–5,5% saat penarikan"),
        ],
        [
            "<strong>" + L("중개형 ISA", "Brokerage ISA", "仲介型ISA", "中介型ISA", "ISA broker") + "</strong>",
            L("연 2,000만원 · 총 1억원 (미사용 한도 이월 가능)",
              "₩20M/yr · ₩100M lifetime (unused room carries forward)",
              "年2,000万ウォン・総1億ウォン（未使用枠は繰越可）",
              "年2,000万韩元 · 总额1亿韩元（未用额度可结转）",
              "₩20jt/thn · total ₩100jt (sisa batas bisa dibawa)"),
            L("순이익 200만원 비과세(서민형·농어민형 400만원) · 초과분 9.9% 분리과세 · 손익통산",
              "₩2M net gain tax-free (₩4M for low-income/farming types) · excess taxed at 9.9% · gains and losses offset",
              "純益200万ウォン非課税（低所得・農漁民型は400万）・超過分は9.9%分離課税・損益通算",
              "净收益200万韩元免税（低收入·农渔型400万）· 超出部分9.9%分离课税 · 损益通算",
              "Laba bersih ₩2jt bebas pajak (₩4jt tipe berpenghasilan rendah) · lebihnya 9,9% · kompensasi laba/rugi"),
            L("의무가입 3년(중도해지 시 혜택 회수) · 만기 60일 내 연금계좌 이전 시 최대 300만원 추가 세액공제 한도",
              "3-year lock (benefits clawed back if closed early) · transfer to a pension account within 60 days of maturity adds up to ₩3M of extra tax-credit room",
              "義務3年（中途解約で優遇取消）・満期60日以内に年金口座へ移管で最大300万ウォンの追加税額控除枠",
              "3年义务期（中途解约收回优惠）· 到期60天内转入养老金账户可增加最多300万韩元税额抵免额度",
              "Wajib 3 thn (manfaat ditarik jika ditutup dini) · pindah ke akun pensiun dalam 60 hari setelah jatuh tempo menambah ruang kredit pajak hingga ₩3jt"),
        ],
        [
            "<strong>" + L("일반계좌 — 국내상장 해외ETF", "Taxable — KR-listed ETF", "一般口座・国内上場海外ETF", "普通账户·韩国上市海外ETF", "Kena pajak · ETF listed KR") + "</strong>",
            L("없음", "None", "なし", "无限制", "Tidak ada"),
            L("분배금·매매차익 15.4% 배당소득세(지방세 포함) · 금융소득 연 2,000만원 초과 시 종합과세",
              "15.4% dividend income tax on distributions and gains (incl. local tax) · aggregate taxation when financial income exceeds ₩20M/yr",
              "分配金・譲渡益に15.4%配当所得税（地方税込）・金融所得が年2,000万ウォン超で総合課税",
              "分配金及差价收益征收15.4%股息所得税（含地方税）· 金融所得年超2,000万韩元时综合课税",
              "Pajak dividen 15,4% atas distribusi & selisih harga (termasuk pajak daerah) · pajak agregat jika pendapatan finansial > ₩20jt/thn"),
            L("제한 없음 · 매도 시 보유기간과세",
              "No restriction · taxed on a holding-period basis when sold",
              "制限なし・売却時に保有期間課税",
              "无限制 · 卖出时按持有期间课税",
              "Tanpa batas · dikenai pajak saat dijual"),
        ],
        [
            "<strong>" + L("일반계좌 — 미국 직투", "Taxable — US direct", "一般口座・米国株直接投資", "普通账户·美股直投", "Kena pajak · saham AS langsung") + "</strong>",
            L("없음", "None", "なし", "无限制", "Tidak ada"),
            L("양도차익 22%(지방세 포함) · 연 250만원 기본공제 · 배당 15.4%",
              "22% capital gains tax (incl. local tax) · ₩2.5M annual deduction · 15.4% on dividends",
              "譲渡益22%（地方税込）・年250万ウォン基礎控除・配当15.4%",
              "资本利得税22%（含地方税）· 每年250万韩元基本扣除 · 股息15.4%",
              "Pajak keuntungan 22% (termasuk pajak daerah) · potongan tahunan ₩2,5jt · dividen 15,4%"),
            L("제한 없음 · 매년 5월 종합소득세 신고",
              "No restriction · file an annual tax return each May",
              "制限なし・毎年5月に総合所得税申告",
              "无限制 · 每年5月申报综合所得税",
              "Tanpa batas · lapor pajak tahunan setiap Mei"),
        ],
    ]
    notes = [
        L("절세 순서: ① 중개형 ISA(비과세 200만원) → ② 연금저축(세액공제 600만원) → ③ IRP(추가 300만원) 순으로 채우면 연 900만원까지 세액공제를 받을 수 있습니다.",
          "Order of use: ① ISA (₩2M tax-free) → ② pension savings (₩6M credit) → ③ IRP (₩3M more) fills the full ₩9M annual tax credit.",
          "節税の順番：① 仲介型ISA（200万ウォン非課税）→ ② 年金貯蓄（600万ウォン控除）→ ③ IRP（追加300万ウォン）の順で埋めると年900万ウォンまで税額控除を受けられます。",
          "节税顺序：① 中介型ISA（200万韩元免税）→ ② 养老金储蓄（600万韩元抵免）→ ③ IRP（追加300万韩元），可享满每年900万韩元税额抵免。",
          "Urutan: ① ISA (bebas pajak ₩2jt) → ② tabungan pensiun (kredit ₩6jt) → ③ IRP (tambah ₩3jt) mengisi kredit pajak tahunan ₩9jt."),
        L("세액공제율은 총급여 5,500만원(종합소득 4,500만원) 이하 16.5%, 초과 13.2%로 지방세를 포함한 수치입니다.",
          "The credit rate is 16.5% for gross salary up to ₩55M (business income ₩45M) and 13.2% above that, including local tax.",
          "税額控除率は総給与5,500万ウォン（事業所得4,500万）以下16.5%、超過13.2%（地方税込）。",
          "税额抵免率为总工资5,500万韩元（综合所得4,500万）以下16.5%、超出13.2%，含地方税。",
          "Tarif kredit 16,5% untuk gaji bruto ≤ ₩55jt (penghasilan usaha ₩45jt), 13,2% di atasnya, termasuk pajak daerah."),
        L("미국 직투는 양도세 22%·250만원 공제, 국내상장 해외ETF는 15.4% 배당소득세로 과세 방식이 다릅니다.",
          "Direct US investing is taxed at 22% with a ₩2.5M deduction, while KR-listed overseas ETFs use a flat 15.4% dividend income tax.",
          "米国株直接投資は譲渡税22%・250万ウォン控除、国内上場海外ETFは15.4%の配当所得税で課税方式が異なります。",
          "美股直投为22%资本利得税·250万韩元扣除，韩国上市海外ETF为15.4%股息所得税，课税方式不同。",
          "Saham AS langsung dikenai pajak keuntungan 22% dengan potongan ₩2,5jt, sedangkan ETF luar negeri listed KR 15,4% pajak dividen."),
        L("ISA 만기(3년) 후 60일 안에 연금계좌로 옮기면 전환액의 10%, 최대 300만원까지 세액공제 한도가 늘어납니다.",
          "Moving ISA proceeds to a pension account within 60 days of the 3-year maturity adds 10% of the transferred amount (up to ₩3M) to your tax-credit room.",
          "ISA満期（3年）後60日以内に年金口座へ移すと、移管額の10%（最大300万ウォン）まで税額控除枠が増えます。",
          "ISA到期（3年）后60天内转入养老金账户，可按转入额的10%增加税额抵免额度，最多300万韩元。",
          "Memindahkan dana ISA ke akun pensiun dalam 60 hari setelah jatuh tempo 3 tahun menambah 10% dari jumlah (hingga ₩3jt) ke ruang kredit pajak."),
    ]
    src = L("출처: 국세청(NTS) · 금융감독원 · 조세특례제한법 · 2026년 기준",
            "Sources: National Tax Service (NTS) · FSS · Special Taxation Act · as of 2026",
            "出典：韓国国税庁(NTS)・金融監督院・租税特例制限法・2026年基準",
            "来源：韩国国税厅(NTS)·金融监督院·租税特例限制法·2026年标准",
            "Sumber: NTS (National Tax Service) · FSS · UU Insentif Pajak Khusus · per 2026")
    return _table(cols, rows) + _notes(notes) + f'<div class="g-src">{src}</div>'


def _guide_us():
    cols = [
        L("계좌", "Account", "口座", "账户", "Akun"),
        L("2026년 납입한도", "2026 contribution limit", "2026年の拠出限度", "2026年缴存限额", "Batas setoran 2026"),
        L("납입 시 과세", "Tax on contributions", "拠出時の課税", "缴存时课税", "Pajak setoran"),
        L("운용 수익·인출 과세", "Tax on growth · withdrawal", "運用益・引出の課税", "收益·取款课税", "Pajak hasil · penarikan"),
        L("규칙·참고", "Rules · notes", "ルール・備考", "规则·备注", "Aturan · catatan"),
    ]
    same_after = L("없음 (세후 납입)", "None (after-tax)", "なし（税引後拠出）", "无（税后缴存）", "Tidak ada (setelah pajak)")
    ord_tax = L("인출 시 일반소득세", "Ordinary income tax at withdrawal", "引出時に普通所得税", "领取时按普通所得税", "Pajak penghasilan biasa saat penarikan")
    rows = [
        [
            "<strong>Roth IRA</strong>",
            L("$7,500 (50세 이상 +$1,100)", "$7,500 (+$1,100 age 50+)", "$7,500（50歳以上+$1,100）", "$7,500（50岁以上+$1,100）", "$7,500 (+$1,100 usia 50+)"),
            same_after,
            L("적격 인출 비과세", "Tax-free qualified withdrawals", "適格引出は非課税", "合规领取免税", "Penarikan memenuhi syarat bebas pajak"),
            L("59½세·5년 규칙 · 2026 소득 구간: 단독 $153k~$168k, 부부 $242k~$252k에서 납입 한도 축소",
              "Age 59½ & 5-year rule · 2026 phase-out: single $153k–$168k, MFJ $242k–$252k",
              "59歳6か月・5年ルール・2026年所得制限：単身$153k〜$168k、夫婦$242k〜$252kで拠出枠縮小",
              "59½岁·5年规则 · 2026收入区间：单身$153k~$168k、已婚$242k~$252k 时额度递减",
              "Usia 59½ & aturan 5 tahun · 2026 phase-out: lajang $153k–$168k, menikah $242k–$252k"),
        ],
        [
            "<strong>Traditional IRA</strong>",
            L("$7,500 (50세 이상 +$1,100)", "$7,500 (+$1,100 age 50+)", "$7,500（50歳以上+$1,100）", "$7,500（50岁以上+$1,100）", "$7,500 (+$1,100 usia 50+)"),
            L("납입 시 세액공제(소득·직장연금 여부에 따라 제한)",
              "Deductible (subject to income and workplace-plan rules)",
              "拠出時に所得控除（所得・勤務先プランにより制限）",
              "缴存可抵税（受收入和雇主计划限制）",
              "Dapat dikurangkan (tergantung penghasilan & rencana kerja)"),
            ord_tax,
            L("직장 연금 가입 시 공제 한도 축소: 단독 $81k~$91k, 부부 $129k~$149k (2026)",
              "Deduction phase-out if covered by a workplace plan: single $81k–$91k, MFJ $129k–$149k (2026)",
              "勤務先プラン加入時は控除縮小：単身$81k〜$91k、夫婦$129k〜$149k（2026年）",
              "有雇主退休计划时扣除递减：单身$81k~$91k、已婚$129k~$149k（2026）",
              "Pengurangan menurun jika punya rencana kerja: lajang $81k–$91k, menikah $129k–$149k (2026)"),
        ],
        [
            "<strong>Traditional 401(k)</strong>",
            L("$24,500 (50세 이상 +$8,000 · 60~63세 +$11,250)", "$24,500 (+$8,000 age 50+ · +$11,250 ages 60–63)", "$24,500（50歳以上+$8,000・60〜63歳+$11,250）", "$24,500（50岁以上+$8,000 · 60~63岁+$11,250）", "$24,500 (+$8,000 usia 50+ · +$11,250 usia 60–63)"),
            L("세전 납입 · 과세이연", "Pre-tax · tax-deferred", "税引前拠出・課税繰延", "税前缴存 · 延税", "Sebelum pajak · ditunda"),
            ord_tax,
            L("고용주 매칭은 즉시 100% 수익 · 59½세 전 인출 시 10% 페널티(예외 있음)",
              "Employer match is an immediate 100% return · 10% penalty before 59½ (exceptions apply)",
              "会社のマッチングは即時100%の利益・59歳6か月前の引出は10%ペナルティ（例外あり）",
              "雇主匹配即100%收益 · 59½岁前取款10%罚款（有例外）",
              "Match pemberi kerja = untung 100% langsung · penalti 10% sebelum 59½ (ada pengecualian)"),
        ],
        [
            "<strong>Taxable</strong>",
            L("없음", "None", "なし", "无限制", "Tidak ada"),
            same_after,
            L("배당·이자 매년 과세 · 장기 양도차익 0/15/20%",
              "Dividends & interest taxed annually · long-term gains 0/15/20%",
              "配当・利息は毎年課税・長期譲渡益0/15/20%",
              "股息·利息每年课税 · 长期资本利得0/15/20%",
              "Dividen & bunga kena pajak tiap tahun · keuntungan jangka panjang 0/15/20%"),
            L("손실 손익통산 · 인출 제한 없음",
              "Losses offset gains · no withdrawal limits",
              "損失は損益通算可・引出制限なし",
              "损失可冲抵收益 · 无取款限制",
              "Kerugian mengimbangi keuntungan · tanpa batas penarikan"),
        ],
    ]
    notes = [
        L("Roth IRA는 세후 납입이라 지금 세금이 더 들지만, 요건을 갖추면 원금과 수익 모두 비과세로 꺼낼 수 있습니다.",
          "Roth IRA is funded with after-tax dollars, so you pay more tax now, but qualified withdrawals of both contributions and growth are tax-free.",
          "Roth IRAは税引後拠出のため今の税負担は増えますが、要件を満たせば元本と運用益の両方を非課税で引き出せます。",
          "Roth IRA为税后缴存，眼下税负较重，但符合条件时本金与收益均可免税取出。",
          "Roth IRA disetor setelah pajak sehingga pajak sekarang lebih besar, tetapi penarikan memenuhi syarat untuk pokok & hasil bebas pajak."),
        L("401(k)는 고용주 매칭을 먼저 채우는 것이 보통 가장 확실한 절세입니다. 매칭률·한도는 회사 플랜에 따라 다릅니다.",
          "Filling the employer match in a 401(k) first is usually the surest tax saving. Match rates and limits vary by plan.",
          "401(k)は会社のマッチングを先に埋めるのが通常最も確実な節税です。マッチ率・限度はプランにより異なります。",
          "401(k)先拿满雇主匹配通常是最稳妥的节税。匹配比例与上限因公司计划而异。",
          "Mengisi match pemberi kerja di 401(k) lebih dulu biasanya penghematan pajak paling pasti. Tarif & batas bervariasi per rencana."),
        L("Traditional IRA·401(k)는 은퇴 후 인출 세율이 지금보다 낮을 때 유리합니다.",
          "Traditional IRA and 401(k) pay off when your withdrawal tax rate in retirement is lower than today's.",
          "Traditional IRA・401(k)は退職後の引出税率が今より低いときに有利です。",
          "Traditional IRA·401(k)在退休后取款税率低于当下时更有利。",
          "Traditional IRA & 401(k) menguntungkan bila tarif pajak saat penarikan di masa pensiun lebih rendah dari sekarang."),
    ]
    src = L("출처: IRS IR-2025-111 · Notice 2025-67 (2026년 한도)",
            "Sources: IRS IR-2025-111 · Notice 2025-67 (2026 limits)",
            "出典：IRS IR-2025-111・Notice 2025-67（2026年限度）",
            "来源：IRS IR-2025-111 · Notice 2025-67（2026年限额）",
            "Sumber: IRS IR-2025-111 · Notice 2025-67 (batas 2026)")
    return _table(cols, rows) + _notes(notes) + f'<div class="g-src">{src}</div>'


def _guide_jp():
    cols = [
        L("제도", "Quota", "枠", "额度", "Kuota"),
        L("연간 투자 한도", "Annual investment limit", "年間投資枠", "年度投资限额", "Batas investasi tahunan"),
        L("세제 혜택", "Tax benefit", "税制優遇", "税收优惠", "Fasilitas pajak"),
        L("특징·제한", "Rules · notes", "特徴・制限", "特点·限制", "Ciri · batasan"),
    ]
    nontax = L("배당·매매차익 비과세 (원래 20.315%)",
               "Dividends & gains tax-free (normally 20.315%)",
               "配当・譲渡益が非課税（本来20.315%）",
               "股息·差价收益免税（原20.315%）",
               "Dividen & keuntungan bebas pajak (normalnya 20,315%)")
    rows = [
        [
            "<strong>" + L("つみたて投資枠 (적립투자)", "Accumulation quota (tsumitate)", "つみたて投資枠", "定投额度（つみたて）", "Kuota akumulasi (tsumitate)") + "</strong>",
            L("연 120만엔 (월 10만엔)", "¥1.2M/yr (¥100k/mo)", "年120万円（月10万円）", "年120万日元（月10万）", "¥1,2jt/thn (¥100rb/bln)"),
            nontax,
            L("장기·적립·분산형 투자신탁이 대상 · 인출 제한 없음 · 손실 통산 불가",
              "Long-term diversified investment trusts only · no withdrawal restriction · losses cannot offset other gains",
              "長期・積立・分散型の投資信託が対象・引出制限なし・損益通算不可",
              "仅限长期·定投·分散型投资基金 · 无取款限制 · 损失不可通算",
              "Hanya reksa dana jangka panjang terdiversifikasi · tanpa batas penarikan · kerugian tak bisa dikompensasi"),
        ],
        [
            "<strong>" + L("成長投資枠 (성장투자)", "Growth quota", "成長投資枠", "成长额度", "Kuota pertumbuhan") + "</strong>",
            L("연 240만엔 (월 20만엔)", "¥2.4M/yr (¥200k/mo)", "年240万円（月20万円）", "年240万日元（月20万）", "¥2,4jt/thn (¥200rb/bln)"),
            nontax,
            L("개별주·ETF 포함 · 성장투자枠의 비과세 보유 한도 1,200만엔",
              "Individual stocks & ETFs allowed · growth quota capped at ¥12M of the lifetime allowance",
              "個別株・ETFも対象・成長投資枠は非課税保有限度額1,200万円が上限",
              "含个股·ETF · 成长额度上限为终身额度中的1,200万日元",
              "Termasuk saham & ETF · kuota pertumbuhan dibatasi ¥12jt dari batas seumur hidup"),
        ],
        [
            "<strong>" + L("비과세 보유 한도 (평생)", "Lifetime tax-free allowance", "非課税保有限度額", "终身免税持有额度", "Batas bebas pajak seumur hidup") + "</strong>",
            L("1인 1,800만엔 (성장투자枠 내 1,200만엔)",
              "¥18M per person (¥12M within the growth quota)",
              "1人1,800万円（うち成長投資枠1,200万円）",
              "每人1,800万日元（成长额度内1,200万）",
              "¥18jt per orang (¥12jt dalam kuota pertumbuhan)"),
            L("매도한 해의 다음 해에 한도 재사용 가능",
              "Sold holdings free up room again the following year",
              "売却した翌年に枠を再利用可能",
              "卖出后额度自次年起可再利用",
              "Ruang terpakai lagi tahun berikutnya setelah dijual"),
            L("두 枠 합산 연 360만엔 · 2027년부터 0세도 개설 가능(미성년자 연 60만엔)",
              "Combined ¥3.6M/yr · from 2027 accounts open from age 0 (minors ¥600k/yr)",
              "両枠合計 年360万円・2027年から0歳でも開設可（未成年は年60万円）",
              "两额度合计年360万日元 · 2027年起0岁也可开户（未成年人年60万）",
              "Gabungan ¥3,6jt/thn · mulai 2027 bisa dari usia 0 (anak ¥600rb/thn)"),
        ],
    ]
    notes = [
        L("NISA는 배당·양도차익이 모두 비과세라 일본 거주자가 ETF를 장기 보유할 때 사실상 가장 유리한 계좌입니다.",
          "NISA makes both dividends and capital gains tax-free, making it effectively the most advantageous account for long-term ETF holding in Japan.",
          "NISAは配当・譲渡益とも非課税で、日本居住者がETFを長期保有する際に実質最も有利な口座です。",
          "NISA的股息与差价收益均免税，是日本居民长期持有ETF时最有利的账户。",
          "NISA membebaskan dividen & keuntungan modal dari pajak, sehingga praktis akun paling menguntungkan untuk memegang ETF jangka panjang di Jepang."),
        L("연간 투자 한도는 이월되지 않고, NISA 계좌 안의 손실은 다른 계좌와 손익통산되지 않습니다.",
          "Annual quotas do not carry over, and losses inside NISA cannot offset gains in other accounts.",
          "年間投資枠は繰り越せず、NISA口座内の損失は他の口座と損益通算できません。",
          "年度投资额度不可结转，NISA账户内损失不可与其他账户损益通算。",
          "Kuota tahunan tidak bisa dibawa, dan kerugian di dalam NISA tidak bisa mengimbangi keuntungan di akun lain."),
    ]
    src = L("출처: 일본 국세청 No.1535 NISA제도 · 日本証券業協会 Q&A (2026년 9월)",
            "Sources: Japan NTA No.1535 NISA · JSDA Q&A (Sep 2026)",
            "出典：国税庁 No.1535 NISA制度・日本証券業協会 Q&A（2026年9月）",
            "来源：日本国税厅 No.1535 NISA制度 · 日本证券业协会 Q&A（2026年9月）",
            "Sumber: NTA Jepang No.1535 NISA · JSDA Q&A (Sep 2026)")
    return _table(cols, rows) + _notes(notes) + f'<div class="g-src">{src}</div>'


def _guide_ca():
    cols = [
        L("계좌", "Account", "口座", "账户", "Akun"),
        L("2026년 한도", "2026 limit", "2026年の限度", "2026年限额", "Batas 2026"),
        L("세제 혜택·과세", "Tax treatment", "税制優遇・課税", "税收优惠·课税", "Perlakuan pajak"),
        L("규칙·참고", "Rules · notes", "ルール・備考", "规则·备注", "Aturan · catatan"),
    ]
    rows = [
        [
            "<strong>TFSA</strong>",
            L("$7,000 (미사용 한도 이월 · 2009년 이후 18세 이상 누적 $109,000)",
              "$7,000 (unused room carries forward · $109,000 cumulative if 18+ since 2009)",
              "$7,000（未使用枠は繰越・2009年以降18歳以上は累計$109,000）",
              "$7,000（未用额度结转 · 2009年起18岁以上累计$109,000）",
              "$7,000 (sisa ruang terbawa · kumulatif $109.000 jika 18+ sejak 2009)"),
            L("납입 공제 없음(세후) · 운용 수익·인출 모두 비과세",
              "No deduction (after-tax) · growth and withdrawals completely tax-free",
              "拠出控除なし（税引後）・運用益・引出とも非課税",
              "缴存不可抵税（税后）· 收益与取款均免税",
              "Tanpa pengurangan (setelah pajak) · hasil & penarikan bebas pajak"),
            L("인출액은 다음 해 한도로 복원 · 인출 제한 없음 · 초과 납입 시 월 1% 페널티",
              "Withdrawn amounts restore room the next year · no withdrawal restriction · 1%/month penalty on over-contribution",
              "引出額は翌年の枠に復元・引出制限なし・過剰拠出は月1%のペナルティ",
              "取出金额次年恢复额度 · 无取款限制 · 超额缴存每月1%罚金",
              "Jumlah penarikan kembali ke ruang tahun berikutnya · tanpa batas · kelebihan setoran kena denda 1%/bulan"),
        ],
        [
            "<strong>RRSP</strong>",
            L("$33,810 (전년 소득의 18% 중 적은 금액 · 2026)",
              "$33,810 (18% of prior-year earned income, whichever is lower · 2026)",
              "$33,810（前年所得の18%のいずれか低い方・2026年）",
              "$33,810（上年收入的18%中取较低者 · 2026）",
              "$33,810 (18% penghasilan tahun lalu mana yang lebih rendah · 2026)"),
            L("납입 시 세액공제 · 운용 수익 과세이연 · 인출 시 일반소득세",
              "Tax-deductible contributions · growth tax-deferred · withdrawals taxed as income",
              "拠出時に所得控除・運用益は課税繰延・引出時は普通所得税",
              "缴存可抵税 · 收益延税 · 取款按一般所得课税",
              "Setoran dapat dikurangkan · hasil ditunda · penarikan kena pajak penghasilan"),
            L("71세까지 납입 · 인출 시 원천징수 · HBP(첫 주택)·LLP(학자금) 인출 가능",
              "Contribute until age 71 · withholding on withdrawal · HBP (first home) and LLP (education) withdrawals allowed",
              "71歳まで拠出可・引出時は源泉徴収・HBP（初回住宅）・LLP（学費）の引出可",
              "可缴存至71岁 · 取款时预扣税 · 可用HBP（首套房）· LLP（学费）取款",
              "Setor sampai usia 71 · dipotong saat penarikan · penarikan HBP (rumah pertama) & LLP (pendidikan) diizinkan"),
        ],
    ]
    notes = [
        L("TFSA는 언제든 세금 없이 꺼내 쓸 수 있어 단기·중기 목표에, RRSP는 소득 공제와 은퇴 자금에 적합합니다.",
          "TFSA suits short- and medium-term goals since you can withdraw tax-free anytime; RRSP fits income deductions and retirement.",
          "TFSAはいつでも非課税で引き出せるため短期・中期の目標に、RRSPは所得控除と老後資金に向きます。",
          "TFSA随时可免税取款，适合中短期目标；RRSP适合抵税与退休资金。",
          "TFSA cocok untuk tujuan jangka pendek/menengah karena bisa ditarik bebas pajak kapan saja; RRSP cocok untuk pengurangan pajak dan dana pensiun."),
        L("RRSP 인출액은 소득으로 잡혀 OAS·CCB 같은 정부 혜택을 줄일 수 있습니다.",
          "RRSP withdrawals count as income and can reduce government benefits such as OAS and CCB.",
          "RRSPの引出額は所得に算入され、OASやCCBなどの政府給付が減る場合があります。",
          "RRSP取款计入收入，可能减少OAS、CCB等政府福利。",
          "Penarikan RRSP dihitung sebagai penghasilan dan dapat mengurangi tunjangan pemerintah seperti OAS dan CCB."),
    ]
    src = L("출처: Canada Revenue Agency 2026 한도(TFSA $7,000 · RRSP $33,810)",
            "Sources: Canada Revenue Agency 2026 limits (TFSA $7,000 · RRSP $33,810)",
            "出典：Canada Revenue Agency 2026年限度（TFSA $7,000・RRSP $33,810）",
            "来源：Canada Revenue Agency 2026年限额（TFSA $7,000 · RRSP $33,810）",
            "Sumber: Canada Revenue Agency batas 2026 (TFSA $7,000 · RRSP $33,810)")
    return _table(cols, rows) + _notes(notes) + f'<div class="g-src">{src}</div>'


# ---------------------------------------------------------------------------
# 페이지 빌더
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# 정적 초기 계산 결과 — 기본 입력(US / Roth IRA · $10,000 · $500/월 · 20년 · 7% · 배당 2% · 보수 0.09%)을
# calculator.js 와 같은 식으로 미리 계산해 HTML 에 심는다(크롤러·JS 실행 전에도 실제 숫자가 보이게).
# JS 가 로드되면 같은 값으로 다시 그리므로 화면 변화는 없다.
# ---------------------------------------------------------------------------
def _sim_us(initial, monthly, years, ret, div, fee, acc):
    g = (ret - fee) / 100.0
    if g < -0.99:
        g = -0.99
    gm = (1 + g) ** (1.0 / 12.0) - 1.0
    d = max(0.0, div) / 100.0
    bal = basis = principal = max(0.0, initial)
    mon = max(0.0, monthly)
    def exit_tax(b, ba):
        if acc == "us_taxable":
            return 0.15 * max(0.0, b - ba)
        if acc == "us_trad_ira" or acc == "us_401k":
            return 0.22 * b
        return 0.0
    cum_tax = 0.0
    last_dist = 0.0
    for y in range(1, int(years) + 1):
        for _ in range(12):
            bal = bal * (1.0 + gm) + mon
            principal += mon
            basis += mon
        dist = bal * d
        d_tax = dist * (0.15 if acc == "us_taxable" else 0.0)
        if y == int(years):
            last_dist = dist
        bal -= d_tax
        cum_tax += d_tax
        basis += (dist - d_tax)
    exit_tax_v = exit_tax(bal, basis)
    after = bal - exit_tax_v
    return {"principal": principal, "after": after, "total_tax": cum_tax + exit_tax_v,
            "last_dist": last_dist, "gain_after": after - principal}


def _fmt_full(v):
    neg = v < 0
    return ("-" if neg else "") + "$" + f"{int(round(abs(v))):,}"


def _fmt_compact(v):
    neg = v < 0
    a = abs(v)
    sg = "-" if neg else ""
    if a >= 1e9:
        return sg + "$" + f"{a / 1e9:.2f}B"
    if a >= 1e6:
        return sg + "$" + f"{a / 1e6:.2f}M"
    if a >= 1e5:
        return sg + "$" + f"{int(round(a / 1e3))}K"
    return sg + "$" + f"{int(round(a)):,}"


def default_result_values():
    p = {"initial": 10000.0, "monthly": 500.0, "years": 20, "ret": 7.0, "div": 2.0, "fee": 0.09}
    sel = _sim_us(acc="us_roth", **p)
    base = _sim_us(acc="us_taxable", **p)
    zero = _sim_us(acc="us_roth", **dict(p, fee=0.0))
    saved = round(sel["after"]) - round(base["after"])
    return {
        "resMain": _fmt_full(sel["after"]),
        "kpiPrincipal": _fmt_compact(sel["principal"]),
        "kpiGain": _fmt_compact(sel["gain_after"]),
        "kpiTax": _fmt_compact(sel["total_tax"]),
        "kpiSaved": _fmt_full(saved),
        "resDist": _fmt_compact(sel["last_dist"]),
        "resFeeDrag": _fmt_compact(zero["after"] - sel["after"]),
        "lgSel": _fmt_full(sel["after"]),
        "lgBase": _fmt_full(base["after"]),
        "lgPrinc": _fmt_full(sel["principal"]),
    }


def build_calculator(boot):
    title = "ETF Compound & Tax Calculator — Compounding, Dividend Reinvestment & Tax-Advantaged Accounts | StockTier ETF"
    desc = ("ETF compounding and dividend-reinvestment simulator, plus a guide to tax-advantaged accounts in the US (Roth IRA, Traditional IRA, 401k), "
            "Korea (ISA, pension savings, IRP), Japan (NISA) and Canada (TFSA, RRSP). See the after-tax balance and cumulative asset curve in five languages.")
    head = B.head_html(title, desc, CALC_URL, boot, i18n="calculator")
    extra_head = ('<link rel="stylesheet" href="/etf/assets/calculator.css">\n'
                  '<script defer src="/etf/assets/calculator.js"></script>')
    head = head.replace("</head>", extra_head + "\n</head>")
    boot_json = json.dumps(boot, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    i18n_json = json.dumps(I18N_JS, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    presets = _presets()

    # 히어로
    hero = f'''<section class="hero">
    <div class="kicker">STOCKTIER ETF · COMPOUND &amp; TAX CALCULATOR</div>
    <h1>{L("ETF 복리·절세 계산기", "ETF Compound & Tax Calculator", "ETF 複利・節税シミュレーター", "ETF 复利与节税计算器", "Kalkulator Bunga Majemuk & Pajak ETF")}</h1>
    <p class="lead">{L("초기 투자금과 매달 적립액, 기대 수익률·배당률·보수율을 넣으면 계좌 유형별 세후 최종 자산을 계산합니다. 일반계좌와 절세 계좌(ISA·연금저축·IRP·Roth IRA 등)의 차이를 나란히 비교해 보세요.",
                        "Enter an initial amount, monthly contribution, expected return, dividend yield and expense ratio to see your after-tax balance by account type. Compare a taxable account with tax-advantaged accounts (ISA, pension, Roth IRA and more) side by side.",
                        "初期投資額・毎月の積立額・期待リターン・配当利回り・信託報酬を入力すると、口座タイプ別の税引後最終資産を計算します。一般口座と節税口座（ISA・年金貯蓄・IRP・Roth IRAなど）の差を並べて比較できます。",
                        "输入初始投资额、每月定投额、预期收益率、股息率和费率，即可计算不同账户类型的税后最终资产。并排比较普通账户与节税账户（ISA、养老金、Roth IRA 等）的长期差距。",
                        "Masukkan modal awal, setoran bulanan, ekspektasi return, imbal hasil dividen, dan rasio biaya untuk melihat saldo akhir setelah pajak per jenis akun. Bandingkan akun kena pajak dengan akun hemat pajak (ISA, pensiun, Roth IRA, dll.) secara berdampingan.")}</p>
    <div class="hero-meta">
      <span class="pill gold"><b>{L("적립식 복리 · 배당 재투자", "Monthly compounding · dividends reinvested", "積立複利・配当再投資", "定投复利 · 股息再投资", "Bunga majemuk rutin · dividen diinvestasikan ulang")}</b></span>
      <span class="pill">{L("한국·미국·일본·캐나다 절세 계좌", "KR · US · JP · CA tax accounts", "韓国・米国・日本・カナダの節税口座", "韩·美·日·加 节税账户", "Akun pajak KR · AS · JP · CA")}</span>
      <span class="pill">{L("2026년 기준 · 참고용", "2026 rules · for reference", "2026年基準・参考", "2026年标准 · 仅供参考", "Aturan 2026 · referensi")}</span>
    </div>
  </section>'''

    # ① 시뮬레이터
    sim = f'''<section class="calc-card" id="sim">
    <div class="sec-kick">01 · SIMULATOR</div>
    <h2>{L("적립식 복리 · 배당 재투자 시뮬레이터", "Compound & dividend-reinvestment simulator", "積立複利・配当再投資シミュレーター", "定投复利·股息再投资模拟器", "Simulator bunga majemuk & reinvestasi dividen")}</h2>
    <p class="calc-sub">{L("연 예상 수익률은 배당을 포함한 세전 총수익률입니다. 배당은 매년 분배·재투자하고, 계좌 유형별 세율로 분배금과 최종 차익을 과세합니다.",
                            "Expected return is the pre-tax total return including dividends. Dividends are distributed and reinvested each year; distributions and final gains are taxed at each account's rate.",
                            "予想年率リターンは配当込みの税引前トータルリターンです。配当は毎年分配・再投資し、口座タイプ別の税率で分配金と最終売却益に課税します。",
                            "预期年收益率为含股息的税前总收益率。股息每年分配再投资，并按账户类型税率对分配额和最终收益课税。",
                            "Ekspektasi return adalah total return sebelum pajak termasuk dividen. Dividen didistribusikan & diinvestasikan ulang tiap tahun; distribusi dan keuntungan akhir dikenai pajak sesuai tarif akun.")}</p>
    <div class="calc-neutral" role="note"><b>{L("예시용 복리 시뮬레이션 · 과거 가정에 기반한 참고치입니다. 수익을 보장하지 않습니다.", "Illustrative compound simulation · historical assumptions · not a guarantee of returns.", "例示用の複利シミュレーション・過去の仮定に基づく参考値であり、収益を保証しません。", "示例性复利模拟 · 基于历史假设的参考值，不保证收益。", "Simulasi bunga majemuk ilustratif · asumsi historis · bukan jaminan hasil.")}</b></div>

    <div class="preset-row" id="calcPresets">
      <span class="preset-lab">{L("대표 ETF 프리셋", "Popular ETF presets", "代表ETFプリセット", "代表ETF预设", "Preset ETF populer")}</span>
      {_presets_html(presets)}
    </div>

    <div class="calc-grid">
      <form class="calc-inputs" id="calcForm" autocomplete="off" onsubmit="return false">
        <div class="field">
          <label>{L("계좌 국가", "Account country", "口座の国", "账户国家", "Negara akun")}</label>
          <div class="seg-btns" role="group" aria-label="Country">
            <button type="button" data-family="us" class="on" aria-pressed="true">{_flag("US")}<span>{L("미국", "United States", "米国", "美国", "Amerika Serikat")}</span></button>
            <button type="button" data-family="kr" aria-pressed="false">{_flag("KR")}<span>{L("한국", "South Korea", "韓国", "韩国", "Korea Selatan")}</span></button>
          </div>
        </div>
        <div class="field" style="margin-top:12px">
          <label>{L("계좌 유형", "Account type", "口座タイプ", "账户类型", "Jenis akun")}</label>
          {_accounts_html()}
        </div>

        <div class="fields-grid">
          {_field(L("초기 투자금", "Initial investment", "初期投資額", "初始投资额", "Modal awal"), "calcInitial",
                  '<input id="calcInitial" type="number" inputmode="decimal" min="0" max="100000000000" step="any" value="10000">', "", "unitInitial", "$")}
          {_field(L("월 적립액", "Monthly contribution", "毎月積立額", "每月定投额", "Setoran bulanan"), "calcMonthly",
                  '<input id="calcMonthly" type="number" inputmode="decimal" min="0" max="1000000000" step="any" value="500">', "", "unitMonthly", "$")}
        </div>

        <div class="fields-grid" style="margin-top:10px">
          {_field(L("투자 기간", "Investment period", "投資期間", "投资期限", "Jangka waktu"), "calcYears",
                  '<div class="years-row"><input id="calcYearsRange" type="range" min="1" max="40" step="1" value="20" aria-label="Years"><input id="calcYears" type="number" min="1" max="40" step="1" value="20"></div>',
                  L("1~40년", "1–40 years", "1〜40年", "1~40年", "1–40 tahun"), "")}
          {_field(L("연 예상 수익률 (배당 포함)", "Expected annual return (incl. dividends)", "予想年率リターン（配当込み）", "预期年收益率（含股息）", "Ekspektasi return tahunan (termasuk dividen)"), "calcRet",
                  '<input id="calcRet" type="number" inputmode="decimal" min="-20" max="40" step="0.1" value="7">',
                  L("세전 · 배당 포함", "pre-tax · incl. dividends", "税引前・配当込み", "税前 · 含股息", "sebelum pajak · termasuk dividen"), "unitRet")}
        </div>

        <div class="fields-grid" style="margin-top:10px">
          {_field(L("연 배당률", "Annual dividend yield", "年間配当利回り", "年股息率", "Imbal hasil dividen tahunan"), "calcDiv",
                  '<input id="calcDiv" type="number" inputmode="decimal" min="0" max="20" step="0.1" value="2">',
                  L("매년 분배·재투자", "distributed & reinvested yearly", "毎年分配・再投資", "每年分配再投资", "dibagi & diinvestasikan tiap tahun"), "unitDiv")}
          {_field(L("연간 총보수율", "Annual expense ratio (TER)", "年間信託報酬率（TER）", "年总费率（TER）", "Rasio biaya tahunan (TER)"), "calcFee",
                  '<input id="calcFee" type="number" inputmode="decimal" min="0" max="3" step="0.001" value="0.09">',
                  L("ETF 운용보수 등", "ETF management fee, etc.", "ETF運用手数料など", "ETF管理费等", "Biaya pengelolaan ETF dll."), "unitFee")}
        </div>
      </form>

      <div class="res-panel" aria-live="polite">
        <div class="res-k">{L("최종 예상 자산 (세후)", "Projected balance (after tax)", "最終予想資産（税引後）", "最终预计资产（税后）", "Proyeksi saldo (setelah pajak)")}</div>
        <div class="res-main" id="resMain">—</div>
        <div class="res-main-full" id="resMainFull"></div>
        <div class="res-sub" id="resSub"></div>
        <div class="res-kpis">
          <div class="kpi"><div class="k">{L("원금 (총 납입액)", "Principal (paid in)", "元本（総積立額）", "本金（总投入）", "Pokok (setoran)")}</div><div class="v" id="kpiPrincipal">—</div></div>
          <div class="kpi"><div class="k">{L("복리 수익 (세후)", "Compound gain (after tax)", "複利収益（税引後）", "复利收益（税后）", "Laba majemuk (setelah pajak)")}</div><div class="v" id="kpiGain">—</div></div>
          <div class="kpi"><div class="k">{L("세금 합계", "Total tax", "税負担合計", "税费合计", "Total pajak")}</div><div class="v" id="kpiTax">—</div></div>
          <div class="kpi"><div class="k">{L("절세 효과 (vs 일반계좌)", "Tax saved (vs taxable)", "節税効果（一般口座比）", "节税效果（对比普通账户）", "Hemat pajak (vs kena pajak)")}</div><div class="v" id="kpiSaved">—</div></div>
        </div>
        <div class="kpi-formula" id="kpiFormula">—</div>
        <div class="res-extra">
          <span>{L("연간 예상 분배금 (마지막 해)", "Est. annual distribution (final year)", "年間予想分配金（最終年）", "预计年分配额（末年）", "Estimasi distribusi tahunan (tahun terakhir)")} <b id="resDist">—</b></span>
          <span>{L("보수율 차감액 (보수 0% 대비)", "Fee drag (vs 0% fee)", "信託報酬の差（0%比）", "费率拖累（对比0%）", "Dampak biaya (vs 0%)")} <b id="resFeeDrag">—</b></span>
        </div>
        <div class="credit-line" id="creditLine" hidden></div>
        <div class="note-line" id="noteLine" hidden></div>
        <ul class="calc-warn" id="calcWarn" hidden></ul>

        <div class="legend" id="calcLegend">
          <span><i></i>{L("선택 계좌 (세후)", "Selected account (after tax)", "選択口座（税引後）", "所选账户（税后）", "Akun dipilih (setelah pajak)")} <b id="lgSel">—</b></span>
          <span><i class="base"></i>{L("일반계좌 기준 (세후)", "Taxable baseline (after tax)", "一般口座ベース（税引後）", "普通账户基准（税后）", "Dasar kena pajak (setelah pajak)")} <b id="lgBase">—</b></span>
          <span><i class="princ"></i>{L("원금 (납입액)", "Principal (paid in)", "元本（積立額）", "本金（投入额）", "Pokok (setoran)")} <b id="lgPrinc">—</b></span>
        </div>
        <div class="chart-box">
          <svg id="calcChart" viewBox="0 0 720 300" role="img" aria-label="Cumulative balance curve"></svg>
        </div>
        <p class="chart-note">{L("세후 기준 누적 자산 곡선 — 각 연도 시점의 인출세를 반영해 위 최종 세후 자산과 같은 기준입니다", "After-tax balance curve — exit tax applied at each year point, same basis as the after-tax total above", "税引後ベースの累積資産曲線 — 各年時点の引出税を反映し、上部の税引後資産と同じ基準です", "税后口径累计资产曲线 — 反映各年度时点的取出税，与上方税后资产同一口径", "Kurva saldo setelah pajak — pajak penarikan diterapkan di tiap tahun, sama dengan angka setelah pajak di atas")}</p>
      </div>
    </div>

    <div class="fee-cmp" id="feeCmp">
      <div class="fee-head">
        <h3>{L("보수율 차감 비교", "Expense ratio drag", "信託報酬の影響比較", "费率影响对比", "Perbandingan dampak biaya")}</h3>
        <span>{L("같은 조건에서 보수율만 바꾼 최종 세후 자산", "Final after-tax balance with only the fee changed", "条件を同じくして信託報酬だけ変えた税引後資産", "相同条件下仅改变费率的税后最终资产", "Saldo akhir setelah pajak dengan hanya biaya yang diubah")}</span>
      </div>
      <div id="feeRows"></div>
    </div>
  </section>'''

    # 정적 초기 결과 값 (기본 입력 예시 — JS 와 같은 식으로 미리 계산)
    _d = default_result_values()
    for _k, _v in _d.items():
        sim = re.sub(r'(id="' + _k + r'"[^>]*>)—(<)', lambda m: m.group(1) + _v + m.group(2), sim, count=1)

    # ② 절세 가이드
    guide = f'''<section class="calc-card" id="guide">
    <div class="sec-kick">02 · TAX-ADVANTAGED ACCOUNTS</div>
    <h2>{L("나라별 절세 계좌 한눈에 비교", "Tax-advantaged accounts by country", "国別・節税口座の比較", "各国节税账户一览", "Akun hemat pajak per negara")}</h2>
    <p class="calc-sub">{L("한국·미국·일본·캐나다의 주요 절세 계좌를 2026년 공시 기준으로 정리했습니다. 실제 적용은 소득·가입 조건에 따라 다릅니다.",
                            "Major tax-advantaged accounts in Korea, the US, Japan and Canada as published for 2026. Actual treatment depends on income and eligibility.",
                            "韓国・米国・日本・カナダの主な節税口座を2026年公表基準で整理しました。実際の適用は所得・加入条件により異なります。",
                            "按2026年公布标准整理了韩国、美国、日本、加拿大的主要节税账户。实际适用因收入与资格条件而异。",
                            "Akun hemat pajak utama di Korea, AS, Jepang, dan Kanada menurut data 2026. Penerapan sebenarnya tergantung penghasilan & kelayakan.")}</p>
    <p class="g-hint">{L("표가 잘리면 좌우로 밀어 전체 열을 볼 수 있습니다.", "Swipe the table sideways to see every column.", "表が切れる場合は横にスクロールして全列を表示できます。", "表格被截断时可左右滑动查看全部列。", "Geser tabel ke samping untuk melihat semua kolom.")}</p>
    <div class="g-tabs" id="guideTabs" role="tablist">
      <button type="button" class="g-tab on" role="tab" aria-selected="true" data-country="us">{_flag("US")}<span>{L("미국", "United States", "米国", "美国", "AS")}</span></button>
      <button type="button" class="g-tab" role="tab" aria-selected="false" data-country="kr">{_flag("KR")}<span>{L("한국", "South Korea", "韓国", "韩国", "Korea")}</span></button>
      <button type="button" class="g-tab" role="tab" aria-selected="false" data-country="jp">{_flag("JP")}<span>{L("일본", "Japan", "日本", "日本", "Jepang")}</span></button>
      <button type="button" class="g-tab" role="tab" aria-selected="false" data-country="ca">{_flag("CA")}<span>{L("캐나다", "Canada", "カナダ", "加拿大", "Kanada")}</span></button>
    </div>
    <div class="g-panel" data-panel="us" role="tabpanel">{_guide_us()}</div>
    <div class="g-panel" data-panel="kr" role="tabpanel" hidden>{_guide_kr()}</div>
    <div class="g-panel" data-panel="jp" role="tabpanel" hidden>{_guide_jp()}</div>
    <div class="g-panel" data-panel="ca" role="tabpanel" hidden>{_guide_ca()}</div>
  </section>'''

    disclaimer = f'''<div class="rules"><p>{L(
        "세법·세율·공제 한도는 개인 소득·거주 지역·시점에 따라 달라질 수 있으며, 이 계산기는 참고용 단순 시뮬레이션입니다. 투자 손익을 보장하지 않으며 투자 자문·세무 자문이 아닙니다. 실제 절세 전략은 세무사·증권사·공식 기관 안내를 확인하세요.",
        "Tax rules, rates and limits vary by income, residence and tax year. This calculator is a simplified illustration for reference only and does not guarantee returns or constitute investment or tax advice. Confirm your strategy with a tax professional, broker or official source.",
        "税制・税率・控除限度は所得・居住地・時点により異なります。本計算機は参考用の簡易シミュレーションであり、運用成果を保証せず、投資助言・税務助言ではありません。実際の節税策は税理士・証券会社・公的機関の案内をご確認ください。",
        "税法、税率与扣除限额可能因个人收入、居住地和时间而异。本计算器仅为参考性简化模拟，不保证投资收益，也不构成投资或税务建议。实际节税方案请咨询税务师、券商或官方机构。",
        "Aturan pajak, tarif, dan batas dapat berbeda menurut penghasilan, domisili, dan tahun pajak. Kalkulator ini hanya simulasi sederhana untuk referensi, tidak menjamin hasil, dan bukan nasihat investasi atau pajak. Konfirmasikan strategi Anda dengan konsultan pajak, broker, atau sumber resmi.")}</p>
      <p style="opacity:.85">{L(
        "보수율·배당률 프리셋: StockTier ETF 데이터(Yahoo Finance·Naver, 2026-12-29) · 한도 출처: IRS 2026 · CRA 2026 · 일본 국세청 2026 · 한국 국세청(NTS) 2026",
        "Fee and dividend presets: StockTier ETF data (Yahoo Finance · Naver, 2026-12-29) · Limits: IRS 2026 · CRA 2026 · Japan NTA 2026 · Korea NTS 2026",
        "信託報酬・配当利回りプリセット: StockTier ETFデータ（Yahoo Finance・Naver、2026-12-29）・限度出典: IRS 2026・CRA 2026・国税庁 2026・韓国国税庁(NTS) 2026",
        "费率·股息率预设：StockTier ETF 数据（Yahoo Finance·Naver，2026-12-29）· 限额来源：IRS 2026 · CRA 2026 · 日本国税厅 2026 · 韩国国税厅(NTS) 2026",
        "Preset biaya & dividen: data StockTier ETF (Yahoo Finance · Naver, 2026-12-29) · Batas: IRS 2026 · CRA 2026 · NTA Jepang 2026 · NTS Korea 2026")}</p></div>'''

    body = f'''{B.header_html(active="calc")}
<main class="calc-wrap">
  {hero}
  {sim}
  {guide}
  {B.newsletter_html()}
  {disclaimer}
</main>
{B.footer_html()}
<script id="calcI18n" type="application/json">{i18n_json}</script>
</body>
</html>'''

    full, _st = B.split_and_write(head + body, "calculator")
    d = os.path.join(ETF, "calculator")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "index.html")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(full)
    return p


if __name__ == "__main__":
    import sys
    sys.modules.setdefault("etf_build", B)
    boot = B.boot_obj()
    print(build_calculator(boot))
