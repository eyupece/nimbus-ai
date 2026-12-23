// Mini Nimbus: görünüş denemesi (10 cm, içi dolu, tek renk beyaz basılır; göz/yanak/ağız kabarık, boyanır)
// STL: openscad -o mini_nimbus.stl mini_nimbus.scad
include <nimbus_kabuk_v0b.scad>
secenek = "yok";            // v0b'deki montajı çizme
GENISLIK = 100;             // mm
KES = 6;                    // alttan düz kesim (mm, tam boyutta): masada dursun, baskı tablasına otursun
$fn = 64;
scale(GENISLIK / 220) translate([0, 0, -KES]) intersection() {
  union() { govde(); yuz(); }
  translate([-200, -200, KES]) cube([400, 400, 400]);
}
