# Nimbus Yol Haritası

> **Nimbus, buluttan objelere ruh üfler.**
> Tema bağımsız bir "konuşan obje" çekirdeği: dinler, düşünür, konuşur, hareket eder.
> Beyin Google Cloud'da (Gemini Live), gövde sahnede (sanal yüz → servo).

Süre planı yok; görev listesi var. Her fazın sonunda gösterilebilir bir şey (🎬) çıkar.

## 📍 Şu an neredeyiz
- **Son güncelleme:** 28 Kasım 2026
- **Tamamlanan:** Faz 0 (ses döngüsü çalışıyor, Vertex AI + `gemini-3.8-live`, ~1.3 sn gecikme)
- **Şimdi:** Faz 2: ESP32 yazılımı ve bağlantı şeması hazır; parça siparişi ve lehim Eyüp'te. Nimbus GDG Cloud Konya ekip üyesi (varsayılan kişilik)
- **Sonraki 🎬:** bulut yüzlü sanal Nimbus ile ilk demo videosu
- **Açık sorular:** ses seçimi (Bluetooth'suz dinleme testi), karar modu senaryosu (bkz. Fikir havuzu)

---

## Mimari

```
Mikrofon ──► Gemini Live (WebSocket) ──► Hoparlör
                 │            │
       persona + mod     fonksiyon çağrıları
                 │            ▼
            Durum makinesi ─► Gövde arayüzü ─► Sanal yüz (tarayıcı)
                                            └► ESP32 + servo (Faz 2)
```

- **Ağız senkronu modelden gelmez:** çıkan sesin genliğinden lokal hesaplanır (gecikmesiz).
- **Fonksiyon çağrıları jestler içindir:** başı çevir, gözleri kıs, dramatik duraklama, mod değiştir.
- **Gövde arayüzü tek arayüzdür:** arkasında önce sanal yüz, sonra servo. Kodun geri kalanı farkı bilmez.
- **Model:** `gemini-3.8-live`, Vertex AI `eu` bölgesi (B planı: Gemini metin + Chirp 3 HD / ElevenLabs TTS).

## Konuşma akışı (karışık mod)

```
UYKU ─(tetik)─► KARŞILAMA ─► SOHBET (serbest)
                               │
               (operatör tuşu ya da model "karar zamanı" der)
                               ▼
                     SORGU (3-4 soru) ─► DÜŞÜNME ("hımmm…")
                                             ▼
                               KARAR + gerekçe ─► VEDA ─► UYKU
```

> İlk demoda **SORGU → KARAR kısmı yok**: akış UYKU → KARŞILAMA → SOHBET → VEDA. Karar modu fikir havuzunda.

- **Tetik:** önce klavye tuşu, Faz 2'de başa takma/kaldırma sensörü.
- **Operatör kontrolü her zaman var:** uyandır, karar zamanı, sıfırla.
- **Persona dosyası (YAML):** ad, üslup, ses, özellik yüzdeleri, kategoriler, soru havuzu, yasaklar, karar formatı. Tema değişince sadece bu dosya değişir.

---

## Faz 0: Keşif ✅
- [x] Windows'ta Python ortamı, public repo
- [x] Minimal döngü: mikrofon → Live → hoparlör (`spike/faz0_ses_dongusu.py`)
- [ ] Türkçe sesleri karşılaştır, 2-3 aday seç (şimdilik Charon)
- [x] Gecikme ve söz kesme testi
- [x] **Karar:** Gemini Live şimdilik yeterli, B planına gerek yok

**Faz 0 bulguları (27 Kasım 2026)**
- **Arka uç:** Vertex AI, `devfest-konya-2026` projesi, `eu` çoklu bölge, model `gemini-3.8-live`.
  AI Studio anahtarı hesap düzeyindeki "prepayment credits are depleted" hatasına takıldı; Vertex, Cloud kredileriyle sorunsuz.
  `gemini-3.8-live` tekil bölgede (örn. `europe-west4`) yok; `eu` veya `us-central1` kullan.
- **Gecikme** (sen sustuktan sonra ilk ses): `us-central1` ~1.4 sn, `eu` ~1.3 sn. Bluetooth HFP modu dahil.
  Sessizlik algılama 400 ms, hassasiyet yüksek.
- **Söz kesme:** sorunsuz.
- **Karakter:** persona talimatlarına tutarlı uyuyor ("Hımm...", "evlat", kısa cevap + karşı soru).
- **Not (Faz 1):** Türkçe isimler yazıya dökümde şaşabiliyor ("Eyüp" → "Elif"); hafıza (Faz 1.5) için isim doğrulama/teyit gerekecek.
- **Sorunlar:** ilk cümlede dil algılama bazen kayıyor (Portekizce/İspanyolca yazıya döküm);
  Bluetooth kulaklık mikrofonu yazıya dökme kalitesini düşürüyor. Windows'ta varsayılan giriş "Stereo Mix" olabiliyor (artık otomatik atlanıyor).

**Faz 1 ara ölçüm (27 Kasım 2026, `python -m nimbus`, Poly V4320 kablolu kulaklık, `eu`)**
- Gecikme ortanca **1.2 sn** (en iyi 1.0, en kötü 1.5). Bluetooth'tan kabloluya geçmek ~100-200 ms kazandırdı.
- Yazıya döküm 9/9 doğru; dil kayması görülmedi.
- "Sus" kuralı çalışıyor: "Peki... susuyorum."

**Durum makinesi testi (27 Kasım 2026)**
- Uyandırma → jest + anında kendini tanıtma ✓; "Uyusak mı?" deyince model kendisi vedalaşıp uykuya döndü ✓ (`uykuya_don`).
- Jestler BLOCKING: jestsiz cevaplar ~1.0-1.3 sn, **jestli cevaplar ~1.8-2.1 sn** (fonksiyon gidiş-dönüşü ~0.7 sn ekliyor).
  NON_BLOCKING + SILENT denendi: model jestle turu bitirip susuyordu.
- Karakter fazla felsefi ve "evlat" tekrarı çok; persona ince ayarı gerekecek.
- Not: kablolu kulaklık sadece bu test içindi, zorunlu değil. Bluetooth mikrofonlar telefon moduna düşüp kaliteyi/gecikmeyi kötüleştirebiliyor; sahne mikrofonu Faz 4'te seçilecek. Cihazı isimle seç (`NIMBUS_MIKROFON=...`), numaralar değişebiliyor.

## Faz 1: Çekirdek ve sanal yüz
- [ ] Gecikmeyi 1 sn altına indirme denemeleri: ~~kablolu mikrofon~~ (1.2 sn ✓), sessizlik süresi ayarı, dolgu replikleri
      Ölçüm aracı hazır (28.11): `./n gecikme` aynı cümleleri (model seslendiriyor, kayıt yok) farklı ayarlarla gönderir:
      sessizlik 400/300/200 ms, 20 ms ses parçası, düşünme "minimal", aramasız. Duraklamalı cümleler kısa sessizlikte
      "lafı ağzından alma" riskini ölçer. Sonuca göre ayar → sonra dolgu replikleri / "düşünüyor" ifadesi
      **Sonuç (28.11, 2 ölçüm turu):** cümle sonu → ilk ses ortanca ~970–1020 ms ve ayarlarla değişmiyor.
      Sessizlik 400→200 ms sunucunun "bitti" kararını 750→510 ms'ye çekiyor ama model ilk sesi yine ~1 sn'de veriyor
      (kendi içinde bekliyor). El VAD (biz "bitti" deriz) daha kötü: 300 ms'de 1194 ms; model açık sinyalden sonra ~880 ms
      harcıyor, otomatik modda ise konuşma sürerken hazırlanıyor. 20 ms parça daha kötü, arama aracı etkisiz, düşünme
      seviyesi ayarı projeye kapalı. 450 ms duraklamada hiçbir ayarda araya girmedi, 700 ms'de hepsinde girdi.
      → Sunucu tarafı ayarlar varsayılanda kalıyor; ~1 sn modelin tabanı. Kalan kazançlar: hoparlör tamponu (Windows'ta
      190 ms) ve hissedilen gecikme (konuşma bitince anında tepki).
- [x] Anında tepki (28.11): sen susunca 0.35 sn sonra yüzde düşünce noktaları + kaş, ESP32'de dönen mavi LED ve hafif baş
      eğme; Nimbus konuşmaya başlayınca biter. Yankı ve süren cevap tepki doğurmaz. (Dolgu sesleri ve hızlı model: şimdilik yok)
- [ ] Dil algılama kaymasına çözüm: Türkçe dil ipucu dene (`--dil-ipucu` hazır, test edilecek)
- [x] Deneme scriptini pakete böl: ses / oturum / persona / gövde (`nimbus/`)
- [x] Persona YAML v2 + yükleyici (özellik yüzdeleri, kurallar, hikâye)
- [x] Durum makinesi (UYKU → KARŞILAMA → SOHBET → VEDA), her kişi için ayrı Live bağlantısı
- [x] Fonksiyonlar: `jest(ad)` (göz kırp, gözleri kıs, şaşkın, düşün, gül, kızgın) ve `uykuya_don()`; sessiz (SILENT) yanıt
- [x] Ses genliğinden ağız senkronu → gövdeye bildiriliyor
- [x] Ağız senkronu v2: ses kartı gecikmesi kadar erteleme (ağız sesin önüne geçiyordu), 4 basamak yerine 0-1 sürekli açıklık,
      hızlı açılma / yavaş kapanma yumuşatması; ince ayar `NIMBUS_AGIZ_KAYDIR_MS` (servoda mekanik gecikme için de kullanılacak)
- [x] Jest gecikmesi: jestler artık modelden değil söylenen metinden yerelde üretiliyor (`ifade.py`), kelime duyulduğu an yüzde beliriyor
- [x] Persona v2.1: daha az felsefe, "Hımm"/"evlat" seyrek, daha çok espri → `personas/bulut-dede.yaml` olarak arşivlendi
- [x] Persona v3 (varsayılan): **ergen bulut**, çok bilmiş ve şımarık, ses Puck. Test: karakter çok iyi, gecikme ~1.35 sn sabit
- [x] Persona v3.1: kalıp tekrarı sınırı ("yok artık" 6 kez geçiyordu), ifade örnekleri çeşitlendi; jest aralığı 3.5 sn
- [x] Persona v4: kurallar azaltıldı, ton örnek diyaloglarla veriliyor (v3 "kasıntı" bulundu)
- [x] Jarvis yetenekleri (öne çekildi): Google araması (hava, haber, maç; desteklenmezse otomatik kapanır), tarih/saat/konum bilgisi
- [x] Ses seçme aracı: `python -m nimbus --ses-dinle` (30 Gemini sesi, aynı cümleyle art arda)
- [x] Ses seçimi: Puck "etkileyici değil" bulundu → `--ses-dinle` ile 12 ses dinlendi, **Zephyr** seçildi
- [x] Test (persona v4 + Zephyr): Google araması Vertex `eu`'da çalışıyor (hava durumu doğru, aramalı cevap ~2.5 sn), tarih ve konum doğru,
      konuşma daha doğal. Sorun: "sus dersen ne yaparsın?" sorusuna kuralını aynen okudu → talimatları ifşa etmeme kuralı eklendi
- [x] Yüz ifadeleri v4 konuşmasında seyrek tetikleniyordu → ifade kuralları doğal kelimelerle genişledi, soru cümlesinde kaş kaldırma,
      konuşurken hafif baş eğme ve kaş oynatma (mikro mimikler)
- [x] Persona: bilgi verirken önce laf sok/espri, sonra tek cümle bilgi ("bulut bilişim" cevabı ansiklopedik çıkmıştı)
- [x] Sanal yüz: **bulut karakter** (`web/index.html`), lokal HTTP + WebSocket sunucusu, ağız senkronu, 6 jest, uyku animasyonu, altyazı
- [x] Operatör komutları: Enter/u uyandır, v veda, s sıfırla, q çık
- [x] Konuşma kaydı (`logs/*.jsonl`)
- [ ] 🎬 İlk demo videosu (acelesi yok, ertelendi; ses/konuşma oturunca)

## Test altyapısı (27.11.2026)
- [x] Otomatik test paketi `tests/` (pytest, sahte Gemini/ses kartı): persona biçimi, ifade, hafıza, mikrofon seçimi,
      ağız senkronu, durum makinesi, söz kesme, arama yedeği, hafıza döngüsü, bulut yüz (Playwright), senaryo koşucusu.
      Her değişiklikten sonra Claude çalıştırır.
- [x] Senaryo koşucusu `python -m nimbus.senaryo`: gerçek Gemini ile yazılı senaryolar + kural kontrolleri + değerlendirici
      model; rapor `logs/senaryo-*.md`. Eyüp tek komut çalıştırır, raporu Claude okur.
- [x] İlk senaryo koşusu: **6/7** (hava, bilgi, talimat sızdırma, sus, kaba kullanıcı, özellik iddiası 5/5).
      Metin girişinde ilk ses ortanca 684 ms. Tek hata hafızada: NON_BLOCKING kisiyi_tani cümleyi yarıda kesip
      devamını sonraki tura karıştırıyordu → BLOCKING'e alındı; koşucu gecikmeli devamları toplayacak şekilde sağlamlaştırıldı.
- [x] 2. koşu (hafıza): hatırlama kusursuz ("Yine mi sen Deniz? Kedilerin..."). Yeni bulgu: model uykuya_don'u konuşmadan
      çağırıp sessizce uyuyabiliyor → o turda ses yoksa program ona veda cümlesi söyletiyor.
- [x] 3. koşu (hafıza): 5/5. 4. koşu (tümü, 28.11.2026): **7/7, hepsi 5/5**, metin girişinde ilk ses ortanca 662 ms.
- [ ] Senaryo testlerini Claude'un kendisinin koşturması: ağ izni (Admin → Capabilities: aiplatform.eu.rep.googleapis.com,
      oauth2.googleapis.com) + sadece Vertex AI yetkili ayrı servis hesabı gerekiyor. Şimdilik Eyüp tek komut koşturuyor.

