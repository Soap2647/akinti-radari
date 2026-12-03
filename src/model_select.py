"""Tahmin modeli seçimi. Aday gruplar BAŞTAN sabitlendi (2026-11-29), sonuçlara bakıp değiştirilmedi.

Seçim yalnız 2018-2024'te, her yıl dışarıda bırakılarak yapılır. 2025 son sınavdır, seçimden sonra bir kez bakılır.
G0 mevcut | G1 +fırtına sonrası (dünkü tehlike, eğilim) | G2 +bayram/tatil | G3 +yağış/güneş | G4 hepsi
Kural: en yüksek AUC; fark < 0.01 ise daha az özellikli model.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).parent))
from forecast import design, features, fetch, holidays, risk_index
from retro_test import LOCS, ci, load_incidents

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "daily_full.csv"

def build(inc):
    rows = []
    for (loc, year), g in inc.groupby([inc["loc"], inc["date"].dt.year]):
        lat, lon, normal = LOCS[loc]
        df = fetch(lat, lon, start=f"{year}-05-31", end=f"{year}-09-15")
        f = features(df, normal)
        f["hazard"] = risk_index(f) / 100
        day = f.between_time("10:00", "19:00").dropna()
        d = day.groupby(day.index.date).max()
        d.index = pd.to_datetime(d.index)
        w = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
            "latitude": lat, "longitude": lon, "start_date": f"{year}-05-31", "end_date": f"{year}-09-15",
            "daily": "temperature_2m_max,precipitation_sum,sunshine_duration", "timezone": "Europe/Istanbul"},
            timeout=30).json()["daily"]
        w = pd.DataFrame(w).set_index(pd.to_datetime(w["time"])).drop(columns="time")
        d = d.join(w)
        d["hazard_prev"] = d["hazard"].shift(1)
        d = d.loc[f"{year}-06-01":]
        pos = set(g["date"])
        near = {p + pd.Timedelta(days=k) for p in pos for k in (-1, 1)}
        d["label"] = [1 if t in pos else (-1 if t in near else 0) for t in d.index]
        d["holiday"] = [float(t in holidays(year)) for t in d.index]
        d["loc"], d["year"] = loc, year
        rows.append(d[d["label"] >= 0])
    return pd.concat(rows)


GROUPS = {
    "G0 mevcut": ["hazard", "hazard_temp", "hazard_weekend"],
    "G1 +fırtına sonrası": ["hazard", "hazard_temp", "hazard_weekend", "hazard_prev", "trend"],
    "G2 +bayram": ["hazard", "hazard_temp", "hazard_off"],
    "G3 +yağış/güneş": ["hazard", "hazard_temp", "hazard_weekend", "hazard_sun", "hazard_dry"],
    "G4 hepsi": ["hazard", "hazard_temp", "hazard_off", "hazard_prev", "trend", "hazard_sun", "hazard_dry"],
}


def year_out(X, y, years):
    oof = np.zeros(len(y))
    for yr in np.unique(years):
        te = years == yr
        oof[te] = LogisticRegression(class_weight="balanced", max_iter=1000).fit(X[~te], y[~te]).decision_function(X[te])
    return oof


if __name__ == "__main__":
    if CACHE.exists():
        d = pd.read_csv(CACHE, index_col=0, parse_dates=True)
    else:
        d = build(load_incidents(sys.argv[1]))
        d.to_csv(CACHE)
    X_all = design(d).fillna(0)
    dev = (d["year"] < 2025).values
    y, years = d["label"].values, d["year"].values
    print(f"Seçim kümesi 2018-2024: {y[dev].sum()} olay, {(y[dev] == 0).sum()} gün | 2025: {y[~dev].sum()} olay")
    res = {}
    for name, cols in GROUPS.items():
        X = X_all[cols].values
        oof = year_out(X[dev], y[dev], years[dev])
        res[name] = roc_auc_score(y[dev], oof)
        print(f"{name:22s} yıl-dışarıda AUC {res[name]:.3f} {ci(y[dev], oof)}")
    best = max(res, key=res.get)
    for name in sorted(res, key=lambda n: len(GROUPS[n])):  # daha basit olan, 0.01 içindeyse kazanır
        if res[best] - res[name] < 0.01:
            best = name
            break
    print(f"Seçilen: {best}")

    # Son sınav: 2018-2024 ile eğit, 2025'e bir kez bak
    cols = GROUPS[best]
    m = LogisticRegression(class_weight="balanced", max_iter=1000).fit(X_all[cols].values[dev], y[dev])
    s25 = m.decision_function(X_all[cols].values[~dev])
    neg = m.decision_function(X_all[cols].values[dev & (y == 0)])
    lo_dev, hi_dev = np.percentile(neg, [60, 85])
    y25 = y[~dev]
    print(f"2025 son sınav AUC {roc_auc_score(y25, s25):.3f} {ci(y25, s25)} | "
          f"olay günü 'Yüksek' %{(s25[y25 == 1] >= hi_dev).mean() * 100:.0f}, sıradan gün %{(s25[y25 == 0] >= hi_dev).mean() * 100:.0f}")

    # Kullanım için: seçilen grubu tüm yıllarla yeniden eğit, panele yaz
    X, n_dev = X_all[cols].values, int(y[dev].sum())
    m = LogisticRegression(class_weight="balanced", max_iter=1000).fit(X, y)
    logit = m.decision_function(X)
    neg = logit[y == 0]
    lo, hi = np.percentile(neg, [60, 85])
    (ROOT / "models" / "risk_model.json").write_text(json.dumps({
        "group": best, "features": cols, "coef": m.coef_[0].tolist(), "intercept": float(m.intercept_[0]),
        "logit_min": float(np.percentile(neg, 1)), "logit_max": float(np.percentile(logit, 99.5)),
        "orta": float(lo), "yuksek": float(hi),
        "auc_dev_year_out": res[best], "auc_2025_holdout": float(roc_auc_score(y25, s25)),
        "high_2025_event": float((s25[y25 == 1] >= hi_dev).mean()), "high_2025_normal": float((s25[y25 == 0] >= hi_dev).mean()),
        "n_events": int(y.sum()), "n_days": int(len(y)), "n_events_dev": n_dev,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Katsayılar:", dict(zip(cols, m.coef_[0].round(2))))
