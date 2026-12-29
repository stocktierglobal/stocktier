#!/usr/bin/env python3
"""ChartTier /charttier/ 초기 HTML 영어(en) 기본 정비 (멱등).

원본 템플릿의 정적 마크업이 한국어였고 JS(syncLangUI)가 로드 뒤에야 EN으로 바꿔 놓아
Googlebot·미실행 크롤러가 한국어 HTML을 받았다. 이 스크립트는 페이지 안의 I18N 사전(en)을
읽어 모든 `data-i18n` 요소의 기본 텍스트와 `data-i18n-aria` aria-label을 영어로 바꾼다.
런타임 동작(syncLangUI)은 그대로라 언어 버튼을 누르면 KO/JA/ZH로 전환된다.

  python3 scripts/charttier_en.py
"""
import html as H
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE = os.path.join(ROOT, "site", "charttier", "index.html")


class JsParser:
    """작은 JS 객체 리터럴 파서 (I18N 사전: 문자열·숫자·중첩 객체, 식별자 키)."""

    def __init__(self, s):
        self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t\r\n":
            self.i += 1

    def parse(self):
        self.ws()
        v = self.value()
        self.ws()
        return v

    def value(self):
        self.ws()
        c = self.s[self.i]
        if c == "{":
            self.i += 1
            out = {}
            while True:
                self.ws()
                if self.s[self.i] == "}":
                    self.i += 1
                    return out
                k = self.key()
                self.ws()
                assert self.s[self.i] == ":"
                self.i += 1
                out[k] = self.value()
                self.ws()
                if self.s[self.i] == ",":
                    self.i += 1
                    continue
                if self.s[self.i] == "}":
                    self.i += 1
                    return out
                raise ValueError((self.i, self.s[self.i:self.i + 40]))
        if c == "[":
            self.i += 1
            out = []
            while True:
                self.ws()
                if self.s[self.i] == "]":
                    self.i += 1
                    return out
                out.append(self.value())
                self.ws()
                if self.s[self.i] == ",":
                    self.i += 1
                    continue
                if self.s[self.i] == "]":
                    self.i += 1
                    return out
                raise ValueError((self.i, self.s[self.i:self.i + 40]))
        if c in "'\"":
            return self.string()
        m = re.match(r"-?\d+(\.\d+)?([eE][+-]?\d+)?", self.s[self.i:])
        if m:
            self.i += m.end()
            return float(m.group(0)) if ("." in m.group(0) or "e" in m.group(0) or "E" in m.group(0)) else int(m.group(0))
        m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", self.s[self.i:])
        if m:
            w = m.group(0)
            self.i += m.end()
            return {"true": True, "false": False, "null": None}.get(w, w)
        raise ValueError((self.i, self.s[self.i:self.i + 60]))

    def key(self):
        self.ws()
        c = self.s[self.i]
        if c in "'\"":
            return self.string()
        m = re.match(r"[A-Za-z_$][A-Za-z0-9_$]*", self.s[self.i:])
        if not m:
            raise ValueError((self.i, self.s[self.i:self.i + 60]))
        self.i += m.end()
        return m.group(0)

    def string(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        while True:
            c = self.s[self.i]
            if c == "\\":
                n = self.s[self.i + 1]
                self.i += 2
                if n == "n":
                    out.append("\n")
                elif n == "t":
                    out.append("\t")
                elif n == "r":
                    out.append("\r")
                elif n == "u":
                    out.append(chr(int(self.s[self.i:self.i + 4], 16)))
                    self.i += 4
                elif n == "b":
                    out.append("\b")
                elif n == "f":
                    out.append("\f")
                elif n == "v":
                    out.append("\v")
                elif n == "0":
                    out.append("\0")
                elif n == "\n":
                    pass
                else:
                    out.append(n)
            elif c == q:
                self.i += 1
                return "".join(out)
            else:
                out.append(c)
                self.i += 1


def load_i18n(html_text):
    i = html_text.find("const I18N = {")
    assert i >= 0, "I18N dictionary not found"
    j = html_text.find("\n};\n", i)
    return JsParser(html_text[i + len("const I18N = "):j + 2]).parse()


def esc_text(v):
    return H.escape(str(v), quote=False)


def apply_en_defaults(html_text):
    en = load_i18n(html_text)["en"]

    pat = re.compile(r'(<([a-zA-Z][a-zA-Z0-9]*)\b([^>]*\bdata-i18n="([A-Za-z0-9_]+)"[^>]*)>)([^<]*)(</\2>)')

    def sub_text(m):
        val = en.get(m.group(4))
        if val is None:
            return m.group(0)
        return m.group(1) + esc_text(val) + m.group(6)

    html_text = pat.sub(sub_text, html_text)

    def sub_aria(m):
        tag, attrs = m.group(1), m.group(2)
        km = re.search(r'data-i18n-aria="([A-Za-z0-9_]+)"', attrs)
        if not km:
            return m.group(0)
        val = en.get(km.group(1))
        if val is None:
            return m.group(0)
        if re.search(r'\baria-label="[^"]*"', attrs):
            attrs2 = re.sub(r'\baria-label="[^"]*"', 'aria-label="' + H.escape(val, quote=True) + '"', attrs, count=1)
        else:
            attrs2 = attrs + ' aria-label="' + H.escape(val, quote=True) + '"'
        return tag + attrs2 + ">"

    html_text = re.sub(r"(<[a-zA-Z][a-zA-Z0-9]*)\b([^>]*\bdata-i18n-aria=\"[A-Za-z0-9_]+\"[^>]*)>", sub_aria, html_text)
    return html_text


# id 로만 JS가 채우는 정적 기본 문구 (초기 HTML에 한국어가 남지 않게 EN 값으로)
ID_EN = {
    "qTf": "tf_1d", "qName": "blindName", "posState": "flatState", "inspLabel": "inspBase",
    "btnBuyMain": "btnBuy", "btnSellMain": "btnSellMain", "vdHead": "verdictWin",
    "lblMy": "myRet", "lblHold": "holdRet", "lblRange": "rngLabel", "lblStudy": "studyTitle",
    "btnNext": "nextQ", "btnSumPractice": "sumPractice", "btnSumReplay": "sumReplay",
    "btnEmptyReset": "emptyReset", "btnReset": "resetStats", "btnResetCancel": "resetCancel", "btnSavePng": "savePng",
}


def apply_id_labels(html_text):
    en = load_i18n(html_text)["en"]
    for idn, key in ID_EN.items():
        val = en.get(key)
        if not val:
            continue
        pat = re.compile(r'(<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*\bid="' + re.escape(idn) + r'"[^>]*>)([^<]*)(</\2>)')
        html_text = pat.sub(lambda m: m.group(1) + esc_text(val) + m.group(4), html_text, count=1)
    # posPnl "실현 +0.00%" → Realized +0.00%
    val = (en.get("realPnl") or "Realized {v}").replace("{v}", "+0.00%")
    html_text = re.sub(r'(<span id="posPnl">)[^<]*(</span>)', lambda m: m.group(1) + esc_text(val) + m.group(2), html_text, count=1)
    return html_text


def add_footer_about_contact(html_text):
    """푸터 법적 링크 줄에 About · Contact 추가 (모든 신뢰 페이지가 일반 <a href>로 이어지도록)."""
    if 'id="footAboutLink"' in html_text:
        return html_text
    anchor = '<a class="stlink" id="footPrivacyLink"'
    assert html_text.count(anchor) == 1
    add = ('<a class="stlink" id="footAboutLink" href="https://stocktierglobal.com/about/" target="_blank" rel="noopener noreferrer">About</a> · '
           '<a class="stlink" id="footContactLink" href="https://stocktierglobal.com/contact/" target="_blank" rel="noopener noreferrer">Contact</a> · ')
    return html_text.replace(anchor, add + anchor, 1)


def use_server_daily(html_text):
    """dailyPicks()가 서버가 심은 DATA.daily(날짜 일치 시)를 우선 사용하도록 패치."""
    if "DATA.daily" in html_text:
        return html_text
    old = "function dailyPicks(dateStr){\n  const rnd = mulberry32(hashStr('cq3-daily-v1-' + dateStr));"
    new = ("function dailyPicks(dateStr){\n"
           "  const sd = DATA && DATA.daily;\n"
           "  if(sd && sd.date === dateStr && Array.isArray(sd.picks) && sd.picks.length === DAILY_N && sd.picks.every(id => byId(id))) return sd.picks.slice();\n"
           "  const rnd = mulberry32(hashStr('cq3-daily-v1-' + dateStr));")
    assert html_text.count(old) == 1, "dailyPicks anchor not found"
    return html_text.replace(old, new, 1)


def main():
    txt = open(PAGE, encoding="utf-8").read()
    new = apply_en_defaults(txt)
    new = apply_id_labels(new)
    new = add_footer_about_contact(new)
    new = use_server_daily(new)
    if new != txt:
        with open(PAGE, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"charttier EN defaults applied: {len(txt)} -> {len(new)} bytes")
    else:
        print("charttier EN defaults: already applied")


if __name__ == "__main__":
    main()