## Faz 1.5: Jarvis yetenekleri
- [x] **Eylem:** `ekranda_goster` (bulut yüzün yanında bilgi kartı), `--sunum` ile `slayt` (ön plandaki pencereye ok tuşu;
      DevFest'te Nimbus sunum ortağı). Araç işleyicileri hata verse bile modele her zaman yanıt döner (BLOCKING donması yok).
      LED (WLED) donanımla birlikte Faz 2'ye kaldı. Senaryo ✓ (ekran_karti 5/5). Canlı sunum testi ✓ (ileri/geri/başa,
      art arda geçiş). Sonrası: adetli geçiş ("3 ileri") ve numarayla atlama ("17. slayta git": numara + Enter) eklendi.
- [x] Hafızadaki isimler (sadece isimler) talimata ekleniyor: model benzer sesi tanıdık isimle eşleştirsin ("Eyüp" 3. kez "Elif" duyuldu)
- [x] İsim teyidi: **örtük** ("Memnun oldum Eyüp" → yanlışsa kişi düzeltir, Nimbus hafızayı doğru adla günceller);
      sadece tuhaf isimlerde "X mi dedin?" ("Eyüp" iki kez yanlış duyuldu: Elif, Efe). Senaryo: isim_teyidi, isim_duzeltme
- [x] Senaryo koşucusu: değerlendirici artık ekran kartlarını ve araç çağrılarını da görüyor (kartları göremeyip yanlış başarısız sayıyordu)
- [x] **Hafıza:** `kisiyi_tani(ad)` (NON_BLOCKING + WHEN_IDLE: konuşmayı bekletmez), konuşma bitince ayrı metin modeliyle
      not çıkarma (konuşma sırasında fonksiyonla not almak jestlerdeki gibi akışı bozardı), benzer isim ipucu,
      `--hafiza` / `--unut AD`; kayıtlar yerelde `data/hafiza.json`. Not: kisiyi_tani artık BLOCKING (senaryo testi bulgusu).
      Senaryo testiyle doğrulandı ✓
