"""Validate a question-first reading against a second, source-first inventory."""
from __future__ import annotations

import json
import re

DOMAINS = {"clinical": "临床", "bioinformatics": "生信与计算", "basic": "基础研究", "other": "其他设计"}
RELATIONS = {"supports": "支持", "challenges": "挑战", "limits": "限定", "inconclusive": "尚不能区分", "context": "背景"}
MECHANISM_STATUS = {"supported": "支持", "partial": "部分支持", "unresolved": "尚不能区分", "challenged": "有反证"}
SECTIONS = {"abstract": "摘要", "results": "结果", "discussion": "讨论", "conclusion": "结论", "body": "正文与其他材料"}
ROLES = {"main": "主问题", "sub": "子问题", "exploratory": "探索性问题"}
ORIGINS = {"explicit": "作者明示目标", "reconstructed": "根据原文重建", "tentative": "暂定读法"}
ANCHORS = {"aim": "研究目的", "gap": "知识缺口", "design": "设计依据", "clue": "原文线索", "claim": "作者主张"}
KINDS = {"panel": "分图", "table": "表格", "result": "正文结果", "argument": "论证", "method_only": "只有方法说明"}
MODES = {"full": "全文精读", "partial": "材料有限，解读范围见来源", "demo": "教学示例 · 全部数据与引文均为虚构"}
ID = re.compile(r"[A-Za-z][A-Za-z0-9._-]*")
UNFILLED = re.compile(r"(?:TODO|TBD|FIXME|待填(?:写)?|待定|占位|略|同上|N/?A|NR|[.。…—-]+|<[^>]+>)", re.I)


class Invalid(ValueError):
    """A report or independent inventory needs correction."""


def require(condition, why):
    if not condition:
        raise Invalid(why)


def read_json(path):
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            require(k not in obj, f"{path.name} 重复 JSON 键 {k}")
            obj[k] = v
        return obj

    obj = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    require(isinstance(obj, dict), f"{path.name} 顶层必须是对象")
    return obj


def string(value, field):
    require(isinstance(value, str) and value.strip() and not UNFILLED.fullmatch(value.strip()),
            f"{field} 应写具体内容")
    require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", value), f"{field} 含控制字符")
    return value


def fields(obj, names, where):
    require(isinstance(obj, dict), f"{where} 应为对象")
    for key in names.split():
        string(obj.get(key), f"{where}.{key}")


def array(obj, key, where, *, nonempty=False):
    values = obj.get(key)
    require(isinstance(values, list) and (values or not nonempty), f"{where}.{key} 数组缺失或为空")
    return values


def choice(value, options, field):
    require(isinstance(value, str) and value in options, f"{field} 应选用 {' / '.join(options)}")
    return value


def ids(obj, key, where, options, *, required=False):
    data = array(obj, key, where, nonempty=required)
    for item in data:
        choice(item, options, f"{where}.{key}")
    require(len(data) == len(set(data)), f"{where}.{key} 重复引用")
    return data


def source_at(obj, source_map, where):
    loc = string(obj.get("at"), f"{where}.at")
    ref, _, tail = loc.partition("#")
    require(ref in source_map and tail.strip(), f"{where} 定位应为来源ID#具体位置，收到 {loc}")
    require(source_map[ref]["state"] != "missing", f"{where} 将缺失材料当成证据 {ref}")
    return loc


def row_index(doc):
    names = ("sources", "questions", "figures", "evidence", "methods", "passages")
    index = {}
    used = set()
    for name in names:
        index[name] = {}
        for entry in array(doc, name, "reading", nonempty=name in ("sources", "questions", "evidence")):
            fields(entry, "id", name)
            key = entry["id"]
            require(ID.fullmatch(key) and key not in used, f"{name} 标识无效或重复 {key}")
            used.add(key)
            index[name][key] = entry
    return index


