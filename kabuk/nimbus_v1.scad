// Nimbus v1: masa üstü prototip (~22 cm bulut, B kaidesi). Görünüş: nimbus_kabuk_v0b.scad.
// DURUM: mekanik taslak. "🔲" işaretli ölçüler datasheet/tahmin; baskıdan önce cetvelle doğrulanacak (KABUK.md).
//
// Parçalar (her biri tek renk, ayrı basılır):
//   bulut_on, bulut_arka   : beyaz kabuk yarımları (y=0'dan ikiye bölünmüş), 4 vidayla birleşir
//   bulut_taban            : bulutun içindeki düz plaka; çene servosu ve baş mafsalı bunda
//   cene                   : ağzı dolduran parça, çene servosunun koluna vidalanır (lacivert: beyaz olursa ağız kapalıyken seçilmiyor)
//   goz                    : iki göz tek plakada (lacivert), içeriden 3 vidayla; ileride ekranlı plakayla değişebilir
//   yanak (x2)             : yüzdeki yuvaya yapışır (pembe); çil delikleri mikrofonun ses yolu
//   kaide                  : yumuşak kaide kabuğu (beyaz), baş servosu tavanından asılı
//   kaide_alt              : kaidenin alt kapağı: breadboard, ESP32, amfi bunun üstünde
//   serit (x4)             : kaidedeki oluğa yapışan dört renk (mavi, kırmızı, sarı, yeşil)
//   tapa (x4)              : arkadaki vida deliklerini kapatır (beyaz)
//   alt_kat, kat_kapak, kilit x2 : isteğe bağlı powerbank katı ve arka kapağı (beyaz)
//
// Önizleme:  openscad -D 'parca="montaj"' nimbus_v1.scad
// STL:       openscad -D 'parca="bulut_on"' -o bulut_on.stl nimbus_v1.scad

include <nimbus_kabuk_v0b.scad>
secenek = "yok";
parca = "montaj";        // montaj | kesit | bulut_on | bulut_arka | bulut_taban | cene | goz | yanak | kaide | kaide_alt | serit | tapa | alt_kat | kat_kapak | kilit | deneme
$fn = 48;

// ---------- Genel ----------
DUVAR = 1.8;             // kabuk duvarı (hafif: ~1,6-2 mm)
BOSLUK = 0.4;            // geçme parçalar arası boşluk
Z_KES = 8;               // bulutun altı bu yükseklikten düz kesilir (bulut koordinatı)
TABAN_K = 3;             // bulut tabanı kalınlığı
VIDA_KILAVUZ = 2.5;      // M3 vida için kılavuz delik (plastiğe kendi yolunu açar)
VIDA_GECIS = 3.4;        // M3 geçiş deliği

// ---------- Satın alınan parçalar (✅ kaynaklı, 🔲 = deneme baskısında doğrulanacak; kaynaklar KABUK.md'de) ----------
SRV = [22.8, 12.4, 22.7];   // MG90S gövde: uzun kenar, kısa kenar, yükseklik (kule hariç) ✅
SRV_KULAK_ARALIK = 27.8;    // kulak vida delikleri arası (kaynaklar 27,5-28) 🔲
SRV_KULAK_YUKSEK = 18.5;    // gövdenin dibinden kulakların alt yüzüne ✅ (SG90'da 16, MG90S'te 18,3-18,5)
SRV_KULAK_BOY = 32.5;       // kulaklarla uzunluk ✅
SRV_KULE = 6;               // gövdenin üstündeki dişli kulesi ✅
SRV_MIL_KAY = 5.9;          // mil ekseninin gövdenin kısa ucuna uzaklığı 🔲
KOL_YUZ = 10.5;             // kol takılıyken gövdenin üstünden kolun DIŞ yüzüne 🔲
BB = [165, 55, 10];         // 830'luk breadboard ✅ (yükseklik paylı)
ESP = [66, 28, 13];         // YD-ESP32-S3: 63,5 x 28 ✅, antenle ~66 (fotoğraftan); pinler YUKARI bakar, bileşenli yüz altta
HOP = [100, 45, 21];        // tek hoparlör ✅
JAK = [14.8, 38.4];         // klemensli jak: en geniş yeri, boyu ✅
MIK = 14;                   // INMP441 yuvarlak modül çapı ✅ (kalınlık 2,2)
DOK_B = 24;                 // TTP223B kare modül 24 x 24 ✅ (pinleri aşağı bükülür)
DOK_K = [15, 11];           // küçük kırmızı TTP223 ✅ (tercih edilen: pinleri içeri bakacak şekilde lehimlenir)
PB = [150, 80, 24];         // powerbank bölmesinin iç ölçüsü (en büyük). Eyüp'ünki 140 x 70 ✅, kalınlık 🔲; cırt bant boşluğu alır
JAK_CAP = 12;               // jakın yuvarlak ucu (yaklaşık 10-11) bu delikten geçer, gövdesi geçmez

