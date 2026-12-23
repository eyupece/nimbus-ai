# Nimbus kabuğu (Faz 3), prototip v1

> Durum (23.12.2026): **v1 mekanik taslak çizildi, daha basılmayacak.** Satın alınan parçaların ölçüleri henüz cetvelle
> doğrulanmadı (🔲). Önce [ölçüler](#senden-ölçüler-cetvel-yeter-mm), sonra küçük deneme baskısı, sonra tam baskı.
> Model: [`nimbus_v1.scad`](nimbus_v1.scad) (OpenSCAD, parametrik; ölçü değişince model kendini günceller).

![Prototip v1](onizleme-v1.png)

![Parçalar](onizleme-v1-parcalar.png)

## v1 parçaları (her biri tek renk)

| Parça | Renk | Kabaca (g, içi tam dolu) | Ne işe yarar |
|---|---|---|---|
| `bulut_on`, `bulut_arka` | beyaz | 64 + 66 | Bulutun iki yarımı, arkadan 4 M3 vidayla birleşir |
| `bulut_taban` | herhangi (görünmez) | 39 | Bulutun içindeki plaka: çene servosu ve baş mafsalının iki kulağı |
| `cene` | lacivert | 3 | Ağız; çene servosunun koluna vidalanır, yaklaşık 25° aşağı açılır |
| `goz` ×2, `yanak` ×2 | lacivert, pembe | 1 + 1 | Yüzdeki 1,2 mm yuvalara yapışır |
| `kaide` | beyaz | 111 | Baş servosu tavanından asılı; ızgara önde, jak ve USB arkada |
| `kaide_alt` | herhangi | 77 | Alt kapak: breadboard, hoparlör, ESP32 bunun üstünde |
| `serit` ×4 | mavi, kırmızı, sarı, yeşil | 8 | Kaidedeki oluğa yapışır, yüzeyle aynı hizada |

- **Dış ölçü:** kaide 267 × 111 × 50 mm, bulut 220 × 68 × 124 mm, toplam yükseklik ~18,5 cm.
- **Yazıcı:** kaide 22 × 22 cm tablaya sığmıyor (köşegen konunca ~222 mm). **25 × 25 cm ve üstü tabla** gerekir.
- **Hesapla doğrulandı** ([`carpisma.scad`](carpisma.scad)): çene kapalı ve 25° açıkken, bulut ±20° eğikken hiçbir parça
  iç içe girmiyor; breadboard, ESP32, hoparlör ve iki servo sığıyor. Bu sonuç aşağıdaki 🔲 ölçüler doğruysa geçerli.
- **Baş servosu yükü:** bulut ~200 g, ağırlık merkezi mafsalın 7 cm üstünde ve neredeyse tam ortasında →
  20° eğikte **~0,5 kg·cm**. MG90S ~1,8 kg·cm (🔲 datasheet), yaklaşık 3 kat pay.
- **Henüz çizilmedi:** amfi, dokunmatik ve mikrofon için tutucular (şimdilik çift taraflı bantla), kablo kanalı, vida boyları.

## Kararlar (22.12.2026)

| Konu | Karar |
|---|---|
| Boyut | İlk sürüm **masa üstü, ~22 cm**. DevFest için (bir yıl var) gerekirse büyük sürüm sonra |
| Ağız | **Açılıp kapanan çene** (alt dudak, çene servosu) |
| Baskı | Kendi yazıcı yok → tanıdığın yazıcısı (acele yok) ya da baskı hizmeti; STL gönderilecek |
| Taban | **B: yumuşak kaide**, elektronik kaidede (parçaları zorlamasın) |
| Renk | GDG/Google renkleri (#4285F4 mavi, #EA4335 kırmızı, #FBBC04 sarı, #34A853 yeşil). Bulut beyaz, kaide **beyaz + dört renkli şerit** (2. seçenek seçildi). Logo çizilmedi, sadece renkler |

## Senden ölçüler (cetvel yeter, mm)

| # | Parça | Ölçülecek | v1'de kullanılan |
|---|---|---|---|
| 1 | Servo (MG90S) | gövde uzunluğu, **kulaklar hariç** | 22,8 🔲 |
| 2 | Servo | gövde genişliği (dar kenar) | 12,2 🔲 |
| 3 | Servo | iki kulaktaki vida deliklerinin arası (ortadan ortaya) | 27,8 🔲 |
| 4 | Servo | gövdenin dibinden kulakların altına yükseklik | 16 🔲 |
| 5 | Servo | gövdenin dibinden üst yüzüne yükseklik (dişli çıkıntısı hariç) | 22,7 🔲 |
| 6 | Tek kollu servo kolu | ortadan en uçtaki küçük deliğe | 14 🔲 |
| 7 | Hoparlör (biri) | uzunluk × genişlik × yükseklik | 70 × 32 × 28 🔲 |
| 8 | ESP32 kartı | uzunluk × genişlik × (pinlerle) yükseklik | 69 × 28 × 13 🔲 |
| 9 | Breadboard | uzunluk × genişlik × yükseklik | 165 × 55 × 8,5 🔲 |
| 10 | Klemensli jak | yuvarlak ağzının dış çapı | 12 🔲 |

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

1. Ölçüler (yukarıdaki tablo) → modeldeki 🔲 değerler güncellenir, `carpisma.scad` tekrar çalıştırılır.
2. **Küçük deneme baskısı:** `parca="deneme"` (çene + servo yatağı + mafsal kulakları, ~20 g). Servo oturuyor mu, çene rahat
   dönüyor mu bakılır.
3. Düzeltme, sonra tam baskı.

STL üretmek: `openscad -D 'parca="deneme"' -o deneme.stl nimbus_v1.scad` (parça adları dosyanın başında).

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
