#!/usr/bin/env python3
"""StockTier — 초기 HTML 언어 분리기 (EN 기본 + 타 언어 JSON 사이드카).

정적 페이지의 `<span data-lang="ko">…</span>` 같은 다국어 요소 묶음을
  - 기본 언어(en)만 남긴 깔끔한 HTML (요소에 data-i18n="N" 부여)
  - 언어별 번역 JSON (/…/i18n/{key}.json → {"0": {"ko": "…", …}, …})
으로 분리한다. 브라우저는 HTML을 EN으로 즉시 렌더하고, 사용자가 언어를 바꾸면
JS(site.js / etf.js)가 JSON을 한 번 받아 [data-i18n] 요소의 내용을 교체한다.

규칙
  * data-lang 요소는 같은 태그의 연속 형제(공백 텍스트 허용)끼리 한 "단위"로 묶는다.
  * 단위에서 en 요소의 내용이 기본값. 타 언어 값이 en과 같으면(폴백 중복) 저장하지 않는다.
  * `<title data-ko=…>` / `<meta name="description" data-ko=…>` 속성은 JSON의
    "__title" / "__desc" 키로 옮기고 HTML에서는 제거한다(영문 텍스트·content 유지).
"""
from __future__ import annotations

import html as H
import json
import os
import re
from html.parser import HTMLParser

LANGS = ("ko", "en", "ja", "zh", "id")
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class Node:
    __slots__ = ("tag", "attrs", "attr_list", "start_text", "children", "text", "self_close")

    def __init__(self, tag=None, attrs=None, attr_list=None, start_text="", text=None, self_close=False):
        self.tag = tag
        self.attrs = attrs
        self.attr_list = attr_list
        self.start_text = start_text
        self.children = []
        self.text = text
        self.self_close = self_close

    @property
    def is_text(self):
        return self.tag is None


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = Node(tag="#root", attrs={}, attr_list=[], start_text="")
        self.stack = [self.root]
        self.errors = 0

    def _append(self, node):
        self.stack[-1].children.append(node)

    def handle_starttag(self, tag, attrs):
        n = Node(tag=tag, attrs=dict(attrs), attr_list=list(attrs), start_text=self.get_starttag_text() or ("<" + tag + ">"))
        self._append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        n = Node(tag=tag, attrs=dict(attrs), attr_list=list(attrs), start_text=self.get_starttag_text() or ("<" + tag + "/>"), self_close=True)
        self._append(n)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return
        self.errors += 1

    def handle_data(self, data):
        self._append(Node(text=data))

    def handle_entityref(self, name):
        self._append(Node(text="&" + name + ";"))

    def handle_charref(self, name):
        self._append(Node(text="&#" + name + ";"))

    def handle_comment(self, data):
        self._append(Node(text="<!--" + data + "-->"))

    def handle_decl(self, decl):
        self._append(Node(text="<!" + decl + ">"))

    def handle_pi(self, data):
        self._append(Node(text="<?" + data + ">"))


def _start_tag(tag, attr_list):
    parts = ["<", tag]
    for k, v in attr_list:
        if v is None:
            parts.append(" " + k)
        else:
            parts.append(f' {k}="{H.escape(str(v), quote=True)}"')
    parts.append(">")
    return "".join(parts)


def _serialize(node, out):
    if node.is_text:
        out.append(node.text)
        return
    if node.tag == "#root":
        for c in node.children:
            _serialize(c, out)
        return
    out.append(node.start_text)
    if node.self_close or node.tag in VOID:
        return
    for c in node.children:
        _serialize(c, out)
    out.append("</" + node.tag + ">")


def serialize(node):
    out = []
    _serialize(node, out)
    return "".join(out)


def _inner(node):
    out = []
    for c in node.children:
        _serialize(c, out)
    return "".join(out)


def _is_ws(n):
    """공백·주석만 있는 텍스트 노드 — 형제 묶음 사이에서 무시한다."""
    if not n.is_text or n.text is None:
        return False
    t = n.text.strip()
    if t == "":
        return True
    return t.startswith("<!--") and t.endswith("-->")



def _norm_ws(s):
    return re.sub(r"\s+", " ", s).strip()


def _clean_lang_html(html_text, lg):
    """번역 값 안에 섞인 다른 언어 data-lang 요소를 제거하고, 해당 언어 요소는 풀어(unwrap) 쓴다."""
    if "data-lang" not in html_text:
        return html_text
    b = _Builder()
    b.feed(html_text)
    b.close()

    def clean(node):
        out = []
        for c in node.children:
            if c.is_text:
                out.append(c)
                continue
            dl = c.attrs.get("data-lang") if c.attrs else None
            if dl in LANGS and dl != lg:
                continue
            if dl == lg:
                clean(c)
                out.extend(c.children)
                continue
            clean(c)
            out.append(c)
        node.children = out

    clean(b.root)
    return serialize(b.root)


