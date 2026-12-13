"""Deterministic reader and evidence ledger. All author-controlled content is plain text."""
from __future__ import annotations

from html import escape as h
from pathlib import Path

from validation import ANCHORS, DOMAINS, KINDS, MODES, ORIGINS, RELATIONS, ROLES, SECTIONS

REVIEW = {"consistency": "原文对照", "innovation": "新增认识", "citations": "关键引文", "unresolved": "仍待回答"}
STATE = {"read": "已阅读", "partial": "仅部分可得", "missing": "未取得"}


def go(key, label=None):
    return f'<a href="#item-{key}">{h(label or key)}</a>'


def links(values):
    return " · ".join(go(s) for s in values)


def dl(rows):
    return '<dl>' + ''.join(
        f'<div class="row"><dt>{h(label)}</dt><dd>{h(content)}</dd></div>'
        for label, content in rows if content
    ) + '</dl>'


def ref(at):
    source, _, tail = at.partition("#")
    return f'<div class="ref">{go(source)} · {h(tail)}</div>'


def panel_title(e):
    if e["kind"] == "panel":
        return f'{e["figure"]} · {e["label"]}' + (f' · {e["crop"]["unlabelled"]}' if "unlabelled" in e["crop"] else "")
    return e["label"]


def count_items(doc):
    figures, items = doc["figures"], doc["evidence"]
    counts = {}
    for sup, prefix in ((False, "主"), (True, "补充")):
        figs = {f["id"] for f in figures if f["supplement"] == sup}
        counts[prefix + "图"] = len(figs)
        counts[prefix + "图分图"] = sum(e.get("figure") in figs for e in items)
        counts[prefix + "表"] = sum(e["kind"] == "table" and e["supplement"] == sup for e in items)
    counts["独立方法"] = len(doc["methods"])
    counts["参数条目"] = sum(len(m["parameters"]) for m in doc["methods"])
    counts["无图表证据项"] = sum(e["kind"] not in ("panel", "table") for e in items)
    counts["原文单元"] = len(doc["passages"])
    return counts