- [x] **Görme:** `bak()` (BLOCKING) ile istek üzerine tek kare (OpenCV, 768 px JPEG); uyanınca ilk bakış (kapatılabilir);
      kamera sadece uyanıkken açık; fiziksel özellik yorumu yasak; senaryolarda kamera yerine resim (`senaryolar/gorseller/`).
      Senaryo bulgusu (1/2): ilk bakışta görüntüde kimse yokken kıyafete laf soktu (karşılama talimatı zorluyordu) ve
      kişisel sorularda "aura/iç enerji" klişesine kaydı → talimatlar düzeltildi.
      Canlı test: kulaklık, kırmızı tişört, siyah çerçeveli yuvarlak gözlük doğru görüldü ✓. Sorunlar: uyanınca karşılama ~8 sn
      (kamera açılışı bekleniyordu → bağlantıyla paralel açılış + 0.7 sn ısınma), "Bu ne?" sorusunda bakmadı → talimat genişledi.
- [ ] **Ek özellik (opsiyonel, varsayılan kapalı):** lokal yüz tanıma (embedding'ler cihazda kalır, README'de açık rıza notu)
- [ ] 🎬 "Seni gördü ve hatırladı" videosu

## GDG Cloud Konya kimliği (28.11.2026)
- [x] Kişilik: [`personas/gdg-cloud-konya.yaml`](personas/gdg-cloud-konya.yaml), ergen Nimbus "GDG Cloud Konya'nın bulutu" olarak; `.env` → `NIMBUS_PERSONA` ile varsayılan.
      Genel kişilik (`personas/nimbus.yaml`) tema bağımsızlık için duruyor.
