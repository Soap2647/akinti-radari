# Fizibilite: bir plaj için kurulum

> Fiyatlar 29.11.2026 tarihinde Türk satıcılarda (Robotistan, SAMM Market, Akakçe, Hepsiburada, Türk Telekom) yapılan çevrimiçi taramadan alındı, KDV dahildir ve değişebilir. Kaynak linkleri `~/.gem/out` altındaki tarama dosyasında duruyor. Jüriye "yaklaşık" diye söyle.

## Bir plaj ünitesi (pilot yapılandırması)

| Kalem | Neden | Fiyat (TL) |
|---|---|---|
| Raspberry Pi 5, 8 GB | Uç cihaz: görüntü cihazda işlenir, sunucuya video gitmez (KVKK) | ~12.100 |
| Raspberry Pi AI HAT+ (Hailo-8L, 13 TOPS) | Segmentasyonu hızlandırır | ~4.500 |
| Raspberry Pi Camera Module 3 Wide (geniş açı) | Kumsalın geniş bir bölümünü tek kamerada görmek | ~2.600 |
| Resmî 27 W güç adaptörü | Pi 5 + HAT için kararlı güç | ~860 |
| IP66 dış mekân kutusu | Tuz, nem, güneş | ~600 |
| 4G LTE router (TP-Link TL-MR100) | Kıyıda kablolu internet yok; yalnız uyarı metni gider | ~2.100 |
| **Toplam donanım** | | **~22.800** |
| 4G veri (Türk Telekom M2M 10 GB, kamera tarifesi) | Uyarı + günlük durum; video gönderilmez | **~52 / ay** |
| Kırmızı LED uyarı lambası (yalnız cankurtaransız plaj, opsiyonel) | Tahmin "yüksek" iken kamera akıntı görürse yanar | saha keşfinde |

