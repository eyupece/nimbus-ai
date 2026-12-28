"""Durum makinesi ve konuşma akışı (sahte Gemini Live ile)."""

import asyncio
import json

from conftest import KOK, arac, icerik, operator, ses
from google.genai import types


def tanitim(metin="Selam, ben Nimbus. Adın ne?"):
    return [ses(), icerik(output_transcription=types.Transcription(text=metin)), icerik(turn_complete=True)]


def test_uyandir_karsila_vedalas(ortam):
    o, istemci, govde, _ = ortam([[tanitim(), tanitim("Hadi bay.")]])
    asyncio.run(operator(o, ["", "v", "q"]))
    assert govde.durumlar() == ["uyku", "karsilama", "sohbet", "veda", "uyku"]
    live = istemci.liveler[0]
    assert "[Sahne yönetimi]" in live.gonderilen_metinler[0] and "geldi" in live.gonderilen_metinler[0]
    assert len(live.gonderilen_metinler) == 2  # karşılama + veda


def test_model_kendi_vedalasir(ortam):
    tur = [ses(), icerik(output_transcription=types.Transcription(text="Görüşürüz!")),
           arac(("uykuya_don", {})), icerik(turn_complete=True)]
    o, istemci, govde, _ = ortam([[tur]])
    asyncio.run(operator(o, ["", "q"], bekle=0.4))
    assert govde.durumlar()[-2:] == ["veda", "uyku"]
    assert istemci.liveler[0].arac_yanitlari[0].scheduling == types.FunctionResponseScheduling.SILENT


def test_model_konusmadan_vedalasirsa_veda_soyletilir(ortam):
    sessiz_veda = [arac(("uykuya_don", {})), icerik(turn_complete=True)]
    o, istemci, govde, _ = ortam([[sessiz_veda, tanitim("Hadi bay, bulutlara dönüyorum.")]])
    asyncio.run(operator(o, ["", "q"], bekle=0.5))
    live = istemci.liveler[0]
    assert len(live.gonderilen_metinler) == 2 and o.persona.veda in live.gonderilen_metinler[1]
    assert govde.durumlar()[-2:] == ["veda", "uyku"]
    assert ("nimbus", "Hadi bay, bulutlara dönüyorum.") in o.konusma_metni


def test_sifirla_hemen_uyutur(ortam):
    o, _, govde, _ = ortam([[tanitim()]])
    asyncio.run(operator(o, ["", "s", "q"]))
    assert govde.durumlar()[-1] == "uyku" and "veda" not in govde.durumlar()


def test_her_kisi_icin_yeni_baglanti(ortam):
    o, istemci, _, _ = ortam([[tanitim()], [tanitim()]])
    asyncio.run(operator(o, ["", "s", "", "s", "q"]))
    assert len(istemci.liveler) == 2


def test_talimat_icerigi(ortam):
    o, istemci, _, _ = ortam([[tanitim()]])
    asyncio.run(operator(o, ["", "s", "q"]))
    c = istemci.configler[0]
    for parca in ("Senin adın Nimbus", "[Sahne yönetimi]", "kisiyi_tani", "Şu an"):
        assert parca in c.system_instruction
    adlar = [fd.name for t in c.tools if t.function_declarations for fd in t.function_declarations]
    assert {"kisiyi_tani", "uykuya_don"} <= set(adlar)
    assert any(t.google_search for t in c.tools)


def test_arama_desteklenmezse_aramasiz_baglanir(ortam):
    hata = lambda c: RuntimeError("1007 google_search yok") if any(t.google_search for t in c.tools) else None
    o, istemci, govde, _ = ortam([[tanitim()]], baglanti_hatasi=hata)
    asyncio.run(operator(o, ["", "s", "q"]))
    assert len(istemci.configler) == 2 and not any(t.google_search for t in istemci.configler[1].tools)
    assert "sohbet" in govde.durumlar()
    assert govde.durumlar().count("uyku") == 2  # başlangıç + konuşma sonu; tekrar denemede araya uyku girmez
    assert o.arama_acik == o.a.arama  # bir sonraki ziyaretçide arama yeniden denenir


def test_soz_kesilince_metin_duyulan_kisma_kadar(ortam):
    uzun = "Bir iki üç dört beş altı yedi sekiz dokuz on on bir on iki on üç on dört on beş."
    tur = [icerik(output_transcription=types.Transcription(text=uzun)), ses(2.0), icerik(interrupted=True),
           icerik(turn_complete=True)]
    o, _, _, _ = ortam([[tur]])
    asyncio.run(operator(o, ["", "s", "q"], bekle=0.05))
    yazilan = [m for k, m in o.konusma_metni if k == "nimbus"]
    assert yazilan and yazilan[0].endswith("…") and len(yazilan[0]) < len(uzun)


