"""Deterministic reader and evidence ledger. All author-controlled content is plain text."""
from __future__ import annotations

from html import escape as h
from pathlib import Path

from navigation import Atlas, dimensions, policy, runtime

from validation import (
    ANCHORS, DOMAINS, KINDS, MECHANISM_STATUS, MODES, ORIGINS, RELATIONS, ROLES, SECTIONS, is_abstract, narrative,
)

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


def overview(doc):
    """Share the eleven perspectives between the offline report and the ledger."""
    r, reader = doc["review"], doc["reader"]
    context = reader["discipline"]
    if reader.get("project"):
        context += " · " + reader["project"]
    return [
        ("科学问题", [(q["ask"], q["key"]) for q in doc["questions"] if q["role"] == "main"]),
        ("研究背景", [(r["background"], [])]),
        ("研究思路", [(r["reasoning"], [])]),
        ("研究方法", [(r["design"], [])]),
        ("主要结论", [(r["conclusions"], [])]),
        ("创新性", [(r["innovation"], [])]),
        ("文章缺点", [(r["weaknesses"], [])]),
        ("学科联系", [(context, []), (r["connections"], [])]),
        ("研究启发", [(r["inspiration"], [])]),
        ("我的独立观点", [(r["perspective"], r["perspective_evidence"])]),
        ("抛出问题", [(d["question"] + "\n" + d["distinguish"], d["evidence"]) for d in r["discussion"]]),
    ]


def panel_rows(e, methods):
    names = "、".join(methods[k]["name"] for k in e["methods"]) or e["no_method"]
    return [
        ("为什么做", e["purpose"]),
        ("上一步的疑问", e["previous"]),
        ("方法与原理", names + "　" + e["principle"]),
        ("分组与对照", " ".join([e["comparison"], e["unit"], e["controls"]])),
        ("指标与读图", e["readout"]),
        ("实际结果", e["finding"]),
        ("能得出什么结论", e["interpretation"]),
        ("证据充分吗", e["sufficiency"] + " " + e["limit"]),
        ("为何走到下一步", e["next"]),
    ]


def count_items(doc):
    figures, items = doc["figures"], doc["evidence"]
    counts = {}
    abstracts = {f["id"] for f in figures if is_abstract(f)}
    if abstracts:
        counts["图形摘要"] = len(abstracts)
        counts["图形摘要分图"] = sum(e.get("figure") in abstracts for e in items)
    for sup, prefix in ((False, "主"), (True, "补充")):
        figs = {f["id"] for f in figures if f["supplement"] == sup} - abstracts
        counts[prefix + "图"] = len(figs)
        counts[prefix + "图分图"] = sum(e.get("figure") in figs for e in items)
        counts[prefix + "表"] = sum(e["kind"] == "table" and e["supplement"] == sup for e in items)
    counts["独立方法"] = len(doc["methods"])
    counts["参数条目"] = sum(len(m["parameters"]) for m in doc["methods"])
    counts["无图表证据项"] = sum(e["kind"] not in ("panel", "table") for e in items)
    counts["原文单元"] = len(doc["passages"])
    return counts


def panel_layout(e):
    """Only change presentation. Crop coordinates and review signatures stay untouched."""
    box = e["crop"].get("box")
    if e.get("layout") == "wide" or (box and box[2] - box[0] >= 2 * (box[3] - box[1])):
        return "wide"
    return "split"


def sidebar(nav, ordered, selections):
    """Use actual first mentions. Supplement panels may occur between main panels."""
    out = ['<aside id="index"><nav class="rail" aria-label="阅读目录"><div class="extra">']
    out.extend(f'<a href="#{key}">{label}</a>' for key, label in nav)
    out.append('</div>')
    panels = [e for e in ordered if e["kind"] == "panel"]
    if panels:
        out.append('<div class="ngroup"><strong>子图索引 · 按行文</strong><div class="ngrid">')
        out.extend(go(e["id"], e["figure"] + e["label"]) for e in panels)
        out.append('</div></div>')
    if selections:
        out.append('<div class="ngroup"><strong>候选筛选追溯</strong><div class="ngrid">')
        out.extend(f'<a href="#selection-{k}">{k}</a>' for k in selections)
        out.append('</div></div>')
    out.append('<div class="extra"><a href="#top">回到主问 ↑</a></div></nav></aside>')
    return "".join(out)


