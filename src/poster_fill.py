"""Posteri ve teknik özeti tamamlar: ad, bölüm, başvuru kodu, alan, demo videosu QR'ı. Ardından PDF'leri yeniden üretir.

Kullanım:
  python src/poster_fill.py --ad "Ad Soyad" --bolum "Bilgisayar Mühendisliği Bölümü" --kod "AI-TECH-..." --alan "Akıllı Şehirler"
Her argüman isteğe bağlı; verilmeyen alan olduğu gibi kalır.
"""
import argparse
import re
import subprocess
from pathlib import Path

import qrcode

ROOT = Path(__file__).resolve().parents[1]
POSTER = ROOT / "poster"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def set_span(html, el_id, value):
    return re.sub(rf'(<(?:b|span) id="{el_id}">)[^<]*(</(?:b|span)>)', rf"\g<1>{value}\g<2>", html)


def pdf(name):
    src, out = POSTER / f"{name}.html", POSTER / f"{name}.pdf"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={out}", src.resolve().as_uri()], check=True, capture_output=True)
    print("yazıldı:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ad")
    ap.add_argument("--bolum")
    ap.add_argument("--kod")
    ap.add_argument("--alan")
    ap.add_argument("--qr", help="demo videosunun linki")
    a = ap.parse_args()
    if a.qr:
        img = qrcode.QRCode(border=1, box_size=20)
        img.add_data(a.qr)
        img.make_image(fill_color="#0a2540", back_color="white").save(POSTER / "qr.png")
    for name in ("poster", "teknik_ozet"):
        p = POSTER / f"{name}.html"
        html = p.read_text(encoding="utf-8")
        if a.ad:
            html = set_span(html, "name", a.ad)
        if a.bolum:
            html = set_span(html, "dept", a.bolum)
        if a.kod:
            html = set_span(html, "code", a.kod)
        if a.alan:
            html = set_span(html, "field", a.alan)
        if a.qr and name == "poster":
            html = re.sub(r'<div class="box" id="qr">.*?</div>', '<div class="box" id="qr"><img src="qr.png" alt="QR"></div>',
                          html, flags=re.S)
        p.write_text(html, encoding="utf-8")
        pdf(name)
