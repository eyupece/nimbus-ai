"""Nimbus oturumu: durum makinesi + Gemini Live bağlantısı + ses + gövde + kayıt.

Akış: UYKU ─(operatör: Enter/u)─► KARŞILAMA ─► SOHBET ─(operatör: v / model: uykuya_don)─► VEDA ─► UYKU
Her yeni kişi için ayrı bir Live bağlantısı açılır; böylece bağlam temiz kalır ve oturum süre sınırına takılmaz.
"""

import asyncio
import json
import sys
import time
from datetime import datetime

import pyaudio
from google import genai
from google.genai import types

from .araclar import (ARACLAR, ARAMA, BAK, GORME_TALIMATI, GUVENLIK_TALIMATI, SAHNE_ONEKI, SAHNE_TALIMATI,
                      sessiz_yanit, yanit)
from .hafiza import Hafiza, anahtar, notlari_cikar
from .ayarlar import Ayarlar
from .eylem import EKRAN, SLAYT, SUNUM_TALIMATI, slayt_tusu
from .durum import Durum, komut_yardimi, operator_dinle
from .govde import JESTLER, Govde
from .ifade import IfadeOkuyucu
from .persona import Persona
from .ses import GIRIS_HIZI, Hoparlor, Mikrofon, rms

class KonusmaAlgilayici:
    """Mikrofonun gürültü tabanını öğrenir; konuşmayı ona göre ayırır (kısık/yüksek her mikrofonda çalışır).

    Sadece gecikme ölçümü için kullanılır; asıl konuşma algılamayı Gemini sunucusu yapar.
    """

    def __init__(self):
        self.taban = 200.0

    def konusuyor_mu(self, siddet: float) -> bool:
        # Taban yavaşça yükselir, hızlıca düşer: sessiz anları izler
        self.taban += (siddet - self.taban) * (0.002 if siddet > self.taban else 0.05)
        return siddet > max(250.0, self.taban * 3)

# Sen susunca bu kadar sonra yüz "dinledim, düşünüyorum" der (model ~1 sn sonra cevap veriyor)
DINLEDIM_SN = 0.35
# Veda bu kadar sürede bitmezse (model veda cümlesini hiç göndermezse) yine de uykuya geç
VEDA_ZAMAN_ASIMI_SN = 12.0

BOSTA_VEDA = ("Bir süredir kimse konuşmuyor, karşındaki gitmiş olabilir. Kısacık, tatlı bir vedayla bulutlara geri dön; "
              "uykuya_don fonksiyonunu çağırma.")
SURE_VEDA = ("Bu konuşmanın süresi dolmak üzere. Karşındakine kısa ve esprili bir vedayla, istersen tekrar "
             "dokunup seni uyandırabileceğini söyle; uykuya_don fonksiyonunu çağırma.")
KOPUKLUK_MESAJI = ("Bağlantın bir anlığına koptu ve yeniden bağlandın; az önce ne konuşulduğunu hatırlamıyorsun. "
                   "Bunu bulut esprisiyle tek cümlede söyle ve karşındakine ne dediğini sor.")

MAVI, SARI, GRI, MOR, SIFIRLA = "\033[94m", "\033[93m", "\033[90m", "\033[95m", "\033[0m"


def istemci_olustur(a: Ayarlar) -> tuple[genai.Client, str]:
    if a.arka_uc == "vertex":
        if not a.proje:
            sys.exit("❌ Vertex için .env'de GOOGLE_CLOUD_PROJECT gerekli.")
        # Kimlik: `gcloud auth application-default login`
        return genai.Client(vertexai=True, project=a.proje, location=a.bolge), f"vertex:{a.proje}/{a.bolge}"

    if not a.gemini_anahtar or a.gemini_anahtar == "buraya_yapistir":
        sys.exit("❌ GEMINI_API_KEY bulunamadı.")
    # Live API, Gemini Developer API'de v1beta altında; SDK varsayılanı v1
    istemci = genai.Client(api_key=a.gemini_anahtar, http_options=types.HttpOptions(api_version="v1beta"))
    return istemci, "gemini-api"


HAFIZA_TALIMATI = (
    "Hafızan var: karşındaki adını söylediği anda, cevap vermeden önce kisiyi_tani fonksiyonunu çağır. "
    "Sonuç geldiğinde onu tanıyorsan bunu doğal, esprili ve kısa şekilde belli et (bildiklerinden birine değin); "
    "tanımıyorsan yeni tanıştığınızı bil. Hafızanı bir kayıt sistemi gibi anlatma, sadece hatırla."
)

TEYIT_TALIMATI = (
    " Etkinliktesin: aynı adı taşıyan farklı kişiler gelebilir. kisiyi_tani 'teyit_gerekli' döndürürse karşındaki "
    "onaylamadan ona hatırladığın hiçbir şeyi söyleme."
)
HAFIZASIZ_TALIMAT = (
    "Hafızan kapalı: insanları hatırlamazsın. Adını söyleyene adıyla hitap edebilirsin ama kimseyle daha önce "
    "tanışmış gibi davranma."
)

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
GUNLER = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]


