"""Hoparlör testi: Nimbus'un kayıtlı sesini ESP32'den durmadan çalar (internet ve kredi harcamaz).

    ./n esp32-ses            -> kayıtlı Nimbus sesi, Ctrl+C'ye kadar (ağız servosu da oynar)
    ./n esp32-ses --olc      -> 15 sn: Nimbus kendi hoparlörünü kendi mikrofonuyla dinler, sorunun yerini söyler
    ./n esp32-ses --ton      -> düz ton: ağız servosu sabit durur. Cızırtı tonda yoksa ama konuşmada varsa sebep servo/güçtür

Çalarken amfinin kablolarını tek tek hafifçe oynat: hangisinde cızırtı değişiyorsa sorun ondadır.
"""

import argparse
import array
import asyncio
import json
import math
import wave
from pathlib import Path

from .ayarlar import KOK, esp32_anahtari
from .esp32 import Esp32Kopru
from .ses import CIKIS_HIZI, GIRIS_HIZI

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


OLC_HZ = 500  # 20 ms'de tam 10 dalga: hesap temiz
OLC_SESSIZ, OLC_SN = 2, 12
OLC_DOSYA = KOK / "data" / "hop-test.wav"


def pencereler(veri: bytes) -> list[tuple[float, float]]:
    """20 ms'lik parçalar: (tonun genliği, tondan ve katlarından arta kalan ses = cızırtı)."""
    x = array.array("h", veri[: len(veri) // 2 * 2])
    n = GIRIS_HIZI // 50
    tablo = [([math.cos(2 * math.pi * OLC_HZ * k * i / GIRIS_HIZI) for i in range(n)],
              [math.sin(2 * math.pi * OLC_HZ * k * i / GIRIS_HIZI) for i in range(n)]) for k in range(1, 9)]
    sonuc = []
    for b in range(0, len(x) - n + 1, n):
        p = x[b:b + n]
        ort = sum(p) / n
        guc = sum((v - ort) ** 2 for v in p) / n
        genlik = 0.0
        for k, (c, s) in enumerate(tablo):
            a, d = 2 * sum(map(float.__mul__, map(float, p), c)) / n, 2 * sum(map(float.__mul__, map(float, p), s)) / n
            guc -= (a * a + d * d) / 2
            if k == 0:
                genlik = math.hypot(a, d)
        sonuc.append((genlik, math.sqrt(max(guc, 0.0))))
    return sonuc


def olcum(sessiz: bytes, calan: bytes, bosalma: int, rssi: int | None) -> dict:
    orta = lambda d: sorted(d)[len(d) // 2] if d else 0.0  # noqa: E731
    zemin = orta([math.hypot(g / math.sqrt(2), c) for g, c in pencereler(sessiz)])
    p = pencereler(calan)
    ton_g = orta([g for g, _ in p])
    kalan = [c for _, c in p]
    return {
        "ton": round(ton_g), "zemin": round(zemin),
        "kesinti": sum(g < 0.4 * ton_g for g, _ in p),              # 20 ms'lik parça sayısı
        "cizirti": round(100 * max(orta(kalan) - zemin, 0) / (ton_g or 1), 1),   # sürekli cızırtı, tona göre %
        "citirti": sum(c > 4 * max(orta(kalan), zemin, 1) for c in kalan),       # ani çıtırtı olan parça sayısı
        "bosalma": bosalma, "rssi": rssi,
    }


def olcum_yorumu(o: dict) -> str:
    if o["ton"] < 3 * max(o["zemin"], 30):
        return "⚠️  Mikrofon tonu yeterince duymuyor: hoparlörü mikrofona yaklaştır (30 cm), ortam sessiz olsun."
    satir = []
    if o["bosalma"] > 0:
        satir.append(f"📶 Wi-Fi: ses {o['bosalma']} kez zamanında gelmedi (sinyal {o['rssi']} dBm). Kesilme ağdan.")
    if o["kesinti"] > 3 * o["bosalma"] * 5 + 2:
        satir.append(f"🔌 Ses {o['kesinti'] * 20} ms koptu ve bunun çoğu ağdan değil: amfi kabloları, güç ya da vidalı uç.")
    if o["cizirti"] > 15 or o["citirti"] > 5:
        satir.append(f"⚡ Cızırtı var (sürekli %{o['cizirti']}, çıtırtı {o['citirti']}): kablo, güç ya da amfi.")
    return "\n".join(satir) or "✅ Ton temiz: kesinti ve cızırtı yok. Konuşmada cızırtı varsa sebep servo (güç)."


async def olc() -> dict:
    kopru = Esp32Kopru(esp32_anahtari())
    await kopru.baslat()
    try:
        print("⏳ ESP32 bekleniyor... Ortam sessiz olsun, hoparlör ile mikrofon arası 20-50 cm.", flush=True)
        while not kopru.baglanti:
            await asyncio.sleep(0.1)
        await asyncio.sleep(2)
        mik = kopru.mikrofon()

        async def dinle(sn: float) -> bytes:
            while not kopru._mikrofon.empty():
                kopru._mikrofon.get_nowait()
            veri = bytearray()
            while len(veri) < sn * GIRIS_HIZI * 2:
                veri += await mik.oku()
            return bytes(veri)

        print(f"🤫 {OLC_SESSIZ} sn sessizlik", flush=True)
        sessiz = await dinle(OLC_SESSIZ)
        kopru.durum("sohbet")
        calan_gorev = asyncio.create_task(cal(kopru, ton(hz=OLC_HZ, genlik=8000), sure=OLC_SN + 3))
        print(f"🔊 {OLC_SN} sn ton", flush=True)
        await asyncio.sleep(1.5)
        ilk = kopru.rapor.get("bosalma", 0)
        calan = await dinle(OLC_SN)
        son, rssi = kopru.rapor.get("bosalma", 0), kopru.rapor.get("rssi")
        calan_gorev.cancel()
        kopru.akis().temizle()
        kopru.durum("uyku")
        await asyncio.sleep(0.2)
        if not kopru.rapor:
            print("⚠️  ESP32 yazılımı eski (0.1.2 gerekli): ./n esp32-yukle. Ağ kesintisi sayılamadı.")
        return olcum(sessiz, calan, son - ilk, rssi) | {"_ses": sessiz + calan}
    finally:
        await kopru.kapat()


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
    p.add_argument("--olc", action="store_true", help="tonu Nimbus'un mikrofonuyla dinleyip sorunun yerini söyle")
    a = p.parse_args()
    if a.olc:
        o = asyncio.run(olc())
        OLC_DOSYA.parent.mkdir(exist_ok=True)
        with wave.open(str(OLC_DOSYA), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(GIRIS_HIZI)
            w.writeframes(o.pop("_ses"))
        OLC_DOSYA.with_suffix(".json").write_text(json.dumps(o), encoding="utf-8")
        print("📊 " + " · ".join(f"{k} {v}" for k, v in o.items()))
        return print(olcum_yorumu(o))
    veri, ad = (ton(), "düz ton") if a.ton else kayitli_ses()
    print(f"🔊 Hoparlör testi: {ad}")
    try:
        asyncio.run(calistir(veri))
    except KeyboardInterrupt:
        print("\n👋 Durduruldu.")


if __name__ == "__main__":
    main()
