# Model kartı: Çeken Akıntı Radarı

Sorumlu yapay zekâ pratiği olarak model kartı (Mitchell ve ark., 2019, "Model Cards for Model Reporting", FAT* '19). Sürüm: 29 Kasım 2026.

## 1. Ne için var, ne için değil

| | |
|---|---|
| **Amaç** | Cankurtarana ve belediyeye, plajdaki çeken akıntı tehlikesi hakkında **ek bir göz**: bir gün önceden saat saat akıntı tehlikesi, o anda kamerada akıntı koridoru. |
| **Kullanıcı** | Eğitimli cankurtaran, plaj amiri, belediye. Halka doğrudan "girebilirsiniz / giremezsiniz" demez. |
| **Kapsam dışı** | "Burası güvenli" kararı vermek (sistem bunu hiçbir zaman söylemez); cankurtaranın yerine geçmek; kişileri tanımak, saymak ya da izlemek; ceza ya da yasak kararını tek başına vermek; gece ve kamera görüş alanı dışı. |

## 2. Modeller

| Katman | Model | Girdi | Çıktı |
|---|---|---|---|
| Tespit | YOLO11s-seg (Ultralytics), RipVIS ile ince ayar; tek sınıf: `rip` | Plaj kamerası karesi | Akıntı maskesi; 3 sn'lik zamansal oylamayla alarm |
| Uç cihaz sürümü | YOLO11n-seg, aynı veriyle (`src/train_small.py`); doğrulamada maske mAP50 0,677, laptop CPU'sunda büyük modelin iki katı hız (`data/small_model.json`, `data/eval_small.json`) | Aynı | Aynı |
| Tahmin | Fizik tabanlı tehlike indeksi (dalga yüksekliği, periyot, kıyıya geliş açısı, kıyıya esen rüzgâr); öğrenen model denendi, geçemedi | Open-Meteo dalga ve hava tahmini | Saat saat 0–100 tehlike; ayrıca kalabalık dahil boğulma riski |
| Kayıt yolunda gizlilik | YOLO11s-seg (COCO), yalnız `person` sınıfı (`src/anonymize.py`) | Diske yazılacak kare | İnsanları bulanıklaştırılmış kare |

## 3. Ölçülmüş performans (ayrıntı: HIKAYE.md, `data/*.json`)

| Ölçüt | Değer | Not |
|---|---|---|
| Maske mAP50, RipVIS doğrulama (4.349 kare) | 0,68 (mAP50-95 0,27) | Model seçimi de bu kümede; biraz iyimser olabilir |
| Olay düzeyi yakalama, test (3 sn'den uzun 10 akıntılı video) | 8/10, %95 GA 44–97 | Test küçük |
| İlk uyarı | medyan 2,9 sn (pencere dolar dolmaz), en geç 15,1 sn | |
| Yanlış alarm, akıntısız test (6 video, 5,5 dk) | 2 alarm başlangıcı; alarmda süre %36 (tamamına yakını tek drone videosu), diğer 5 videoda %1 | |
| Klasik taban çizgisi (yapay zekâsız optik akış, `src/eval_baseline.py`), aynı test | 10 akıntının 5'i; saatte 163 yanlış alarm başlangıcı (YOLO: 8/10, 21,8) | Kural ve eşik önceden yazıldı, eşik yalnız doğrulamada seçildi |
| Uç cihaz modeli (YOLO11n-seg) | maske mAP50 0,677; olay düzeyinde aynı test videolarında 8/10 akıntı (büyük model de 8/10); yanlış alarm başlangıcı daha sık, saatte 54,4 (büyük model 21,8), ama akıntısız kayıtta alarmda geçen süre %5 (büyük model %36, tek drone videosundaki kalıcı hata bu modelde yok); test küçük, fark belirsiz; laptop CPU 26,1 kare/sn (yalnız model) | Raspberry Pi'de ölçülmedi |
| Tahmin: tehlike +10 puan | Karadeniz ×1,31 [1,09–1,58], p = 0,003 (70 olay); ABD ×1,65 (291 olay) | Vaka-çapraz; kalabalık vekilleri düzeltildi |

## 4. Bilinen sınırlar ve kimin için daha kötü çalışabilir

- **Türkiye kıyısında test edilmedi.** Eğitim ve test videoları RipVIS'ten (ABD, Romanya Karadeniz kıyısı ve diğerleri); çoğu yüksekten ya da drone ile çekildi. Alçak açılı sabit kamerada performans düşebilir.
- **Görüş koşulları:** güneş parlaması, sis, yağmur, lens tuzlanması ve gece. Görüntü kalitesi düşükse sistem "ölçüm yapılamıyor" der.
- **Akıntı türleri:** yapı kenarı (mahmuz, dalgakıran) ve fırtına sonrası akıntılar tahmin formülünde ayrıca yok.
- **Tahmin doğrulaması** gün düzeyinde ve gerçekleşen dalga verisiyle yapıldı; bir günlük tahmin hatası ve saatlik doğruluk ölçülmedi.
- **Plajlar arası eşitsizlik:** kumlu, dalgaya açık plajlarda iyi; çakıllı, yapılı ya da kamera açısı kötü plajlarda zayıf olabilir. Pilot sonuçları her plaj için ayrı raporlanacak.

## 5. Etik riskler ve önlemler

| Risk | Önlem | Durum |
|---|---|---|
| Sahte güven ("sistem susuyorsa güvenli") | Sistem asla "güvenli" demez; "Düşük tehlike, güvenli anlamına gelmez" notu; cankurtaran eğitimi: sistem yalnız ek göz | Panelde var |
| Gizlilik (plajda insanlar) | Canlı tespit kaydetmez; modelin insan sınıfı yok; veri seti için saklanacak her kare önce cihazda anonimleştirilir; KVKK aydınlatma levhası; veri sorumlusu belediye | Anonimleştirme kodu çalışıyor (`src/anonymize.py`, `poster/anonimlestirme_ornegi.jpg`). Elle kontrol (33 videonun orta karesi, `data/anonimlestirme_kontrol.json`): insanların seçilebildiği 5 karede gözle saydığım 22 kişinin 22'si bulanıklaştı; 3 geniş drone karesinde birkaç piksel boyundaki figürleri bulamadı (karo yöntemi de bulamadı). Bu boyda yüz seçilmez, yine de güvence olarak kurulumda çizilen sabit gizlilik bölgesi (kum, yürüyüş yolu) her karede bulanıklaştırılır (`anonymize(zone=...)`, `poster/gizlilik_bolgesi_ornegi.jpg`) |
| Otomasyon önyargısı | Karar her zaman cankurtaranda; uyarı öncelik bilgisi verir, eylemi dikte etmez | Tasarım ilkesi |
| Alarm yorgunluğu | 3 sn zamansal oylama; yanlış alarm hem sayı hem süre olarak izlenir; plaja özel eşik ayarı (ilk hafta) | Oylama kodda; izleme pilotta |
| Arıza | Kalite kontrolü ("ölçüm yapılamıyor"), bekçi zamanlayıcı ile yeniden başlatma; tahmin kameradan bağımsız | Kalite kontrolü kodda |
| Siber güvenlik | Video cihazdan çıkmaz; dışarıya yalnız uyarı metni (TLS); uzaktan erişim yalnız anahtarlı VPN; imzalı güncelleme; varsayılan parolalar kapalı | Pilotta |
| Hesap verebilirlik | Uyarıların meta verisi (zaman, konum, güven, öncelik; görüntü yok) denetim için tutulur; belediye ile pilot protokolü; kod ve ağırlıklar açık kaynak (AGPL-3.0) | Pilotta |

## 6. Veri ve lisans

RipVIS (CC BY-NC 4.0, ticari olmayan kullanım), Open-Meteo (CC BY 4.0), ERA5 / Copernicus (CC BY 4.0), NOAA Storm Events ve Natural Earth (kamu malı), Ultralytics YOLO11 (AGPL-3.0). Haber derlemesi olay listesi yalnız tarih, il, yer ve can kaybı sayısı içerir; kişi adı yok.
