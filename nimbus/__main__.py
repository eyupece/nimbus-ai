"""Komut satırı: python -m nimbus [seçenekler]"""

import argparse
import asyncio
from pathlib import Path

from .ayarlar import KOK, Ayarlar
from .govde import CokluGovde, KonsolGovde, SessizGovde
from .oturum import Oturum
from .persona import Persona
from .ses import cihazlari_listele, mikrofon_testi
from .web import WebGovde

ORNEK_SESLER = ["Charon", "Puck", "Kore", "Fenrir", "Aoede", "Leda", "Orus", "Zephyr"]


def main() -> None:
    p = argparse.ArgumentParser(prog="nimbus", description="Nimbus: buluttan objelere ruh üfler")
    p.add_argument("--persona", help="Persona YAML dosyası (varsayılan: .env NIMBUS_PERSONA ya da personas/nimbus.yaml)")
    p.add_argument("--ses", help=f"Persona'daki sesi geçersiz kıl. Örnekler: {', '.join(ORNEK_SESLER)}")
    p.add_argument("--mikrofon", help="Mikrofon numarası ya da isim parçası (.env: NIMBUS_MIKROFON)")
    p.add_argument("--yarim-dubleks", action="store_true", help="Nimbus konuşurken mikrofonu sustur")
    p.add_argument("--dil-ipucu", action="store_true", help="Modele persona dilini (tr-TR) açıkça bildir")
    p.add_argument("--govde", choices=["web", "konsol", "sessiz"], default="web",
                   help="web: tarayıcıda bulut yüz (varsayılan), konsol: sadece terminal")
    p.add_argument("--port", type=int, default=8765, help="Bulut yüz sunucusunun portu")
    p.add_argument("--tarayici-acma", action="store_true", help="Tarayıcıyı otomatik açma")
    p.add_argument("--cihazlar", action="store_true", help="Giriş cihazlarını listele ve çık")
    p.add_argument("--mikrofon-testi", action="store_true", help="API'siz mikrofon seviyesi testi")
    p.add_argument("--ses-dinle", nargs="?", const="", metavar="SESLER",
                   help="Sesleri art arda dinle: boş = önerilenler, 'hepsi' ya da 'Puck,Fenrir'")
    p.add_argument("--cumle", help="--ses-dinle ile okunacak cümle")
    p.add_argument("--kamera", nargs="?", const=0, type=int, metavar="INDEKS",
                   help="Kamerayla çalıştır (görme). Varsayılan kamera 0. .env: NIMBUS_KAMERA")
    p.add_argument("--sunum", action="store_true",
                   help="Sunum modu: 'sonraki slayt' gibi komutlarla ön plandaki pencereye ok tuşu gönderir")
    p.add_argument("--kamera-testi", nargs="?", const=0, type=int, metavar="INDEKS", help="Kamera çalışıyor mu")
    p.add_argument("--esp32", action="store_true",
                   help="ESP32 bedeniyle çalış: mikrofon/hoparlör/servo ESP32'de (.env: NIMBUS_ESP32=1)")
    p.add_argument("--esp32-sanal", action="store_true",
                   help="Donanım olmadan ESP32 yolunu dene: bu bilgisayarın mikrofonu/hoparlörü ağ üzerinden")
    p.add_argument("--pc-mikrofon", action="store_true",
                   help="ESP32 modunda bu bilgisayarın mikrofonunu kullan (ESP32'nin mikrofonu yokken); ses yine ESP32'den")
    p.add_argument("--tam-dubleks", action="store_true",
                   help="ESP32'de de Nimbus konuşurken mikrofonu açık tut (yankı yoksa)")
    p.add_argument("--hafiza", action="store_true", help="Nimbus'un hatırladığı kişileri listele")
    p.add_argument("--unut", metavar="AD", help="Bir kişiyi hafızadan tamamen sil")
    a = p.parse_args()
    if a.pc_mikrofon and a.esp32_sanal:
        p.error("--pc-mikrofon ile --esp32-sanal birlikte kullanılmaz (sanal modda mikrofon zaten bu bilgisayarın)")

    ayarlar = Ayarlar.yukle()
    if a.mikrofon:
        ayarlar.mikrofon = a.mikrofon

    if a.cihazlar:
        return cihazlari_listele()
    if a.mikrofon_testi:
        return mikrofon_testi(ayarlar.mikrofon)
    if a.kamera_testi is not None:
        from .kamera import kamera_testi
        return kamera_testi(a.kamera_testi)
    if a.hafiza or a.unut:
        from .hafiza import hafizayi_listele, kisiyi_unut
        return kisiyi_unut(a.unut) if a.unut else hafizayi_listele()
    if a.ses_dinle is not None:
        from .ses_dinle import ses_dinle
        return ses_dinle(a.ses_dinle, a.cumle)

    persona = Persona.yukle(Path(a.persona) if a.persona else ayarlar.persona)
    if a.ses:
        persona.ses = a.ses

    if a.govde == "web":
        govde = WebGovde(port=a.port, tarayici_ac=not a.tarayici_acma, konsol=KonsolGovde())
    elif a.govde == "konsol":
        govde = KonsolGovde()
    else:
        govde = SessizGovde()
    esp32 = None
    yarim_dubleks = a.yarim_dubleks
    if a.esp32 or a.esp32_sanal or ayarlar.esp32:
        from .ayarlar import esp32_anahtari
        from .esp32 import Esp32Kopru

        esp32 = Esp32Kopru(esp32_anahtari(), duyuru=not a.esp32_sanal)
        govde = CokluGovde(govde, esp32)
        # Hoparlör ve mikrofon aynı küçük kutuda: Nimbus kendi sesini duymasın (söz kesmek için dokun)
        yarim_dubleks = not a.tam_dubleks
        if a.esp32_sanal:
            from .esp32_sanal import sanal_esp32_baslat
            sanal_esp32_baslat(esp32, ayarlar.mikrofon)
    kamera_indeksi = a.kamera if a.kamera is not None else ayarlar.kamera
    kamera = None
    if kamera_indeksi is not None:
        from .kamera import Kamera
        kamera = Kamera(kamera_indeksi)
    oturum = Oturum(ayarlar, persona, govde, yarim_dubleks=yarim_dubleks, dil_ipucu=a.dil_ipucu, kamera=kamera,
                    sunum=a.sunum, esp32=esp32, pc_mikrofon=a.pc_mikrofon)
    if esp32:
        esp32.dokunma = oturum.dokunuldu
        print("🤖 ESP32 modu: Nimbus konuşurken mikrofon kapalı; sözünü kesmek için dokun ya da 'k' yaz.")
    if a.sunum:
        print("🖥  Sunum modu: slayt komutları ön plandaki pencereye ok tuşu gönderir (sunumu öne al).")
    try:
        asyncio.run(oturum.calistir())
    except KeyboardInterrupt:
        pass
    finally:
        oturum.ozet_yaz()
        print("\n👋 Görüşürüz.")
        try:
            oturum.kapat()
        except KeyboardInterrupt:
            pass  # kapanırken tekrar Ctrl+C'ye basıldı; iş parçacıkları zaten arka planda (daemon)


if __name__ == "__main__":
    main()
