# Çeken Akıntı Radarı — Hikaye ve Sunum

## Tek cümle
Denizde en sakin görünen yer çoğu zaman en tehlikeli yerdir. Çeken Akıntı Radarı, cankurtaranın göremediğini görür.

## Hikayenin omurgası
Jüriye önce bir soru soruyorsun, cevabı sonra yapay zekâ veriyor. Her şey bu tek ana dayanıyor:

1. **Soru:** "Burada yüzecek olsanız nereye girerdiniz?" Jüri sakin görünen yeri gösterir.
2. **Ters köşe:** Model tam orayı kırmızıya boyar. Sakin görünen yer akıntı koridorudur.
3. **Bedel:** 2012–2022'de 648 kişi kapıldı, 304 kişi öldü; kapılanların üçte biri çocuk.
4. **Neden çözülmedi:** Yasak "hangi plaj, hangi saat" bilmiyor, cankurtaran da her yere aynı anda bakamıyor.
5. **Çözüm:** Yarını tahmin eden ve bugünü gören iki katman; tahmin saati, kamera yeri söylüyor.
6. **Güven:** Sistem asla "güvenli" demiyor ve insanı değil suyu izliyor.
7. **Kapanış:** Bugün laptopta çalışıyor, 2027 yazında İnebolu ve Abana'da sahada olacak.

Demo sona saklanmıyor, açılışın kendisi oluyor. Jüri ilk 20 saniyede hem problemi hem çözümü kendi gözüyle görüyor.

---

## Stant konuşması (~2:40, ~360 kelime)
Final sahnede değil stantta: jüri üyesi stantı ziyaret ediyor, sunum poster başında yapılıyor ve resmî bir dakika sınırı yok (ai.gazi.edu.tr kılavuzu). Kılavuz altı başlık bekliyor: problem, çözüm, yapay zekânın rolü, özgünlük, uygulanabilirlik, beklenen katkı. Bloklar bu sırayla. Final puanı: özgünlük 25, yapay zekânın katkısı 25, uygulanabilirlik 20, etki 20, sunum ve cevaplar 10; ön değerlendirme puanı finale eklenmiyor. Jüri acele ediyorsa 30 saniyelik versiyona geç. Ezberleme, akışı öğren; köşeli parantez içindekiler sahne yönü.

**[0:00] Açılış ve problem. Panel açık, Kamera sekmesinde test videosu (test_RipVIS-048) işaretsiz ilk karede duruyor. Jüriye dön.**
> Size bir plaj göstereyim. Burada yüzecek olsanız, nereye girerdiniz?

*[2 saniye bekle. Genelde dalganın kırılmadığı sakin bölgeyi gösterirler.]*

> Çoğumuz şurayı seçeriz, dalganın olmadığı sakin yeri.

*[Videoyu oynat, kırmızı koridor belirir.]*

> İşte orası çeken akıntı. Su orada sakin görünüyor, çünkü dalga kırılmıyor ve su açığa doğru akıyor. İnsanlar en tehlikeli yeri en güvenli yer sanıyor.

**[0:25] Problem**
> 2012 ile 2022 arasında Karadeniz kıyılarında 648 kişi denize girip bu sulara kapıldı, 304'ü geri dönmedi. Her üç kapılandan biri 18 yaşından küçük, yani bir çocuk. Bugün elimizde il geneli yasak ve cankurtaranın gözü var; ikisi de tehlikenin hangi saatte, kıyının neresinde olduğunu söyleyemiyor.

**[0:45] Çözüm ve yapay zekânın rolü**
> Çeken Akıntı Radarı iki katmanlı. Gördüğünüz kamera katmanı bir derin öğrenme modeli. Akıntının tek bir rengi ya da basit bir kuralı yok: kırılmayan dalga, koyu su ve açığa sürüklenen köpük birlikte bir desen oluşturuyor, model bu deseni öğrendi. Tek kareye güvenmiyor, üç saniye tutarlı görmeden alarm vermiyor. Öbür katman bir gün önceden çalışıyor: dalga ve rüzgâr tahmininden her plaj için yarının akıntı tehlikesini saat saat hesaplıyor. Tahmin ne zaman, kamera nereye bakılacağını söylüyor.

**[1:15] Kanıt. Tahmin sekmesini aç: Geçmiş bir gün → Kandıra → 29 Haziran 2025.**
> Tahmin tarafını 361 gerçek akıntı olayında sınadım; 70'i Karadeniz'deki boğulmalar. Her olayı aynı plajın aynı ayında, haftanın aynı günleriyle karşılaştırdım: tehlike her 10 puan arttığında boğulma olasılığı Karadeniz'de yüzde 31 artıyor. Ekrandaki gün 29 Haziran 2025, pazar: Kandıra'da bir kişi boğuldu. Tehlike bütün öğleden sonra 80'in üstündeydi. Kamerayı da hiç görmediği videolarda sınadım: on akıntının sekizini yaklaşık üç saniyede buldu. Yapay zekâsız klasik bir kural aynı videolarda beşini buldu, saatte 163 yanlış alarmla; model 22'yle. Açık söyleyeyim: tahminde makine öğrenmesi fizik formülünü geçemedi; ben de yapay zekâyı işe yaradığı yerde, kamerada kullandım.

**[2:00] Özgünlük**
> Dünyada parçalar var: ABD ve Kore akıntıyı dalga tahmininden öngörüyor, İsrail'de bir şirket kamerada arıyor. Ben ikisini tek sistemde birleştirdim ve tahmini Karadeniz'in kendi boğulma kayıtlarıyla sınadım.

**[2:10] Uygulanabilirlik ve güven**
> Bir plaj için donanım yaklaşık 23 bin lira, veri ayda 52 lira. Görüntü kaydedilmiyor, cihazdan çıkmıyor; model yalnız suyu tanıyor. Ve sistem asla "burası güvenli" demiyor, yalnızca tehlikeyi gösteriyor.

**[2:20] Kapanış: beklenen katkı**
> 2027 yazında Kastamonu'da, İnebolu ve Abana'da gerçek kamerayla pilot kuracağım; pilotun çıktısı Türkiye kıyısından etiketli bir akıntı veri seti olacak. Kastamonu'yu bilerek seçtim: orada akıntıya kapılanların yarıdan fazlası hayatını kaybediyor. Başta seçtiğiniz o sakin yeri cankurtaranın birkaç saniye erken fark etmesi bir hayat demek. Radar o birkaç saniyeyi kazandırmak için var.

