"""Geriye dönük test: haberlerden toplanan tarihli akıntı boğulmaları günlerinde risk skoru yüksek miydi?

Pozitif: olay günü. Negatif: aynı yerde aynı yazın (1 Haz - 15 Eyl) olaydan ±1 gün uzaktaki diğer günleri.
Skor: 10:00-19:00 arası en yüksek saatlik risk. Ölçüt: ROC-AUC (0.5 = yazı tura).
Koordinatlar ilçe kıyısı düzeyinde yaklaşık; shore_normal kıyının baktığı yön (yaklaşık).
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import requests
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).parent))
from forecast import features, fetch, risk_index

ROOT = Path(__file__).resolve().parents[1]
# anahtar kelime -> (lat, lon, shore_normal)
LOCS = {
    "Çatalzeytin": (41.95, 34.22, 10), "Cide": (41.89, 33.00, 0),
    "Kilyos": (41.25, 29.03, 15), "Şile": (41.18, 29.61, 20), "Riva": (41.23, 29.22, 20),
    "Karasu": (41.11, 30.69, 0), "Amasra": (41.75, 32.39, 330), "İnkumu": (41.69, 32.24, 320),
    "Mugada": (41.70, 32.27, 320), "Çarşamba": (41.27, 36.75, 20), "Terme": (41.25, 36.98, 15),
    "Atakum": (41.33, 36.25, 30), "Kandıra": (41.18, 30.00, 0), "Ordu": (41.00, 37.86, 20),
    "Ayancık": (41.95, 34.58, 0), "Gerze": (41.80, 35.20, 90), "Sinop": (42.04, 35.05, 330),
    "Akçakoca": (41.09, 31.12, 0), "Bulancak": (40.94, 38.23, 0), "Eynesil": (41.06, 39.14, 0),
    "Vakfıkebir": (41.05, 39.28, 0), "Arsin": (40.95, 39.93, 340), "Sürmene": (40.92, 40.11, 330),
    "Of": (40.95, 40.27, 330), "Rize": (41.03, 40.52, 330), "Ereğli": (41.30, 31.40, 330),
    "Zonguldak": (41.46, 31.78, 330),
}


def locate(il, place):
    text = f"{il} {place}"
    for key in sorted(LOCS, key=len, reverse=True):
        if re.search(rf"\b{key}\b", text):
            return key
    return None


def ci(y, s, n=2000):
    """ROC-AUC için %95 bootstrap güven aralığı."""
    rng, aucs = np.random.default_rng(0), []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i):
            aucs.append(roc_auc_score(y[i], s[i]))
    return f"[%95 GA {np.percentile(aucs, 2.5):.2f}–{np.percentile(aucs, 97.5):.2f}]"


def load_incidents(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5 or not re.match(r"20\d\d-\d\d-\d\d$", parts[0]):  # '?' işaretli tarihler dışarıda
            continue
        if parts[4] != "evet":
            continue
        loc = locate(parts[1], parts[2])
        if loc:
            rows.append({"date": pd.Timestamp(parts[0]), "loc": loc, "place": parts[2]})
    return pd.DataFrame(rows).drop_duplicates(["date", "loc"])


def daily(loc, year):
    lat, lon, normal = LOCS[loc]
    df = fetch(lat, lon, start=f"{year}-06-01", end=f"{year}-09-15")
    f = features(df, normal)
    f["risk"] = risk_index(f)
    f = f.between_time("10:00", "19:00").dropna()
    return f.groupby(f.index.date).max()


if __name__ == "__main__":
    inc = load_incidents(sys.argv[1])
    print(f"{len(inc)} olay, {inc['loc'].nunique()} yer")
    days = []
    for (loc, year), g in inc.groupby([inc["loc"], inc["date"].dt.year]):
        d = daily(loc, year)
        d.index = pd.to_datetime(d.index)
        pos = set(g["date"])
        near = {p + pd.Timedelta(days=k) for p in pos for k in (-1, 1)}
        d["label"] = [1 if t in pos else (-1 if t in near else 0) for t in d.index]
        d["loc"], d["year"] = loc, year
        days.append(d[d["label"] >= 0])
    data = pd.concat(days)
    y = data["label"].values
    print(f"pozitif gün {y.sum()}, negatif gün {(y == 0).sum()}")
    print(f"Fizik skoru ROC-AUC: {roc_auc_score(y, data['risk']):.3f} {ci(y, data['risk'].values)}")
    pct = data.groupby(["loc", "year"])["risk"].rank(pct=True)[y == 1]
    print(f"Olay günü, kendi yazının yüzde kaçlık diliminde (medyan): {pct.median():.0%}")

    # Öğrenen model: yıl bazında dışarıda bırakmalı lojistik regresyon (her yıl, diğer yıllarla eğitilip test edilir)
    X = data[["height", "period", "normal", "onshore"]].values
    oof = np.zeros(len(data))
    for yr in sorted(data["year"].unique()):
        te = (data["year"] == yr).values
        m = LogisticRegression(class_weight="balanced").fit(X[~te], y[~te])
        oof[te] = m.predict_proba(X[te])[:, 1]
    print(f"Lojistik model (yıl dışarıda) ROC-AUC: {roc_auc_score(y, oof):.3f} {ci(y, oof)}")
    m = LogisticRegression(class_weight="balanced").fit(X, y)
    print("Katsayılar:", dict(zip(["height", "period", "normal", "onshore"], m.coef_[0].round(2))))

    # Maruziyet: tehlike × denizdeki insan. Sıcak gün ve hafta sonu daha çok insan demek.
    temps = []
    for (loc, year), g in data.groupby(["loc", "year"]):
        lat, lon, _ = LOCS[loc]
        t = requests.get("https://archive-api.open-meteo.com/v1/archive", params={
            "latitude": lat, "longitude": lon, "start_date": f"{year}-06-01", "end_date": f"{year}-09-15",
            "daily": "temperature_2m_max", "timezone": "Europe/Istanbul"}, timeout=30).json()["daily"]
        temps.append(pd.Series(t["temperature_2m_max"], index=pd.to_datetime(t["time"])).reindex(g.index))
    data["temp"] = ((pd.concat(temps) - 20) / 12).clip(0, 1).values
    data["weekend"] = (data.index.dayofweek >= 5).astype(float)
    # Çarpım biçimi: dalga yoksa (tehlike=0) sıcak pazar günü bile risk yükselmez
    data["hazard"] = data["risk"] / 100
    data["hazard_temp"] = data["hazard"] * data["temp"]
    data["hazard_weekend"] = data["hazard"] * data["weekend"]
    FEATS = ["hazard", "hazard_temp", "hazard_weekend"]
    X2 = data[FEATS].values
    oof2 = np.zeros(len(data))
    for yr in sorted(data["year"].unique()):
        te = (data["year"] == yr).values
        oof2[te] = LogisticRegression(class_weight="balanced").fit(X2[~te], y[~te]).predict_proba(X2[te])[:, 1]
    print(f"Tehlike + maruziyet modeli (yıl dışarıda) ROC-AUC: {roc_auc_score(y, oof2):.3f} {ci(y, oof2)}")
    m2 = LogisticRegression(class_weight="balanced").fit(X2, y)
    print("Katsayılar:", dict(zip(FEATS, m2.coef_[0].round(2))))
    data.to_csv(ROOT / "data" / "retro_days.csv")

    # Panel için: katsayılar + seviye eşikleri (olaysız yaz günlerinin %60 ve %85'lik dilimleri)
    logit = X2 @ m2.coef_[0] + m2.intercept_[0]
    neg = logit[y == 0]
    lo, hi = np.percentile(neg, [60, 85])
    print(f"Olay günlerinin %{(logit[y == 1] >= hi).mean() * 100:.0f}'i 'Yüksek', "
          f"%{((logit[y == 1] >= lo) & (logit[y == 1] < hi)).mean() * 100:.0f}'i 'Orta' seviyede")
    (ROOT / "models" / "risk_model.json").write_text(json.dumps({
        "features": FEATS,
        "coef": m2.coef_[0].tolist(), "intercept": float(m2.intercept_[0]),
        "logit_min": float(np.percentile(neg, 1)), "logit_max": float(np.percentile(logit, 99.5)),
        "orta": float(lo), "yuksek": float(hi),
        "auc_year_out": float(roc_auc_score(y, oof2)), "n_events": int(y.sum()), "n_days": int(len(y)),
    }, indent=2), encoding="utf-8")
