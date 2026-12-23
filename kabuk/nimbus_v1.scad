// Nimbus v1: masa üstü prototip (~22 cm bulut, B kaidesi). Görünüş: nimbus_kabuk_v0b.scad.
// DURUM: mekanik taslak. "🔲" işaretli ölçüler datasheet/tahmin; baskıdan önce cetvelle doğrulanacak (KABUK.md).
//
// Parçalar (her biri tek renk, ayrı basılır):
//   bulut_on, bulut_arka   : beyaz kabuk yarımları (y=0'dan ikiye bölünmüş), 4 vidayla birleşir
//   bulut_taban            : bulutun içindeki düz plaka; çene servosu ve baş mafsalı bunda
//   cene                   : ağzı dolduran parça, çene servosunun koluna vidalanır (lacivert: beyaz olursa ağız kapalıyken seçilmiyor)
//   goz (x2), yanak (x2)   : yüze geçme parçalar (lacivert, pembe)
//   kaide                  : yumuşak kaide kabuğu (beyaz), baş servosu tavanından asılı
//   kaide_alt              : kaidenin alt kapağı: breadboard, ESP32, amfi bunun üstünde
//   serit (x4)             : kaidedeki oluğa yapışan dört renk (mavi, kırmızı, sarı, yeşil)
//
// Önizleme:  openscad -D 'parca="montaj"' nimbus_v1.scad
// STL:       openscad -D 'parca="bulut_on"' -o bulut_on.stl nimbus_v1.scad

include <nimbus_kabuk_v0b.scad>
secenek = "yok";
parca = "montaj";        // montaj | kesit | bulut_on | bulut_arka | bulut_taban | cene | goz | yanak | kaide | kaide_alt | serit | deneme
$fn = 48;

// ---------- Genel ----------
DUVAR = 1.8;             // kabuk duvarı (hafif: ~1,6-2 mm)
BOSLUK = 0.4;            // geçme parçalar arası boşluk
Z_KES = 8;               // bulutun altı bu yükseklikten düz kesilir (bulut koordinatı)
TABAN_K = 3;             // bulut tabanı kalınlığı
VIDA_KILAVUZ = 2.5;      // M3 vida için kılavuz delik (plastiğe kendi yolunu açar)
VIDA_GECIS = 3.4;        // M3 geçiş deliği

// ---------- Satın alınan parçalar (🔲 = doğrulanacak) ----------
SRV = [22.8, 12.2, 22.7];   // MG90S gövde: uzun kenar, kısa kenar, yükseklik (mil yüzüne kadar) 🔲
SRV_KULAK_ARALIK = 27.8;    // kulak vida delikleri arası 🔲
SRV_KULAK_YUKSEK = 16.0;    // gövdenin dibinden kulakların alt yüzüne 🔲
SRV_MIL_KAY = 5.9;          // mil ekseninin gövdenin kısa ucuna uzaklığı 🔲
KOL_DELIK = [0, 14];        // servo kolunda (tek kollu) vida delikleri: mil merkezinden uzaklıklar 🔲
BB = [165.1, 54.6, 8.5];    // 830'luk breadboard 🔲
ESP = [69, 28, 13];         // YD-ESP32-S3 🔲
HOP = [70, 32, 28];         // tek hoparlör 🔲
JAK_CAP = 12;               // klemensli jak gövde çapı 🔲

// ---------- Ağız ve çene ----------
AGIZ_X = 0; AGIZ_Z = pz(372); AGIZ_R = [19, 7.5];   // ağız elipsi (yarıçaplar, mm): web yüzündekinden biraz büyük
CENE_MIL = [-12, 40];       // çene servosu mili: [y, z] (ağzın arkası-üstü); mil ekseni X yönünde
CENE_SERVO_X = 6;           // mil ucunun x konumu; servo gövdesi +x'e uzanır

// ---------- Baş mafsalı ----------
// Bulut, tabanının altındaki iki kulakla kaideye bağlanır: biri baş servosunun koluna, diğeri M3 pime.
// Mafsal ekseni X yönünde: bulut öne-arkaya eğilir (uykuda hafif öne).
MAFSAL_Z = -17;             // eksen yüksekliği (bulut koordinatı)
KULAK_SERVO_X = 12;         // servo tarafı kulak (x)
KULAK_PIM_X = -30;          // pim tarafı kulak (x)

// ---------- Kaide ----------
KB_YUKSEK = 50;             // kaide yüksekliği
SERIT_Z = 6;                // dört renk şeridin alt kenarı
KB_DERIN_OLCEK = 1.0;       // breadboard + hoparlör yan yana sığsın
BULUT_Z0 = KB_YUKSEK + 2;   // montajda bulut koordinatının kaide koordinatındaki yeri (alt boşluk ~10 mm)