---

## 30 saniyelik stant versiyonu
Sergide önünden geçen ziyaretçi ve gazeteci için:

> Karadeniz'de 2012 ile 2022 arasında 304 kişi akıntıya kapılıp boğuldu. Akıntının olduğu yer daha sakin göründüğü için insanlar tam oraya giriyor. Bu sistem plaj kamerasında akıntıyı birkaç saniyede bulup cankurtarana kırmızıyla gösteriyor, dalga tahmininden de ertesi günün akıntı tehlikesini saat saat hesaplıyor. *[Videoyu göster.]*

---

## Ana metne göre neleri değiştirdim, neden

| Eski | Yeni | Neden |
|---|---|---|
| "Son 10 yılda 304 kişi" | "2012 ile 2022 arasında" | Veri 2022'de bitiyor, 2026'da "son 10 yıl" demek yanlış olur. Bir jüri üyesi yakalarsa tüm rakamlara güven gider. (30 sn versiyonda da aynı dönem söyleniyor.) |
| "Neredeyse üçte ikisi 30 yaşın altındaydı" | "Kapılanların üçte ikisi 30 yaşında ya da daha genç" | Kaynak kapılanlardan (vakalardan) söz ediyor, ölümlerden değil: 439/648 = %68, "30 yaş ve altı". |
| "Ben de orada okuyorum" | çıkarıldı | Kişisel bağ kullanmama kararın. |
| Demo 4. paragrafta | Demo açılışta | En güçlü anı başa almak dikkatini kaçıran jüriyi de yakalar. |
| "Bu sayının bir tane bile artmaması" | "Birkaç saniye erken fark etmek" | 304, 2012-2022 dönemine ait kapalı bir sayı, mantıken artamaz. Yeni kapanış ölçülebilir bir hedefe bağlı (pilottaki "fark etme süresi" ölçütü). |
| 7 paragraf × 20 sn | 7 blok, ~2 dk | Eskisi demo hariç 2:20'yi buluyordu. |

## Rakamların kaynağı (makaleden birebir kontrol edildi)
Abdüsselam, M. S. (2023). Çeken Akıntılar ve Karadeniz'de Boğulma Olaylarının İncelenmesi. *Afet ve Risk Dergisi*, 6(2), 535–547. https://doi.org/10.35341/afet.1213842

| Söylenecek | Makalede | Durum |
|---|---|---|
| 2012–2022, 12 il, 554 olay, 648 kişi, 304 ölüm | Öz, s. 535 | ✅ |
| 30 yaş ve altı: 439 kişi, %68 | s. 540 | ✅ ("üçte ikisi" doğru) |
| 18 yaş altı: 212 kişi, %33 | s. 540 | ✅ ("her üç kişiden biri çocuk") |
| Kastamonu'da kapılanların %60'tan fazlası ölüyor | s. 542 | ✅ (Sakarya, Düzce, Zonguldak, Trabzon, Kastamonu, Giresun) |
| Temmuz 101, Ağustos 107 olay | s. 540 | ✅ (yedek rakam) |
| "2012'de 18, 2022'de 93" | Yalnız "yılda en az 18, en fazla 93" | ❌ Söyleme. Yıllık seri sadece grafikte var; metin pandemide 16'ya düştüğünü de yazıyor. |
| "En fazla vaka Samsun'da" | En çok can kaybı Samsun'da | ⚠️ "En çok can kaybı" de |

**Karadeniz verisi: proje dosyasındaki bir iddiayı düzelt**
Dumitriu ve ark. (2023, arXiv:2504.02558) test videolarını şöyle tanımlıyor: "a Black Sea beach site in Eforie Nord, Romania" (drone kaydı). Bu videolar sonradan RipVIS'e eklendi. Yani RipVIS'te Karadeniz görüntüsü **var**. Proje dosyasındaki "RipVIS: Karadeniz'e kalibre değil" satırı bu haliyle jüride çürütülebilir.

Daha güçlü ve doğru anlatım:
> Karadeniz'in öbür kıyısında Romanyalı araştırmacılar bu akıntıyı drone ile kaydetti. Biz modeli o açık veriyle eğittik ve Türkiye kıyısına, sabit plaj kamerasına taşıyoruz. Türkiye kıyısında etiketli tek bir video yok; pilotun ana çıktısı bu veri seti olacak.

Farkımız "Karadeniz verisi kullanan ilk sistem" değil; şunlar: (1) tahmin ile tespiti birleştirmesi, (2) Türk kıyısında sabit kamerayla çalışacak olması, (3) bildiğimiz kadarıyla Türkiye kıyısından ilk etiketli akıntı veri seti.