def check_questions(index, mode):
    qs, sources = index["questions"], index["sources"]
    main = [k for k, q in qs.items() if q.get("role") == "main"]
    require(main, "缺少作者的主问题")
    seen = set()
    for k, q in qs.items():
        fields(q, "ask answerable author verdict limit", k)
        role = choice(q.get("role"), ROLES, k + ".role")
        origin = choice(q.get("origin"), ORIGINS, k + ".origin")
        ask = q["ask"].strip()
        require(ask.endswith(("?", "？")), f"{k}.ask 请凝练成问句")
        norm = re.sub(r"\s+|[?？。.!！]", "", ask).casefold()
        require(norm and norm not in seen, f"{k} 主问或子问为空或重复")
        require(norm != re.sub(r"\s+|[?？。.!！]", "", q["verdict"]).casefold(), f"{k} 问题与答案重复")
        seen.add(norm)
        if role == "main":
            fields(q, "known gap distinguish", k)
            require(not q.get("parent"), f"{k} 主问题不需要上级")
            require(len({q[x].strip() for x in ("known", "gap", "distinguish", "ask")}) == 4,
                    f"{k} 已知、缺口、判别依据和问句不可照抄")
        else:
            choice(q.get("parent"), main, k + ".parent")
        for optional in ("known", "gap", "distinguish", "ambiguity"):
            if optional in q:
                fields(q, optional, k)
        if "hypothesis" in q:
            fields(q, "hypothesis", k)
        if origin != "explicit":
            fields(q, "ambiguity", k)
        if origin == "tentative":
            require(mode != "full", f"{k} 暂定目标只能交付范围受限的解读")
        kinds, locs = set(), set()
        for a in array(q, "anchors", k, nonempty=True):
            fields(a, "text", k + ".anchors")
            locs.add(source_at(a, sources, k))
            kinds.add(choice(a.get("kind"), ANCHORS, k + ".anchors.kind"))
            choice(a.get("format"), ("quote", "paraphrase"), k + ".anchors.format")
        if origin == "explicit":
            require("aim" in kinds, f"{k} 声称作者明示却未给出目标出处")
        if origin == "reconstructed":
            require(len(locs) >= 2 and kinds.intersection(("gap", "design", "aim")),
                    f"{k} 重建意图需两个不同位置且含缺口、目的或设计线索")
        if role == "main":
            require(kinds != {"claim"}, f"{k} 不能仅据结论倒推主问题")
        ids(q, "key", k, index["evidence"], required=True)


def check_methods(index):
    for k, m in index["methods"].items():
        fields(m, "name purpose input principle unit output audit", k)
        source_at(m, index["sources"], k)
        params = array(m, "parameters", k)
        if not params:
            fields(m, "no_parameters", k)
        names = set()
        for p in params:
            fields(p, "name statement methods legend impact", k + ".parameters")
            require(p["name"] not in names, f"{k} 参数名重复")
            names.add(p["name"])


def check_evidence(index, version):
    used_methods, used_domains = set(), set()
    active = {key: set() for key in index["questions"]}
    panels = {k: [] for k in index["figures"]}
    for k, e in index["evidence"].items():
        fields(e, "label purpose comparison unit readout finding interpretation limit next", k)
        source_at(e, index["sources"], k)
        kind = choice(e.get("kind"), KINDS, k + ".kind")
        if "layout" in e:
            require(version == 4, f"{k}.layout 第 3 版不支持分图布局")
            require(kind == "panel", f"{k}.layout 仅适用于分图")
            choice(e["layout"], ("auto", "wide"), k + ".layout")
        if kind == "panel":
            f = choice(e.get("figure"), index["figures"], k + ".figure")
            label = e["label"].strip()
            # Allow a single nested label such as A-1, but still reject A-D or A-1/A-2.
            nested = re.fullmatch(r"[a-zA-Z]+-\d+(?:\.\d+)*", label)
            require(nested or not re.search(r"[A-Za-z0-9]\s*(?:[-–—/&,，、~]|and\b|和|至|与)\s*[A-Za-z0-9]", label, re.I),
                    f"{k} 每个分图需单列，不要合并标签")
            require(label not in panels[f], f"{k} 分图标签重复")
            panels[f].append(label)
        else:
            require("figure" not in e, f"{k} 只有分图可以隶属于整图")
        if kind == "table":
            require(type(e.get("supplement")) is bool, f"{k} 应标识是否为补表")
        domains = e.get("domains")
        require(isinstance(domains, dict) and domains, f"{k} 缺少专业解释")
        for name, note in domains.items():
            choice(name, DOMAINS, k + ".domains")
            string(note, k + "." + name)
        if "interface" in e or len(domains) > 1:
            fields(e, "interface", k)
        if len(domains) > 1:
            require(len(set(v.strip() for v in domains.values())) == len(domains), f"{k} 各专业解释不能完全重复")
        used_domains.update(domains)
        methods = ids(e, "methods", k, index["methods"])
        if not methods:
            fields(e, "no_method", k)
        used_methods.update(methods)
        assigned = set()
        for link in array(e, "links", k, nonempty=True):
            fields(link, "why question relation", k + ".links")
            qid = choice(link["question"], active, k + ".links.question")
            relation = choice(link["relation"], RELATIONS, k + ".links.relation")
            require(qid not in assigned, f"{k} 对 {qid} 的解释应合并")
            assigned.add(qid)
            if kind == "method_only":
                require(relation not in ("supports", "challenges"), f"{k} 仅有方法说明不能充当实证结果")
            if relation != "context":
                active[qid].add(k)
    for qid, q in index["questions"].items():
        for key in q["key"]:
            require(key in active[qid], f"{qid} 指向的关键证据 {key} 未回应该问题或仅提供背景")
    missing = sorted(set(index["methods"]) - used_methods)
    require(not missing, f"存在无去向的方法 {missing}，无结果请登记 method_only")
    require(all(panels.values()), "整图缺少分图读解，单幅图也需一条说明")
    return panels, used_domains


