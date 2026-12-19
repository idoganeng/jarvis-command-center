import ctypes
import json
import os
import urllib.request
import threading

_JSON_KILIDI = threading.Lock()
from datetime import datetime

def _atomik_json_kaydet(yol: str, veri) -> None:
    gecici = f"{yol}.tmp"
    with _JSON_KILIDI:
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
        os.replace(gecici, yol)


def piyasa_verileri_al() -> dict:
    """Dolar, Euro, Gram Altın, Gümüş ve Bitcoin canlı değerlerini çeker."""
    sonuc = {"basarili": False, "dolar": "--", "euro": "--", "altin": "--", "gumus": "--", "btc": "--"}
    basliklar = {"User-Agent": "Mozilla/5.0"}
    dolar_kur = 0.0

    try:
        istek = urllib.request.Request("https://open.er-api.com/v6/latest/USD", headers=basliklar)
        with urllib.request.urlopen(istek, timeout=8) as r:
            oranlar = json.loads(r.read().decode("utf-8")).get("rates", {})
        usd_try = float(oranlar.get("TRY", 0))
        usd_eur = float(oranlar.get("EUR", 0))
        if usd_try > 0:
            dolar_kur = usd_try
            sonuc["dolar"] = f"{usd_try:.2f}"
            if usd_eur > 0:
                sonuc["euro"] = f"{(usd_try / usd_eur):.2f}"
            sonuc["basarili"] = True
    except Exception:
        pass

    if dolar_kur > 0:
        for sembol, anahtar in [("XAU", "altin"), ("XAG", "gumus")]:
            try:
                istek_maden = urllib.request.Request(f"https://api.gold-api.com/price/{sembol}", headers=basliklar)
                with urllib.request.urlopen(istek_maden, timeout=8) as r:
                    ons_usd = float(json.loads(r.read().decode("utf-8")).get("price", 0))
                if ons_usd > 0:
                    gram_tl = (ons_usd * dolar_kur) / 31.1034768
                    sonuc[anahtar] = f"{gram_tl:.2f}"
            except Exception:
                pass

    try:
        istek_btc = urllib.request.Request("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT", headers=basliklar)
        with urllib.request.urlopen(istek_btc, timeout=6) as r:
            btc_fiyat = float(json.loads(r.read().decode("utf-8")).get("price", 0))
        if btc_fiyat > 0:
            sonuc["btc"] = f"{int(btc_fiyat):,}".replace(",", ".")
            sonuc["basarili"] = True
    except Exception:
        pass

    return sonuc


def piyasa_ozeti() -> str:
    """Güncel Dolar, Euro, Gram Altın, Gümüş ve Bitcoin fiyatlarını getirir."""
    v = piyasa_verileri_al()
    if not v["basarili"]:
        return "Piyasa verileri şu an alınamadı."
    return (
        f"Dolar {v['dolar']} TL, Euro {v['euro']} TL, "
        f"Gram Altın {v['altin']} TL, Gümüş {v['gumus']} TL, Bitcoin {v['btc']} Dolar."
    )


HARCAMA_DOSYASI = "harcamalar.json"


def harcamalari_yukle() -> list[dict]:
    if os.path.exists(HARCAMA_DOSYASI):
        try:
            with open(HARCAMA_DOSYASI, "r", encoding="utf-8") as f:
                veri = json.load(f)
                return veri if isinstance(veri, list) else []
        except Exception:
            pass
    return []


def harcamalari_kaydet(liste: list[dict]) -> None:
    _atomik_json_kaydet(HARCAMA_DOSYASI, liste)


def harcama_ozet_hesapla(liste: list[dict] | None = None) -> tuple[float, float, float]:
    from datetime import datetime, timedelta

    kayitlar = liste if liste is not None else harcamalari_yukle()
    bugun = datetime.now().date()
    hafta_basi = bugun - timedelta(days=bugun.weekday())
    gunluk = haftalik = aylik = 0.0

    for h in kayitlar:
        try:
            t = datetime.strptime(h["tarih"], "%Y-%m-%d").date()
            tutar = float(h["tutar"])
        except Exception:
            continue
        if t == bugun:
            gunluk += tutar
        if hafta_basi <= t <= bugun:
            haftalik += tutar
        if t.year == bugun.year and t.month == bugun.month:
            aylik += tutar

    return gunluk, haftalik, aylik


