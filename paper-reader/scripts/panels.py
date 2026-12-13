#!/usr/bin/env python3
"""Inspect page coordinates, make exact panel crops, and bind the review to the pixels."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from validation import ID, Invalid, fields, read_json, require, string


def pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as exc:
        raise Invalid("图像处理需要 Pillow。请安装 Pillow 后重试。") from exc
    return Image, ImageDraw, ImageFont, ImageOps


def source_image(path):
    Image, _, _, ImageOps = pillow()
    try:
        im = Image.open(path, formats=("PNG", "JPEG"))
        require(getattr(im, "n_frames", 1) == 1, "整图必须是单帧图像")
        require(im.mode in ("1", "L", "LA", "P", "RGB", "RGBA"),
                "请先确认颜色空间，并将原图导出为普通 PNG")
        im.load()
        # Normalize display orientation once, before measuring any boxes.
        return ImageOps.exif_transpose(im)
    except Image.DecompressionBombError as exc:
        raise Invalid("图像过大，请只导出完整编号图区域") from exc


def png_bytes(im):
    stream = io.BytesIO()
    im.save(stream, format="PNG")
    return stream.getvalue()


def rect(raw, size, where):
    require(isinstance(raw, list) and len(raw) == 4 and all(type(n) is int for n in raw),
            f"{where} 应为 [左, 上, 右, 下] 四个整数像素")
    left, top, right, bottom = raw
    require(0 <= left < right <= size[0] and 0 <= top < bottom <= size[1],
            f"{where} 坐标越界或为空，原图 {size[0]}×{size[1]}")
    return tuple(raw)


def inside(inner, outer):
    return (outer[0] <= inner[0] and outer[1] <= inner[1]
            and outer[2] >= inner[2] and outer[3] >= inner[3])


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def local_image(root, name):
    string(name, "figure.image")
    require(not any(c in name for c in ":\\?#") and ".." not in name.split("/")
            and not name.startswith("/"), "整图须为清单目录内的相对路径")
    path = (root / name).resolve()
    require(path.is_relative_to(root.resolve()) and path.is_file(), f"整图文件缺失 {name}")
    require(path.suffix.lower() in (".png", ".jpg", ".jpeg"), "请使用 PNG 或 JPEG 整图")
    return path


def safe_id(entry):
    fields(entry, "id", "image item")
    k = entry["id"]
    require(ID.fullmatch(k) and not k.endswith(".") and k.split(".")[0].upper() not in
            {"CON", "AUX", "PRN", "NUL", *[f"{p}{i}" for p in ("COM", "LPT") for i in range(10)]},
            f"不安全的临时图名 {k}")
    return k


def panel_boxes(fig, panels, size):
    boxes, labels, bodies = {}, {}, {}
    shared = fig.get("shared", {})
    require(isinstance(shared, dict), "shared 应为对象")
    used = set()
    for key, info in shared.items():
        require(ID.fullmatch(key), f"共用图例标识有误 {key}")
        fields(info, "label", key)
        rect(info.get("box"), size, key)
    for e in panels:
        k = safe_id(e)
        spec = e.get("crop")
        require(isinstance(spec, dict), f"{k} 需要逐图提供 crop")
        if "unresolved" in spec:
            fields(spec, "unresolved", k)
            require(set(spec) == {"unresolved"}, f"{k} 未确定边界时不要提供猜测的裁框")
            continue
        crop = boxes[k] = rect(spec.get("box"), size, k + ".box")
        body = bodies[k] = rect(spec.get("content"), size, k + ".content")
        require(inside(body, crop), f"{k} 裁框截断内容、刻度或标记")
        if "label_box" in spec:
            label = labels[k] = rect(spec["label_box"], size, k + ".label_box")
            require(inside(label, crop), f"{k} 分图标签被截断")
            require("unlabelled" not in spec, f"{k} 有标签时不能同时标成无标签")
        else:
            fields(spec, "unlabelled", k)
        parts = spec.get("shared", [])
        require(isinstance(parts, list) and all(isinstance(p, str) and p in shared for p in parts)
                and len(set(parts)) == len(parts), f"{k} 引用了不存在或重复的共用图例")
        used.update(parts)
    require(used == set(shared), f'{fig["id"]} 有共用图例尚未关联分图')
    for k, box in boxes.items():
        for j, other in boxes.items():
            if j == k:
                continue
            require(box != other, f"{k} 和 {j} 裁框完全相同")
            require(j not in labels or not overlap(box, labels[j]), f"{k} 误含 {j} 的分图标签")
            require(not overlap(box, bodies[j]), f"{k} 侵入了 {j} 的正文图形")
    return boxes, labels, bodies


def draw_check(im, boxes, labels, bodies, shared):
    """Only annotate a separate QA copy. No marks are written to any teaching crop."""
    _, Draw, Font, _ = pillow()
    proof = im.convert("RGB")
    painter = Draw.Draw(proof)
    width = max(2, round(min(im.size) / 430))
    try:
        font = Font.load_default(size=max(15, width * 6))
    except TypeError:
        font = Font.load_default()
    for key, r in boxes.items():
        x, y, x1, y1 = r
        painter.rectangle((x, y, x1 - 1, y1 - 1), outline="#006ba6", width=width)
        painter.rectangle(painter.textbbox((x + 2, y + 2), key, font=font), fill="#006ba6")
        painter.text((x + 2, y + 2), key, fill="white", font=font)
    for entries, color in ((labels, "#b03823"), (bodies, "#178252"),
                           ({n: s["box"] for n, s in shared.items()}, "#7d35c4")):
        for x, y, x1, y1 in entries.values():
            painter.rectangle((x, y, x1 - 1, y1 - 1), outline=color, width=max(1, width // 2))
    return proof


def reviewed_images(doc, root, review=None, preview_dir=None):
    """Return data URIs for verified regions, or create an intermediate preview for checking."""
    embedded, summaries, seen, fingerprints = {}, {}, set(), set()
    rows = doc.get("evidence")
    require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows), "缺少 evidence")
    require(isinstance(doc.get("figures"), list), "缺少 figures")
    def add(key, image):
        require(key.casefold() not in seen, f"重复图像标识 {key}")
        seen.add(key.casefold())
        if preview_dir is not None:
            image.save(preview_dir / (key + ".png"))
        else:
            embedded[key] = "data:image/png;base64," + base64.b64encode(png_bytes(image)).decode("ascii")

    for fig in doc["figures"]:
        f = safe_id(fig)
        group = [r for r in rows if r.get("kind") == "panel" and r.get("figure") == f]
        require(group, f"{f} 没有待核对子图")
        if "image" not in fig:
            require(doc.get("mode") == "partial" and not fig.get("shared"), f"{f} 缺图不能制作整图")
            for e in group:
                fields(e.get("crop"), "unresolved", safe_id(e))
                require(set(e["crop"]) == {"unresolved"}, "缺少图源时不能猜测裁框")
            continue
        src = local_image(root, fig["image"])
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        require(digest not in fingerprints, f"{f} 重复使用另一幅整图")
        fingerprints.add(digest)
        im = source_image(src)
        require(fig.get("size") == list(im.size), f"{f} 原图实际尺寸 {list(im.size)} 与记录不符")
        boxes, labels, bodies = panel_boxes(fig, group, im.size)
        shared = fig.get("shared", {})
        if preview_dir is not None:
            draw_check(im, boxes, labels, bodies, shared).save(preview_dir / (f + "-overview.png"))
        else:
            add(f, im)
        for code, obj in shared.items():
            add(f + "__" + code, im.crop(obj["box"]))
        for e in group:
            k = safe_id(e)
            if k not in boxes:
                require(doc.get("mode") == "partial", f"{k} 边界不确定，应核对或改用 partial")
                continue
            fields(e, "label at", k)
            # A different source, assignment, legend or box invalidates old visual review.
            binding = [digest, f, k, e["label"], e["at"], e["crop"], shared]
            raw = json.dumps(binding, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            fingerprint = hashlib.sha256(raw.encode()).hexdigest()
            summaries[k] = fingerprint
            image = im.crop(boxes[k])
            if review is not None:
                note = review.get(k)
                fields(note, "signature note", f"复核 {k}")
                require(note["signature"] == fingerprint, f"{k} 裁框、标签或图源已变化，请重新目视检查")
            add(k, image)
    if review is not None:
        require(set(review) == set(summaries), "分图复核清单的数量或标识与裁切结果不一致")
    if preview_dir is not None:
        (preview_dir / "signatures.txt").write_text(
            "".join(f"{k}  {sig}\n" for k, sig in summaries.items()), encoding="utf-8")
    return embedded


def raster_page(path, page, dpi):
    require(page >= 1 and 72 <= dpi <= 600, "页码从 1 开始，分辨率范围为 72–600 dpi")
    executable = shutil.which("pdftoppm")
    if executable:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "page"
            subprocess.run([executable, "-cropbox", "-singlefile", "-png", "-r", str(dpi),
                            "-f", str(page), "-l", str(page), str(path.resolve()), str(base)], check=True)
            return source_image(base.with_suffix(".png"))
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise Invalid("渲染 PDF 请安装 Poppler 或 pypdfium2，也可直接提供整图 PNG") from exc
    with pdfium.PdfDocument(str(path)) as pdf:
        require(page <= len(pdf), "指定页不存在")
        return pdf[page - 1].render(scale=dpi / 72).to_pil().copy()


def ruler(im, step):
    _, Draw, Font, _ = pillow()
    require(step >= 30, "坐标参考线间隔至少 30 像素")
    copy = im.convert("RGB")
    draw = Draw.Draw(copy, "RGBA")
    try:
        font = Font.load_default(size=min(22, max(12, step // 6)))
    except TypeError:
        font = Font.load_default()
    for x in range(0, im.width, step):
        draw.line([(x, 0), (x, im.height)], fill=(25, 95, 180, 88), width=1)
        for y in (0, max(0, im.height - 25)):
            draw.text((x + 2, y), str(x), fill="#184482", stroke_width=2, stroke_fill="white", font=font)
    for y in range(0, im.height, step):
        draw.line([(0, y), (im.width, y)], fill=(25, 95, 180, 88), width=1)
        for x in (0, max(0, im.width - 56)):
            draw.text((x, y + 2), str(y), fill="#184482", stroke_width=2, stroke_fill="white", font=font)
    return copy


def main():
    parser = argparse.ArgumentParser(description="核对原始像素坐标并无损裁切科学分图")
    subs = parser.add_subparsers(dest="action", required=True)
    for name in ("page", "ruler", "extract", "preview"):
        sub = subs.add_parser(name)
        sub.add_argument("source", type=Path)
        sub.add_argument("--out", required=True, type=Path)
        if name == "page":
            sub.add_argument("--page", type=int, required=True)
            sub.add_argument("--dpi", type=int, default=300)
        if name == "ruler":
            sub.add_argument("--step", type=int, default=150)
        if name == "extract":
            sub.add_argument("--box", nargs=4, type=int, required=True)
    a = parser.parse_args()
    try:
        require(not a.out.exists() and not a.out.is_symlink(), "请指定新的输出位置")
        a.out.parent.mkdir(parents=True, exist_ok=True)
        if a.action == "preview":
            doc = read_json(a.source)
            with tempfile.TemporaryDirectory(dir=a.out.parent) as tmp:
                folder = Path(tmp) / "preview"
                folder.mkdir()
                reviewed_images(doc, a.source.resolve().parent, preview_dir=folder)
                folder.rename(a.out)
            print(f"请核对 {a.out} 中的总览和每一张无标记切片，确认后逐项填写复读记录。")
        else:
            require(a.out.suffix.lower() == ".png", "输出文件须为 PNG")
            if a.action == "page":
                im = raster_page(a.source, a.page, a.dpi)
            else:
                im = source_image(a.source)
                if a.action == "extract":
                    im = im.crop(rect(a.box, im.size, "整图区域"))
                else:
                    im = ruler(im, a.step)
            with a.out.open("xb") as target:
                im.save(target, format="PNG")
            print(f"{a.out} · {im.width} × {im.height} px")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print(f"未生成 · {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
