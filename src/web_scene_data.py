"""Proje sayfasının teknik çizim sahnesi için modelin gerçek çıktısını JSON'a döker.

Panelle aynı ayar: ~15 kare/sn, conf 0,25, 45 karelik (3 sn) oylama, oran 0,6.
Video iki kez döndürülür; ikinci turda oylama geçmişi dolu olduğu için sayfadaki döngüde her karenin oylanmış maskesi var.
Çıktı: web/scene_048.json (kare başına ham ve oylanmış kontur, güven, oy sayısı, akış okları; koordinatlar 0-1).
"""
import json
from collections import deque
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "data/demo/test_RipVIS-048.mp4", ROOT / "web/scene_048.json"
WIN, RATIO = 45, 0.6

cap, frames = cv2.VideoCapture(str(SRC)), []
while (ok := cap.read())[0]:
    frames.append(ok[1])
frames = frames[::2]
h, w = frames[0].shape[:2]
model = YOLO(str(ROOT / "models/rip_seg.pt"))


def polys(mask, eps):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = [cv2.approxPolyDP(c, eps, True)[:, 0] for c in cs if cv2.contourArea(c) > 0.002 * mask.size]
    sx, sy = 1 / mask.shape[1], 1 / mask.shape[0]
    return [[[round(float(x) * sx, 4), round(float(y) * sy, 4)] for x, y in c] for c in cs]


hist, prev, out = deque(maxlen=WIN), None, []
for lap in range(2):
    for f in frames:
        r = model.predict(f, conf=0.25, imgsz=640, device=0, verbose=False, retina_masks=True)[0]
        m = np.zeros((h, w), np.uint8)
        if r.masks is not None and len(r.masks.data):
            m = cv2.resize((r.masks.data.cpu().numpy() > 0.5).any(0).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
        conf = float(r.boxes.conf.max()) if r.boxes is not None and len(r.boxes) else 0.0
        small = cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST)
        hist.append(small)
        voted = (np.sum(hist, 0) >= RATIO * WIN).astype(np.uint8) if len(hist) == WIN else np.zeros_like(small)
        gray = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (480, 270), interpolation=cv2.INTER_AREA)
        arrows = []
        if prev is not None:
            flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            for y in range(20, h, 40):
                for x in range(20, w, 40):
                    if m[y, x]:
                        dx, dy = flow[y * 270 // h, x * 480 // w]
                        arrows.append([round(x / w, 4), round(y / h, 4), round(float(dx) / 480, 4), round(float(dy) / 270, 4)])
        prev = gray
        if lap == 1:
            out.append({"raw": polys(m, 4.0), "voted": polys(voted, 1.0), "conf": round(conf, 2),
                        "votes": int(sum(bool(s.any()) for s in hist)), "flow": arrows})

json.dump({"fps": 29.97 / 2, "w": w, "h": h, "window": WIN, "frames": out}, open(OUT, "w"), separators=(",", ":"))
print(OUT, len(out), "kare,", OUT.stat().st_size // 1024, "KB; uyarılı kare:", sum(bool(o["voted"]) for o in out))