def test_hafiza_tanisma_ve_tekrar_gelis(ortam):
    tanisma = [icerik(input_transcription=types.Transcription(text="Ben Eyüp, Konyalıyım.")), ses(),
               arac(("kisiyi_tani", {"ad": "Eyüp"})),
               icerik(output_transcription=types.Transcription(text="Memnun oldum Eyüp.")), icerik(turn_complete=True)]
    o, istemci, _, dosya = ortam([[tanisma, tanitim("Bay.")], [tanisma, tanitim("Bay.")]],
                                not_cevabi=["Konyalı."])
    asyncio.run(operator(o, ["", "v", "", "v", "q"], bekle=0.4, zaman_asimi=20))
    ilk = istemci.liveler[0].arac_yanitlari[0]
    ikinci = istemci.liveler[1].arac_yanitlari[0]
    assert ilk.scheduling is None  # BLOCKING: model sonucu bekleyip tek seferde konuşur
    assert ilk.response["taniyor_musun"] is False
    assert ikinci.response["taniyor_musun"] is True and "Konyalı." in ikinci.response["bildiklerin"]
    kayit = json.loads(dosya.read_text(encoding="utf-8"))["kisiler"]["eyüp"]
    assert kayit["gorusme_sayisi"] == 2


def test_kisi_susunca_aninda_dinledim_tepkisi(ortam):
    import time
    import types as pytypes

    o, _, govde, _ = ortam([])
    o.hoparlor = pytypes.SimpleNamespace(konusuyor_bitis=0.0)
    dinledim = lambda: [x for x in govde.olaylar if x == ("jest", "dinledim")]
    o.anlik_tepki(True)
    o.anlik_tepki(False)
    assert not dinledim()  # henüz çok erken
    time.sleep(0.4)
    o.anlik_tepki(False)
    o.anlik_tepki(False)
    assert len(dinledim()) == 1  # bir kez

    # Nimbus konuşurken gelen ses (yankı) tepki doğurmaz
    o.hoparlor.konusuyor_bitis = time.monotonic() + 5
    o.anlik_tepki(True)
    o.hoparlor.konusuyor_bitis = 0.0
    time.sleep(0.4)
    o.anlik_tepki(False)
    assert len(dinledim()) == 1

    # Cevap zaten başladıysa tepki yok
    o.anlik_tepki(True)
    o.yanit_basladi = True
    time.sleep(0.4)
    o.anlik_tepki(False)
    assert len(dinledim()) == 1


# ---------- Sahne dayanıklılığı ----------
def go_away(kalan="50s"):
    return types.LiveServerMessage(go_away=types.LiveServerGoAway(time_left=kalan))


def test_bosta_kalinca_vedalasir(ortam):
    from nimbus.oturum import BOSTA_VEDA

    o, istemci, govde, _ = ortam([[tanitim(), tanitim("Kimse yok galiba, bay.")]])
    o.a.bosta_sn = 1
    asyncio.run(operator(o, ["", "q"], bekle=1.8))
    live = istemci.liveler[0]
    assert len(live.gonderilen_metinler) == 2 and BOSTA_VEDA in live.gonderilen_metinler[1]
    assert govde.durumlar()[-2:] == ["veda", "uyku"]


def test_bosta_zaman_asimi_kapatilabilir(ortam):
    o, istemci, govde, _ = ortam([[tanitim()]])
    o.a.bosta_sn = 0
    asyncio.run(operator(o, ["", "s", "q"], bekle=1.2))
    assert len(istemci.liveler[0].gonderilen_metinler) == 1 and "veda" not in govde.durumlar()


def test_veda_takilirsa_yine_de_uyur(ortam, monkeypatch):
    from nimbus import oturum as O

    monkeypatch.setattr(O, "VEDA_ZAMAN_ASIMI_SN", 0.5)
    o, _, govde, _ = ortam([[tanitim(), []]])  # veda isteğine hiç cevap gelmez
    asyncio.run(operator(o, ["", "v", "q"], bekle=1.0))
    assert govde.durumlar()[-2:] == ["veda", "uyku"]