def harcama_ekle(aciklama: str, tutar: float, tarih: str = "") -> str:
    """Yeni bir harcama kaydeder. tarih boşsa bugünün tarihini alır (YYYY-MM-DD veya GG.AA.YYYY)."""
    from datetime import datetime

    simdi = datetime.now()
    if tarih.strip():
        try:
            if "." in tarih:
                kayit_tarih = datetime.strptime(tarih.strip(), "%d.%m.%Y").strftime("%Y-%m-%d")
            else:
                kayit_tarih = datetime.strptime(tarih.strip(), "%Y-%m-%d").strftime("%Y-%m-%d")
        except Exception:
            kayit_tarih = simdi.strftime("%Y-%m-%d")
    else:
        kayit_tarih = simdi.strftime("%Y-%m-%d")

    liste = harcamalari_yukle()
    liste.append({
        "id": int(simdi.timestamp() * 1000),
        "tarih": kayit_tarih,
        "saat": simdi.strftime("%H:%M"),
        "aciklama": aciklama.strip() or "Harcama",
        "tutar": round(float(tutar), 2),
    })
    harcamalari_kaydet(liste)
    return f"{aciklama} için {float(tutar):.2f} TL ({kayit_tarih}) harcama kaydedildi."


def harcama_ozeti() -> str:
    """Bugün, bu hafta ve bu ay yapılan toplam harcamaları getirir."""
    gunluk, haftalik, aylik = harcama_ozet_hesapla()
    return f"Bugün {gunluk:.2f} TL, bu hafta {haftalik:.2f} TL, bu ay {aylik:.2f} TL harcadınız."


def harcama_sil_son() -> str:
    """En son eklenen harcama kaydını siler."""
    liste = harcamalari_yukle()
    if not liste:
        return "Silinecek harcama kaydı bulunamadı."
    silinen = liste.pop()
    harcamalari_kaydet(liste)
    return f"Son harcama silindi: {silinen['aciklama']} ({silinen['tutar']} TL)."


# ================= KİŞİSEL EKRAN SÜRESİ & ODAK DEDEKTİFİ =================

EKRAN_SURESI_DOSYASI = "ekran_suresi.json"


def ekran_suresi_yukle() -> dict:
    if os.path.exists(EKRAN_SURESI_DOSYASI):
        try:
            with open(EKRAN_SURESI_DOSYASI, "r", encoding="utf-8") as f:
                veri = json.load(f)
                return veri if isinstance(veri, dict) else {}
        except Exception:
            pass
    return {}


def ekran_suresi_kaydet(veri: dict) -> None:
    _atomik_json_kaydet(EKRAN_SURESI_DOSYASI, veri)


def aktif_uygulama_bul() -> str | None:
    """Ön plandaki aktif pencerenin temiz uygulama adını döndürür."""
    try:
        import psutil

        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return None

        uzunluk = user32.GetWindowTextLengthW(hwnd)
        baslik = ""
        if uzunluk > 0:
            tampon = ctypes.create_unicode_buffer(uzunluk + 1)
            user32.GetWindowTextW(hwnd, tampon, uzunluk + 1)
            baslik = tampon.value.strip()

        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return None

        surec = psutil.Process(pid.value).name()
        if surec in {"LockApp.exe", "LogonUI.exe", "SearchHost.exe", "ShellExperienceHost.exe"}:
            return None

        kucuk = surec.lower()
        baslik_k = baslik.lower()

        if "j.a.r.v.i.s" in baslik_k:
            return "J.A.R.V.I.S"

        harita = {
            "code.exe": "VS Code",
            "chrome.exe": "Google Chrome",
            "msedge.exe": "Microsoft Edge",
            "firefox.exe": "Firefox",
            "opera.exe": "Opera",
            "spotify.exe": "Spotify",
            "discord.exe": "Discord",
            "explorer.exe": "Dosya Gezgini",
            "cmd.exe": "Terminal",
            "windowsterminal.exe": "Terminal",
            "powershell.exe": "PowerShell",
            "whatsapp.exe": "WhatsApp",
            "steam.exe": "Steam",
        }
        ad = harita.get(kucuk, surec.replace(".exe", ""))

        if kucuk in {"chrome.exe", "msedge.exe", "firefox.exe", "opera.exe"} and baslik:
            for site in ["YouTube", "GitHub", "Instagram", "ChatGPT", "Gemini", "WhatsApp", "Netflix", "Twitch"]:
                if site.lower() in baslik_k:
                    return f"{ad} ({site})"
        return ad
    except Exception:
        return None


