"""Ghép ảnh trong Python hệ thống có Pillow, nhận mô tả cảnh từ so_sanh.py."""
from functools import lru_cache
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

PAPER = "#FBF5E9"
INK = "#19373B"
TEAL = "#106F66"
RULE = "#E4DCCC"
TURN = 180


@lru_cache(None)
def font(size, bold):
    return ImageFont.truetype("Lato-Heavy.ttf" if bold else "Lato-Regular.ttf", size)


def text(draw, x, y, value, size, color=INK, bold=True, limit=None):
    while limit and draw.textlength(value, font(size, bold)) > limit and size > 10:
        size -= 1
    draw.text((x, y), value, font=font(size, bold), anchor="mm", fill=color)


def read(model, key):
    with Image.open(Path(model["folder"]) / (key+".png")) as source:
        image = source.convert("RGBA")
    left, top, right, bottom = image.getbbox()
    if min(left, top, image.width-right, image.height-bottom) < 2:
        raise ValueError(f"Chạm mép: {model['folder']}/{key}")
    return image


def paste(canvas, image, x, y, size, outline=False):
    if outline:
        mask = image.getchannel("A").resize((240, 240)).filter(ImageFilter.MaxFilter(7))
        edge = Image.new("RGBA", image.size, INK)
        edge.putalpha(mask.resize(image.size))
        edge.alpha_composite(image)
        image = Image.new("RGBA", image.size, PAPER)
        image.putalpha(mask.filter(ImageFilter.MaxFilter(5)).resize(image.size))
        image.alpha_composite(edge)
    tile = image.resize((size, size), Image.Resampling.LANCZOS)
    canvas.paste(tile, (x-size//2, y-size//2), tile)


def sheet(models, work):
    cell = 540
    width = cell*len(models)
    canvas = Image.new("RGB", (width, 1660), PAPER)
    draw = ImageDraw.Draw(canvas)
    for i, (label, model) in enumerate(models.items()):
        x = i*cell + cell//2
        text(draw, x, 54, label, 62, TEAL)
        if i:
            draw.line((i*cell, 24, i*cell, 1630), RULE, 2)
        for j, title in enumerate(("GÓC  ¾", "CHÍNH DIỆN", "NHÌN NGANG")):
            y = 100+j*396
            draw.line((x-240, y, x+240, y), RULE, 2)
            text(draw, x, y+24, title, 20, TEAL)
            image = read(model, f"view{j}")
            paste(canvas, image, x, y+216, 420)
        image = read(model, "view0")
        for j, bg in enumerate(("white", "#17212C", "#F3EFE6")):
            cx = x + (j-1)*156
            draw.rounded_rectangle((cx-74, 1304, cx+74, 1578), 15, bg, RULE)
            if j == 2:
                for k in (0, 1, 2, 3, 4, 5, 8, 9, 10, 11):
                    value = ("Mây lững lờ trôi", "qua những mái", "nhà trong nắng")[k%3]
                    text(draw, cx, 1324+k*18, value, 16, INK, False)
            color = "white" if j == 1 else INK
            for cy, size in [(1370, 96), (1512, 40)]:
                paste(canvas, image, cx, cy, size, True)
                draw.rounded_rectangle((cx-35, cy+size//2+5, cx+35, cy+size//2+31), 8, bg)
                text(draw, cx, cy+size//2+18, f"{size} dp", 17, color)
            text(draw, cx, 1610, ("Trắng", "Tối", "Chữ")[j], 21)
    canvas.save(work/"ba-con.jpg", quality=96, subsampling=0)


def timeline(models):
    for i in range(TURN):
        yield [(f"turn{i}", "Xoay một vòng") for _ in models]
    lists = [m["clips"] for m in models.values()]
    for j in range(max(map(len, lists))):
        count = max(clips[j]["count"] for clips in lists if j < len(clips))
        for i in range(count):
            row = []
            for clips in lists:
                length = clips[j]["count"] if j < len(clips) else 0
                idx = j if i < length else 0
                clip = clips[idx]
                frame = i if i < length else (i - length) % clip["count"]
                row.append((f"{idx}-{frame}", clip["title"]))
            yield row


def frame(models, row, width):
    cell = width // len(models)
    canvas = Image.new("RGB", (width, cell+144), PAPER)
    draw = ImageDraw.Draw(canvas)
    for i, ((label, model), (key, title)) in enumerate(zip(models.items(), row)):
        x = cell*i+cell//2
        if i:
            draw.line((cell*i, 26, cell*i, cell+118), RULE, 2)
        text(draw, x, 52, label, 52, TEAL)
        paste(canvas, read(model, key), x, 78+cell//2, cell)
        text(draw, x, cell+95, title, 26, limit=cell-24)
    return canvas


def video(models, rows, width, path):
    size = f"{width}x{width//len(models)+144}"
    cmd = ["ffmpeg", "-loglevel", "error", "-filter_threads", "1", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", size, "-r", "30", "-i", "-", "-c:v", "libx264",
           "-threads", "4", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for row in rows:
            proc.stdin.write(frame(models, row, width).tobytes())
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)


def main():
    models = json.load(sys.stdin)
    work, output = map(Path, sys.argv[1:])
    sheet(models, work)
    rows = list(timeline(models))
    video(models, rows, 1080, work/"ba-con.mp4")
    for i, label in enumerate(models):
        video({label: models[label]}, [[row[i]] for row in rows], 720, work/f"{label}.mp4")
    # Nén cả vòng xoay và mọi màn diễn vào chín giây.
    preview = work/"ba-con.webp"
    for width in (720, 540, 360):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-threads", "2", "-i", work/"ba-con.mp4",
                        "-filter_threads", "1", "-vf", f"setpts=270/{len(rows)}*PTS,fps=15,scale={width}:-2",
                        "-c:v", "libwebp_anim", "-threads", "2", "-quality", "76", "-loop", "0", preview],
                       check=True)
        if preview.stat().st_size < 6_000_000:
            break
    else:
        raise ValueError("WebP vượt 6 MB")
    output.mkdir(parents=True, exist_ok=True)
    for path in work.glob("ba-con.*"):
        shutil.copyfile(path, output/path.name)
    for label in models:
        shutil.copyfile(work/f"{label}.mp4", output/f"{label}.mp4")


if __name__ == "__main__":
    main()
