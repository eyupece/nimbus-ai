// Çarpışma kontrolü: iki parça iç içe giriyorsa sonuç dolu çıkar, "object is empty" = temiz.
// Örnek: openscad -D 'test="yer_kaide"' -o /tmp/k.stl carpisma.scad
include <nimbus_v1.scad>
parca = "yok";
test = "";
$fn = 32;
module servo_govde() translate([CENE_SERVO_X, CENE_MIL[0] - SRV[1]/2, CENE_MIL[1] - SRV_MIL_KAY]) cube([SRV[2], SRV[1], SRV[0]]);
module bas_servo() translate([KULAK_SERVO_X + 3 + 0.5, -SRV_MIL_KAY, BULUT_Z0 + MAFSAL_Z - SRV[1]/2]) cube([SRV[2], SRV[0], SRV[1]]);
module eg(a) translate([0, 0, BULUT_Z0 + MAFSAL_Z]) rotate([a, 0, 0]) translate([0, 0, -(BULUT_Z0 + MAFSAL_Z)]) children();
if (test == "cene_servo_kabuk") intersection() { servo_govde(); bulut_kabuk(); }
if (test == "cene_servo_taban") intersection() { servo_govde(); bulut_taban(); }
if (test == "bas_servo_kaide") intersection() { bas_servo(); kaide(); }
if (test == "bas_servo_alt") intersection() { bas_servo(); translate([0,0,0]) kaide_alt(); }
for (a = [-20, 0, 20]) if (test == str("kulak_kaide_", a)) intersection() { eg(a) translate([0, 0, BULUT_Z0]) bulut_taban(); kaide(); }
for (a = [-20, 0, 20]) if (test == str("bulut_kaide_", a)) intersection() { eg(a) translate([0, 0, BULUT_Z0]) bulut_kabuk(); kaide(); }
for (a = [-25, 0, 25]) if (test == str("cene_kabuk_", a)) intersection() {
  translate([0, CENE_MIL[0], CENE_MIL[1]]) rotate([a, 0, 0]) translate([0, -CENE_MIL[0], -CENE_MIL[1]]) cene(); bulut_yarim(true); }

module cn(a) translate([0, CENE_MIL[0], CENE_MIL[1]]) rotate([a, 0, 0]) translate([0, -CENE_MIL[0], -CENE_MIL[1]]) cene();
for (a = [0, 25]) if (test == str("cene_taban_", a)) intersection() { cn(a); bulut_taban(); }
for (a = [0, 25]) if (test == str("cene_servo_", a)) intersection() { cn(a); servo_govde(); }
if (test == "yer_kaide") intersection() { yerlesim(); kaide(); }
if (test == "yer_kendi") { intersection() { y_bb(); y_hop(); } intersection() { y_bb(); y_esp(); } intersection() { y_hop(); y_esp(); } }
if (test == "yer_servo") intersection() { yerlesim(); bas_servo(); }
if (test == "taban_kabuk") intersection() { bulut_taban(); bulut_kabuk(); }
