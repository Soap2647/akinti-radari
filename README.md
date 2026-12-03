# Çeken Akıntı Radarı

Çeken akıntıda dalga kırılmaz, su sakin görünür. Yüzücü en tehlikeli yeri en güvenli yer sanır. Bu proje iki iş yapar:

1. **Tahmin:** Dalga ve rüzgâr tahmininden, Türkiye kıyısındaki plajlar için saat saat akıntı tehlikesi hesaplar. Cihaz gerekmez.
2. **Tespit:** Plaj kamerasında akıntı koridorunu yapay zekâyla işaretler ve cankurtarana uyarı verir. Görüntü kaydedilmez.

Karar her zaman cankurtaranındır; sistem hiçbir yere "güvenli" demez.

GAZİ AI TECH 2026 finali için Mert Yasin Yılmaz (Kastamonu Üniversitesi, Bilgisayar Mühendisliği Bölümü) tarafından geliştirildi. Başvuru kodu AI-TECH-686.

| | |
|---|---|
| Canlı tahmin uygulaması | https://akinti-radari.betweenus-app.workers.dev |
| Proje sayfası | https://akinti-radari.betweenus-app.workers.dev/hikaye/ |
| Poster (A1) ve teknik özet (A4) | [`poster/poster.pdf`](poster/poster.pdf), [`poster/teknik_ozet.pdf`](poster/teknik_ozet.pdf) |

## Sonuçlar

| Ölçüm | Sonuç | Kaynak |
|---|---|---|
| Eğitimde görülmemiş 10 akıntı videosunda yakalanan | Yapay zekâ 8, klasik optik akış 5 | `data/eval_detect.json`, `data/eval_baseline.json` |
| Akıntısız 5,5 dakikalık kayıtta yanlış alarm | Yapay zekâ 2, klasik yöntem 15 | aynı |
| İlk uyarı süresi (medyan) | 2,9 sn | `data/eval_detect.json` |
| Maske mAP50, RipVIS doğrulama kümesi | 0,68 | [`MODEL_KARTI.md`](MODEL_KARTI.md) |
| Tehlike puanı 10 arttığında boğulma olasılığı, Karadeniz | ×1,31 (70 olay, p = 0,003) | `data/case_crossover.json` |
| Aynı formül, hiç ayarlanmadan ABD kayıtlarında | ×1,65 (291 olay) | aynı |
| Bir plaj için kurulu maliyet | ~35 bin ₺, aylık veri ~52 ₺ | [`FIZIBILITE.md`](FIZIBILITE.md) |

Tahmin doğrulaması zaman tabakalı vaka-çapraz tasarımla yapıldı. Her boğulma günü, aynı plajın aynı ay ve haftanın aynı günüyle karşılaştırıldı; böylece "kalabalık gün zaten çok boğulma demek" etkisi ayıklandı. Sınırlar ve kimin için daha kötü çalışabileceği model kartında yazılı.

## Nasıl çalışır

**Tahmin katmanı** (`src/forecast.py`, `yayin/tahmin_core.js`): Open-Meteo'dan ham dalga yüksekliği, periyodu, yönü ve rüzgâr gelir; akıntı verisi gelmez. Tehlike puanını (0–100) plajın baktığı yön, dalganın geliş açısı, periyot ve rüzgârla kendi formülümüz hesaplar. Boğulma riski ise Karadeniz kayıtlarından öğrenilen bir modelle sıcaklık, tatil ve güneşle birleştirilir (`models/risk_model.json`). Kıyı yönleri Natural Earth kıyı çizgisinden çıkarılır (`src/kiyilar.py`).

**Tespit katmanı** (`src/detect.py`): RipVIS veri setiyle eğitilmiş YOLO11s-seg modeli akıntıyı piksel piksel işaretler. Alarm için 3 saniyelik (45 kare) pencerede karelerin en az %60'ında akıntı görülmesi gerekir; köpük ve gölge böyle elenir. Daha küçük uç cihaz sürümü de var (`models/rip_seg_n.onnx`).

**Gizlilik** (`src/anonymize.py`): Canlı tespit hiçbir kare kaydetmez, dışarıya yalnız uyarı metni çıkar. Veri seti için saklanacak karelerde insanlar diske yazılmadan bulanıklaştırılır.

## Çalıştırmak

Python 3.12 ile:

```
pip install ultralytics opencv-python streamlit altair numpy pandas scipy scikit-learn statsmodels requests qrcode
DEMO_BASLAT.bat
```

`DEMO_BASLAT.bat` cankurtaran panelini (Streamlit, `src/app.py`), proje sayfasını ve canlı kıyı tahminini tarayıcıda açar. İnternet yoksa kayıtlı tahminler gösterilir.

Vatandaş uygulaması (`yayin/`) statik bir sitedir:

```
python -m http.server 8792 --directory yayin     # yerelde
python src/kiyilar.py --yedek                    # çevrimdışı yedek tahmini tazele
npx wrangler deploy                              # Cloudflare Workers'a yayınla
```

Sonuçları yeniden üretmek için veri setlerinin indirilmiş olması gerekir (aşağıya bakın):

```
python src/case_crossover.py    # tahmin doğrulaması
python src/ops_check.py         # aynı test, panelin canlı veri kaynağıyla
python src/train.py             # tespit modeli eğitimi
python src/eval_detect.py       # tespit ölçütleri
python src/eval_baseline.py     # yapay zekâsız klasik taban çizgisi
```

## Klasörler

| Yol | İçerik |
|---|---|
| `src/` | Tahmin, tespit, eğitim, değerlendirme ve anonimleştirme kodu |
| `yayin/` | Vatandaş uygulaması (71 plaj) ve proje sayfası; yayındaki site |
| `web/` | Stanttaki jüri paneli ve Three.js proje sayfası |
| `models/` | Son tespit modeli, uç cihaz modeli (ONNX), risk modeli |
| `data/*.json` | Değerlendirme sonuçları; tablodaki her rakam buradan |
| `poster/`, `sunum/` | Poster, teknik özet, final sunumu |
| `demo/` | İnternetsiz stant için yedek demo videoları |
| `HIKAYE.md`, `FIZIBILITE.md`, `MODEL_KARTI.md` | Stant anlatımı ve jüri soruları, maliyet ve kurulum planı, model kartı |

## Veri ve lisanslar

Ham veri setleri bu repoda yok.

- **RipVIS** (Dumitriu ve ark., CVPR 2025): CC BY-NC 4.0. Ticari olmayan kullanım içindir, atıf zorunludur.
- **NOAA NCEI Storm Events Database:** kamu malı.
- **ERA5 ve Open-Meteo:** CC BY 4.0.
- **Natural Earth:** kamu malı.
- **Ultralytics YOLO11:** AGPL-3.0.
- **Karadeniz boğulma istatistikleri:** Abdüsselam M.S. (2023), Afet ve Risk Dergisi 6(2):535–547, doi:10.35341/afet.1213842.
