// Nimbus kabuğu, taslak v0 (masa üstü, ~22 cm). Konsept: ölçüler henüz doğrulanmadı.
// Bakın: kabuk/KABUK.md. Doğrulanmamış ölçüler "// 🔲" ile işaretli; baskıdan önce cetvelle ölçülecek.
//
// Parçalar: kaide (elektronik), baş kulesi (baş servosu), bulut (gövde, çene servosu), çene.
// Önizleme:  openscad -D 'parca="hepsi"' nimbus_kabuk.scad
// STL:       openscad -D 'parca="bulut"' -o bulut.stl nimbus_kabuk.scad   (bulut | cene | kaide | kapak | kule)

parca = "hepsi";
$fn = 64;

// ---------- Ölçüler (mm) ----------
DUVAR = 2.0;                 // baskı duvarı
// Satın alınan parçalar
BB  = [165.1, 54.6, 8.5];    // 830 noktalı breadboard (standart ölçü) 🔲
ESP = [69, 28, 13];          // YD-ESP32-S3, pinlerle yükseklik 🔲 (cetvelle ölçülecek)
HOP = [70, 32, 28];          // hoparlör kutusundan tek hoparlör 🔲 (ölçülecek)
SRV = [22.8, 12.2, 28.5];    // MG90S gövde (datasheet) 🔲
SRV_KULAK = 32.5;            // MG90S vida kulakları dahil uzunluk 🔲
DOKUN = [24, 24, 6];         // TTP223B 🔲

// Kaide
KAIDE = [224, 124, 62];      // içine breadboard (arkada) + hoparlör (önde ortada) + ESP32 (önde solda) + amfi (önde sağda)
KOSE = 18;

// Bulut
BULUT_GEN = 220;             // genişlik
BULUT_DER = 105;             // derinlik
BULUT_Z0 = 84;               // bulutun alt noktası (kaidenin üstünde, eğilme payı)
AGIZ = [70, 26];             // ağız açıklığı (genişlik, yükseklik)

// ---------- Yardımcılar ----------
module yuvarlak_kutu(b, r) {
  hull() for (x = [r, b[0]-r], y = [r, b[1]-r]) translate([x, y, 0]) cylinder(r=r, h=b[2]);
}

// Bulut: kürelerin birleşimi; içi aynı kürelerin küçültülmüşü
BULUT_KURELER = [  // [x, z, r]  (x: merkezden yana, z: bulutun tabanından yukarı)
  [-75, 45, 45], [75, 45, 45], [-40, 75, 55], [35, 85, 62], [0, 40, 55], [-95, 30, 30], [95, 30, 30]
];
module bulut_dolu(kucult=0) {
  for (k = BULUT_KURELER)
    translate([k[0], 0, k[1]]) scale([1, min(1, (BULUT_DER/2) / k[2]), 1]) sphere(r=k[2] - kucult);
}

// ---------- Parçalar ----------
module bulut() {
  difference() {
    intersection() {
      bulut_dolu();
      translate([-200, -200, 12]) cube([400, 400, 400]);   // alt düzlem (kuleye oturur)
    }
    bulut_dolu(DUVAR);
    // ağız açıklığı (ön yüz, -y yönü)
    translate([0, -60, 48]) rotate([90, 0, 0])
      linear_extrude(height=60, center=true) offset(r=8) offset(delta=-8)
        square([AGIZ[0], AGIZ[1]], center=true);
    // gözler: delik; arkasına yarı saydam parça + Faz 3'te LED (gözler ışıkla canlanır)
    for (x = [-34, 34]) translate([x, -60, 80]) rotate([90, 0, 0])
      scale([1, 1.25, 1]) cylinder(r=9, h=60, center=true);
    // mikrofon deliği: ağzın üstünde, hoparlörden uzak
    translate([0, -60, 104]) rotate([90, 0, 0]) cylinder(d=3, h=60, center=true);
    // alt kablo/servo geçişi
    translate([0, 0, 0]) cylinder(d=36, h=40);
  }
  // çene servosu yatağı (iç tarafta, ağzın arkasında)
  translate([-SRV_KULAK/2 - 2, -8, 30]) difference() {
    cube([SRV_KULAK + 4, SRV[1] + 4, 6]);
    translate([2 + (SRV_KULAK - SRV[0])/2, 2, -1]) cube([SRV[0], SRV[1], 8]);
  }
}

