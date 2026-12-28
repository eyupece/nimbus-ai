# Nimbus bedeni: kurulum ve bağlantı

> Parçalar: [`ALISVERIS.md`](ALISVERIS.md) · Lehim: [`ELEKTRONIKCI.md`](ELEKTRONIKCI.md) · Kart, sürümler ve pinler: [`KART.md`](KART.md) (tek doğruluk kaynağı)
> Şimdiki kurulum **LED halkasız**: durum ışığı kartın üstündeki küçük renkli LED. Halka Faz 3'te eklenecek (şemada gri).

![Bağlantı şeması](baglanti.svg)

Sırayı bozma: önce kartı tek başına yükle, sonra kablola. Her adımın sonunda "✅ kontrol" satırını yap.

## Adım 0: Önce bil

- **ESP32'yi breadboard'a takma.** Kart geniş; pinlerinden **dişi-erkek** kablolarla breadboard'a bağlan.
- **3V3 ile 5V'u karıştırma.** Mikrofon ve dokunmatik **3V3**'e; amfi ve servolar **5V**'a. 5V'u 3V3 tarafına vermek ESP32'yi ve mikrofonu yakar.
- **USB'yi kartın "COM" yazan girişine tak** (diğeri "USB"). Seri ekran sadece COM girişinden çalışır.
- **Kartın `5V` pinine şimdilik hiçbir şey bağlama.** Geliştirirken kart USB'den beslenir. (Dizüstüsüz kullanıma geçince değişecek; o zaman USB'yi asla aynı anda takma.)
- Kart üzerinde pinler "GPIO4" değil sadece **4** diye yazar. Kullandığımız pinlerin hepsi kartın **aynı kenarında**:
  `3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 … 5V GND`. **8 ile 9 arasındaki 3 ve 46'ya hiçbir şey takma.**
- **Hoparlörün hiçbir teli GND'ye gitmez**; iki tel sadece amfinin klemensine.

## Adım 1: Çıplak kartla ilk yükleme (kablo bağlamadan)

