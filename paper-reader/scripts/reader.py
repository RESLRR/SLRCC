#!/usr/bin/env python3
"""Build and verify an offline paper reader and its Markdown evidence ledger."""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from panels import reviewed_images
from render import render_html, render_ledger
from validation import Invalid, read_json, require, validate


class Integrity(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors = set()
        self.targets = set()
        self.images = 0

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            key = props["id"]
            require(key not in self.anchors, f"页面标识重复 {key}")
            self.anchors.add(key)
        if tag == "img":
            self.images += 1
            require(props.get("src", "").startswith("data:image/"), "图像未内嵌")
        if tag == "a" and props.get("href", "").startswith("#"):
            self.targets.add(props["href"][1:])
        if tag == "label" and "for" in props:
            self.targets.add(props["for"])
        require(tag not in {"script", "iframe", "link", "object", "embed", "base", "form"}, "含外部或活动内容")


def prepare(reading: Path, audit: Path):
    doc, review = read_json(reading), read_json(audit)
    index = validate(doc, review)
    images = reviewed_images(doc, reading.resolve().parent, review=review["crops"])
    html = render_html(doc, review, index, images)
    ledger = render_ledger(doc, review)
    check = Integrity()
    check.feed(html)
    check.close()
    expected = {"item-" + key for section in index.values() for key in section}
    require({s for s in check.anchors if s.startswith("item-")} == expected, "页面项目与清单不一致")
    require(check.targets <= check.anchors, "页面存在失效的内部链接")
    expected_images = sum("image" in f for f in doc["figures"])
    expected_images += sum(1 + len(e["crop"].get("shared", [])) for e in doc["evidence"]
                           if e["kind"] == "panel" and "box" in e["crop"])
    require(check.images == expected_images, "整图、子图或共用图例的数量不符")
    return {"report.html": html, "ledger.md": ledger}


def verify(out, files):
    for name, body in files.items():
        path = out / name
        require(path.is_file() and not path.is_symlink(), f"缺少交付物 {name}")
        require(path.read_bytes() == body.encode("utf-8"), f"{name} 与通过校验的内容不一致，请从清单重新生成")


def publish(out, files):
    """Stage both files beside the destination, then rename the finished directory."""
    require(not out.is_symlink() and not out.exists(), "输出目录已存在，请指定新的单篇目录")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        package = Path(tmp) / "delivery"
        package.mkdir()
        for name, body in files.items():
            (package / name).write_bytes(body.encode("utf-8"))
        verify(package, files)
        require(not out.exists(), "输出目录被其他任务占用")
        os.rename(package, out)
    verify(out, files)


def main():
    parser = argparse.ArgumentParser(description="精读报告与证据清单 · Python 3.10+")
    sub = parser.add_subparsers(dest="action", required=True)
    for command, help_text in (("check", "核对问题、证据和独立复读清单"),
                               ("build", "向新目录写入 HTML 与 Markdown"),
                               ("verify", "从两份输入复核已生成的文件")):
        p = sub.add_parser(command, help=help_text)
        p.add_argument("reading", type=Path)
        p.add_argument("audit", type=Path)
        if command != "check":
            p.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    try:
        files = prepare(args.reading, args.audit)
        if args.action == "build":
            publish(args.out, files)
        elif args.action == "verify":
            verify(args.out, files)
    except (Invalid, OSError, ValueError) as exc:
        print(f"未通过 · {exc}", file=sys.stderr)
        return 1
    print(f"{args.action} 通过 · 问题与证据索引、复读清单、HTML 和 Markdown 一致。原文与科学判断仍需人工核对。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