def ekran_suresi_ekle(eklenenler: dict[str, int]) -> None:
    if not eklenenler:
        return
    veri = ekran_suresi_yukle()
    bugun = datetime.now().strftime("%Y-%m-%d")
    gun_veri = veri.get(bugun, {})
    for app, sn in eklenenler.items():
        gun_veri[app] = int(gun_veri.get(app, 0)) + int(sn)
    veri[bugun] = gun_veri
    ekran_suresi_kaydet(veri)


def sure_formatla(saniye: int) -> str:
    sn = max(0, int(saniye))
    saat = sn // 3600
    dakika = (sn % 3600) // 60
    if saat > 0:
        return f"{saat} sa {dakika} dk"
    if dakika > 0:
        return f"{dakika} dk"
    return f"{sn} sn"


def ekran_suresi_ozeti(donem: str = "bugun") -> str:
    """Bugün, dün veya bu haftaki bilgisayar kullanım sürelerini özetler. donem: 'bugun', 'dun', 'hafta'."""
    from datetime import timedelta

    veri = ekran_suresi_yukle()
    bugun = datetime.now().date()
    hedef = donem.lower().strip()
    toplamlar: dict[str, int] = {}

    if hedef in {"dun", "dün"}:
        tarihler = [(bugun - timedelta(days=1)).strftime("%Y-%m-%d")]
        baslik = "Dün"
    elif hedef in {"hafta", "bu hafta"}:
        hafta_basi = bugun - timedelta(days=bugun.weekday())
        tarihler = [(hafta_basi + timedelta(days=i)).strftime("%Y-%m-%d") for i in range((bugun - hafta_basi).days + 1)]
        baslik = "Bu hafta"
    else:
        tarihler = [bugun.strftime("%Y-%m-%d")]
        baslik = "Bugün"

    for t in tarihler:
        for app, sn in veri.get(t, {}).items():
            toplamlar[app] = toplamlar.get(app, 0) + int(sn)

    if not toplamlar:
        return f"{baslik} için henüz kaydedilmiş ekran süresi bulunmuyor."

    sirali = sorted(toplamlar.items(), key=lambda x: x[1], reverse=True)
    genel = sum(toplamlar.values())
    ilk_bes = ", ".join(f"{app} ({sure_formatla(sn)})" for app, sn in sirali[:5])
    return f"{baslik} toplam {sure_formatla(genel)} ekran süren var. En çok: {ilk_bes}."


# ================= AKILLI EKRAN LİMİTİ (DİJİTAL İRADE) =================

EKRAN_KURALLARI_DOSYASI = "ekran_kurallari.json"


def ekran_kurallari_yukle() -> list[dict]:
    if os.path.exists(EKRAN_KURALLARI_DOSYASI):
        try:
            with open(EKRAN_KURALLARI_DOSYASI, "r", encoding="utf-8") as f:
                veri = json.load(f)
                return veri if isinstance(veri, list) else []
        except Exception:
            pass
    return []


def ekran_kurallari_kaydet(liste: list[dict]) -> None:
    _atomik_json_kaydet(EKRAN_KURALLARI_DOSYASI, liste)

def ekran_limiti_ekle(uygulama: str, limit_dakika: int = 60, aksiyon: str = "kucult") -> str:
    """Belirtilen uygulama veya siteye günlük dakika limiti koyar. aksiyon: 'kucult', 'kapat', 'uyar'."""
    hedef = uygulama.strip()
    if not hedef:
        return "Uygulama veya site adı boş olamaz."
    dk = max(1, int(limit_dakika))
    aks = aksiyon.lower().strip()
    if aks not in {"kucult", "kapat", "uyar"}:
        aks = "kucult"

    kurallar = ekran_kurallari_yukle()
    kurallar.append({
        "id": int(datetime.now().timestamp() * 1000),
        "uygulama": hedef,
        "tip": "sure",
        "limit_dk": dk,
        "baslangic": "",
        "bitis": "",
        "aksiyon": aks,
    })
    ekran_kurallari_kaydet(kurallar)
    return f"{hedef} için günlük {dk} dakika ekran limiti eklendi (aksiyon: {aks})."