// Servo (kontrol ve önizleme): başlangıç noktası gövde üstünde mil ekseni; mil -x'e, gövde +z'ye uzanır.
// kol = servo kolunun yönü (derece, 0: +z)
module servo(kol=0) {
  translate([0, -SRV[1]/2, -SRV_MIL_KAY]) cube([SRV[2], SRV[1], SRV[0]]);
  translate([SRV[2] - SRV_KULAK_YUKSEK - 2.5, -SRV[1]/2, SRV[0]/2 - SRV_MIL_KAY - SRV_KULAK_BOY/2]) cube([2.5, SRV[1], SRV_KULAK_BOY]);
  translate([-SRV_KULE, 0, 0]) rotate([0, 90, 0]) cylinder(d=11.8, h=SRV_KULE + 0.1);
  translate([-SRV_KULE, 0, 6.5]) rotate([0, 90, 0]) cylinder(d=6, h=SRV_KULE + 0.1);
  translate([-KOL_YUZ, 0, 0]) rotate([0, 90, 0]) cylinder(d=7, h=KOL_YUZ - SRV_KULE);
  rotate([kol, 0, 0]) translate([-KOL_YUZ, -2.5, 0]) cube([1.6, 5, 17]);
}

// ---------- Ağız ve çene ----------
AGIZ_X = 0; AGIZ_Z = pz(372); AGIZ_R = [19, 7.5];   // ağız elipsi (yarıçaplar, mm): web yüzündekinden biraz büyük
CENE_MIL = [-12, 40];       // çene servosu mili: [y, z] (ağzın arkası-üstü); mil ekseni X yönünde
CENE_X = 5;                 // çene kolunun servo koluna değen yüzü (x)
CENE_SERVO_X = CENE_X + KOL_YUZ;   // servo gövdesinin üst yüzü; gövde +x'e uzanır

// ---------- Baş mafsalı ----------
// Bulut, tabanının altındaki iki kulakla kaideye bağlanır: biri baş servosunun koluna, diğeri M3 pime.
// Mafsal ekseni X yönünde: bulut öne-arkaya eğilir (uykuda hafif öne).
MAFSAL_Z = -17;             // eksen yüksekliği (bulut koordinatı)
KULAK_SERVO_X = 12;         // servo tarafı kulak (x)
KULAK_PIM_X = -30;          // pim tarafı kulak (x)
BAS_SERVO_X = KULAK_SERVO_X + 1.5 + KOL_YUZ;   // baş servosu gövdesinin üst yüzü

// ---------- Kaide ----------
KB_YUKSEK = 56;             // kaide yüksekliği (breadboard'un arka rayındaki kablo başlıkları tavana değmesin)
SERIT_Z = 6;                // dört renk şeridin alt kenarı
KB_DERIN_OLCEK = 1.06;      // breadboard (55) + hoparlör (45) arka arkaya sığsın
ALT_K = 3;                  // alt kapak kalınlığı
ESP_X = 100.5; ESP_ALT = 4; // ESP32 sağda (USB arkaya), altında yükseltici (USB fişine yer)
JAK_X = -101; JAK_Z = 10.5; // güç girişi sol arkada, breadboard'un yanında
BULUT_Z0 = KB_YUKSEK + 2;   // montajda bulut koordinatının kaide koordinatındaki yeri (alt boşluk ~10 mm)

// Vida noktaları [x, z]: alttaki ikisi bulut tabanını iki yarımın arasında sıkıştırır
VIDALAR = [[-68, 30], [54, 32], [-28, 100], [36, 96]];

// ===================== Bulut =====================
module bulut_kabuk() {
  difference() {
    union() {
      difference() { govde(); govde(DUVAR); }
      yanak_destegi();
      dokunma_yuvasi();
      merkezleme();
      alt_cember();
    }
    translate([-300, -300, -10]) cube([600, 600, Z_KES + 10]);   // düz alt
    merkezleme_delik();
    dokunma_oyugu();
  }
}
// alt kenarda 2,4 mm yüksekliğinde dolu çember: yatık duvar bıçak gibi incelmesin. Uçlardaki kabarcıkların altı tamamen kapalı.
TABAN_X = [-84, 61];        // tabandaki açıklığın (ve bulut_taban plakasının) x sınırları
module alt_kesit() projection(cut=true) translate([0, 0, -(Z_KES + 0.01)]) govde();
module alt_cember() intersection() {
  govde();
  translate([0, 0, Z_KES - 1]) linear_extrude(height=3.4) difference() { offset(delta=20) alt_kesit(); intersection() { offset(delta=-2.4) alt_kesit(); translate([TABAN_X[0], -100]) square([TABAN_X[1] - TABAN_X[0], 200]); } }
}
// yanak yuvalarının arkasında duvarı koru (yuva 1,2 mm oyar)
module yanak_destegi() intersection() {
  difference() { govde(DUVAR - 0.3); govde(DUVAR + 1.1); }
  yanak_prizma(2);
}
// Dokunma: tepede, içeride düz oturma yüzü. Büyük kare modül dış yüze, küçük kırmızı modül ortadaki çukura oturur.
DOK_X = px(360); DOK_TEPE = pz(215) + 150*S;
DOK_Z1 = DOK_TEPE - 4.8; DOK_Z2 = DOK_TEPE - 2.2;   // büyük / küçük modülün oturduğu yükseklik
module dokunma_yuvasi() intersection() {
  govde(0.5);
  translate([DOK_X - 15, -14.5, DOK_Z1 - 2]) cube([30, 29, 20]);
}
module dokunma_oyugu() {
  translate([DOK_X - DOK_B/2 - 0.5, -DOK_B/2 - 0.5, DOK_Z1 - 10]) cube([DOK_B + 1, DOK_B + 1, 10]);
  translate([DOK_X - DOK_K[0]/2 - 0.5, -DOK_K[1]/2 - 0.5, DOK_Z2 - 10]) cube([DOK_K[0] + 1, DOK_K[1] + 1, 10]);
  translate([DOK_X - 20, -8, DOK_Z1 - 10]) cube([10, 16, 10]);   // pin tarafı açık
}
// İki yarımı hizalayan pim yerleri: 1,75 mm filament parçası takılır
PIMLER = [[-101.5, 30, -1, 0], [101.5, 42, 1, 0], [66.5, 95.5, 0.6, 0.8], [-74.1, 76.5, -0.6, 0.8]];
module merkezleme() for (p = PIMLER) intersection() {
  govde(0.4);
  translate([0, 7, 0]) rotate([90, 0, 0]) hull() { translate([p[0], p[1]]) cylinder(d=6, h=14); translate([p[0] + p[2]*7, p[1] + p[3]*7]) cylinder(d=6, h=14); }
}
module merkezleme_delik() for (p = PIMLER) translate([p[0], 6, p[1]]) rotate([90, 0, 0]) cylinder(d=2, h=12, $fn=24);