def split_html(doc: str):
    """HTML → (EN 기본 HTML, translations dict, stats)."""
    b = _Builder()
    b.feed(doc)
    b.close()
    root = b.root
    tr = {}
    stats = {"units": 0, "langs": {}, "single_lang_units": 0, "attr_units": 0}
    counter = [0]

    def assign(node, only_non_en=False):
        idx = str(counter[0])
        counter[0] += 1
        node.attr_list = [(k, v) for k, v in node.attr_list if k != "data-lang"] + [("data-i18n", idx)]
        if only_non_en:
            node.attr_list.append(("data-i18n-only", "1"))
        node.attrs.pop("data-lang", None)
        node.attrs["data-i18n"] = idx
        node.start_text = _start_tag(node.tag, node.attr_list)
        return node, idx

    def walk(parent):
        children = parent.children
        i = 0
        while i < len(children):
            c = children[i]
            if c.is_text:
                i += 1
                continue
            lg = c.attrs.get("data-lang") if c.attrs else None
            if lg in LANGS and c.tag not in ("html", "head", "body"):
                # 연속 형제(공백 텍스트 허용) 중 같은 태그 + data-lang 요소를 모은다
                run = [c]
                idxs = [i]
                seen = {lg}
                j = i + 1
                while j < len(children):
                    k = j
                    while k < len(children) and _is_ws(children[k]):
                        k += 1
                    if k >= len(children):
                        break
                    nxt = children[k]
                    if (not nxt.is_text and nxt.tag == c.tag and nxt.attrs.get("data-lang") in LANGS
                            and nxt.attrs.get("data-lang") not in seen):
                        run.append(nxt)
                        idxs.append(k)
                        seen.add(nxt.attrs.get("data-lang"))
                        j = k + 1
                    else:
                        break
                members = {n.attrs.get("data-lang"): n for n in run}
                en_node = members.get("en")
                vals = {}
                if en_node is not None:
                    en_inner = _inner(en_node)
                    for n in run:
                        nlg = n.attrs.get("data-lang")
                        if n is en_node:
                            continue
                        inner = _clean_lang_html(_inner(n), nlg)
                        if _norm_ws(inner) and inner != en_inner:
                            vals[nlg] = inner
                    kept, idx = assign(en_node)
                else:
                    # en 없는 단위(예: ja/zh/id 전용 안내문) — HTML 기본은 빈 요소, 언어별 내용은 JSON
                    for n in run:
                        nlg = n.attrs.get("data-lang")
                        inner = _clean_lang_html(_inner(n), nlg)
                        if _norm_ws(inner):
                            vals[nlg] = inner
                    kept, idx = assign(run[0], only_non_en=True)
                    kept.children = []
                    kept.self_close = False
                    stats["non_en_only"] = stats.get("non_en_only", 0) + 1
                if vals:
                    tr[idx] = vals
                    stats["units"] += 1
                    for k in vals:
                        stats["langs"][k] = stats["langs"].get(k, 0) + 1
                else:
                    stats["single_lang_units"] += 1
                # 새 자식 목록: 첫 자리(kept)와 그 사이 공백만 유지, 나머지 제거
                new_children = []
                for pos, ch in enumerate(children):
                    if pos < idxs[0] or pos > idxs[-1]:
                        new_children.append(ch)
                    elif ch is kept:
                        new_children.append(kept)
                    elif _is_ws(ch) and pos > idxs[0]:
                        # 형제 사이 공백은 마지막 요소 뒤가 아니면 제거
                        continue
                children[:] = new_children
                if kept.children:
                    # EN 요소 안에 중첩된 data-lang 요소(예: 링크 라벨의 ja/zh 변형)도 따로 분리한다
                    walk(kept)
                try:
                    i = children.index(kept) + 1
                except ValueError:
                    i += 1
                continue
            walk(c)
            i += 1

    walk(root)

    # <title data-xx> / <meta name="description" data-xx> — 속성 언어를 JSON으로 이동
    def fix_head(node):
        if node.is_text:
            return
        if node.tag in ("title", "meta"):
            dl = [(k, v) for k, v in node.attr_list if k.startswith("data-") and k[5:] in LANGS]
            if dl:
                key = "__title" if node.tag == "title" else ("__desc" if node.attrs.get("name") == "description" else "__meta_" + str(node.attrs.get("property") or node.attrs.get("name") or ""))
                m = tr.setdefault(key, {})
                for k, v in dl:
                    m[k[5:]] = v
                node.attr_list = [(k, v) for k, v in node.attr_list if not (k.startswith("data-") and k[5:] in LANGS)]
                node.start_text = _start_tag(node.tag, node.attr_list)
                stats["attr_units"] += 1
        for c in node.children:
            fix_head(c)

    fix_head(root)
    out_html = serialize(root)
    return out_html, tr, stats


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))


def split_file(path, json_path):
    with open(path, encoding="utf-8") as f:
        doc = f.read()
    if 'data-i18n="' in doc:
        # 이미 분리된 파일 — 재실행 시 건너뛴다
        return None
    new_html, tr, stats = split_html(doc)
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_html)
    write_json(json_path, tr)
    return stats


if __name__ == "__main__":
    import sys
    p = sys.argv[1]
    jp = sys.argv[2] if len(sys.argv) > 2 else "/tmp/lang.json"
    st = split_file(p, jp)
    print(st)
