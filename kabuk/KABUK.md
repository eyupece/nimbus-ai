# Nimbus kabuğu (Faz 3), prototip v1

> Durum (23.12.2026): **v1 çizildi; sırada küçük deneme baskısı.** Parça ölçüleri satıcı ve ürün sayfalarından alındı
> ([tablo](#parça-ölçüleri-mm)). Tam baskı, deneme parçası servoya oturduktan sonra.
> Model: [`nimbus_v1.scad`](nimbus_v1.scad) (OpenSCAD, parametrik; ölçü değişince model kendini günceller).

![Prototip v1](onizleme-v1.png)

![Parçalar](onizleme-v1-parcalar.png)

## v1 parçaları (her biri tek renk)

| Parça | Renk | Baskı (g, destek dahil) | Ne işe yarar |
|---|---|---|---|
| `bulut_on`, `bulut_arka` | beyaz | 95 + 101 | Bulutun iki yarımı; dik basılır (yatığa göre yarı süre, yüz pürüzsüz). Arkadan 4 M3 × 20 |
| `bulut_taban` | farketmez | 39 | Çene servosu ve baş mafsalının iki kulağı |
| `cene` | lacivert | 3 | Ağız; çene servosunun koluna vidalanır, ~25° açılır |
| `goz` | lacivert | 11 | İki göz tek plakada, içeriden 3 M3 × 6. **Değiştirilebilir:** ileride aynı vidalara iki yuvarlak ekran |
| `yanak` ×2 | pembe | 1 | Çil delikleri; soldakinin arkasında mikrofon |
| `kaide` | beyaz | 192 | Baş servosu tavanından asılı; hoparlör delikleri önde |
| `kaide_alt` | farketmez | 77 | Alt kapak; parçaların yerleri dudaklı, 4 M3 × 12 |
| `serit` ×4 | mavi, kırmızı, sarı, yeşil | 10 | Öndeki oluğa yapışır |
| `tapa` ×4 | beyaz | 1 | Arkadaki vida deliklerini kapatır |
| `alt_kat` + `kat_kapak` + `kilit` ×2 | beyaz | 131 + 13 + 3 | **İsteğe bağlı ek parça:** elde dolaştırırken kaidenin altına takılan powerbank katı. **Aletsiz:** alttan iki kilit elle çeyrek tur. Arkası tırnaklı kapaklı, powerbank görünmez ([görüntü](onizleme-powerbank-kati.png)). İç ölçü en fazla 150 × 80 × 24; küçük powerbank cırt bantla (tabanda dört yarık) sabitlenir. Fişe yer: iki yanda pencere |

Ağırlıklar PrusaSlicer'dan (0,2 mm, 3 duvar, %15, organik destek). Tüm dosyalar kapalı ve hatasız dilimlendi (27.12).

- **Dış ölçü:** kaide 268 × 119 × 56 mm, bulut 220 × 68 × 124 mm, toplam ~19 cm. Kaide 45° çapraz, 25 × 25 cm tabla.
- **Çarpışma kontrolü** ([`carpisma.scad`](carpisma.scad)): çene 0/25°, bulut ±20°: 36 kontrolün hepsi temiz.
- **Baş servosu yükü:** ~0,5 kg·cm (MG90S ~1,8 🔲), yaklaşık 3 kat pay.

## Yerleşim (27.12.2026)

| Ne | Nerede | Neden |
|---|---|---|
| Dokunma | Bulutun tepesi, içeride gizli | Başını okşayınca uyanır. Küçük kırmızı TTP223 ortadaki çukura (pinler içeri bakacak lehimle) ya da kare TTP223B (pinleri aşağı bükülür) |
| Mikrofon | (Karşıdan bakınca) sol yanağın arkası | Delik görünmez, çil gibi durur; öne bakar. Yazılı yüz öne |
| Hoparlör | Kaidenin önü, yatık | Delikler tam üstünde |
| Breadboard | Kaidenin arkası | Lehim yok. **Kondansatör yana yatırılmalı** (dik sığmaz) |
| ESP32 | Sağda, pinler yukarı, USB arkaya | Yazılım yüklemek için kaide açılmaz |
| Amfi | Sağ önde, ESP32 ile hoparlör arası | Köpük bantla |
| Güç girişi | Sol arkada | Adaptör ya da powerbank (USB → 5,5 × 2,1 fiş kablosu) aynı yere |
| Kablolar | Bulut tabanındaki oval delik → kaidedeki yarık | Eğilme payı bırakılır; mikrofon ve dokunma kabloları ~40 cm (dişi-dişi + erkek uzatma), kabuğa koymadan masada denenir |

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

- Malzeme PLA, katman 0,2 mm, duvar 3 çevre, doluluk %15, organik destek (40°). Bulut yarımları **dik**, 5 mm brim.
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
