"""Ghép nền hồng xám của tranh vào ảnh kết xuất trong suốt, dựng bảng. Dùng: ghep.py canh|mat|xoay|nhanh [ra.jpg]"""
import sys, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ART = "da/ngoi.jpg"   # bản chép art/phac-thao/vong-2/ngoi.jpg
T = Path("da/xem/tho")
art = Image.open(ART).convert("RGB")
NEN = art.getpixel((760, 60))
def tren_nen(p, size=None):
    im = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", im.size, NEN + (255,)); bg.alpha_composite(im)
    return bg.convert("RGB") if size is None else bg.convert("RGB").resize(size, Image.Resampling.LANCZOS)
def hai_con():
    bg = Image.new("RGBA", (1536, 1024), NEN + (255,))
    for t in ("den", "trang"): bg.alpha_composite(Image.open(T / f"{t}-tranh.png").convert("RGBA"))
    return bg.convert("RGB")
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
def nhan(im, xy, text): ImageDraw.Draw(im).text(xy, text, font=font, fill=(60, 40, 45))

what = sys.argv[1]; out = sys.argv[2]
if what == "canh":
    r = hai_con(); box = (0, 100, 1536, 880)
    a, b = art.crop(box), r.crop(box)
    s = Image.new("RGB", (1536 * 2 + 12, 780), (90, 70, 75)); s.paste(a, (0, 0)); s.paste(b, (1548, 0))
    nhan(s, (16, 12), "Tranh đã duyệt"); nhan(s, (1564, 12), "Khối 3D, cùng góc máy")
    s.save(out, quality=90)
elif what == "mat":
    s = Image.new("RGB", (900 * 2 + 12, 900 * 2 + 12), (90, 70, 75))
    for row, t in enumerate(("den", "trang")):
        c = [sum(v) / 2 for v in zip(*json.load(open(f"da/out/{t}.json"))["mat_tam"])]; h = 900 / 3.2 / 2
        s.paste(art.crop((c[0] - h, c[1] + 8 - h, c[0] + h, c[1] + 8 + h)).resize((900, 900), Image.Resampling.LANCZOS), (0, row * 912))
        s.paste(tren_nen(T / f"{t}-mat.png"), (912, row * 912))
    nhan(s, (16, 12), "Tranh"); nhan(s, (928, 12), "Khối 3D"); s.save(out, quality=90)
elif what == "xoay":
    s = Image.new("RGB", (400 * 6, 400 * 4), NEN)
    for row, t in enumerate(("den", "trang")):
        for i in range(12):
            x, y = (i % 6) * 400, (row * 2 + i // 6) * 400
            s.paste(tren_nen(T / f"{t}-xoay{i:02d}.png", (400, 400)), (x, y)); nhan(s, (x + 8, y + 6), f"{i * 30}°")
    s.save(out, quality=88)
elif what == "dung":   # khối đứng: tranh cạnh khối cùng góc máy, dưới là tám hướng
    a = Image.open("da/dung/canh-dang.jpg").convert("RGB"); mau = a.getpixel((20, 20))
    def nen(p, size=None):
        r = Image.open(p).convert("RGBA"); bg = Image.new("RGBA", r.size, mau + (255,)); bg.alpha_composite(r)
        return bg.convert("RGB") if size is None else bg.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    W_ = 2000; H_ = 520
    s = Image.new("RGB", (W_, H_ + 1000), mau)
    for i, im in enumerate((a, nen(T / "dung-tranh.png"))):
        s.paste(im.crop((0, 100, 1536, 900)).resize((996, H_), Image.Resampling.LANCZOS), (i * 1004, 0))
    for i in range(8):
        x, y = (i % 4) * 500, H_ + (i // 4) * 500
        s.paste(nen(T / f"dung-tam{i}.png", (500, 500)), (x, y)); nhan(s, (x + 8, y + 6), f"{i * 45}°")
    nhan(s, (14, 10), "Tranh đứng 3/4"); nhan(s, (1018, 10), "Khối đứng đối xứng, cùng góc máy")
    s.save(out, quality=88)
