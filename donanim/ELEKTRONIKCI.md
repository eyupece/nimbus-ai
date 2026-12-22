# Elektronikçiye götürülecekler (lehim)

> Parçalar Bigbang3d'den geliyor (liste: [`ALISVERIS.md`](ALISVERIS.md)). Elektronikçide sadece lehim yapılacak.
> Bu sayfayı telefondan göster. Lehimden sonra kurulum: [`BAGLANTI.md`](BAGLANTI.md).

## Yanında götür

1 INMP441 mikrofon, 1 MAX98357A amfi, hoparlör kutusu, TTP223 ve TTP223B dokunmatik, pin header şeritleri,
multimetre. (Yedek mikrofon ve amfiyi de lehimletmek istersen olur; şart değil.)

## Yapılacak lehimler

Pin başlıklarının **kısa ucu modüle** lehimlenir, **uzun ucu aşağı** bakar (breadboard'a takılacak).

| Parça | Ne yapılacak | Dikkat |
|---|---|---|
| **INMP441** (1 adet) | 6'lı pin başlığı | Mikrofon deliğinin olduğu yüz **dışa/yukarı** baksın, pinler diğer yüze. Pedler küçük: pinler arasında **köprü olmasın** |
| **MAX98357A** (1 adet) | **Sadece lehimsizse:** 7'li pin başlığı + 2'li yeşil hoparlör klemensi. Gelen kartta dik açılı (yana bakan) sarı şerit ve yeşil blok takılı görünüyor; elle ittirince oynamıyorsa zaten lehimlidir, dokunma | Klemensin vida delikleri dışa baksın |
| **Hoparlör** | Beyaz 4'lü soketten **bir kırmızı-siyah yapışık çifti** kes, iki telin ucunu 5 mm soy, kalayla | Yapışık kırmızı-siyah çift = bir hoparlör (kırmızı +, siyah −). Diğer çift soketiyle yedek kalsın |
| **Dokunmatik** | TTP223B pinli geldiyse bir şey yapma, onu kullan. Pinsiz TTP223'e 3'lü başlık | A/B pedlerine **lehim yapma** |

Toplam ~15–20 dakikalık iş.

## Çıkmadan kontrol et

- ☐ Lehimler parlak ve düzgün; yan yana pinler birbirine değmiyor (özellikle INMP441)
- ☐ Hoparlör telleri amfinin klemensine takılıp vidalanabiliyor
- ☐ Adaptörün fişi klemensli jaka sıkı oturuyor (gevşekse ölçü farklıdır: 5.5×2.1 ile 5.5×2.5 karışmış olabilir, dükkâna sor)

## Şimdilik kullanılmayanlar (yedek)

330 Ω dirençler ve 1N5819 diyot: LED halka gelince (Faz 3). Yedek servo, mikrofon, amfi, dokunmatik ve kondansatörler kutuda dursun.
