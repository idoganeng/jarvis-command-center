import os
import queue
import threading
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import saat_ve_tarih, uygulama_ac, web_sitesi_ac, not_al
from voice import dinle, konus

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY bulunamadı! .env dosyasını kontrol et.")

client = genai.Client(api_key=api_key)

araclar = [saat_ve_tarih, uygulama_ac, web_sitesi_ac, not_al]

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=(
            "Senin adın Jarvis. Kullanıcının kişisel yapay zeka asistanısın. "
            "Türkçe konuş. Yanıtların sesli de okunabileceği için kısa, doğal ve akıcı olsun; "
            "yıldız veya kare gibi Markdown işaretleri kullanma. "
            "Gerektiğinde elindeki araçları kullanarak kullanıcının istediği işlemleri yap."
        ),
        tools=araclar,
    ),
)

UYANDIRMA_KELIMELERI = ("jarvis", "jarviz", "carvis", "yarvis", "cervis")
AKTIF_KALMA_SURESI = 15  # saniye

komut_kuyrugu = queue.Queue()
konusuyor = threading.Event()
sesli_yanit = True
son_etkilesim = 0.0


def yanitla(metin: str) -> None:
    if sesli_yanit:
        konus(metin)
    else:
        print(f"Jarvis: {metin}\n")


def klavye_dinleyicisi() -> None:
    while True:
        try:
            satir = input().strip()
            if satir:
                komut_kuyrugu.put(("yazı", satir))
        except EOFError:
            break


def mikrofon_dinleyicisi() -> None:
    while True:
        if konusuyor.is_set():
            time.sleep(0.2)
            continue
        metin = dinle(sessiz=True)
        if metin and not konusuyor.is_set():
            komut_kuyrugu.put(("ses", metin))


konusuyor.set()
yanitla("Jarvis hazır. Yazabilir veya 'Jarvis' diyerek seslenebilirsin.")
konusuyor.clear()

threading.Thread(target=klavye_dinleyicisi, daemon=True).start()
threading.Thread(target=mikrofon_dinleyicisi, daemon=True).start()

while True:
    kaynak, girdi = komut_kuyrugu.get()
    komut = girdi.lower()

    if kaynak == "ses":
        uyandi_mi = any(kelime in komut for kelime in UYANDIRMA_KELIMELERI)
        aktif_pencere = (time.time() - son_etkilesim) < AKTIF_KALMA_SURESI
        if not uyandi_mi and not aktif_pencere:
            continue
        print(f"Sen (Ses): {girdi}")

    if komut in {"çık", "exit", "quit", "kapat"}:
        konusuyor.set()
        yanitla("Görüşmek üzere, iyi günler.")
        break
    if komut == "/sessiz":
        sesli_yanit = False
        print("Jarvis: Sessiz moda geçildi.\n")
        continue
    if komut == "/sesli":
        sesli_yanit = True
        konusuyor.set()
        yanitla("Sesli yanıt tekrar açıldı.")
        konusuyor.clear()
        continue

    konusuyor.set()
    try:
        response = chat.send_message(girdi)
        yanitla(response.text)
        son_etkilesim = time.time()
    except Exception as e:
        print(f"Bir hata oluştu: {e}\n")
    time.sleep(0.3)
    konusuyor.clear()