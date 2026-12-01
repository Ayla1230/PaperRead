"""扫描版论文的图：整页是一张图片，字在看不见的 OCR 文字层。
图要只框图本身（左栏），不能把整页、旁边那栏的正文或题注下面的正文框进去。"""
import random
import tempfile
import unittest
import zlib
from pathlib import Path

from PIL import Image, ImageDraw

from easyread.figure_geometry import locate_figures

W, H = 612, 792
SCALE = 2


def _words():
    """(字, x, 基线 y)：PDF 坐标（原点在左下）。"""
    out = [("THE", 230, 760), ("MODERATOR", 255, 760), ("1179", 540, 760)]
    labels = [("Manipulation", 50, 725), ("Control", 60, 712), ("(C)", 80, 699), ("Stressor", 50, 640), ("(S)", 60, 627),
              ("Perceived", 215, 690), ("(P)", 230, 677), ("Outcome", 215, 620), ("(O)", 230, 607),
              ("Interaction", 50, 570), ("(CS)", 72, 557)]
    out += labels
    out += [("Figure", 45, 490), ("4.", 75, 490), ("Path", 88, 490), ("diagram.", 110, 490)]
    for x0, x1, top, bottom in ((40, 285, 440, 60), (320, 570, 735, 60)):   # 左栏题注下面、右栏整栏的正文
        y = top
        while y > bottom:
            x = x0
            while x + 40 < x1:
                out.append(("word", x, y))
                x += 30
            y -= 13
    return out


LINES = [(115, 722, 212, 690), (115, 722, 212, 620), (100, 640, 212, 685), (100, 640, 212, 618),
         (125, 570, 212, 682), (125, 570, 212, 615), (240, 670, 240, 630)]


def _scan_pdf(path: Path):
    """画一张偏灰、有噪点的“扫描”整页图，再叠一层看不见的文字（Tr 3）。"""
    rnd = random.Random(7)
    img = Image.new("L", (W * SCALE, H * SCALE), 232)
    draw = ImageDraw.Draw(img)
    words = _words()
    for text, x, y in words:  # 字印成深色的小块
        draw.rectangle([x * SCALE, (H - y - 8) * SCALE, (x + 5 * len(text)) * SCALE, (H - y) * SCALE], fill=40)
    for x0, y0, x1, y1 in LINES:
        draw.line([x0 * SCALE, (H - y0) * SCALE, x1 * SCALE, (H - y1) * SCALE], fill=30, width=3)
    px = img.load()
    for _ in range(3000):  # 纸上的噪点
        px[rnd.randrange(W * SCALE), rnd.randrange(H * SCALE)] = rnd.randint(150, 200)
    raw = zlib.compress(img.tobytes())
    text = "".join(f"BT 3 Tr /F1 8 Tf {x} {y} Td ({t}) Tj ET\n" for t, x, y in words)
    content = f"q {W} 0 0 {H} 0 0 cm /Im0 Do Q\n{text}".encode()
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {W} {H}] /Contents 4 0 R "
        f"/Resources << /XObject << /Im0 5 0 R >> /Font << /F1 6 0 R >> >> >>".encode(),
        b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
        b"<< /Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceGray /BitsPerComponent 8 "
        b"/Filter /FlateDecode /Length %d >>\nstream\n" % (W * SCALE, H * SCALE, len(raw)) + raw + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for i, obj in enumerate(objs, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    path.write_bytes(bytes(out))


def _nb(x0, top, x1, bottom):
    return [x0 / W, top / H, x1 / W, bottom / H]


class ScannedFigureTest(unittest.TestCase):
    def test_figure_box_is_only_the_drawing_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "extract").mkdir()
            _scan_pdf(root / "source.pdf")
            blocks = [{"id": "fig1", "type": "figure", "page": 1},
                      {"id": "p1", "type": "paragraph", "page": 1}, {"id": "p2", "type": "paragraph", "page": 1}]
            layout = {"fig1": {"page": 1, "box": _nb(45, H - 490 - 9, 160, H - 490 + 2)},
                      "p1": {"page": 1, "box": _nb(40, H - 450, 290, H - 50)},
                      "p2": {"page": 1, "box": _nb(320, H - 745, 570, H - 50)}}
            box = locate_figures(root, blocks, layout).get("fig1")
            self.assertIsNotNone(box, "扫描页上的图要认得出来")
            x0, y0, x1, y1 = box
            self.assertLess(x1, 320 / W, "不能框到右栏正文")
            self.assertGreater(x1, 240 / W, "图右边的标签和箭头要框到")
            self.assertLess(x0, 52 / W)
            self.assertGreater(y0, 30 / H, "不能框到页眉")
            self.assertLess(y0, (H - 725) / H)
            self.assertLess(y1, (H - 440) / H, "不能框到题注下面的正文")


if __name__ == "__main__":
    unittest.main()
