"""Bước 1: tách nền từng con rồng khỏi tranh đã duyệt, ghi alpha thô.

Chạy bằng venv có torch và BiRefNet (MIT) sẵn trên máy, không gửi tranh đi đâu:
    cd <thư mục tranh-ra-3d> && venv/bin/python <repo>/art/roi/cut.py <repo> <thư mục ra> [tên...]
"""
import sys

import cv2
import numpy as np
import torch
from transformers import AutoModelForImageSegmentation

SIDE = 1280
# tên: (tệp trong art/phac-thao/vong-2, x0, y0, x1, y1)
CROPS = {
    "sit-black": ("ngoi.jpg", 6, 120, 782, 872), "sit-white": ("ngoi.jpg", 770, 130, 1530, 880),
    "sleep-black": ("3-ngu.jpg", 20, 230, 750, 810), "sleep-white": ("3-ngu.jpg", 768, 230, 1512, 810),
    "fly-black": ("bung-canh.jpg", 40, 225, 752, 865), "fly-white": ("bung-canh.jpg", 776, 225, 1484, 868),
    "walk-black": ("gap-canh.jpg", 14, 225, 790, 820), "walk-white": ("gap-canh.jpg", 755, 225, 1525, 830),
    "cling-black": ("3-bam-mep.jpg", 365, 150, 775, 752), "cling-white": ("3-bam-mep.jpg", 1205, 110, 1485, 530),
}


def main():
    repo, out = sys.argv[1], sys.argv[2]
    net = AutoModelForImageSegmentation.from_pretrained("weights/BiRefNet", trust_remote_code=True).eval().float()
    torch.set_num_threads(12)
    mean = torch.tensor([.485, .456, .406])[:, None, None]
    std = torch.tensor([.229, .224, .225])[:, None, None]
    # Mỗi lần chạy vài tên thì đỡ tốn RAM hơn chạy cả bộ một lượt.
    for name in sys.argv[3:] or CROPS:
        f, x0, y0, x1, y1 = CROPS[name]
        img = cv2.imread(f"{repo}/art/phac-thao/vong-2/{f}")[y0:y1, x0:x1]
        h, w = img.shape[:2]
        side = max(h, w)
        pad = cv2.copyMakeBorder(img, 0, side - h, 0, side - w, cv2.BORDER_REPLICATE)
        x = cv2.resize(pad, (SIDE, SIDE), interpolation=cv2.INTER_CUBIC)[..., ::-1].copy()
        x = torch.from_numpy(x).permute(2, 0, 1).float() / 255
        with torch.no_grad():
            y = net(((x - mean) / std)[None])[-1].sigmoid()[0, 0].numpy()
        a = cv2.resize(y, (side, side), interpolation=cv2.INTER_AREA)[:h, :w]
        cv2.imwrite(f"{out}/{name}-rgb.png", img)
        cv2.imwrite(f"{out}/{name}-a.png", (np.clip(a, 0, 1) * 255).round().astype(np.uint8))
        print(name, w, h, int((a > .5).sum()), flush=True)


if __name__ == "__main__":
    main()