def check_bridges(doc, index, domains):
    items = index["evidence"]
    joined = []
    graph = {name: {name} for name in domains}
    pairs = set()
    for item in items.values():
        joined.append(set(item["domains"]))
    for b in array(doc, "bridges", "reading"):
        fields(b, "from to overlap link limit", "bridges")
        start = choice(b["from"], items, "bridge.from")
        end = choice(b["to"], items, "bridge.to")
        require(start != end and (start, end) not in pairs, "跨项核对包含自环或重复")
        pairs.add((start, end))
        joined.append(set(items[start]["domains"]) | set(items[end]["domains"]))
    for group in joined:
        for name in group:
            graph[name].update(group)
    reached = {next(iter(domains))}
    for _ in domains:
        reached.update(set.union(*(graph[x] for x in reached)))
    require(reached == domains, "存在未核对衔接的专业，需解释跨项关系、独立性或断点")


def check_passages(doc, index):
    sections = {k: [] for k in SECTIONS}
    for k, p in index["passages"].items():
        fields(p, "comment", k)
        source_at(p, index["sources"], k)
        sec = choice(p.get("section"), SECTIONS, k + ".section")
        sections[sec].append(k)
        if "summary" in p:
            fields(p, "summary restriction", k)
            require(doc["mode"] != "full" and "zh" not in p and "original" not in p,
                    f"{k} 受限摘要不能冒充完整对照")
        else:
            fields(p, "original zh", k)
        ids(p, "evidence", k, index["evidence"], required=sec == "results")
    absent = doc.get("absent")
    require(isinstance(absent, dict), "缺少 absent 说明对象")
    missing = {name for name, values in sections.items() if not values and name != "body"}
    require(set(absent) == missing, f"缺少或多列章节说明，应为 {sorted(missing)}")
    for key, why in absent.items():
        string(why, "absent." + key)
    require(doc["mode"] == "partial" or index["passages"], "未核对任何原文段落")
    return sections


def narrative(doc):
    """Keep first mentions in prose order. Abstract previews do not move the panels."""
    seen, steps = set(), []
    for p in doc["passages"]:
        if p["section"] == "abstract":
            continue
        first = [key for key in p["evidence"] if key not in seen]
        steps.append((p, first))
        seen.update(first)
    unlinked = [e["id"] for e in doc["evidence"] if e["id"] not in seen]
    if unlinked:
        steps.append((None, unlinked))
    return steps


def check_close_reading(doc, index):
    reader, review = doc.get("reader"), doc["review"]
    fields(reader, "discipline", "reader")
    if "project" in reader:
        fields(reader, "project", "reader")
    fields(review, "background reasoning design conclusions weaknesses connections inspiration perspective", "review")
    ids(review, "perspective_evidence", "review", index["evidence"], required=True)
    for i, entry in enumerate(array(review, "discussion", "review", nonempty=True), 1):
        where = f"review.discussion[{i}]"
        fields(entry, "question distinguish", where)
        require(entry["question"].strip().endswith(("?", "？")), f"{where}.question 请写成问句")
        ids(entry, "evidence", where, index["evidence"], required=True)
    for k, e in index["evidence"].items():
        if e["kind"] == "panel":
            fields(e, "previous principle controls sufficiency", k)


def compare(audit, key, expected):
    actual = audit.get(key)
    if actual != expected:
        if isinstance(expected, dict) and isinstance(actual, dict):
            changed = sorted(k for k in set(actual) | set(expected) if actual.get(k) != expected.get(k)
                             or k not in expected or k not in actual)
            raise Invalid(f"独立复核 {key} 不一致：{', '.join(changed)}，回查原文")
        raise Invalid(f"独立复核 {key} 不一致，请逐项回查原文")


