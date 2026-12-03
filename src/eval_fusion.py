"""Füzyon eşiklerinin (tehlikeye göre kamera güven eşiği 0,15 / 0,25 / 0,35) etkisi: karar doğrulama videolarında, rapor test videolarında.
Bu sabit eşiklerin duyarlılık testidir; gerçek hava + video füzyonu (o saatin tehlikesiyle) sahada ölçülecek.

Model her videodan bir kez conf=0,15 ile geçer; kare başına "en yüksek güven" haritası saklanır, sonra her eşikte
aynı 3 sn oylama kuralı (eval_detect.alerts) uygulanır. Görüntü kalitesi kontrolü detect.RipDetector ile aynı.
Çıktı: data/eval_fusion.json (yakalama, ilk uyarı, yanlış alarm başlangıcı ve alarmda geçen süre oranı).
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

sys.path.insert(0, str(Path(__file__).parent))
from eval_detect import DEMO, EVAL, MAX_S, STEP, WIDTH, WEIGHTS, run, summarize

ROOT = Path(__file__).resolve().parents[1]
model = YOLO(str(WEIGHTS))
maps = {}
videos = [("val_" + p.stem, p) for p in sorted(DEMO.glob("*.mp4")) if not p.stem.startswith("test_")]
videos += [(p.stem, p) for p in sorted(EVAL.glob("*.mp4"))]
for key, p in videos:
    cap = cv2.VideoCapture(str(p))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    seq, i = [], 0
    while i < MAX_S * fps:
        ok, f = cap.read()
        if not ok:
            break
        if i % STEP == 0:
            h, w = f.shape[:2]
            f = cv2.resize(f, (WIDTH, int(h * WIDTH / w)))
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            if g.mean() < 40 or g.std() < 12:
                seq.append(None)
            else:
                H, W = f.shape[:2]
                cm = np.zeros((H // 4, W // 4), np.float32)
                r = model.predict(f, conf=0.15, imgsz=640, device=0, verbose=False, retina_masks=True)[0]
                if r.masks is not None:
                    for m, c in zip(r.masks.data.cpu().numpy() > 0.5, r.boxes.conf.cpu().numpy()):
                        small = cv2.resize(m.astype(np.uint8), (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
                        cm = np.maximum(cm, small * float(c))
                seq.append(cm)
        i += 1
    cap.release()
    maps[key] = (seq, STEP / fps)
    print("işlendi", key, len(seq), flush=True)

res = {}
for t in (0.15, 0.25, 0.35):
    out = {k: run([None if m is None else (m >= t).astype(np.uint8) for m in seq], dt, 45) for k, (seq, dt) in maps.items()}
    def share(prefix):
        nr = [r for k, r in out.items() if k.startswith(prefix) and "NR" in k]
        return round(sum(r["uyari_orani"] * r["sure_s"] for r in nr) / max(1e-9, sum(r["sure_s"] for r in nr)), 3)
    res[f"esik_{t:.2f}"] = {"val": summarize(out, "val_"), "test": summarize(out, "test_"), "videolar": out,
                            "alarmda_sure_orani_akintisiz": {"val": share("val_"), "test": share("test_")}}
    print(t, "VAL", res[f"esik_{t:.2f}"]["val"], "| TEST", res[f"esik_{t:.2f}"]["test"], res[f"esik_{t:.2f}"]["alarmda_sure_orani_akintisiz"], flush=True)
json.dump(res, open(ROOT / "data" / "eval_fusion.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