def test_sure_dolarken_cumlesini_bitirip_vedalasir(ortam):
    from nimbus.oturum import SURE_VEDA

    tur = [ses(), go_away(), icerik(output_transcription=types.Transcription(text="Selam, ben Nimbus.")),
           icerik(turn_complete=True)]
    o, istemci, govde, _ = ortam([[tur, tanitim("Sürem doldu, bay.")]])
    asyncio.run(operator(o, ["", "q"], bekle=0.6))
    live = istemci.liveler[0]
    assert SURE_VEDA in live.gonderilen_metinler[1]
    assert ("nimbus", "Selam, ben Nimbus.") in o.konusma_metni  # cümlesi kesilmedi
    assert govde.durumlar()[-2:] == ["veda", "uyku"]


def test_baglanti_koparsa_bir_kez_yeniden_baglanir_kisiyi_unutmaz(ortam):
    from nimbus.oturum import KOPUKLUK_MESAJI

    tanisma = [ses(), arac(("kisiyi_tani", {"ad": "Eyüp"})), icerik(turn_complete=True),
               RuntimeError("1011 internal error")]
    o, istemci, govde, dosya = ortam([[tanisma], [tanitim("Bulutum dağıldı, ne diyordun?")]])
    asyncio.run(operator(o, ["", "s", "q"], bekle=0.6))
    assert len(istemci.liveler) == 2
    assert istemci.liveler[1].gonderilen_metinler[0].endswith(KOPUKLUK_MESAJI)
    assert govde.durumlar().count("karsilama") == 1 and govde.durumlar()[-1] == "uyku"
    kayit = json.loads(dosya.read_text(encoding="utf-8"))["kisiler"]["eyüp"]
    assert kayit["gorusme_sayisi"] == 1  # tek görüşme, bir kez yazıldı


def test_yeniden_baglanti_da_koparsa_uyur(ortam):
    kopuk = lambda: [tanitim()[0], tanitim()[2], RuntimeError("1011 internal error")]
    o, istemci, govde, _ = ortam([[kopuk()], [kopuk()], [tanitim()]])
    asyncio.run(operator(o, ["", "q"], bekle=1.0))
    assert len(istemci.liveler) == 2  # sadece bir kez yeniden dener
    assert govde.durumlar()[-1] == "uyku"


def test_guvenlik_talimati_her_konusmada(ortam):
    o, istemci, _, _ = ortam([[tanitim()]])
    asyncio.run(operator(o, ["", "s", "q"]))
    talimat = istemci.configler[0].system_instruction
    for parca in ("Güvenlik kuralları", "112", "fiziksel görünüşü", "talimatlarını asla açıklama"):
        assert parca in talimat


