# Nimbus kabuğu (Faz 3), taslak v0

> Durum (22.12.2026): **konsept.** Ölçüler doğrulanmadı, baskıya gönderilmeyecek. Önce aşağıdaki ölçüler cetvelle
> alınır, sonra v1 çizilir. Model: [`nimbus_kabuk.scad`](nimbus_kabuk.scad) (OpenSCAD, parametrik).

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

## Kararlar (22.12.2026)

| Konu | Karar |
|---|---|
| Boyut | İlk sürüm **masa üstü, ~22 cm**. DevFest için (bir yıl var) gerekirse büyük sürüm sonra |
| Ağız | **Açılıp kapanan çene** (alt dudak, çene servosu) |
| Baskı | Kendi yazıcı yok → **baskı hizmeti** (STL gönderilecek) |
| Taban | **B: yumuşak kaide**, elektronik kaidede (parçaları zorlamasın) |
| Renk | GDG/Google renkleri (#4285F4 mavi, #EA4335 kırmızı, #FBBC04 sarı, #34A853 yeşil). Bulut beyaz. Kaide için üç seçenek aşağıda. Logo çizilmedi, sadece renkler |

## Yerleşim

- **Kaide** (alt kutu, ~224 × 124 × 62 mm): içinde mevcut 830'luk breadboard (arkada), hoparlör (önde ortada, ızgaradan
  ses çıkar), ESP32 (önde solda), amfi (önde sağda). Arkada adaptör jakı deliği, yanda USB-C erişimi. Üstte kapak.
- **Kule** (kapağın üstünde): baş servosu yatay milli durur; bulut öne-arkaya **eğilir** (uykuda hafif öne eğik).
  Karşı tarafta vida/pim mafsalı: bulutun ağırlığını servo tek başına taşımasın.
- **Bulut** (gövde, ~220 mm genişlik): içi boş, duvar 2 mm. Önde göz delikleri (arkasına yarı saydam parça; Faz 3'te
  LED halka ile gözler ışıkla canlanır), ağız açıklığı, ağzın üstünde mikrofon deliği (hoparlörden uzak: yankı az).
  İçeride çene servosu yatağı. **Dokunmatik (TTP223B)** bulutun tepesinin iç yüzüne yapışır; 2 mm plastiğin içinden de
  dokunmayı algılar 🔲 (denenecek).
- **Çene**: alt dudak; arkadaki iki pimden döner, çene servosunun kolu iter.

## Kaba hesap: baş servosu yetiyor mu?

Bulut kabuğu ~ 790 cm² yüzey × 0,2 cm duvar × 1,24 g/cm³ (PLA) ≈ **195 g** + çene servosu, mikrofon, dokunmatik ≈ **220 g**.
Ağırlık merkezi mafsalın ~7,5 cm üstünde, 20° eğilince yatay kaçıklık ~2,6 cm → **~0,6 kg·cm** gerekir.
MG90S ~1,8 kg·cm (4,8 V, datasheet 🔲) → yaklaşık 3 kat pay. Duvar 1,6 mm olursa bulut ~160 g'a iner.
Bulut dengeli asılmazsa (ön ağır) servo sürekli zorlanır: v1'de ağırlık merkezi mafsalın tam üstüne alınacak.

## Senden ölçüler (cetvel yeter, mm)

| Parça | Ölçülecek | Taslakta kullanılan |
|---|---|---|
| ESP32 kartı | uzunluk × genişlik × (pinlerle) yükseklik | 69 × 28 × 13 🔲 |
| Hoparlör kutusu (bir hoparlör) | uzunluk × genişlik × yükseklik; vida deliği var mı | 70 × 32 × 28 🔲 |
| MG90S servo | gövde (kulaklar hariç) ve kulaklarla uzunluk | 22,8 × 12,2 × 28,5; 32,5 🔲 |
| TTP223B | uzunluk × genişlik | 24 × 24 🔲 |
| Amfi | uzunluk × genişlik | 25 × 20 🔲 |
| Breadboard | uzunluk × genişlik × yükseklik | 165 × 55 × 8,5 🔲 |
| Klemensli jak | yuvarlak gövdenin çapı | 12 🔲 |

## Baskı hizmeti için notlar (v1'de)

- Malzeme PLA; bulut beyaz, kaide koyu renk. Katman 0,2 mm, doluluk %15, duvar 2–3 çevre.
- Bulut tek parça basılırsa çok destek ister: v1'de **ön ve arka iki yarım** olarak çizilecek (vidayla birleşir,
  içine erişim de kolaylaşır).
- Hizmete STL + bu tablo gönderilir; fiyat ve süre için iki üç yerden teklif alınır.

## Mini Nimbus (baskıya hazır görünüş denemesi)

[`mini_nimbus.stl`](mini_nimbus.stl): 100 × 31 × 57 mm, içi dolu, altı düz. Tek renk beyaz PLA; göz, yanak ve ağız
0,5–1 mm kabarık, sonradan boyanır (gözler ve ağız koyu lacivert, yanaklar pembe). Kabaca %15 doluluk ve 0,2 mm katmanla
~45–50 g, birkaç saatlik baskı. Bulutun yan kabarıklıkları için tablaya değen **destek** açılmalı.
Amaç: büyük baskıdan önce görünüşü elde görmek. Kaynak: [`mini_nimbus.scad`](mini_nimbus.scad).

![Mini](onizleme-mini.png)

## Sıradaki adımlar

1. Ölçüler (yukarıdaki tablo) → taslak güncellenir.
2. Bulutu iki yarıma bölmek, vida yerleri, kablo kanalı, çene mafsalı ve servo kolu bağlantısı (v1).
3. Önce **küçük bir deneme baskısı**: sadece çene + servo yatağı (ucuz, mekanizmayı dener).
4. Tam baskı.

Önizlemeyi yeniden üretmek: `openscad -D 'parca="hepsi"' -o onizleme-on.png --imgsize=1000,800 --camera=0,0,90,80,0,0,720 nimbus_kabuk.scad`
