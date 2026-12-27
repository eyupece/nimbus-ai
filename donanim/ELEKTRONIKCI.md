# Elektronikçiye götürülecekler (lehim)

> Parçalar Bigbang3d'den geliyor (liste: [`ALISVERIS.md`](ALISVERIS.md)). Elektronikçide sadece lehim yapılacak.
> Bu sayfayı telefondan göster. Lehimden sonra kurulum: [`BAGLANTI.md`](BAGLANTI.md).

## Yanında götür

**Sadece INMP441 mikrofon poşeti** (modül + iki adet 3'lü pin). Yedek mikrofonu da götürmek iyi olur. Diğerleri evde bitti (27.12).

## Yapılacak lehimler

Pin başlıklarının **kısa ucu modüle** lehimlenir, **uzun ucu aşağı** bakar (breadboard'a takılacak).

| Parça | Ne yapılacak | Dikkat |
|---|---|---|
| **INMP441** | İki adet 3'lü pin. Uzun uçlar ve plastik **gümüş çipin olduğu yüzde**; lehim yazılı (mikrofon ikonlu) yüzde | Yazılı yüzün **ortasındaki delik ses deliği**: lehim, pasta, temizleme sıvısı girmesin. Pinler arasında **köprü olmasın** |
| **MAX98357A** | ~~Pin başlığı~~ **Gerek yok:** gelen kartta dik açılı (yana bakan) sarı 7'li şerit fabrikada lehimli (22.12, elle ittirince oynamıyor) | Yeşil hoparlör bloğu da oynamıyorsa ona da dokunma |
| **Hoparlör** (✅ evde yapıldı, 27.12) | Beyaz 4'lü soketten **bir kırmızı-siyah yapışık çifti** kes, iki telin ucunu 5 mm soy, kalayla | Yapışık kırmızı-siyah çift = bir hoparlör (kırmızı +, siyah −). Diğer çift soketiyle yedek kalsın |
| **Dokunmatik** | TTP223B pinli geldiyse bir şey yapma, onu kullan. Pinsiz TTP223'e 3'lü başlık | A/B pedlerine **lehim yapma** |

Toplam ~15–20 dakikalık iş.

## Çıkmadan kontrol et

- ☐ Lehimler parlak ve düzgün; yan yana pinler birbirine değmiyor (özellikle INMP441)
- ☐ Hoparlör telleri amfinin klemensine takılıp vidalanabiliyor
- ☐ Adaptörün fişi klemensli jaka sıkı oturuyor (gevşekse ölçü farklıdır: 5.5×2.1 ile 5.5×2.5 karışmış olabilir, dükkâna sor)

## Şimdilik kullanılmayanlar (yedek)

330 Ω dirençler ve 1N5819 diyot: LED halka gelince (Faz 3). Yedek servo, mikrofon, amfi, dokunmatik ve kondansatörler kutuda dursun.