def render_html(doc, audit, index, images):
    css = Path(__file__).with_name("reader.css").read_text(encoding="utf-8")
    questions = sorted(doc["questions"], key=lambda q: list(ROLES).index(q["role"]))
    first = questions[0]
    items = index["evidence"]
    out = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
           'img-src data:; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">',
           f'<title>{h(doc["title"])} · 科学问题精读</title><style>{css}</style></head><body>',
           '<header id="top"><div class="mast"><span class="brand">SLRCC / PAPER READER</span>',
           f'<span class="mode {"alert" if doc["mode"] != "full" else ""}">{MODES[doc["mode"]]}</span></div>',
           f'<p class="paper">{h(doc["title"])}</p><p class="meta">{h(doc["citation"])}</p>',
           f'<div class="hero"><div class="kicker">作者要解决的科学问题 · {ORIGINS[first["origin"]]}</div>',
           f'<h1>{h(first["ask"])}</h1>']
    add = out.append
    for q in questions[1:]:
        if q["role"] == "main":
            add(f'<h3>{go(q["id"], q["ask"])}</h3>')
    add(f'<div class="lead"><strong>证据给出的短答</strong>　{h(first["verdict"])}'
        f'<br><span class="accent">边界</span>　{h(first["limit"])}</div></div>')
    nav = [("questions", "问题与依据"), ("sources", "材料范围"), ("abstract", "原文对照"),
           ("evidence", "逐图与表"), ("bridges", "证据衔接"), ("methods", "方法与参数"),
           ("discussion", "讨论与结论"), ("review", "最终复核")]
    nav = [(k, v) for k, v in nav if k not in ("methods", "bridges") or doc[k]]
    add('<nav aria-label="阅读目录">' + ''.join(f'<a href="#{k}">{v}</a>' for k, v in nav) + '</nav></header><main>')

    def section(key, title):
        number = 1 + [k for k, _ in nav].index(key)
        add(f'<section id="{key}"><h2><span class="num">{number:02}</span>{title}</h2>')

    section("questions", "从缺口到可检验的问题")
    for q in questions:
        qid = q["id"]
        parent = ' · 上接 ' + go(q["parent"]) if q.get("parent") else ""
        add(f'<article id="item-{qid}" data-question="{qid}"><div class="kicker">{qid} · {ROLES[q["role"]]} · '
            f'{ORIGINS[q["origin"]]}{parent}</div><h3>{h(q["ask"])}</h3>')
        add(dl([("此前已知", q.get("known")), ("仍有分歧", q.get("gap")),
                ("作者假设", q.get("hypothesis")), ("如何辨别", q.get("distinguish"))]))
        for a in q["anchors"]:
            is_quote = a["format"] == "quote"
            add(f'<div class="quote"><div class="meta">{ANCHORS[a["kind"]]} · {"原句" if is_quote else "转述"}</div>')
            tag = "blockquote" if is_quote else "p"
            add(f'<{tag}>{h(a["text"])}</{tag}>' + ref(a["at"]) + '</div>')
        add(dl([("判断的不确定性", q.get("ambiguity")), ("设计能回答", q["answerable"])]))
        add('<div class="answergrid"><div><div class="kicker">作者的解释</div>'
            f'<p>{h(q["author"])}</p></div><div class="judgment"><div class="kicker">证据允许的判断</div>'
            f'<p>{h(q["verdict"])}</p></div></div>')
        add(f'<p><strong>保留的疑问</strong>　{h(q["limit"])}</p><p>关键依据　{links(q["key"])}</p>')
        add('<ul class="map">')
        for e in items.values():
            for lnk in e["links"]:
                if lnk["question"] == qid:
                    add(f'<li>{go(e["id"])} · {RELATIONS[lnk["relation"]]}　{h(lnk["why"])}</li>')
        add('</ul></article>')
    add("</section>")

    section("sources", "本次读到了哪些材料")
    for s in doc["sources"]:
        label = h(s["label"])
        if "url" in s:
            label = f'<a href="{h(s["url"])}" rel="noreferrer">{label}</a>'
        add(f'<article id="item-{s["id"]}"><strong>{s["id"]} · {label}</strong>'
            f'<p>{STATE[s["state"]]}。{h(s["scope"])}</p></article>')
    if doc["absent"]:
        add(dl([(SECTIONS[k] + "范围", why) for k, why in doc["absent"].items()]))
    add("</section>")

    shown = set()

    def passage(p):
        k = p["id"]
        if k in shown:
            add(f'<p class="ref">同一段原文也涉及此处，参见 {go(k)}</p>')
            return
        shown.add(k)
        add(f'<div class="passage" id="item-{k}" data-passage="{k}"><div class="kicker">{SECTIONS[p["section"]]} · {k}</div>')
        add(ref(p["at"]))
        if "summary" in p:
            add(f'<p>内容概述　{h(p["summary"])}</p><small>{h(p["restriction"])}</small>')
        else:
            add(f'<blockquote dir="auto">{h(p["original"])}</blockquote><p class="translation">{h(p["zh"])}</p>')
        add(f'<div class="argument">{h(p["comment"])}</div>')
        if p["evidence"]:
            add(f'<div class="ref">对应证据　{links(p["evidence"])}</div>')
        add("</div>")

    def passages_for(*sections):
        for section_name in sections:
            for p in doc["passages"]:
                if p["section"] == section_name and p["id"] not in shown:
                    passage(p)

    def zoom(tag):
        return ('<details class="zoom"><summary title="点击按原始像素查看，再次点击还原">'
                + tag + '<span>点击图片放大或还原</span></summary></details>')

    def evidence(e):
        k = e["id"]
        add(f'<div id="item-{k}" class="panel" data-evidence="{k}"><div class="kicker">{KINDS[e["kind"]]} · '
            f'{h(panel_title(e))}</div><h4>{h(e["purpose"])}</h4>' + ref(e["at"]))
        if e["kind"] == "panel":
            crop = e["crop"]
            if "unresolved" in crop:
                add(f'<p class="missing">尚未准确划界　{h(crop["unresolved"])}</p>')
            else:
                add('<div class="plate"><figure class="cut">')
                add(zoom(f'<img data-panel-image="{k}" src="{images[k]}" '
                         f'alt="{h(panel_title(e))} · {h(e["readout"])}">'))
                add(f'<figcaption>原图局部 · {h(panel_title(e))}　{go(e["figure"], "对照整图")}</figcaption></figure>')
                for code in crop.get("shared", []):
                    asset = e["figure"] + "__" + code
                    txt = index["figures"][e["figure"]]["shared"][code]["label"]
                    add('<figure class="cut shared">')
                    add(zoom(f'<img data-shared="{asset}" src="{images[asset]}" alt="{h(txt)}">'))
                    add(f'<figcaption>共用图例　{h(txt)}</figcaption></figure>')
                add('</div>')
        add(dl([("比较与材料", e["comparison"]), ("独立单位", e["unit"]),
                ("怎样读", e["readout"]), ("直接结果", e["finding"]),
                ("作者解释", e["interpretation"]), ("证据边界", e["limit"])]))
        add(dl([(DOMAINS[name], note) for name, note in e["domains"].items()]))
        add(dl([("层级衔接", e.get("interface")), ("接下来的问题", e["next"])]))
        for lnk in e["links"]:
            add(f'<div class="proof">{go(lnk["question"])} · {RELATIONS[lnk["relation"]]}　{h(lnk["why"])}</div>')
        if e["methods"]:
            names = [go(mid, index["methods"][mid]["name"]) for mid in e["methods"]]
            add('<div class="ref">方法与设定　' + " · ".join(names) + '</div>')
        else:
            add(f'<div class="ref">{h(e["no_method"])}</div>')
        add("</div>")

    section("abstract", "从摘要核对目标与主张")
    passages_for("abstract")
    if "abstract" in doc["absent"]:
        add(f'<p>{h(doc["absent"]["abstract"])}</p>')
    add('</section>')
    section("evidence", "每一项证据改变了什么判断")
    for fig in doc["figures"]:
        k = fig["id"]
        group = [e for e in items.values() if e.get("figure") == k]
        group_ids = {e["id"] for e in group}
        add(f'<article id="item-{k}" data-figure="{k}"><h3>{h(fig["label"])}</h3>'
            '<div class="two"><figure class="visual">')
        if k in images:
            add(zoom(f'<img src="{images[k]}" alt="{h(fig["alt"])}">'))
        else:
            add(f'<p class="missing">缺图说明　{h(fig["missing"])}</p>')
        add(f'<figcaption>{h(fig["alt"])}</figcaption>' + ref(fig["at"]))
        add('<div class="jump">逐图跳转　' + '　'.join(go(e["id"], e["label"]) for e in group) + '</div>')
        add('</figure><div class="commentary">')
        for p in doc["passages"]:
            if p["section"] == "results" and group_ids.intersection(p["evidence"]):
                passage(p)
        for e in group:
            evidence(e)
        add(f'<h4>合看这张图</h4><p>{h(fig["synthesis"])}</p></div></div></article>')
    passages_for("results", "body")
    for e in items.values():
        if e["kind"] != "panel":
            evidence(e)
    add('</section>')
    if doc["bridges"]:
        section("bridges", "从一项证据走到另一项")
        for b in doc["bridges"]:
            add(f'<article><h3>{go(b["from"])} → {go(b["to"])}</h3>')
            add(dl([("样本与独立性", b["overlap"]), ("承接的判断", b["link"]), ("不能跨越之处", b["limit"])]))
            add('</article>')
        add("</section>")
    if doc["methods"]:
        section("methods", "方法如何影响答案")
        for m in doc["methods"]:
            k = m["id"]
            used = [e["id"] for e in items.values() if k in e["methods"]]
            add(f'<article id="item-{k}" data-method="{k}"><h3>{k} · {h(m["name"])}</h3>' + ref(m["at"]))
            add(dl([("目的", m["purpose"]), ("输入", m["input"]), ("原理与假设", m["principle"]),
                    ("分析单位", m["unit"]), ("输出", m["output"]), ("复核与局限", m["audit"])]))
            add(f'<div class="ref">解释了　{links(used)}</div>')
            for idx, p in enumerate(m["parameters"], 1):
                add(f'<div class="param" data-parameter="{k}-{idx}"><h4>{h(p["name"])}</h4>')
                add(dl([("原文设定", p["statement"]), ("方法与附录", p["methods"]),
                        ("图注与表注", p["legend"]), ("解释与影响", p["impact"])]))
                add('</div>')
            if not m["parameters"]:
                add(f'<p>{h(m["no_parameters"])}</p>')
            add("</article>")
        add("</section>")
    section("discussion", "作者如何解释这些发现")
    passages_for("discussion", "conclusion")
    if "discussion" in doc["absent"] and "conclusion" in doc["absent"]:
        add(dl([(SECTIONS[k], doc["absent"][k]) for k in ("discussion", "conclusion")]))
    add("</section>")
    section("review", "回到最初的科学问题")
    add('<div class="decision">')
    for q in questions:
        if q["role"] == "main":
            add(f'<h3>{go(q["id"], q["ask"])}</h3><p>{h(q["verdict"])}</p><p>{h(q["limit"])}</p>'
                f'<p class="ref">最有判别力的证据　{links(q["key"])}</p>')
    add(dl([(name, doc["review"][key]) for key, name in REVIEW.items()]))
    add('</div></section></main><footer>')
    add(f'<div class="mast"><span>独立复读　{h(audit["reread"])}</span><a href="#top">回到主问 ↑</a></div>')
    add('</footer></body></html>')
    return "\n".join(out) + "\n"