module agiz_prizma(buyut=0) {
  translate([AGIZ_X, 0, AGIZ_Z]) rotate([90, 0, 0])
    linear_extrude(height=120) scale([AGIZ_R[0] + buyut, AGIZ_R[1] + buyut]) circle(r=1);
}

// yüzeyde kabuk kalınlığında bir parça (göz/yanak/çene için)
module yuzey_parca(d=DUVAR) { intersection() { difference() { govde(); govde(d); } children(); } }

module goz_prizma(buyut=0)   for (x = [300, 460]) translate([px(x), 0, pz(290)]) rotate([90, 0, 0])
  linear_extrude(height=120) scale([30*S + buyut, 38*S + buyut]) circle(r=1);
module yanak_prizma(buyut=0) for (x = [255, 505]) translate([px(x), 0, pz(350)]) rotate([90, 0, 0])
  linear_extrude(height=120) scale([30*S + buyut, 16*S + buyut]) circle(r=1);

// Mikrofon: soldaki yanağın arkasında; ses yanaktaki üç küçük "çil" deliğinden girer (diğer yanaktakiler süs)
MIK_X = px(255); MIK_Z = pz(350); MIK_YUZ = -26.4;   // modülün yazılı yüzü (y)
CIL = [90, 210, 330];
module mik_yuvasi() intersection() {
  govde(1.3);
  translate([MIK_X, 0, MIK_Z]) rotate([90, 0, 0]) difference() {
    union() {
      translate([0, 0, -MIK_YUZ]) cylinder(d=6.4, h=60);          // ses kanalı: modülün ortasına dayanır
      translate([0, 0, -MIK_YUZ - 3.2]) difference() { cylinder(d=MIK + 4, h=60); translate([0, 0, -1]) cylinder(d=MIK + 0.8, h=100); }   // halka
    }
    for (a = [45, 225]) rotate([0, 0, a]) translate([0, -2.5, 0]) cube([20, 5, 100]);   // yapıştırıcı / tırnak payı
  }
}
module mik_kanali() intersection() { govde(DUVAR + 0.1); translate([MIK_X, 0, MIK_Z]) rotate([90, 0, 0]) cylinder(d=4.4, h=100); }
module ciller(xs) for (x0 = xs, a = CIL) translate([x0, 0, MIK_Z]) rotate([90, 0, 0]) rotate([0, 0, a]) translate([1.45, 0, 20]) cylinder(d=1.3, h=60, $fn=24);

// Göz modülü: iki göz + arka plaka tek parça (lacivert), içeriden 3 vidayla takılır.
// İleride aynı üç vidaya iki yuvarlak ekranlı plaka takılabilir; kabuk değişmez.
GOZ_VIDA = [[0, 69], [-47, 57], [47, 57]];
GOZ_ARKA = -23.5; GOZ_DIREK = -25.5;       // plakanın arka yüzü, direklerin ucu (y)
module goz_direkleri() intersection() { govde(0.4); for (p = GOZ_VIDA) translate([p[0], GOZ_DIREK, p[1]]) rotate([90, 0, 0]) cylinder(d=8, h=30); }
module goz_direk_delik() intersection() {   // ön yüze çıkmasın: en az 1,2 mm kalır
  govde(1.2);
  for (p = GOZ_VIDA) translate([p[0], GOZ_DIREK + 1, p[1]]) rotate([90, 0, 0]) cylinder(d=VIDA_KILAVUZ, h=1 + 5.5);
}
module goz() difference() {
  union() {
    intersection() { govde(); goz_prizma(-BOSLUK/2); translate([-100, -100, 0]) cube([200, 100 + GOZ_ARKA, 200]); }
    intersection() {
      govde(DUVAR + 0.25);
      translate([0, GOZ_ARKA, 0]) rotate([90, 0, 0]) linear_extrude(height=30) offset(r=-3) offset(r=5) union() {
        for (x = [300, 460]) translate([px(x), pz(290)]) scale([30*S, 38*S]) circle(r=1);
        polygon([[-47, 57], [0, 69], [47, 57], [0, 47]]);
        for (p = GOZ_VIDA) translate(p) circle(d=10);
      }
    }
  }
  for (p = GOZ_VIDA) translate([p[0], 0, p[1]]) rotate([90, 0, 0]) { cylinder(d=VIDA_GECIS, h=100); translate([0, 0, -GOZ_DIREK - 0.2]) cylinder(d=8.8, h=60); }
}

