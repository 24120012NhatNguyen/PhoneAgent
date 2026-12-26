"""Cắt từng góc từ tranh đã duyệt và tách nền. Chạy từ thư mục tranh-ra-3d. Dùng: python cat_nen.py <thư mục tranh vòng 2> <thư mục ra>"""
import sys, numpy as np, cv2, torch
from transformers import AutoModelForImageSegmentation

CROPS = {  # tên: (file, x0, y0, x1, y1)
    "truoc": ("1-bon-huong-trang.jpg", 95, 40, 520, 465),
    "ngang": ("1-bon-huong-trang.jpg", 600, 40, 1500, 465),
    "sau":   ("1-bon-huong-trang.jpg", 95, 500, 520, 1010),
    "tren":  ("1-bon-huong-trang.jpg", 600, 550, 1500, 905),
    "buoc":  ("gap-canh.jpg", 755, 230, 1530, 830),
    "ngoi":  ("ngoi.jpg", 775, 140, 1530, 875),
    "mo-truoc": ("1-mo-canh-trang.jpg", 110, 5, 1430, 400),
    "mo-sau":   ("1-mo-canh-trang.jpg", 165, 405, 1370, 1020),
}

def mo_hinh():
    """BiRefNet (MIT, ZhengPeng7/BiRefNet ee8863f3): tách được cả con trắng trên nền hồng nhạt."""
    m = AutoModelForImageSegmentation.from_pretrained("weights/BiRefNet", trust_remote_code=True)
    return m.to("cuda").eval().float()

@torch.no_grad()
def tach(net, img):
    h, w = img.shape[:2]
    x = cv2.resize(img, (1024, 1024), interpolation=cv2.INTER_CUBIC)[..., ::-1].copy()
    x = torch.from_numpy(x).permute(2, 0, 1).float() / 255
    mean, std = torch.tensor([.485, .456, .406])[:, None, None], torch.tensor([.229, .224, .225])[:, None, None]
    y = net(((x - mean) / std)[None].cuda())[-1].sigmoid()[0, 0].cpu().numpy()
    a = cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)
    return (np.clip((a - 0.05) / 0.9, 0, 1) * 255).astype(np.uint8)

if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    net = mo_hinh()
    for name, (f, x0, y0, x1, y1) in CROPS.items():
        img = cv2.imread(f"{src}/{f}")[y0:y1, x0:x1]
        a = tach(net, img)
        cv2.imwrite(f"{out}/{name}.png", np.dstack([img, a]))
        print(name, img.shape[1], img.shape[0], int((a > 127).sum()))
