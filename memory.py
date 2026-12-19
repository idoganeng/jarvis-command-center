import json
import os
import threading
import time
from datetime import datetime
from google.genai import types

HAFIZA_DOSYASI = "hafiza.json"
_HAFIZA_KILIDI = threading.Lock()


def _atomik_json_kaydet(yol: str, veri: dict) -> None:
    gecici = f"{yol}.tmp"
    with _HAFIZA_KILIDI:
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
        os.replace(gecici, yol)


def _bos_hafiza() -> dict:
    ilk_id = f"chat_{int(time.time())}"
    return {
        "aktif_id": ilk_id,
        "sohbetler": {
            ilk_id: {
                "baslik": "Yeni Sohbet",
                "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "mesajlar": [],
            }
        },
    }


def hafiza_yukle() -> dict:
    if not os.path.exists(HAFIZA_DOSYASI):
        veri = _bos_hafiza()
        hafiza_kaydet(veri)
        return veri
    try:
        with open(HAFIZA_DOSYASI, "r", encoding="utf-8") as f:
            veri = json.load(f)
        if not veri.get("sohbetler"):
            return _bos_hafiza()
        return veri
    except Exception:
        return _bos_hafiza()


def hafiza_kaydet(veri: dict) -> None:
    _atomik_json_kaydet(HAFIZA_DOSYASI, veri)


def yeni_sohbet_olustur(veri: dict, baslik: str = "Yeni Sohbet") -> str:
    yeni_id = f"chat_{int(time.time() * 1000)}"
    veri["sohbetler"][yeni_id] = {
        "baslik": baslik,
        "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "mesajlar": [],
    }
    veri["aktif_id"] = yeni_id
    hafiza_kaydet(veri)
    return yeni_id


def mesaj_kaydet(veri: dict, sohbet_id: str, kim: str, metin: str, tag: str) -> None:
    sohbet = veri["sohbetler"].get(sohbet_id)
    if not sohbet:
        return
    sohbet["mesajlar"].append({"kim": kim, "metin": metin, "tag": tag})

    # İlk kullanıcı mesajından otomatik başlık oluştur
    if tag == "user" and sohbet["baslik"] == "Yeni Sohbet":
        temiz = metin.strip().replace("\n", " ")
        sohbet["baslik"] = (temiz[:26] + "...") if len(temiz) > 26 else temiz

    hafiza_kaydet(veri)


def sohbet_sil(veri: dict, sohbet_id: str) -> str:
    if sohbet_id in veri["sohbetler"]:
        del veri["sohbetler"][sohbet_id]
    if not veri["sohbetler"]:
        return yeni_sohbet_olustur(veri)
    if veri.get("aktif_id") not in veri["sohbetler"]:
        veri["aktif_id"] = list(veri["sohbetler"].keys())[-1]
    hafiza_kaydet(veri)
    return veri["aktif_id"]


def gemini_gecmisi_hazirla(mesajlar: list[dict]) -> list[types.Content]:
    """Kayıtlı mesajları Gemini chat geçmişi formatına çevirir."""
    gecmis = []
    for m in mesajlar[-20:]:  # Son 20 mesajı bağlama yükle
        if m["tag"] == "user":
            rol = "user"
        elif m["tag"] == "jarvis":
            rol = "model"
        else:
            continue
        gecmis.append(types.Content(role=rol, parts=[types.Part.from_text(text=m["metin"])]))
    return gecmis