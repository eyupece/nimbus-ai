# Elektronikçiye götürülecek liste (tek seferde)

> Nimbus bedeni için alınacaklar ve dükkânda yaptırılacak lehimler. Telefondan göster ya da çıktı al.
> Ayrıntılı açıklamalar: [`ALISVERIS.md`](ALISVERIS.md), kablolama: [`BAGLANTI.md`](BAGLANTI.md).

## 1. Alınacaklar

| ✔ | Parça | Adet | Dikkat |
|---|---|---|---|
| ☐ | **ESP32-S3 N16R8 DevKitC-1** geliştirme kartı | 1 | Modülün üstünde **N16R8** yazmalı (N8, N8R2 değil). **Pinleri lehimli** olsun. İki USB-C girişi olan model |
| ☐ | **INMP441** I2S MEMS mikrofon modülü | 2 | Biri yedek. Pinleri ayrı gelir → lehim (aşağıda) |
| ☐ | **MAX98357A** I2S 3W amfi modülü | 1 | Pinler ve hoparlör klemensi ayrı gelir → lehim |
| ☐ | Hoparlör **8 Ω** (sepette 8 Ω 5W çift, JST soketli) | 1 | Soket kesilip amfinin klemensine takılır; önce tek hoparlör |
| ☐ | **MG90S** servo motor (metal dişli, 180°) | 2 | SG90 (plastik) değil, MG90S |
| ☐ | **WS2812B 12'li NeoPixel halka** | 1 | "12 LED RGB halka". Kablosu yoksa → lehim |
| ☐ | **TTP223** dokunmatik sensör modülü | 1 | Pinleri ayrı gelirse → lehim |
| ☐ | **830 delikli breadboard** | 1 | |
| ☐ | Jumper kablo: **dişi-erkek** | 40'lı | ESP32 → breadboard için şart |
| ☐ | Jumper kablo: **erkek-erkek** | 40'lı | Breadboard içi ve servolar için |
| ☐ | **1000 µF** elektrolitik kondansatör (10 V ya da üstü) | 2 | 16 V / 25 V da olur |
| ☐ | **5 V adaptör** (en az 2 A), ucu **5.5 × 2.1 mm** DC jak | 1 | 5 V olmalı (9 V / 12 V **değil**) |
| ☐ | **DC jak dişi vidalı klemens** (5.5 × 2.1) | 1 | Adaptörün ucuna takılır, lehim gerekmez |
| ☐ | LED halka için: **330 Ω direnç** + **1N5819** (ya da 1N4007) diyot | 1+1 | Birkaç lira; halkanın veri sinyali için (BAGLANTI.md) |
| ☐ | **1×40 erkek pin header** (yedek) | 1 | ~10 TL. Bir modül pinsiz gelirse lehimde kullanılır |
| ☐ | **USB-C veri kablosu** | 1 | Evde yoksa. Sadece şarj eden kablolar yükleme yapmaz; "data" destekli olsun |

Tahmini toplam: **1.700–2.300 TL**

## 2. Dükkânda lehimletilecekler

Pin başlıklarının **kısa ucu modüle** lehimlenir, **uzun ucu aşağı** bakar (breadboard'a takılacak).

| Parça | Ne lehimlenecek | Not |
|---|---|---|
| **INMP441** (sadece 1 tanesi yeter, yedeği lehimsiz kalabilir) | 6'lı pin başlığı | Mikrofon deliğinin olduğu yüz **dışa/yukarı** baksın, pinler diğer yüze. Pedler küçük: pinler arasında **köprü olmasın** |
| **MAX98357A** | 7'li pin başlığı + 2'li hoparlör klemensi | Klemensin vida delikleri dışa baksın |
| **NeoPixel halka** | 3 kablo: **5V**, **GND**, **DI** (ya da IN) | **DO / OUT'a değil**, DI'ye. Kablo ucunda **erkek pin** olsun (erkek-erkek jumper'ın bir ucunu kesip lehimlemek pratik). Renk önerisi: 5V kırmızı, GND siyah, DI yeşil |
| **TTP223** | 3'lü pin başlığı | Pinler zaten takılıysa gerek yok |

Toplam ~15–20 dakikalık iş.

## 3. Çıkmadan kontrol et

- ☐ ESP32 modülünde **N16R8** yazıyor
- ☐ Adaptörün etiketinde **5V** ve en az **2A** yazıyor; ucu ile klemensli jak aynı ölçüde (5.5 × 2.1 mm), birbirine oturuyor
- ☐ Lehimler parlak ve düzgün; yan yana pinler birbirine değmiyor (özellikle INMP441)
- ☐ NeoPixel kablosu **DI**'ye lehimli
- ☐ Hoparlör kabloları amfinin klemensine takılabiliyor

## 4. Eve gelince

`.env` dosyasına Wi-Fi adını ve şifresini ekle, sonra kartı USB'den takıp `./n esp32-yukle` komutunu çalıştır.
Kablolama için [`BAGLANTI.md`](BAGLANTI.md)'yi adım adım izle.
