"""Uç cihaz (Raspberry Pi 5) için küçük model: YOLO11n-seg'i RipVIS tam eğitim verisiyle eğitir, ölçer.

1) Eğitim: models/yolo11n-seg.pt'den, tam eğitim verisi (18.389 kare), süre sınırlı.
2) Doğruluk: RipVIS doğrulama bölümünün tamamında maske mAP50 (büyük modelle aynı ölçüm).
3) Hız: ONNX'e aktarılır; laptop CPU'sunda PyTorch ve ONNX ile kare/sn (Pi 5 için vekil ölçüm, Pi'nin kendisi değil).
Çıktı: models/rip_seg_n.pt, models/rip_seg_n.onnx, data/small_model.json
"""
import json
import shutil
import sys
import time
from pathlib import Path

import cv2
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "yolo" / "ripvis_full.yaml"
HOURS = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0


def fps(model, imgsz, imgs):
    model.predict(imgs[0], imgsz=imgsz, device="cpu", verbose=False)
    t = time.perf_counter()
    for f in imgs:
        model.predict(f, imgsz=imgsz, device="cpu", conf=0.25, verbose=False, retina_masks=True)
    return round(len(imgs) / (time.perf_counter() - t), 1)


if __name__ == "__main__":
    YOLO(str(ROOT / "models" / "yolo11n-seg.pt")).train(
        data=str(DATA), epochs=30, time=HOURS, batch=16, imgsz=640, workers=4, patience=10,
        optimizer="AdamW", lr0=0.002, cos_lr=True, plots=False, project=str(ROOT / "runs"), name="rip_seg_n", exist_ok=True)
    best = ROOT / "runs" / "rip_seg_n" / "weights" / "best.pt"
    shutil.copy(best, ROOT / "models" / "rip_seg_n.pt")

    v = YOLO(str(best)).val(data=str(DATA), imgsz=640, batch=8, plots=False, verbose=False,
                            project=str(ROOT / "runs"), name="val_n", exist_ok=True)
    res = {"mask_mAP50": round(float(v.seg.map50), 3), "mask_mAP50_95": round(float(v.seg.map), 3),
           "mask_P": round(float(v.seg.mp), 3), "mask_R": round(float(v.seg.mr), 3)}

    onnx = YOLO(str(best)).export(format="onnx", imgsz=640, simplify=True)
    shutil.copy(onnx, ROOT / "models" / "rip_seg_n.onnx")

    cap = cv2.VideoCapture(str(ROOT / "data" / "demo" / "test_RipVIS-048.mp4"))
    imgs = []
    for _ in range(40):
        ok, f = cap.read()
        if ok:
            imgs.append(cv2.resize(f, (960, 540)))


    res["cpu_fps"] = {"n_pytorch_640": fps(YOLO(str(best)), 640, imgs), "n_onnx_640": fps(YOLO(str(ROOT / "models" / "rip_seg_n.onnx"), task="segment"), 640, imgs),
                      "n_pytorch_480": fps(YOLO(str(best)), 480, imgs), "s_pytorch_640": fps(YOLO(str(ROOT / "models" / "rip_seg.pt")), 640, imgs)}
    res["not"] = "Laptop CPU ölçümü; Raspberry Pi 5 bunun birkaç kat yavaşı olabilir, Pi'de ayrıca ölçülecek."
    json.dump(res, open(ROOT / "data" / "small_model.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(res, ensure_ascii=False, indent=1))
