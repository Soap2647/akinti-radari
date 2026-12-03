"""kaynak.html + veri.js -> index.html (artifact olarak yayınlanan tek sayfa)."""
from pathlib import Path
D = Path(__file__).parent
html = (D / "kaynak.html").read_text(encoding="utf-8")
veri = (D / "veri.js").read_text(encoding="utf-8")
assert "/*VERI*/" in html
(D / "index.html").write_text(html.replace("/*VERI*/", veri), encoding="utf-8")
print("index.html", len(html) // 1024, "KB +", len(veri) // 1024, "KB veri")
# yerel önizleme: artifact iskeletinin eşdeğeri
(D / "onizleme.html").write_text('<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><style>body{margin:0}</style></head><body>'
                                 + html.replace("/*VERI*/", veri) + "</body></html>", encoding="utf-8")
