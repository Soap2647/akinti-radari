"""Tahmin katmanı: Open-Meteo dalga + rüzgâr verisinden plaj bazında saatlik çeken akıntı risk skoru.

Tehlike: fizik temelli indeks (risk_index). Risk: tehlike × maruziyet, doğrulanmış geçmiş boğulmalarla
eğitilmiş lojistik model (model_select.py seçer, models/risk_model.json'a yazar).
"""
import json
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

# shore_normal: kıyının denize baktığı yön (derece, kuzey=0); world_sites.shore_point ile hesaplandı.
BEACHES = {
    "İnebolu": {"lat": 41.977, "lon": 33.752, "shore_normal": 6},
    "Abana": {"lat": 41.978, "lon": 34.011, "shore_normal": 8},
    "Kandıra (geçmiş olay örneği)": {"lat": 41.147, "lon": 29.999, "shore_normal": 2},
    "Karasu (geçmiş olay örneği)": {"lat": 41.11, "lon": 30.69, "shore_normal": 14},
}

MARINE = "https://marine-api.open-meteo.com/v1/marine"
FORECAST = "https://api.open-meteo.com/v1/forecast"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"


def get_json(url, params, tries=6):
    """Open-Meteo isteği; dakikalık/saatlik sınır aşılırsa bekleyip yeniden dener."""
    for _ in range(tries):
        r = requests.get(url, params=params, timeout=60).json()
        if not r.get("error"):
            return r
        if "limit" not in r.get("reason", ""):
            raise RuntimeError(r.get("reason"))
        time.sleep(65 if "Minutely" in r.get("reason", "") else 900)
    raise RuntimeError("Open-Meteo sınırı aşıldı")


def fetch(lat, lon, start=None, end=None, days=2, hist_model="era5_ocean"):
    """Saatlik dalga yüksekliği/periyodu/yönü ve 10 m rüzgârı tek tabloda döndürür."""
    common = {"latitude": lat, "longitude": lon, "timezone": "Europe/Istanbul"}
    # Geçmiş için ERA5 okyanus yeniden analizi: 2018'den bugüne her yılı tutarlı kapsıyor (0.5° ızgara)
    span = {"start_date": start, "end_date": end} if start else {"forecast_days": days}
    model = {"models": hist_model} if start and hist_model else {}  # None: panelin canlıda kullandığı operasyonel model
    m = get_json(MARINE, {**common, **span, **model, "hourly": "wave_height,wave_period,wave_direction"})["hourly"]
    w = get_json(ARCHIVE if start else FORECAST, {**common, **span,
                 "hourly": "wind_speed_10m,wind_direction_10m,temperature_2m"})["hourly"]
    df = pd.DataFrame(m).merge(pd.DataFrame(w), on="time")
    df["time"] = pd.to_datetime(df["time"])
    return df.set_index("time").apply(pd.to_numeric)  # kıyıya çok yakın hücrelerde null gelebilir


def features(df, shore_normal):
    """Ham veriden modele giren özellikler (hepsi 0-1 arası): 4 tehlike + 2 maruziyet."""
    rel_wave = np.deg2rad(((df["wave_direction"] - shore_normal + 180) % 360) - 180)
    rel_wind = np.deg2rad(((df["wind_direction_10m"] - shore_normal + 180) % 360) - 180)
    onshore_wind = df["wind_speed_10m"] * np.cos(rel_wind)  # km/sa, + ise denizden karaya
    return pd.DataFrame({
        "height": ((df["wave_height"] - 0.3) / 1.2).clip(0, 1),       # 0.3 m → 0, 1.5 m → 1
        "period": ((df["wave_period"] - 3) / 4).clip(0, 1),           # 3 s → 0, 7 s → 1
        "normal": np.clip(np.cos(rel_wave), 0, 1) ** 2,               # kıyıya dik dalga → 1
        "onshore": (onshore_wind / 30).clip(0, 1),                    # 30 km/sa karaya → 1
        # maruziyet: sıcak gün ve hafta sonu = denizde daha çok insan
        "temp": ((df["temperature_2m"].groupby(df.index.date).transform("max") - 20) / 12).clip(0, 1),
        "weekend": (df.index.dayofweek >= 5).astype(float),
    }, index=df.index)


def risk_index(f):
    """0-100 arası fizik temelli risk skoru."""
    return 100 * f["height"] * (0.5 + 0.5 * f["period"]) * (0.3 + 0.7 * f["normal"]) * (0.8 + 0.2 * f["onshore"])


def level(score):
    return pd.cut(score, [-1, 25, 50, 101], labels=["Düşük", "Orta", "Yüksek"])


# Yaz penceresindeki (1 Haz - 15 Eyl) resmî tatiller: Kurban/Ramazan Bayramı arife dahil; 15 Temmuz, 30 Ağustos her yıl
BAYRAM = {2018: [("2018-06-14", "2018-06-17"), ("2018-08-20", "2018-08-24")],
          2019: [("2019-06-03", "2019-06-06"), ("2019-08-10", "2019-08-14")],
          2020: [("2020-07-30", "2020-08-03")], 2021: [("2021-07-19", "2021-07-23")],
          2022: [("2022-07-08", "2022-07-12")], 2023: [("2023-06-27", "2023-07-01")],
          2024: [("2024-06-15", "2024-06-19")], 2025: [("2025-06-05", "2025-06-09")]}


