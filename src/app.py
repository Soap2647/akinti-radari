from datetime import date, datetime, timedelta
from pathlib import Path
import sys

import altair as alt
import cv2
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
import detect
import forecast

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = ROOT / "models" / "rip_seg.pt"
DEMO_DIR = ROOT / "data" / "demo"
def _beep() -> bytes:
    """Cankurtaran için kısa, iki tonlu uyarı sesi (WAV)."""
    import io
    import wave
    import numpy as np
    sr = 22050
    t = np.arange(int(sr * 0.18)) / sr
    tone = np.concatenate([np.sin(2 * np.pi * 880 * t), np.zeros(int(sr * 0.06)), np.sin(2 * np.pi * 660 * t)])
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((tone * 0.5 * 32767).astype("<i2").tobytes())
    return buf.getvalue()


BEEP_B64 = __import__("base64").b64encode(_beep()).decode()
THRESH_MAP = {"Yüksek": 0.15, "Orta": 0.25, "Düşük": 0.35}

st.set_page_config(page_title="Çeken Akıntı Radarı", layout="wide", page_icon="🌊")
st.title("Çeken Akıntı Radarı — Cankurtaran Paneli")
st.caption(
    'Bu sistem cankurtaranın gözünü güçlendirir, yerini almaz. Hiçbir zaman "güvenli" bilgisi vermez; yalnızca tehlikeyi bildirir.'
)


@st.cache_data(ttl=1800)
def get_forecast(beach: str, mode: str, day: date) -> pd.DataFrame:
    out, offline = forecast.beach_day_safe(beach, day, live=mode == "Yarın (canlı tahmin)")
    out["hour"] = out.index.hour
    out.attrs["offline"] = offline
    out["risk"] = out["risk"].round(0).astype(int)
    out["tehlike"] = out["tehlike"].astype(int)
    out["tehlike_seviye"] = forecast.level(out["tehlike"]).astype(str)
    return out


@st.cache_resource
def get_detector(weights_path: str) -> detect.RipDetector:
    return detect.RipDetector(weights_path, conf=0.25, vote_seconds=3.0)  # pencere süreyle: kare atlama ya da yavaş cihaz süreyi bozmaz


with st.sidebar:
    beach = st.selectbox("Plaj", list(forecast.BEACHES.keys()))
    mode = st.radio("Tahmin", ["Yarın (canlı tahmin)", "Geçmiş bir gün"])
    yesterday = date.today() - timedelta(days=1)
    if mode == "Geçmiş bir gün":
        target_day = st.date_input(
            "Tarih",
            value=min(date(2025, 6, 29), yesterday),
            min_value=date(2018, 1, 1),
            max_value=yesterday,
        )
    else:
        target_day = date.today() + timedelta(days=1)

    videos = sorted(p.name for p in DEMO_DIR.glob("*.mp4")) if DEMO_DIR.exists() else []
    video_name = st.selectbox("Kamera kaydı", videos, index=videos.index("test_RipVIS-048.mp4") if "test_RipVIS-048.mp4" in videos else 0)
    use_fusion = st.checkbox("Tehlikeye göre eşik ayarı (deneysel: doğrulamada yakalamayı artırmadı)", value=False)
    step = st.slider("Oynatma hızı (kare atla)", min_value=1, max_value=5, value=2)

fdf = get_forecast(beach, mode, target_day)
if fdf.attrs.get("offline"):
    st.warning(fdf.attrs["offline"])
if fdf.empty:
    st.warning("Seçilen gün için tahmin verisi bulunamadı.")
    st.stop()

tab_cam, tab_fc = st.tabs(["📹 Kamera — anlık tespit", "📈 Tahmin — saat saat akıntı tehlikesi"])