VIDA_BAS_Y = 12;   // arka yarımda vida başının oturduğu yer: M3 x 20 mm vida
module vida_kulesi(on) for (v = [0:len(VIDALAR)-1]) {
  p = VIDALAR[v]; ic = v < 2 ? 2 + BOSLUK/2 : 0;   // alttakilerde arada bulut tabanının kulağı (4 mm) var
  intersection() { govde(0.4); translate([p[0], on ? -ic : ic, p[1]]) rotate([on ? 90 : -90, 0, 0]) cylinder(d=on ? 8 : 10.4, h=60); }
}
module vida_delik(on) for (p = VIDALAR) translate([p[0], 0, p[1]])
  if (on) rotate([90, 0, 0]) translate([0, 0, -1]) cylinder(d=VIDA_KILAVUZ, h=13);
  else rotate([-90, 0, 0]) { translate([0, 0, -1]) cylinder(d=VIDA_GECIS, h=100); translate([0, 0, VIDA_BAS_Y]) cylinder(d=6.6, h=100); }

module bulut_yarim(on) difference() {
  union() {
    intersection() { bulut_kabuk(); translate([-300, on ? -300 : 0, -10]) cube([600, 300, 400]); }
    vida_kulesi(on);
    if (on) { mik_yuvasi(); goz_direkleri(); }
  }
  vida_delik(on);
  if (on) { agiz_prizma(0.6); goz_prizma(BOSLUK/2); yanak_yuvasi(); mik_kanali(); ciller([MIK_X]); goz_direk_delik(); }
}
module yanak_yuvasi() yuzey_parca(1.2) yanak_prizma(BOSLUK/2);

// Arkadaki vida deliklerini kapatan tapalar (yüzeyle aynı eğimde)
module tapa() for (p = VIDALAR) intersection() {
  difference() { govde(); govde(4); }
  translate([p[0], 0, p[1]]) rotate([-90, 0, 0]) cylinder(d=6.3, h=100);
}

// Bulutun içindeki düz plaka: kesitin biraz içi
module taban_kesit() offset(r=6) offset(delta=-6 - BOSLUK) intersection() {
  offset(delta=-2.4) alt_kesit();
  translate([TABAN_X[0], -100]) square([TABAN_X[1] - TABAN_X[0], 200]);   // plakanın alt ve üst yüzünde kabuğun iç boşluğu
  projection(cut=true) translate([0, 0, -(Z_KES + 0.01)]) govde(DUVAR);
  projection(cut=true) translate([0, 0, -(Z_KES + TABAN_K)]) govde(DUVAR);
}

module bulut_taban() {
  difference() {
    union() {
      translate([0, 0, Z_KES]) linear_extrude(height=TABAN_K) taban_kesit();
      // vida kulakları: iki yarımın arasında sıkışır (alttaki iki vida)
      for (v = [0:1]) let(p = VIDALAR[v]) translate([p[0] - 6, -2, Z_KES]) cube([12, 4, p[1] - Z_KES + 6]);
      cene_servo_yatagi();
      // baş mafsalı kulakları (aşağı)
      for (x = [KULAK_SERVO_X, KULAK_PIM_X]) translate([x - 1.5, -9, MAFSAL_Z - 8]) cube([3, 18, Z_KES - MAFSAL_Z + 8 + 0.01]);
      translate([KULAK_SERVO_X, 0, MAFSAL_Z]) rotate([0, 90, 0]) cylinder(d=20, h=3, center=true);   // kol oturma yüzü
    }
    for (v = [0:1]) let(p = VIDALAR[v]) translate([p[0], 0, p[1]]) rotate([90, 0, 0]) cylinder(d=VIDA_GECIS, h=20, center=true);
    translate([KULAK_PIM_X, 0, MAFSAL_Z]) rotate([0, 90, 0]) cylinder(d=VIDA_GECIS, h=10, center=true);
    translate([KULAK_SERVO_X, 0, MAFSAL_Z]) rotate([0, 90, 0]) { cylinder(d=7, h=10, center=true);   // mil başı
      hull() for (r = [8, 16]) translate([-r, 0, 0]) cylinder(d=2, h=10, center=true); }   // servo kolu yukarı bakar: hangi delik denk gelirse
    translate([-21, -60, Z_KES - 1]) cube([42, 41.5, 9]);   // çene açılınca aşağı iner
    hull() for (x = [-18, -5]) translate([x, 10, Z_KES - 1]) cylinder(d=14, h=10);   // kablo geçişi (çene servosu, mikrofon, dokunmatik)
    for (x = [-46, -40]) translate([x, 6, Z_KES - 1]) cube([1.8, 5, 10]);             // kablo bağı (kelepçe) yeri
  }
}

