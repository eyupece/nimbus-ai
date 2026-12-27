// Nimbus kabuğu, görünüş taslağı v0b: tarayıcıdaki bulut yüzün aynısı (web/index.html SVG'si).
// Sadece görünüş içindir (içi dolu); mekanik v1'de. Seçenek: -D 'secenek="A"' ya da "B".
//   A: bulut alçak yuvarlak bir taban üstünde, elektronik bulutun içinde
//   B: bulut yumuşak "çakıl taşı" bir kaidenin üstünde, elektronik kaidede, boyun görünmez

secenek = "B";
$fn = 96;
KUBBE_FN = 240;             // ön/arka yüz kubbesinin inceliği; baskı STL'inde 720 (yüz pürüzsüz görünsün)

S = 220 / 625;              // SVG'de bulut 625 birim genişlik -> 220 mm
B = 46;                     // her bulut kabarcığının yarı kalınlığı (mm)
YUZ = 34;                   // ön/arka yüz bu derinlikte hafif kubbe gibi düzleşir (yüz pürüzsüz olsun)
RK = 420; ZK = 60;          // yüz kubbesinin yarıçapı ve merkez yüksekliği

// SVG'deki daireler [cx, cy, r] (y aşağı): web/index.html ile aynı
DAIRELER = [[230,300,120], [360,215,150], [510,250,125], [600,330,95], [150,360,80],
            [320,325,75], [385,325,75], [455,325,75]];   // son üçü dış çizgiyi değiştirmez; gözlerin arasındaki çukuru doldurur
ALT = [[220,370,70], [540,370,70]];   // alttaki yuvarlak dikdörtgen = iki uç arası hull

function px(x) = (x - 382.5) * S;
function pz(y) = (440 - y) * S;

// t > 0: içe doğru t mm küçülmüş gövde (kabuğun iç yüzü için)
module kabarcik(d, t=0) translate([px(d[0]), 0, pz(d[1])]) scale([d[2]*S - t, B - t, d[2]*S - t]) sphere(r=1);

// alttaki uzun yastık: iki uç kabarcık + arası (hull ile aynı şekil, ince ayarda daha sağlam)
module alt_yastik(t=0) {
  for (d = ALT) kabarcik(d, t);
  translate([px(ALT[0][0]), 0, pz(ALT[0][1])]) scale([1, B - t, ALT[0][2]*S - t]) rotate([0, 90, 0]) cylinder(r=1, h=px(ALT[1][0]) - px(ALT[0][0]));
}

module govde(t=0) {
  intersection() {
    union() { for (d = DAIRELER) kabarcik(d, t); alt_yastik(t); }
    translate([0, RK - YUZ, ZK]) sphere(r=RK - t, $fn=KUBBE_FN);     // ön yüz kubbesi
    translate([0, -(RK - YUZ), ZK]) sphere(r=RK - t, $fn=KUBBE_FN);  // arka yüz kubbesi
  }
}

// Ön yüzey: y = f(x, z) (en öndeki kabarcık); desenler bu yüzeye yaslanır
function on_y(d, x, z) = let(u = (x - px(d[0])) / (d[2]*S), v = (z - pz(d[1])) / (d[2]*S), q = 1 - u*u - v*v)
  q > 0 ? -B * sqrt(q) : 0;
function alt_y(x, z) = let(xc = max(px(ALT[0][0]), min(px(ALT[1][0]), x)))   // iki uç arası: silindir gibi
  on_y([xc / S + 382.5, ALT[0][1], ALT[0][2]], x, z);
function kubbe(x, z) = (RK - YUZ) - sqrt(RK*RK - x*x - (z - ZK)*(z - ZK));
function f(x, z) = max(min(concat([for (d = DAIRELER) on_y(d, x, z)], [alt_y(x, z)])), kubbe(x, z));

module desen(xs, ys, rx, rz, renk) {
  x = px(xs); z = pz(ys); y = f(x, z); e = 0.5;
  fx = (f(x + e, z) - f(x - e, z)) / (2*e);
  fz = (f(x, z + e) - f(x, z - e)) / (2*e);
  yaw = atan2(fx, 1);
  pitch = atan2(fz, sqrt(1 + fx*fx));
  color(renk) translate([x, y, z]) rotate([0, 0, yaw]) rotate([-pitch, 0, 0])
    scale([rx*S, 1.2, rz*S]) sphere(r=1, $fn=48);
}

module yuz() {
  for (x = [300, 460]) {
    desen(x, 290, 30, 38, "#232842");          // göz
    desen(x + 10, 278, 10, 10, "white");       // parlama
  }
  for (x = [255, 505]) desen(x, 350, 30, 16, "#f4b6c2");   // yanak
  desen(380, 372, 36, 13, "#232842");          // ağız: çene burada açılıp kapanır
}

module bulut() { color("#f5f7ff") govde(); yuz(); }

module kaide_A() {
  color("#3a4a6b") scale([1, 0.5, 1]) cylinder(r=108, h=12);
  color("#4a5a7b") translate([0, 0, 12]) scale([1, 0.5, 1]) cylinder(r1=102, r2=96, h=5);
}

// GDG / Google renkleri
MAVI = "#4285F4"; KIRMIZI = "#EA4335"; SARI = "#FBBC04"; YESIL = "#34A853"; KOYU = "#3C4043";
kaide_renk = "koyu";   // koyu | beyaz | mavi
serit = true;          // önde dört renkli şerit (ayrı basılan ince parçalar: çok renkli baskı gerekmez)

KB_R = 56; KB_X = 78; KB_OLCEK = [1, 0.8, 0.7];
module kaide_B_govde() {
  hull() for (x = [-KB_X, KB_X]) translate([x, 0, 0])
    scale(KB_OLCEK) intersection() { sphere(r=KB_R); translate([-100, -100, 0]) cube(200); }
}
// kaidenin z yüksekliğindeki kesiti (stadyum)
module kaide_kesit(z) {
  rx = KB_R * sqrt(1 - pow(z / (KB_OLCEK[2]*KB_R), 2));
  hull() for (x = [-KB_X, KB_X]) translate([x, 0]) scale([1, KB_OLCEK[1]]) circle(r=rx);
}
module kaide_B() {
  renk = kaide_renk == "beyaz" ? "#f5f7ff" : kaide_renk == "mavi" ? MAVI : KOYU;
  color(renk) kaide_B_govde();
  if (serit) {
    Z = 10; H = 9;
    renkler = [MAVI, KIRMIZI, SARI, YESIL];
    for (i = [0:3]) color(renkler[i]) translate([0, 0, Z]) linear_extrude(height=H) intersection() {
      difference() { offset(delta=2.4) kaide_kesit(Z + H); kaide_kesit(Z + H); }
      translate([-(KB_X + KB_R) + i * (KB_X + KB_R) / 2, -200]) square([(KB_X + KB_R) / 2 - 2, 200]);
    }
  }
}

if (secenek == "A") { kaide_A(); translate([0, 0, 17]) bulut(); }
else if (secenek == "B") { kaide_B(); translate([0, 0, 30]) bulut(); }
