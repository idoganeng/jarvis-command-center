import os
from datetime import datetime

_notlari_ac_callback = None


def not_al(baslik: str, icerik: str) -> str:
    """Kullanıcının belirttiği notu tarih damgasıyla notlar.txt dosyasına kaydeder."""
    tarih = datetime.now().strftime("%d.%m.%Y %H:%M")
    with open("notlar.txt", "a", encoding="utf-8") as dosya:
        dosya.write(f"[{tarih}] {baslik}: {icerik}\n")
    return f"'{baslik}' başlıklı not notlar.txt dosyasına kaydedildi."


def notlari_ac_bagla(callback) -> None:
    """GUI içindeki Notlarım penceresini açan fonksiyonu araca bağlar."""
    global _notlari_ac_callback
    _notlari_ac_callback = callback


def notlari_ac() -> str:
    """Uygulama içindeki Notlarım penceresini açar ve Jarvis'e aktarılan notları gösterir."""
    if _notlari_ac_callback:
        _notlari_ac_callback()
        return "Notlarım penceresi açıldı."
    return "Notlarım penceresi şu an kullanılamıyor."


def notlari_oku() -> str:
    """Kayıtlı tüm notları numaralandırılmış şekilde okur."""
    if not os.path.exists("notlar.txt"):
        return "Henüz kayıtlı not bulunmuyor."
    with open("notlar.txt", "r", encoding="utf-8") as dosya:
        satirlar = [s.strip() for s in dosya.readlines() if s.strip()]
    if not satirlar:
        return "Henüz kayıtlı not bulunmuyor."
    return "\n".join(f"{i + 1}. {s}" for i, s in enumerate(satirlar))


def not_sil(arama_kelimesi: str) -> str:
    """Belirtilen kelimeyi içeren veya sıra numarası verilen notu siler."""
    if not os.path.exists("notlar.txt"):
        return "Silinecek not bulunamadı."
    with open("notlar.txt", "r", encoding="utf-8") as dosya:
        satirlar = [s for s in dosya.readlines() if s.strip()]
    if not satirlar:
        return "Silinecek not bulunamadı."

    hedef = arama_kelimesi.strip().lower()
    if hedef.isdigit():
        idx = int(hedef) - 1
        if 0 <= idx < len(satirlar):
            silinen = satirlar.pop(idx).strip()
            with open("notlar.txt", "w", encoding="utf-8") as dosya:
                dosya.writelines(satirlar)
            return f"Not silindi: {silinen}"

    kalanlar = [s for s in satirlar if hedef not in s.lower()]
    if len(kalanlar) == len(satirlar):
        return f"'{arama_kelimesi}' ile eşleşen bir not bulunamadı."

    with open("notlar.txt", "w", encoding="utf-8") as dosya:
        dosya.writelines(kalanlar)
    return f"'{arama_kelimesi}' içeren not silindi."


def notlari_temizle() -> str:
    """Kayıtlı tüm notları tamamen siler."""
    with open("notlar.txt", "w", encoding="utf-8") as dosya:
        dosya.write("")
    return "Tüm notlar temizlendi."