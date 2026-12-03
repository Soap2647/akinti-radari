"""Küçük uç cihaz modeli (YOLO11n-seg, models/rip_seg_n.pt) olay düzeyinde: eval_detect.py ile aynı videolar,
aynı 3 sn (45 kare) oylama ve aynı özet. Sonuç: data/eval_small.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from detect import RipDetector
from eval_detect import DEMO, EVAL, ROOT, masks_of, run, summarize

if __name__ == "__main__":
    videos = [("val_" + p.stem, p) for p in sorted(DEMO.glob("*.mp4")) if not p.stem.startswith("test_")]
    videos += [(p.stem, p) for p in sorted(EVAL.glob("*.mp4"))]
    det = RipDetector(str(ROOT / "models" / "rip_seg_n.pt"), vote_window=1, vote_ratio=1.0)
    out = {}
    for key, p in videos:
        out[key] = run(*masks_of(p, det), 45)
        print("işlendi", key, flush=True)
    res = {"videolar": out, "val": summarize(out, "val_"), "test": summarize(out, "test_")}
    res["karsilastirma_s_3sn"] = {k: v for k, v in json.load(open(ROOT / "data" / "eval_detect.json", encoding="utf-8"))["oylama_3sn"].items()
                                  if k in ("val", "test")}
    print("n VAL", res["val"], "\nn TEST", res["test"], "\ns TEST", res["karsilastirma_s_3sn"]["test"])
    json.dump(res, open(ROOT / "data" / "eval_small.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