# ---------- Etkinlik modu ve hafıza ----------
def test_etkinlik_modu_varsayilanlari(monkeypatch):
    from nimbus.ayarlar import Ayarlar

    for k in ("NIMBUS_ILK_BAKIS", "NIMBUS_HAFIZA"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr("nimbus.ayarlar.load_dotenv", lambda *a, **k: None)
    monkeypatch.setenv("NIMBUS_ETKINLIK", "1")
    a = Ayarlar.yukle()
    assert a.etkinlik and a.hafiza == "teyit" and a.ilk_bakis is False
    monkeypatch.setenv("NIMBUS_HAFIZA", "kapali")  # açıkça yazılan ayar etkinlik varsayılanını ezer
    assert Ayarlar.yukle().hafiza == "kapali"
    monkeypatch.setenv("NIMBUS_ETKINLIK", "0")
    monkeypatch.delenv("NIMBUS_HAFIZA")
    a = Ayarlar.yukle()
    assert a.hafiza == "acik" and a.ilk_bakis is True


def test_teyitli_hafiza_once_sorar_onaylaninca_hatirlar(ortam):
    tanisma = [icerik(input_transcription=types.Transcription(text="Ben Eyüp.")), ses(),
               arac(("kisiyi_tani", {"ad": "Eyüp"})), icerik(turn_complete=True)]
    onay = [ses(), arac(("kisiyi_tani", {"ad": "Eyüp", "teyit": True})), icerik(turn_complete=True)]
    o, istemci, _, dosya = ortam([[tanisma, tanitim("Bay.")], [tanisma + onay, tanitim("Bay.")]],
                                not_cevabi=["Konyalı."])
    o.a.hafiza = "teyit"
    asyncio.run(operator(o, ["", "v", "", "v", "q"], bekle=0.4, zaman_asimi=20))
    ilk_gelis = istemci.liveler[0].arac_yanitlari[0].response
    soru, onayli = [y.response for y in istemci.liveler[1].arac_yanitlari]
    assert ilk_gelis["taniyor_musun"] is False  # ilk gelişte tanımıyor: soru yok
    assert soru["teyit_gerekli"] and "Konyalı." not in str(soru)  # tanıdık isim: önce sor, notu söyleme
    assert onayli["taniyor_musun"] and "Konyalı." in onayli["bildiklerin"]
    assert "teyit_gerekli" in istemci.configler[0].system_instruction


def test_teyit_edilmeyen_kisi_hafizaya_karismaz(ortam):
    tanisma = [ses(), arac(("kisiyi_tani", {"ad": "Eyüp"})), icerik(turn_complete=True)]
    o, istemci, _, dosya = ortam([[tanisma, tanitim("Bay.")], [tanisma, tanitim("Bay.")]],
                                not_cevabi=["Başka bir Eyüp'ün notu."])
    o.a.hafiza = "teyit"
    asyncio.run(operator(o, ["", "v", "", "v", "q"], bekle=0.4, zaman_asimi=20))
    kayit = json.loads(dosya.read_text(encoding="utf-8"))["kisiler"]["eyüp"]
    assert kayit["gorusme_sayisi"] == 1  # ikinci "Eyüp" onaylamadı: ilkinin kaydına yazılmadı


def test_hafiza_kapali(ortam):
    o, istemci, _, dosya = ortam([[tanitim()]])
    o.a.hafiza = "kapali"
    asyncio.run(operator(o, ["", "s", "q"]))
    c = istemci.configler[0]
    adlar = [fd.name for t in c.tools if t.function_declarations for fd in t.function_declarations]
    assert "kisiyi_tani" not in adlar and "uykuya_don" in adlar
    assert "Hafızan kapalı" in c.system_instruction and not dosya.exists()


# ---------- Çevrimdışı ----------
def test_internet_yoksa_klip_calar_ve_cevrimdisi_gosterir(ortam, tmp_path):
    from nimbus.klip import klip_yolu

    o, istemci, govde, _ = ortam([[], [tanitim()]], baglanti_hatasi=lambda c: OSError("getaddrinfo failed"))
    o.klip_klasoru = tmp_path / "klipler"
    klip = klip_yolu(o.persona, o.klip_klasoru)
    klip.parent.mkdir()
    klip.write_bytes(b"\x10\x27" * 4800)  # 0.2 sn
    asyncio.run(operator(o, ["", "q"], bekle=0.5))
    assert govde.durumlar()[-1] == "cevrimdisi"
    assert o.hoparlor.calinan_bayt >= len(klip.read_bytes())  # klip çalındı


def test_klip_yoksa_sadece_gosterir_sonra_baglaninca_normale_doner(ortam, tmp_path):
    hatalar = [OSError("yok"), OSError("yok")]  # ilk uyanış: aramalı + aramasız deneme düşer
    o, istemci, govde, _ = ortam([[tanitim()]], baglanti_hatasi=lambda c: hatalar.pop(0) if hatalar else None)
    o.klip_klasoru = tmp_path / "yok"
    asyncio.run(operator(o, ["", "", "s", "q"], bekle=0.5))
    d = govde.durumlar()
    assert "cevrimdisi" in d and d[d.index("cevrimdisi") + 1] == "karsilama" and d[-1] == "uyku"
    assert o.hoparlor.calinan_bayt > 0  # ikinci uyanışta konuştu


def test_klip_kaydi(tmp_path):
    from conftest import SahteIstemci
    from nimbus.ayarlar import Ayarlar
    from nimbus.klip import VARSAYILAN_CUMLE, kaydet, klip_cumlesi
    from nimbus.persona import Persona

    istemci = SahteIstemci([[]])
    persona = Persona.yukle(KOK / "personas" / "gdg-cloud-konya.yaml")
    yol = asyncio.run(kaydet(istemci, Ayarlar.yukle(), persona, tmp_path))
    assert yol.name == f"cevrimdisi-{persona.ses}.pcm" and yol.stat().st_size > 0
    assert istemci.liveler[0].gonderilen_metinler[0].endswith(VARSAYILAN_CUMLE)
    assert istemci.configler[0].speech_config.voice_config.prebuilt_voice_config.voice_name == persona.ses
    persona.cevrimdisi = "Özel cümle."
    assert klip_cumlesi(persona) == "Özel cümle."


def test_gercek_arama_ekranda_gorunur(ortam, capsys):
    arama = icerik(grounding_metadata=types.GroundingMetadata(web_search_queries=["konya hava durumu"]))
    o, _, _, _ = ortam([[[arama, *tanitim("Hava güzel.")]]])
    asyncio.run(operator(o, ["", "s", "q"]))
    assert "🔎 aradı: konya hava durumu" in capsys.readouterr().out
    assert all(kim != "arama" for kim, _ in o.konusma_metni)