def zaman_bilgisi(konum: str | None) -> str:
    """Modelin bugünü ve saati bilmesi için (Jarvis hissi)."""
    simdi = datetime.now()
    metin = (f"Şu an {simdi.day} {AYLAR[simdi.month - 1]} {simdi.year}, {GUNLER[simdi.weekday()]}, "
             f"saat {simdi:%H:%M}.")
    if konum:
        metin += f" Bulunduğun yer: {konum}."
    return metin


def birlestir(onceki: str, parca: str) -> str:
    """Yazıya döküm parçalarını birleştirir; cümle sonu ile yeni cümle arasına boşluk koyar."""
    if onceki and onceki[-1] in ".?!," and parca and not parca[0].isspace():
        return onceki + " " + parca
    return onceki + parca


def duyulan_kisim(metin: str, oran: float, uc: str = "…") -> str:
    """Söz kesildiğinde metnin yaklaşık olarak gerçekten seslendirilen kısmı (kelime sınırında)."""
    metin = metin.strip()
    if oran >= 0.97 or not metin:
        return metin
    sinir = int(len(metin) * max(oran, 0.0))
    kesik = metin[:sinir]
    if sinir < len(metin) and " " in kesik:
        kesik = kesik.rsplit(" ", 1)[0]  # yarım kelime bırakma
    return kesik.rstrip(" ,.;:") + uc


