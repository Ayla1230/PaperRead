"""按原页渲染结果确认图形真的画在页面上。

PDF 里的白色背景矩形、被裁剪路径挡住的内容、嵌入图片自带的白边，在对象坐标里都有范围，
但页面上看不见；只按对象坐标取范围会把图框撑到正文或页眉。这里把每个候选框收到看得见的像素上。
"""
from __future__ import annotations

import math
from contextlib import closing
from pathlib import Path

SCALE = 2
_WHITE = 245  # 三个通道都不低于这个值就算页面底色


def visible_mask(pdf: Path, page_index: int, erase: list[list[float]]):
    """渲染一页，返回两张“非底色”像素的黑白图（255 为有内容）：(图形, 全部)。
    图形那张抹掉 erase 里的框（PDF 文字、页眉分隔线）：文字由题注、标签那套规则单独处理，
    不能让正文或页眉线把图形范围撑开。全部那张用来确认文字本身看得见（被裁掉的文字不算标签）。"""
    from PIL import ImageChops, ImageDraw, ImageFilter

    from .pdfwork import open_pdf
    with open_pdf(pdf) as doc, closing(doc[page_index]) as page, closing(page.render(scale=SCALE)) as bitmap:
        with bitmap.to_pil() as raw, raw.convert("RGB") as rgb:
            r, g, b = rgb.split()
    darkest = ImageChops.darker(ImageChops.darker(r, g), b)
    ink = darkest.point(lambda v: 255 if v < _WHITE else 0)
    mask = ink.copy()
    width, height = mask.size
    draw = ImageDraw.Draw(mask)
    for x0, y0, x1, y1 in erase:
        draw.rectangle([x0 * width - 1, y0 * height - 1, x1 * width + 1, y1 * height + 1], fill=0)
    # 去掉文字抗锯齿留下的孤立噪点；1 像素宽的细线在 3x3 邻域里有 3 个点，会保留。
    return mask.filter(ImageFilter.BoxBlur(1)).point(lambda v: 255 if v >= 70 else 0), ink


def trim(mask, box: list[float]) -> list[float] | None:
    """把框收到框内可见像素的范围；整块都是底色时返回 None。"""
    width, height = mask.size
    left, top = int(box[0] * width), int(box[1] * height)
    right = max(left + 1, math.ceil(box[2] * width))
    bottom = max(top + 1, math.ceil(box[3] * height))
    found = mask.crop((left, top, right, bottom)).getbbox()
    if not found:
        return None
    return [max(box[0], (left + found[0] - 1) / width), max(box[1], (top + found[1] - 1) / height),
            min(box[2], (left + found[2] + 1) / width), min(box[3], (top + found[3] + 1) / height)]


def inked(ink, box: list[float]) -> bool:
    """文字框里真的有字：可见像素横向铺满一半以上（只是边上压到别的字不算）。"""
    found = trim(ink, box)
    return bool(found) and found[2] - found[0] >= (box[2] - box[0]) * .5


def scan_mask(pdf: Path, page_index: int, erase: list[list[float]]):
    """扫描版的页（整页是一张图片）：纸色不是纯白、还有噪点，按这页自己的纸色找“墨”。
    文字的位置来自 OCR 文字层（看不见的字），抹掉之后剩下的墨就是图里的线条、图片。
    返回 (抹掉文字后的墨, 全部的墨)，和 visible_mask 一样。"""
    from PIL import ImageDraw, ImageFilter

    from .pdfwork import open_pdf
    with open_pdf(pdf) as doc, closing(doc[page_index]) as page, closing(page.render(scale=SCALE)) as bitmap:
        with bitmap.to_pil() as raw:
            gray = raw.convert("L")
    hist = gray.histogram()
    half, seen, paper = sum(hist) / 2, 0, 255
    for value, count in enumerate(hist):
        seen += count
        if seen >= half:
            paper = value  # 大部分像素是纸：中位数就是纸色
            break
    cut = paper * .6
    ink = gray.point(lambda v: 255 if v < cut else 0)
    mask = ink.copy()
    width, height = mask.size
    draw = ImageDraw.Draw(mask)
    for x0, y0, x1, y1 in erase:
        pad = (y1 - y0) * height * .25 + 2  # OCR 的字框常比印出来的字小一点，上下多抹一些
        draw.rectangle([x0 * width - 2, y0 * height - pad, x1 * width + 2, y1 * height + pad], fill=0)
    # 灰尘、噪点只有一两个像素：中值滤波去掉；线条有 2 像素以上（scale 2），会留下。
    return mask.filter(ImageFilter.MedianFilter(3)), ink


def blobs(mask, step: int = 4, min_cells: int = 3) -> list[list[float]]:
    """把墨分成一块一块（缩小后相邻就算同一块），回传每块的框（0–1）。"""
    from PIL import ImageFilter

    width, height = mask.size
    small = mask.resize((max(1, width // step), max(1, height // step)), resample=4)  # BOX：格子里有墨就不是 0
    small = small.point(lambda v: 255 if v > 0 else 0).filter(ImageFilter.MaxFilter(3))
    w, h = small.size
    data = small.tobytes()
    seen = bytearray(w * h)
    out = []
    for start in range(w * h):
        if not data[start] or seen[start]:
            continue
        stack, seen[start] = [start], 1
        x0 = x1 = start % w
        y0 = y1 = start // w
        cells = 0
        while stack:
            i = stack.pop()
            cells += 1
            x, y = i % w, i // w
            x0, x1, y0, y1 = min(x0, x), max(x1, x), min(y0, y), max(y1, y)
            for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1, i - w, i + w):
                if 0 <= j < w * h and data[j] and not seen[j]:
                    seen[j] = 1
                    stack.append(j)
        if cells >= min_cells:
            out.append([x0 / w, y0 / h, (x1 + 1) / w, (y1 + 1) / h])
    return out