// Çene servosu: yan yatık, mili -x'e bakar; plakadaki pencereden geçer, kulakları plakaya vidalanır
module cene_servo_yatagi() {
  px0 = CENE_SERVO_X + (SRV[2] - SRV_KULAK_YUKSEK);   // kulak yüzü
  difference() {
    translate([px0, CENE_MIL[0] - 8, Z_KES]) cube([3, 20, CENE_MIL[1] + SRV[0] - Z_KES]);
    translate([px0 - 1, CENE_MIL[0] - SRV[1]/2 - BOSLUK/2, CENE_MIL[1] - SRV_MIL_KAY - BOSLUK/2]) cube([5, SRV[1] + BOSLUK, SRV[0] + BOSLUK]);
    for (dz = [-1, 1]) translate([px0 - 1, CENE_MIL[0], CENE_MIL[1] - SRV_MIL_KAY + SRV[0]/2 + dz*SRV_KULAK_ARALIK/2]) rotate([0, 90, 0]) cylinder(d=2, h=5);
  }
}
module cene_servo_yeri() translate([CENE_SERVO_X, CENE_MIL[0], CENE_MIL[1]]) servo(CENE_ACI);

// Çene: ağzı dolduran yüzey parçası + servo koluna giden kol
CENE_UC = [-31, AGIZ_Z];     // çene kolunun ağız parçasına birleştiği yer [y, z]
CENE_ACI = 90 + atan2(CENE_UC[1] - CENE_MIL[1], CENE_UC[0] - CENE_MIL[0]) - 180;   // kolun yönü (0: +z)
module cene() {
  yuzey_parca() agiz_prizma(-BOSLUK);
  difference() {
    intersection() {
      govde(0.4);
      translate([CENE_X - 3, 0, 0]) union() {
        hull() for (p = [CENE_MIL, CENE_UC]) translate([0, p[0], p[1]]) rotate([0, 90, 0]) cylinder(d=9, h=3);
        translate([0, CENE_MIL[0], CENE_MIL[1]]) rotate([0, 90, 0]) cylinder(d=14, h=3);
      }
    }
    translate([CENE_X - 4, CENE_MIL[0], CENE_MIL[1]]) {
      rotate([0, 90, 0]) cylinder(d=6, h=5);                                   // mil vidası başı
      rotate([CENE_ACI, 0, 0]) hull() for (r = [7, 14]) translate([0, 0, r]) rotate([0, 90, 0]) cylinder(d=1.8, h=5);   // kol vidası yarığı
    }
  }
}

module yanak() difference() { yuzey_parca(1.2) yanak_prizma(-BOSLUK/2); ciller([px(255), px(505)]); }

// ===================== Kaide =====================
KB_R = 56; KB_X = 78;
module kaide_dis(t=0) hull() for (x = [-KB_X, KB_X]) translate([x, 0, 0])
  scale([1, KB_DERIN_OLCEK, KB_YUKSEK / KB_R]) intersection() { sphere(r=KB_R - t); translate([-100, -100, 0]) cube(200); }

module kaide() {
  difference() {
    union() {
      difference() { kaide_dis(); translate([0, 0, -0.01]) kaide_dis(DUVAR + 0.2); }
      intersection() {
        kaide_dis(0.5);
        union() {
          // baş servosu yatağı (tavandan asılı): servonun uzun kenarı Y yönünde, mil ekseni X
          translate([BAS_SERVO_X + SRV[2] - SRV_KULAK_YUKSEK, -SRV_MIL_KAY - 6, BULUT_Z0 + MAFSAL_Z - SRV[1]/2 - 2.8]) cube([3, SRV[0] + 12, 40]);
          // şerit oluğunun arkasındaki destek duvarı (oluk ince kabuğu delmesin); sadece önde
          translate([0, 0, ALT_K + 0.2]) linear_extrude(height=SERIT_Z + 9.4) difference() { kaide_kesit2(SERIT_Z + 9.4, 10); kaide_kesit2(SERIT_Z + 9.4, -3.2); translate([-200, 4]) square([400, 200]); }
          // alt kapak vida kuleleri ve pim direği
          for (x = [-122, 122], y = [-12, 12]) translate([x, y, ALT_K + 0.2]) cylinder(d=8, h=60);
          translate([KULAK_PIM_X - 7, -6, BULUT_Z0 + MAFSAL_Z - 6]) cube([4, 12, 40]);
        }
      }
    }
    // mafsal kulakları için yarık (eğilme payıyla)
    translate([KULAK_PIM_X - 4, -16, KB_YUKSEK - 20]) cube([KULAK_SERVO_X - KULAK_PIM_X + 12, 32, 40]);
    // baş servosu penceresi, vida delikleri ve pim deliği
    translate([BAS_SERVO_X, -SRV_MIL_KAY - BOSLUK/2, BULUT_Z0 + MAFSAL_Z - SRV[1]/2 - BOSLUK/2])
      cube([10, SRV[0] + BOSLUK, SRV[1] + BOSLUK]);
    for (dy = [-1, 1]) translate([BAS_SERVO_X, SRV[0]/2 - SRV_MIL_KAY + dy*SRV_KULAK_ARALIK/2, BULUT_Z0 + MAFSAL_Z])
      rotate([0, 90, 0]) cylinder(d=2, h=10);
    translate([KULAK_PIM_X - 8, 0, BULUT_Z0 + MAFSAL_Z]) rotate([0, 90, 0]) cylinder(d=VIDA_GECIS, h=10);
    // hoparlör yatık durur, yukarı-öne üfler: delikler kaidenin ön yamacında, hoparlörün tam üstünde
    for (i = [-6:6], a = [38, 47, 56]) translate([i*7, -KB_R*KB_DERIN_OLCEK*cos(a), KB_YUKSEK*sin(a)]) rotate([90 - a, 0, 0]) cylinder(d=4, h=16, center=true);
    // arka: güç girişi, iki USB-C, hava yarıkları
    translate([JAK_X, 60, JAK_Z]) rotate([90, 0, 0]) cylinder(d=JAK_CAP, h=40, center=true);
    translate([JAK_X, 46, JAK_Z]) rotate([90, 0, 0]) cylinder(d=JAK[0] + 0.8, h=40);   // jak gövdesinin yuvası
    translate([ESP_X, 60, ALT_K + ESP_ALT + 1.6]) rotate([90, 0, 0]) linear_extrude(height=60, center=true) offset(r=2) square([22, 7], center=true);
    for (i = [-4:4]) hull() for (z = [25, 35]) translate([i*9, 60, z]) rotate([90, 0, 0]) cylinder(d=2.6, h=60, center=true, $fn=24);
    for (x = [-122, 122], y = [-12, 12]) translate([x, y, 0]) cylinder(d=VIDA_KILAVUZ, h=16);
    // durum ışığı penceresi: içeriden inceltme, dışarıdan görünmez
    intersection() { kaide_dis(0.9); translate([84, -100, 22]) cube([26, 80, 14]); }
    // dört renk şerit oluğu (önde)
    translate([0, 0, SERIT_Z]) linear_extrude(height=9.4) difference() { kaide_kesit2(SERIT_Z + 9.4, 10); kaide_kesit2(SERIT_Z + 9.4, -1.4); translate([-200, 0.2]) square([400, 200]); }
  }
}
module kaide_kesit2(z, d) {
  rx = KB_R * sqrt(1 - pow(z / KB_YUKSEK, 2));
  offset(delta=d) hull() for (x = [-KB_X, KB_X]) translate([x, 0]) scale([1, KB_DERIN_OLCEK]) circle(r=rx);
}
module serit() for (i = [0:3]) serit_parca(i);

