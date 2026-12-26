"""Ghép bảng: hàng đầu là tranh gốc đặt đúng cột góc, mỗi hàng sau là một lưới. Dùng: bang.py ra.jpg thư_mục_kết_xuất tag:nhãn ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, src, rows = sys.argv[1], sys.argv[2], sys.argv[3:]
COLS = ["0", "45", "90", "135", "180", "225", "270", "315", "tren"]
TEN = ["trước 0°", "45°", "ngang 90°", "135°", "sau 180°", "225°", "270°", "315°", "trên"]
ART = {"0": "in/truoc.png", "45": "in/ngoi.png", "90": "in/ngang.png", "180": "in/sau.png", "tren": "in/tren.png"}
T, H = 220, 26
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
sheet = Image.new("RGB", (T * len(COLS), (T + H) * (len(rows) + 1)), (232, 228, 224))
d = ImageDraw.Draw(sheet)

def put(path, col, row):
    im = Image.open(path).convert("RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox()
    im = im.crop(box); im.thumbnail((T - 8, T - 8), Image.Resampling.LANCZOS)
    sheet.paste(im, (col * T + (T - im.width) // 2, row * (T + H) + H + (T - im.height) // 2), im)

d.text((6, 5), "Tranh đã duyệt (cột 45° là dáng ngồi ngoi.jpg, khác dáng đứng)", font=font, fill=(20, 20, 20))
for i, c in enumerate(COLS):
    if c in ART: put(ART[c], i, 0)
    else: d.text((i * T + T // 2 - 20, H + T // 2), TEN[i], font=font, fill=(140, 130, 125))
for r, spec in enumerate(rows, 1):
    tag, _, label = spec.partition(":")
    y = r * (T + H)
    d.line((0, y, sheet.width, y), fill=(120, 110, 105), width=2)
    d.text((6, y + 5), label or tag, font=font, fill=(20, 20, 20))
    for i, c in enumerate(COLS): put(f"{src}/{tag}-{c}.png", i, r)
CAP = [("in/ngoi.png", "rong-ngoi-36", "ngồi: tranh | khối (36°)"), ("in/truoc.png", "rong-dung-0", "đứng, trước: tranh | khối"),
       ("in/ngang.png", "rong-dung-90", "đứng, ngang: tranh | khối")]
B = sheet.width // 6
duoi = Image.new("RGB", (sheet.width, B + H), (232, 228, 224))
dd = ImageDraw.Draw(duoi)
for i, (art, ren, nhan) in enumerate(CAP):
    dd.text((i * 2 * B + 6, 5), nhan, font=font, fill=(20, 20, 20))
    for j, path in enumerate((art, f"{src}/{ren}.png")):
        im = Image.open(path).convert("RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox()); im.thumbnail((B - 8, B - 8), Image.Resampling.LANCZOS)
        duoi.paste(im, ((i * 2 + j) * B + (B - im.width) // 2, H + (B - im.height) // 2), im)
ca = Image.new("RGB", (sheet.width, sheet.height + duoi.height))
ca.paste(sheet, (0, 0)); ca.paste(duoi, (0, sheet.height))
ca.save(out, quality=86, optimize=True)
