"""Etkinlik sonrası temizlik: ziyaretçilerle ilgili her şeyi bu bilgisayardan siler.

    ./n temizle          # ne silineceğini gösterir, 'evet' yazınca siler
    ./n temizle --evet   # sormadan siler

Silinenler: hafıza (data/hafiza.json), senaryo hafızası, konuşma kayıtları ve senaryo raporları (logs/).
Kalanlar: kayıtlı çevrimdışı klip (data/klipler/), gecikme test sesleri (data/gecikme/), ayarlar (.env).
"""

import argparse
from pathlib import Path

from .ayarlar import KOK


def silinecekler(kok: Path = KOK) -> list[Path]:
    data, logs = kok / "data", kok / "logs"
    dosyalar = [data / "hafiza.json", data / "hafiza.tmp", data / "senaryo_hafiza.json", data / "senaryo_hafiza.tmp"]
    if logs.exists():
        dosyalar += sorted(p for p in logs.iterdir() if p.is_file())
    return [p for p in dosyalar if p.exists()]


def temizle(kok: Path = KOK, sor: bool = True) -> int:
    dosyalar = silinecekler(kok)
    if not dosyalar:
        print("✨ Silinecek bir şey yok.")
        return 0
    print("Silinecek dosyalar:")
    for p in dosyalar:
        print(f"  - {p.relative_to(kok)}")
    if sor and input(f"\n{len(dosyalar)} dosya kalıcı olarak silinecek. Onaylamak için 'evet' yaz: ").strip().lower() != "evet":
        print("Vazgeçildi, hiçbir şey silinmedi.")
        return 0
    for p in dosyalar:
        p.unlink()
    print(f"🧹 {len(dosyalar)} dosya silindi.")
    return len(dosyalar)


def main() -> None:
    p = argparse.ArgumentParser(prog="nimbus.temizlik", description="Etkinlik sonrası ziyaretçi verisini sil")
    p.add_argument("--evet", action="store_true", help="Sormadan sil")
    temizle(sor=not p.parse_args().evet)


if __name__ == "__main__":
    main()
