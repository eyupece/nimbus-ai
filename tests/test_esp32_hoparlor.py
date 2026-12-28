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
