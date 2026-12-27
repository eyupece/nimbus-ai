// Çarpışma kontrolü: iki parça iç içe giriyorsa sonuç dolu çıkar, "object is empty" = temiz.
// Örnek: openscad -D 'test="yer_kaide"' -o /tmp/k.stl carpisma.scad
include <nimbus_v1.scad>
parca = "yok";
test = "";
aci = 0;     // bulut eğimi (derece) ya da çene açıklığı
$fn = 32;
module bas_servo() translate([BAS_SERVO_X, 0, BULUT_Z0 + MAFSAL_Z]) rotate([-90, 0, 0]) servo(90 + aci);
module egik() translate([0, 0, BULUT_Z0 + MAFSAL_Z]) rotate([aci, 0, 0]) translate([0, 0, -MAFSAL_Z]) children();
module cene_acik() translate([0, CENE_MIL[0], CENE_MIL[1]]) rotate([aci, 0, 0]) translate([0, -CENE_MIL[0], -CENE_MIL[1]]) cene();
module cene_servo_acik() translate([CENE_SERVO_X, CENE_MIL[0], CENE_MIL[1]]) servo(CENE_ACI + aci);
if (test == "yer_kaide") intersection() { yerlesim(); kaide(); }
if (test == "yer_servo") intersection() { yerlesim(); bas_servo(); }
if (test == "yer_kendi") { intersection() { y_bb(); union() { y_hop(); y_esp(); y_jak(); } } intersection() { y_hop(); union() { y_esp(); y_jak(); } } }
if (test == "bas_servo_kaide") intersection() { bas_servo(); kaide(); }
if (test == "bas_servo_kulak") intersection() { bas_servo(); egik() bulut_taban(); }
if (test == "kulak_kaide") intersection() { egik() bulut_taban(); kaide(); }
if (test == "bulut_kaide") intersection() { egik() bulut_kabuk(); kaide(); }
if (test == "cene_servo_kabuk") intersection() { cene_servo_acik(); union() { bulut_yarim(true); bulut_yarim(false); } }
if (test == "cene_servo_taban") intersection() { cene_servo_acik(); bulut_taban(); }
if (test == "cene_servo_cene") intersection() { cene_servo_acik(); cene_acik(); }
if (test == "cene_taban") intersection() { cene_acik(); bulut_taban(); }
if (test == "cene_kabuk") intersection() { cene_acik(); bulut_yarim(true); }
if (test == "taban_kabuk") intersection() { bulut_taban(); bulut_kabuk(); }
if (test == "goz_kabuk") intersection() { goz(); bulut_yarim(true); }
if (test == "goz_cene") intersection() { goz(); union() { cene_acik(); cene_servo_acik(); } }
module mik_modul() translate([MIK_X, MIK_YUZ, MIK_Z]) rotate([-90, 0, 0]) { cylinder(d=MIK, h=2.2); for (y = [-4.8, 4.8]) translate([-3.9, y - 1.3, 2]) cube([7.8, 2.6, 20]); }
if (test == "mik_kabuk") intersection() { mik_modul(); union() { bulut_yarim(true); bulut_yarim(false); } }
if (test == "mik_diger") intersection() { mik_modul(); union() { bulut_taban(); goz(); cene_acik(); cene_servo_acik(); } }
if (test == "vida_ic") intersection() { union() { vida_kulesi(true); vida_kulesi(false); } union() { goz(); cene_acik(); cene_servo_acik(); mik_modul(); } }
if (test == "kapak_kaide") intersection() { kaide_alt(); kaide(); }
if (test == "yer_kapak") intersection() { yerlesim(); kaide_alt(); }
if (test == "dokunma") intersection() { translate([DOK_X - 12, -12, DOK_Z1 - 1.8]) cube([24, 24, 1.8]); union() { bulut_yarim(true); bulut_yarim(false); } }
if (test == "servo_bb") intersection() { bas_servo(); translate([0, 0, 14]) y_bb(); }
if (test == "kapak_kat") intersection() { kat_kapak(); alt_kat(); }
if (test == "pb_kat") intersection() { translate([-PB[0]/2, -PB[1]/2, -KAT_H + KAT_TABAN]) cube(PB); union() { alt_kat(); kat_kapak(); } }
if (test == "kat_kaide") intersection() { union() { alt_kat(); kat_kapak(); } union() { kaide(); kaide_alt(); } }
module kilitler() for (x = [-KILIT_X, KILIT_X]) translate([x, 0, -KAT_H + KILIT_CUP]) rotate([0, 0, aci]) kilit();   // aci 0: kilitli, 90: açık
if (test == "kilit_kat") intersection() { kilitler(); alt_kat(); }
if (test == "kilit_kapak") intersection() { kilitler(); kaide_alt(); }
if (test == "kilit_diger") intersection() { kilitler(); union() { kaide(); yerlesim(); } }
