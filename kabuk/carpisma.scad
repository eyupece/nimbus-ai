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
