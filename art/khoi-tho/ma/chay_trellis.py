"""TRELLIS-image-large (MIT) nhiều ảnh -> lưới thô. Dùng: chay_trellis.py nhãn=ảnh+ảnh+...:chế_độ:hạt[,hạt] ...
chế_độ: stochastic | multidiffusion. Một ảnh thì dùng 'mot'. Chạy từ thư mục tranh-ra-3d."""
import os, sys, time, json, resource
os.environ.update(ATTN_BACKEND="xformers", SPCONV_ALGO="native", TORCH_HOME=os.path.abspath("weights/torch"), HF_HUB_OFFLINE="1", XFORMERS_DISABLED="1")  # DINOv2 chạy float32, xformers không có nhân float32 cho dòng RTX 50
sys.path[:0] = [os.path.abspath("tool/stub"), os.path.abspath("src/TRELLIS")]
import numpy as np, torch, trimesh
from PIL import Image
from trellis.pipelines import TrellisImageTo3DPipeline

pipe = TrellisImageTo3DPipeline.from_pretrained("weights/TRELLIS")
pipe.cuda()
for spec in sys.argv[1:]:
    head, mode, seeds = spec.split(":")
    label, names = head.split("=")
    imgs = [Image.open(f"in/{n}.png").convert("RGBA") for n in names.split("+")]
    for seed in map(int, seeds.split(",")):
        torch.cuda.reset_peak_memory_stats(); t = time.time()
        kw = dict(seed=seed, formats=["mesh"],
                  sparse_structure_sampler_params={"steps": 25, "cfg_strength": 7.5},
                  slat_sampler_params={"steps": 25, "cfg_strength": 3.0})
        res = pipe.run(imgs[0], **kw) if mode == "mot" else pipe.run_multi_image(imgs, mode=mode, **kw)
        r = res["mesh"][0]
        v = r.vertices.float().cpu().numpy() @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], np.float32)  # Z lên → Y lên
        m = trimesh.Trimesh(v, r.faces.cpu().numpy())
        tag = f"trellis_{label}_s{seed}"
        m.export(f"out/{tag}.glb")
        info = dict(tag=tag, giay=round(time.time() - t, 1), gpu_gb=round(torch.cuda.max_memory_allocated() / 2**30, 2),
                    ram_gb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2), tam_giac=len(m.faces))
        print(json.dumps(info), flush=True)
        with open("log/so-do.jsonl", "a") as fh: fh.write(json.dumps(info) + "\n")