**Diğer teyitler**
- RipVIS: Dumitriu ve ark., *RipVIS: Rip Currents Video Instance Segmentation Benchmark for Beach Monitoring and Safety*, CVPR 2025, arXiv:2504.01128. Lisans CC BY-NC 4.0 (ticari olmayan kullanım, atıf zorunlu). ✅ (README'den)
- ABD modeli: NOAA *National Rip Current Forecast Model*. Dusek & Seim (2013), J. Coastal Research 29(4):909–925, doi:10.2112/JCOASTRES-D-12-00118.1; Nisan 2021'den beri NWS'de operasyonel (weather.gov/beach). İki ayrı Gemini taramasıyla doğrulandı; jüriye göstermeden önce DOI'yi bir kez aç.

## Tahmin katmanının doğrulaması (src/case_crossover.py)
**Önce bir uyarı:** "Boğulma günü mü?" diye sorulduğunda yalnız sıcaklık, tatil, güneş ve yağışla kurulan, **dalgasız** bir model bile AUC 0,70 alıyor (Türkiye, yıl dışarıda). Yalnız dalga ile 0,61. Yani boğulma tahmininin büyük kısmı kalabalık tahmini. Bu yüzden düz AUC'yi akıntı tahmininin başarısı diye **sunmuyoruz**.

**Doğru soru:** Kalabalık sabitken dalga riski artırıyor mu? Bunun için zaman-tabakalı **vaka-çapraz tasarım** kullandım (epidemiyolojide hava kirliliği ve sıcak hava çalışmalarında standart). Tasarım kodun başına yazılıp sonuçlara bakmadan çalıştırıldı (zaman damgalı bir ön kayıt yok, kendi beyanım):
- Her olay günü, aynı plajın aynı yılında, aynı ayında, **haftanın aynı günlerine** denk gelen günlerle karşılaştırıldı. Yer, mevsim ve hafta sonu etkisi tasarım gereği sabit.
- Sıcaklık, resmî tatil, güneşlenme ve yağış için ayrıca düzeltildi (koşullu lojistik regresyon).

| | Akıntı tehlikesi +10 puan → boğulma olasılığı |
|---|---|
| **Karadeniz** (70 doğrulanmış olay, 2018–2025) | **×1,31** [%95 GA 1,09–1,58], p = 0,003 |
| ABD okyanus kıyıları (291 olay, NOAA) | ×1,65 [1,45–1,88], p < 0,001 |
| İkisi birlikte (etki iki bölgede farklı olduğu için yalnız bilgi amaçlı) | ×1,53 [1,38–1,70] |

- **Eşleşmiş uyum** (olay günü, kendi kontrol günlerinden daha yüksek tehlike alıyor mu; 0,5 = yazı tura): 2018–2024'te 0,59, **2025 son sınavında 0,76** [0,63–0,89], 14 olay.
- **Elle kurulan fizik formülü kaldı.** Ham dalga özelliklerinden öğrenilen tehlike modeli formülü geçemedi (0,58'e karşı 0,59). Veri formülü doğruladı.
- **Karadeniz'de etki okyanustan zayıf** (oranları 0,79, p = 0,025). Olası nedenler: dalga verisi Karadeniz için kaba ızgarada (ERA5, ~50 km), haber etiketleri gürültülü. Copernicus'un 2,5 km'lik Karadeniz verisi ve Sahil Güvenlik kayıtlarıyla güçlenmesi beklenir.
- **Panelin canlı verisiyle de aynı sonuç** (src/ops_check.py): Doğrulama ERA5 yeniden analiziyle yapıldı, panel ise Open-Meteo'nun operasyonel dalga modelini kullanıyor. 2022–2025'teki 40 Karadeniz olayında aynı test operasyonel modelin verisiyle tekrarlandı: ×1,26 [1,03–1,54], p = 0,027 (aynı olaylarda ERA5: ×1,30). ABD'de 132 olayda ×1,66. Dalga için arşivlenmiş "dünkü tahmin" bulunmadığından bir günlük tahmin hatası ayrıca ölçülemedi.
- **Kıyı yönleri** Natural Earth kıyı çizgisi ve kara maskesiyle, iki ülkede de aynı yöntemle hesaplandı (src/world_sites.py).
- **Boğulma riski** (tehlike × kalabalık) panelde ayrı, kesik çizgiyle gösteriliyor. Cankurtaran için iki bilgi de değerli, ama karıştırılmıyor.

**Sağlamlık kontrolleri** (`src/robustness.py`, `data/robustness.json`, denetim turu 29 Kasım):
- **Dalga, kalabalığa ek bilgi taşıyor:** yalnız maruziyet (sıcaklık, tatil, güneş, kuru gün) modeline tehlike eklenince olabilirlik oranı testi LR = 8,97, p = 0,003.
- **Ama hangi günün tehlikeli olduğunu sıralamada kalabalık baskın:** yıl dışarıda eşleşmiş uyum yalnız maruziyetle 0,710, maruziyet + tehlikeyle 0,711 (Türkiye 2018–2024, 56 olay). Dalga gerçek ve anlamlı bir ek risk, ama boğulmanın günü en çok kalabalıkla belirleniyor. Panelin tehlike ile kalabalık dahil riski ayrı göstermesinin nedeni bu. Eski "kalabalık eşleşmiş uyumu şişiremez" cümlesi yanlıştı: kalabalık vekilleri tabaka içinde de günden güne değişiyor (yalnız maruziyet 0,632, fizik tehlike 0,593); asıl kanıt bunlar düzeltilmiş koşullu lojistik sonuç.
- **Basit taban çizgisi:** yalnız dalga yüksekliği de anlamlı (0,5 m başına ×1,70 [1,03–2,82], p = 0,04), ama fizik indeksi veriye daha iyi uyuyor (AIC 193,4'e karşı 198,0; yalnız maruziyet 200,3).
- **Olay seçimi:** liste haberde "akıntı, ters akıntı ya da yüksek dalga" vurgusu olan olaylardan derlendi; bu, sonucu yapay olarak şişirebilir. Vurgusuz 7 olaydan veride yeri ve tarihi eşlenebilen 2'si eklenince sonuç aynı (×1,31 [1,10–1,57], p = 0,003); bu kontrol sınırlı. Asıl bağımsız kanıt ABD: oradaki veri haberden değil, Ulusal Hava Servisi'nin resmî "Rip Current" kayıtlarından geliyor ve orada da etki var (×1,65).

**Sınırlar, sorulursa açıkça söyle:** (1) Olay günü tehlikesi o günün gerçekleşen dalga verisiyle ve gün düzeyinde hesaplandı (hindcast); arşivlenmiş bir "dünkü tahmin" yok, saatlik doğruluk ölçülmedi. (2) Haberlere yansımayan boğulmalar listede yok; olay yerleri ilçe düzeyinde (26 yer). (3) 2025'te 14 olay var, güven aralığı geniş; 2025'e tasarım seçilirken bakılmadı ama aynı olaylara başka analizlerde daha önce bakılmıştı. (4) "Yüzde 31" bir odds oranı; olay nadir olduğu için olasılık artışına yaklaşık eşit. (5) Kandıra 29 Haziran 2025 bir örnek, doğrulama verisinin içinde (o plajın o yazındaki günlerinin %99'undan tehlikeli; 12:00–18:00 arası tehlike 81–83). (6) Yapı kenarı (mahmuz, dalgakıran) ve fırtına sonrası akıntılar formülde ayrıca yok; pilotta yapı mesafesi ve fırtına sonrası terimi denenecek. (7) Kamera tarafındaki klasik taban çizgisi (aşağıda) aynı küçük video kümesinde; fark büyük ama örneklem küçük.

**Jüri "Bu kalabalığı tahmin etmek değil mi?" derse:**
> Tam olarak bunu test ettim. Boğulmanın hangi gün olacağını en çok kalabalık belirliyor; dalgasız, sadece sıcaklık ve tatille kurulan bir model bile boğulma günlerini epey iyi buluyor. Bu yüzden her olayı aynı plajın, aynı ayın, haftanın aynı günüyle karşılaştırdım; sıcaklık, tatil, güneş ve yağışı ayrıca düzelttim. O koşulda bile tehlike her 10 puan arttığında boğulma olasılığı yüzde 31 artıyor ve bu ek bilgi istatistiksel olarak anlamlı. Dalga kalabalığın yerine geçmiyor, üstüne risk ekliyor. Bu yüzden panel tehlikeyi ve kalabalık dahil riski ayrı gösteriyor.

**Jüri "Okyanus modelleri Karadeniz'e uymaz" derse:**
> Aynı testi ABD'nin 291 akıntı olayında da yaptım. Etki her iki denizde de var: okyanusta biraz daha güçlü, Karadeniz'de daha zayıf ama anlamlı. Olası nedenlerden biri Karadeniz için dalga verimizin kaba olması; pilotta 2,5 km'lik Copernicus Karadeniz verisiyle ve yerel kayıtlarla ayarlanacak.

## Tespit katmanının değerlendirmesi (src/eval_detect.py)
Model: YOLO11s-seg, RipVIS'in eğitim bölümüyle seyreltilmiş veride 12 epoch + tam veride 3 epoch. Her yeni model ancak doğrulama kümesinin tamamında öncekini geçtiyse kullanıldı (0,576 → 0,641 → 0,678; bir tur geçemediği için atıldı). Ölçümler eğitimde kullanılmamış videolarda; oylama penceresi yalnız doğrulama videolarında seçildi, rapor test videolarında.

| Ölçüt | Sonuç |
|---|---|
| Maske mAP50, doğrulama bölümünün tamamı (4.349 kare) | **0,68** (mAP50-95 0,27; kesinlik 0,78, duyarlılık 0,56). Model sürümü de bu kümede seçildiği için değer biraz iyimser olabilir; RipVIS test etiketleri yayımlanmadığı için test mAP'i yok. Makaledeki YOLO11 test sonuçları 0,65–0,71 (farklı bölüm; birebir karşılaştırma değil). |
| Akıntılı test videoları | 14 videonun 4'ü 3 sn'den kısa (karar penceresi dolmuyor). Kalan **10'un 8'i** yakalandı (%95 GA %44–97; 14'ün 8'i diye sayılırsa %29–82). Akıntı varsa uyarı çoğunlukla pencere dolar dolmaz geliyor (medyan **2,9 sn**, en geç 15,1 sn). Kaçan ikisinden biri yalnız 3,2 sn'lik bir video. |
| Akıntısız test videoları (6 video, 5,5 dk) | **2 alarm başlangıcı**, 4 videoda sıfır. Ama alarmda geçen süre akıntısız kaydın %36'sı: bunun neredeyse tamamı tek bir tepeden drone videosu (NR-001), orada alarm baştan sona açık. Kalan 5 videoda alarmda geçen süre %1. Saatte 21,8 başlangıç [%95 GA 2,6–78,6]; test çok küçük. |
| Zamansal oylamanın etkisi | Alarm başlangıcı: tek kareyle karar **23 → 3 sn oylama 2** (test); 48 → 0 (doğrulama). NR-001 dışındaki akıntısız videolarda alarmda geçen süre %3,7 → %1. Bedeli: tek kareyle 14 akıntılı videonun 12'si, 3 sn oylamayla 8'i yakalanıyor (kısa videolar dahil). |
| Füzyon eşiği (`src/eval_fusion.py`) | Karar doğrulama videolarında: eşik 0,15 / 0,25 / 0,35 üçü de 6/6 yakalıyor; 0,15 iki yanlış alarm başlatıyor (0,25 ve 0,35'te sıfır), bir videoda uyarıyı 10,0 → 8,3 sn öne çekiyor. Önceden yazılan kurala göre (yakalamayı koru, en az yanlış alarm) eşik sabit 0,25. Test (yalnız rapor): üçünde de 14'te 8, alarmda geçen süre %40 / %36 / %33. Bu sabit eşiklerin duyarlılık testi; o saatin gerçek tehlikesiyle füzyon sahada ölçülecek. Panelde tahmin uyarı önceliği olarak gösteriliyor. |
| Klasik taban çizgisi, yapay zekâsız (`src/eval_baseline.py`) | Önceden yazılan kural: Farnebäck optik akışında açığa (görüntüde yukarı) hareket, aynı 3 sn oylama ve alan eşiği; eşik (0,5 / 1 / 2 / 3 piksel/kare) yalnız doğrulamada seçildi (0,5). Doğrulama: 6'da 4, saatte 339 yanlış alarm (YOLO 6'da 6, 0). **Test: 10 akıntının 5'i (YOLO 8), saatte 163 yanlış alarm başlangıcı (YOLO 21,8).** Klasiğin yakalayıp YOLO'nun kaçırdığı video yok. Eşik 3'e çıkınca yanlış alarm YOLO düzeyine iniyor ama 14'te 1 yakalıyor. |
| Hız | Laptop GPU 20,3 kare/sn, yalnız CPU 10,0 kare/sn. Uç cihaz için küçük model (YOLO11n-seg): doğrulamada maske mAP50 0,677 (büyük model 0,68), laptop CPU'sunda yalnız model çıkarımı 26,1 kare/sn (büyük model 13,1); olay düzeyinde aynı test videolarında 8/10 akıntı (büyük model de 8/10); yanlış alarm başlangıcı daha sık, saatte 54,4 (büyük model 21,8), ama akıntısız kayıtta alarmda geçen süre %5 (büyük model %36, tek drone videosundaki kalıcı hata bu modelde yok); test küçük, fark belirsiz. |

**Jüri "Köpük, gölge, tekne izi yanlış alarm vermez mi?" derse:**
> Ölçtük. Tek kareye bakarak karar verseydik akıntısız test videolarında 23 kez alarm başlardı; üç saniyelik tutarlılıkla 2. Köpük ve gölgeden gelen anlık alarmlar neredeyse tamamen siliniyor. Kalan bir hata başka türden: tepeden çekilmiş bir drone videosunda model kıyı boyunca uzanan koyu bandı, hatta karayı akıntı sanıyor ve alarm baştan sona açık kalıyor. Oylama bunu düzeltmez. Sabit plaj kamerası bu açıyı görmüyor; kurulumda deniz alanı ve açık deniz yönü işaretlenince kara ve kıyıya paralel bantlar elenir. *(Gerekirse `poster/yanlis_alarm_ornegi.jpg`'yi göster.)*

**Jüri "Neden her akıntıyı yakalamıyor?" derse:**
> Hiç görmediği test videolarında 10 akıntının 8'ini yaklaşık üç saniyede buluyor; test küçük, güven aralığı yüzde 44 ile 97 arası, gerçek oranı pilot ölçecek. Alarm eşiğini bilerek yüksek tuttuk, çünkü cankurtaran sık yanlış alarm veren bir sisteme kısa sürede güvenmez. Kaçırdığı akıntıda sistem susuyor ama asla "güvenli" demiyor; cankurtaran bugünkü gibi kendi gözüne güvenmeye devam ediyor. Otomasyona aşırı güvene karşı kullanım ilkesi açık: sistem yalnızca ek bir göz. Yakaladığı her akıntı ek bir göz. Pilottaki yerel veriyle bu oranın yükselmesini bekliyorum.

## Fizibilite (ayrıntı: FIZIBILITE.md)
**Jüri "Bunu nasıl hayata geçireceksin, ne kadar tutar?" derse:**
> Bir plaj için donanım, yani Raspberry Pi 5, yapay zekâ hızlandırıcı, kamera, dış mekân kutusu ve 4G modem, yaklaşık 23 bin lira; montaj, soğutma ve parafudr gibi saha kalemleriyle kaba tahmin 35 bin. Veri hattı ayda 52 lira, çünkü video değil yalnızca uyarı gönderiliyor. Kurulum bir gün, devreye alma bir hafta. Kıyıya yeni direk dikmiyoruz, mevcut ruhsatlı bir direğe ya da binaya takıyoruz. Plajda belediye kamerası varsa kamera masrafı da düşüyor.

## Gizlilik, işletim ve olgunluk (jüri soruları)
Hukuki maddeler mevzuat.gov.tr metinleriyle doğrulandı (29 Kasım 2026).

**Jüri "Plajda mayolu insanlar var, KVKK ne olacak?" derse:**
> Görüntüyü kaydetmesek bile işlemek KVKK'da "işleme" sayılıyor, o yüzden "muafız" demiyoruz; veriyi en aza indirdik. Veri sorumlusu kurulumu yapan belediye. Dayanak, belediyenin kanunla verilmiş acil yardım ve kurtarma görevi. Kare cihazın belleğinde işlenip üzerine yazılıyor: video kaydedilmiyor, yalnız plajdaki ekranda canlı izleniyor, dışarıya yalnızca "şu koridorda akıntı var" uyarısı gidiyor. Model insan sınıfı bile içermiyor; tek sınıfı "akıntı". Kimseyi tanımıyor, saymıyor, takip etmiyor. Plaj girişinde aydınlatma levhası kurulumun parçası.

Dayanaklar (sorulursa): KVKK m.3/1-e (anlık işleme de "işleme"), m.4/2-ç (amaçla sınırlı ve ölçülü), m.5/2-a ve ç (kanunda öngörülme, hukuki yükümlülük), m.10 (aydınlatma), m.12 (veri güvenliği); 5393 s. Belediye Kanunu m.14/1-a ("acil yardım, kurtarma"). KVKK'nın Aydınlatma Yükümlülüğü Rehberi kamera uyarı levhasını örnekliyor. Model sınıfı: `models/rip_seg.pt` → `{0: 'rip'}`.

**Jüri "Cankurtaran olmayan plajda ya da saatte ne olacak?" derse:**
> Sistem cankurtaranın yerine geçmiyor, ama orada da iki işi var. Bir gün önce: tahmin katmanı yarın hangi plajda hangi saatlerin tehlikeli olduğunu valiliğe ve belediyeye veriyor. Denize girme yasağını valilik koyuyor; bugün yasak il geneli, biz plaj ve saat ayrımı veriyoruz. O anda: kamera akıntı gördüğünde plajdaki direkte kırmızı uyarı lambası yanıyor ve belediyenin ekranına uyarı düşüyor. Otomatik sesli anonsu bilerek koymadık; insansız yerde sık çalan bir siren birkaç günde ciddiye alınmaz. Lamba yalnız tahmin de o saat için "yüksek" diyorsa yanıyor.

Dayanak: denize girme yasakları valilik kararıyla, 5442 s. İl İdaresi Kanunu m.11/C (Umumi Hıfzıssıhha Kanunu'nda plaj/boğulma için doğrudan madde yok). Uyarı lambası pilot bütçesine ayrı kalem olarak eklenmeli (FIZIBILITE.md).

**Jüri "Kamera arızalanırsa, sis, yağmur ya da gece olursa?" derse:**
> Görüntü karanlık, bulanık ya da kirliyse panel "ölçüm yapılamıyor" yazıyor; susmuyor ve asla "güvenli" demiyor. Arızanın en kötü sonucu bugünkü duruma dönmek. Tahmin katmanı kameradan bağımsız çalıştığı için o gün yine yasak ve bayrak kararına destek veriyor.

**Jüri "Proje ne kadar olgun?" derse:**
> Fikir aşamasında değil. Hiç görmediği gerçek plaj videolarında ölçülmüş bir prototip var ve laptopta gerçek zamanlı çalışıyor. Teknoloji hazırlık seviyesi olarak TRL 4 diyebilirim: bileşenler laboratuvarda gerçek veriyle doğrulandı. Sahada değil; 2027 İnebolu–Abana pilotu TRL 5–6'yı hedefliyor. Uç cihaz için küçük modeli de eğittim: test videolarında aynı 10 akıntının 8'ini buldu (mAP50 0,677, büyük model 0,68), laptop işlemcisinde iki kat hızlı. Raspberry Pi üzerindeki hızı henüz ölçmedim, pilotun ilk işi bu.

## Zor sorular (denetim turu, 29 Kasım)
Dört bağımsız denetçinin (jüri, kıyı bilimi/cankurtaran, hukuk, tutarlılık) bulduğu açıklar ve cevapları. Kaynaklar: `data/robustness.json`, `data/eval_fusion.json`, FIZIBILITE.md.

**"Yapay zekâ nerede? Basit bir dalga eşiği yetmez mi?"**
> Kamerada evet, yapay zekâ şart: akıntının tek bir rengi ya da kuralı yok, kırılmayan dalga, koyu su ve sürüklenen köpüğün birlikte oluşturduğu deseni derin öğrenme bölütleme modeli öğreniyor. Bunu ölçtüm de: yapay zekâsız klasik bir kural, yani görüntüde açığa doğru akan suyu optik akışla aramak, aynı test videolarında 10 akıntının 5'ini yakaladı ve saatte 163 yanlış alarm verdi. Model 8'ini yakaladı, saatte 22 yanlış alarmla; klasik kuralın bulup modelin kaçırdığı tek akıntı yok. Tahmin tarafında ise bilerek sade kaldık: makine öğrenmesiyle bir tehlike modeli de eğittim ama fizik formülünü geçemedi, verinin söylediğini izledik. Dalga yüksekliği tek başına da anlamlı, ama fizik indeksi veriye daha iyi uyuyor.

**"Olay listesini haberde 'yüksek dalga' geçtiği için mi seçtiniz? O zaman sonuç tanım gereği çıkmaz mı?"**
> İyi soru. Vurgusuz olaylardan veride eşleyebildiğim ikisini ekleyince sonuç değişmiyor, ama bu kontrol sınırlı. Asıl bağımsız kanıt ABD: oradaki 291 olay haberden değil, Ulusal Hava Servisi'nin resmî akıntı kayıtlarından geliyor; orada da aynı yönde etki var.

**"mAP 0,68 nerede ölçüldü?"**
> RipVIS'in doğrulama kümesinin tamamında. Model sürümünü de orada seçtiğim için biraz iyimser olabilir; test kümesinin etiketleri yayımlanmadığı için onu olay düzeyinde, hiç görülmemiş videolarla ölçtüm.

**"Test çok küçük değil mi?"**
> Evet: 14 akıntılı (4'ü karar penceresinden kısa) ve 6 akıntısız video; 8/10'un güven aralığı yüzde 44 ile 97 arası. Bu yüzden pilotun ana çıktısı gerçek sahada ölçüm ve Türkiye kıyısından etiketli veri.

**"Tehlike yüksekken kamera daha hassas mı oluyor?"**
> Bunu test ettim: doğrulama videolarında eşiği düşürmek hiçbir yeni akıntı yakalatmadı, yanlış alarm ekledi; test videolarında da yakalama aynı kaldı. Bu yüzden eşiği sabit tuttum; tahmin, uyarının önceliğini ve cankurtaransız plajdaki uyarı lambasını yönetiyor.

**"Cankurtaran ekrana mı bakacak?"**
> Hayır, gözcü cankurtaran suya bakar. Pilotun ikinci fazında uyarı kuledeki telsize sesli anons olarak gidiyor: "Sektör 2, dalgakıran doğusu". Kırmızı koridorlu ekran plaj amirinde ya da ikinci cankurtaranda duruyor. Bugünkü panel sesli uyarı ve ekranla çalışıyor, telsiz bağlantısı pilotta eklenecek.

**"Kamerayı nereye kuracaksın, alçak kuleden akıntı görünür mü?"**
> Görünmez, o yüzden alçak kuleye değil, kıyı gerisinde en az 10–15 metrelik ruhsatlı bir direğe ya da binaya kuruyoruz. Kıyıya yeni direk dikmiyoruz; Kıyı Kanunu buna izin vermiyor. Eğitim videoları da çoğunlukla yüksekten çekildi; alçak açının etkisini pilotta ölçeceğim.

**"Benzer sistemler yok mu? Özgünlüğün ne?"**
> Parçalar var. ABD'nin NOAA modeli ve Kore'nin Haeundae sistemi akıntıyı dalga tahmininden öngörüyor; İsrail'deki SightBit ve ABD'deki WebCOOS kamerada arıyor. Bildiğimiz kadarıyla gün öncesi tahmini, kamerada anlık tespiti ve cankurtarana uyarıyı tek sistemde birleştiren doğrulanmış bir örnek yok. Bizim farkımız bunları uç cihaz için tasarlanmış tek bir sistemde birleştirmek, tahmini Karadeniz'in kendi boğulma kayıtlarıyla vaka-çapraz tasarımla sınamak ve Türkiye kıyısından etiketli veri üretmek.

**"Lisanslar? Bunu belediyeye satabilir misin?"**
> Pilot ticari olmayan bir kamu Ar-Ge projesi. Tespit modeli Ultralytics YOLO11, AGPL-3.0 lisanslı; kodu ve ağırlıkları açık kaynak yayımlayacağız. Eğitim verisi RipVIS ticari olmayan kullanıma açık. Ticarileşme olursa pilotta toplanan Türk kıyısı verisiyle yeniden eğitim ve lisans uyumlu bir modele geçiş gerekiyor. Ayrıntı FIZIBILITE.md'de.

**"Sistem akıntıyı kaçırırsa sorumlu kim?"**
> Sistem cankurtaranın yerine geçmeyen bir karar destek aracı ve asla "güvenli" demiyor. Belediyeyle bilinen hata oranlarını ve kullanım şeklini yazan bir pilot protokolü imzalanacak. Sorumluluğu ortadan kaldırmıyor, ama sistemin ne yapıp ne yapmadığını açıkça tanımlıyor.

**"Neden sadece Karadeniz? Neden tüm Türkiye ya da dünya değil?"**
> Çünkü sorun en ağır orada ve elimdeki doğrulama verisi orada. Ama yöntem Karadeniz'e özel değil: tahmin katmanı aynı testle ABD'nin okyanus kıyılarında da çalıştı, kamera modeli dünyanın farklı plajlarından videolarla eğitildi, tahminin ihtiyacı yalnız dalga tahmini ve kıyının yönü. Karadeniz'den başlıyorum, çünkü dar ve doğrulanmış bir iddia, geniş ve doğrulanmamış bir iddiadan güçlüdür.

**"Neyi yanlış yaptın? Hangi tuzaklara düştün?"**
> Üç tuzak yakaladım, hiçbiri hata mesajı vermiyordu. Birincisi: panelde optik akış da var, başta akıntıyı onun ölçtüğünü sanıyordum; bir klipte aslında dalgaların kıyıya gelişini ölçtüğünü gördüm. Bu yüzden alarm kararı bölütleme modeline bağlı, akış yalnız gösteriliyor; klasik kuralla karşılaştırma da bunu doğruladı. İkincisi: dalga yüksekliği analizinde bir birim hatası etkiyi yanlış ölçekliyordu; düzelttim, sonuç yine anlamlı (0,5 m başına ×1,70). Üçüncüsü: kamera eşiğini ilk seferde test videolarına bakarak seçmiştim, bu sonucu şişirir; kararı doğrulama videolarına taşıyıp yeniden ölçtüm, test yalnız rapor için. Bir de tutmayan iki şey var, ikisini de yazdım: makine öğrenmesi tehlike modeli fizik formülünü geçemedi, tehlikeye göre kamera eşiği de yakalamayı artırmadı; panelde deneysel ve kapalı.

**"Pilotta başarıyı nasıl ölçeceksin?"**
> Ölçütleri önceden yazdım (FIZIBILITE.md, "Pilot başarı ölçütleri"): Türk kıyısında akıntıların en az yüzde 80'ini yakalamak, saatte en fazla 2 yanlış alarm, medyan 5 saniyenin altında ilk uyarı, Raspberry Pi'de saniyede en az 5 kare, sezonun yüzde 95'inde çalışır cihaz. Fark etme süresi kazancını gölge modda ölçeceğim; diske yazılan her kare anonimleştirilmiş olacak ve rastgele denetimde tanınabilir yüz çıkmayacak.

**"Sorumlu yapay zekâ açısından ne yaptın?"**
> Üç somut şey. Birincisi, sistem asla "güvenli" demiyor ve karar her zaman cankurtaranda; sahte güveni ve otomasyona aşırı güveni bilerek engelledim. İkincisi gizlilik: canlı tespit hiçbir şey kaydetmiyor, akıntı modelinin insan sınıfı yok; veri seti için saklanacak her kare önce cihazda anonimleştiriliyor, bunun kodu çalışıyor. Elle de kontrol ettim: insanların seçilebildiği karelerde saydığım 22 kişinin 22'si bulanıklaştı; geniş drone çekimlerinde birkaç piksellik figürleri kaçırıyor. O boyda yüz seçilmez ama yine de kurulumda kum ve yürüyüş yolunu kalıcı gizlilik bölgesi olarak işaretliyorum, orası her karede bulanık. *(Gerekirse `poster/anonimlestirme_ornegi.jpg` ve `poster/gizlilik_bolgesi_ornegi.jpg`'yi göster.)* Üçüncüsü şeffaflık: modelin ne için olduğunu, ne için olmadığını, ölçülmüş hata oranlarını ve sınırlarını bir model kartında yazdım (MODEL_KARTI.md); kod ve ağırlıklar açık kaynak olacak.

**"'Düşük' tehlike yazınca insanlar güvenli sanmaz mı?"**
> Panelde "Düşük tehlike, güvenli anlamına gelmez" yazıyor ve sistem bu yüzden halka değil cankurtarana konuşuyor. Kamera göremediğinde de susmuyor, "ölçüm yapılamıyor" diyor.

**"Kaç saniye kazandırıyor?"**
> Bugün bilmiyorum, ölçülmedi. Pilotta gölge modda ölçeceğim: sistem uyarı vermeden çalışacak, cankurtaranın fark ettiği an ile sistemin fark ettiği an karşılaştırılacak; böylece hiçbir gün güvenlikten ödün verilmeyecek.

## Zor sorular (3 Aralık eklemesi: canlı tahmin sitesi ve poster)
Stantta canlı tahmin sitesi açık olacak: `web/tahmin.html` (DEMO_BASLAT.bat açar). İnternet yoksa son kaydı gösterir (`python src/tahmin_yedek.py` ile sabah tazele).

**"Bu sistem donanıma muhtaç değil mi? Her sahile kaç metrede bir cihaz koyacaksınız?"**
> Hayır, iki katman var. Birincisi tahmin: hiçbir donanım istemiyor, şu an ekranda 29 Karadeniz kıyı noktası için saat saat çalışıyor. Yeni bir kıyı eklemek bir koordinat ve kıyının baktığı yön demek. Kamera ise her yere değil: haberlerden doğruladığım 80 boğulmanın 40'ı yalnız 5 ilçede, Atakum, Kandıra, Karasu, Şile, Akçakoca. Kamera bu plajlara, kamera başına 100–150 metre kumsal hedefiyle. Yani ilk yıl Karadeniz'de birkaç düzine cihazdan söz ediyoruz, binlerce değil.

**"Tahmini API mi veriyor? Siz ne yapıyorsunuz?"**
> API'de akıntı diye bir veri yok; Open-Meteo bana yalnız dalga yüksekliği, periyodu, yönü ve rüzgâr veriyor. (Siteyi göster: "Bu sayı nasıl hesaplandı?" kutusu.) Akıntı tehlikesi plajın baktığı yöne göre hesaplanıyor: dalga kıyıya dik geliyorsa, periyot uzunsa, rüzgâr karaya esiyorsa tehlike artıyor. Aynı dalga Kandıra'da yüksek, kıyısı başka yöne bakan bir plajda düşük çıkıyor. Formül panelin Python koduyla birebir aynı; tarayıcıdaki sürümü canlı veride Python'la karşılaştırdım, fark 10 üzeri eksi 11.

**"Formüldeki 0,3, 1,2, 30 gibi sayılar nereden?"**
> Fiziksel aralıklar olarak önceden konuldu, veriye uydurulmadı: 30 santimin altındaki dalga pratikte akıntı üretmez, 1,5 metrede tehlike doyar; 3 saniyelik kısa rüzgâr dalgası ile 7 saniyelik uzun dalga arası; dik geliş için kosinüs kare. Uydurmadığım için aşırı öğrenme riski yok; sonra 361 gerçek olayla sınadım. Ham dalgadan öğrenen bir makine öğrenmesi modeli de denedim, formülü geçemedi (0,58'e 0,59), o yüzden formülü korudum. Katsayıları veriden öğrenilen kısım boğulma riski modeli: 70 Karadeniz olayıyla eğitilen lojistik model, sitede terim terim görünüyor.

**"Şu an tehlike yüksek görünüyor ama boğulma riski sıfır, bu çelişki değil mi?"**
> Tam tersine, sistemin doğru çalıştığını gösteriyor. Aralıkta dalga yüksek, yani akıntı tehlikesi var; ama hava 8 derece, denizde insan yok. Boğulma riski tehlike çarpı denizdeki insan. Bu ayrım yüzünden tahmin, il geneli yasaktan daha akıllı: yazın aynı dalga, sıcak bir cumartesi öğleden sonra en yüksek riske dönüşüyor.

**"Kamera kaç metreden, kaç derece açıyla görüyor?"**
> Kıyı gerisinde en az 10–15 metre yükseklikten, 102 derece yatay açılı geniş lensle; hedef kamera başına 100–150 metre kumsal. Neden yükseklik: göz hizasından bakınca öndeki kırılan dalga arkadaki koridoru örtüyor. Gerçek menzili Türk kıyısında henüz ölçmedim, pilotun ilk ölçümü bu; eğitim videoları da çoğunlukla yüksekten çekildi.

**"Bunu insanlar telefonla yapamaz mı?"**
> Tahmin kısmını evet, herkes telefondan görebilir; bu sayfa telefonda da açılıyor. Tespit kısmını hayır: kumsalda göz hizasından koridor görünmüyor ve birinin saatlerce suya kamera tutması gerekiyor. Kamera yüksekten, yorulmadan, aynı anda bütün sektörlere bakıyor. Telefon, uyarının cankurtarana ulaştığı yer.

**"Ölümler Atakum'da, Kandıra'da toplanıyorsa neden pilot Kastamonu'da?"**
> İki sebep: Kastamonu'da akıntıya kapılanların yüzde 60'tan fazlası ölüyor; ve üniversite orada, sahaya yakınız. Pilotun işi yöntemi ölçmek; ölçütler tutarsa yaygınlaştırma doğrudan o 5 ilçeye. Kandıra 29 Haziran 2025 örneğini bu yüzden gösteriyorum.

**"İnsanların görüntüsü ne oluyor? KVKK?"**
> (Posterdeki şeridi göster.) Canlı tespit hiçbir kareyi kaydetmiyor, kare bellekte işlenip siliniyor; dışarı yalnız "Sektör 2, akıntı" gibi bir metin çıkıyor. Akıntı modelinin insan sınıfı bile yok. Türk kıyısı veri setini toplarken sakladığımız karelerde kişiler diske yazılmadan cihazda bulanıklaştırılıyor: bu karede 13 kişinin 13'ü, elle kontrol ettiğim örneklerde 22'nin 22'si. Dedektörün kaçırabileceği uzaktaki küçük figürler için kumsala kalıcı gizlilik bölgesi çiziliyor. Veri sorumlusu belediye, girişte aydınlatma levhası var.

**"Open-Meteo kapanırsa, paralı olursa ya da internet giderse?"**
> İnternet giderse site son kaydı gösteriyor ve bunu ekranda açıkça yazıyor; kamera katmanı zaten tamamen cihazda, internetsiz de uyarı veriyor. Open-Meteo açık kaynak, kendi sunucumuza kurabiliyoruz; ticari kullanımda ücretli planı da var. Formül veri kaynağına bağlı değil: aynı dört değişkeni veren her dalga modeliyle, örneğin Copernicus'la çalışır.

**"Tahmin yarın için ne kadar doğru?"**
> Dürüst cevap: doğrulamayı gerçekleşen dalgayla yaptım (hindcast); bir gün önceki tahminin hatasını henüz ölçmedim. Pilotta her gün tahmini arşivleyip ertesi gün gerçekleşenle karşılaştıracağım; bu, ölçülecekler listesinde yazılı.

## Sergi günü kontrol listesi
**Bir gün önce**
- [ ] `DEMO_BASLAT.bat` ile paneli aç, "yarın" sekmesini bir kez yükle (çevrimdışı kayıt tazelenir).
- [ ] Laptopu şarjda tut; güç adaptörünü çantaya koy.
- [ ] `demo/` içindeki yedek videoyu masaüstüne kopyala; panel açılmazsa onu tam ekran oynat.
- [ ] Poster (A1), şövale, birkaç adet teknik özet (A4) çıktısı.
- [ ] Sabah internetliyken `python src/tahmin_yedek.py` çalıştır (canlı tahmin sitesinin çevrimdışı yedeği tazelenir); stantta telefondan internet paylaş, sitenin üstünde "● canlı" yazdığını gör.
- [ ] `DEMO_BASLAT.bat` paneli ve 3B hikâye sayfasını birlikte açıyor; 3B sayfa sergi modunda (`#kiosk`) kendi kendine döner, bir kez tıklayınca ses açılır, akıntı koridoru çizilince uyarı sesi çalar. İnternetsiz de çalışır; ikisini de bir kez dene.
- [ ] Çalışma kâğıdını (`poster/calisma_kagidi.pdf`) yazdır; 3. sayfayı ortadan kes, cep kartı olarak yanında tut.
- [ ] Telefonda proje sayfasını QR'dan aç, herkese açık bağlantının çalıştığını gör.

**Sunumdan hemen önce**
- [ ] Jüri 10.00–12.00 arasında stantları geziyor; bu sürede stanttan ayrılma (en az bir öğrenci zorunlu). Her yeni jüri üyesi için paneli başa sar.
- [ ] Panel açık, "Kamera" sekmesi, video işaretsiz ilk karede duruyor (henüz "Başlat"a basma).
- [ ] Ses açık (uyarı sesi demonun parçası).
- [ ] Sol menüde bir sonraki adıma hazır: Geçmiş bir gün → Kandıra → 29 Haziran 2025.

**Söylerken dikkat**
- Rakamları yuvarlarken yukarı yuvarlama. "Yüzde 31" deniyorsa "yaklaşık üçte bir" de, "yarısı" deme.
- "Bir gün önceden tahmin" iddiasında sınırı bil: doğrulama gerçekleşen dalga verisiyle yapıldı, dalga tahmininin kendi hatası ölçülemedi.
- Model RipVIS videolarında test edildi, Türk kıyısında henüz değil. "Türk kıyısında etiketli veri pilotun çıktısı olacak" de.

**"Vatandaş bunu nasıl kullanır? Sadece Karadeniz mi?"** *(3 Aralık eklemesi)*
> Telefondan açılan bir site var: akinti-radari.betweenus-app.workers.dev. Türkiye'nin dört denizinden 71 plaj, saat saat. Kamera pilotu Karadeniz'de, tahmin tüm Türkiye'de cihazsız çalışıyor; yeni bir plaj eklemek bir koordinat demek. Dürüst sınır: formülü Karadeniz'de ve ABD'de sınadım; Marmara, Ege ve Akdeniz'de henüz sınamadım ve site bunu o plajlarda açıkça yazıyor. Kıyı yönleri ABD'dekiyle aynı yöntemle kıyı çizgisinden hesaplandı; iki plajda (İztuzu, Ölüdeniz) kaba kıyı çizgisi yanılttığı için yönü elle verdim.
