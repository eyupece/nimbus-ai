# Kart, ortam ve pin kimliği

Bu dosya Nimbus gövdesinin **tek doğruluk kaynağıdır**. "ESP32" yazmak yetmez: hangi kart, hangi modül, hangi
çekirdek, hangi kütüphane sürümü, hangi pin. Burada olmayan bir pin ya da sürüm koda yazılmaz; önce buraya
kaynağıyla eklenir. `tests/test_pinler.py` koddaki pinleri bu tabloyla ve yasak pin listesiyle karşılaştırır.

Durum sütunu: **✅ belgeyle doğrulandı** · **🔲 kart gelince doğrulanacak** (Adım 1'de seri ekrandan bakılır).

## 1. Kart

| Alan | Değer | Kaynak / durum |
|---|---|---|
| Satıcıdaki ad | ESP32 S3 DevKitC-1 N16R8 WiFi ve Bluetooth Geliştirme Kartı (Bigbang3d ürün kodu 56625706) | Sipariş 84648809 ✅ |
| Gerçek kart | **YD-ESP32-S3** (arka yüzde `YD-ESP32-23`, `2022-V1.3`; VCC-GND Studio tasarımı DevKitC-1 klonu). İki USB-C: **COM** (USB-UART, CH343) ve **USB** (yerel USB). Arkada `USB-OTG` köprüsü var (dokunma); arkada "RGB" köprüsü **yok**, ön yüzde LED'in yanında "RGB" yazısı var | Gelen kartın iki yüzünün fotoğrafı (09.12.2026) ✅ |
| Modül | Gelen kartta etiket **`ESP32-S3-N16R8`** (Espressif logosu yok): WROOM-1 ile aynı ayak dizilimli klon modül, çip ESP32-S3R8 (R8, R8V değil → 3.3 V) | Gelen kartın fotoğrafı (09.12.2026) ✅ · ürün fotoğrafında Espressif WROOM-1 görünüyordu; asıl doğrulama açılış satırı 🔲 |
| Flash / PSRAM | 16 MB **Quad** SPI flash / 8 MB **Octal** SPI PSRAM, 3.3 V | [WROOM-1 datasheet, Tablo 1-1](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.html) ✅ · ilk açılış (09.12.2026): `flash 16 MB, PSRAM 7 MB` (yuvarlama hatası; kullanılabilir PSRAM ~7.99 MB, yazılım düzeltildi) ✅ · çip revizyonu v0.2 (esptool) |
| USB-seri çip | CH343 (Windows sürücüsü: WCH CH343SER) | Klon kartlarda yaygın; Aygıt Yöneticisi'nde 🔲 |
| Pin başlıkları | **Fabrikada lehimli geldi** (sarı plastik alt yüzde, uzun uçlar aşağı) | Gelen kart (09.12.2026) ✅ |
| Kart üstü RGB LED | GPIO**48**; gelen kartta "RGB" pedi fabrikada bağlı | İlk açılışta (09.12.2026) sarı → turuncu yanıp sönme görüldü ✅ |

## 2. Derleme ortamı (sabit sürümler)

| Alan | Değer | Nerede |
|---|---|---|
| Araç | PlatformIO Core **6.2.0** (`./n esp32-yukle` bu sürümü kurar) | `nimbus/esp32_yukle.py` |
| Ortam adı | `[env:nimbus]` | aynı |
| Platform | `espressif32@6.9.0` → Arduino-ESP32 çekirdeği **2.0.17** (ESP-IDF 4.4.x) | aynı |
| Board tanımı | `esp32-s3-devkitc-1` + `memory_type = qio_opi`, `flash_size = 16MB`, `partitions = default_16MB.csv` | aynı (N16R8 için: flash QIO, PSRAM OPI) |
| Bayraklar | `-DBOARD_HAS_PSRAM -DARDUINO_USB_CDC_ON_BOOT=0` (seri çıktı CH343 COM portundan) | aynı |
| Kütüphaneler | `links2004/WebSockets@2.6.1`, `adafruit/Adafruit NeoPixel@1.12.3` | aynı |
| I2S sürücüsü | Eski (legacy) `driver/i2s.h` API'si, çekirdek 2.0.17 ile gelir | `src/main.cpp` |
| Yükleme portu | CH343'lü USB-C (Windows'ta `COMx`) | `./n esp32-yukle --port COMx` |

Dizüstü (Python) tarafı:

| Alan | Değer |
|---|---|
| Python | 3.13.1 (Windows, `.venv`) |
| Paketler | `requirements.txt` içinde `==` ile sabit (google-genai 3.6.1, PyAudio 0.2.14, python-dotenv 1.2.4, PyYAML 6.0.4, opencv-python-headless 5.1.0.95) |
| Model | `gemini-3.8-live`, Vertex AI, proje `devfest-konya-2026`, bölge `eu` (`.env`) |

