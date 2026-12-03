"""Panelin canlıda kullandığı operasyonel dalga modeliyle aynı vaka-çapraz test. Tasarım çalıştırmadan önce yazıldı.

Soru: Doğrulama ERA5 (~50 km yeniden analiz) ile yapıldı, panel ise Open-Meteo'nun operasyonel dalga modelini kullanıyor.
Tehlike etkisi operasyonel modelin verisinde de var mı?
- Olaylar: 2022-2025 (operasyonel arşiv 2022'den başlıyor), Türkiye + ABD, aynı kıyı noktaları ve kıyı yönleri.
- Birincil: Türkiye'de tehlike +10 puan için odds oranı, case_crossover.py ile birebir aynı tasarım ve düzeltmeler.
- Karşılaştırma: aynı olay alt kümesinde ERA5 ile hesaplanan odds oranı.
Not: Dalga için "bir gün önce yapılmış tahmin" arşivi yok; bu test tahmin hatasını değil, veri kaynağı farkını sınar.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import world_model as wm
from case_crossover import CONF, clogit, odds, strata
from forecast import daily_weather, features, fetch, holidays, risk_index
from retro_test import LOCS, load_incidents
from world_sites import load_sites, shore_point

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "ops_cache"


def site_ops(site, region, lat, lon, normal, dates, hol):
    cache = CACHE / f"{site}.csv"
    if cache.exists():
        return pd.read_csv(cache, index_col=0, parse_dates=True) if cache.stat().st_size > 5 else None
    CACHE.mkdir(exist_ok=True)
    pos = {pd.Timestamp(x) for x in dates if pd.Timestamp(x).year >= 2022}
    near = {p + pd.Timedelta(days=k) for p in pos for k in (-1, 1)}
    out = []
    for y in sorted({p.year for p in pos}):
        df = fetch(lat, lon, start=f"{y}-05-31", end=f"{y}-09-15", hist_model=None)
        w = daily_weather(lat, lon, f"{y}-05-31", f"{y}-09-15", live=False)
        f = features(df, normal)
        f["hazard"] = risk_index(f) / 100
        day = f.between_time("10:00", "19:00").dropna()
        d = day.groupby(day.index.normalize()).max().join(w)
        d["hazard_prev"] = d["hazard"].shift(1)
        s = d.loc[f"{y}-06-01":f"{y}-09-15"].copy()
        s["label"] = [1 if t in pos else (-1 if t in near else 0) for t in s.index]
        s["holiday"] = [float(t in hol(y)) for t in s.index]
        s["site"], s["region"], s["year"] = site, region, y
        out.append(s[s["label"] >= 0])
    res = pd.concat(out) if out else None
    (res if res is not None else pd.DataFrame()).to_csv(cache)
    return res


if __name__ == "__main__":
    parts = []
    inc = load_incidents(ROOT / "data" / "incidents_verified.md")
    for loc, g in inc.groupby("loc"):
        lat, lon, _ = LOCS[loc]
        parts.append(site_ops(f"TR-{loc}", "TR", lat, lon, shore_point(lat, lon)[2],
                              g["date"].dt.strftime("%Y-%m-%d"), holidays))
    sites, _ = load_sites()
    for r in sites.itertuples():
        parts.append(site_ops(r.site, "US", r.lat, r.lon, r.shore_normal, r.dates, wm.us_holidays))
    ops = pd.concat([p for p in parts if p is not None])
    era = pd.read_csv(ROOT / "data" / "daily_world.csv", index_col=0, parse_dates=True)
    era = era[era["year"] >= 2022]
    cols = ["hazard10"] + CONF
    for name, d in [("Operasyonel model", ops), ("ERA5 (aynı yıllar)", era)]:
        s = strata(d.dropna(subset=["hazard"]))
        for reg in ("TR", "US"):
            sub = s[s.region == reg]
            o = odds(clogit(sub, cols), cols, "hazard10")
            print(f"{name:20s} {reg}: {sub.stratum.nunique()} olay, tehlike +10 -> x{o[0]:.2f} "
                  f"[%95 GA {o[1]:.2f}-{o[2]:.2f}], p={o[3]:.4f}")
