"""ESP32 mikrofon testi: 10 saniye dinler, kaydeder ve sesin temiz mi parazit mi olduğunu söyler.

    ./n esp32-mik            -> data/mik-test.wav (her seferinde üstüne yazılır, git'e girmez)

İlk 5 saniye sus, sonraki 5 saniye mikrofona konuş.
"""

import array
import asyncio
import math
import sys
import time
import wave

from .ayarlar import KOK, esp32_anahtari
from .esp32 import Esp32Kopru
from .ses import GIRIS_HIZI, rms

DOSYA = KOK / "data" / "mik-test.wav"
YARI_SN = 5


def incele(veri: bytes) -> dict:
    """Kaydın iki yarısı (sus / konuş) ve parazit belirtileri."""
    x = array.array("h", veri[: len(veri) // 2 * 2])
    if not x:
        return {}
    yari = len(x) // 2
    ort = sum(x) / len(x)

    def parcalar(d):  # 100 ms'lik şiddetler, DC çıkarılmış
        n = GIRIS_HIZI // 10
        return sorted(math.sqrt(sum((v - ort) ** 2 for v in d[i:i + n]) / n) for i in range(0, len(d) - n + 1, n))

    sus, konus = parcalar(x[:yari]), parcalar(x[yari:])
    enerji = sum((v - ort) ** 2 for v in x) or 1
    fark = sum((b - a) ** 2 for a, b in zip(x, x[1:]))
    return {
        "sus": sus[len(sus) // 2] if sus else 0,
        "konus": konus[int(len(konus) * 0.8)] if konus else 0,
        "dc": ort,
        "kirpma": 100 * sum(abs(v) >= 32700 for v in x) / len(x),
        # komşu örnek farkı: konuşmada küçük (<0.6), rastgele parazitte ~2
        "hisirti": fark / enerji,
        "sifir": 100 * sum(v == 0 for v in x) / len(x),
    }


def yorum(s: dict) -> str:
    if not s or s["sifir"] > 95:
        return "❌ Hiç ses yok: VDD, GND ve SD kablolarına bak."
    if s["hisirti"] > 1.2 or s["kirpma"] > 5:
        return "❌ Parazit: gerçek ses değil. SCK (4), WS (5), SD (6) ve L/R kablolarına bak."
    if s["konus"] < 1.8 * s["sus"]:
        return "⚠️  Konuşma ile sessizlik arasında fark az: daha yakından konuş ya da ortam gürültülü."
    return "✅ Mikrofon çalışıyor."


async def kaydet() -> bytes:
    kopru = Esp32Kopru(esp32_anahtari())
    await kopru.baslat()
    try:
        bas = time.monotonic()
        while not kopru.baglanti:
            if time.monotonic() - bas > 60:
                sys.exit("❌ ESP32 60 saniyede bağlanmadı. Hotspot açık mı, bilgisayar aynı ağda mı?")
            await asyncio.sleep(0.1)
        await asyncio.sleep(1)
        mik, veri = kopru.mikrofon(), bytearray()
        while not kopru._mikrofon.empty():
            kopru._mikrofon.get_nowait()
        for ad in ("🤫 SUS", "🗣  KONUŞ"):
            print(f"{ad} ({YARI_SN} saniye)", flush=True)
            hedef = len(veri) + YARI_SN * GIRIS_HIZI * 2
            while len(veri) < hedef:
                veri += await mik.oku()
        return bytes(veri)
    finally:
        await kopru.kapat()


def main() -> None:
    print("🎙  ESP32 mikrofon testi. Işık maviye dönünce başlar: önce 5 sn sus, sonra 5 sn konuş.")
    veri = asyncio.run(kaydet())
    DOSYA.parent.mkdir(exist_ok=True)
    with wave.open(str(DOSYA), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(GIRIS_HIZI)
        w.writeframes(veri)
    s = incele(veri)
    print("📊 " + " · ".join(f"{k} {v:.2f}" if k == "hisirti" else f"{k} {v:.0f}" for k, v in s.items()))
    print(yorum(s))
    print(f"💾 Kayıt: {DOSYA.relative_to(KOK)} (rms {rms(veri):.0f}); sadece bu bilgisayarda kalır.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 İptal edildi.")
