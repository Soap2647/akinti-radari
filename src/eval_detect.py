"""Tespit modelini cankurtaran gözüyle değerlendirir (eğitimde hiç kullanılmamış RipVIS doğrulama ve test videoları;
test videolarının kare etiketi açık değil ama adındaki "NR" akıntı olmadığını söylüyor).

1) Kare düzeyi: RipVIS doğrulama bölümünün tamamında (4.349 kare) maske mAP50, kesinlik, duyarlılık.
2) Olay düzeyi, video başına (ilk MAX_S saniye, her STEP'inci kare):
   - akıntılı videolarda ilk uyarıya kadar geçen süre ve uyarının açık kaldığı süre oranı,
   - akıntısız (NR) videolarda yanlış alarm sayısı (kapalıdan açığa geçiş) ve saatlik orana çevrimi,
   - zamansal oylama açık (15 kare penceresi) / kapalı (tek kare) karşılaştırması.
3) Hız: laptop GPU ve CPU'da işlenen kare/sn.
Sonuç: data/eval_detect.json
"""
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from detect import RipDetector

ROOT = Path(__file__).resolve().parents[1]
WEIGHTS = ROOT / "models" / "rip_seg.pt"
DEMO = ROOT / "data" / "demo"
EVAL = ROOT / "data" / "eval_videos"  # val_ ve test_ önekli, eğitimde kullanılmamış videolar
STEP, MAX_S, WIDTH = 2, 120, 960


def masks_of(path, det):
    """Videoyu bir kez modelden geçirir; her işlenen karenin (küçültülmüş) maskesini döndürür."""
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    det.history.clear()
    det.prev_gray = None
    masks, i = [], 0
    while i < MAX_S * fps:
        ok, frame = cap.read()
        if not ok:
            break
        if i % STEP == 0:
            h, w = frame.shape[:2]
            frame = cv2.resize(frame, (WIDTH, int(h * WIDTH / w)))
            _, info = det.process(frame)
            masks.append(det.history[-1].copy() if info["quality_ok"] else None)
        i += 1
    cap.release()
    return masks, STEP / fps


def alerts(masks, window, ratio=0.6, min_area=0.002):
    """detect.RipDetector ile aynı zamansal oylama kuralı, kaydedilmiş maskeler üzerinde."""
    out, hist = [], []
    for m in masks:
        if m is None:  # görüntü kalitesi düşük: ölçüm yok, alarm yok
            out.append(False)
            continue
        hist = (hist + [m])[-window:]
        if len(hist) < window:
            out.append(False)
            continue
        voted = np.sum(hist, axis=0) >= (ratio if window > 1 else 1.0) * window
        out.append(bool(voted.sum() > min_area * voted.size))
    return np.array(out, bool)


def run(masks, dt, window):
    a = alerts(masks, window)
    first = float(np.argmax(a) * dt) if a.any() else None
    onsets = int(np.sum(a[1:] & ~a[:-1]) + (a[0] if len(a) else 0))
    return {"sure_s": round(len(a) * dt, 1), "ilk_uyari_s": first, "uyari_orani": round(float(a.mean()), 3) if len(a) else 0.0,
            "alarm_baslangici": onsets}


def summarize(out, prefix):
    rip = [r for k, r in out.items() if k.startswith(prefix) and "NR" not in k]
    nr = [r for k, r in out.items() if k.startswith(prefix) and "NR" in k]
    hours = sum(r["sure_s"] for r in nr) / 3600
    caught = [r["ilk_uyari_s"] for r in rip if r["ilk_uyari_s"] is not None]
    return {"akintili_video": len(rip), "yakalanan": len(caught),
            "ilk_uyari_medyan_s": round(float(np.median(caught)), 1) if caught else None,
            "akintisiz_video": len(nr), "akintisiz_sure_dk": round(hours * 60, 1),
            "yanlis_alarm": sum(r["alarm_baslangici"] for r in nr),
            "yanlis_alarm_saatte": round(sum(r["alarm_baslangici"] for r in nr) / hours, 1) if hours else None,
            "akintisiz_uyari_orani": round(float(np.mean([r["uyari_orani"] for r in nr])), 3) if nr else None}


def speed(device, frames=60):
    det = RipDetector(str(WEIGHTS), device=device)
    cap = cv2.VideoCapture(str(next(DEMO.glob("RipVIS-0*.mp4"))))
    imgs = []
    for _ in range(frames):
        ok, f = cap.read()
        if not ok:
            break
        h, w = f.shape[:2]
        imgs.append(cv2.resize(f, (WIDTH, int(h * WIDTH / w))))
    det.process(imgs[0])
    t = time.perf_counter()
    for f in imgs:
        det.process(f)
    return round(len(imgs) / (time.perf_counter() - t), 1)


if __name__ == "__main__":
    from ultralytics import YOLO
    res = {}
    full = ROOT / "data" / "yolo" / "ripvis_full.yaml"
    full.write_text(f"path: {(ROOT / 'data' / 'yolo').as_posix()}\ntrain: images/train\nval: images/val\nnames:\n  0: rip\n",
                    encoding="utf-8")
    v = YOLO(str(WEIGHTS)).val(data=str(full), imgsz=640, batch=8, plots=False, verbose=False,
                               project=str(ROOT / "runs"), name="val_full", exist_ok=True)
    res["kare"] = {"mask_mAP50": round(float(v.seg.map50), 3), "mask_mAP50_95": round(float(v.seg.map), 3),
                   "mask_P": round(float(v.seg.mp), 3), "mask_R": round(float(v.seg.mr), 3)}
    print("Kare düzeyi:", res["kare"])

    # Oylama penceresi seçimi: yalnız val videolarında (önceden yazılan kural); rapor test videolarında.
    videos = [("val_" + p.stem, p) for p in sorted(DEMO.glob("*.mp4")) if not p.stem.startswith("test_")]  # demo klasörüne kopyalanan test videoları val sayılmaz
    videos += [(p.stem, p) for p in sorted(EVAL.glob("*.mp4"))]
    variants = {"oylama_kapali": 1, "oylama_1sn": 15, "oylama_2sn": 30, "oylama_3sn": 45}
    det = RipDetector(str(WEIGHTS), vote_window=1, vote_ratio=1.0)
    cache = {}
    for key, p in videos:
        cache[key] = masks_of(p, det)
        print("işlendi", key, len(cache[key][0]), "kare", flush=True)
    for name, window in variants.items():
        out = {key: run(*cache[key], window) for key, _ in videos}
        res[name] = {"videolar": out, "val": summarize(out, "val_"), "test": summarize(out, "test_")}
        print(name, "VAL", res[name]["val"], "| TEST", res[name]["test"], flush=True)
    base = res["oylama_1sn"]["val"]["yakalanan"]
    ok = [n for n in ("oylama_1sn", "oylama_2sn", "oylama_3sn") if res[n]["val"]["yakalanan"] >= base]
    chosen = min(ok, key=lambda n: (res[n]["val"]["yanlis_alarm_saatte"] or 0, variants[n]))
    res["secilen_pencere"] = {"ad": chosen, "kare": variants[chosen]}
    print("Seçilen pencere (val'de):", chosen, "| TEST sonucu:", res[chosen]["test"])

    res["hiz_fps"] = {"gpu_rtx3060_laptop": speed(0), "cpu": speed("cpu", frames=20)}
    print("Hız:", res["hiz_fps"])
    json.dump(res, open(ROOT / "data" / "eval_detect.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
