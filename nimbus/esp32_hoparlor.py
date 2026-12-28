"""Hoparlör testi: Nimbus'un kayıtlı sesini ESP32'den durmadan çalar (internet ve kredi harcamaz).

    ./n esp32-ses            -> kayıtlı Nimbus sesi, Ctrl+C'ye kadar (ağız servosu da oynar)
    ./n esp32-ses --ton      -> düz ton: ağız servosu sabit durur. Cızırtı tonda yoksa ama konuşmada varsa sebep servo/güçtür

Çalarken amfinin kablolarını tek tek hafifçe oynat: hangisinde cızırtı değişiyorsa sorun ondadır.
"""

import argparse
import array
import asyncio
import math
from pathlib import Path

from .ayarlar import KOK, esp32_anahtari
from .esp32 import Esp32Kopru
from .ses import CIKIS_HIZI

DILIM = CIKIS_HIZI // 50 * 2  # 20 ms, 16-bit


def ton(sn: float = 2.0, hz: int = 440, genlik: int = 6000) -> bytes:
    """Başı ve sonu kusursuz birleşen düz ton (tam sayıda dalga)."""
    n = int(CIKIS_HIZI * sn)
    return array.array("h", (int(genlik * math.sin(2 * math.pi * hz * i / CIKIS_HIZI)) for i in range(n))).tobytes()


def kayitli_ses(klasor: Path = KOK / "data" / "klipler") -> tuple[bytes, str]:
    """En yeni klip; yoksa düz ton."""
    klipler = sorted(klasor.glob("*.pcm"), key=lambda p: p.stat().st_mtime, reverse=True) if klasor.exists() else []
    if not klipler:
        return ton(), "düz ton (kayıtlı klip yok; kaydetmek için: ./n klip)"
    veri = klipler[0].read_bytes()
    return veri[: len(veri) // 2 * 2], klipler[0].name


async def cal(kopru: Esp32Kopru, veri: bytes, sure: float | None = None) -> int:
    """Sesi ara vermeden döndürür. ESP32 koparsa bekler, bağlanınca devam eder. Çalınan tur sayısını döndürür."""
    akis, tur, bas = kopru.akis(), 0, asyncio.get_running_loop().time()
    while True:
        for i in range(0, len(veri), DILIM):
            if sure is not None and asyncio.get_running_loop().time() - bas > sure:
                return tur
            if not kopru.baglanti:
                print("⏳ ESP32 bekleniyor...", flush=True)
                while not kopru.baglanti:
                    await asyncio.sleep(0.1)
                kopru.durum("sohbet")
                print("🔊 Çalıyor. Kabloları tek tek oynat; durdurmak için Ctrl+C.", flush=True)
            await asyncio.to_thread(akis.write, veri[i:i + DILIM])
        tur += 1


async def calistir(veri: bytes) -> None:
    kopru = Esp32Kopru(esp32_anahtari())
    await kopru.baslat()
    try:
        await cal(kopru, veri)
    finally:
        kopru.akis().temizle()
        kopru.durum("uyku")
        await asyncio.sleep(0.2)
        await kopru.kapat()


def main() -> None:
    p = argparse.ArgumentParser(prog="n esp32-ses", description="ESP32 hoparlörünü durmadan çalarak dener")
    p.add_argument("--ton", action="store_true", help="konuşma yerine düz ton (ağız servosu sabit)")
    a = p.parse_args()
    veri, ad = (ton(), "düz ton") if a.ton else kayitli_ses()
    print(f"🔊 Hoparlör testi: {ad}")
    try:
        asyncio.run(calistir(veri))
    except KeyboardInterrupt:
        print("\n👋 Durduruldu.")


if __name__ == "__main__":
    main()
