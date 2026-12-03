"""GPU boşalınca tespit modelinin eğitimini uzatır; yalnız daha iyiyse panele koyar.

1) GPU başka bir işle doluyken bekler (kullanım ve bellek düşene kadar).
2) runs/rip_seg/weights/last.pt'den devam eğitimi (süre sınırlı).
3) Yeni en iyi modeli RipVIS doğrulama bölümünün tamamında ölçer; maske mAP50 mevcut modelden yüksekse
   models/rip_seg.pt'yi günceller (eskisi models/rip_seg_onceki.pt olarak saklanır), değilse dokunmaz.
4) Güncellendiyse eval_detect.py ve demo videolarını yeniden üretir.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOURS = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
SRC_RUN = sys.argv[1] if len(sys.argv) > 1 else "rip_seg"   # devam edilecek koşu
OUT_RUN = sys.argv[2] if len(sys.argv) > 2 else "rip_seg_ext"  # yeni koşu adı
DATA = sys.argv[4] if len(sys.argv) > 4 else "data/yolo640/ripvis.yaml"  # eğitim verisi (seyreltilmiş ya da tam)
LR0 = float(sys.argv[5]) if len(sys.argv) > 5 else None


def gpu():
    out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


def wait_free():
    calm = 0
    while calm < 4:  # art arda 4 ölçüm (~2 dk) boyunca GPU sakin olmalı
        util, mem = gpu()
        calm = calm + 1 if util < 30 and mem < 2500 else 0
        print(time.strftime("%H:%M"), "GPU", util, "%", mem, "MiB", "sakin" if calm else "dolu", flush=True)
        time.sleep(30)


def mask_map50(weights):
    from ultralytics import YOLO
    v = YOLO(str(weights)).val(data=str(ROOT / "data" / "yolo" / "ripvis_full.yaml"), imgsz=640, batch=8,
                               plots=False, verbose=False, project=str(ROOT / "runs"), name="val_ext", exist_ok=True)
    return float(v.seg.map50)


if __name__ == "__main__":
    wait_free()
    from ultralytics import YOLO
    print(time.strftime("%H:%M"), "eğitim başlıyor", flush=True)
    YOLO(str(ROOT / "runs" / SRC_RUN / "weights" / "best.pt")).train(
        data=str(ROOT / DATA), epochs=8, time=HOURS, batch=6, imgsz=640, workers=4,
        optimizer="AdamW", lr0=LR0 or (0.0005 if SRC_RUN != "rip_seg" else 0.002), lrf=0.1, cos_lr=True, warmup_epochs=0,
        patience=10, plots=False, project=str(ROOT / "runs"), name=OUT_RUN, exist_ok=True)
    new = ROOT / "runs" / OUT_RUN / "weights" / "best.pt"
    old_score = json.load(open(ROOT / "data" / "eval_detect.json", encoding="utf-8"))["kare"]["mask_mAP50"]
    new_score = mask_map50(new)
    print(f"maske mAP50: mevcut {old_score:.3f} | yeni {new_score:.3f}", flush=True)
    if new_score <= old_score:
        print("Yeni model daha iyi değil; panel modeli değişmedi.")
        sys.exit(0)
    shutil.copy(ROOT / "models" / "rip_seg.pt", ROOT / "models" / "rip_seg_onceki.pt")
    shutil.copy(new, ROOT / "models" / "rip_seg.pt")
    print("Panel modeli güncellendi; değerlendirme yeniden koşuluyor.", flush=True)
    py = sys.executable
    subprocess.run([py, str(ROOT / "src" / "eval_detect.py")], cwd=ROOT, check=True)
    shots = {"026": ("data/demo/RipVIS-026.mp4", "9"), "test_132": ("data/eval_videos/test_RipVIS-132.mp4", "8"),
             "test_048": ("data/demo/test_RipVIS-048.mp4", "8")}
    for name, (v, dur) in shots.items():
        subprocess.run([py, str(ROOT / "src" / "make_demo_video.py"), v, "0", dur], cwd=ROOT, check=True)
        shutil.copy(ROOT / "poster" / "demo_shot.jpg", ROOT / "poster" / f"demo_shot_{name}.jpg")
    shutil.copy(ROOT / "poster" / "demo_shot_test_048.jpg", ROOT / "poster" / "demo_shot.jpg")  # posterin ana görseli
    print("BİTTİ", flush=True)
