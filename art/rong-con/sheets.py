"""Đặt cạnh tranh duyệt. Hai cột trong mỗi cặp luôn là tranh rồi đến GLB."""

from export import labels
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from source import ART, OUT, WORK

paper = "#f5f1eb"
ink = "#1b3035"
jade = "#28665e"
studio = "#cdbfbe"
skins = ["den", "trang"]
titles = [
    "Ngồi nghiêng đầu",
    "Bung cánh",
    "Bước đi",
    "Rình",
    "Ngủ ôm đuôi",
    "Bám mép",
    "Bình thản",
    "Tò mò",
    "Rình",
    "Ngờ vực",
    "Cười gượng",
    "Vui",
    "Buồn",
    "Dỗi liếc lại",
    "Được vuốt",
]
refs = ["ngoi", "bung-canh", "gap-canh", "3-rinh", "3-ngu", "3-bam-mep"]


def text(a, x, y, line, size=22, color=ink, bold=False):
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/lato/Lato-" + ("Bold" if bold else "Regular") + ".ttf", size
    )
    ImageDraw.Draw(a).text((x, y), line, font=font, fill=color, anchor="lm")


def write(a, name, quality=81):
    a.save(OUT / (name + ".jpg"), quality=quality, optimize=True)


def backdrop(im):
    bg = Image.new("RGB", im.size, studio)
    bg.paste(im, mask=im.getchannel("A"))
    return bg


def compare(portraits=False):
    start, rows = (6, 9) if portraits else (0, 6)
    w = 308 if portraits else 356
    h = 226 if portraits else 324
    stride = h + 53
    a = Image.new("RGB", (w * 4 + 60, 116 + stride * rows), paper)
    d = ImageDraw.Draw(a)
    d.rectangle((0, 0, a.width, 71), fill=ink)
    text(
        a,
        22,
        35,
        "RỒNG MÂY     /     " + ("Chín biểu cảm" if portraits else "Sáu dáng"),
        31,
        paper,
        True,
    )
    for j in [0, 1]:
        base = 20 + j * (w * 2 + 20)
        text(a, base, 100, "TRANH   ·   " + ["ĐEN", "TRẮNG"][j], 19, jade, True)
        text(a, base + w, 100, "3D", 19, jade, True)
    for r in range(rows):
        y = 122 + r * stride
        i = start + r
        text(a, 20, y + 21, f"{r + 1:02}    {titles[i]}", 23, ink, True)
        for j, skin in enumerate(skins):
            x = 20 + j * (w * 2 + 20)
            dragon = Image.open(WORK / f"{labels[i]}-{skin}.png").convert("RGBA")
            if portraits:
                ref = Image.open(ART / f"2-bieu-cam-{skin}.jpg")
                u = r % 3 * 512
                top = round((r // 3) * 1024 / 3)
                ref = ref.crop((u, top, u + 512, top + 341))
                dragon = backdrop(dragon)
                dragon = dragon.crop(
                    (0, round(dragon.height * 0.125), dragon.width, round(dragon.height * 0.863))
                )
            else:
                ref = Image.open(ART / (refs[r] + ".jpg"))
                offset = j * 768
                low = [148, 200, 150, 165, 142, 0][r]
                ref = ref.crop((offset, low, offset + 768, min(1024, low + 804)))
                dragon = backdrop(dragon)
            a.paste(ImageOps.pad(ref, (w, h), color=ref.getpixel((0, 0))), (x, y + 42))
            a.paste(ImageOps.pad(dragon, (w, h), color=studio), (x + w, y + 42))
    write(a, "bieu-cam" if portraits else "canh-tranh")


def history():
    # Bảng lịch sử giữ các ảnh thật của từng lần sửa, không mô phỏng bằng lưới cuối.
    crops = [
        (3, 2, 4),
        (3, 2, 4),
        (3, 2, 5),
        (3, 2, 3),
        (3, 2, 3),
        (3, 3, 5),
        (3, 3, 5),
        (3, 3, 5),
        (3, 2, 4),
        (3, 2, 4),
        (3, 2, 4),
        (3, 2, 4),
        (3, 2, 2),
        (3, 2, 2),
        (3, 2, 3),
        (3, 2, 0),
        (5, 2, 9),
        (4, 2, 7),
        (4, 2, 4),
        (4, 2, 4),
        (3, 2, 4),
        (3, 2, 1),
        (4, 6, 16),
        (3, 2, 3),
    ]
    a = Image.new("RGB", (1200, 2414), paper)
    text(a, 20, 36, "RỒNG MÂY     /     Những lần sửa lưới và tư thế", 30, ink, True)
    for i, (cols, rows, index) in enumerate(crops):
        path = WORK / f"v{i + 1}.jpg"
        if not path.exists() and (OUT / "hanh-trinh.jpg").exists():
            return
        im = Image.open(path)
        x, y = index % cols * im.width // cols, index // cols * im.height // rows
        cell = im.crop((x, y, x + im.width // cols, y + im.height // rows))
        cx, cy = i % 4 * 300 + 6, i // 4 * 332 + 74
        a.paste(cell.resize((288, 288), Image.Resampling.LANCZOS), (cx, cy))
        text(a, cx + 6, cy + 307, f"Vòng {i + 1:02d}", 20, jade, True)
    for i, step in enumerate([24, 25]):
        detail = Image.open(WORK / f"detail{step}.jpg")
        a.paste(detail.resize((588, 294), Image.Resampling.LANCZOS), (6 + i * 600, 2066))
        text(
            a,
            14 + i * 600,
            2382,
            ["Khe mí và cuống lá trước sửa", "Vòng 25   /   Sau sửa"][i],
            21,
            jade,
            True,
        )
    write(a, "hanh-trinh", 73)


def sprites():
    from poses import hug, sit
    from rig import build
    from studio import render

    parts = build()
    a = Image.new("RGB", (920, 660), paper)
    text(a, 20, 31, "Cỡ thật   /   96 và 40 điểm ảnh", 26, ink, True)
    for i, (bg, fg) in enumerate([("#ffffff", ink), ("#182036", paper), ("#ebe4da", "#665c56")]):
        y = i * 192 + 64
        ImageDraw.Draw(a).rectangle((0, y, a.width, y + 191), fill=bg)
        if i == 2:
            for line in range(7):
                text(
                    a,
                    4,
                    y + 16 + line * 26,
                    "Hôm nay trời có mây. Mình đi dạo một chút nhé.  " * 4,
                    18,
                    fg,
                )
        for j, s in enumerate(["black", "white"]):
            for k, (pose, angle) in enumerate([(sit, 12), (hug, 83)]):
                im = render(parts, pose, angle, 7, 384, s, small=True)
                alpha = im.getchannel("A")
                halo = Image.new("RGBA", im.size, "#b2e3ff" if not j else "#554342")
                halo.putalpha(alpha.filter(ImageFilter.MaxFilter(19)))
                halo.alpha_composite(im)
                halo = halo.crop(halo.getbbox())
                for h, x in [(96, 18), (40, 152)]:
                    small = halo.resize(
                        (round(halo.width * h / halo.height), h), Image.Resampling.LANCZOS
                    )
                    a.paste(small, (j * 460 + k * 230 + x, y + (192 - h) // 2), small)
                    small.save(WORK / f"{s}-{k}-{h}.png")
    write(a, "cap-nho", 83)


if __name__ == "__main__":
    compare()
    compare(True)
    history()
    sprites()
