# Çeken Akıntı Radarı

Karadeniz plajlarında çeken akıntıyı bir gün önceden tahmin eden ve plaj kamerasında anlık gören, cankurtaran için tasarlanmış iki katmanlı yapay zekâ sistemi. GAZİ AI TECH 2026.

## Demo
`DEMO_BASLAT.bat` dosyasına çift tıkla; panel tarayıcıda açılır. İnternet yoksa kayıtlı tahminler gösterilir. Yedek video: `demo/`.

## Klasörler
| Yol | İçerik |
|---|---|
| `HIKAYE.md` | Stant konuşması (~2:40), jüri soruları ve cevapları, rakamların kaynakları |
| `FIZIBILITE.md` | Bir plaj için maliyet, hız ve kurulum planı |
| `poster/` | A1 poster ve A4 teknik özet (HTML kaynak + PDF) |
| `src/app.py` | Cankurtaran paneli (Streamlit) |
| `src/forecast.py` | Tahmin katmanı: dalga/hava verisi → akıntı tehlikesi (0–100) ve boğulma riski |
| `src/detect.py` | Tespit katmanı: YOLO11-seg + optik akış + zamansal oylama |
| `src/train.py` | RipVIS ile tespit modelinin eğitimi |
| `src/eval_detect.py` | Tespit değerlendirmesi: mAP, ilk uyarı süresi, saatlik yanlış alarm, hız |
| `src/case_crossover.py` | Tahmin doğrulaması: zaman-tabakalı vaka-çapraz tasarım (ana sonuç) |
| `src/ops_check.py` | Aynı testin panelin canlı veri kaynağıyla tekrarı |
| `src/world_sites.py`, `src/world_model.py` | NOAA (ABD) olaylarının kıyıya eşlenmesi, denizler arası test |
| `src/retro_test.py`, `src/model_select.py` | Olay listesi, risk modeli seçimi |
| `src/make_demo_video.py` | Yedek demo videosu ve poster görseli |
| `src/robustness.py` | Vaka-çapraz sağlamlık: kalabalık (LR testi, yıl dışarıda uyum), yalnız dalga yüksekliği taban çizgisi, haber vurgusundan bağımsız olay seçimi → `data/robustness.json` |
| `src/eval_fusion.py` | Tehlikeye göre kamera eşiğinin (0,15/0,25/0,35) test videolarında etkisi → `data/eval_fusion.json` |
| `src/eval_small.py` | Uç cihaz modeli (YOLO11n-seg) olay düzeyinde, aynı videolar ve oylama → `data/eval_small.json` (mAP ve CPU hızı: `src/train_small.py` → `data/small_model.json`) |
| `src/eval_baseline.py` | Yapay zekâsız klasik taban çizgisi (Farnebäck optik akış, eşik yalnız doğrulamada seçilir), aynı videolar ve oylama kuralı → `data/eval_baseline.json` |
| `src/web_scene_data.py` | Proje sayfasının teknik çizim sahnesi için modelin gerçek maske verisini `web/scene_048.json`'a döker |
| `web/index.html` | Proje sayfası (Three.js kaydırma hikâyesi: ham video → teknik çizim → batimetri → su altı → kaçış planı). Yerelde: `python -m http.server 8791 --directory web` |
| `data/incidents_verified.md` | Haberlerden derlenen 81 Karadeniz boğulma olayı (74'ünde akıntı/dalga vurgusu); yeri ve tarihi kesin 70'i analize giriyor |

## Sonuçları yeniden üretmek
```
python src/case_crossover.py        # dalga etkisi (odds oranı), eşleşmiş uyum
python src/ops_check.py             # operasyonel dalga modeliyle aynı test
python src/train.py                 # tespit modeli (RipVIS indirilmiş olmalı)
python src/eval_detect.py           # tespit ölçütleri -> data/eval_detect.json
python src/make_demo_video.py data/demo/RipVIS-026.mp4 0 9
```

## Veri ve lisanslar
- RipVIS (Dumitriu ve ark., CVPR 2025): CC BY-NC 4.0, ticari olmayan kullanım, atıf zorunlu. Veri seti bu klasörden dağıtılmaz.
- NOAA NCEI Storm Events Database (kamu malı), ERA5 / Open-Meteo, Natural Earth (kamu malı), ABD Nüfus Bürosu ilçe merkezleri.
- Abdüsselam M.S. (2023), Afet ve Risk Dergisi 6(2):535–547, doi:10.35341/afet.1213842.