def ekran_saat_yasagi_ekle(uygulama: str, baslangic_saat: str, bitis_saat: str, aksiyon: str = "kucult") -> str:
    """Belirtilen uygulama veya siteye saat aralığı yasağı koyar (örn: '01:00', '07:00')."""
    hedef = uygulama.strip()
    if not hedef:
        return "Uygulama veya site adı boş olamaz."
    aks = aksiyon.lower().strip()
    if aks not in {"kucult", "kapat", "uyar"}:
        aks = "kucult"

    kurallar = ekran_kurallari_yukle()
    kurallar.append({
        "id": int(datetime.now().timestamp() * 1000),
        "uygulama": hedef,
        "tip": "saat",
        "limit_dk": 0,
        "baslangic": baslangic_saat.strip(),
        "bitis": bitis_saat.strip(),
        "aksiyon": aks,
    })
    ekran_kurallari_kaydet(kurallar)
    return f"{hedef} için {baslangic_saat} - {bitis_saat} arası yasak eklendi (aksiyon: {aks})."


def ekran_limiti_sil(uygulama: str) -> str:
    """Belirtilen uygulama veya siteye ait ekran limitini siler."""
    hedef = uygulama.strip().lower()
    kurallar = ekran_kurallari_yukle()
    kalan = [k for k in kurallar if hedef not in k.get("uygulama", "").lower()]
    if len(kalan) == len(kurallar):
        return f"'{uygulama}' için kayıtlı bir limit bulunamadı."
    ekran_kurallari_kaydet(kalan)
    return f"'{uygulama}' ile eşleşen ekran limitleri silindi."


def ekran_limitleri_ozeti() -> str:
    """Kayıtlı tüm ekran limitlerini ve bugünkü kullanım durumunu özetler."""
    kurallar = ekran_kurallari_yukle()
    if not kurallar:
        return "Henüz kayıtlı bir ekran limiti kuralı bulunmuyor."

    bugun_veri = ekran_suresi_yukle().get(datetime.now().strftime("%Y-%m-%d"), {})
    satirlar = []
    for k in kurallar:
        app_k = k["uygulama"].lower()
        if k.get("tip") == "saat":
            satirlar.append(f"{k['uygulama']}: {k['baslangic']}-{k['bitis']} yasak")
        else:
            kullanilan_sn = sum(int(sn) for ad, sn in bugun_veri.items() if app_k in ad.lower())
            satirlar.append(f"{k['uygulama']}: {kullanilan_sn // 60}/{k['limit_dk']} dk")
    return "Aktif limitlerin: " + ", ".join(satirlar) + "."


def ekran_kural_kontrol(aktif_app: str, tampon: dict[str, int]) -> dict | None:
    """Aktif uygulamanın herhangi bir süre veya saat kuralını ihlal edip etmediğini kontrol eder."""
    if not aktif_app or aktif_app == "J.A.R.V.I.S":
        return None
    kurallar = ekran_kurallari_yukle()
    if not kurallar:
        return None

    bugun_str = datetime.now().strftime("%Y-%m-%d")
    bugun_veri = ekran_suresi_yukle().get(bugun_str, {})
    simdi_dk = datetime.now().hour * 60 + datetime.now().minute
    aktif_k = aktif_app.lower()

    for k in kurallar:
        hedef_k = k.get("uygulama", "").lower().strip()
        if not hedef_k or hedef_k not in aktif_k:
            continue

        if k.get("tip") == "sure":
            limit_sn = int(k.get("limit_dk", 0)) * 60
            kayitli_sn = sum(int(sn) for ad, sn in bugun_veri.items() if hedef_k in ad.lower())
            tampon_sn = sum(int(sn) for ad, sn in tampon.items() if hedef_k in ad.lower())
            if limit_sn > 0 and (kayitli_sn + tampon_sn) >= limit_sn:
                return {
                    "kural": k,
                    "mesaj": f"Commander, {k['uygulama']} için günlük {k['limit_dk']} dakikalık süren doldu!",
                }
        elif k.get("tip") == "saat":
            try:
                b_saat, b_dk = map(int, k["baslangic"].split(":"))
                s_saat, s_dk = map(int, k["bitis"].split(":"))
                bas = b_saat * 60 + b_dk
                bit = s_saat * 60 + s_dk
                yasakli = (bas <= simdi_dk < bit) if bas <= bit else (simdi_dk >= bas or simdi_dk < bit)
                if yasakli:
                    return {
                        "kural": k,
                        "mesaj": f"Commander, {k['uygulama']} şu an yasaklı saat aralığında ({k['baslangic']} - {k['bitis']})!",
                    }
            except Exception:
                continue
    return None