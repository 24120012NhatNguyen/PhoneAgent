"""TripoSG (MIT) một ảnh -> lưới thô. Dùng: chay_triposg.py tên_ảnh:hạt[,hạt] ...   (ảnh RGBA ở in/). Chạy từ thư mục tranh-ra-3d."""
import sys, time, json, resource, numpy as np, torch, trimesh
from PIL import Image
sys.path.insert(0, "src/TripoSG")
from triposg.pipelines.pipeline_triposg import TripoSGPipeline

def vuong_nen_trang(path, pad=0.1):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox())
    side = int(max(im.size) * (1 + 2 * pad))
    out = Image.new("RGBA", (side, side), (255, 255, 255, 255))
    out.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    return out.convert("RGB")

pipe = TripoSGPipeline.from_pretrained("weights/TripoSG").to("cuda", torch.float16)
for spec in sys.argv[1:]:
    name, seeds = spec.split(":")
    img = vuong_nen_trang(f"in/{name}.png")
    for seed in map(int, seeds.split(",")):
        torch.cuda.reset_peak_memory_stats(); t = time.time()
        with torch.no_grad():
            v, f = pipe(image=img, generator=torch.Generator("cuda").manual_seed(seed), num_inference_steps=50, guidance_scale=7.0).samples[0]
        m = trimesh.Trimesh(v.astype(np.float32), np.ascontiguousarray(f))
        tag = f"triposg_{name}_s{seed}"
        m.export(f"out/{tag}.glb")
        info = dict(tag=tag, giay=round(time.time() - t, 1), gpu_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2),
                    ram_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2), tam_giac=len(m.faces))
        print(json.dumps(info), flush=True)
        with open("log/so-do.jsonl", "a") as fh: fh.write(json.dumps(info) + "\n")
