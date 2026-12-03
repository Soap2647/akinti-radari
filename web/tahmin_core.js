// Çeken Akıntı Radarı — tahmin çekirdeği. src/forecast.py ile birebir aynı formül (features, risk_index, design, model_risk).
// Open-Meteo yalnız ham dalga ve rüzgâr verir; akıntı tehlikesi burada hesaplanır.
(function (root) {
  const clip = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const rel = (dir, normal) => ((((dir - normal + 180) % 360) + 360) % 360) - 180; // Python'daki % ile aynı
  const rad = (d) => (d * Math.PI) / 180;

  // MODELS.risk = models/risk_model.json (70 doğrulanmış Karadeniz olayıyla eğitilen lojistik model)
  const RISK = {
    features: ["hazard", "hazard_temp", "hazard_off", "hazard_prev", "trend", "hazard_sun", "hazard_dry"],
    coef: [-2.7746887635300395, 4.835767176393572, 4.847888282374145, -1.2215356183549066, -1.5531531451751288, 2.137981112477091, -0.8639062683596813],
    intercept: -0.4145223725115891, logit_min: -1.3142729677515461, logit_max: 2.5575047765381864,
    orta: -0.3688941274178546, yuksek: 0.06339985758121161,
  };

  // Bir saatlik ham veri → 4 bileşen ve 0-100 tehlike (forecast.features + risk_index)
  function hazard(raw, shoreNormal) {
    const { wave_height: H, wave_period: T, wave_direction: D, wind_speed_10m: U, wind_direction_10m: W } = raw;
    if ([H, T, D, U, W].some((v) => v === null || v === undefined || Number.isNaN(v))) return null;
    const relWave = rel(D, shoreNormal), relWind = rel(W, shoreNormal);
    const onshoreWind = U * Math.cos(rad(relWind));
    const f = {
      height: clip((H - 0.3) / 1.2),
      period: clip((T - 3) / 4),
      normal: Math.pow(clip(Math.cos(rad(relWave))), 2),
      onshore: clip(onshoreWind / 30),
    };
    const score = 100 * f.height * (0.5 + 0.5 * f.period) * (0.3 + 0.7 * f.normal) * (0.8 + 0.2 * f.onshore);
    return { ...f, relWave, relWind, onshoreWind, score };
  }

  const hazardLevel = (s) => (s <= 25 ? "Düşük" : s <= 50 ? "Orta" : "Yüksek"); // pd.cut([-1,25,50,101])

  // Boğulma riski: tehlike × maruziyet (forecast.design + model_risk). h, hPrev 0-1 arası.
  function risk(h, hPrev, day) {
    const temp = clip((day.temperature_2m_max - 20) / 12);
    const off = Math.max(day.weekend, day.holiday);
    const sun = clip(day.sunshine_duration / 3600 / 12);
    const dry = day.precipitation_sum < 1 ? 1 : 0;
    const x = { hazard: h, hazard_temp: h * temp, hazard_off: h * off, hazard_prev: hPrev, trend: h - hPrev, hazard_sun: h * sun, hazard_dry: h * dry };
    const terms = RISK.features.map((k, i) => ({ name: k, value: x[k], coef: RISK.coef[i], product: x[k] * RISK.coef[i] }));
    const logit = RISK.intercept + terms.reduce((a, t) => a + t.product, 0);
    const score = clip((logit - RISK.logit_min) / (RISK.logit_max - RISK.logit_min)) * 100;
    const level = logit >= RISK.yuksek ? "Yüksek" : logit >= RISK.orta ? "Orta" : "Düşük";
    return { temp, off, sun, dry, terms, logit, score, level };
  }

  // Resmî tatil (forecast.holidays): 15 Temmuz, 30 Ağustos + bilinen bayramlar
  const BAYRAM = { 2026: [["2026-03-19", "2026-03-22"], ["2026-05-26", "2026-05-30"]], 2027: [["2027-03-08", "2027-03-11"], ["2027-05-15", "2027-05-19"]] };
  function isHoliday(iso) {
    const y = +iso.slice(0, 4), md = iso.slice(5, 10);
    if (md === "07-15" || md === "08-30") return 1;
    return (BAYRAM[y] || []).some(([a, b]) => iso >= a && iso <= b) ? 1 : 0;
  }

  const api = { clip, rel, hazard, hazardLevel, risk, isHoliday, RISK };
  if (typeof module !== "undefined") module.exports = api;
  else root.RadarCore = api;
})(this);
