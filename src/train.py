"""RipVIS zip'lerini YOLO düzenine açar ve YOLO11-seg modelini eğitir.

data/ripvis/{train,val}/{sampled_images,yolo_annotations}.zip -> data/yolo/{images,labels}/{train,val}
"""
import re
import zipfile
from pathlib import Path

import cv2

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
SRC, DST = ROOT / "data" / "ripvis", ROOT / "data" / "yolo"
IMG_EXT = {".jpg", ".jpeg", ".png"}
FAST = ROOT / "data" / "yolo640"  # seyreltilmiş + 640 px'e küçültülmüş kopya
STRIDE = 3  # ardışık video karelerinin 3'te 1'i; tekil fotoğrafların hepsi


def unpack(split):
    img_dir, lbl_dir = DST / "images" / split, DST / "labels" / split
    if img_dir.exists() and any(img_dir.iterdir()):
        return
    img_dir.mkdir(parents=True, exist_ok=True)
    lbl_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SRC / split / "sampled_images.zip") as z:
        for info in z.infolist():
            p = Path(info.filename)
            if p.suffix.lower() in IMG_EXT:
                (img_dir / p.name).write_bytes(z.read(info))
    with zipfile.ZipFile(SRC / split / "yolo_annotations.zip") as z:
        for info in z.infolist():
            p = Path(info.filename)
            if p.suffix == ".txt":
                (lbl_dir / p.name).write_bytes(z.read(info))
    imgs = {p.stem for p in img_dir.iterdir()}
    lbls = {p.stem for p in lbl_dir.iterdir()}
    print(f"{split}: {len(imgs)} görüntü, {len(lbls & imgs)} etiketli, {len(imgs - lbls)} negatif, "
          f"{len(lbls - imgs)} eşsiz etiket")


def compact(split):
    """Her RipVIS videosundan her STRIDE'ıncı kareyi alır, uzun kenarı 640 px'e küçültür."""
    src_img, src_lbl = DST / "images" / split, DST / "labels" / split
    out_img, out_lbl = FAST / "images" / split, FAST / "labels" / split
    if out_img.exists() and any(out_img.iterdir()):
        return
    out_img.mkdir(parents=True, exist_ok=True)
    out_lbl.mkdir(parents=True, exist_ok=True)
    by_video = {}
    for p in sorted(src_img.iterdir()):
        m = re.match(r"(RipVIS-(?:NR-)?\d+)_(\d+)$", p.stem)
        by_video.setdefault(m.group(1) if m else p.stem, []).append(p)
    keep = [p for frames in by_video.values() for p in frames[::STRIDE]]
    for p in keep:
        im = cv2.imread(str(p))
        s = 640 / max(im.shape[:2])
        if s < 1:
            im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(out_img / (p.stem + ".jpg")), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        lbl = src_lbl / (p.stem + ".txt")
        if lbl.exists():
            (out_lbl / lbl.name).write_bytes(lbl.read_bytes())
    print(f"{split}: {len(keep)} / {sum(map(len, by_video.values()))} kare")


if __name__ == "__main__":
    for split in ("train", "val"):
        unpack(split)
        compact(split)
    yaml = FAST / "ripvis.yaml"
    yaml.write_text(f"path: {FAST.as_posix()}\ntrain: images/train\nval: images/val\nnames:\n  0: rip\n",
                    encoding="utf-8")
    model = YOLO("yolo11s-seg.pt")
    # batch 6: 6 GB laptop GPU'da VRAM taşarsa Windows sistem belleğine düşüp ~200 kat yavaşlıyor
    model.train(data=str(yaml), epochs=30, patience=8, imgsz=640, batch=6, workers=4,
                time=5, project=str(ROOT / "runs"), name="rip_seg", exist_ok=True, plots=True)