// Vida noktaları [x, z]: alttaki ikisi bulut tabanını iki yarımın arasında sıkıştırır
VIDALAR = [[-56, 30], [58, 32], [-28, 100], [36, 96]];

// ===================== Bulut =====================
module bulut_kabuk() {
  difference() {
    govde();
    govde(DUVAR);
    translate([-300, -300, -10]) cube([600, 600, Z_KES + 10]);   // düz alt
  }
}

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

module vida_kulesi(on) {   // y yönünde kule; on=true: ön yarım (kılavuz), false: arka (geçiş)
  for (v = [0:len(VIDALAR)-1]) {
    p = VIDALAR[v]; alt = v < 2;
    ic = alt ? 2 + BOSLUK/2 : 0;          // alttakilerde arada taban kulağı (4 mm) var
    intersection() {
      govde(0.2);
      difference() {
        translate([p[0], on ? -ic : ic, p[1]]) rotate([on ? 90 : -90, 0, 0]) cylinder(d=8, h=60);
        translate([p[0], 0, p[1]]) rotate([90, 0, 0]) cylinder(d=on ? VIDA_KILAVUZ : VIDA_GECIS, h=200, center=true);
      }
    }
  }
}

module bulut_yarim(on) {
  difference() {
    union() {
      intersection() { bulut_kabuk(); translate([-300, on ? -300 : 0, -10]) cube([600, 300, 400]); }
      vida_kulesi(on);
    }
    if (on) { agiz_prizma(0.6); goz_yuvasi(); yanak_yuvasi(); translate([0, 0, pz(85)]) rotate([90, 0, 0]) cylinder(d=3, h=80); }
    // arka: vida başları dışarıdan (arkada) görünür; dokunmatik bulutun tepesinde içeriden yapışır
    if (!on) for (p = VIDALAR) translate([p[0], 40, p[1]]) rotate([-90, 0, 0]) cylinder(d=6.2, h=30);
  }
}
module goz_yuvasi()   yuzey_parca(1.2) goz_prizma(BOSLUK/2);
module yanak_yuvasi() yuzey_parca(1.2) yanak_prizma(BOSLUK/2);

// Bulutun içindeki düz plaka: kesitin biraz içi
module taban_kesit() offset(r=12) offset(delta=-12 - BOSLUK) intersection() {   // plakanın alt ve üst yüzünde kabuğun iç boşluğu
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
      for (r = KOL_DELIK) if (r > 0) for (a = [90, 270]) rotate([0, 0, a]) translate([r, 0, 0]) cylinder(d=1.8, h=10, center=true); }
    translate([-21, -60, Z_KES - 1]) cube([42, 41.5, 9]);   // çene açılınca aşağı iner
    translate([-20, 6, Z_KES - 1]) cylinder(d=14, h=10);   // kablo geçişi (çene servosu, mikrofon, dokunmatik)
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
module cene_servo() %translate([CENE_SERVO_X, CENE_MIL[0] - SRV[1]/2, CENE_MIL[1] - SRV_MIL_KAY]) cube([SRV[2], SRV[1], SRV[0]]);

// Çene: ağzı dolduran yüzey parçası + servo koluna giden kol
module cene() {
  yuzey_parca() agiz_prizma(-BOSLUK);
  intersection() { govde(0.4); hull() {
    translate([AGIZ_X, -27, AGIZ_Z]) rotate([90, 0, 0]) cylinder(d=6, h=8);
    translate([CENE_SERVO_X - 4, CENE_MIL[0], CENE_MIL[1]]) rotate([0, 90, 0]) cylinder(d=8, h=3);
  } }
  difference() {
    translate([CENE_SERVO_X - 4, CENE_MIL[0], CENE_MIL[1]]) rotate([0, 90, 0]) cylinder(d=18, h=3);
    for (r = KOL_DELIK) if (r > 0) translate([CENE_SERVO_X - 5, CENE_MIL[0], CENE_MIL[1] - r]) rotate([0, 90, 0]) cylinder(d=1.8, h=5);
  }
}

module goz()   yuzey_parca(1.2) goz_prizma(-BOSLUK/2);
module yanak() yuzey_parca(1.2) yanak_prizma(-BOSLUK/2);

// ===================== Kaide =====================
KB_R = 56; KB_X = 78;
module kaide_dis(t=0) hull() for (x = [-KB_X, KB_X]) translate([x, 0, 0])
  scale([1, KB_DERIN_OLCEK, KB_YUKSEK / KB_R]) intersection() { sphere(r=KB_R - t); translate([-100, -100, 0]) cube(200); }

