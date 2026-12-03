"""Jüri sorularına karşı sağlamlık kontrolleri (vaka-çapraz tasarımın üstüne; ana sonuçları değiştirmez).

1) Kalabalık: yalnız maruziyet (sıcaklık, tatil, güneş, kuru gün) modeline dalga tehlikesi eklenince model iyileşiyor mu?
   Olabilirlik oranı testi + yıl dışarıda eşleşmiş uyum (maruziyet / maruziyet+tehlike).
2) Basit taban çizgisi: yalnız dalga yüksekliği, fizik tehlike indeksiyle aynı tasarımda (OR, AIC, uyum).
3) Olay seçimi: haberde akıntı/dalga vurgusu OLMAYAN olaylar da eklenince sonuç değişiyor mu?
Çıktı: data/robustness.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2

from case_crossover import CONF, clogit, concordance, odds, strata
from retro_test import locate

ROOT = Path(__file__).resolve().parents[1]
d = pd.read_csv(ROOT / "data" / "daily_world.csv", index_col=0, parse_dates=True)
out = {}

s = strata(d)
tr = s[s.region == "TR"].copy()
tr["height05"] = tr["height"] * 1.2 / 0.5  # height özelliği 0,3–1,5 m'yi 0–1'e ölçekliyor; bu, 0,5 m'lik artış

# 1) Kalabalık
m0, m1 = clogit(tr, CONF), clogit(tr, ["hazard10"] + CONF)
lr = 2 * (m1.llf - m0.llf)
out["lr_test_hazard_over_exposure"] = {"LR": round(lr, 2), "p": float(chi2.sf(lr, 1))}
dev = tr[tr.year < 2025]
sc = {"maruziyet": np.zeros(len(dev)), "maruziyet+tehlike": np.zeros(len(dev))}
for yr in sorted(dev.year.unique()):
    te = (dev.year == yr).values
    train = dev[dev.year != yr]
    for name, cols in [("maruziyet", CONF), ("maruziyet+tehlike", ["hazard10"] + CONF)]:
        sc[name][te] = dev.loc[te, cols].values @ clogit(train, cols).params
out["concordance_loyo_TR_2018_2024"] = {k: [round(float(x), 3) for x in concordance(dev, v)] for k, v in sc.items()}

# 2) Basit taban çizgisi: yalnız dalga yüksekliği
mh = clogit(tr, ["height05"] + CONF)
out["OR_height05_TR"] = [round(float(x), 4) for x in odds(mh, ["height05"] + CONF, "height05")]
aic = lambda m: 2 * len(m.params) - 2 * m.llf  # noqa: E731
out["AIC"] = {"yukseklik+maruziyet": round(float(aic(mh)), 1), "tehlike+maruziyet": round(float(aic(m1)), 1),
              "maruziyet": round(float(aic(m0)), 1)}
out["concordance_dev_tek_degisken"] = {"yükseklik": [round(float(x), 3) for x in concordance(dev, dev["height"].values)],
                                       "fizik tehlike": [round(float(x), 3) for x in concordance(dev, dev["hazard"].values)]}

# 3) Haber vurgusundan bağımsız olay seçimi: "hayır" olayları da etiketle (veride yeri ve tarihi olanlar)
added = []
for line in (ROOT / "data" / "incidents_verified.md").read_text(encoding="utf-8").splitlines():
    p = [x.strip() for x in line.split("|")]
    if len(p) >= 5 and p[4] == "hayır" and len(p[0]) == 10:
        site = "TR-" + (locate(p[1], p[2]) or "")
        day = pd.Timestamp(p[0])
        hit = (d.index == day) & (d.site == site)
        if hit.any():
            d.loc[hit, "label"] = 1
            added.append(f"{p[0]} {site}")
s_all = strata(d)
tr_all = s_all[s_all.region == "TR"]
m_all = clogit(tr_all, ["hazard10"] + CONF)
out["tum_olaylar"] = {"eklenen": added, "olay_sayisi": int(tr_all.stratum.nunique()),
                      "OR_hazard10": [round(float(x), 4) for x in odds(m_all, ["hazard10"] + CONF, "hazard10")]}

json.dump(out, open(ROOT / "data" / "robustness.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=1))