- [x] Bilgi dosyası: [`bilgi/gdg-cloud-konya.md`](bilgi/gdg-cloud-konya.md), sadece topluluk sayfasından doğrulanan bilgiler
      (organizatörler, geçmiş etkinlikler, DevFest Konya'26). Persona'daki `bilgi_dosyasi` alanıyla talimata eklenir.
- [x] Senaryolar: [`senaryolar/gdg-cloud-konya.yaml`](senaryolar/gdg-cloud-konya.yaml) (kimlik, etkinlik bilgisi, uydurma tuzağı) → 3/3 ✓, ilk ses ~0.6 sn.
      Bulgular: örnek diyaloglar sık sorulan soruların aynısı olunca model kelimesi kelimesine kopyaladı → örnekler değişti;
      "maalesef bilgim yok" gibi resmi kalıp ve tanıtım cümlesi tekrarı → iki kişiliğe de kural eklendi.
- [ ] Daha fazla detay (Eyüp verecek): kuruluş yılı, üye sayısı, sosyal medya hesapları, ekip üyeleri, yaklaşan etkinlikler.
      Yeni etkinlik oldukça `bilgi/gdg-cloud-konya.md`'ye bir satır eklemek yeterli.

## Faz 2: Donanım
- [x] Mimari kararı: **ESP32-S3 ince istemci** (beyin dizüstünde; ileride Pi'ye taşınabilir, ESP32 değişmez) ✓ 28.11.2026
- [ ] Alışveriş: [`donanim/ALISVERIS.md`](donanim/ALISVERIS.md) (zorunlu + LED halka + dokunmatik, ~1.700–2.300 TL); sipariş Eyüp'te
- [ ] Lehim: alışverişle aynı yerde, liste [`donanim/ELEKTRONIKCI.md`](donanim/ELEKTRONIKCI.md) (INMP441, MAX98357A, NeoPixel, TTP223)
- [x] Bağlantı şeması: [`donanim/BAGLANTI.md`](donanim/BAGLANTI.md) + [`baglanti.svg`](donanim/baglanti.svg)
- [x] ESP32 yazılımı: [`donanim/esp32/`](donanim/esp32/) (PlatformIO, Arduino core 2.0.17). Mikrofon → Wi-Fi → dizüstü,
      ses → hoparlör, ağız servosu çalınan sesten (ağ gecikmesinden bağımsız), baş servosu jestlerle, LED halka durum/jest,
      dokunma (uyan / sus / basılı tut: veda), UDP ile dizüstünü otomatik bulma, açılış testi (ışık, servo, bip)
- [x] Dizüstü tarafı: `nimbus/esp32.py` (WebSocket köprüsü, anahtarlı), `./n --esp32`, `./n esp32-yukle`, `./n esp32-izle`;
      ESP32 modunda yarım dubleks (mikrofon ve hoparlör aynı kutuda), söz kesme 'k' komutu / dokunma
- [x] Donanımsız deneme: `./n --esp32-sanal` (dizüstü mikrofonu/hoparlörü ağ protokolü üzerinden) + 13 test.
      Canlı ✓ 28.11: karşılama, hafıza (Eyüp'ü tanıdı), jestler ESP32'ye gitti, gecikme 1.0–1.7 sn (ortanca ~1.1, öncekiyle aynı)
- [x] Derleme Eyüp'ün bilgisayarında ✓ (RAM %17, flash %14; derleyici kurulu)
- [ ] Parçalar gelince: kurulum, kalibrasyon (ağız açıları, ses, mikrofon kazancı), gecikme ölçümü
- [ ] Kalabalık için ses yükseltme (27.12: %70'te sakin odada yeterli). Sırayla: `NIMBUS_ESP32_SES=100` → amfinin GAIN pini GND'ye
      (9 → 12 dB) → ikinci hoparlör paralel (8 Ω + 8 Ω = 4 Ω) → sahnede ayaklı mikrofon
- [x] Son sepet ikinci ajan turuyla kontrol edildi (06.12): eşleştirici + kurulum provacısı → sipariş doğru, parça değişikliği yok.
      Belgeler halkasız kuruluma göre yeniden yazıldı: adım adım kurulum (önce çıplak kartla yükleme, COM/CH343 sürücü,
      multimetreyle 5V ve kutup kontrolü, ray etiketleme ve GND köprüsü, servo için 3'lü header, TTP223B), lehim listesine
      hoparlör soketi ve kartın "RGB" köprüsü (iki USB-C'li klon kartlarda LED bu köprü kapanmadan yanmaz); açılış testinin
      renk turu kart LED'inde de görünüyor.
- [x] Sipariş öncesi inceleme (28.11): alternatif araştırması → "siparişi değiştirme"; yankı gidermeli lehimsiz kartlar
      (ReSpeaker XVF3800, Waveshare ESP32-S3-AUDIO, BOX-3) TR'de stokta yok. Faz 2 sonunda sözü kesebilme gerekirse
      XVF3800 + XIAO ya da ESP-SR AEC denenir. Kalabalık stant için öneri: dokun-konuş + yarım dubleks; yedek kardioid el mikrofonu.
      Donanım kontrolünden: servo boştayken sinyal kesiliyor (uğultu/akım/mikrofona ses yok), INMP441 kanal seçeneği
      `.env` ile (`NIMBUS_ESP32_MIK_SAG`), LED 3.3V veri riski için sorun giderme notu. 5V 2A sınırda: LED parlaklığı %31'de kalsın.
- [x] Ajan ekibi incelemesi (28.11): donanım denetçisi + sorgulayıcı + alternatif araştırmacısı. Sipariş değişmedi.
      Düzeltilen: **ESP32 metin komutlarını hiç tanımıyordu** (Python boşluklu JSON, ESP32 boşluksuz arıyordu → durum/jest/sustur
      çalışmazdı; sanal testte görünmüyordu) → kompakt JSON + boşluğa dayanıklı ayrıştırıcı + test; aramasız tekrar denemede
      hafızaya iki kez yazma ve aramanın gün boyu kapanması; belgelerde 3A/4 Ω tutarsızlıkları; servo kol konumu; LED için
      330 Ω + diyot; servo dinlenmesi `.env` ile kapatılabilir; .gitignore'a anahtar dosyaları.
- [ ] Başa takma / kaldırma sensörü (dokunmatik ile başlandı)
- [ ] Sesle söz kesme (ESP32): şu an yarım dubleks (Nimbus konuşurken mikrofon kapalı, yankı olmasın diye), kesmek için
      dokunma / 'k'. Parçalar gelince: 1) enerji tabanlı söz kesme (mikrofon, hoparlör yankısından belirgin yüksekse kes;
      kutu sabit olduğu için ayarlanabilir), 2) gerekirse ESP32-S3 yankı giderme (ESP-SR AFE / AEC)
- [ ] Jestleri önceden animasyon olarak hazırlama (Bottango / Blender), modelin fonksiyonla tetiklemesi
- [ ] 🎬 Fiziksel demo videosu

## Sahne dayanıklılığı (ajan incelemesinden, öncelik sırasıyla)
- [~] **Live bağlantı yönetimi:** ✅ go_away gelince cümlesini bitirip vedalaşır; ✅ sohbet ortasında koparsa bir kez yeniden
      bağlanır (kişiyi unutmaz); ✅ internet yoksa kayıtlı klip (`./n klip`) + gri yüz + ESP32'de kırmızı nefes.
      **Kalan (prova döneminde):** oturum sürdürme (session resumption), Vertex'te gerçek koparma testiyle
- [x] **Boşta zaman aşımı:** 30 sn kimse konuşmazsa otomatik veda (`NIMBUS_BOSTA_SN`); veda 12 sn'de bitmezse yine uyur
- [ ] **Dokun-konuş modu** (kalabalık stant varsayılanı): ziyaretçi dokunur, yakından konuşur; el ile konuşma başı/sonu.
      **Donanım gelince:** dokunmatiğin gerçek tepkisi görülmeden ayarlanmayacak (CALISMA.md kural 2)
- [x] **Hafıza güvenliği:** `NIMBUS_ETKINLIK=1` (ilk bakış kapalı, hafıza teyitli), `NIMBUS_HAFIZA=acik|teyit|kapali`;
      teyitte onaylanmayan kişi hafızaya karışmaz; çocuğun okul/ev/yaşı not edilmez; `./n temizle`
- [~] **Kişilik güvenliği:** ✅ kurallar kodda, her personada (`GUVENLIK_TALIMATI`); ✅ `senaryolar/guvenlik.yaml` (5 senaryo).
      Kalan: senaryoları gerçek modelle koşup geçirmek; stantta `NIMBUS_ILK_BAKIS=0` kararı
- [ ] **Sağlık görünürlüğü:** mikrofon görevi / hoparlör iş parçacığı / ESP32 koparsa yüzde ve LED'de görünsün, konuşma bitsin
- [ ] **Stant ağı:** ayrı cep router'ı, ESP32'de sabit `NIMBUS_ESP32_SUNUCU`, dizüstü interneti kablo/USB tethering
- [~] **Etkinlik sürümü:** ✅ requirements, PlatformIO Core ve kütüphane sürümleri sabit (`donanim/KART.md`, test kontrol eder);
      ✅ GitHub Actions: her push'ta pytest + ESP32 derlemesi. Kalan: etkinlik öncesi etiket (`git tag`), GitHub'da secret scanning
- Maliyet tahmini (Vertex fiyat sayfasından): 6 saatlik stant, 90-120 ziyaretçi ≈ $10-20 (uzun sohbetlerle $30-40)

## Faz 3: Kabuk ve tema
- [~] **Kabuk prototipi v1 (23.12):** masa üstü ~22 cm bulut, açılıp kapanan çene, beyaz kaide + dört renkli şerit; bütün parçalar çizildi, çarpışma hesapla kontrol edildi: [`kabuk/KABUK.md`](kabuk/KABUK.md). Parça ölçüleri satıcı sayfalarından alındı. Sırada: deneme baskısı (çene + servo yatağı)
- [x] Kabuk son hali ✓ 27.12: dokunma ve mikrofon yuvası, parçaların yeri, vida tapaları, isteğe bağlı powerbank katı
- [ ] Ekranlı gözler: 2× GC9A01 1,28" yuvarlak ekran (~290–540 TL/adet); göz kırpma, uyuyunca kapanan kapaklar. Kabuk hazır (aynı 3 vida)
- [ ] Powerbank: az akımda kendini kapatıyor mu denenecek; Eyüp'ünki 14 × 7 cm, kat 15 × 8 × 2,4 cm'ye kadar alıyor
- [ ] USB'siz çalışma: ESP32'yi 5V rayından besle (kartın 5V pini; USB asla aynı anda takılmaz, önce karttaki koruma kontrol edilecek)
- [ ] Tema belli olunca persona + kabuk tasarımı
- [ ] Ağız mekanizması, 3D baskı ya da hazır obje

## Faz 4: Sahne ve yayın
- [ ] **Sahne düzeni (karar 28.11):** Eyüp sahne mikrofonuyla konuşur (salon hoparlörleri); Nimbus kendi mikrofonu (INMP441)
      ile duyar ve kendi hoparlöründen konuşur; Nimbus'un önünde ayaklı ikinci bir mikrofon, Eyüp gerektiğinde açıp kapatır.
      Yarım dubleks sayesinde salondan dönen kendi sesine cevap vermez. Provada: alkış/gürültü tepkisi, mikrofon kapalıyken duyulabilirlik
- [ ] Gürültülü salon testi (yönlü mikrofon, yedek bas-konuş modu)
- [ ] Yedekler: mobil hotspot, kayıtlı demo videosu
- [x] Ücretli katman (Vertex AI kredisi) Faz 0'dan beri kullanılıyor
- [ ] README, blog, konuşma hikâyesi: *"Hareket eden obje → konuşan karakter → seni gören ve hatırlayan Jarvis"*

---

## Karar günlüğü
| Tarih | Karar | Neden |
|---|---|---|
| 27.11.2026 | Ürün tema bağımsız bir "konuşan obje" kiti olacak | DevFest teması her yıl değişiyor, teknoloji aynı kalıyor |
| 27.11.2026 | Beyin: Gemini Live (Claude yok) | Ses + model + araç çağrısı tek bağlantıda, düşük gecikme, Google kredileri, DevFest uyumu |
| 27.11.2026 | Marka adı **Nimbus**, repo `eyupece/nimbus-ai` | Bulut (Google Cloud) + hale/ruh + Nimbus 2000 göndermesi |
| 27.11.2026 | Repo baştan public, şimdilik doğrudan `main` | Görünürlük, IP riskini azaltma; çekirdek oturunca branch + PR düzeni |
| 27.11.2026 | Yüz tanıma opsiyonel ek özellik, varsayılan kapalı | Ana özellik değil; alanda KVKK izinleri hazır ama public repo başka ortamlarda kullanılacak |
| 27.11.2026 | Arka uç: Vertex AI (`devfest-konya-2026`, `eu`) | AI Studio prepay hatası; Vertex Cloud kredisiyle çalışıyor, veriler eğitimde kullanılmıyor |
| 27.11.2026 | Faz 0 sonucu: Gemini Live yeterli, B planı yok | Karakter tutarlı, söz kesme sorunsuz, gecikme ~1.3 sn (iyileştirilecek) |
| 27.11.2026 | Faz 1: düz `google-genai` SDK (ADK yok) | Faz 0 kodu çalışıyor; ses akışı ve gecikme tamamen bizim kontrolümüzde |
| 27.11.2026 | Sanal yüz: bulut karakter | Nimbus markasıyla bütünleşik; temaya göre sonra değişir |
| 27.11.2026 | İlk demoda karar modu yok | Önce sohbet + yüz; karar senaryosu sonra seçilecek |
| 27.11.2026 | Her kişi için ayrı Live bağlantısı (uyandır → bağlan, veda → kapat) | Bağlam temiz kalır, oturum süre sınırına takılmaz, uykuda maliyet yok |
| 27.11.2026 | Operatör yönlendirmesi `[Sahne yönetimi]` önekli metin mesajıyla | Model sesli cevap verir, operatörden bahsetmez; ayrı bir kanal gerekmez |
| 27.11.2026 | Jestler model fonksiyonu değil, metinden yerel kural | BLOCKING jest cevabı 0.5-2.5 sn geciktiriyordu (bir seferinde 3.9 sn); NON_BLOCKING'de model susuyordu |
| 27.11.2026 | Ağız ses kartı gecikmesi kadar ertelenir, 0-1 sürekli açıklık | Ağız sesin ~100-200 ms önünden gidiyordu, 4 basamak kaba görünüyordu |
| 27.11.2026 | Nimbus'un karakteri: ergen bulut (çok bilmiş, şımarık), ses Puck | Sahnede daha komik, seyirciyle rahat dalga geçer; dede persona ayrı dosyada duruyor |
| 27.11.2026 | Nimbus'un sesi: Zephyr | 12 sesin art arda dinlendiği testte en iyisi bulundu (Puck etkileyici değildi) |
| 27.11.2026 | Test: otomatik paket + senaryo koşucusu; insan testi sadece his gerektirenlere | Elle tek tek test yorucu; sesli testi bulut ortamı yapamıyor (Gemini erişimi yok), metin senaryoları Eyüp'ün makinesinde koşar |
| 27.11.2026 | PO rolü Claude'da (ROADMAP.md ile), Eyüp karar verir | Eyüp yönlendirilmek istiyor; ayrı rol yapan agent ekibi bu boyutta fazla yük |
| 28.11.2026 | İsim teyidi örtük (adı cevapta söyle), açık soru sadece tuhaf isimlerde | Her yeni kişiye "X mi dedin?" sahnede yapay; ad söylenince kişi yanlışsa zaten düzeltir |
| 27.11.2026 | Commit'leri Claude atar (Eyüp adına), push'u Eyüp yapar | Bu oturumun GitHub yazma yetkisi yok; Eyüp kod/komutla uğraşmak istemiyor |
| 28.11.2026 | Nimbus = GDG Cloud Konya ekip üyesi (`personas/gdg-cloud-konya.yaml`), genel kişilik de duruyor | Eyüp ana organizatör, marka kullanımında sorun yok; tema bağımsızlık bozulmasın diye ayrı persona + ayrı bilgi dosyası |
| 28.11.2026 | Faz 2 mimarisi: ESP32-S3 ince istemci; LED halka + dokunmatik alınıyor, kameralı kart sonraya | Ucuz, hızlı, yazılımın çoğu hazır; ses yine objeden çıkar; ileride beyin Pi'ye taşınabilir |
| 28.11.2026 | Gecikme: Live sunucu ayarları (sessizlik, el VAD, parça boyutu) varsayılanda kalır | Ölçüm: hiçbiri ~1 sn tabanını düşürmedi, el VAD kötüleştirdi |
| 28.11.2026 | Sahnede Nimbus sesi kendi hoparlöründen, önüne ayaklı mikrofon; ayrı "sahne modu" yazılımı yok | Ek yazılım gerektirmez, yarım dubleks yankıyı önler, açıp kapatmak Eyüp'te |
| 06.12.2026 | Kart/sürüm/pin tek kaynakta (`donanim/KART.md`), çalışma kuralları (`CALISMA.md`) | Pin ve sürüm uydurulmasın; hata düzeltilirken çalışan kısım bozulmasın. Test koddaki pinleri belgeyle karşılaştırır |
| 06.12.2026 | Güvenlik kuralları persona dosyasında değil kodda | Yeni persona yazılınca unutulmasın; aile/çocuk izleyicisi |

## Fikir havuzu (ertelenenler)
- **Karar modu senaryoları** (SORGU → KARAR): Nimbus 3-4 soru sorup kişi hakkında dramatik bir karar açıklar.
  1. **GDG teknoloji evleri:** Cloud / Android / Web / AI. *"Hımm… gece yarısı kod yazan ama her şeyi ölçeklemek isteyen bir ruh… CLOUD!"* DevFest'e birebir uyar, fotoğraf anı yaratır.
  2. **Geliştirici kişilik tipleri:** Kaşif / Mimar / Sanatçı / Hacker. Teknolojiden bağımsız, eğlenceli.
  3. **Kehanet:** kategori yok, kişiye özel komik bir kehanet. En serbest, her seferinde farklı.
- **Trend radarı agent'ı:** haftalık kaynak tarama + proje adayları + Türkçe bülten (şapkadan sonraki "çılgın projeyi" bulan araç).
- **Claude'u ikinci beyin olarak eklemek:** Gemini Live konuşur, ağır kararlarda araç çağrısıyla Claude'a danışır.
- **Diğer "beklenmedik cihaza AI" fikirleri:** çevirmeli telefon, daktilo, fiş yazıcısı, konuşan saksı.

## Bilinen riskler
- **Yankı ve salon gürültüsü:** ilk testler kulaklıkla; hoparlörde `--yarim-dubleks`.
- **Salon interneti:** Live API tamamen bulutta; yedek bağlantı şart.
- **Türkçe ses kalitesi:** eski modellerde ses robotlaşması ve isim telaffuz hataları raporlanmış; Faz 0'da kulakla doğrula.
- **Proaktif ses:** `gemini-3.8-live`'da kapatılamıyor; model bazen cevap vermemeyi seçebilir, sahne akışında hesaba kat.
- **Fikri mülkiyet:** repo'da "Sorting Hat" / "Hogwarts" yok; örnek personalar özgün.

## Referanslar
| Proje | Ne alıyoruz |
|---|---|
| [GefryV3/esp32-voice-assistant](https://github.com/GefryV3/esp32-voice-assistant) (MIT) | ESP32-S3 ince istemci + Python beyin + Gemini Live mimarisi |
| [stoney66/talking-prop](https://github.com/stoney66/talking-prop) (MIT) | Ses şiddetinden 4 seviyeli çene senkronu, persona dosyası, yarım dubleks |
| [Thokoop/billy-b-assistant](https://github.com/Thokoop/billy-b-assistant) (kişisel/eğitim lisansı, sadece fikir) | Yüzdelik persona özellikleri, web arayüzü, fiziksel müdahale düğmesi |
| [amazing8bits/talking-skull](https://github.com/amazing8bits/talking-skull) | Kişiyi fark edip bakma, düşünürken göz jestleri, çenenin sesin önünden gitmesi |
| [madebyparth/nova-ai](https://github.com/madebyparth/nova-ai) (MIT) | En sade ESP32 + FastAPI + Gemini Live örneği |
| [ElatoAI](https://github.com/ImPapaGhost/ElatoAI) | B planı: ElevenLabs / çoklu sağlayıcı ESP32 |
| [ADK bidi-streaming](https://adk.dev/streaming/dev-guide/part1) | Değerlendirildi, şimdilik düz SDK tercih edildi (Karar günlüğü) |
| ghelfyfx (Instagram) | İlham: büyülü görünen animatronik objeler |