1. `.env` dosyasına Wi-Fi bilgilerini yaz (ESP32 sadece **2.4 GHz** ağa bağlanır; telefon hotspot'u olur):
   ```
   NIMBUS_WIFI_AD=ag-adi
   NIMBUS_WIFI_SIFRE=sifre
   ```
   (`.env.example`'dan kopyalıyorsan satır başındaki `#` işaretini sil.)
2. Kartı USB-C ile **COM** girişinden tak. Windows'ta **Aygıt Yöneticisi → Bağlantı noktaları (COM ve LPT)** altında
   "USB-SERIAL CH343 (COMx)" ya da "CP210x (COMx)" görünmeli.
   - Hiçbir şey görünmüyorsa: kablo sadece şarj kablosu olabilir (başka kablo dene) ya da sürücü eksik (WCH **CH343SER** sürücüsünü kur).
3. `./n esp32-yukle` → yüklenir, seri ekran açılır. Birden fazla COM varsa: `./n esp32-yukle --port COM5`.
4. ✅ **kontrol:** seri ekranın başında `Kart: ESP32-S3 rev ..., flash 16 MB, PSRAM 8 MB` yazar (farklıysa dur: [`KART.md`](KART.md) bölüm 4).
   Sonra `Wi-Fi bağlandı, IP: ...` görünür; kartın LED'i **sarı**dan **turuncu yanıp sönme**ye geçer.
   Seri ekranı Ctrl+C ile kapat, USB'yi çıkar.

## Adım 2: Raylar ve güç (multimetre ile)

Breadboard'un iki ray çifti var. Bantla etiketle:
- **Üst çift = 5V / GND** (adaptörden)
- **Alt çift = 3V3 / GND** (ESP32'den)

1. Multimetreyi **süreklilik (bip)** kademesine al. Bir rayın sol ucuyla sağ ucuna dokun: **ötmeli**. Ötmüyorsa ray ortadan bölünük; ortadaki boşluğu bir erkek-erkek kabloyla köprüle (dört ray için de bak).
2. **İki GND rayını birbirine bağla** (erkek-erkek kablo: üst − ↔ alt −).
3. **Klemensli jak:** iki erkek-erkek kablonun birer ucunu **+** vidasına, iki tanesini **−** vidasına sıkıca vidala; diğer uçları üst **+** ve üst **−** raya tak (her hatta iki kablo, akım için).
4. **Kondansatör (1000 µF):** uzun bacak **+** raya, çizgili (kısa) bacak **−** raya. Ters takma. Bir tanesini servoların yanına, istersen ikincisini amfinin yanına.
5. Adaptörü jaka tak, prize tak. Multimetreyi **DC V (20 V)** kademesine al: kırmızı uç üst +, siyah uç üst −.
   ✅ **kontrol: +4.9 ile +5.5 V arası** (boştayken adaptör biraz yüksek gösterir, ilk ölçüm 09.12: 5.35 V; üst sınır amfinin VIN'i 5.5 V, MG90S 4.8–6 V). Ekranda eksi (–) görürsen kutup ters: **hiçbir şey bağlama**, kabloları yer değiştir.
6. Adaptörü çek. ESP32'nin **GND** pinini dişi-erkek ile **alt − raya**, **3V3** pinini **alt + raya** bağla.

## Adım 3: Mikrofon (INMP441) → alt ray (3V3)

| INMP441 | Nereye |
|---|---|
| VDD | alt **+** (3V3) |
| GND | alt **−** |
| L/R | alt **−** |
| SCK | ESP32 **4** |
| WS | ESP32 **5** |
| SD | ESP32 **6** |

Mikrofon deliği dışa baksın; hoparlörden olabildiğince uzak dursun (ikinci breadboard bunun için).

## Adım 4: Amfi (MAX98357A) + hoparlör → üst ray (5V)

Gelen amfide pin şeridi **dik açılı** (yana bakar) ve lehimli: breadboard'a takılmaz, iğnelere **delikli uçlu** kablolar geçirilir.

| MAX98357A | Nereye |
|---|---|
| VIN | üst **+** (5V) |
| GND | üst **−** |
| BCLK | ESP32 **15** |
| LRC | ESP32 **16** |
| DIN | ESP32 **7** |
| GAIN, SD | boş bırak |
| Klemens + / − | hoparlörün iki teli |

Klemense takmadan önce multimetre **Ω (200)** kademesinde hoparlör tellerini ölç: ✅ **~6–8 Ω**.

## Adım 5: Servolar (MG90S) → üst ray (5V)

Servonun ucu 3 delikli dişi soket (kahverengi = GND, kırmızı = 5V, turuncu ya da sarı = sinyal). En kolayı
(22.12.2026'da böyle denendi ✅): jumper kabloların **iğneli uçlarını doğrudan soketin deliklerine** it, diğer uçları
aşağıdaki yerlere. (İstersen pin header şeridinden 3'lük parça kırıp breadboard'a takarak da olur.)

| Servo | Kahverengi sıra | Kırmızı sıra | Turuncu sıra |
|---|---|---|---|
| Ağız / çene | üst **−** (erkek-erkek) | üst **+** (erkek-erkek) | ESP32 **17** (dişi-erkek) |
| Baş eğme | üst **−** | üst **+** | ESP32 **18** |

Servo kollarını Adım 8'deki açılış testinden **sonra** tak. Açılışta ağız **kapalı** (90°), baş **uyku** konumunda
(110°, hafif öne eğik) durur: kolları bu konumlara uygun tak. Baş ya da çene kendi ağırlığıyla sarkıyorsa
`.env`'e `NIMBUS_ESP32_SERVO_DINLEN=0` yazıp yeniden yükle.

## Adım 6: Dokunma (TTP223B) → alt ray (3V3)

| TTP223B | Nereye |
|---|---|
| VCC | alt **+** (3V3) — **5V'a değil** |
| GND | alt **−** |
| SIG (ya da I/O, OUT) | ESP32 **9** |

Pin sırası modüle göre değişir; **üstündeki yazıya bak**. Açılışta sensöre dokunma (kendini ayarlar).
Dokununca: uykudaysa uyanır, konuşuyorsa susar; **1,2 sn basılı tut**: vedalaşır.

## Adım 7: Işık

Kablo yok: kartın üstündeki renkli LED durum gösterir (yanmıyorsa ön yüzde LED'in yanındaki "RGB" pedleri birleştirilmeli, bkz. ELEKTRONIKCI.md).
_LED halka (Faz 3): 5V → 1N5819 diyot → halka 5V; GND → −; DIN → 330 Ω → ESP32 8._

## Adım 8: İlk çalıştırma

1. **Önce adaptörü, sonra USB'yi tak.** (Modüller beslemesizken ESP32 sinyalleri onları ters yönden beslemeye çalışır.)
2. `./n esp32-yukle` → açılış testi: **ağız açılıp kapanır, baş sağa sola döner, hoparlörden "bi-dip" gelir, LED kısa bir renk turu atar.**
   Seri ekranda `mikrofon seviyesi` yazar: ✅ konuşunca sayı yükselmeli.
3. Ctrl+C, sonra `./n --esp32`. LED turuncudan **maviye** dönerse bağlandı. Dokun ya da Enter'a bas: Nimbus uyanır.

Mikrofon (INMP441) henüz takılı değilse: `./n --esp32 --pc-mikrofon`. Nimbus seni bilgisayarın mikrofonundan duyar, ESP32'den konuşur.

Windows ilk seferde "Python ağa erişmek istiyor" diye sorar: **Özel ve Ortak ağlar** ikisini de işaretle
(telefon hotspot'u çoğu zaman "Ortak" sayılır; sadece "Özel" seçilirse ESP32 bağlanamaz).

## Işıklar ne diyor?

| Işık | Anlamı |
|---|---|
| Sarı | Wi-Fi aranıyor (ad/şifre ya da 2.4 GHz kontrol et) |
| Turuncu yanıp sönme | Wi-Fi var, Nimbus bulunamadı (dizüstünde `./n --esp32` açık mı, aynı ağda mı?) |
| Sönük mavi nefes | Uykuda (ışıklı odada zor görünür; `.env`: `NIMBUS_ESP32_LED=160`) |
| Beyaz, konuşurken parlıyor | Sohbet |
| Mavi (cevap öncesi) | Seni duydu, düşünüyor |
| Sarı / kırmızı / mor | Gülüyor / sitem ediyor / şaşırdı |
| Yavaş kırmızı nefes | Çevrimdışı: dizüstünün interneti yok, Nimbus buluta bağlanamadı (kayıtlı klibi çalar). Bir sonraki dokunuşta tekrar dener |

## Sorun giderme

| Belirti | Çözüm |
|---|---|
| Aygıt Yöneticisi'nde COM yok | Şarj-only kablo ya da sürücü eksik (Adım 1) |
| `Could not open port` / `Access denied` | Başka bir seri ekran açık (başka terminal, Arduino IDE): kapat |
| `Failed to connect` / yükleme başlamıyor | Kartta BOOT'a basılı tut, RST'ye bas-bırak, BOOT'u bırak, tekrar `./n esp32-yukle` |
| Seri ekran boş | Kablo "USB" girişinde: "COM" girişine tak |
| `Wi-Fi bağlandı` hiç gelmiyor | Ad/şifre yanlış ya da ağ 5 GHz; `.env`'i düzelt, yeniden yükle |
| Turuncuda kalıyor | Önce seri ekranda `Nimbus: <dizüstü IP>:8766` var mı bak (yoksa ikisi aynı ağda değil; telefon hotspot'u en kolayı, dizüstünü de ona bağla). Varsa **Windows güvenlik duvarı**: telefondan `http://<dizüstü IP>:8766/esp32` açılmıyorsa engelli demektir. Yönetici PowerShell'de (22.12.2026'da böyle çözüldü ✅): `New-NetFirewallRule -DisplayName "Nimbus ESP32" -Direction Inbound -Protocol TCP -LocalPort 8766 -Action Allow -Profile Any` ve Python'u engelleyen eski kurallar için `Get-NetFirewallRule -Action Block -Direction Inbound | Where-Object { ($_ | Get-NetFirewallApplicationFilter).Program -like "*python*" } | Disable-NetFirewallRule`. Son çare: `.env`'e `NIMBUS_ESP32_SUNUCU=<dizüstü IP>` yazıp yeniden yükle |
| Ses yok | Amfi VIN üst + rayda mı, DIN 7'de mi? `NIMBUS_ESP32_SES=90`; hâlâ kısıksa amfinin GAIN pinini − raya bağla (+3 dB) |
| Nimbus duymuyor | Seri ekranda mikrofon seviyesi konuşunca yükseliyor mu? Değilse SCK/WS/SD kabloları; çok düşükse `NIMBUS_ESP32_MIK_KAYDIR=11` |
| Ses arada bir kesiliyor / çıtırdıyor | Önce `./n esp32-ses --olc`: Nimbus kendi hoparlörünü dinler; sebep ağ mı (📶), kablo mu (🔌), servo/güç mü (⚡) söyler. `./n esp32-ses` ise durmadan çalar, o sırada amfi kablolarını tek tek oynat. Sırayla dene: telefonu (hotspot) ve dizüstünü ESP32'ye yaklaştır → amfi klemensindeki telleri sık → ağız servosunun fişini çıkarıp dinle (düzelirse 5V zayıf). Dizüstü tarafındaki pay: `nimbus/esp32.py` `ONDEN_SN` |
| Mikrofon sesi parazit mi gerçek mi, emin değilsen | `./n esp32-mik`: 5 sn sus, 5 sn konuş; kaydeder ve yorumlar (`data/mik-test.wav`) |
| Mikrofon seviyesi hep ~0 (kablolar doğru) | INMP441 diğer kanaldan veriyor: `NIMBUS_ESP32_MIK_SAG=1` |
| Servo titriyor / ESP32 yeniden başlıyor | Kondansatör takılı mı, iki GND rayı birleşik mi, servolar üst (5V) raydan mı besleniyor? Yük altında rayda ≥4.75 V ölçülmeli |
| Ağız ters yöne açılıyor | `NIMBUS_ESP32_AGIZ_KAPALI` ve `NIMBUS_ESP32_AGIZ_ACIK` (örn. 90 ve 120) |
| Kart LED'i hiç yanmıyor | Ön yüzde LED'in yanındaki "RGB" pedleri açık (lehimle birleştir). Birleşikse `NIMBUS_ESP32_KART_LED=38` dene |

`.env`'deki `NIMBUS_ESP32_...` ayarları değişince her seferinde `./n esp32-yukle` ile yeniden yükle.