module y_bb()  translate([-BB[0]/2, -2.6, ALT_K]) cube(BB);
module y_hop() translate([-HOP[0]/2, -48.6, ALT_K]) cube(HOP);
module y_esp() translate([ESP_X - ESP[1]/2, -ESP[0]/2, ALT_K + ESP_ALT]) cube([ESP[1], ESP[0], ESP[2]]);
module y_amfi() translate([58, -46, ALT_K]) cube([20, 40, 12]);   // kart + takılı kablo başlıkları
module y_jak() translate([JAK_X, 53, JAK_Z]) rotate([90, 0, 0]) { cylinder(d=10.5, h=11); translate([0, 0, 10]) cylinder(d=JAK[0], h=JAK[1] - 10); }
module yerlesim() { y_bb(); y_hop(); y_esp(); y_jak(); y_amfi(); }

module dudak(x, y, a, b, h=4) translate([x, y, ALT_K - 0.01]) cube([a, b, h]);
module kelepce(x, y) for (d = [-4, 4]) translate([x + d - 0.9, y - 2.5, -1]) cube([1.8, 5, 20]);   // kablo bağı yarıkları
module kapak_cizgi() offset(delta=-(DUVAR + 0.2 + BOSLUK)) kaide_kesit2(1.2, 0);

module kaide_alt() {   // alt kapak: kaidenin içine oturur, 4 vidayla; parçaların yerleri dudaklı
  difference() {
    union() {
      linear_extrude(height=ALT_K) kapak_cizgi();
      // hoparlör
      for (s = [-1, 1], y = [-40, -20]) dudak(s*(HOP[0]/2 + 1.3) - 0.8, y, 1.6, 12);
      for (x = [-35, 15]) dudak(x, -48.6 - 2.1, 20, 1.6);
      // breadboard
      for (s = [-1, 1]) dudak(s*(BB[0]/2 + 1.6) - 0.6, 14, 1.2, 24);
      for (x = [-60, 35]) dudak(x, -2.6 + BB[1] + 0.7, 25, 1.4);
      // ESP32: yükseltici + kenar dudakları (pinler yukarı, USB arkaya)
      translate([ESP_X - 12, -30, 0]) cube([24, 60, ALT_K + ESP_ALT]);
      for (s = [-1, 1], y = [-22, 8]) dudak(ESP_X + s*(ESP[1]/2 + 1.5) - 0.7, y, 1.4, 14, ESP_ALT + 5);
      dudak(ESP_X - 8, -ESP[0]/2 - 2.2, 16, 1.4, ESP_ALT + 5);
      // güç girişi yatağı
      translate([JAK_X - 11, 18, 0]) cube([22, 20, JAK_Z]);
    }
    translate([JAK_X, 60, JAK_Z]) rotate([90, 0, 0]) cylinder(d=JAK[0] + 0.4, h=46);
    for (s = [-1, 1]) translate([JAK_X + s*9.3 - 0.9, 25, -1]) cube([1.8, 5, 40]);   // jakın kablo bağı
    for (p = [[-70, -22], [-70, -40], [68, -5], [-101, -12]]) kelepce(p[0], p[1]);
    for (x = [-KILIT_X, KILIT_X]) kilit_yuvasi(x);   // powerbank katının çeyrek tur kilidi
    for (x = [-62, 62]) translate([x, -47, -1]) cylinder(d=5, h=1 + 1.6);   // powerbank katını hizalayan tırnaklar
    // vidalar: başları gömülü
    for (x = [-122, 122], y = [-12, 12]) translate([x, y, -1]) { cylinder(d=VIDA_GECIS, h=10); cylinder(d=6.6, h=1 + 1.6); }
    // yapışkanlı lastik ayak yerleri
    for (x = [-90, 90], y = [-36, 36]) translate([x, y, -1]) cylinder(d=10.6, h=1 + 0.8);
  }
}

