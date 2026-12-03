"""web/tahmin.html için internetsiz yedek: aynı iki Open-Meteo isteğini yapıp web/tahmin_yedek.json'a yazar."""
import json
import re
from datetime import datetime
from pathlib import Path

import requests

WEB = Path(__file__).resolve().parents[1] / "web"
beaches = json.loads(re.search(r"window.RADAR_MAP = (.*);", (WEB / "tahmin_harita.js").read_text(encoding="utf-8")).group(1))["beaches"]
common = {"latitude": ",".join(str(b["lat"]) for b in beaches), "longitude": ",".join(str(b["lon"]) for b in beaches),
          "timezone": "Europe/Istanbul", "past_days": 1, "forecast_days": 3}
marine = requests.get("https://marine-api.open-meteo.com/v1/marine",
                      params={**common, "hourly": "wave_height,wave_period,wave_direction"}, timeout=60).json()
forecast = requests.get("https://api.open-meteo.com/v1/forecast", params={**common,
                        "hourly": "wind_speed_10m,wind_direction_10m,temperature_2m",
                        "daily": "temperature_2m_max,precipitation_sum,sunshine_duration"}, timeout=60).json()
assert isinstance(marine, list) and isinstance(forecast, list), (str(marine)[:200], str(forecast)[:200])
(WEB / "tahmin_yedek.json").write_text(json.dumps({"marine": marine, "forecast": forecast, "saved": datetime.now().astimezone().isoformat()}),
                                       encoding="utf-8")
print("yazıldı:", WEB / "tahmin_yedek.json", len(marine), "kıyı")