class Oturum:
    def __init__(self, ayarlar: Ayarlar, persona: Persona, govde: Govde,
                 yarim_dubleks: bool = False, dil_ipucu: bool = False, kamera=None, sunum: bool = False,
                 esp32=None, pc_mikrofon: bool = False):
        self.a = ayarlar
        self.persona = persona
        self.govde = govde
        self.yarim_dubleks = yarim_dubleks
        self.dil_ipucu = dil_ipucu
        self.arama_acik = ayarlar.arama  # Google araması (desteklenmezse otomatik kapanır)
        self.hafiza = Hafiza()
        self.kamera = kamera  # Kamera ya da SabitGorsel; None = görme yok
        self.sunum = sunum  # slayt kontrolü
        self.esp32 = esp32  # Esp32Kopru: mikrofon ve hoparlör ESP32'de
        self.pc_mikrofon = pc_mikrofon  # ESP32 modunda kulak bu bilgisayarın mikrofonu (INMP441 yokken)
        self.tur_susturuldu = False  # sözü kesildi: bu turun kalan sesini çalma
        self.ekran = getattr(govde, "ekran_var", False)  # bilgi kartı gösterebilir mi
        self.aktif_kisi: str | None = None  # bu konuşmada kendini tanıtan kişi
        self.konusma_metni: list[tuple[str, str]] = []  # not çıkarmak için
        self.arka_plan: set[asyncio.Task] = set()  # konuşma sonrası not çıkarma görevleri

        self.pya = pyaudio.PyAudio()
        self.istemci: genai.Client | None = None
        self.mikrofon: Mikrofon | None = None
        self.hoparlor: Hoparlor | None = None

        self.durum = Durum.UYKU
        self.live = None  # aktif Live bağlantısı (UYKU'da None)
        self.bitti: asyncio.Event | None = None  # aktif konuşmanın bitiş sinyali
        self.cikis = False
        self.veda_sesi_geldi = False  # veda turunun sesi gelmeden bağlantıyı kapatma
        self.veda_istendi = False  # modele veda cümlesi söylemesi için sahne mesajı gitti mi
        self.komutlar: asyncio.Queue[str] = asyncio.Queue()
        self.son_etkinlik = time.monotonic()  # kişi en son ne zaman konuştu (boşta zaman aşımı)
        self.veda_baslangic: float | None = None
        self.bekleyen_veda: str | None = None  # Nimbus konuşurken gelen veda isteği: tur bitince
        self.klip_klasoru = None  # None: data/klipler (testler değiştirir)

        # Gecikme: mikrofonda son konuşma sesi -> Nimbus'un ilk ses parçası
        self.son_konusma_ani: float | None = None
        self.konusma_algilayici = KonusmaAlgilayici()
        self.dinleniyor = False  # kişi konuşuyor: susunca "dinledim" tepkisi verilecek
        self.yanit_basladi = False
        self.gecikmeler: list[float] = []

        # Yazıya dökümler parça parça gelir; tur bitince tek satır
        self.sen_tampon = ""
        self.nimbus_tampon = ""
        self.kayit = None

        # Söz kesilince metni de kesmek için: bu turda gelen ses ve tur başında çalınmış miktar
        self.tur_alinan_bayt = 0
        self.tur_baslangic_calinan = 0
        # Canlı altyazının takip ettiği tur: metin, gelen ses, başlangıç, kesildi mi
        self.altyazi_turu: dict | None = None
        self.ifade = IfadeOkuyucu()  # söylenen metinden gecikmesiz jest

    # ---------- Live ayarları ----------
    def live_ayari(self) -> types.LiveConnectConfig:
        konusma = types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=self.persona.ses)
            ),
            language_code=self.persona.dil if self.dil_ipucu else None,
        )
        return types.LiveConnectConfig(
            response_modalities=["AUDIO"],
            system_instruction="\n\n".join([
                self.persona.sistem_talimati(), GUVENLIK_TALIMATI, SAHNE_TALIMATI, self.hafiza_talimati(),
                *([GORME_TALIMATI] if self.kamera else []), *([SUNUM_TALIMATI] if self.sunum else []),
                zaman_bilgisi(self.a.konum),
            ]),
            speech_config=konusma,
            tools=(self.temel_araclar() + ([ARAMA] if self.arama_acik else []) + ([BAK] if self.kamera else [])
                   + ([EKRAN] if self.ekran else []) + ([SLAYT] if self.sunum else [])),
            input_audio_transcription=types.AudioTranscriptionConfig(),
            output_audio_transcription=types.AudioTranscriptionConfig(),
            realtime_input_config=types.RealtimeInputConfig(
                automatic_activity_detection=types.AutomaticActivityDetection(
                    end_of_speech_sensitivity=types.EndSensitivity.END_SENSITIVITY_HIGH,
                    silence_duration_ms=self.a.sessizlik_ms,
                )
            ),
        )

    def hafiza_talimati(self) -> str:
        if self.a.hafiza == "kapali":
            return HAFIZASIZ_TALIMAT
        metin = HAFIZA_TALIMATI + self.hafiza.bilinen_isimler_metni()
        return metin + (TEYIT_TALIMATI if self.a.hafiza == "teyit" else "")

    def temel_araclar(self) -> list[types.Tool]:
        if self.a.hafiza != "kapali":
            return ARACLAR
        return [types.Tool(function_declarations=[
            fd for fd in ARACLAR[0].function_declarations if fd.name != "kisiyi_tani"])]

    def kisi_bilgisi(self, argumanlar: dict) -> tuple[dict, str | None]:
        """kisiyi_tani: modele dönecek bilgi ve hafızaya yazılacak kişi (teyit bekleniyorsa ya da kapalıysa None)."""
        ad = (argumanlar.get("ad") or "").strip()
        if not ad:
            return {"hata": "ad boş"}, None
        if self.a.hafiza == "kapali":
            return {"taniyor_musun": False, "ad": ad, "ipucu": "Hafızan kapalı; yeni tanışıyormuş gibi devam et."}, None
        bilgi = self.hafiza.tani(ad, teyitli=self.a.hafiza == "teyit" and not argumanlar.get("teyit"))
        return bilgi, (None if bilgi.get("teyit_gerekli") else bilgi.get("ad", ad))

    # ---------- Durum ----------
    def durum_degistir(self, yeni: Durum) -> None:
        if yeni != self.durum:
            self.durum = yeni
            self.govde.durum(yeni.value)
            self._kaydet("sistem", f"durum: {yeni.value}")
            if yeni == Durum.UYKU:
                print(f"{GRI}💤 Uykuda. {komut_yardimi()}{SIFIRLA}", flush=True)

    async def sahne_mesaji(self, metin: str) -> None:
        """Operatör yönlendirmesini modele metin olarak iletir; model sesle cevap verir."""
        if self.live:
            await self.live.send_client_content(
                turns=types.Content(role="user", parts=[types.Part(text=f"{SAHNE_ONEKI} {metin}")]),
                turn_complete=True,
            )

    async def goruntu_gonder(self, live) -> bool:
        """Kameradan tek kare alıp modele gönderir."""
        if not self.kamera:
            return False
        try:
            jpeg = await asyncio.to_thread(self.kamera.kare_al)
        except Exception as hata:
            print(f"{GRI}⚠️  Kamera: {hata}{SIFIRLA}", flush=True)
            return False
        self.govde.jest("bak")
        self._kaydet("gorme", f"kare gönderildi ({len(jpeg) // 1024} KB)")
        await live.send_realtime_input(video=types.Blob(data=jpeg, mime_type="image/jpeg"))
        return True

    def karsilama_mesaji(self, goruntu_var: bool) -> str:
        metin = f"Karşına biri geldi. {self.persona.karsilama}"
        if goruntu_var:
            metin += (" Az önce kameradan baktın. Görüntüde gerçekten gördüğün bir şeye kısaca değin: karşında biri "
                      "varsa kıyafeti, aksesuarı ya da elindeki eşya; kimse görünmüyorsa ortam ya da masadaki bir şey. "
                      "Görüntüde olmayan hiçbir şeyi söyleme; emin değilsen görüntüye hiç değinme.")
        return metin

    async def veda_baslat(self, operatorden: bool, mesaj: str | None = None) -> None:
        if self.durum in (Durum.KARSILAMA, Durum.SOHBET):
            self.durum_degistir(Durum.VEDA)
            self.veda_baslangic = time.monotonic()
            # Model kendisi vedalaştıysa ve bu turda konuştuysa veda sesi gelmiştir; konuşmadan çağırdıysa
            # tur bitince ona veda cümlesi söyletilir. Operatör istediyse yeni veda cümlesi beklenir.
            # (turn_complete=True ile giden mesaj, sürmekte olan cevabı keser.)
            self.veda_sesi_geldi = (not operatorden) and self.yanit_basladi
            self.veda_istendi = operatorden
            if operatorden:
                await self.sahne_mesaji(mesaj or self.persona.veda)

    async def konusmayi_bitir(self) -> None:
        """Veda sesi çalınıp bitince bağlantıyı kapat."""
        while time.monotonic() < self.hoparlor.konusuyor_bitis + 0.2:
            await asyncio.sleep(0.05)
        if self.bitti:
            self.bitti.set()

    async def bekci(self) -> None:
        """Boşta zaman aşımı (kimse konuşmuyorsa vedalaş) ve takılan veda (yine de uykuya geç)."""
        while True:
            await asyncio.sleep(0.5)
            simdi = time.monotonic()
            sessiz = simdi - max(self.son_etkinlik, self.hoparlor.konusuyor_bitis)
            if (self.durum == Durum.SOHBET and self.a.bosta_sn > 0 and not self.yanit_basladi
                    and sessiz > self.a.bosta_sn):
                print(f"{GRI}💤 {self.a.bosta_sn} sn kimse konuşmadı: vedalaşıyor{SIFIRLA}", flush=True)
                self._kaydet("sistem", "boşta zaman aşımı")
                await self.veda_baslat(operatorden=True, mesaj=BOSTA_VEDA)
            elif (self.durum == Durum.VEDA and self.veda_baslangic is not None
                  and simdi - max(self.veda_baslangic, self.hoparlor.konusuyor_bitis) > VEDA_ZAMAN_ASIMI_SN):
                print(f"{GRI}⚠️  Veda tamamlanmadı; uykuya geçiliyor{SIFIRLA}", flush=True)
                self._kaydet("sistem", "veda zaman aşımı")
                self.hoparlor.sustur()
                self.bitti.set()
                return

    async def sure_doluyor(self, kalan) -> None:
        """Sunucu bağlantıyı yakında kapatacak (go_away): kopmadan önce vedalaş."""
        print(f"{GRI}⏳ Sunucu bağlantıyı kapatacak (kalan: {kalan}); vedalaşıyor{SIFIRLA}", flush=True)
        self._kaydet("sistem", "go_away", kalan=str(kalan))
        if self.durum not in (Durum.KARSILAMA, Durum.SOHBET):
            return
        if self.yanit_basladi:
            self.bekleyen_veda = SURE_VEDA  # cümlesini bitirsin
        else:
            await self.veda_baslat(operatorden=True, mesaj=SURE_VEDA)

    # ---------- Döngüler ----------
    async def dinle(self) -> None:
        """Mikrofon her zaman okunur; sadece aktif bir konuşma varken modele gönderilir."""
        while True:
            veri = await self.mikrofon.oku()
            if not self.live or self.durum == Durum.UYKU:
                continue
            # ESP32'de ses ağdan gidip geliyor: son kelime mikrofona daha geç düşer (0,3'te kendini duyuyordu)
            kuyruk = 0.6 if self.esp32 else 0.3
            if self.yarim_dubleks and time.monotonic() < self.hoparlor.konusuyor_bitis + kuyruk:
                continue
            self.anlik_tepki(self.konusma_algilayici.konusuyor_mu(rms(veri)))
            try:
                await self.live.send_realtime_input(
                    audio=types.Blob(data=veri, mime_type=f"audio/pcm;rate={GIRIS_HIZI}")
                )
            except Exception:
                pass  # bağlantı kapanırken gelen son parçalar

    def anlik_tepki(self, konusuyor: bool) -> None:
        """Kişi susar susmaz yüz/LED tepki versin: cevap ~1 sn sürse de duyulduğunu hissettirir."""
        simdi = time.monotonic()
        nimbus_konusuyor = simdi < self.hoparlor.konusuyor_bitis + 0.3  # yankı "konuşma" sayılmasın
        if konusuyor:
            self.son_konusma_ani = simdi
            if not nimbus_konusuyor:
                self.dinleniyor = True
        elif (self.dinleniyor and not nimbus_konusuyor and not self.yanit_basladi and self.son_konusma_ani
              and simdi - self.son_konusma_ani >= DINLEDIM_SN):
            self.dinleniyor = False
            self.govde.jest("dinledim")

    async def al(self, live) -> None:
        try:
            await self._al(live)
        except Exception as hata:
            # 1000 = bağlantı normal kapandı (veda, sıfırla, çıkış); hata değil
            if "1000" not in str(hata):
                raise

    async def _al(self, live) -> None:
        while True:
            async for mesaj in live.receive():
                if mesaj.tool_call:
                    await self.arac_cagrilari(live, mesaj.tool_call)
                if mesaj.go_away:
                    await self.sure_doluyor(mesaj.go_away.time_left)

                icerik = mesaj.server_content
                if icerik is None:
                    continue

                if icerik.input_transcription and icerik.input_transcription.text:
                    self.son_etkinlik = time.monotonic()
                    self.sen_tampon = birlestir(self.sen_tampon, icerik.input_transcription.text)

                # Google'da gerçekten arama yaptıysa göster: "baktım" dediğinde doğru mu belli olsun
                sorgular = getattr(getattr(icerik, "grounding_metadata", None), "web_search_queries", None)
                if sorgular:
                    print(f"{MOR}🔎 aradı: {', '.join(sorgular)}{SIFIRLA}", flush=True)
                    self._kaydet("arama", ", ".join(sorgular))

                # Bir olayda birden fazla parça olabilir, hepsini işle
                if icerik.model_turn:
                    for parca in icerik.model_turn.parts or []:
                        if parca.inline_data and parca.inline_data.data:
                            if self.tur_susturuldu:
                                continue
                            if not self.yanit_basladi:
                                self.yanit_basladi = True
                                self.tur_alinan_bayt = 0
                                self.tur_baslangic_calinan = self.hoparlor.calinan_bayt
                                self.altyazi_turu = {"metin": "", "alinan": 0, "kesildi": False,
                                                     "baslangic": self.tur_baslangic_calinan}
                                self.ifade.yeni_tur()
                                self._sen_yaz()
                                self._gecikme_yaz()
                            self.tur_alinan_bayt += len(parca.inline_data.data)
                            if self.altyazi_turu:
                                self.altyazi_turu["alinan"] = self.tur_alinan_bayt
                            self.hoparlor.cal(parca.inline_data.data)
                            if self.durum == Durum.VEDA:
                                self.veda_sesi_geldi = True

                if icerik.output_transcription and icerik.output_transcription.text and not self.tur_susturuldu:
                    self.nimbus_tampon = birlestir(self.nimbus_tampon, icerik.output_transcription.text)
                    if self.altyazi_turu and not self.altyazi_turu["kesildi"]:
                        self.altyazi_turu["metin"] = self.nimbus_tampon

                if icerik.interrupted and self.tur_susturuldu:
                    self.tur_susturuldu = False
                elif icerik.interrupted:
                    calinan = self.hoparlor.calinan_bayt - self.tur_baslangic_calinan
                    self.hoparlor.sustur()
                    if self.tur_alinan_bayt:
                        self.nimbus_tampon = duyulan_kisim(self.nimbus_tampon, calinan / self.tur_alinan_bayt)
                    if self.altyazi_turu:
                        self.altyazi_turu.update(metin=self.nimbus_tampon, kesildi=True)
                    self._nimbus_yaz(kesildi=True)

                if icerik.turn_complete:
                    self.tur_susturuldu = False
                    self._nimbus_yaz()
                    if self.bekleyen_veda:
                        mesaj, self.bekleyen_veda = self.bekleyen_veda, None
                        await self.veda_baslat(operatorden=True, mesaj=mesaj)
                        continue
                    if self.durum == Durum.KARSILAMA:
                        self.durum_degistir(Durum.SOHBET)
                    elif self.durum == Durum.VEDA and self.veda_sesi_geldi:
                        asyncio.create_task(self.konusmayi_bitir())
                    elif self.durum == Durum.VEDA and not self.veda_istendi:
                        # Model uykuya_don'u hiç konuşmadan çağırdı: sessizce uyumasın, vedalaşsın
                        self.veda_istendi = True
                        await self.sahne_mesaji(self.persona.veda)

    async def arac_cagrilari(self, live, arac: types.LiveServerToolCall) -> None:
        yanitlar = []
        for cagri in arac.function_calls or []:
            try:
                yanitlar.append(await self._arac_isle(live, cagri))
            except Exception as hata:  # BLOCKING çağrı yanıtsız kalırsa model donar: her zaman yanıt ver
                print(f"{GRI}⚠️  {cagri.name} hatası: {hata}{SIFIRLA}", flush=True)
                yanitlar.append(yanit(cagri, {"hata": f"{cagri.name} çalışmadı"}))
        if yanitlar:
            await live.send_tool_response(function_responses=yanitlar)

    async def _arac_isle(self, live, cagri: types.FunctionCall) -> types.FunctionResponse:
        argumanlar = cagri.args or {}
        if cagri.name == "kisiyi_tani":
            bilgi, kisi = self.kisi_bilgisi(argumanlar)
            if kisi:
                self.aktif_kisi = kisi
            if "hata" not in bilgi:
                durum = ("teyit bekleniyor" if bilgi.get("teyit_gerekli") else
                         "tanıdı" if bilgi.get("taniyor_musun") else "yeni kişi")
                print(f"{MOR}🧠 hafıza: {bilgi.get('ad')} ({durum}){SIFIRLA}", flush=True)
                self._kaydet("hafiza", f"kisiyi_tani: {argumanlar.get('ad')}", sonuc=bilgi)
            return yanit(cagri, bilgi)  # BLOCKING: model bunu alıp konuşmaya devam eder
        if cagri.name == "bak":
            gonderildi = await self.goruntu_gonder(live)
            return yanit(cagri, {"tamam": True, "not": "Kameradan son görüntü gönderildi, ona bakarak cevap ver."}
                         if gonderildi else {"hata": "Kamera şu an çalışmıyor; göremediğini söyle."})
        if cagri.name == "ekranda_goster":
            baslik, metin = argumanlar.get("baslik", ""), argumanlar.get("metin", "")
            self.govde.kart(baslik, metin)
            self._kaydet("kart", baslik, icerik=metin)
            return yanit(cagri, {"tamam": True})
        if cagri.name == "slayt":
            yon = argumanlar.get("yon", "ileri")
            adet, numara = argumanlar.get("adet") or 1, argumanlar.get("numara")
            basarili = bool(self.sunum and await asyncio.to_thread(slayt_tusu, yon, adet, numara))
            ayrinti = f" → {numara}. slayt" if yon == "git" else (f" ×{adet}" if adet and adet > 1 else "")
            print(f"{MOR}🖥  slayt: {yon}{ayrinti}{'' if basarili else ' (gönderilemedi)'}{SIFIRLA}", flush=True)
            self._kaydet("slayt", yon, adet=adet, numara=numara, basarili=basarili)
            return yanit(cagri, {"tamam": True} if basarili else {"hata": "Slayt değiştirilemedi"})
        if cagri.name == "uykuya_don":
            await self.veda_baslat(operatorden=False)
            return sessiz_yanit(cagri)
        if cagri.name == "jest" and argumanlar.get("ad") in JESTLER:  # eski sürümlerden kalma, zararsız
            self.govde.jest(argumanlar["ad"])
            return yanit(cagri)
        return yanit(cagri, {"hata": "bilinmeyen fonksiyon"})

    async def canli_altyazi(self) -> None:
        """Nimbus konuşurken altyazıyı sesin çalınan kısmına göre kelime kelime ilerletir."""
        son = ""
        while True:
            await asyncio.sleep(0.12)
            tur = self.altyazi_turu
            if not tur or not tur["alinan"] or not tur["metin"]:
                continue
            if tur["kesildi"]:
                metin, bitti = tur["metin"], True  # zaten duyulan kısma kadar kesilmiş
            else:
                oran = (self.hoparlor.calinan_bayt - tur["baslangic"]) / tur["alinan"]
                bitti = oran >= 0.99 and not self.yanit_basladi  # tur bitti ve ses tamamen çalındı
                metin = tur["metin"] if bitti else duyulan_kisim(tur["metin"], oran, uc="")
            if metin and metin != son:
                son = metin
                self.govde.altyazi("nimbus", metin, self.persona.ad)
                jest = self.ifade.oku(metin + (" " if bitti else ""))
                if jest:
                    self.govde.jest(jest)
                    self._kaydet("jest", jest)
            if bitti and self.altyazi_turu is tur:
                self.altyazi_turu = None
                son = ""

    async def konusma_komutlari(self) -> None:
        """Konuşma sürerken operatör komutları."""
        while True:
            komut = await self.komutlar.get()
            if komut == "v":
                await self.veda_baslat(operatorden=True)
            elif komut == "k":
                self.sozu_kes()
            elif komut == "s":
                self.hoparlor.sustur()
                self.bitti.set()
            elif komut == "q":
                self.cikis = True
                self.hoparlor.sustur()
                self.bitti.set()

    def sozu_kes(self) -> None:
        """Nimbus konuşurken sözünü kes (operatör 'k' ya da ESP32'ye dokunma): susar ve dinler."""
        if not self.yanit_basladi or self.tur_susturuldu:
            return
        calinan = self.hoparlor.calinan_bayt - self.tur_baslangic_calinan
        self.tur_susturuldu = True
        self.hoparlor.sustur()
        if self.tur_alinan_bayt:
            self.nimbus_tampon = duyulan_kisim(self.nimbus_tampon, calinan / self.tur_alinan_bayt)
        if self.altyazi_turu:
            self.altyazi_turu.update(metin=self.nimbus_tampon, kesildi=True)
        self._nimbus_yaz(kesildi=True)

    def dokunuldu(self, uzun: bool = False) -> None:
        """ESP32'ye dokunuldu: uykudaysa uyan; konuşuyorsa sus; uzun dokunuşta vedalaş."""
        if self.durum == Durum.UYKU:
            self.komutlar.put_nowait("u")
        elif uzun:
            self.komutlar.put_nowait("v")
        elif self.hoparlor and time.monotonic() < self.hoparlor.konusuyor_bitis:
            self.komutlar.put_nowait("k")

    async def konusma(self, yeniden: bool = False) -> None:
        """Bir kişiyle baştan sona bir konuşma: bağlan, karşıla, sohbet et, vedalaş.

        yeniden=True: bağlantı konuşma ortasında koptu, aynı kişiyle yeni bağlantı (kişi ve konuşma metni korunur).
        """
        self.bitti = asyncio.Event()
        aramasiz_tekrar = False
        kopuk_tekrar = False
        cevrimdisi = False
        self.tur_susturuldu = False
        self.dinleniyor = False
        self.son_etkinlik = time.monotonic()
        self.veda_baslangic = None
        self.bekleyen_veda = None
        if not yeniden:
            self.aktif_kisi = None
            self.konusma_metni = []
            self.durum_degistir(Durum.KARSILAMA)
        try:
            # Kamera açılması Windows'ta birkaç saniye sürebiliyor: bağlantı kurulurken paralel aç
            kamera_hazir = None
            if self.kamera and self.a.ilk_bakis and not yeniden:
                kamera_hazir = asyncio.create_task(asyncio.to_thread(self.kamera.ac))
            async with self.istemci.aio.live.connect(model=self.a.model, config=self.live_ayari()) as live:
                self.live = live
                if kamera_hazir:
                    try:
                        await kamera_hazir
                        if getattr(self.kamera, "acilis_ms", None) is not None:
                            print(f"{GRI}📷 kamera {self.kamera.acilis_ms} ms'de açıldı{SIFIRLA}", flush=True)
                    except Exception as hata:
                        print(f"{GRI}⚠️  Kamera açılamadı: {hata}{SIFIRLA}", flush=True)
                if yeniden:
                    await self.sahne_mesaji(KOPUKLUK_MESAJI)
                else:
                    goruntu = self.a.ilk_bakis and await self.goruntu_gonder(live)
                    await self.sahne_mesaji(self.karsilama_mesaji(goruntu))
                gorevler = [asyncio.create_task(self.al(live)), asyncio.create_task(self.konusma_komutlari()),
                            asyncio.create_task(self.canli_altyazi()), asyncio.create_task(self.bekci())]
                bitis = asyncio.create_task(self.bitti.wait())
                await asyncio.wait([bitis, *gorevler], return_when=asyncio.FIRST_COMPLETED)
                for g in [bitis, *gorevler]:
                    g.cancel()
                sonuclar = await asyncio.gather(*gorevler, return_exceptions=True)
                for sonuc in sonuclar:  # bir görev gerçek bir hatayla bittiyse göster
                    if isinstance(sonuc, Exception) and not isinstance(sonuc, asyncio.CancelledError):
                        print(f"⚠️  Bağlantı hatası: {sonuc}", flush=True)
                        self._kaydet("sistem", "bağlantı hatası", hata=str(sonuc)[:200])
                        # Sohbetin ortasında koptuysa bir kez yeniden bağlan (aynı kişi, yeni bağlantı)
                        if (not yeniden and not self.cikis and not self.bitti.is_set()
                                and self.durum in (Durum.KARSILAMA, Durum.SOHBET)):
                            kopuk_tekrar = True
        except Exception as hata:
            if self.arama_acik and not self.live:
                # Bazı model/bölge kombinasyonları aramayı desteklemeyebilir: aramasız tekrar dene
                print(f"⚠️  Google araması ile bağlanılamadı ({str(hata)[:80]}); aramasız deneniyor.", flush=True)
                aramasiz_tekrar = True
            else:
                print(f"⚠️  Bağlantı kurulamadı: {hata}", flush=True)
                cevrimdisi = True
        finally:
            self.live = None
            if kopuk_tekrar:
                self.hoparlor.sustur()
                self._nimbus_yaz()
            elif not aramasiz_tekrar:  # tekrar denenecekse uykuya geçme, hafızaya iki kez yazma
                self.hoparlor.sustur()
                self._nimbus_yaz()
                if self.kamera:
                    self.kamera.kapat()  # uykuda kamera kapalı (ışığı söner)
                self.durum_degistir(Durum.UYKU)
                self._hafizaya_yaz()
                if cevrimdisi:
                    self.cevrimdisi_bildir()
        if kopuk_tekrar:
            print(f"{GRI}🔌 Bağlantı koptu; yeniden bağlanıyor...{SIFIRLA}", flush=True)
            await self.konusma(yeniden=True)
        elif aramasiz_tekrar:
            self.arama_acik = False
            try:
                await self.konusma(yeniden=yeniden)
            finally:
                self.arama_acik = self.a.arama  # geçici bir ağ hatası aramayı gün boyu kapatmasın

    def cevrimdisi_bildir(self) -> None:
        """Buluta bağlanılamadı: kayıtlı klibi çal, yüz/LED'de çevrimdışı göster (bir sonraki uyanışa kadar)."""
        from .klip import klip_yolu

        self.govde.durum("cevrimdisi")
        self._kaydet("sistem", "çevrimdışı")
        klip = klip_yolu(self.persona, self.klip_klasoru)
        if klip.exists():
            self.hoparlor.cal(klip.read_bytes())
        else:
            print(f"{GRI}   (İnternet giderse Nimbus'un kendi sesiyle söylemesi için bir kez: ./n klip){SIFIRLA}", flush=True)

    def _hafizaya_yaz(self) -> None:
        """Konuşma bittikten sonra arka planda: kişi hakkında notları çıkar ve kaydet."""
        if self.a.hafiza == "kapali" or not self.aktif_kisi or not self.konusma_metni:
            return
        ad, konusma = self.aktif_kisi, list(self.konusma_metni)
        eski = self.hafiza.kisiler.get(anahtar(ad), {}).get("notlar", [])

        async def gorev():
            try:
                notlar = await notlari_cikar(self.istemci, ad, eski, konusma)
            except Exception as hata:
                print(f"{GRI}⚠️  Hafıza notu çıkarılamadı ({str(hata)[:80]}); sadece görüşme kaydedildi.{SIFIRLA}", flush=True)
                notlar = eski
            self.hafiza.gorusmeyi_kaydet(ad, notlar)
            print(f"{MOR}🧠 {ad} hafızaya yazıldı ({len(notlar)} not){SIFIRLA}", flush=True)

        t = asyncio.create_task(gorev())
        self.arka_plan.add(t)
        t.add_done_callback(self.arka_plan.discard)

    # ---------- Çıktı ve kayıt ----------
    def _kaydet(self, kim: str, metin: str, **ek) -> None:
        if self.kayit:
            satir = {"zaman": datetime.now().isoformat(timespec="seconds"), "kim": kim, "metin": metin, **ek}
            self.kayit.write(json.dumps(satir, ensure_ascii=False) + "\n")
            self.kayit.flush()

    def _sen_yaz(self) -> None:
        metin = self.sen_tampon.strip()
        if metin:
            print(f"{MAVI}Sen:{SIFIRLA} {metin}", flush=True)
            self._kaydet("sen", metin)
            self.konusma_metni.append(("sen", metin))
            self.govde.altyazi("sen", metin)
        self.sen_tampon = ""

    def _gecikme_yaz(self) -> None:
        if self.son_konusma_ani is None:
            return
        ms = (time.monotonic() - self.son_konusma_ani) * 1000
        self.gecikmeler.append(ms)
        print(f"{GRI}⏱  sen sustuktan sonra ilk ses: {ms:.0f} ms{SIFIRLA}", flush=True)
        self.son_konusma_ani = None

    def _nimbus_yaz(self, kesildi: bool = False) -> None:
        metin = self.nimbus_tampon.strip()
        if metin:
            ek = f" {GRI}✋ (sözü kesildi){SIFIRLA}" if kesildi else ""
            print(f"{SARI}{self.persona.ad}:{SIFIRLA} {metin}{ek}\n", flush=True)
            # Altyazıyı burada değil canli_altyazi gönderiyor: metin sesten önce geldiği için
            # burada göndermek altyazıyı sesin önüne geçirirdi.
            self.konusma_metni.append(("nimbus", metin))
            self._kaydet("nimbus", metin, kesildi=kesildi,
                         gecikme_ms=round(self.gecikmeler[-1]) if self.gecikmeler else None)
        self.nimbus_tampon = ""
        self.yanit_basladi = False

    def ozet_yaz(self) -> None:
        if self.gecikmeler:
            g = sorted(self.gecikmeler)
            print(f"\n📊 {len(g)} cevap | ortanca {g[len(g) // 2]:.0f} ms | "
                  f"en iyi {g[0]:.0f} ms | en kötü {g[-1]:.0f} ms")
        if self.kayit:
            print(f"📝 Konuşma kaydı: {self.kayit.name}")

    # ---------- Çalıştır ----------
    async def calistir(self) -> None:
        self.istemci, arka_uc = istemci_olustur(self.a)
        if self.esp32:
            self.mikrofon = Mikrofon(self.pya, self.a.mikrofon) if self.pc_mikrofon else self.esp32.mikrofon()
            self.hoparlor = Hoparlor(self.pya, self.govde, kaydir_ms=self.a.agiz_kaydir_ms, akis=self.esp32.akis())
        else:
            self.mikrofon = Mikrofon(self.pya, self.a.mikrofon)
            self.hoparlor = Hoparlor(self.pya, self.govde, kaydir_ms=self.a.agiz_kaydir_ms)

        self.a.kayit_klasoru.mkdir(exist_ok=True)
        dosya = self.a.kayit_klasoru / f"konusma-{datetime.now():%Y%m%d-%H%M%S}.jsonl"
        self.kayit = open(dosya, "a", encoding="utf-8")

        print(f"☁️  {arka_uc} | Model: {self.a.model} | Persona: {self.persona.ad} ({self.persona.ses})")
        print(f"🎙  Mikrofon: {self.mikrofon.ad}")
        if self.kamera:
            print(f"📷 Kamera açık (sadece uyanıkken){' · uyanınca bir kez bakar' if self.a.ilk_bakis else ''}")
        print(f"👄 Ağız senkronu: ses kartı gecikmesi {self.hoparlor.cikis_gecikmesi * 1000:.0f} ms "
              f"(ince ayar: .env NIMBUS_AGIZ_KAYDIR_MS={self.a.agiz_kaydir_ms})")
        if hasattr(self.govde, "baslat"):
            await self.govde.baslat()
        operator_dinle(self.komutlar, asyncio.get_running_loop())
        self.govde.durum(Durum.UYKU.value)
        print(f"{GRI}💤 Uykuda. {komut_yardimi()}{SIFIRLA}", flush=True)

        mikrofon_gorevi = asyncio.create_task(self.dinle())
        try:
            while not self.cikis:
                komut = await self.komutlar.get()
                if komut in ("", "u"):
                    await self.konusma()
                elif komut == "q":
                    break
        finally:
            mikrofon_gorevi.cancel()
            if self.arka_plan:  # yazılmayı bekleyen hafıza notları
                print(f"{GRI}🧠 Hafıza kaydediliyor...{SIFIRLA}", flush=True)
                await asyncio.wait(self.arka_plan, timeout=15)

    def kapat(self) -> None:
        if self.hoparlor:
            self.hoparlor.kapat()
        if self.mikrofon:
            self.mikrofon.kapat()
        if self.kayit:
            self.kayit.close()
        self.pya.terminate()
