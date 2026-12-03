"""NOAA Storm Events akıntı olaylarını kıyı noktasına ve kıyı yönüne eşler.

Konum: olay bölge adındaki ilçe -> ABD Nüfus Bürosu ilçe merkezi.
Kıyı yönü: Natural Earth 10m kıyı çizgisinde merkeze en yakın parça; normali karadan denize bakan taraf.
Büyük Göller olayları çıkarılır (dalga verisi gölleri kapsamıyor).
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NOAA = ROOT / "data" / "noaa"
LAKE_STATES = {"ILLINOIS", "MICHIGAN", "INDIANA", "WISCONSIN", "MINNESOTA", "OHIO", "PENNSYLVANIA"}
DROP_WORDS = r"\b(COASTAL|COUNTY|ISLANDS?|BEACHES|BEACH|NORTHERN|SOUTHERN|EASTERN|WESTERN|NORTHWEST|NORTHEAST|" \
             r"SOUTHWEST|SOUTHEAST|NORTH|SOUTH|EAST|WEST|CENTRAL|INLAND|OUTER|BARRIER|SHORE|UPPER|LOWER|MAINLAND|" \
             r"COAST|AREA|AND|OF|THE)\b"


def coast_segments():
    gj = json.loads((NOAA / "coastline.geojson").read_text(encoding="utf-8"))
    a, b = [], []
    for f in gj["features"]:
        g = f["geometry"]
        lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
        for ln in lines:
            p = np.asarray(ln)
            a.append(p[:-1])
            b.append(p[1:])
    return np.vstack(a), np.vstack(b)


A, B = coast_segments()


def land_paths():
    from matplotlib.path import Path as MPath
    gj = json.loads((NOAA / "land.geojson").read_text(encoding="utf-8"))
    out = []
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = np.asarray(poly[0])
            out.append((ring[:, 0].min(), ring[:, 0].max(), ring[:, 1].min(), ring[:, 1].max(), MPath(ring)))
    return out


LAND = land_paths()


def is_land(lon, lat):
    return any(x0 <= lon <= x1 and y0 <= lat <= y1 and p.contains_point((lon, lat)) for x0, x1, y0, y1, p in LAND)


def shore_point(lat, lon):
    """En yakın kıyı noktası ve denize bakan normal (derece, kuzey=0)."""
    k = np.cos(np.deg2rad(lat))  # boylamı enlem ölçeğine çek
    P = np.array([lon * k, lat])
    a, b = A * [k, 1], B * [k, 1]
    ab = b - a
    t = np.clip(((P - a) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
    q = a + ab * t[:, None]
    i = np.argmin(((q - P) ** 2).sum(1))
    seg = ab[i] / np.linalg.norm(ab[i])
    n1 = np.array([seg[1], -seg[0]])  # parçaya dik iki yönden biri
    qlon, qlat = q[i][0] / k, q[i][1]
    for step in (0.01, 0.03):  # ~1 km, ~3 km: normal yönünde gidince denize düşen taraf denize bakar
        sea1 = not is_land(qlon + n1[0] * step / k, qlat + n1[1] * step)
        sea2 = not is_land(qlon - n1[0] * step / k, qlat - n1[1] * step)
        if sea1 != sea2:
            n1 = n1 if sea1 else -n1
            break
    normal = (np.degrees(np.arctan2(n1[0], n1[1])) + 360) % 360  # (doğu, kuzey) -> pusula
    return q[i][1], q[i][0] / k, round(float(normal))


ALIAS = {"HATTERAS ISLAND": "DARE", "NORTHERN OUTER BANKS": "DARE", "OCRACOKE ISLAND": "HYDE",
         "MARYLAND BEACHES": "WORCESTER", "DELAWARE BEACHES": "SUSSEX", "NORTHERN OREGON COAST": "CLATSOP",
         "BOLIVAR PENINSULA": "GALVESTON", "SAN JUAN AND VICINITY": "SAN JUAN", "NORTH CENTRAL": "ARECIBO",
         "NORTHEAST": "LUQUILLO", "NORTHWEST": "AGUADILLA", "SOUTHEAST": "GUAYAMA", "SOUTHWEST": "CABO ROJO"}


def county_key(name):
    name = ALIAS.get(name.upper(), name)
    s = re.sub(r"[^A-Z ]", " ", name.upper().replace("ST.", "SAINT").replace("ST ", "SAINT "))
    return re.sub(r"\s+", " ", re.sub(DROP_WORDS, " ", s)).strip()


def load_sites():
    ev = pd.read_csv(NOAA / "rip_events.csv")
    ev = ev[~ev["STATE"].isin(LAKE_STATES)]
    ev["date"] = pd.to_datetime(ev["BEGIN_YEARMONTH"].astype(str) + ev["BEGIN_DAY"].astype(str).str.zfill(2))
    ev = ev[(ev["date"].dt.month >= 6) & ((ev["date"].dt.month <= 8) | ((ev["date"].dt.month == 9) & (ev["date"].dt.day <= 15)))]

    gaz = pd.read_csv(NOAA / "2023_Gaz_counties_national.txt", sep="\t")
    gaz.columns = [c.strip() for c in gaz.columns]
    gaz["key"] = gaz["NAME"].map(county_key)
    fips_to_usps = {"FLORIDA": "FL", "NORTH CAROLINA": "NC", "SOUTH CAROLINA": "SC", "PUERTO RICO": "PR",
                    "GEORGIA": "GA", "CALIFORNIA": "CA", "NEW JERSEY": "NJ", "NEW YORK": "NY", "ALABAMA": "AL",
                    "TEXAS": "TX", "MARYLAND": "MD", "OREGON": "OR", "VIRGINIA": "VA", "RHODE ISLAND": "RI",
                    "NEW HAMPSHIRE": "NH", "DELAWARE": "DE", "MISSISSIPPI": "MS", "LOUISIANA": "LA",
                    "HAWAII": "HI", "MASSACHUSETTS": "MA", "MAINE": "ME", "WASHINGTON": "WA", "CONNECTICUT": "CT"}
    rows, miss = [], []
    for (state, cz), g in ev.groupby(["STATE", "CZ_NAME"]):
        usps = fips_to_usps.get(state)
        key = county_key(cz)
        cand = gaz[(gaz["USPS"] == usps) & gaz["key"].map(lambda k: bool(k) and (k in key or key in k))]
        if usps is None or cand.empty or not key:
            miss.append(f"{state}/{cz} ({len(g)})")
            continue
        c = cand.iloc[0]
        lat, lon, normal = shore_point(c["INTPTLAT"], c["INTPTLONG"])
        rows.append({"site": f"{usps}-{key}", "state": usps, "lat": round(lat, 3), "lon": round(lon, 3),
                     "shore_normal": normal, "dates": sorted(set(g["date"].dt.strftime("%Y-%m-%d")))})
    sites = pd.DataFrame(rows).groupby("site").agg(
        {"state": "first", "lat": "first", "lon": "first", "shore_normal": "first", "dates": "sum"}).reset_index()
    sites["dates"] = sites["dates"].map(lambda d: sorted(set(d)))
    return sites, miss


if __name__ == "__main__":
    s, miss = load_sites()
    print(f"{len(s)} kıyı noktası, {s['dates'].map(len).sum()} olay günü; eşlenemeyen: {len(miss)}")
    print("Eşlenemeyenler:", miss[:15])
    print(s.drop(columns="dates").head(12).to_string())
    # Türkiye plajları için elle girilen kıyı yönlerini kontrol et
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from retro_test import LOCS
    for k, (la, lo, n) in list(LOCS.items()):
        print(k, "elle", n, "hesap", shore_point(la, lo)[2])
    s.to_json(NOAA / "sites.json", orient="records", force_ascii=False, indent=1)
