import sys
import pyaudiowpatch as pyaudio
sys.modules["pyaudio"] = pyaudio

import asyncio
import os
import edge_tts
import speech_recognition as sr
from playsound3 import playsound

SES_MODELI = "tr-TR-AhmetNeural"
GECICI_SES_DOSYASI = "cevap.mp3"


async def _ses_olustur(metin: str, dosya_yolu: str) -> None:
    communicate = edge_tts.Communicate(metin, SES_MODELI)
    await communicate.save(dosya_yolu)


def konus(metin: str) -> None:
    """Verilen metni sesli olarak okur."""
    temiz_metin = metin.replace("*", "").replace("#", "").strip()
    if not temiz_metin:
        return

    print(f"Jarvis: {metin}\n")
    asyncio.run(_ses_olustur(temiz_metin, GECICI_SES_DOSYASI))
    playsound(GECICI_SES_DOSYASI)

    if os.path.exists(GECICI_SES_DOSYASI):
        os.remove(GECICI_SES_DOSYASI)


def dinle(sessiz: bool = False) -> str:
    """Mikrofondan Türkçe ses dinler ve metne çevirir."""
    taniyici = sr.Recognizer()
    with sr.Microphone() as kaynak:
        if not sessiz:
            print("Dinliyorum...")
        taniyici.adjust_for_ambient_noise(kaynak, duration=0.3)
        try:
            ses = taniyici.listen(kaynak, timeout=3, phrase_time_limit=8)
            metin = taniyici.recognize_google(ses, language="tr-TR")
            return metin
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError as e:
            if not sessiz:
                print(f"Ses tanıma servisi hatası: {e}")
            return ""