def selection_html(entry):
    source = entry["source"]
    out = [f'<div class="trace" id="selection-{source}"><h4>候选筛选追溯 · {go(source)}</h4>',
           f'<p><strong>选择依据</strong>　{h(entry["rationale"])}</p><div class="compare">']
    for c in entry["candidates"]:
        followup = links(c["followup"]) or "未列后续证据"
        out.append(f'<div><h5>{h(c["name"])}</h5><p>{h(c["observation"])}</p>'
                   f'<p>{h(c["decision"])}</p><div class="ref">后续证据　{followup}</div></div>')
    out.append(f'</div><p class="boundary"><strong>选择的局限</strong>　{h(entry["limit"])}</p></div>')
    return "".join(out)


def mechanism_html(n, entry):
    status = entry["status"]
    return (f'<article class="claim" id="claim-{n}" data-status="{status}">'
            f'<div><h3>{n:02}　{h(entry["claim"])}</h3>'
            f'<p class="ref">适用范围　{h(entry["model"])}</p>'
            f'<p class="ref">回看证据　{links(entry["evidence"])}</p></div>'
            f'<div><strong>{MECHANISM_STATUS[status]}</strong><p>{h(entry["limit"])}</p></div></article>')


def render_html(doc, audit, index, images):
    css = Path(__file__).with_name("reader.css").read_text(encoding="utf-8")
    questions = sorted(doc["questions"], key=lambda q: list(ROLES).index(q["role"]))
    first = questions[0]
    items = index["evidence"]
    deep = doc["schema_version"] == 4
    steps = narrative(doc)
    ordered = [items[k] for _, keys in steps for k in keys]
    panels = [e["id"] for e in ordered if e["kind"] == "panel"]
    positions = {key: i for i, key in enumerate(panels, 1)}
    selections = {s["source"]: s for s in doc["review"].get("selections", [])}
    mechanisms = doc["review"].get("mechanisms", [])
    related = {}
    for i, claim in enumerate(mechanisms, 1):
        for k in claim["evidence"]:
            related.setdefault(k, []).append(f'<a href="#claim-{i}">机制判断 {i:02}</a>')
    nav = [("questions", "问题与依据"), ("sources", "材料范围"), ("abstract", "摘要对照"),
           ("evidence", "按行文精读")]
    if deep:
        nav.insert(0, ("overview", "全文精读"))
    if mechanisms:
        nav.append(("mechanisms", "机制证据审查"))
    if doc["bridges"]:
        nav.append(("bridges", "证据衔接"))
    if doc["methods"]:
        nav.append(("methods", "方法与参数"))
    nav.append(("review", "最终复核"))
    atlas = Atlas(doc, index, ordered, nav) if panels else None
    if atlas:
        tools, rail, dialogs = atlas.controls(deep)
        css += "\n" + Path(__file__).with_name("navigation.css").read_text(encoding="utf-8")
        script = runtime()
    else:
        tools = ('<div class="toolbar"><div class="bar"><a class="brand" href="#top">'
                 '<span>SLR</span><b>PAPERREAING PRO</b></a><a class="mobile" href="#index">索引</a></div></div>')
        rail = sidebar(nav, ordered, selections)
        script = ""
    out = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
           '<meta name="viewport" content="width=device-width,initial-scale=1">',
           f'<meta http-equiv="Content-Security-Policy" content="{policy(script)}">',
           f'<title>{h(doc["title"])} · SLR-PAPERREAING-PRO</title><style>{css}</style></head><body id="top">',
           tools, '<div class="shell">', rail,
           '<main><header><div class="mast"><span>SLR-PAPERREAING-PRO</span>',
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
    if not deep:
        add('<p class="meta">第 3 版历史清单，未核对新版的十一项解读、分图九问与段内引用顺序。</p>')
    add('<div class="shortcuts"><a href="#evidence">按行文读图与证据 ↓</a>')
    if panels:
        add('<a class="openjump browse-link" href="#index">按图号查找</a>')
        add(go(panels[0], "从第一张子图开始"))
    if selections:
        add(f'<a href="#selection-{next(iter(selections))}">追溯候选选择</a>')
    if mechanisms:
        add('<a href="#mechanisms">审查机制证据</a>')
    add('</div></header>')

    def section(key, title):
        number = 1 + [k for k, _ in nav].index(key)
        add(f'<section id="{key}"><h2><span class="num">{number:02}</span>{title}</h2>')

    if deep:
        section("overview", "全文深度精读")
        for n, (title, parts) in enumerate(overview(doc), 1):
            add(f'<article class="angle" data-angle="{n}"><h3><span>{n:02}</span>{title}</h3><div>')
            if n == 10:
                add('<div class="kicker">精读者评议</div>')
            for body, keys in parts:
                add(f'<p>{h(body)}</p>')
                if keys:
                    add(f'<div class="ref">回看证据　{links(keys)}</div>')
            add('</div></article>')
        add('</section>')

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
        for e in ordered:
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

    def passage(p):
        k = p["id"]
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

    def zoom(tag):
        return ('<details class="zoom"><summary title="点击按原始像素查看，再次点击还原">'
                + tag + '<span>点击图片放大或还原</span></summary></details>')

    def whole_figure(fig, group):
        k = fig["id"]
        add(f'<article class="whole" id="item-{k}" data-figure="{k}"><h3>{h(fig["label"])}</h3>')
        add(atlas.route(k))
        add('<figure class="visual">')
        if k in images:
            add(f'<div class="image-wrap" data-whole-map="{k}">')
            add(zoom(f'<img src="{images[k]}" {dimensions([0,0,*fig["size"]])} alt="{h(fig["alt"])}">'))
            add(atlas.hotspots(k))
            add('</div>')
        else:
            add(f'<p class="missing">缺图说明　{h(fig["missing"])}</p>')
        add(f'<figcaption>{h(fig["alt"])}</figcaption>' + ref(fig["at"]))
        add('<div class="jump">按行文跳转　' + '　'.join(go(e["id"], e["label"]) for e in group) + '</div>')
        add('</figure></article>')

    def plate(e):
        crop, k = e["crop"], e["id"]
        add('<div class="plate">')
        if "unresolved" in crop:
            add(f'<p class="missing">尚未准确划界　{h(crop["unresolved"])}</p>')
        else:
            add('<figure class="cut">')
            add(zoom(f'<img data-panel-image="{k}" src="{images[k]}" '
                     f'{dimensions(crop["box"])} alt="{h(panel_title(e))} · {h(e["readout"])}">'))
            add(f'<figcaption>原图局部 · {h(panel_title(e))}</figcaption></figure>')
            for code in crop.get("shared", []):
                asset = e["figure"] + "__" + code
                txt = index["figures"][e["figure"]]["shared"][code]["label"]
                add('<figure class="cut shared">')
                rect = index["figures"][e["figure"]]["shared"][code]["box"]
                add(zoom(f'<img data-shared="{asset}" src="{images[asset]}" {dimensions(rect)} alt="{h(txt)}">'))
                add(f'<figcaption>共用图例　{h(txt)}</figcaption></figure>')
        add(f'<div class="ref">{go(e["figure"], "对照整图")}　<a class="openjump" href="#index">切换图表</a></div></div>')

    def evidence(e):
        k = e["id"]
        is_panel = e["kind"] == "panel"
        layout = panel_layout(e) if is_panel else "text"
        add(f'<article id="item-{k}" class="panel" data-evidence="{k}" data-layout="{layout}">')
        if is_panel:
            category = "补图" if index["figures"][e["figure"]]["supplement"] else "主图"
            add(f'<div class="panel-head"><h3>{category} · {h(panel_title(e))}</h3>'
                f'{atlas.jumpbar(k)}<span>{positions[k]:02} / {len(panels):02}</span></div>' )
            if deep:
                add(f'<p class="panel-question">{h(e["purpose"])}</p>')
            add(ref(e["at"]))
            add('<div class="two">')
            plate(e)
            add('<div class="commentary">')
        else:
            add(f'<div class="kicker">{KINDS[e["kind"]]} · {h(e["label"])}</div>' + ref(e["at"]))
        if deep and is_panel:
            add(f'<input type="checkbox" class="local" id="expand-{k}" aria-label="{k} 本图详解">'
                f'<label class="more" for="expand-{k}"><span>＋ 展开本图详解</span><em>− 收起本图详解</em></label>')
            add('<ol class="steps">')
            for i, (title, value) in enumerate(panel_rows(e, index["methods"]), 1):
                label = {6: "直接观察", 7: "证据支持的判断", 8: "推断边界"}.get(i, title)
                add(f'<li class="q{i}" value="{i}"><strong><span>{i:02}　</span>{label}</strong>'
                    f'<p>{h(value)}</p></li>')
            add('</ol>')
        else:
            add(f'<h4>{h(e["purpose"])}</h4>')
            add(dl([("比较与材料", e["comparison"]), ("独立单位", e["unit"]),
                    ("怎样读", e["readout"]), ("直接结果", e["finding"]),
                    ("作者解释", e["interpretation"]), ("证据边界", e["limit"]),
                    ("接下来的问题", e["next"])]))
        if "conflict" in e:
            add(f'<p class="conflict"><strong>原文核对</strong>　{h(e["conflict"])}</p>')
        add('<div class="context">')
        add(dl([(DOMAINS[name], note) for name, note in e["domains"].items()]))
        if "interface" in e:
            add(dl([("层级衔接", e["interface"])]))
        for lnk in e["links"]:
            add(f'<div class="proof" data-relation="{lnk["relation"]}">{go(lnk["question"])} · '
                f'{RELATIONS[lnk["relation"]]}　{h(lnk["why"])}</div>')
        add('</div>')
        if k in related:
            add('<div class="ref">' + ' · '.join(related[k]) + '</div>')
        if e["methods"]:
            names = [go(mid, index["methods"][mid]["name"]) for mid in e["methods"]]
            add('<div class="ref">方法与设定　' + " · ".join(names) + '</div>')
        elif not (deep and is_panel):
            add(f'<div class="ref">{h(e["no_method"])}</div>')
        if is_panel:
            add('</div></div>')
        if k in selections:
            add(selection_html(selections[k]))
        add("</article>")

    section("abstract", "从摘要核对目标与主张")
    for p in doc["passages"]:
        if p["section"] == "abstract":
            passage(p)
    if "abstract" in doc["absent"]:
        add(f'<p>{h(doc["absent"]["abstract"])}</p>')
    add('</section>')
    section("evidence", "按作者行文逐图精读" if doc["figures"] else "按作者行文逐项精读")
    groups = {key: [] for key in index["figures"]}
    for e in ordered:
        if e["kind"] == "panel":
            groups[e["figure"]].append(e)
    add('<div class="jump">阅读顺序　' + links([e["id"] for e in ordered]) + '</div>')
    for p, first_mentions in steps:
        if p is None:
            add('<h3>补读 · 未在正文段落中定位的材料</h3>')
        else:
            passage(p)
        for key in first_mentions:
            e = items[key]
            if e["kind"] != "panel":
                evidence(e)
                continue
            fig = index["figures"][e["figure"]]
            group = groups[fig["id"]]
            if key == group[0]["id"]:
                whole_figure(fig, group)
            evidence(e)
            if key == group[-1]["id"]:
                add(f'<p class="synthesis"><strong>合看{go(fig["id"], fig["label"])}</strong>　'
                    f'{h(fig["synthesis"])}</p>')
    add('</section>')
    if mechanisms:
        section("mechanisms", "逐环审查机制证据")
        for n, entry in enumerate(mechanisms, 1):
            add(mechanism_html(n, entry))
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
            used = [e["id"] for e in ordered if k in e["methods"]]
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
    section("review", "回到最初的科学问题")
    add('<div class="decision">')
    for q in questions:
        if q["role"] == "main":
            add(f'<h3>{go(q["id"], q["ask"])}</h3><p>{h(q["verdict"])}</p><p>{h(q["limit"])}</p>'
                f'<p class="ref">最有判别力的证据　{links(q["key"])}</p>')
    add(dl([(name, doc["review"][key]) for key, name in REVIEW.items() if not deep or key != "innovation"]))
    add('</div></section><footer>')
    add(f'<div class="mast"><span>独立复读　{h(audit["reread"])}</span><a href="#top">回到主问 ↑</a></div>')
    add('</footer></main></div>')
    if atlas:
        add(atlas.encode())
        add(dialogs)
        add(f'<script>{script}</script>')
    add('</body></html>')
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
    deep = doc["schema_version"] == 4
    steps = narrative(doc)
    items = {e["id"]: e for e in doc["evidence"]}
    ordered = [items[k] for _, keys in steps for k in keys]
    methods = {m["id"]: m for m in doc["methods"]}
    selections = {s["source"]: s for s in doc["review"].get("selections", [])}
    out = ["# " + md(doc["title"]) + " · 证据与工作量清单", "",
           MODES[doc["mode"]] + " · " + md(doc["citation"]), ""]
    if deep:
        out += ["## 全文深度精读", ""]
        for n, (title, parts) in enumerate(overview(doc), 1):
            out += [f"### {n:02}　{title}" + ("（精读者评议）" if n == 10 else ""), ""]
            for body, keys in parts:
                out += [md(body) + ("　依据 " + "、".join(md(k) for k in keys) if keys else ""), ""]
    else:
        out += ["第 3 版历史清单，未核对新版的十一项解读、分图九问与段内引用顺序。", ""]
    out += ["## 作者的问题与回答", ""]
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
        out += [table(["图", "位置", "分图讲解顺序", "整图判断"],
                      ((f["label"], f["at"], "、".join(e["label"] for e in ordered
                                                     if e.get("figure") == f["id"]), f["synthesis"])
                       for f in doc["figures"]))]
    out += ["## 按作者行文精读", "",
            table(["段落", "本段所引证据", "首次展开"],
                  ((p["id"] if p else "补读", "、".join(p["evidence"]) if p else "未定位到正文",
                    "、".join(keys)) for p, keys in steps))]
    if deep:
        for e in ordered:
            out += [f'### {md(e["id"])} · {md(panel_title(e))}', "", md(e["at"]), ""]
            if e["kind"] == "panel":
                for i, (name, text) in enumerate(panel_rows(e, methods), 1):
                    out.append(f'{i}. **{name}**　{md(text)}')
                out.append("")
            else:
                out += [md(e["purpose"]) + " " + md(e["finding"]) + " " + md(e["interpretation"])
                        + " " + md(e["limit"]) + " " + md(e["next"]), ""]
            if "conflict" in e:
                out += ["**原文核对**　" + md(e["conflict"]), ""]
            if e["id"] in selections:
                record = selections[e["id"]]
                out += ["#### 候选筛选追溯", "", "选择依据　" + md(record["rationale"]), "",
                        table(["候选", "直接观察", "选择及去向", "后续证据"],
                              ((c["name"], c["observation"], c["decision"],
                                "、".join(c["followup"]) or "未列后续证据") for c in record["candidates"])),
                        "选择的局限　" + md(record["limit"]), ""]
    if doc["review"].get("mechanisms"):
        out += ["## 逐环审查机制证据", "",
                table(["主张", "适用范围", "判断", "依据", "理由与限制"],
                      ((m["claim"], m["model"], MECHANISM_STATUS[m["status"]],
                        "、".join(m["evidence"]), m["limit"]) for m in doc["review"]["mechanisms"]))]
    out += ["## 按证据回查问题", "",
            table(["编号", "定位", "类型", "问题与作用", "分析单位", "结果与限制", "方法"],
                  ((e["id"], e["at"], KINDS[e["kind"]],
                    "　".join(a["question"] + " " + RELATIONS[a["relation"]] + " · " + a["why"]
                             for a in e["links"]), e["unit"], e["finding"] + " " + e["limit"],
                    "、".join(e["methods"]) or e.get("no_method", "")) for e in ordered)),
            table(["编号", "专业", "本文中的解释"],
                  ((e["id"], DOMAINS[d], note) for e in ordered for d, note in e["domains"].items()))]
    if doc["figures"]:
        rows = []
        for e in ordered:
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
            where = "、".join(e["id"] for e in ordered if m["id"] in e["methods"])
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
    out += ["", "复读说明　" + md(audit["reread"])]
    for key, name in REVIEW.items():
        if not deep or key != "innovation":
            out += ["", name + "　" + md(doc["review"][key])]
    return "\n".join(out).strip() + "\n"
