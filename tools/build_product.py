"""Create the public landing page, isolated example and one-skill zip from an explicit allowlist."""

from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import sys
from base64 import b64encode
from pathlib import Path
from urllib.parse import quote
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "SLR-PAPERREAING-PRO"
SLUG = NAME.lower()
SKILL = ROOT / SLUG
SITE = ROOT / "site"
SOURCE = f"https://github.com/RESLRR/SLRCC/tree/{NAME}/{SLUG}"
PUBLIC = "https://reslrr.github.io/SLRCC/pro/"
INSTALL = (
    f"请按当前 Agent 支持的方式将这个技能安装到本项目。\n{SOURCE}\n"
    "请保留完整目录，遇到同名技能先询问。安装后检查 SKILL.md 和配套文件，并告诉我如何调用。"
    "若无法自动安装，请给出适用于本客户端的导入步骤。"
)
CLI = f"npx skills add {SOURCE}"
# Use the published teaching fixture only, no local user data, build folders or private documents.
DEMO = ROOT / "examples" / "mixed"
SCRIPTS = (
    "controls.html",
    "navigate.js",
    "navigation.css",
    "navigation.py",
    "panels.py",
    "reader.css",
    "reader.py",
    "render.py",
    "validation.py",
)
REFERENCES = (
    "basic",
    "clinical",
    "close-reading",
    "computation",
    "coverage",
    "designs",
    "genetics",
    "modeling",
    "molecular-omics",
    "panels",
    "question",
    "record",
    "report",
    "selection-mechanism",
    "structure-computation",
    "transcriptomics-epigenomics",
    "virtual-perturbation",
)
PACKAGE = (
    "SKILL.md",
    "agents/openai.yaml",
    *(f"references/{s}.md" for s in REFERENCES),
    *(f"scripts/{s}" for s in SCRIPTS),
)

sys.path.insert(0, str(SKILL / "scripts"))
from navigation import runtime  # noqa: E402
from reader import prepare  # noqa: E402
from render import panel_rows  # noqa: E402


def b64(data: bytes):
    return b64encode(data).decode("ascii")


def checksum(data: bytes):
    return hashlib.sha256(data).hexdigest()


def make_package():
    buf = io.BytesIO()
    with ZipFile(buf, "w", compression=ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(PACKAGE):
            file = SKILL / name
            if not file.resolve().is_relative_to(SKILL.resolve()) or file.is_symlink():
                raise ValueError("Unexpected package path: " + name)
            # Normalize text line endings, including on Windows checkouts.
            raw = file.read_text(encoding="utf-8").encode("utf-8")
            member = ZipInfo(f"{SLUG}/{name}", date_time=(2026, 1, 1, 0, 0, 0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            z.writestr(member, raw, compress_type=ZIP_DEFLATED, compresslevel=9)
    return buf.getvalue()


def public_sample():
    doc = json.loads((DEMO / "reading.json").read_text(encoding="utf-8"))
    if doc.get("mode") != "demo" or doc.get("paper_id") != "DEMO-R-01":
        raise ValueError("Only the fictional bundled demo may be published.")
    script_files = prepare(DEMO / "reading.json", DEMO / "audit.json")
    page = script_files["report.html"]
    methods = {m["id"]: m for m in doc["methods"]}
    # Read the same reviewed crops that are shown in the real offline report.
    thumbs = dict(
        re.findall(r'<img data-panel-image="([^"]+)" src="(data:image/png;base64,[^"]+)"', page)
    )
    lessons = {}
    for e in doc["evidence"]:
        if e["kind"] != "panel":
            continue
        key = e["id"]
        lessons[key] = dict(
            question=e["purpose"],
            obs=e["finding"],
            inference=e["interpretation"],
            limit=e["limit"],
            image=thumbs[key],
            nine=panel_rows(e, methods),
        )
    if list(lessons) != ["F1A", "F1B", "F1C", "F1D", "S1A"]:
        raise ValueError("The product walkthrough requires the five reviewed fictional panels.")
    return script_files, lessons


def render(package, sample, lessons):
    # The same page works on Pages and as a local file. It carries the ZIP and a copy of the demo.
    def escaped(obj):
        return html.escape(str(obj), quote=True)

    default = lessons["F1C"]
    style = (SITE / "style.css").read_text(encoding="utf-8")
    script = (SITE / "page.js").read_text(encoding="utf-8")
    data = json.dumps(lessons, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    values = dict(
        NAME=NAME,
        SLUG=SLUG,
        SOURCE=SOURCE,
        PUBLIC=PUBLIC,
        COMMAND=escaped(INSTALL),
        CLI=escaped(CLI),
        DEEPLINK="codex://threads/new?prompt=" + quote(INSTALL, safe=""),
        NAV_HASH=b64(hashlib.sha256(runtime().encode()).digest()),
        STYLE=style,
        SCRIPT=script,
        SCRIPT_HASH=b64(hashlib.sha256(script.encode()).digest()),
        ZIP=b64(package),
        ZIP_HASH=checksum(package),
        SIZE=f"{len(package) / 1024:.1f} KB",
        INFO=escaped(default["question"]),
        FIGURE=default["image"],
        LESSONS=html.escape(data, quote=False),
        DEMO=b64(sample["report.html"].encode("utf-8")),
        LEDGER=b64(sample["ledger.md"].encode("utf-8")),
        Q7=escaped(default["inference"]),
        Q8=escaped(default["limit"]),
    )
    template = (SITE / "index.template.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda m: values[m[1]], template)


def build(out):
    sample, lessons = public_sample()
    package = make_package()
    page = render(package, sample, lessons)
    files = {
        "index.html": page.encode("utf-8"),
        NAME + ".zip": package,
        "demo.html": sample["report.html"].encode("utf-8"),
        "demo-ledger.md": sample["ledger.md"].encode("utf-8"),
    }
    files["SHA256SUMS.txt"] = "".join(f"{checksum(v)}  {k}\n" for k, v in files.items()).encode("ascii")
    out.mkdir(parents=True, exist_ok=False)
    for name, data in files.items():
        (out / name).write_bytes(data)
        print(name, len(data), checksum(data))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="Build one offline product page and its download assets.")
    cli.add_argument("--out", type=Path, required=True, help="Fresh destination directory")
    build(cli.parse_args().out)
