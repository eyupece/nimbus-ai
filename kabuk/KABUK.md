# Nimbus kabuğu (Faz 3), prototip v1

> Durum (23.12.2026): **v1 çizildi; sırada küçük deneme baskısı.** Parça ölçüleri satıcı ve ürün sayfalarından alındı
> ([tablo](#parça-ölçüleri-mm)). Tam baskı, deneme parçası servoya oturduktan sonra.
> Model: [`nimbus_v1.scad`](nimbus_v1.scad) (OpenSCAD, parametrik; ölçü değişince model kendini günceller).

![Prototip v1](onizleme-v1.png)

![Parçalar](onizleme-v1-parcalar.png)

## v1 parçaları (her biri tek renk)

| Parça | Renk | Kabaca (g, içi tam dolu) | Ne işe yarar |
|---|---|---|---|
| `bulut_on`, `bulut_arka` | beyaz | 64 + 66 | Bulutun iki yarımı, arkadan 4 M3 vidayla birleşir |
| `bulut_taban` | herhangi (görünmez) | 39 | Bulutun içindeki plaka: çene servosu ve baş mafsalının iki kulağı |
| `cene` | lacivert | 2 | Ağız; çene servosunun koluna vidalanır, yaklaşık 25° aşağı açılır |
| `goz` ×2, `yanak` ×2 | lacivert, pembe | 1 + 1 | Yüzdeki 1,2 mm yuvalara yapışır |
| `kaide` | beyaz | 125 | Baş servosu tavanından asılı; ızgara önde, jak ve USB arkada |
| `kaide_alt` | herhangi | 81 | Alt kapak: breadboard, hoparlör, ESP32 bunun üstünde |
| `serit` ×4 | mavi, kırmızı, sarı, yeşil | 9 | Kaidedeki oluğa yapışır, yüzeyle aynı hizada |

- **Dış ölçü:** kaide 268 × 118 × 50 mm, bulut 220 × 68 × 124 mm, toplam yükseklik ~18,5 cm.
- **Yazıcı:** kaide 45° çapraz konunca 225 mm yer tutar; 22 × 22 cm tablaya sığmaz, **25 × 25 cm tabla** rahat yeter.
- **Hesapla doğrulandı** ([`carpisma.scad`](carpisma.scad)): çene kapalı ve 25° açıkken, bulut ±20° eğikken hiçbir parça
  iç içe girmiyor; breadboard, ESP32, hoparlör, jak ve iki servo (kulak, dişli kulesi ve koluyla) sığıyor. Aşağıdaki ölçülere göre.
- **Baş servosu yükü:** bulut ~200 g, ağırlık merkezi mafsalın 7 cm üstünde ve neredeyse tam ortasında →
  20° eğikte **~0,5 kg·cm**. MG90S ~1,8 kg·cm (🔲 datasheet), yaklaşık 3 kat pay.
- **Dokunmatik:** bulutun tepesinde, içeriden, plastiğin arkasından hisseder (duvar 1,8 mm; plastiğe boşluksuz yapışmalı, düz yuva çizilecek).
- **Mikrofon:** plastiğin arkasından duyamaz; bulutun üst önündeki 3 mm deliğe, ses deliği denk gelecek şekilde içeriden yapışır.
- **Henüz çizilmedi:** amfi, dokunmatik ve mikrofon için tutucular (şimdilik çift taraflı bantla), kablo kanalı, vida boyları.

## Kararlar (22.12.2026)

| Konu | Karar |
|---|---|
| Boyut | İlk sürüm **masa üstü, ~22 cm**. DevFest için (bir yıl var) gerekirse büyük sürüm sonra |
| Ağız | **Açılıp kapanan çene** (alt dudak, çene servosu) |
| Baskı | Kendi yazıcı yok → tanıdığın yazıcısı (acele yok) ya da baskı hizmeti; STL gönderilecek |
| Taban | **B: yumuşak kaide**, elektronik kaidede (parçaları zorlamasın) |
| Renk | GDG/Google renkleri (#4285F4 mavi, #EA4335 kırmızı, #FBBC04 sarı, #34A853 yeşil). Bulut beyaz, kaide **beyaz + dört renkli şerit** (2. seçenek seçildi). Logo çizilmedi, sadece renkler |

## Parça ölçüleri (mm)

✅ kaynaklı · 🔲 deneme baskısında doğrulanacak

| Parça | Ölçü | Kaynak |
|---|---|---|
| MG90S gövde | 22,8 × 12,4 × 22,7; kulaklarla 32,5 ✅ | Satıcı "yaklaşık 23×12×29"; [Hobby Components çizimi](https://hobbycomponents.com/motors-and-servos/835-mg90s-metal-gear-servo) |
| MG90S kulak yüksekliği | 18,5 ✅ (SG90'da 16, karıştırma) | Aynı çizim; [3d-servo-model](https://github.com/christophevg/3d-servo-model/blob/master/model.scad) 18,3 |
| MG90S dişli kulesi | 6 ✅ | 3d-servo-model |
| MG90S kulak delikleri arası | 27,8 🔲 (kaynaklar 27,5–28) | [KapyCAD](https://kapycad.com/en/academy/standards/motor-mounts) (SG90) |
| Servo kolu dış yüzü (gövde üstünden) | 10,5 🔲 | Tahmin; `KOL_YUZ` |
| Hoparlör (teki) | 100 × 45 × 21 ✅ | [Satıcı](https://www.bigbang3d.com/urun/8-ohm-5w-cift-hoparlor-jst-soketli-hoparlor), [TinyTronics](https://www.tinytronics.nl/en/audio/speakers/speakers/waveshare-speaker-set-8%CF%89-5w) (99 × 44,5 × 21) |
| Breadboard | 165 × 55 ✅, yükseklik ~8,5–10 | [Satıcı](https://www.bigbang3d.com/urun/830-noktali-lehimsiz-breadboard-prototipleme-karti) |
| YD-ESP32-S3 | 63,5 × 28 ✅, pinlerle yükseklik ~13 🔲 | [espboards.dev](https://www.espboards.dev/esp32/yd-esp32-s3/) |
| Klemensli jak | 38,4 × 14,8 × 11,5 (aynı tip) ✅ | Satıcı ölçü vermiyor; aynı tip ürün ilanları |

Servo kolunun vida yeri delik değil **yarık**: kolun hangi deliği denk gelirse oradan vidalanır.

## Baskı notları

- Malzeme PLA, katman 0,2 mm, duvar 3 çevre, doluluk %15. Yarımlar açık yüzü tablaya gelecek şekilde yatırılır; iç
  taraf için destek gerekir.
- Çok renkli baskı gerekmez: her parça tek renk filamentle basılır.
- Baskıyı yapana STL'ler + parça tablosu gönderilir; ilk soru: **tabla en az 25 × 25 cm mi?**

## Mini Nimbus (baskıya hazır görünüş denemesi)

[`mini_nimbus.stl`](mini_nimbus.stl): 100 × 31 × 57 mm, içi dolu, altı düz. Tek renk beyaz PLA; göz, yanak ve ağız
0,5–1 mm kabarık, sonradan boyanır (gözler ve ağız koyu lacivert, yanaklar pembe). Kabaca %15 doluluk ve 0,2 mm katmanla
~45–50 g, birkaç saatlik baskı. Bulutun yan kabarıklıkları için tablaya değen **destek** açılmalı.
Amaç: büyük baskıdan önce görünüşü elde görmek. Kaynak: [`mini_nimbus.scad`](mini_nimbus.scad).

![Mini](onizleme-mini.png)

## Sıradaki adımlar

1. **Küçük deneme baskısı:** `parca="deneme"` (çene + servo yatağı + mafsal kulakları, ~20 g). Servo oturuyor mu, çene rahat
   dönüyor mu bakılır.
2. Gerekirse `KOL_YUZ` ve servo ölçüleri düzeltilir, `carpisma.scad` tekrar çalıştırılır.
3. Tam baskı.

STL üretmek: `openscad -D 'parca="deneme"' -o deneme.stl nimbus_v1.scad` (parça adları dosyanın başında).
Baskı için pürüzsüz yüzey: `-D '$fn=160' -D KUBBE_FN=720` ve OpenSCAD'in yeni sürümünde `--backend=manifold` (saniyeler sürer).

## Önceki taslaklar

**Görünüş v0b (22.12):** ilk taslak (topak küreler, ince boyun, delik gözler) beğenilmedi. Yeni görünüş tarayıcıdaki bulut
yüzün birebir aynısı (`web/index.html` SVG'si): aynı daireler, düz ve pürüzsüz ön yüz, oval gözler, pembe yanaklar,
ağız çenenin olduğu yerde. Model: [`nimbus_kabuk_v0b.scad`](nimbus_kabuk_v0b.scad) (sadece görünüş; iç mekanik v1'de).

| A: alçak taban, elektronik bulutun içinde | B: yumuşak kaide, elektronik kaidede |
|---|---|
| ![A](onizleme-v0b-A.png) | ![B](onizleme-v0b-B.png) |

(Önizlemedeki gri ton ışıklandırmadan; baskı beyaz.)

**Renk seçenekleri (B kaidesi):** dört renkli şerit, kaidedeki sığ bir oluğa yapıştırılan **dört ayrı ince parça** olarak
basılır; çok renkli baskı gerekmez, her parça tek renk.

![Renkler](onizleme-renkler.png)

<details><summary>İlk taslak v0 (beğenilmedi, mekanik yerleşim notları için duruyor)</summary>

![Önden](onizleme-on.png)

</details>