// Alt kat (isteğe bağlı): elde dolaştırırken kaidenin altına takılır, powerbank arkadan çekmece gibi girer.
// Aletsiz: alttan iki kilit elle çeyrek tur çevrilir. Arkası tırnaklı kapakla kapanır (kat_kapak), powerbank görünmez.
KAT_TABAN = 2.4; KAT_H = KAT_TABAN + PB[2] + 1.2;
KAT_X = PB[0]/2 + 3;       // arka ağzın yarı genişliği (yanlarda kapak dillerine yer)
KILIT_Y = 41;              // kapak dilindeki tırnağın yeri
// Çeyrek tur kilit: çubuklu mil. Çubuk y yönündeyken kapağın yarığından geçer, x yönüne dönünce kilitler.
KILIT_X = 122; KM = 8; KC = [12.6, 5, 3];   // mil çapı; çubuk boyu, eni, yüksekliği
KILIT_CUP = 9.5;                            // alttaki tutma çukurunun derinliği
module kilit_kesit(b=0) { circle(d=KM + 2*b); square([KC[0] + 2*b, KC[1] + 2*b], center=true); }
module kilit_yuvasi(x) translate([x, 0, 0]) {
  translate([0, 0, -1]) linear_extrude(height=20) rotate(90) kilit_kesit(0.4);
  // yarığın başında eğim: çubuk altındaki çıkıntı kapağın üstüne kolay tırmansın
  for (a = [0:5:30], y = [0, 180]) translate([0, 0, ALT_K - 0.8*(1 - a/35)])
    rotate([0, 0, 90 - a + y]) translate([0, -KC[1]/2 - 0.3, 0]) cube([KC[0]/2 + 0.6, KC[1] + 0.6, 5]);
  // kilitli konumda çıkıntının "tık" diye oturduğu oluklar
  for (s = [-1, 1]) translate([s*4.9, 0, ALT_K + 0.2]) rotate([90, 0, 0]) cylinder(r=0.95, h=KC[1] + 1, center=true, $fn=32);
}
module kilit() {   // 5 mm kalınlıkta düz parça: yatık, desteksiz basılır; katmanlar mil boyunca, çubuk kopmaz
  L = KAT_H - KILIT_CUP + ALT_K + 0.05;   // başın üstünden çubuğun altına
  difference() {
    union() {
      cylinder(d=KM, h=L + KC[2]);
      translate([-KC[0]/2, -KC[1]/2, L]) cube(KC);
      for (s = [-1, 1]) translate([s*4.9, 0, L + 0.35]) rotate([90, 0, 0]) cylinder(r=0.8, h=KC[1], center=true, $fn=32);   // çıkıntı: 0,45 mm
      hull() for (x = [-6, 6]) translate([x, 0, 0]) { translate([0, 0, -7.5]) cylinder(d=5, h=7.5); }                       // tutma kanadı
    }
    for (y = [-1, 1]) translate([-50, y > 0 ? KC[1]/2 + 0.001 : -KC[1]/2 - 20.001, -20]) cube([100, 20, L + 40]);
  }
}
module alt_kat() translate([0, 0, -KAT_H]) difference() {
  union() {
    linear_extrude(height=KAT_TABAN) kaide_kesit2(0, 0);
    linear_extrude(height=KAT_H) difference() { kaide_kesit2(0, 0); kaide_kesit2(0, -2.4); }
    intersection() {
      linear_extrude(height=KAT_H) kaide_kesit2(0, -1);
      union() {
        for (x = [-KILIT_X, KILIT_X]) translate([x, 0, 0]) { cylinder(d=19, h=KAT_H); cylinder(d=33, h=KILIT_CUP + 2.4); }
        for (s = [-1, 1]) {
          translate([s*(KAT_X + 1.2) - 1.2, -PB[1]/2 - 2, 0]) cube([2.4, 110, KAT_H - 0.4]);                          // yan duvarlar (kapak tırnağı bunlara geçer)
          translate([s*(PB[0]/2 + 2) - 1, -PB[1]/2 - 2, 0]) cube([2, PB[1] - 8, 8]);                                 // powerbank kılavuzu
        }
        for (x = [-50, 30]) translate([x, -PB[1]/2 - 3, 0]) cube([20, 2, KAT_H - 0.4]);                               // ön dayama
        for (x = [-62, 62]) translate([x - 5, -60, 0]) cube([10, 16.5, KAT_H - 0.4]);                                 // hizalama ayakları
      }
    }
    for (x = [-62, 62]) translate([x, -47, 1]) cylinder(d=4.4, h=KAT_H - 1 + 1.3);
  }
  translate([-KAT_X, 20, KAT_TABAN]) cube([2*KAT_X, 100, KAT_H]);                                                    // arka ağız
  for (s = [-1, 1]) {
    translate([s*(KAT_X + 0.9), KILIT_Y, KAT_TABAN + 2.4]) cylinder(d=2.6, h=KAT_H - KAT_TABAN - 4.8, $fn=32);         // tırnak yuvası
    translate([s*(KAT_X + 0.6) - 4, -28, KAT_TABAN]) cube([8, 56, KAT_H]);                                           // yan pencere: powerbank'in fişi buradan uzanır
  }
  for (x = [-KILIT_X, KILIT_X]) translate([x, 0, 0]) {
    translate([0, 0, -1]) linear_extrude(height=KILIT_CUP + 1) intersection() { circle(d=30); translate([-x, 0]) kaide_kesit2(0, -2.2); }   // tutma çukuru (dış duvarı delmez)
    linear_extrude(height=100) kilit_kesit(0.35);                                                                    // milin geçtiği yer (çubuk x yönünde takılır)
  }
  for (x = [-40, 40], y = [-30, 30]) translate([x - 13, y, -1]) cube([26, 3, 10]);                                   // cırt bant yarıkları
  translate([0, 66, -1]) cylinder(d=26, h=10);                                                                      // kapağı çekmek için parmak yeri
  for (x = [-84, 84], y = [-36, 36]) translate([x, y, -1]) cylinder(d=10.6, h=1 + 0.8);
}
module kat_kapak() translate([0, 0, -KAT_H]) {
  z0 = KAT_TABAN + 0.25; h = KAT_H - KAT_TABAN - 0.65;
  difference() {
    translate([0, 0, z0]) linear_extrude(height=h) intersection() {
      difference() { kaide_kesit2(0, 0); kaide_kesit2(0, -2.4); }
      translate([-KAT_X + 0.3, 20]) square([2*KAT_X - 0.6, 100]);
    }
    // kablo çıkışı: güç girişinin tarafında, üst kenarda yuvarlak çentik
    translate([-KAT_X + 16, 60, KAT_H]) rotate([90, 0, 0]) hull() { cylinder(d=11, h=20, center=true); translate([0, -3, 0]) cylinder(d=11, h=20, center=true); }
  }
  for (s = [-1, 1]) {
    translate([s*(KAT_X - 1.25) - 0.9, KILIT_Y - 4, z0 + 2]) cube([1.8, 19.5, h - 4]);                                // esneyen diller
    translate([s*(KAT_X - 0.35), KILIT_Y, z0 + 2.6]) cylinder(d=1.9, h=h - 5.2, $fn=32);               // tırnak
    translate([s*(KAT_X - 3.2) - 1.6, 54.5, z0]) cube([3.2, 3.2, h]);                                                 // dil dibi güçlendirme
  }
}

