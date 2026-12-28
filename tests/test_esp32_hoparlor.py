"""Durmadan çalan hoparlör testi (donanımsız)."""

import array
import asyncio
import math
import random

from websockets.asyncio.client import connect

from nimbus import esp32_hoparlor as H


def test_ton_dongude_kusursuz_birlesir():
    x = array.array("h", H.ton(0.5))
    assert max(map(abs, x)) <= 6000 and abs(x[0] - x[-1]) < 800  # birleşme yerinde çıt yok


def test_kayitli_ses_en_yeni_klip_ya_da_ton(tmp_path):
    assert "düz ton" in H.kayitli_ses(tmp_path / "yok")[1]
    (tmp_path / "a.pcm").write_bytes(b"\x01\x00" * 10 + b"\x01")
    assert H.kayitli_ses(tmp_path) == (b"\x01\x00" * 10, "a.pcm")


def test_ses_durmadan_doner():
    veri = b"\x05\x00" * 2400  # 0,1 sn

    async def senaryo():
        kopru = H.Esp32Kopru("gizli", port=0, duyuru=False)
        await kopru.baslat()
        gelen = bytearray()

        async def kart():
            async with connect(f"ws://127.0.0.1:{kopru.port}/esp32?anahtar=gizli") as ws:
                async for m in ws:
                    if isinstance(m, bytes):
                        gelen.extend(m)

        k = asyncio.create_task(kart())
        try:
            tur = await H.cal(kopru, veri, sure=1.0)
        finally:
            k.cancel()
            await kopru.kapat()
        return tur, bytes(gelen)

    tur, gelen = asyncio.run(senaryo())
    assert tur >= 6 and len(gelen) > 5 * len(veri) and set(array.array("h", gelen[: len(gelen) // 2 * 2])) == {5}


def _mikte(bosluk=(), cizirti=None, genlik=1.0):
    """Ölçüm programının mikrofonda duyulan hali (16 kHz). cizirti: bölüm adı -> gürültü."""
    r = random.Random(3)
    x = [r.gauss(0, 20) for _ in range(16000 // 2)]  # ses 0,5 sn sonra başlar
    sureler = [("ton", 8, 8000), ("yuksek", 4, 16000), ("agiz", 7.8, 8000)]
    for ad, sn, g in sureler:
        for i in range(int(sn * 16000)):
            t = i / 16000
            acik = 0 if ad == "ton" and any(a <= t < b for a, b in bosluk) else 1
            if ad == "agiz" and int(t / 0.3 + 1e-9) % 2:
                acik = 1 / 16
            x.append(genlik * acik * g * math.sin(2 * math.pi * 500 * t + 1) + r.gauss(0, 20 + (cizirti or {}).get(ad, 0)))
    veri = array.array("h", (max(-32768, min(32767, int(v))) for v in x)).tobytes()
    return veri[:16000], veri, [(ad, sn) for ad, sn, _ in sureler]


def test_olcum_temiz_kablo_ve_agi_ayirir():
    def yorum(bosalma=0, donma_ms=60, **k):
        return H.olcum_yorumu(H.olcum(*_mikte(**k), bosalma=bosalma, donma_ms=donma_ms, rssi=-37))

    assert "✅" in yorum()
    kopuk = [(3.0, 3.3)]
    assert "🔌" in yorum(bosluk=kopuk)
    # 28.12 kaydı: ses ağ yüzünden koptu; araç yanlışlıkla kabloyu da suçlamıştı
    ag = yorum(bosluk=kopuk, bosalma=1)
    assert "📶" in ag and "🔌" not in ag and "⚡" not in ag
    assert "📶" in yorum(bosluk=kopuk, donma_ms=324) and "🔌" not in yorum(bosluk=kopuk, donma_ms=324)
    assert "Düz tonda" in yorum(cizirti={"ton": 1500, "agiz": 1500})
    assert "servo" in yorum(cizirti={"agiz": 1500})
    assert "Yüksek seste" in yorum(cizirti={"yuksek": 3000})
    assert "yaklaştır" in yorum(genlik=0.0)


def test_rapor_olayi_saklanir():
    async def senaryo():
        kopru = H.Esp32Kopru("gizli", port=0, duyuru=False)
        await kopru.baslat()
        try:
            async with connect(f"ws://127.0.0.1:{kopru.port}/esp32?anahtar=gizli") as ws:
                await ws.send('{"tip":"rapor","bosalma":4,"dolu":0,"rssi":-61}')
                await asyncio.sleep(0.2)
                return kopru.rapor
        finally:
            await kopru.kapat()

    assert asyncio.run(senaryo())["bosalma"] == 4