def holidays(year):
    days = {pd.Timestamp(f"{year}-07-15"), pd.Timestamp(f"{year}-08-30")}
    for a, b in BAYRAM.get(year, []):
        days |= set(pd.date_range(a, b))
    return days


def daily_weather(lat, lon, start, end, live):
    """Günlük maks. sıcaklık, yağış ve güneşlenme süresi (maruziyet)."""
    span = {"forecast_days": 3} if live else {"start_date": start, "end_date": end}
    w = get_json(FORECAST if live else ARCHIVE, {
        "latitude": lat, "longitude": lon, "timezone": "Europe/Istanbul", **span,
        "daily": "temperature_2m_max,precipitation_sum,sunshine_duration"})["daily"]
    return pd.DataFrame(w).set_index(pd.to_datetime(w["time"])).drop(columns="time")


def design(d):
    """Model girdileri. d: hazard, hazard_prev, weekend, holiday ve günlük hava sütunları."""
    h = d["hazard"]
    temp = ((d["temperature_2m_max"] - 20) / 12).clip(0, 1)
    off = np.maximum(d["weekend"], d["holiday"])
    sun = (d["sunshine_duration"] / 3600 / 12).clip(0, 1)
    dry = (d["precipitation_sum"] < 1).astype(float)
    return pd.DataFrame({
        "hazard": h, "hazard_temp": h * temp, "hazard_weekend": h * d["weekend"],
        "hazard_prev": d["hazard_prev"], "trend": h - d["hazard_prev"],
        "hazard_off": h * off, "hazard_sun": h * sun, "hazard_dry": h * dry,
    }, index=d.index)


MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "risk_model.json"
MODEL = json.loads(MODEL_PATH.read_text(encoding="utf-8")) if MODEL_PATH.exists() else None
CC_PATH = Path(__file__).resolve().parents[1] / "data" / "case_crossover.json"  # case_crossover.py sonucu
CASE_CROSSOVER = json.loads(CC_PATH.read_text(encoding="utf-8")) if CC_PATH.exists() else None


def model_risk(X):
    """Doğrulanmış olaylarla eğitilmiş lojistik model (model_select.py). Döndürür: (0-100 skor, seviye).
    Seviye eşikleri olaysız yaz günlerinin %60 ve %85'lik dilimleri."""
    logit = X[MODEL["features"]].fillna(0).values @ np.array(MODEL["coef"]) + MODEL["intercept"]
    lo, hi = MODEL["logit_min"], MODEL["logit_max"]
    score = pd.Series(np.clip((logit - lo) / (hi - lo), 0, 1) * 100, index=X.index)
    lvl = pd.Series(np.select([logit >= MODEL["yuksek"], logit >= MODEL["orta"]], ["Yüksek", "Orta"], "Düşük"),
                    index=X.index)
    return score, lvl


def beach_day(name, day, live):
    """Bir plajın bir gününün saatlik tablosu: ham veri + tehlike (0-100) + risk (0-100) + seviye."""
    b, day = BEACHES[name], pd.Timestamp(day)
    prev = day - pd.Timedelta(days=1)
    if live:
        df = fetch(b["lat"], b["lon"], days=3)
    else:
        df = fetch(b["lat"], b["lon"], start=prev.date(), end=day.date())
    w = daily_weather(b["lat"], b["lon"], prev.date(), day.date(), live)
    f = features(df, b["shore_normal"])
    f["hazard"] = risk_index(f) / 100
    d = f[f.index.normalize() == day].copy()
    prev_h = f[f.index.normalize() == prev].between_time("10:00", "19:00")["hazard"]
    d["hazard_prev"] = prev_h.max() if len(prev_h) else d["hazard"].max()
    d["holiday"] = float(day in holidays(day.year))
    for c in w.columns:
        d[c] = w.loc[day, c]
    out = df.loc[d.index].copy()
    out["tehlike"] = (d["hazard"] * 100).round(0)
    out["risk"], out["seviye"] = model_risk(design(d))
    return out


OFFLINE = Path(__file__).resolve().parents[1] / "data" / "offline"


def beach_day_safe(name, day, live):
    """İnternet yoksa da çalışır: her başarılı sonuç diske yazılır, bağlantı koparsa son kayıt döner.
    Döndürür: (tablo, None) ya da (tablo, 'çevrimdışı kayıt açıklaması')."""
    OFFLINE.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"\W+", "_", name).strip("_")
    path = OFFLINE / f"{slug}_{'canli' if live else pd.Timestamp(day).date()}.csv"
    try:
        out = beach_day(name, day, live)
        out.to_csv(path)
        return out, None
    except Exception:
        if not path.exists():
            raise
        out = pd.read_csv(path, index_col=0, parse_dates=True)
        saved = pd.Timestamp(path.stat().st_mtime, unit="s", tz="UTC").tz_convert("Europe/Istanbul")
        return out, f"İnternet yok: {saved:%d.%m.%Y %H:%M} tarihli son kayıt gösteriliyor ({out.index[0]:%d.%m.%Y})."


if __name__ == "__main__":
    tomorrow = pd.Timestamp.now().normalize() + pd.Timedelta(days=1)
    for name in BEACHES:
        df = beach_day(name, tomorrow, live=True)
        print(name, df[["wave_height", "wave_period", "tehlike", "risk", "seviye"]].iloc[::3].round(1).to_string(),
              sep="\n")
