"""Hoparlör testi: Nimbus'un kayıtlı sesini ESP32'den durmadan çalar (internet ve kredi harcamaz).

    ./n esp32-ses            -> kayıtlı Nimbus sesi, Ctrl+C'ye kadar (ağız servosu da oynar)
    ./n esp32-ses --olc      -> ~30 sn: Nimbus kendi hoparlörünü kendi mikrofonuyla dinler, sorunun yerini söyler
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
OLC_SESSIZ = 2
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


def olc_programi() -> list[tuple[str, bytes]]:
    """Ölçümde sırayla çalan sesler."""
    ac_kapa = (ton(0.3, OLC_HZ, 8000) + ton(0.3, OLC_HZ, 500)) * 13  # ağız servosu sürekli açılıp kapanır
    return [("ton", ton(8, OLC_HZ, 8000)), ("yuksek", ton(4, OLC_HZ, 16000)), ("agiz", ac_kapa),
            ("konusma", kayitli_ses()[0])]


def _orta(d: list[float]) -> float:
    return sorted(d)[len(d) // 2] if d else 0.0


def bolum_olc(p: list[tuple[float, float]], zemin: float) -> dict:
    """Bir bölümün kesinti ve cızırtısı. Sesin açılıp kapandığı anlar cızırtı sayılmaz."""
    ust = _orta(sorted((g for g, _ in p), reverse=True)[: max(len(p) // 3, 1)])
    sabit = [c for i, (g, c) in enumerate(p)
             if g > 0.6 * ust and all(abs(k - g) < 0.15 * g for k, _ in p[max(i - 2, 0):i + 3])]
    return {"ses": round(ust), "kesinti_ms": 20 * sum(g < 0.4 * ust for g, _ in p),
            "cizirti": round(100 * max(_orta(sabit) - zemin, 0) / (ust or 1), 1),
            "citirti": sum(c > max(0.08 * ust, 4 * zemin) for c in sabit)}


def olcum(sessiz: bytes, calan: bytes, sureler: list[tuple[str, float]], bosalma: int = 0, donma_ms: int = 0,
          rssi: int | None = None) -> dict:
    zemin = _orta([math.hypot(g / math.sqrt(2), c) for g, c in pencereler(sessiz)])
    p = pencereler(calan)
    esik = max(5 * zemin, 100)
    bas = next((i for i, (g, _) in enumerate(p) if g > esik), 0)  # tonun mikrofona ilk düştüğü an
    sonuc: dict = {"zemin": round(zemin), "bosalma": bosalma, "donma_ms": donma_ms, "rssi": rssi}
    for ad, sn in sureler:
        son = bas + int(sn * 50)
        if ad != "konusma":  # konuşma sadece kayda girer
            sonuc[ad] = bolum_olc(p[bas + 20:son - 20], zemin)
        bas = son
    return sonuc


def olcum_yorumu(o: dict) -> str:
    ton_, yuksek, agiz = o["ton"], o["yuksek"], o["agiz"]
    if ton_["ses"] < 3 * max(o["zemin"], 30):
        return "⚠️  Mikrofon tonu yeterince duymuyor: hoparlörü mikrofona yaklaştır (30 cm), ortam sessiz olsun."
    satir = []
    kesinti = ton_["kesinti_ms"] + yuksek["kesinti_ms"]
    if o["bosalma"] or (kesinti > 40 and o["donma_ms"] > 250):
        satir.append(f"📶 Wi-Fi: ses zamanında gelmedi, {kesinti} ms koptu (en uzun donma {o['donma_ms']} ms, "
                     f"sinyal {o['rssi']} dBm). Kesilme ağdan.")
    elif kesinti > 40:
        satir.append(f"🔌 Ses {kesinti} ms koptu ama ağ düzgündü: amfi kabloları ya da vidalı uç.")

    def kotu(b: dict) -> bool:
        return b["cizirti"] > 5 or b["citirti"] > 3

    if kotu(ton_):
        satir.append("⚡ Düz tonda bile cızırtı var: amfi kabloları, vidalı uç ya da amfi.")
    elif kotu(agiz):
        satir.append("⚡ Cızırtı ağız oynarken başlıyor: servo 5V'u düşürüyor (güç).")
    if kotu(yuksek) and not kotu(ton_):
        satir.append("⚡ Yüksek seste cızırdıyor: ses seviyesi, güç ya da vidalı uç.")
    return "\n".join(satir) or "✅ Temiz: kesinti yok; düz tonda, yüksek seste ve ağız oynarken cızırtı yok."


async def olc() -> dict:
    kopru = Esp32Kopru(esp32_anahtari())
    await kopru.baslat()
    try:
        print("⏳ ESP32 bekleniyor... Ortam sessiz olsun, hoparlör ile mikrofon arası 20-50 cm.", flush=True)
        while not kopru.baglanti:
            await asyncio.sleep(0.1)
        await asyncio.sleep(2)
        dongu = asyncio.get_running_loop()

        async def dinle(sn: float) -> tuple[bytes, float]:
            """Ses ve iki mikrofon paketi arasındaki en uzun bekleme (ağ donması)."""
            while not kopru._mikrofon.empty():
                kopru._mikrofon.get_nowait()
            veri, bas, onceki, donma = bytearray(), dongu.time(), dongu.time(), 0.0
            while dongu.time() - bas < sn:
                try:
                    veri += await asyncio.wait_for(kopru._mikrofon.get(), timeout=0.1)
                except asyncio.TimeoutError:
                    continue
                donma, onceki = max(donma, dongu.time() - onceki), dongu.time()
            return bytes(veri), max(donma, dongu.time() - onceki)

        print(f"🤫 {OLC_SESSIZ} sn sessizlik", flush=True)
        sessiz, _ = await dinle(OLC_SESSIZ)
        program = olc_programi()
        sureler = [(ad, len(v) / 2 / CIKIS_HIZI) for ad, v in program]
        toplam = sum(sn for _, sn in sureler)
        akis, veri = kopru.akis(), b"".join(v for _, v in program)

        def hepsini_cal() -> None:
            for i in range(0, len(veri), DILIM):
                akis.write(veri[i:i + DILIM])

        kopru.rapor = {}
        kopru.durum("sohbet")
        print(f"🔊 {toplam:.0f} sn: düz ton, yüksek ton, ağız oynatan ton, konuşma", flush=True)
        # Bitişteki boşalma sayılmasın diye sayaç son ses çalarken okunur
        dinleme = asyncio.create_task(dinle(toplam + 1))
        calma = asyncio.create_task(asyncio.to_thread(hepsini_cal))
        while not kopru.rapor and not calma.done():
            await asyncio.sleep(0.02)
        ilk = kopru.rapor.get("bosalma", 0)  # sayaç kart açıldığından beri toplar: ilk rapor başlangıç sayılır
        await calma
        bosalma, rssi = kopru.rapor.get("bosalma", 0) - ilk, kopru.rapor.get("rssi")
        calan, donma = await dinleme
        kopru.durum("uyku")
        await asyncio.sleep(0.2)
        if not kopru.rapor:
            print("⚠️  ESP32 yazılımı eski (0.1.2 gerekli): ./n esp32-yukle. Ağ kesintisi sayılamadı.")
        return olcum(sessiz, calan, sureler, bosalma, round(donma * 1000), rssi) | {"_ses": sessiz + calan}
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
        print("📊 " + json.dumps(o, ensure_ascii=False).replace('"', ""))
        return print(olcum_yorumu(o))
    veri, ad = (ton(), "düz ton") if a.ton else kayitli_ses()
    print(f"🔊 Hoparlör testi: {ad}")
    try:
        asyncio.run(calistir(veri))
    except KeyboardInterrupt:
        print("\n👋 Durduruldu.")


if __name__ == "__main__":
    main()