def check_analysis(doc, index, audit):
    """Cross-check candidate paths, mechanism verdicts and conflicts when present."""
    review, evidence = doc["review"], index["evidence"]
    conflicts = sorted(k for k, e in evidence.items() if "conflict" in e)
    if doc["schema_version"] == 3:
        require(not conflicts and not {"selections", "mechanisms"}.intersection(review)
                and not {"selections", "mechanisms", "conflicts"}.intersection(audit),
                "第 3 版不支持候选筛选、机制审查或图文冲突记录，请按第 4 版复核")
        return

    for key in conflicts:
        fields(evidence[key], "conflict", key)

    selections = {}
    if "selections" in review:
        for i, entry in enumerate(array(review, "selections", "review", nonempty=True), 1):
            where = f"review.selections[{i}]"
            fields(entry, "source rationale limit", where)
            source = choice(entry["source"], evidence, where + ".source")
            require(source not in selections, f"{where}.source 重复筛选来源 {source}")
            candidates, seen = {}, set()
            for j, candidate in enumerate(array(entry, "candidates", where, nonempty=True), 1):
                at = f"{where}.candidates[{j}]"
                fields(candidate, "name observation decision", at)
                name = candidate["name"].strip()
                normalized = re.sub(r"\s+", "", name)
                require(normalized not in seen, f"{at}.name 重复候选 {name}")
                seen.add(normalized)
                followup = ids(candidate, "followup", at, evidence)
                require(source not in followup, f"{at}.followup 不能用筛选来源 {source} 自证")
                candidates[name] = followup
            selections[source] = candidates

    mechanisms, claims = [], set()
    if "mechanisms" in review:
        for i, entry in enumerate(array(review, "mechanisms", "review", nonempty=True), 1):
            where = f"review.mechanisms[{i}]"
            fields(entry, "claim model status limit", where)
            claim = entry["claim"].strip()
            require(claim not in claims, f"{where}.claim 重复机制主张 {claim}")
            claims.add(claim)
            status = choice(entry["status"], MECHANISM_STATUS, where + ".status")
            keys = ids(entry, "evidence", where, evidence, required=True)
            require(status == "unresolved" or any(evidence[k]["kind"] != "method_only" for k in keys),
                    f"{where}.evidence 只有方法说明时，机制判断只能标为 unresolved")
            mechanisms.append([claim, status, keys])

    for key, expected in (("selections", selections), ("mechanisms", mechanisms), ("conflicts", conflicts)):
        if expected or key in audit:
            compare(audit, key, expected)


def audit_inventory(doc, index, audit, panels, sections):
    fields(audit, "paper_id reread", "audit")
    compare(audit, "schema_version", doc["schema_version"])
    compare(audit, "paper_id", doc["paper_id"])
    compare(audit, "sources", {k: v["state"] for k, v in index["sources"].items()})
    compare(audit, "questions", {k: sorted({a["at"] for a in q["anchors"]})
                                 for k, q in index["questions"].items() if q["role"] == "main"})
    compare(audit, "figures", panels)
    compare(audit, "supplement", sorted([f["id"] for f in doc["figures"] if f["supplement"]] +
                                         [e["id"] for e in doc["evidence"] if e.get("kind") == "table"
                                          and e["supplement"]]))
    compare(audit, "evidence", {k: [e["kind"], e["at"], *sorted(e["domains"])]
                                for k, e in index["evidence"].items()})
    compare(audit, "methods", {k: [p["name"] for p in m["parameters"]]
                               for k, m in index["methods"].items()})
    compare(audit, "passages", sections)
    compare(audit, "bridges", sorted([b["from"], b["to"]] for b in doc["bridges"]))
    if doc["schema_version"] == 4:
        # Retain repeated citations too. A changed role later in the paper matters.
        compare(audit, "narrative", [[p["id"], p["evidence"]] if p else [None, first]
                                     for p, first in narrative(doc)])


