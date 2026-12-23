"""Build a document-specific atlas while keeping executable code independent of user input."""

from __future__ import annotations

import base64
import hashlib
import json
import re
from html import escape
from pathlib import Path
from string import Template

from validation import is_abstract

ASSETS = Path(__file__).resolve().parent


def runtime():
    # Only these packaged assets can run. Never interpolate manuscript strings into JS.
    return (ASSETS / "navigate.js").read_text(encoding="utf-8")


def policy(script):
    digest = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode(
        "ascii"
    )
    scripts = f"script-src 'sha256-{digest}'; " if script else ""
    return (
        "default-src 'none'; "
        + scripts
        + "img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"
    )


def dimensions(box):
    return f'width="{box[2] - box[0]}" height="{box[3] - box[1]}" decoding="async"'


def compact(f):
    if is_abstract(f):
        return "图形摘要"
    k = f["id"]
    match = re.fullmatch(r"(?:fig(?:ure)?|f)?(s?\d+[a-z]?)", k, re.I)
    if not match:
        match = re.match(
            r"(?:主图|补图|图|(?:supplementary\s*)?fig(?:ure)?\.?)\s*(s?\d+[a-z]?)\b",
            f["label"],
            re.I,
        )
    if not match:
        return k
    code = match[1].upper()
    if f["supplement"] and not code.startswith("S"):
        code = "S" + code
    return code


def table_code(e):
    """Read the printed table number even when the internal ID is descriptive."""
    match = re.match(
        r"^(?:(?:补充|补|主)?表|(?:supplement(?:ary|al)\s*)?table\.?)\s*(s?\d+[a-z]?)(?![a-z0-9])",
        e["label"].strip(), re.I,
    ) or re.fullmatch(r"T(S?\d+[a-z]?)", e["id"], re.I)
    if match is None:
        return ""
    code = match[1].upper()
    return "S" + code if e["supplement"] and not code.startswith("S") else code


def ahref(key, caption, cls="", *, title="", attrs=""):
    # key is a validated record ID. Text fields are escaped at the HTML boundary.
    return (
        f'<a class="{cls}" href="#item-{key}" title="{escape(title)}" {attrs}>'
        f"{escape(caption)}</a>"
    )


def subgroups(figures):
    grouped = []
    for supp, label, role in [(False, "主图", "main"), (True, "补图", "supp")]:
        ids = [
            k
            for k, f in figures.items()
            if f["supplement"] == supp and not is_abstract(f)
        ]
        if ids:
            grouped.append((label, role, ids))
    return grouped