def md(s):
    safe = h(str(s), quote=False).replace("\n", " ").replace("\r", " ")
    for symbol in ("\\", "|", "[", "]", "*", "`", "_"):
        safe = safe.replace(symbol, "\\" + symbol)
    return safe


def markdown_table(headers, rows):
    rows = list(rows)
    if not rows:
        return ""
    block = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    block.extend("| " + " | ".join(md(s) for s in row) + " |" for row in rows)
    return "\n".join(block) + "\n"


def render_ledger(doc, audit):
    table = markdown_table
    out = ["# " + md(doc["title"]) + " · 证据与工作量清单", "",
           MODES[doc["mode"]] + " · " + md(doc["citation"]), "", "## 作者的问题与回答", ""]
    for q in doc["questions"]:
        out += [f'### {q["id"]} · {md(q["ask"])}', "",
                f'{ROLES[q["role"]]} · {ORIGINS[q["origin"]]} · 关键证据 {", ".join(q["key"])}', "",
                "原文定位　" + "、".join(md(a["at"]) for a in q["anchors"]), "",
                "设计能回答　" + md(q["answerable"]), "", "作者判断　" + md(q["author"]), "",
                "证据支持　" + md(q["verdict"]), "", "适用边界　" + md(q["limit"]), ""]
    out += ["## 材料与工作量", "",
            table(["来源", "材料", "可用性", "覆盖范围"],
                  ((s["id"], s["label"], STATE[s["state"]], s["scope"]) for s in doc["sources"])),
            table(["计数项", "数量"], count_items(doc).items()),
            "按编号和独立分析计数。同一方法的重复应用、同一分图的多个领域解释均不重复计为新项目。", ""]
    if doc["figures"]:
        out += [table(["图", "位置", "分图顺序", "整图判断"],
                      ((f["label"], f["at"], "、".join(e["label"] for e in doc["evidence"]
                                                     if e.get("figure") == f["id"]), f["synthesis"])
                       for f in doc["figures"]))]
    out += ["## 按证据回查问题", "",
            table(["编号", "定位", "类型", "问题与作用", "分析单位", "结果与限制", "方法"],
                  ((e["id"], e["at"], KINDS[e["kind"]],
                    "。".join(a["question"] + " " + RELATIONS[a["relation"]] + " · " + a["why"]
                             for a in e["links"]), e["unit"], e["finding"] + " " + e["limit"],
                    "、".join(e["methods"]) or e.get("no_method", "")) for e in doc["evidence"])),
            table(["编号", "专业", "本文中的解释"],
                  ((e["id"], DOMAINS[d], note) for e in doc["evidence"] for d, note in e["domains"].items()))]
    if doc["figures"]:
        rows = []
        for e in doc["evidence"]:
            if e["kind"] != "panel":
                continue
            c = e["crop"]
            note = audit["crops"].get(e["id"], {}).get("note", c.get("unresolved", ""))
            rows.append((e["id"], panel_title(e), e["at"], c.get("box", "未裁切"),
                         "、".join(c.get("shared", [])), note))
        out += ["## 逐子图对位", "", "整图像素坐标从左上起，右、下界不含在内。", "",
                table(["编号", "所属整图与标签", "定位", "裁框", "共用图例", "目视复核或缺图说明"], rows)]
    if doc["bridges"]:
        out += ["## 材料与推断的衔接", "",
                table(["起点", "终点", "重叠与独立性", "能接上什么", "不能推及什么"],
                      ((b["from"], b["to"], b["overlap"], b["link"], b["limit"]) for b in doc["bridges"]))]
    if doc["methods"]:
        out += ["## 方法、数据与参数", ""]
        for m in doc["methods"]:
            where = "、".join(e["id"] for e in doc["evidence"] if m["id"] in e["methods"])
            out += [f'### {m["id"]} · {md(m["name"])}', "",
                    f'原文 {md(m["at"])} · 对应 {where}', "",
                    table(["用途", "输入", "原理", "独立单位", "输出", "核对"],
                          [[m[k] for k in ("purpose", "input", "principle", "unit", "output", "audit")]]),
                    table(["参数", "原文设定", "方法与附录", "图注与表注", "解释与影响"],
                          ([p[k] for k in ("name", "statement", "methods", "legend", "impact")]
                           for p in m["parameters"])) or md(m.get("no_parameters", ""))]
    out += ["## 原文与复读记录", "",
            table(["单元", "章节", "原文定位", "证据"],
                  ((p["id"], SECTIONS[p["section"]], p["at"], "、".join(p["evidence"]))
                   for p in doc["passages"]))]
    out.extend(f'- {SECTIONS[key]}　{md(why)}' for key, why in doc["absent"].items())
    out += ["", "复读说明　" + md(audit["reread"]), "", "未决之处　" + md(doc["review"]["unresolved"])]
    return "\n".join(out).strip() + "\n"
