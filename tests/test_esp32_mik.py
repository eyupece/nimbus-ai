"""ESP32 mikrofon testi: temiz ses, parazit ve sessizlik ayırt ediliyor mu (donanımsız)."""

import array
import asyncio
import math
import random

from websockets.asyncio.client import connect

from nimbus import esp32_mik as M


def _ses(genlikler, hz=220):
    return array.array("h", (int(g * math.sin(2 * math.pi * hz * i / 16000)) for i, g in enumerate(genlikler))).tobytes()


def test_yorum_temiz_parazit_ve_bos():
    temiz = _ses([60] * 80000 + [6000] * 80000)
    assert "✅" in M.yorum(M.incele(temiz))
    r = random.Random(1)
    parazit = array.array("h", (r.randint(-20000, 20000) for _ in range(160000))).tobytes()
    assert "Parazit" in M.yorum(M.incele(parazit))
    assert "Hiç ses yok" in M.yorum(M.incele(bytes(320000)))
    assert "fark az" in M.yorum(M.incele(_ses([3000] * 160000)))


def test_kaydet_esp32den_gelen_sesi_alir(monkeypatch):
    gercek = M.Esp32Kopru
    kopru = gercek("gizli", port=0, duyuru=False)
    monkeypatch.setattr(M, "Esp32Kopru", lambda anahtar: kopru)
    monkeypatch.setattr(M, "esp32_anahtari", lambda: "gizli")
    monkeypatch.setattr(M, "YARI_SN", 0.2)

    async def senaryo():
        async def kart():
            while not kopru.port:
                await asyncio.sleep(0.02)
            async with connect(f"ws://127.0.0.1:{kopru.port}/esp32?anahtar=gizli") as ws:
                while True:
                    await ws.send(b"\x07\x00" * 512)
                    await asyncio.sleep(0.032)

        k = asyncio.create_task(kart())
        try:
            return await asyncio.wait_for(M.kaydet(), 10)
        finally:
            k.cancel()

    veri = asyncio.run(senaryo())
    assert len(veri) >= 2 * 0.2 * 16000 * 2 and set(array.array("h", veri)) <= {0, 7}