// ===================== Montaj =====================
module montaj(kesit=false) {
  module kes() if (kesit) intersection() { children(); translate([-300, -300, -50]) cube([300.5, 600, 400]); } else children();
  kes() color("#f5f7ff") render() kaide();
  kes() color("#5b6b8c") render() kaide_alt();
  for (i = [0:3]) kes() color([MAVI, KIRMIZI, SARI, YESIL][i]) serit_parca(i);
  translate([0, 0, BULUT_Z0]) {
    kes() color("#f5f7ff") render() bulut_yarim(true);
    if (!kesit) color("#eef1fa") render() bulut_yarim(false);
    kes() color("#9aa7c7") render() bulut_taban();
    kes() color("#232842") render() cene();
    kes() color("#232842") render() goz();
    kes() color("#f4b6c2") render() yanak();
    %cene_servo_yeri();
  }
}
// Şerit parçası: oluğa girer, dış yüzü kaidenin yüzeyiyle aynı hizada
module serit_parca(i) intersection() {
  kaide_dis();
  translate([0, 0, SERIT_Z + 0.2]) linear_extrude(height=9) intersection() {
    difference() { kaide_kesit2(SERIT_Z + 9.4, 10); kaide_kesit2(SERIT_Z + 9.4, -1.2); }
    translate([-(KB_X + KB_R) + i * (KB_X + KB_R) / 2 + (i == 0 ? -10 : 0), -200]) square([(KB_X + KB_R) / 2 + (i % 3 == 0 ? 10 : 0) - (i < 3 ? 0.2 : 0), 200]);
  }
}

// İlk ucuz deneme baskısı: çene + çene servosu yatağı + iki mafsal kulağı (bulut tabanının ortası)
module deneme() {
  intersection() { bulut_taban(); translate([-36, -24, -60]) cube([62, 44, 200]); }
  translate([0, -20, 0]) cene();
}

if (parca == "montaj") montaj();
else if (parca == "kesit") montaj(true);
else if (parca == "bulut_on") bulut_yarim(true);
else if (parca == "bulut_arka") bulut_yarim(false);
else if (parca == "bulut_taban") bulut_taban();
else if (parca == "cene") cene();
else if (parca == "goz") goz();
else if (parca == "yanak") yanak();
else if (parca == "kaide") kaide();
else if (parca == "kaide_alt") kaide_alt();
else if (parca == "serit") serit();
else if (parca == "deneme") deneme();
else if (parca == "alt_kat") alt_kat();
else if (parca == "kat_kapak") kat_kapak();
else if (parca == "kilit") kilit();
else if (parca == "tapa") tapa();
