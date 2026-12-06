"""Koddaki pinler donanim/KART.md ile aynı mı, yasak pin var mı, sürümler sabit mi?

Amaç: pin ya da sürüm "uydurulmasın"; KART.md tek doğruluk kaynağı.
"""

import re
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
MAIN = KOK / "donanim" / "esp32" / "src" / "main.cpp"
KART = KOK / "donanim" / "KART.md"
BAGLANTI = KOK / "donanim" / "BAGLANTI.md"
PIO = KOK / "donanim" / "esp32" / "platformio.ini"

# ESP32-S3-WROOM-1-N16R8: açılış, USB, dahili flash/PSRAM ve UART0 pinleri (KART.md, bölüm 3)
YASAK = {0, 3, 45, 46, 19, 20, *range(26, 38), 43, 44}

PIN_ADLARI = ["MIK_SCK", "MIK_WS", "MIK_SD", "AMP_BCLK", "AMP_LRC", "AMP_DIN",
              "SERVO_AGIZ", "SERVO_BAS", "LED_PIN", "KART_LED_PIN", "DOKUNMA_PIN"]


def kod_pinleri() -> dict[str, int]:
    metin = MAIN.read_text(encoding="utf-8")
    pinler = {}
    for ad in PIN_ADLARI:
        m = re.search(rf"^#define {ad} (\d+)\b", metin, re.M)
        assert m, f"main.cpp içinde {ad} bulunamadı"
        pinler[ad] = int(m.group(1))
    return pinler


def kart_tablosu() -> set[int]:
    """KART.md 'Pinler' tablosundaki GPIO numaraları."""
    metin = KART.read_text(encoding="utf-8")
    bolum = metin.split("## 3. Pinler", 1)[1].split("### Kullanılmayacak", 1)[0]
    return {int(m) for m in re.findall(r"^\| (\d+) \|", bolum, re.M)}


def test_yasak_pin_yok():
    for ad, pin in kod_pinleri().items():
        assert pin not in YASAK, f"{ad}={pin} kullanılamaz (KART.md, Kullanılmayacak pinler)"


def test_pinler_tekil():
    pinler = list(kod_pinleri().values())
    assert len(pinler) == len(set(pinler)), "aynı pin iki işe verilmiş"


def test_kod_ve_kart_tablosu_ayni():
    assert set(kod_pinleri().values()) == kart_tablosu()


def test_baglanti_belgesi_ayni_pinleri_soyluyor():
    metin = BAGLANTI.read_text(encoding="utf-8")
    p = kod_pinleri()
    for ad in ["MIK_SCK", "MIK_WS", "MIK_SD", "AMP_BCLK", "AMP_LRC", "AMP_DIN",
               "SERVO_AGIZ", "SERVO_BAS", "DOKUNMA_PIN"]:
        assert f"ESP32 **{p[ad]}**" in metin, f"BAGLANTI.md'de {ad} ({p[ad]}) yok"


def test_platformio_surumleri_sabit():
    metin = PIO.read_text(encoding="utf-8")
    assert re.search(r"^platform = espressif32@\d+\.\d+\.\d+$", metin, re.M)
    deps = re.findall(r"^\s+(\S+/.+)$", metin.split("lib_deps", 1)[1], re.M)
    assert deps and all(re.search(r"@\d+\.\d+\.\d+$", d) for d in deps), deps


def test_python_surumleri_sabit():
    for satir in (KOK / "requirements.txt").read_text(encoding="utf-8").splitlines():
        satir = satir.split("#", 1)[0].strip()
        if satir:
            assert "==" in satir, f"sabit sürüm değil: {satir}"


def test_platformio_core_surumu_her_yerde_ayni():
    from nimbus.esp32_yukle import PLATFORMIO_SURUMU

    is_akisi = (KOK / ".github" / "workflows" / "test.yml").read_text(encoding="utf-8")
    assert f"platformio=={PLATFORMIO_SURUMU}" in is_akisi
    assert f"PlatformIO Core **{PLATFORMIO_SURUMU}**" in KART.read_text(encoding="utf-8")