def validate_navigation(doc, index, review):
    """Check optional source-backed links and supplementary annotation rectangles."""
    figures = index["figures"]
    related, regions = {}, {}
    for key, f in figures.items():
        if "related_main" in f:
            ids = f["related_main"]
            require(f["supplement"] and isinstance(ids, list) and bool(ids),
                    f"{key}.related_main 仅用于补图，需列出所对应的主图 ID")
            require(all(isinstance(k, str) and k in figures and not figures[k]["supplement"]
                        and not is_abstract(figures[k]) for k in ids)
                    and len(ids) == len(set(ids)), f"{key} 的关联主图无效或重复")
            related[key] = ids
        if "graphical_abstract" in f:
            require(type(f["graphical_abstract"]) is bool and
                    not (f["graphical_abstract"] and f["supplement"]),
                    f"{key}.graphical_abstract 需要布尔值且不能把补图标为图形摘要")
        if "navigation_regions" in f:
            zones = f["navigation_regions"]
            require(isinstance(zones, list) and bool(zones) and "image" in f,
                    f"{key}.navigation_regions 需要带原图的非空数组")
            for z in zones:
                require(isinstance(z, dict) and set(z) == {"panel","shared","box"},
                        f"{key} 附属区域字段需要 panel、shared 和 box")
                p, code, box = z["panel"],z["shared"],z["box"]
                e = index["evidence"].get(p) if isinstance(p,str) else None
                shared = f.get("shared",{})
                require(e and e.get("figure")==key and isinstance(code,str) and
                        isinstance(shared,dict) and isinstance(shared.get(code),dict) and
                        isinstance(e.get("crop"),dict) and "box" in e["crop"] and
                        isinstance(e["crop"].get("shared"),list) and code in e["crop"]["shared"],
                        f"{key} 附属区域必须属于已登记的切片和图例")
                outer = shared[code].get("box")
                require(all(isinstance(b,list) and len(b)==4 and all(type(x) is int for x in b)
                            for b in [box,outer]), f"{key} 附属区域需要四个整数坐标")
                require(outer[0]<=box[0]<box[2]<=outer[2] and
                        outer[1]<=box[1]<box[3]<=outer[3], f"{key} 附属区域超出了图例范围")
            others=[]
            for item in index["evidence"].values():
                crop = item.get("crop")
                if item.get("figure") == key and isinstance(crop, dict) and "box" in crop:
                    b = crop["box"]
                    if isinstance(b,list) and len(b)==4 and all(type(x) is int for x in b):
                        others.append(b)
            for z in zones:
                x,y,u,v=z["box"]
                require(not any(x<r and l<u and y<b and t<v for l,t,r,b in others),
                        f"{key} 额外点击区域不得与其他图块重叠")
                others.append(z["box"])
            regions[key] = zones
    for name,value in (("figure_links", related), ("navigation_regions",regions)):
        if value or name in review:
            require(review.get(name)==value, f"独立复核 {name} 不一致，请回查图注与图版")


def is_abstract(f):
    return bool(f.get("graphical_abstract",f["id"]=="GA" and not f["supplement"]))


def validate(doc, audit):
    require(doc.get("schema_version") in (3, 4), "新报告请用 schema_version 4，兼容第 3 版清单")
    fields(doc, "paper_id title citation", "reading")
    mode = choice(doc.get("mode"), MODES, "reading.mode")
    index = row_index(doc)
    for k, src in index["sources"].items():
        fields(src, "label scope", k)
        choice(src.get("state"), ("read", "partial", "missing"), k + ".state")
        if mode == "full":
            require(src["state"] == "read", f"{k} 材料有限，请使用 partial 并说明范围")
        if "url" in src:
            url = string(src["url"], k + ".url")
            require(re.fullmatch(r"https?://[^\s<>\"']+", url), f"{k} 只接受普通网页来源链接")
    check_questions(index, mode)
    check_methods(index)
    panels, domains = check_evidence(index, doc["schema_version"])
    check_bridges(doc, index, domains)
    sections = check_passages(doc, index)
    fields(doc.get("review"), "consistency innovation citations unresolved", "review")
    for k, f in index["figures"].items():
        fields(f, "label alt synthesis", k)
        source_at(f, index["sources"], k)
        require(type(f.get("supplement")) is bool, f"{k} 需标识是否为补图")
        require(("image" in f) != ("missing" in f), f"{k} 指定整图或说明缺图原因")
        if "missing" in f:
            require(mode == "partial", f"{k} 缺少整图，只能交付 partial")
            fields(f, "missing", k)
    audit_inventory(doc, index, audit, panels, sections)
    validate_navigation(doc, index, audit)
    check_analysis(doc, index, audit)
    if doc["schema_version"] == 4:
        check_close_reading(doc, index)
    require(isinstance(audit.get("crops"), dict), "缺少独立分图复核记录")
    return index
