"""Yedek demo videosu + poster görseli.

Kullanım: python src/make_demo_video.py <video.mp4> [başlangıç_sn] [süre_sn]
Çıktı: demo/demo_<ad>.mp4 (H.264, her oynatıcıda açılır) ve poster/demo_shot.jpg (uyarının en güçlü olduğu kare).
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from detect import RipDetector

ROOT = Path(__file__).resolve().parents[1]
FONT = "C:/Windows/Fonts/segoeui.ttf"
FONT_B = "C:/Windows/Fonts/segoeuib.ttf"
W, H = 1280, 720


def card(lines, size=(W, H)):
    """Koyu lacivert zemin üzerinde Türkçe karakterli metin kartı (BGR)."""
    im = Image.new("RGB", size, (11, 37, 69))
    d = ImageDraw.Draw(im)
    y = size[1] // 2 - sum(s for _, s, _ in lines) // 2 - 10 * len(lines)
    for text, s, bold in lines:
        f = ImageFont.truetype(FONT_B if bold else FONT, s)
        w = d.textlength(text, font=f)
        d.text(((size[0] - w) / 2, y), text, font=f, fill=(255, 255, 255) if bold else (190, 210, 230))
        y += s + 20
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def label(frame, text, color=(214, 69, 69)):
    """Karenin altına Türkçe başlık bandı."""
    im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, 30)
    d.rectangle([0, H - 60, W, H], fill=(11, 37, 69))
    d.rectangle([0, H - 60, 12, H], fill=color)
    d.text((30, H - 52), text, font=f, fill=(255, 255, 255))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)


def main(src, start=0.0, dur=25.0):
    src = Path(src)
    out_dir = ROOT / "demo"
    out_dir.mkdir(exist_ok=True)
    raw = out_dir / f"_raw_{src.stem}.mp4"
    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(fps / 15))  # ~15 kare/sn işlenir ve yazılır
    cap.set(cv2.CAP_PROP_POS_MSEC, start * 1000)
    vw = cv2.VideoWriter(str(raw), cv2.VideoWriter_fourcc(*"mp4v"), fps / step, (W, H))
    for _ in range(int(fps / step * 3.5)):
        vw.write(card([("Çeken Akıntı Radarı", 64, True),
                       ("Model bu videoyu eğitimde hiç görmedi.", 34, False),
                       ("Kırmızı: akıntı koridoru  ·  Oklar: suyun hareketi", 28, False)]))
    det = RipDetector(str(ROOT / "models" / "rip_seg.pt"))
    best, best_score, i, alert_frames = None, -1, 0, 0
    while i < dur * fps:
        ok, frame = cap.read()
        if not ok:
            break
        if i % step == 0:
            vis, info = det.process(cv2.resize(frame, (W, H)))
            text = "ÇEKEN AKINTI — koridor kırmızıyla işaretlendi" if info["alert"] else "İzleniyor…"
            vis = label(vis, text, (214, 69, 69) if info["alert"] else (143, 184, 222))
            vw.write(vis)
            alert_frames += info["alert"]
            score = info["persistence"] * info["confidence"] if info["alert"] else -1
            if score > best_score:
                best, best_score = vis.copy(), score
        i += 1
    for _ in range(int(fps / step * 3)):
        vw.write(card([("Sistem hiçbir zaman \"burası güvenli\" demez.", 40, True),
                       ("Yalnızca tehlikeyi gösterir; cankurtaranın gözünü güçlendirir.", 28, False),
                       ("GAZİ AI TECH 2026", 26, False)]))
    vw.release()
    cap.release()
    final = out_dir / f"demo_{src.stem}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-movflags", "+faststart", str(final)], check=True)
    raw.unlink()
    if best is not None:
        cv2.imwrite(str(ROOT / "poster" / "demo_shot.jpg"), best, [cv2.IMWRITE_JPEG_QUALITY, 95])
    print(f"{final} | uyarılı kare: {alert_frames} | poster görseli: {'var' if best is not None else 'yok'}")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, float(sys.argv[3]) if len(sys.argv) > 3 else 25.0)
