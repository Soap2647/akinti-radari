"""Vatandaş uygulaması (yayin/) için Türkiye kıyı noktaları, kıyı yönleri, harita ve çevrimdışı yedek.

Karadeniz noktaları (pilot bölge) jüri panelindeki web/tahmin_harita.js ile aynıdır.
Diğer kıyılar bilinen plajların yaklaşık konumundan Natural Earth kıyı çizgisine oturtulur;
denize bakan yön (normal) world_sites.shore_point ile ABD olaylarındakiyle aynı yöntemle hesaplanır.

Kullanım: python src/kiyilar.py            -> yayin/kiyilar.js
          python src/kiyilar.py --yedek    -> ayrıca yayin/tahmin_yedek.json (Open-Meteo'dan)
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world_sites import NOAA, shore_point  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "yayin"

KARADENIZ_IL = {"Kilyos": "İstanbul", "Riva": "İstanbul", "Şile": "İstanbul", "Kandıra": "Kocaeli", "Karasu": "Sakarya",
                "Akçakoca": "Düzce", "Ereğli": "Zonguldak", "Zonguldak": "Zonguldak", "İnkumu": "Bartın", "Mugada": "Bartın",
                "Amasra": "Bartın", "Cide": "Kastamonu", "İnebolu": "Kastamonu", "Abana": "Kastamonu", "Çatalzeytin": "Kastamonu",
                "Ayancık": "Sinop", "Sinop": "Sinop", "Gerze": "Sinop", "Atakum": "Samsun", "Çarşamba": "Samsun", "Terme": "Samsun",
                "Ordu": "Ordu", "Bulancak": "Giresun", "Eynesil": "Giresun", "Vakfıkebir": "Trabzon", "Arsin": "Trabzon",
                "Sürmene": "Trabzon", "Of": "Trabzon", "Rize": "Rize"}

# (ad, il, bölge, yaklaşık enlem, boylam): plajın önündeki deniz
DIGER = [
    ("Kumbağ", "Tekirdağ", "Marmara", 40.862, 27.458), ("Şarköy", "Tekirdağ", "Marmara", 40.605, 27.112),
    ("Silivri", "İstanbul", "Marmara", 41.068, 28.245), ("Florya", "İstanbul", "Marmara", 40.962, 28.790),
    ("Çınarcık", "Yalova", "Marmara", 40.648, 29.120), ("Mudanya", "Bursa", "Marmara", 40.383, 28.880),
    ("Erdek", "Balıkesir", "Marmara", 40.398, 27.785),
    ("Saros (Erikli)", "Edirne", "Ege", 40.668, 26.555), ("Gökçeada", "Çanakkale", "Ege", 40.130, 25.975),
    ("Güzelyalı", "Çanakkale", "Ege", 40.040, 26.325), ("Bozcaada", "Çanakkale", "Ege", 39.805, 26.010),
    ("Akçay", "Balıkesir", "Ege", 39.578, 26.925), ("Sarımsaklı", "Balıkesir", "Ege", 39.255, 26.662),
    ("Dikili", "İzmir", "Ege", 39.072, 26.880), ("Foça", "İzmir", "Ege", 38.668, 26.752),
    ("Çeşme Ilıca", "İzmir", "Ege", 38.322, 26.372), ("Çeşme Altınkum", "İzmir", "Ege", 38.262, 26.278),
    ("Gümüldür", "İzmir", "Ege", 38.072, 27.010), ("Pamucak", "İzmir", "Ege", 37.938, 27.282),
    ("Kuşadası", "Aydın", "Ege", 37.852, 27.243), ("Didim Altınkum", "Aydın", "Ege", 37.343, 27.265),
    ("Turgutreis", "Muğla", "Ege", 37.000, 27.252), ("Gümbet", "Muğla", "Ege", 37.028, 27.410),
    ("Marmaris", "Muğla", "Akdeniz", 36.843, 28.265), ("İztuzu", "Muğla", "Akdeniz", 36.772, 28.620),
    ("Ölüdeniz", "Muğla", "Akdeniz", 36.548, 29.112), ("Patara", "Antalya", "Akdeniz", 36.262, 29.308),
    ("Kaputaş", "Antalya", "Akdeniz", 36.228, 29.450), ("Çıralı", "Antalya", "Akdeniz", 36.410, 30.482),
    ("Kemer", "Antalya", "Akdeniz", 36.600, 30.568), ("Konyaaltı", "Antalya", "Akdeniz", 36.858, 30.630),
    ("Lara", "Antalya", "Akdeniz", 36.843, 30.820), ("Belek", "Antalya", "Akdeniz", 36.843, 31.060),
    ("Side", "Antalya", "Akdeniz", 36.772, 31.385), ("Kleopatra", "Antalya", "Akdeniz", 36.543, 31.985),
    ("Gazipaşa", "Antalya", "Akdeniz", 36.262, 32.290), ("Anamur", "Mersin", "Akdeniz", 36.062, 32.840),
    ("Kızkalesi", "Mersin", "Akdeniz", 36.458, 34.152), ("Erdemli", "Mersin", "Akdeniz", 36.598, 34.322),
    ("Karataş", "Adana", "Akdeniz", 36.558, 35.382), ("Arsuz", "Hatay", "Akdeniz", 36.408, 35.878),
    ("Samandağ", "Hatay", "Akdeniz", 36.080, 35.922),
]

# Natural Earth 10m bu iki plajda kıyıyı yanlış parçaya oturtuyor (İztuzu: lagün ağzı, Ölüdeniz: koy içi);
# yön, plajın açık denize baktığı taraf olarak elle verildi.
NORMAL_ELLE = {"İztuzu": 190, "Ölüdeniz": 235}

L0, B1, LAT0 = 25.6, 42.25, 39.0  # harita: eşdikdörtgen, cos(39°)
K = np.cos(np.radians(LAT0))
BOX = (25.6, 36.4, 35.75, 42.25)


def proj(lon, lat):
    return (lon - L0) * K * 100, (B1 - lat) * 100


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = pts[0], pts[-1]
    ab = b - a
    n = np.hypot(*ab) or 1e-9
    d = np.abs(ab[0] * (pts[:, 1] - a[1]) - ab[1] * (pts[:, 0] - a[0])) / n
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([rdp(pts[: i + 1], eps)[:-1], rdp(pts[i:], eps)])
    return np.vstack([a, b])


def clip_rect(ring, x0, x1, y0, y1):
    """Sutherland-Hodgman: çokgeni dikdörtgene kırpar (nokta atmak büyük çokgeni bozar)."""
    pts = [tuple(p) for p in ring]
    for axis, v, keep_above in ((0, x0, True), (0, x1, False), (1, y0, True), (1, y1, False)):
        inside = (lambda p: p[axis] >= v) if keep_above else (lambda p: p[axis] <= v)
        out = []
        for k, cur in enumerate(pts):
            prev = pts[k - 1]
            if inside(cur) != inside(prev):
                t = (v - prev[axis]) / (cur[axis] - prev[axis])
                out.append(tuple(prev[d] + t * (cur[d] - prev[d]) for d in (0, 1)))
            if inside(cur):
                out.append(cur)
        pts = out
        if not pts:
            break
    return np.asarray(pts)


def land_svg():
    gj = json.loads((NOAA / "land.geojson").read_text(encoding="utf-8"))
    out = []
    x0, x1, y0, y1 = BOX
    for f in gj["features"]:
        g = f["geometry"]
        for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            ring = np.asarray(poly[0])
            if ring[:, 0].max() < x0 - 1 or ring[:, 0].min() > x1 + 1 or ring[:, 1].max() < y0 - 1 or ring[:, 1].min() > y1 + 1:
                continue
            ring = clip_rect(ring, x0 - .2, x1 + .2, y0 - .2, y1 + .2)
            if len(ring) < 3:
                continue
            xy = np.array([proj(lon, lat) for lon, lat in ring])
            xy = rdp(xy, 0.9)
            if len(xy) < 3 or np.ptp(xy[:, 0]) * np.ptp(xy[:, 1]) < 4:
                continue
            out.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in xy) + "Z")
    return "".join(out)


def beaches():
    m = re.search(r"window.RADAR_MAP = (.*);", (ROOT / "web" / "tahmin_harita.js").read_text(encoding="utf-8"))
    assert m, "web/tahmin_harita.js biçimi değişmiş"
    old = json.loads(m.group(1))
    res = [{"ad": b["ad"], "il": KARADENIZ_IL[b["ad"]], "bolge": "Karadeniz", "lat": b["lat"], "lon": b["lon"], "normal": b["normal"]}
           for b in old["beaches"]]
    for ad, il, bolge, lat, lon in DIGER:
        qlat, qlon, n = shore_point(lat, lon)
        n = NORMAL_ELLE.get(ad, n)
        res.append({"ad": ad, "il": il, "bolge": bolge, "lat": round(lat, 3), "lon": round(lon, 3), "normal": n,
                    "kiyi_km": round(float(np.hypot((qlat - lat) * 111, (qlon - lon) * 111 * np.cos(np.radians(lat)))), 1)})
    return res


def fetch(bs):
    common = {"latitude": ",".join(str(b["lat"]) for b in bs), "longitude": ",".join(str(b["lon"]) for b in bs),
              "timezone": "Europe/Istanbul", "forecast_days": 3}
    get = lambda base, q: json.load(urllib.request.urlopen(base + urllib.parse.urlencode({**common, **q}), timeout=60))
    m = get("https://marine-api.open-meteo.com/v1/marine?", {"hourly": "wave_height,wave_period,wave_direction"})
    w = get("https://api.open-meteo.com/v1/forecast?", {"hourly": "wind_speed_10m,wind_direction_10m"})
    return m, w


if __name__ == "__main__":
    bs = beaches()
    for b in bs[29:]:
        print(f'{b["bolge"]:9} {b["ad"]:16} normal {b["normal"]:3}°  kıyıya {b["kiyi_km"]} km')
    for b in bs:
        b.pop("kiyi_km", None)
    land = land_svg()
    W, H = proj(BOX[1], BOX[2])
    js = "window.KIYILAR = " + json.dumps({"L0": L0, "B1": B1, "LAT0": LAT0, "W": round(W), "H": round(H), "land": land, "beaches": bs},
                                          ensure_ascii=False, separators=(",", ":")) + ";\n"
    (OUT / "kiyilar.js").write_text(js, encoding="utf-8")
    print("kiyilar.js:", len(bs), "nokta,", len(js) // 1024, "KB")
    if "--yedek" in sys.argv:
        m, w = fetch(bs)
        pack = {"marine": m, "forecast": w, "saved": datetime.now(timezone.utc).isoformat()}
        (OUT / "tahmin_yedek.json").write_text(json.dumps(pack, separators=(",", ":")), encoding="utf-8")
        nulls = [b["ad"] for b, mm in zip(bs, m) if all(v is None for v in mm["hourly"]["wave_height"])]
        print("yedek yazıldı; dalga verisi olmayan:", nulls or "yok")
