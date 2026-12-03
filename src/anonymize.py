"""Veri toplarken gizlilik: diske yazılacak her karede insanları cihaz üzerinde bulanıklaştırır.

Canlı tespit görüntü kaydetmez. Pilotta Türkiye kıyısı veri seti için saklanacak kareler önce bu adımdan geçer:
COCO ile eğitilmiş genel bölütleme modeli (models/yolo11s-seg.pt, sınıf 0 = insan) kişileri piksel düzeyinde bulur,
kişinin kutusu ve maskesi genişletilip güçlü bulanıklaştırılır. Önce kaba küçültme (ayrıntı geri gelmesin diye bilgi atılır),
sonra geniş Gauss; kenar yumuşak geçer, kare doğal görünür ama kişi seçilmez. Akıntı modeli insan sınıfı içermez; bu ayrı ve yalnız kayıt yolunda.

Kullanım: python src/anonymize.py girdi.mp4|girdi.jpg çıktı.jpg [kare_no]
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[1]
_model = None


def anonymize(frame: np.ndarray, conf: float = 0.2, zone: list | None = None) -> tuple[np.ndarray, int]:
    """Kişileri bulanıklaştırılmış kareyi ve bulunan kişi sayısını döndürür.

    zone: kurulumda bir kez çizilen sabit gizlilik bölgesi (kum, yürüyüş yolu), 0-1 aralığında [(x, y), ...] çokgeni.
    Bu bölge her karede, kişi bulunsun bulunmasın bulanıklaştırılır; dedektörün kaçırdığı uzaktaki küçük figürler için güvence.
    """
    global _model
    if _model is None:
        _model = YOLO(str(ROOT / "models" / "yolo11s-seg.pt"))
    h, w = frame.shape[:2]
    r = _model.predict(frame, classes=[0], conf=conf, imgsz=1280, verbose=False, retina_masks=True)[0]
    n = 0 if r.masks is None else len(r.masks.data)
    mask = np.zeros((h, w), np.uint8)
    if n:
        mask = cv2.resize((r.masks.data.cpu().numpy() > 0.5).any(0).astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST)
        mask = cv2.dilate(mask, np.ones((15, 15), np.uint8))  # kenarlar da kalsın
        for x0, y0, x1, y1 in r.boxes.xyxy.cpu().numpy():  # kutu da kapansın: maske ince uzuvları kaçırabilir
            px, py = 0.15 * (x1 - x0) + 4, 0.15 * (y1 - y0) + 4
            cv2.rectangle(mask, (int(x0 - px), int(y0 - py)), (int(x1 + px), int(y1 + py)), 1, -1)
    if zone:
        cv2.fillPoly(mask, [np.array([(x * w, y * h) for x, y in zone], np.int32)], 1)
    if not mask.any():
        return frame.copy(), 0
    s = max(w, h)
    small = cv2.resize(frame, (max(1, w // 16), max(1, h // 16)), interpolation=cv2.INTER_AREA)
    blurred = cv2.GaussianBlur(cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), sigmaX=s / 150)
    alpha = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), sigmaX=s / 400)[..., None]  # yumuşak kenar
    alpha = np.clip(alpha * 1.6, 0, 1)  # içi tam bulanık, yalnız kenar geçişli
    return (blurred * alpha + frame * (1 - alpha)).astype(np.uint8), n


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    idx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    cap = cv2.VideoCapture(src)
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, frame = cap.read()
    if not ok:
        frame = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
    out, n = anonymize(frame)
    cv2.imencode(Path(dst).suffix, out)[1].tofile(dst)
    print(f"{n} kişi bulanıklaştırıldı → {dst}")
