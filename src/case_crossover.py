"""Dalga, boğulma riskini kalabalıktan bağımsız olarak artırıyor mu? Zaman-tabakalı vaka-çapraz tasarım.

Tasarım ÇALIŞTIRMADAN önce sabitlendi (2026-11-29):
- Her olay günü bir tabaka. Kontrol günleri: aynı yer, aynı yıl, aynı ay, haftanın aynı günü (olay günleri hariç).
  Böylece yer, mevsim ve hafta içi/sonu farkı tasarım gereği sabit kalır.
- Koşullu lojistik regresyon. Birincil sonuç: Türkiye'de fizik tehlike indeksinin (0-100) 10 puanlık artışı için
  odds oranı; sıcaklık (5 °C), resmî tatil, güneşlenme (saat/12) ve kuru gün için düzeltilmiş. İkincil: ABD, ikisi birlikte.
- Öğrenen tehlike: ham dalga özellikleri (yükseklik, periyot, kıyıya diklik, karaya rüzgâr) üzerinde koşullu lojistik,
  ABD + Türkiye'nin test yılı dışındaki verisiyle eğitilir. Ölçüt: eşleşmiş uyum (matched concordance), yani her
  tabakada olay gününün kontrol günlerinden yüksek skorlanma oranı; 0.5 = yazı tura. Kalabalık bu ölçütü şişiremez.
  Seçim Türkiye 2018-2024'te yıl dışarıda; öğrenen model fizik indeksini >= 0.01 geçerse seçilir. 2025 son sınav.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from statsmodels.discrete.conditional_models import ConditionalLogit

ROOT = Path(__file__).resolve().parents[1]
RAW = ["height", "period", "normal", "onshore"]
CONF = ["temp5", "holiday", "sun", "dry"]


def strata(d):
    """Olay + eşleşmiş kontrol günleri; her satıra tabaka kimliği verir."""
    d = d.copy()
    d["date"] = d.index
    d["key"] = d["site"] + "|" + d["date"].dt.strftime("%Y-%m") + "|" + d["date"].dt.dayofweek.astype(str)
    cases = d[d["label"] == 1]
    ctrl = d[d["label"] == 0].groupby("key")
    rows = []
    for i, c in enumerate(cases.itertuples()):
        if c.key not in ctrl.groups:
            continue
        ref = ctrl.get_group(c.key)
        g = pd.concat([cases.loc[[c.Index]][cases.loc[[c.Index]]["site"] == c.site], ref])
        g["stratum"] = i
        rows.append(g)
    s = pd.concat(rows)
    s["hazard10"] = s["hazard"] * 10  # 10 puanlık artış
    s["temp5"] = s["temperature_2m_max"] / 5
    s["sun"] = s["sunshine_duration"] / 3600 / 12
    s["dry"] = (s["precipitation_sum"] < 1).astype(float)
    return s.reset_index(drop=True)


def clogit(s, cols):
    m = ConditionalLogit(s["label"].values, s[cols].values, groups=s["stratum"].values).fit(disp=0)
    return m


def odds(m, cols, name):
    i = cols.index(name)
    b, se = m.params[i], m.bse[i]
    return np.exp(b), np.exp(b - 1.96 * se), np.exp(b + 1.96 * se), m.pvalues[i]


def concordance(s, score):
    """Her tabakada olay günü kontrol günlerinden yüksek mi? (eşitlik 0.5). Tabaka ortalaması + bootstrap GA."""
    vals = []
    for _, g in s.assign(score=score).groupby("stratum"):
        c, r = g.loc[g["label"] == 1, "score"].iloc[0], g.loc[g["label"] == 0, "score"].values
        vals.append(((r < c).sum() + 0.5 * (r == c).sum()) / len(r))
    vals = np.array(vals)
    rng = np.random.default_rng(0)
    boot = [rng.choice(vals, len(vals)).mean() for _ in range(2000)]
    return vals.mean(), np.percentile(boot, 2.5), np.percentile(boot, 97.5), len(vals)


def fmt(t):
    return f"{t[0]:.3f} [%95 GA {t[1]:.2f}–{t[2]:.2f}] (n={t[3]} olay)"


if __name__ == "__main__":
    d = pd.read_csv(ROOT / "data" / "daily_world.csv", index_col=0, parse_dates=True)
    s = strata(d)
    out = {}
    print("Tabakalar:", s.groupby("region")["stratum"].nunique().to_dict(),
          "| ortalama kontrol günü:", round(s[s.label == 0].groupby("stratum").size().mean(), 1))

    # 1) Dalga etkisi, kalabalık sabitken
    cols = ["hazard10"] + CONF
    for reg, sub in [("TR", s[s.region == "TR"]), ("US", s[s.region == "US"]), ("TR+US", s)]:
        m = clogit(sub, cols)
        o = odds(m, cols, "hazard10")
        out[f"OR_hazard10_{reg}"] = o
        print(f"{reg:6s} tehlike +10 puan -> boğulma odds oranı {o[0]:.2f} [%95 GA {o[1]:.2f}–{o[2]:.2f}], p={o[3]:.4f}")
    # Türkiye ile ABD'de etki farklı mı?
    s["hz_tr"] = s["hazard10"] * (s["region"] == "TR")
    m = clogit(s, cols + ["hz_tr"])
    o = odds(m, cols + ["hz_tr"], "hz_tr")
    print(f"Fark testi (TR/ABD oranı) {o[0]:.2f} [%95 GA {o[1]:.2f}–{o[2]:.2f}], p={o[3]:.3f}")

    # 2) Eşleşmiş uyum: fizik indeksi vs öğrenen tehlike vs yalnız maruziyet (Türkiye, yıl dışarıda)
    tr = s[s.region == "TR"]
    dev = tr[tr.year < 2025]
    res = {"fizik": concordance(dev, dev["hazard"].values)}
    learned = np.zeros(len(dev))
    expo = np.zeros(len(dev))
    for yr in sorted(dev.year.unique()):
        te = (dev.year == yr).values
        train = s[~((s.region == "TR") & (s.year == yr)) & (s.year < 2025)]
        m = clogit(train, RAW + CONF)
        learned[te] = dev.loc[te, RAW].values @ m.params[:len(RAW)]  # yalnız dalga kısmı
        me = clogit(train, CONF)
        expo[te] = dev.loc[te, CONF].values @ me.params
    res["öğrenen"] = concordance(dev, learned)
    res["yalnız maruziyet"] = concordance(dev, expo)
    for k, v in res.items():
        print(f"Türkiye 2018-2024 eşleşmiş uyum, {k:16s}: {fmt(v)}")
    best = "öğrenen" if res["öğrenen"][0] >= res["fizik"][0] + 0.01 else "fizik"
    print("Seçilen tehlike skoru:", best)

    # 3) 2025 son sınav
    t25 = tr[tr.year == 2025]
    if best == "öğrenen":
        m = clogit(s[s.year < 2025], RAW + CONF)
        sc = t25[RAW].values @ m.params[:len(RAW)]
    else:
        sc = t25["hazard"].values
    r25 = concordance(t25, sc)
    print(f"2025 son sınav eşleşmiş uyum ({best}): {fmt(r25)}")

    # Kullanım için: seçilen tehlike modelinin katsayıları tüm verilerle
    m = clogit(s, RAW + CONF)
    json.dump({"secilen": best, "raw_coef": dict(zip(RAW, m.params[:len(RAW)].tolist())),
               "conf_coef": dict(zip(CONF, m.params[len(RAW):].tolist())),
               "or_hazard10": {k: list(map(float, v)) for k, v in out.items()},
               "concordance_dev": {k: list(map(float, v)) for k, v in res.items()},
               "concordance_2025": list(map(float, r25))},
              open(ROOT / "data" / "case_crossover.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
