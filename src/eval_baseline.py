"""Klasik taban çizgisi: yapay zekâsız optik akış kuralı, YOLO ile aynı videolarda ve aynı oylama kuralıyla.
Kural (önceden yazıldı): Farnebäck optik akışında açığa akış = görüntüde yukarı yön; piksel maskesi -dy > tau.
tau {0,5, 1, 2, 3} piksel/kare (960 px genişlik, 15 kare/sn) yalnız doğrulama (val) videolarında seçilir, test yalnız raporlanır.
Aynı 3 sn pencere (45 kare), %60 oylama, en az %0,2 alan ve aynı görüntü kalitesi kapısı (eval_detect.py).
Sonuç: data/eval_baseline.json
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from eval_detect import DEMO, EVAL, MAX_S, ROOT, STEP, WIDTH, run, summarize

TAUS, FLOW_W, WINDOW = (0.5, 1.0, 2.0, 3.0), 320, 45


def masks_of(path):
    """Her işlenen kare için her tau'nun maskesi; akış 320 px'de hesaplanır, hız 960 px ölçeğine çevrilir."""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    out, prev, i = {t: [] for t in TAUS}, None, 0
    while i < MAX_S * fps:
        ok, frame = cap.read()
        if not ok:
            break
        if i % STEP == 0:
            h, w = frame.shape[:2]
            gray = cv2.cvtColor(cv2.resize(frame, (WIDTH, int(h * WIDTH / w))), cv2.COLOR_BGR2GRAY)
            if not (gray.mean() >= 40.0 and gray.std() >= 12.0):
                prev = None
                for t in TAUS:
                    out[t].append(None)
            else:
                small = cv2.resize(gray, (FLOW_W, int(gray.shape[0] * FLOW_W / WIDTH)))
                up = np.zeros(small.shape, np.float32) if prev is None else \
                    -cv2.calcOpticalFlowFarneback(prev, small, None, 0.5, 3, 15, 3, 5, 1.2, 0)[..., 1] * (WIDTH / FLOW_W)
                for t in TAUS:
                    out[t].append(up > t)
                prev = small
        i += 1
    cap.release()
    return out, STEP / fps


if __name__ == "__main__":
    videos = [("val_" + p.stem, p) for p in sorted(DEMO.glob("*.mp4")) if not p.stem.startswith("test_")]
    videos += [(p.stem, p) for p in sorted(EVAL.glob("*.mp4"))]
    per = {t: {} for t in TAUS}
    for key, p in videos:
        m, dt = masks_of(p)
        for t in TAUS:
            per[t][key] = run(m[t], dt, WINDOW)
        print("işlendi", key, flush=True)
    res = {f"tau_{t}": {"videolar": per[t], "val": summarize(per[t], "val_"), "test": summarize(per[t], "test_")} for t in TAUS}
    for k, r in res.items():
        print(k, "VAL", r["val"], "| TEST", r["test"], flush=True)
    best = max(TAUS, key=lambda t: (res[f"tau_{t}"]["val"]["yakalanan"], -(res[f"tau_{t}"]["val"]["yanlis_alarm_saatte"] or 0),
                                    -(res[f"tau_{t}"]["val"]["akintisiz_uyari_orani"] or 0)))
    res["secilen"] = f"tau_{best}"
    yolo = json.load(open(ROOT / "data" / "eval_detect.json", encoding="utf-8"))["oylama_3sn"]
    res["karsilastirma_yolo_3sn"] = {"val": yolo["val"], "test": yolo["test"]}
    print("Seçilen (val):", res["secilen"], "| TEST:", res[res["secilen"]]["test"], "| YOLO TEST:", yolo["test"])
    json.dump(res, open(ROOT / "data" / "eval_baseline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