module cene() {  // alt dudak: arkadaki pimden döner, servo kolu iter
  difference() {
    union() {
      translate([0, -6, 0]) linear_extrude(height=AGIZ[1] - 6, center=true) offset(r=6) offset(delta=-6)
        square([AGIZ[0] - 4, 12], center=true);
      for (x = [-AGIZ[0]/2 + 4, AGIZ[0]/2 - 4]) translate([x, 10, 0]) rotate([0, 90, 0]) cylinder(d=8, h=4, center=true);
    }
    for (x = [-AGIZ[0]/2 + 4, AGIZ[0]/2 - 4]) translate([x, 10, 0]) rotate([0, 90, 0]) cylinder(d=3.2, h=6, center=true);
  }
}

module kaide() {
  difference() {
    translate([-KAIDE[0]/2, -KAIDE[1]/2, 0]) yuvarlak_kutu(KAIDE, KOSE);
    translate([-KAIDE[0]/2 + DUVAR, -KAIDE[1]/2 + DUVAR, DUVAR]) yuvarlak_kutu(KAIDE - [2*DUVAR, 2*DUVAR, 0], KOSE - DUVAR);
    // hoparlör ızgarası (ön yüz)
    for (i = [-3:3], j = [-1:1]) translate([i*9, -KAIDE[1]/2, 26 + j*9]) rotate([90, 0, 0]) cylinder(d=5, h=10, center=true);
    // arka: DC jak ve USB-C erişimi
    translate([60, KAIDE[1]/2, 20]) rotate([90, 0, 0]) cylinder(d=12, h=10, center=true);
    translate([-60, KAIDE[1]/2, 18]) cube([14, 10, 8], center=true);
  }
}

module kapak() {  // kaidenin üst kapağı; ortasında kule ve kablo geçişi
  difference() {
    translate([-KAIDE[0]/2 + DUVAR + 0.3, -KAIDE[1]/2 + DUVAR + 0.3, 0])
      yuvarlak_kutu([KAIDE[0] - 2*DUVAR - 0.6, KAIDE[1] - 2*DUVAR - 0.6, DUVAR], KOSE - DUVAR);
    translate([0, 0, -1]) cylinder(d=20, h=10);   // kablo geçişi (çene servosu, mikrofon, dokunmatik)
  }
}

module kule() {  // kaidenin üstünde baş servosu (yatay mil: bulut öne-arkaya eğilir) + karşı taraf pim
  difference() {
    union() {
      translate([-20, -14, 0]) cube([40, 28, 34]);
      translate([-34, -14, 0]) cube([6, 28, 34]);   // pim tarafı (yükü servodan alır)
    }
    translate([-SRV[0]/2, -SRV[1]/2, 6]) cube([SRV[0], SRV[1], 40]);
    translate([-40, 0, 26]) rotate([0, 90, 0]) cylinder(d=3.2, h=20);
  }
}

// ---------- Yerleşim ----------
module montaj() {
  color("#f4f6fb") translate([0, 0, BULUT_Z0]) bulut();
  color("#d9dde8") translate([0, -42, BULUT_Z0 + 42]) cene();
  color("#3a4a6b") kaide();
  color("#4a5a7b") translate([0, 0, KAIDE[2] - DUVAR]) kapak();
  color("#5b6b8c") translate([0, 0, KAIDE[2]]) kule();
  // satın alınan parçaların yeri (sadece önizleme)
  %translate([-BB[0]/2, KAIDE[1]/2 - DUVAR - 4 - BB[1], DUVAR]) cube(BB);
  %translate([-KAIDE[0]/2 + 12, -KAIDE[1]/2 + 6, DUVAR]) cube(ESP);
  %translate([-HOP[0]/2, -KAIDE[1]/2 + DUVAR, 12]) cube(HOP);
  %translate([KAIDE[0]/2 - 40, -KAIDE[1]/2 + 8, DUVAR]) cube([25, 20, 6]);  // amfi
}

if (parca == "hepsi") montaj();
else if (parca == "bulut") bulut();
else if (parca == "cene") rotate([90, 0, 0]) cene();
else if (parca == "kaide") kaide();
else if (parca == "kule") kule();
else if (parca == "kapak") kapak();
