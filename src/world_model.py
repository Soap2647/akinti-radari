"""Dünya verisi (NOAA, ABD) Karadeniz tahminini iyileştiriyor mu? Deney düzeni ÇALIŞTIRMADAN önce sabitlendi.

Özellikler: Türkiye'de seçilen G4 (değiştirilmez). Kıyı yönü her yerde aynı geometrik yöntemle (world_sites.shore_point).
E1 yalnız Türkiye | E2 yalnız ABD ile eğit, Türkiye'de test | E3 ABD + Türkiye birlikte eğit, Türkiye'de test.
Test her zaman Türkiye'de, yıl dışarıda; test yılı eğitimden (ABD dahil) tamamen çıkarılır.
Seçim 2018-2024'te (en yüksek AUC, fark < 0.01 ise daha basit: E1 < E2 < E3). 2025 son sınav, bir kez bakılır.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).parent))
from forecast import daily_weather, design, features, fetch, holidays, risk_index
from retro_test import LOCS, ci, load_incidents
from world_sites import load_sites, shore_point

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "daily_world.csv"
FEATS = ["hazard", "hazard_temp", "hazard_off", "hazard_prev", "trend", "hazard_sun", "hazard_dry"]
YEARS = range(2018, 2026)


def us_holidays(year):
    sep1 = pd.Timestamp(f"{year}-09-01")
    labor = sep1 + pd.Timedelta(days=(7 - sep1.dayofweek) % 7)  # eylülün ilk pazartesisi
    days = {pd.Timestamp(f"{year}-07-04"), labor}
    if year >= 2021:
        days.add(pd.Timestamp(f"{year}-06-19"))
    return days


def build_site(site, region, lat, lon, normal, dates, hol):
    cache = ROOT / "data" / "world_cache" / f"{site}.csv"
    if cache.exists():
        return pd.read_csv(cache, index_col=0, parse_dates=True) if cache.stat().st_size > 5 else None
    cache.parent.mkdir(exist_ok=True)
    res = _build_site(site, region, lat, lon, normal, dates, hol)
    (res if res is not None else pd.DataFrame()).to_csv(cache)
    return res


def _build_site(site, region, lat, lon, normal, dates, hol):
    pos = {pd.Timestamp(x) for x in dates}
    near = {p + pd.Timedelta(days=k) for p in pos for k in (-1, 1)}
    out = []
    for y in sorted({p.year for p in pos} & set(YEARS)):  # yalnız olay olan yazlar (API kotası için)
        df = fetch(lat, lon, start=f"{y}-05-31", end=f"{y}-09-15")
        w = daily_weather(lat, lon, f"{y}-05-31", f"{y}-09-15", live=False)
        f = features(df, normal)
        f["hazard"] = risk_index(f) / 100
        day = f.between_time("10:00", "19:00").dropna()
        d = day.groupby(day.index.normalize()).max().join(w)
        d["hazard_prev"] = d["hazard"].shift(1)
        s = d.loc[f"{y}-06-01":f"{y}-09-15"].copy()
        if s.empty:
            continue
        s["label"] = [1 if t in pos else (-1 if t in near else 0) for t in s.index]
        s["holiday"] = [float(t in hol(y)) for t in s.index]
        s["site"], s["region"], s["year"] = site, region, y
        out.append(s[s["label"] >= 0])
    return pd.concat(out) if out else None


def build():
    parts = []
    inc = load_incidents(ROOT / "data" / "incidents_verified.md")
    for loc, g in inc.groupby("loc"):
        lat, lon, _ = LOCS[loc]
        normal = shore_point(lat, lon)[2]
        parts.append(build_site(f"TR-{loc}", "TR", lat, lon, normal, g["date"].dt.strftime("%Y-%m-%d"), holidays))
    sites, _ = load_sites()
    for r in sites.itertuples():
        parts.append(build_site(r.site, "US", r.lat, r.lon, r.shore_normal, r.dates, us_holidays))
        print(r.site, end=" | ", flush=True)
    return pd.concat([p for p in parts if p is not None])


def fit(X, y):
    return LogisticRegression(class_weight="balanced", max_iter=2000).fit(X, y)


def evaluate(d, exp, test_years):
    """Türkiye'de, verilen yıllarda yıl-dışarıda skorlar."""
    tr = d["region"] == "TR"
    X, y = design(d)[FEATS].fillna(0).values, d["label"].values
    ys, ss = [], []
    for yr in test_years:
        te = (tr & (d["year"] == yr)).values
        train = (d["year"] != yr).values & (d["year"] <= max(test_years)).values
        if exp == "E1":
            train &= tr.values
        elif exp == "E2":
            train &= ~tr.values
        m = fit(X[train], y[train])
        ys.append(y[te])
        ss.append(m.decision_function(X[te]))
    return np.concatenate(ys), np.concatenate(ss)


if __name__ == "__main__":
    if CACHE.exists():
        d = pd.read_csv(CACHE, index_col=0, parse_dates=True)
    else:
        d = build()
        d.to_csv(CACHE)
    for reg in ("TR", "US"):
        s = d[d["region"] == reg]
        print(f"\n{reg}: {int(s['label'].sum())} olay, {int((s['label'] == 0).sum())} olaysız gün, {s['site'].nunique()} yer")

    # ABD'nin kendi içinde çalışıyor mu? (kontrol)
    us = d[d["region"] == "US"]
    X, y = design(us)[FEATS].fillna(0).values, us["label"].values
    oof = np.zeros(len(us))
    for yr in us["year"].unique():
        te = (us["year"] == yr).values
        oof[te] = fit(X[~te], y[~te]).decision_function(X[te])
    print(f"Kontrol, ABD kendi içinde yıl-dışarıda AUC {roc_auc_score(y, oof):.3f} {ci(y, oof)}")

    res = {}
    for exp in ("E1", "E2", "E3"):
        yt, st = evaluate(d, exp, range(2018, 2025))
        res[exp] = roc_auc_score(yt, st)
        print(f"{exp} Türkiye 2018-2024 yıl-dışarıda AUC {res[exp]:.3f} {ci(yt, st)}")
    best = max(res, key=res.get)
    for exp in ("E1", "E2", "E3"):
        if res[best] - res[exp] < 0.01:
            best = exp
            break
    print(f"Seçilen: {best}")

    # 2025 son sınav: 2018-2024 ile eğit (seçilen düzende), Türkiye 2025'e bir kez bak
    tr = (d["region"] == "TR").values
    X, y = design(d)[FEATS].fillna(0).values, d["label"].values
    dev = (d["year"] < 2025).values
    mask = dev & (tr if best == "E1" else ~tr if best == "E2" else np.ones_like(tr))
    m = fit(X[mask], y[mask])
    te = tr & ~dev
    s25 = m.decision_function(X[te])
    hi = np.percentile(m.decision_function(X[dev & tr & (y == 0)]), 85)
    y25 = y[te]
    print(f"2025 son sınav AUC {roc_auc_score(y25, s25):.3f} {ci(y25, s25)} | olay günü 'Yüksek' "
          f"%{(s25[y25 == 1] >= hi).mean() * 100:.0f}, sıradan gün %{(s25[y25 == 0] >= hi).mean() * 100:.0f}")
    json.dump({"dev_auc": res, "best": best, "auc_2025": float(roc_auc_score(y25, s25))},
              open(ROOT / "data" / "world_model.json", "w", encoding="utf-8"), indent=2)