Sürüm yükseltmek ayrı bir iştir: tek paket değiştirilir, testler + `./n esp32-yukle --sadece-derle` + kısa bir konuşma
denenir, sonra bu tablo güncellenir.

## 3. Pinler

Kart üzerinde pinler "GPIO4" değil sadece **4** yazar.

| GPIO | Bağlanan | Sinyal | Neden bu pin uygun |
|---|---|---|---|
| 4 | INMP441 | SCK (bit saati) | Serbest GPIO, I2S her pine yönlendirilebilir |
| 5 | INMP441 | WS (kelime seçimi) | Serbest GPIO |
| 6 | INMP441 | SD (veri, ESP32'ye giriş) | Serbest GPIO |
| 15 | MAX98357A | BCLK | Serbest (32 kHz kristal pini; harici kristal kullanılmıyor) |
| 16 | MAX98357A | LRC | Serbest (aynı) |
| 7 | MAX98357A | DIN (ESP32'den çıkış) | Serbest GPIO |
| 17 | MG90S ağız | PWM 50 Hz (LEDC kanal 0) | Serbest GPIO |
| 18 | MG90S baş | PWM 50 Hz (LEDC kanal 1) | Serbest GPIO |
| 9 | TTP223B | Dokunma girişi (dahili pull-down) | Serbest GPIO |
| 8 | (Faz 3) LED halka | DIN, 330 Ω üzerinden | Serbest GPIO |
| 48 | Kart üstü RGB LED | WS2812 verisi | Kartın kendi bağlantısı (bkz. 1) |

**Gelen kartta (YD-ESP32-S3) kullandığımız pinlerin hepsi aynı kenarda**, şu sırayla: `3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V GND`. Dikkat: **8 ile 9 arasında 3 ve 46 var** (açılış pinleri, bunlara kablo takılmaz); dokunmatiği 9'a takarken bu ikisini atla.

INMP441 **L/R → GND** (sol kanal; ses gelmezse `NIMBUS_ESP32_MIK_SAG=1`). MAX98357A **SD ve GAIN boş** (9 dB,
L+R ortalaması; gelen kartın arkasında da `Vin 2.5–5.5V, Default 9dB Gain, (L+R)/2 out` yazıyor ✅ 22.12). Güç: amfi ve servolar 5 V rayı, mikrofon ve dokunma 3V3 rayı, GND'ler ortak.

### Kullanılmayacak pinler (test bunları yasaklar)

| GPIO | Neden | Kaynak |
|---|---|---|
| 0, 3, 45, 46 | Açılış (strapping) pinleri | [RIOT ESP32-S3 notları](https://doc.riot-os.org/group__cpu__esp32__esp32s3.html), ESP32-S3 datasheet |
| 19, 20 | Yerel USB D− / D+ | DevKitC-1 pin tablosu |
| 26–32 | Dahili flash/PSRAM SPI hattı | ESP32-S3 datasheet |
| 33–37 | Octal PSRAM (N16R8'de kullanımda) | [DevKitC-1 v1.1 notu](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html): 35–37 dışarıya kullanılamaz |
| 43, 44 | UART0 TX/RX (CH343 seri port) | DevKitC-1 pin tablosu |

## 4. Kart gelince ilk 5 dakika (BAGLANTI.md Adım 1'in içinde)

1. ✅ (09.12) Modül etiketi `ESP32-S3-N16R8` (klon modül, Espressif logosu yok). `N16R8` görüldü.
2. ✅ (09.12) Pin başlıkları lehimli geldi; ESP32 için elektronikçide pin lehimi gerekmiyor.
3. ✅ (09.12) Seri ekranda `Kart: ESP32-S3 rev 0, flash 16 MB, PSRAM 8 MB` (22.12, yuvarlama düzeltmesinden sonra). Wi-Fi bağlandı.

**Kurulum durumu (27.12.2026):** Adım 1 ✅ · Adım 2 (5V 5.3 V, 3V3 3.29 V) ✅ · Adım 5 iki servo ✅ · Adım 6 TTP223B (kısa/uzun dokunma) ✅. Adım 8 (dizüstüne bağlanma, telefon hotspot'u üzerinden; güvenlik duvarı düzeltildi) ✅. · Adım 4 amfi + tek hoparlör ✅ (27.12: açılış sesi ve Nimbus'un selamı net; ses %70'te sakin odada yeterli, kalabalıkta az gelebilir). · Adım 3 mikrofon ✅ (28.12: lehim tamam, ses gerçek; 120 Hz altı uğultu yazılımda süzülüyor, kazanç `MIK_KAYDIR 13`).
4. ✅ (09.12) Kart LED'i GPIO48'de yanıyor; "RGB" pedi lehimi gerekmiyor.
5. Bu tablodaki 🔲'leri ✅ yap ve commit'le.
