"""Durmadan çalan hoparlör testi (donanımsız)."""

import array
import asyncio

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


def _mikte(sn, genlik=3000, gurultu=20, bosluk=(), cizirti=0):
    """Hoparlör tonunun mikrofonda duyulan hali."""
    import math
    import random
    r = random.Random(3)
    return array.array("h", (int((0 if any(a <= i / 16000 < b for a, b in bosluk) else genlik)
                                 * math.sin(2 * math.pi * 500 * i / 16000 + 1) + r.gauss(0, gurultu + cizirti))
                             for i in range(int(sn * 16000)))).tobytes()


def test_olcum_temiz_kablo_ve_agi_ayirir():
    sessiz = _mikte(1, genlik=0)
    assert "✅" in H.olcum_yorumu(H.olcum(sessiz, _mikte(3), 0, -50))
    kopuk = _mikte(3, bosluk=[(1.0, 1.3), (2.0, 2.2)])
    assert "🔌" in H.olcum_yorumu(H.olcum(sessiz, kopuk, 0, -50))
    ag = H.olcum_yorumu(H.olcum(sessiz, kopuk, 3, -80))
    assert "📶" in ag and "🔌" not in ag
    assert "⚡" in H.olcum_yorumu(H.olcum(sessiz, _mikte(3, cizirti=900), 0, -50))
    assert "yaklaştır" in H.olcum_yorumu(H.olcum(sessiz, sessiz, 0, -50))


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
