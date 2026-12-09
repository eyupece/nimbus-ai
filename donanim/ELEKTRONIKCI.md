# Elektronikçiye götürülecekler (lehim)

> Parçalar Bigbang3d'den geliyor (liste: [`ALISVERIS.md`](ALISVERIS.md)). Elektronikçide sadece lehim yapılacak.
> Bu sayfayı telefondan göster. Lehimden sonra kurulum: [`BAGLANTI.md`](BAGLANTI.md).

## Yanında götür

ESP32 kartı, 1 INMP441 mikrofon, 1 MAX98357A amfi, hoparlör kutusu, TTP223 ve TTP223B dokunmatik, pin header şeritleri,
multimetre. (Yedek mikrofon ve amfiyi de lehimletmek istersen olur; şart değil.)

## Yapılacak lehimler

Pin başlıklarının **kısa ucu modüle** lehimlenir, **uzun ucu aşağı** bakar (breadboard'a takılacak).

| Parça | Ne yapılacak | Dikkat |
|---|---|---|
| **INMP441** (1 adet) | 6'lı pin başlığı | Mikrofon deliğinin olduğu yüz **dışa/yukarı** baksın, pinler diğer yüze. Pedler küçük: pinler arasında **köprü olmasın** |
| **MAX98357A** (1 adet) | 7'li pin başlığı + 2'li hoparlör klemensi | Klemensin vida delikleri dışa baksın |
| **Hoparlör** | Kutunun 4'lü JST soketini kes; **bir hoparlörün** iki telini 5 mm soy, kalayla | Hangi iki tel aynı hoparlöre ait: multimetre Ω kademesinde ~6–8 Ω gösteren çift. Diğer hoparlörün telleri yedek kalır (uçları bantla) |
| **Dokunmatik** | TTP223B pinli geldiyse bir şey yapma, onu kullan. Pinsiz TTP223'e 3'lü başlık | A/B pedlerine **lehim yapma** |
| **ESP32 kartı (pinler)** | Pin şeritleri **gevşek** geldiyse 2 × 22'li şerit | Kısa uç karta, uzun uç aşağı. Düz olsun diye şeritler breadboard'a takılıp kart üstüne oturtularak lehimlenir, sonra çıkarılır (kart breadboard'da durmayacak; kablolar dişi uçla pinlere takılır). Lehimli geldiyse atla |
| **ESP32 kartı (köprü)** | **Sadece ilk yüklemede kart LED'i yanmadıysa:** ön yüzde LED'in yanında **"RGB"** yazan iki küçük pedi lehimle birleştir | LED yandıysa atla. Arkadaki **"USB-OTG"** yazan köprüye dokunma |

Toplam ~15–20 dakikalık iş.

## Çıkmadan kontrol et

- ☐ Lehimler parlak ve düzgün; yan yana pinler birbirine değmiyor (özellikle INMP441)
- ☐ Hoparlör telleri amfinin klemensine takılıp vidalanabiliyor
- ☐ (Gevşek geldiyse) ESP32 pin şeritleri lehimlendi, pinler düz ve eğri değil
- ☐ (Varsa) kartın "RGB" köprüsü kapandı
- ☐ Adaptörün fişi klemensli jaka sıkı oturuyor (gevşekse ölçü farklıdır: 5.5×2.1 ile 5.5×2.5 karışmış olabilir, dükkâna sor)

## Şimdilik kullanılmayanlar (yedek)

330 Ω dirençler ve 1N5819 diyot: LED halka gelince (Faz 3). Yedek servo, mikrofon, amfi, dokunmatik ve kondansatörler kutuda dursun.
