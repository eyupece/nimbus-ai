"""Çevrimdışı klip: internet giderse Nimbus'un kendi sesiyle çalınacak kayıtlı cümle.

    ./n klip                     # .env'deki personanın sesi ve cümlesiyle kaydet
    ./n klip --persona personas/nimbus.yaml
    ./n klip --dinle             # kayıtlı klibi çal

Etkinlikten önce, internet varken bir kez çalıştır. Klip data/klipler/ altında durur (git'e girmez,
`./n temizle` silmez). Bağlantı kurulamayınca oturum bu klibi çalar ve yüz/LED "çevrimdışı" gösterir.
"""

import argparse
import asyncio
from pathlib import Path

from google.genai import types

from .ayarlar import KOK, Ayarlar
from .persona import Persona

KLASOR = KOK / "data" / "klipler"
VARSAYILAN_CUMLE = "Eyvah, bulutum dağıldı! İnternetim gitti galiba. Birazdan tekrar dokun, toparlanırım."


def klip_yolu(persona: Persona, klasor: Path | None = None) -> Path:
    """Ses adına göre: persona sesi değişirse eski klip kullanılmaz."""
    return (klasor or KLASOR) / f"cevrimdisi-{persona.ses}.pcm"


def klip_cumlesi(persona: Persona) -> str:
    return (persona.cevrimdisi or VARSAYILAN_CUMLE).strip()


async def seslendir(istemci, model: str, ses: str, metin: str) -> bytes:
    """Cümleyi verilen Live sesiyle aynen okutur; 24 kHz 16-bit mono PCM döner (hoparlörün çaldığı biçim)."""
    ayar = types.LiveConnectConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=ses))),
        system_instruction=("Sen bir seslendirme sanatçısısın. Sana verilen Türkçe cümleyi, başına ya da sonuna "
                            "hiçbir şey eklemeden, doğal ve canlı bir ergen tonunda aynen seslendir. Cevap verme."),
    )
    parcalar = []
    async with istemci.aio.live.connect(model=model, config=ayar) as live:
        await live.send_client_content(
            turns=types.Content(role="user", parts=[types.Part(text=f"Seslendir: {metin}")]), turn_complete=True)
        async for m in live.receive():
            ic = m.server_content
            if ic and ic.model_turn:
                for p in ic.model_turn.parts or []:
                    if p.inline_data and p.inline_data.data:
                        parcalar.append(p.inline_data.data)
            if ic and ic.turn_complete:
                break
    return b"".join(parcalar)


async def kaydet(istemci, a: Ayarlar, persona: Persona, klasor: Path | None = None) -> Path:
    yol = klip_yolu(persona, klasor)
    yol.parent.mkdir(parents=True, exist_ok=True)
    ses = await seslendir(istemci, a.model, persona.ses, klip_cumlesi(persona))
    if not ses:
        raise RuntimeError("Model ses döndürmedi")
    yol.write_bytes(ses)
    return yol


def main() -> None:
    p = argparse.ArgumentParser(prog="nimbus.klip", description="İnternet giderse çalınacak klibi kaydet")
    p.add_argument("--persona", help="Persona dosyası (varsayılan: .env NIMBUS_PERSONA)")
    p.add_argument("--dinle", action="store_true", help="Kayıtlı klibi çal")
    args = p.parse_args()
    a = Ayarlar.yukle()
    persona = Persona.yukle(Path(args.persona) if args.persona else a.persona)
    yol = klip_yolu(persona)

    if args.dinle:
        if not yol.exists():
            raise SystemExit(f"Klip yok: {yol.relative_to(KOK)}. Önce: ./n klip")
        import pyaudio

        pya = pyaudio.PyAudio()
        akis = pya.open(format=pyaudio.paInt16, channels=1, rate=24000, output=True)
        akis.write(yol.read_bytes())
        akis.close()
        pya.terminate()
        return

    from .oturum import istemci_olustur

    istemci, arka_uc = istemci_olustur(a)
    print(f"☁️  {arka_uc} | ses: {persona.ses}\n🎙  \"{klip_cumlesi(persona)}\"")
    yol = asyncio.run(kaydet(istemci, a, persona))
    print(f"✅ Kaydedildi: {yol.relative_to(KOK)} ({len(yol.read_bytes()) / 48000:.1f} sn). Dinlemek için: ./n klip --dinle")


if __name__ == "__main__":
    main()