- Plajda zaten bir kamera varsa (belediye canlı yayın kameraları gibi) kamera kalemi düşer, görüntü ağdan alınır.
- Uzak ya da tuzlu yerde dış mekân IP kamera daha uygun (4 MP PoE, ör. Dahua IPC-HFW1431 serisi ~2.900–3.000 TL; uzak sahil için dar açılı/varifokal lens).
- **Yukarıdaki 22.800 TL saha kalemlerini içermiyor:** paslanmaz montaj aparatı, güneşlik ve pasif soğutucu (Pi 5 kapalı kutuda 80 °C'de yavaşlar), parafudr/UPS. Şebekeli bir noktada ünite başına kaba tahmin **~35 bin TL**; şebeke yoksa güneş paneli + akü gerekir ve maliyet belirgin artar. Kesin rakam saha keşfinde çıkar.
- Karşılaştırma için: Jetson Orin Nano Super kiti ~38.600 TL. Pilotta gerekmiyor.

## Hız neden yeterli?

- Akıntı koridoru saniyeler, hatta dakikalar içinde değişir. Sistemin "anlık" olması saniyede 15 kare değil, **birkaç saniyede teyit** demek.
- Laptopta ölçülen hız (960 px kare): RTX 3060 GPU 20,3 kare/sn, yalnız CPU 10,0 kare/sn (`data/eval_detect.json`).
- **Raspberry Pi'de ölçmedik.** Dış kaynaklara göre Pi 5 CPU'da YOLO11n-seg ONNX ile ~6, NCNN ile ~12–13 kare/sn; Hailo-8L ham NPU hızı YOLOv8n-seg için 168 kare/sn, ama maske çözümü CPU'da yapıldığı için uçtan uca hız bunun epey altında. Küçük (n) sürümü eğittik (`src/train_small.py`, `data/small_model.json`, `data/eval_small.json`): RipVIS doğrulamada maske mAP50 0,677 (büyük model 0,68); laptop CPU'sunda yalnız model çıkarımı 640 px'de 26,1 kare/sn (büyük model 13,1), 480 px'de 38,8, ONNX 23,1; olay düzeyinde aynı test videolarında 8/10 akıntı (büyük model de 8/10); yanlış alarm başlangıcı daha sık, saatte 54,4 (büyük model 21,8), ama akıntısız kayıtta alarmda geçen süre %5 (büyük model %36, tek drone videosundaki kalıcı hata bu modelde yok); test küçük, fark belirsiz. Pi'de hız ve doğruluk birlikte ölçülecek; bu pilotun ilk işi.
- Zamansal oylama panelde **süreyle** tanımlı: son 3 saniyedeki kareler, video zaman damgasıyla (`detect.RipDetector(vote_seconds=3.0)`). Kare atlansa ya da cihaz yavaş olsa da pencere 3 sn kalır; demo videosunda iki hızda da ilk uyarı 2,9 sn'de geldi. Değerlendirme betikleri laptoptaki 15 kare/sn işleme hızında 45 kareyi kullanır (aynı 3 sn). Test videolarında akıntı varsa uyarı çoğunlukla pencere dolar dolmaz geliyor (medyan 2,9 sn); proje dosyasındaki "5 saniyenin altında uyarı" hedefi bu.

## Kamera nereye, nasıl?

- **Yükseklik şart.** 2–4 m'lik alçak bir kuleden bakan kamerada öndeki kırılan dalga arkadaki kanalı örter ve uzak su birkaç piksel satırına sıkışır. Hedef: kıyı gerisinde ruhsatlı bir direk, bina ya da tepe, **en az 10–15 m**. Eğitim videoları (RipVIS) da çoğunlukla yüksekten ya da drone ile çekildi; alçak açıya geçişin etkisi pilotta ölçülecek.
- Görüş alanı başına ~100–150 m sahil hedeflenir; daha uzun sahilde ikinci kamera ya da dar açılı lens.
- **Kıyıya yeni direk dikilmez.** 3621 sayılı Kıyı Kanunu kıyıda izinsiz yapıya izin vermiyor. Montaj mevcut ruhsatlı bir kuleye, aydınlatma ya da kamera direğine sökülebilir aparatla yapılır; belediye ve Milli Emlak izni alınır.
- **Kalibrasyon:** kurulumda deniz alanı ve açık deniz yönü ekranda bir kez işaretlenir. Kara üzerindeki ve kıyıya paralel uzanan işaretlemeler (test videolarındaki tek kalıcı yanlış alarmın türü) böylece elenir.

## Uyarı kime, nasıl gider?

- **Gözcü cankurtaran suya bakar, ekrana değil.** Pilotun ikinci fazında uyarı kuledeki telsize sesli anons olarak gider ("Sektör 2, dalgakıran doğusu"); kırmızı koridorlu ekran plaj amirinde ya da ikinci cankurtaranda durur. Bugünkü panel sesli uyarı ve ekranla çalışıyor; telsiz bağlantısı pilotta eklenecek.
- **Cankurtaran olmayan plaj ya da saat:** direkte kırmızı LED uyarı lambası (yalnız tahmin de o saat için "yüksek" diyorsa yanar) ve belediyenin ekranına uyarı. Otomatik siren yok; insansız yerde sık çalan siren kısa sürede ciddiye alınmaz. Lamba tabloda opsiyonel kalem.
- **Kamera göremiyorsa** (sis, gece, kirli lens, düşük kontrast) sistem "ölçüm yapılamıyor" der; susmaz ve asla "güvenli" demez. Tahmin katmanı kameradan bağımsız çalışır.

## Kurulum planı (bir plaj: kurulum ~1 gün, devreye alma ~1 hafta)

1. **Saha keşfi (önce):** kum mu çakıl mı, kule ve cankurtaran var mı, şebeke elektriği, 4G kapsaması, 10–15 m'lik montaj yeri. İnebolu ve Abana bu ölçütlerle doğrulanacak; uymazsa pilotun bir ayağı cankurtaranlı, kumlu bir Karadeniz plajına kaydırılır.
2. **Montaj:** mevcut ruhsatlı yapıya; güç şebekeden.
3. **Kalibrasyon (yarım gün):** deniz alanı maskesi ve açık deniz yönü.
4. **Eşik ayarı (ilk hafta):** cankurtaranın yanlış alarm geri bildirimiyle plaja özel eşik.
5. **Faz 1, gölge mod (sezonun ilk yarısı):** sistem arka planda çalışır ama uyarı vermez; cankurtaranın akıntıyı fark ettiği an ile sistemin fark ettiği an karşılaştırılır. Böylece hiçbir gün mevcut güvenlik önlemi geri çekilmez. Doğrulama cankurtaran gözlem günlüğüyle ve izinli günlerde zararsız boya ya da GPS'li şamandırayla yapılır; drone yalnız SHGM kurallarına uygun, önceden izinli zaman pencerelerinde.
6. **Faz 2, uyarı açık (yalnız Faz 1'de başarı ölçütleri tutarsa):** telsiz anonsu ve cankurtaransız noktada uyarı lambası devreye girer; yanlış alarm ve cankurtaranın uyarıya tepki süresi izlenir.
7. **İleriye dönük tahmin doğrulaması:** günlük dalga tahminleri (T+24 saat) pilot öncesinden başlayarak arşivlenir ve gerçekleşen değerlerle karşılaştırılır. Bugün böyle bir arşiv yok, bu yüzden bir günlük tahmin hatası henüz ölçülmedi.

## Pilot başarı ölçütleri (2027 yazı, gölge mod)

Hedefler pilotun önceden yazılmış başarı ölçütleri; bugün ölçülmüş değil. Sonuçlar her plaj için ayrı raporlanacak.

| Gösterge | Hedef | Nasıl ölçülür |
|---|---|---|
| Akıntı yakalama (Türk kıyısı, olay düzeyi) | ≥ %80 | Cankurtaran gözlem günlüğü + izinli günlerde boya ya da GPS'li şamandırayla doğrulanan akıntılar |
| Yanlış alarm | ≤ 2 alarm başlangıcı / saat ve alarmda geçen süre ≤ %5 | Akıntısız saatlerde cankurtaran geri bildirimi; sistem günlüğü |
| İlk uyarı süresi | medyan ≤ 5 sn | Akıntının görüntüde belirdiği an ile uyarı arasındaki süre (etiketli kayıtlardan) |
| Fark etme süresi kazancı | medyan kazanç ve %95 GA raporlanır (hedef > 0 sn) | Gölge mod: sistemin fark ettiği an ile cankurtaranın fark ettiği an |
| Uç cihaz hızı (Raspberry Pi 5) | ≥ 5 kare/sn (3 sn pencerede ≥ 15 kare) | Sahada, gerçek kamera akışında |
| Cihaz çalışma süresi | sezonun ≥ %95'i | Bekçi zamanlayıcı ve durum günlüğü |
| Tahmin (ileriye dönük) | T+24 saatlik tahminle eşleşmiş uyum > 0,5 | Günlük arşivlenen tahminler + cankurtaran günlüğündeki akıntı ve kurtarma olayları |
| Gizlilik | Diske yazılan karelerin %100'ü anonimleştirmeden geçer; rastgele 100 karelik denetimde tanınabilir yüz = 0 | `src/anonymize.py` (kişi bulanıklaştırma + kurulumda çizilen sabit gizlilik bölgesi) + aylık örneklem denetimi |
| Açık veri | ≥ 50 etiketli, anonim Türk kıyısı akıntı videosu | Sezon sonunda açık erişimde yayın |

## Hukuk, sorumluluk, izinler

- **KVKK:** veri sorumlusu kurulumu yapan belediye; dayanak belediyenin acil yardım ve kurtarma görevi (5393 s. Kanun m.14/1-a; KVKK m.5/2-a, ç). Görüntü kaydedilmez, cihazdan çıkmaz; modelin tek sınıfı "akıntı". Plaj girişlerinde aydınlatma levhası (KVKK m.10). Ayrıntı: HIKAYE.md, "Gizlilik, işletim ve olgunluk".
- **Sorumluluk:** sistem cankurtaranın yerine geçmeyen bir **karar destek aracı**. Belediye ile pilot kullanım protokolü imzalanır; bilinen hata oranları ve kullanım şekli yazılı olur. Türk Borçlar Kanunu m.115 ağır kusurdan sorumsuzluk anlaşmasını geçersiz saydığı için protokol sorumluluğu kaldırmaz; sınırları ve kullanım şeklini tanımlar.
- **İzinler:** montaj için belediye ve Milli Emlak (Kıyı Kanunu); denize girme yasakları valiliğin yetkisinde (5442 s. İl İdaresi Kanunu m.11/C), tahmin çıktısı bu kararlara destek olarak sunulur.

## Lisanslar

Önceki sürümdeki "lisans maliyeti yok" cümlesi eksikti; doğrusu:

| Bileşen | Lisans | Pilot (ticari olmayan kamu Ar-Ge) | Ticarileşirse |
|---|---|---|---|
| Ultralytics YOLO11 | AGPL-3.0 (ya da ücretli Enterprise) | Kod ve model ağırlıkları açık kaynak yayımlanır | Enterprise lisans ya da Apache/MIT lisanslı bir modele geçiş |
| RipVIS veri seti | CC BY-NC 4.0 | Ticari olmayan kullanım, atıf | Pilotta toplanan Türk kıyısı verisiyle yeniden eğitim ya da yazarlardan izin |
| Open-Meteo API | Ticari olmayan kullanım ücretsiz, veri CC BY 4.0 (atıf) | Atıf + yerel önbellek | Ücretli plan ya da Copernicus verisine doğrudan bağlanma |
| ERA5 (Copernicus) | CC BY 4.0 (atıf) | Atıf | Aynı |
| NOAA Storm Events, Natural Earth | Kamu malı | — | — |

## Ölçek ve bakım

- **Pilot (2027 yazı):** İnebolu + Abana, 2 ünite ≈ 46 bin TL donanım (saha kalemleriyle kaba tahmin ~70 bin TL) + ayda ~100 TL veri.
- **Bir il (ör. 10 riskli plaj):** ≈ 230 bin TL donanım, saha kalemleriyle kaba tahmin ~350 bin TL. Sahil Güvenlik kayıtlarına göre yalnız 2012–2022'de 304 kişi öldü.
- **Bakım:** Eylül sonunda söküm ve depolama, Mayıs'ta yeniden montaj ve kalibrasyon; uzaktan güncelleme, bekçi zamanlayıcı (watchdog) ile otomatik yeniden başlatma; kilitli kutu, belediye envanteri ve sigortası.
- **Tahmin verisi:** şu an Open-Meteo (ERA5 ve operasyonel dalga modeli). Pilotta Copernicus'un 2,5 km çözünürlüklü Karadeniz dalga ürününe geçilecek; bugünkü veri Karadeniz için kaba (ERA5 ~50 km).