class Atlas:
    def __init__(self, doc, index, ordered, nav):
        self.figures = index["figures"]
        self.evidence = index["evidence"]
        self.first = next(
            (k for k, f in self.figures.items() if not is_abstract(f)),
            next(iter(self.figures)),
        )
        meta = {}
        panels = {}
        tables = {}
        for k, f in self.figures.items():
            ab = is_abstract(f)
            short = compact(f)
            label = short if ab else ("补图 " if f["supplement"] else "主图 ") + short
            meta[k] = dict(
                short=short,
                label=label,
                title=f["label"].split(" · ", 1)[-1],
                abstract=ab,
                panels=[],
                parents=f.get("related_main", []),
                companions=[],
            )
        for k, g in meta.items():
            for main in g["parents"]:
                meta[main]["companions"].append(k)
        for k, e in self.evidence.items():
            if e["kind"] == "panel":
                group = meta[e["figure"]]
                group["panels"].append(k)
                code = (
                    group["short"] + e["label"]
                    if not group["abstract"]
                    else group["short"]
                )
                panels[k] = dict(fig=e["figure"], label=e["label"], short=code)
            if e["kind"] == "table":
                tables[k] = e["label"]
        self.figmeta = meta
        self.panels = panels
        self.tables = tables
        self.table_codes = {k: table_code(self.evidence[k]) for k in tables}
        self.model = dict(
            first=self.first,
            figures=meta,
            panels=panels,
            sequence=[e["id"] for e in ordered if e["kind"] == "panel"],
            sections=dict(nav),
            tables=tables,
            tableCodes=self.table_codes,
        )
        self.nav = nav
        self.selections = doc["review"].get("selections", [])
        self.ui = Template((ASSETS / "controls.html").read_text(encoding="utf-8"))

    def encode(self):
        return (
            '<div id="reader-data" hidden>'
            + escape(
                json.dumps(self.model, ensure_ascii=False, separators=(",", ":")),
                quote=False,
            )
            + "</div>"
        )

    def menu(self):
        body = "".join(
            f'<a href="#{k}"><span>{i:02}</span>{escape(v)}</a>'
            for i, (k, v) in enumerate(self.nav, 1)
        )
        return f'<div class="section-list">{body}</div>'

    def picks(self, popup=False):
        out = []
        for lab, role, ids in subgroups(self.figures):
            out.append(
                f'<div class="fig-picks {role}"><div class="subhead">{lab}</div><div class="pick-grid">'
            )
            for k in ids:
                f = self.figmeta[k]
                tip = escape(f["title"])
                name = escape(f["label"])
                if popup:
                    out.append(
                        f'<button type="button" data-pick="{k}" title="{tip}" '
                        f'aria-label="{name}">{escape(f["short"])}</button>'
                    )
                else:
                    out.append(
                        ahref(
                            k,
                            f["short"],
                            title=f["title"],
                            attrs=f'data-figure-link="{k}" aria-label="{name}"',
                        )
                    )
            out.append("</div></div>")
        return "".join(out)

    def other(self):
        out = [
            ahref(k, "图形摘要", "to-ga", title=f["label"])
            for k, f in self.figures.items()
            if is_abstract(f)
        ]
        for supp, label in ((False, "主表"), (True, "补表")):
            items = [k for k in self.tables if self.evidence[k]["supplement"] == supp]
            if items:
                out.append(f"<span>{label}</span>")
                for k in items:
                    code = self.table_codes[k] or k
                    out.append(
                        ahref(
                            k,
                            code,
                            title=self.tables[k],
                            attrs=f'aria-label="{label} {code}"',
                        )
                    )
        return '<div class="supp-tables">' + "".join(out) + "</div>" if out else ""

    def controls(self, deep):
        buttons = ""
        if deep:
            segments = []
            for k, v in [("quick", "速览"), ("standard", "精读"), ("full", "九问")]:
                checked = " checked" if k == "standard" else ""
                segments.append(
                    f'<label><input type="radio" name="depth" id="depth-{k}"{checked}>'
                    f"<span>{v}</span></label>"
                )
            buttons = (
                '<div class="seg" role="group" aria-label="子图解读深度">'
                + "".join(segments)
                + "</div>"
            )
        traces = ""
        if self.selections:
            links = "".join(
                f'<a href="#selection-{x["source"]}">{escape(self.panels.get(x["source"], {}).get("short", x["source"]))}</a>'
                for x in self.selections
            )
            traces = f'<details class="shelf trace-short"><summary>候选筛选追溯</summary><div class="letters-trace">{links}</div></details>'
        first = self.figmeta[self.first]
        sections = self.ui.substitute(
            depth=buttons,
            menu=self.menu(),
            rail=self.picks(),
            popup=self.picks(True),
            others=self.other(),
            first=self.first,
            firstname=escape(first["label"]),
            traces=traces,
            example=escape(self.panels[first["panels"][0]]["short"]),
        )
        return sections.split("<!--atlas-part-->")

    def jumpbar(self, k):
        g = self.figmeta[self.panels[k]["fig"]]
        parent = "".join(
            ahref(m, "回主图 " + self.figmeta[m]["short"], "parent-inline")
            for m in g["parents"]
        )
        label = "图形摘要" if g["abstract"] else "查看图 " + g["short"] + " 整图"
        return (
            '<div class="fastlinks">'
            + ahref(self.panels[k]["fig"], label, "all-inline")
            + parent
            + "</div>"
        )

    def route(self, k):
        g = self.figmeta[k]
        if g["abstract"]:
            return ahref(g["panels"][0], "阅读图形摘要", "read-ga")
        related = "".join(
            ahref(m, "回主图 " + self.figmeta[m]["short"]) for m in g["parents"]
        )
        related += "".join(ahref(s, self.figmeta[s]["label"]) for s in g["companions"])
        letters = "".join(
            ahref(
                p, self.panels[p]["label"], "letter", title=self.evidence[p]["purpose"]
            )
            for p in g["panels"]
        )
        return (
            '<div class="inline-atlas"><div class="atlas-title"><b>选择子图</b>'
            f'<div class="relations">{related}</div></div><div class="inline-grid">{letters}</div></div>'
        )

    def hotspots(self, k):
        f = self.figures[k]
        if is_abstract(f) or "image" not in f:
            return ""
        w, h = f["size"]

        def region(key, box, extra=False):
            l, t, r, b = box
            style = (
                f"left:{100 * l / w:.6f}%;top:{100 * t / h:.6f}%;width:{100 * (r - l) / w:.6f}%;"
                f"height:{100 * (b - t) / h:.6f}%"
            )
            e = self.evidence[key]
            cl = "zone extra-piece" if extra else "zone"
            return (
                f'<a class="{cl}" href="#item-{key}" style="{style}" tabindex="-1" aria-hidden="true" '
                f'data-target="{key}" title="{escape(e["purpose"])}"><span>{escape(e["label"])}</span></a>'
            )

        parts = []
        for p in self.figmeta[k]["panels"]:
            spec = self.evidence[p]["crop"]
            if "box" in spec:
                parts.append(region(p, spec["box"]))
        for z in f.get("navigation_regions", []):
            parts.append(region(z["panel"], z["box"], True))
        return '<div class="zones">' + "".join(parts) + "</div>" if parts else ""