module kaide() {
  difference() {
    union() {
      difference() { kaide_dis(); translate([0, 0, -0.01]) kaide_dis(DUVAR + 0.2); }
      // tavandan asılı baş servosu yatağı ve pim direği
      intersection() {
        kaide_dis(0.5);
        union() {
          // baş servosu yatağı: servonun uzun kenarı Y yönünde (yükseklik kaideye sığsın), mil ekseni X
          translate([KULAK_SERVO_X + 4, -SRV_MIL_KAY - 5.2, BULUT_Z0 + MAFSAL_Z - SRV[1]/2 - 5]) cube([3, SRV[0] + 11, 40]);
          // şerit oluğunun arkasındaki destek duvarı (oluk ince kabuğu delmesin)
          translate([0, 0, 2.6]) linear_extrude(height=SERIT_Z + 9.4) difference() { kaide_kesit2(SERIT_Z + 9.4, 10); kaide_kesit2(SERIT_Z + 9.4, -3.2); }
          // alt kapak vida kuleleri
          for (x = [-122, 122], y = [-12, 12]) translate([x, y, 2.6]) cylinder(d=8, h=60);
          translate([KULAK_PIM_X - 7, -6, BULUT_Z0 + MAFSAL_Z - 6]) cube([4, 12, 40]);
        }
      }
    }
    // mafsal kulakları için yarık (eğilme payıyla)
    translate([KULAK_PIM_X - 4, -16, KB_YUKSEK - 20]) cube([KULAK_SERVO_X - KULAK_PIM_X + 12, 32, 40]);
    // baş servosu penceresi ve pim deliği
    translate([KULAK_SERVO_X + 3, -SRV_MIL_KAY - BOSLUK/2, BULUT_Z0 + MAFSAL_Z - SRV[1]/2 - BOSLUK/2])
      cube([10, SRV[0] + BOSLUK, SRV[1] + BOSLUK]);
    for (dy = [-1, 1]) translate([KULAK_SERVO_X + 3, SRV[0]/2 - SRV_MIL_KAY + dy*SRV_KULAK_ARALIK/2, BULUT_Z0 + MAFSAL_Z])
      rotate([0, 90, 0]) cylinder(d=2, h=10);
    translate([KULAK_PIM_X - 8, 0, BULUT_Z0 + MAFSAL_Z]) rotate([0, 90, 0]) cylinder(d=VIDA_GECIS, h=10);
    // servo yatağının ön alt köşesi: hoparlöre yer açar
    translate([KULAK_SERVO_X + 3.5, -20, 20]) cube([4, 11.1, 11.2]);
    // hoparlör ızgarası (ön), jak ve USB (arka)
    for (i = [-4:4], j = [-1:1]) translate([i*7, -60, 31 + j*6]) rotate([90, 0, 0]) cylinder(d=4, h=40, center=true);
    translate([70, 60, 16]) rotate([90, 0, 0]) cylinder(d=JAK_CAP + 0.6, h=40, center=true);
    translate([-98, 60, 12]) cube([14, 60, 10], center=true);   // USB (COM) arkadan
    for (x = [-122, 122], y = [-12, 12]) translate([x, y, 0]) cylinder(d=VIDA_KILAVUZ, h=14);
    // dört renk şerit oluğu
    translate([0, 0, SERIT_Z]) linear_extrude(height=9.4) difference() { kaide_kesit2(SERIT_Z + 9.4, 10); kaide_kesit2(SERIT_Z + 9.4, -1.4); }
  }
}
module kaide_kesit2(z, d) {
  rx = KB_R * sqrt(1 - pow(z / KB_YUKSEK, 2));
  offset(delta=d) hull() for (x = [-KB_X, KB_X]) translate([x, 0]) scale([1, KB_DERIN_OLCEK]) circle(r=rx);
}
module serit() for (i = [0:3]) serit_parca(i);

module y_bb()  translate([-BB[0]/2, -8.8, 2.4]) cube(BB);
module y_hop() translate([-HOP[0]/2, -41.3, 2.4]) cube(HOP);
module y_esp() translate([-112, -ESP[0]/2, 2.4]) cube([ESP[1], ESP[0], ESP[2]]);   // USB ucu arkaya bakar
module yerlesim() { y_bb(); y_hop(); y_esp(); }

module kaide_alt() {   // alt kapak: kaidenin içine oturur, 4 vidayla
  difference() {
    linear_extrude(height=2.4) offset(delta=-(DUVAR + BOSLUK)) kaide_kesit2(1.2, 0);
    for (x = [-122, 122], y = [-12, 12]) translate([x, y, -1]) cylinder(d=VIDA_GECIS, h=5);
  }
  %yerlesim();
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
    cene_servo();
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