with tab_fc:
    peak = fdf.loc[fdf["tehlike"].idxmax()]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Akıntı tehlikesi (en yüksek)", f"{int(peak['tehlike'])} ({peak['tehlike_seviye']})")
    m2.metric("En tehlikeli saat", f"{int(peak['hour']):02d}:00")
    m3.metric("Yüksek tehlikeli saat", int((fdf["tehlike_seviye"] == "Yüksek").sum()))
    m4.metric("Boğulma riski (kalabalık dahil)", f"{int(fdf['risk'].max())} ({fdf.loc[fdf['risk'].idxmax(), 'seviye']})")

    bars = alt.Chart(fdf).mark_bar().encode(
        x=alt.X("hour:O", title="Saat", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("tehlike:Q", title="Akıntı tehlikesi (0-100)", scale=alt.Scale(domain=[0, 100])),
        color=alt.Color("tehlike_seviye:N", title="Tehlike",
                        scale=alt.Scale(domain=["Düşük", "Orta", "Yüksek"], range=["#8fb8de", "#f2a541", "#d64545"])),
        tooltip=[alt.Tooltip("hour:O", title="Saat"), alt.Tooltip("tehlike:Q", title="Akıntı tehlikesi"),
                 alt.Tooltip("risk:Q", title="Boğulma riski"),
                 alt.Tooltip("wave_height:Q", title="Dalga (m)", format=".2f"),
                 alt.Tooltip("wave_period:Q", title="Periyot (s)", format=".1f"),
                 alt.Tooltip("wind_speed_10m:Q", title="Rüzgâr (km/sa)", format=".1f")],
    )
    line = alt.Chart(fdf).mark_line(color="#e8eef4", strokeDash=[6, 4], strokeWidth=2.5, point=alt.OverlayMarkDef(color="#e8eef4")).encode(
        x="hour:O", y=alt.Y("risk:Q", scale=alt.Scale(domain=[0, 100])),
        tooltip=[alt.Tooltip("risk:Q", title="Boğulma riski")])
    st.altair_chart((bars + line).properties(height=280), width="stretch")
    cc = forecast.CASE_CROSSOVER
    or_tr, or_us = cc["or_hazard10"]["OR_hazard10_TR"], cc["or_hazard10"]["OR_hazard10_US"]
    st.caption(
        f"**Çubuk — akıntı tehlikesi:** dalga yüksekliği, periyodu, kıyıya geliş açısı ve rüzgârdan fizik temelli skor. "
        f"Kalabalık vekilleri düzeltilerek sınandı: aynı plajda aynı ayın haftanın aynı günleri karşılaştırıldığında, sıcaklık, "
        f"tatil, güneş ve yağış düzeltildiğinde, tehlike her 10 puan arttığında akıntı boğulması olasılığı Karadeniz'de "
        f"×{or_tr[0]:.2f} [%95 GA {or_tr[1]:.2f}–{or_tr[2]:.2f}] (70 doğrulanmış olay), ABD'de ×{or_us[0]:.2f} (291 olay, NOAA). "
        f"**Kesik çizgi — boğulma riski:** tehlike × denizdeki insan (sıcaklık, güneş, yağış, hafta sonu, bayram); "
        f"bu skorun büyük kısmı kalabalıktan gelir. Düşük tehlike, güvenli anlamına gelmez. "
        f"Veri: Open-Meteo.com (CC BY 4.0), ERA5 (Copernicus, CC BY 4.0)."
    )

with tab_cam:
    if not WEIGHTS.exists():
        st.error(f"Model ağırlıkları bulunamadı: {WEIGHTS}")
        st.stop()

    detector = get_detector(str(WEIGHTS))
    cam_hour = datetime.now().hour if mode == "Yarın (canlı tahmin)" else 14
    hour_match = fdf.loc[fdf["hour"] == cam_hour, "tehlike_seviye"]
    seviye = str(hour_match.iloc[0]) if not hour_match.empty else "Orta"
    thresh = THRESH_MAP.get(seviye, 0.25) if use_fusion else 0.25
    detector.set_threshold(thresh)
    st.info(f"Kamera eşiği: {thresh:.2f} · Uyarı önceliği (o saatin akıntı tehlikesi): {seviye}")

    st.session_state.setdefault("run", False)
    st.session_state.setdefault("log", [])

    left_col, right_col = st.columns([3, 2])
    with left_col:
        frame_box = st.empty()
        stats_box = st.empty()
        b1, b2 = st.columns(2)
        b1.button("Başlat", width="stretch", on_click=lambda: st.session_state.update(run=True))
        b2.button("Durdur", width="stretch", on_click=lambda: st.session_state.update(run=False))

    with right_col:
        status_box = st.empty()
        log_box = st.empty()
        sound_box = st.empty()


    def render_log() -> None:
        lines = "\n".join(f"- {item}" for item in st.session_state["log"])
        log_box.markdown(lines or "_Henüz uyarı yok._")


    def reset_video(cap_obj: cv2.VideoCapture) -> None:
        cap_obj.set(cv2.CAP_PROP_POS_FRAMES, 0)
        detector.reset()


    render_log()

    if not st.session_state["run"]:
        status_box.info("İzleniyor")
        if video_name:  # açılış sorusu için: işaretsiz ilk kare ("Burada yüzecek olsanız nereye girerdiniz?")
            cap0 = cv2.VideoCapture(str(DEMO_DIR / video_name))
            ok0, first = cap0.read()
            cap0.release()
            if ok0:
                frame_box.image(cv2.cvtColor(first, cv2.COLOR_BGR2RGB), width="stretch")
    elif not video_name:
        st.warning("data/demo klasöründe .mp4 kaydı bulunamadı.")
    else:
        cap = cv2.VideoCapture(str(DEMO_DIR / video_name))
        reset_video(cap)
        prev_alert = False
        try:
            while st.session_state["run"] and cap.isOpened():
                ok, frame = cap.read()
                if not ok:
                    reset_video(cap)
                    ok, frame = cap.read()
                    if not ok:
                        break

                h, w = frame.shape[:2]
                if w != 960:
                    frame = cv2.resize(frame, (960, int(h * 960 / w)))

                annotated, info = detector.process(frame, t=cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0)
                frame_box.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), width="stretch")

                conf = float(info["confidence"])
                pers = float(info["persistence"])
                flow = info["flow_offshore"]
                flow_txt = f"{flow:.2f}" if flow is not None else "—"
                stats_box.caption(
                    f"Güven: {conf:.2f} | Süreklilik: {pers:.0%} | Açık akış (px/kare): {flow_txt}"
                )

                if info["alert"] and not prev_alert:
                    ts = datetime.now().strftime("%H:%M:%S")
                    msg = f"{ts} — Akıntı koridoru (güven {conf:.2f}, süreklilik {pers:.0%}) · öncelik: {seviye}"
                    st.session_state["log"] = [msg, *st.session_state["log"]][:8]
                    render_log()
                    sound_box.markdown(f'<audio autoplay src="data:audio/wav;base64,{BEEP_B64}"></audio>',
                                       unsafe_allow_html=True)
                prev_alert = bool(info["alert"])

                if info["alert"]:
                    status_box.error(f"ÇEKEN AKINTI — koridoru kontrol et (öncelik: {seviye})")
                elif not info["quality_ok"]:
                    status_box.warning("Ölçüm yapılamıyor: görüntü kalitesi düşük")
                else:
                    status_box.info("İzleniyor")

                for _ in range(step - 1):
                    if not cap.grab():
                        reset_video(cap)
                        break
        finally:
            cap.release()

    st.caption("Görüntü cihazda işlenir, kaydedilmez. Model: Ultralytics YOLO11 (AGPL-3.0), RipVIS verisiyle (CC BY-NC 4.0) eğitildi. Hava/dalga: Open-Meteo.com.")
