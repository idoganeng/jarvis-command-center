import asyncio
import ctypes
import json
import re
import urllib.parse
import urllib.request
import webbrowser
import xml.etree.ElementTree as ET
from datetime import datetime


def web_sitesi_ac(url: str) -> str:
    """Verilen web sitesi adresini varsayılan tarayıcıda açar."""
    adres = url.strip()
    if not adres.startswith(("http://", "https://")):
        adres = "https://" + adres
    webbrowser.open(adres)
    return f"{adres} tarayıcıda açıldı."


def _wmo_aciklama(kod: int) -> str:
    if kod == 0:
        return "Açık"
    if kod in (1, 2):
        return "Parçalı bulutlu"
    if kod == 3:
        return "Çok bulutlu"
    if kod in (45, 48):
        return "Sisli"
    if kod in (51, 53, 55, 61, 63, 65, 80, 81, 82):
        return "Yağmurlu"
    if kod in (71, 73, 75, 77, 85, 86):
        return "Karlı"
    if kod in (95, 96, 99):
        return "Fırtınalı"
    return "Bulutlu"


def youtube_ac(arama: str) -> str:
    """YouTube'da aranan video veya müziği bulup doğrudan tarayıcıda açar."""
    sorgu = urllib.parse.quote(arama.strip())
    arama_url = f"https://www.youtube.com/results?search_query={sorgu}"
    try:
        istek = urllib.request.Request(arama_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(istek, timeout=6) as yanit:
            html = yanit.read().decode("utf-8", errors="ignore")
        eslesme = re.search(r"watch\?v=([a-zA-Z0-9_-]{11})", html)
        if eslesme:
            video_url = f"https://www.youtube.com/watch?v={eslesme.group(1)}"
            webbrowser.open(video_url)
            return f"YouTube'da '{arama}' açıldı."
    except Exception:
        pass

    webbrowser.open(arama_url)
    return f"YouTube arama sayfası '{arama}' için açıldı."


def hava_durumu_detay(sehir: str = "İstanbul") -> dict:
    """Open-Meteo üzerinden anlık, 7 günlük ve her günün saatlik hava durumunu getirir."""
    try:
        sorgu = urllib.parse.quote(sehir.strip() or "İstanbul")
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={sorgu}&count=1&language=tr&format=json"
        with urllib.request.urlopen(geo_url, timeout=8) as r:
            geo = json.loads(r.read().decode("utf-8"))

        sonuclar = geo.get("results")
        if not sonuclar:
            return {"basarili": False, "hata": f"'{sehir}' bulunamadı."}

        konum = sonuclar[0]
        lat, lon = konum["latitude"], konum["longitude"]
        ad = konum.get("name", sehir)

        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m,is_day"
            "&hourly=temperature_2m,precipitation_probability,weather_code"
            "&daily=weather_code,temperature_2m_max,temperature_2m_min"
            "&timezone=auto&forecast_days=7"
        )
        with urllib.request.urlopen(url, timeout=8) as r:
            veri = json.loads(r.read().decode("utf-8"))

        anlik = veri["current"]
        saatlik_ham = veri["hourly"]
        gunluk_ham = veri["daily"]

        gun_isimleri = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
        gunluk = []
        for d in range(len(gunluk_ham["time"])):
            tarih_obj = datetime.strptime(gunluk_ham["time"][d], "%Y-%m-%d")
            gun_saatlik = []
            baslangic = d * 24
            bitis = min((d + 1) * 24, len(saatlik_ham["time"]))
            for i in range(baslangic, bitis, 3):
                saat_str = saatlik_ham["time"][i].split("T")[1][:5]
                gun_saatlik.append({
                    "saat": saat_str,
                    "derece": round(saatlik_ham["temperature_2m"][i]),
                    "yagis": saatlik_ham["precipitation_probability"][i] or 0,
                    "kod": saatlik_ham["weather_code"][i],
                })

            yagis_ort = max((s["yagis"] for s in gun_saatlik), default=0)
            gunluk.append({
                "gun": gun_isimleri[tarih_obj.weekday()],
                "tarih": tarih_obj.strftime("%d.%m"),
                "max": round(gunluk_ham["temperature_2m_max"][d]),
                "min": round(gunluk_ham["temperature_2m_min"][d]),
                "kod": gunluk_ham["weather_code"][d],
                "aciklama": _wmo_aciklama(gunluk_ham["weather_code"][d]),
                "yagis": yagis_ort,
                "saatlik": gun_saatlik,
            })

        return {
            "basarili": True,
            "sehir": ad,
            "derece": round(anlik["temperature_2m"]),
            "nem": round(anlik["relative_humidity_2m"]),
            "ruzgar": round(anlik["wind_speed_10m"]),
            "yagis": gunluk[0]["saatlik"][0]["yagis"] if gunluk and gunluk[0]["saatlik"] else 0,
            "kod": anlik["weather_code"],
            "aciklama": _wmo_aciklama(anlik["weather_code"]),
            "saatlik": gunluk[0]["saatlik"] if gunluk else [],
            "gunluk": gunluk,
        }
    except Exception as e:
        return {"basarili": False, "hata": str(e)}


def hava_durumu(sehir: str) -> str:
    """Belirtilen şehrin anlık ve yarınki hava durumunu metin olarak döndürür."""
    v = hava_durumu_detay(sehir)
    if not v.get("basarili"):
        return f"Hava durumu alınamadı: {v.get('hata')}"
    yarin = v["gunluk"][1] if len(v["gunluk"]) > 1 else None
    yarin_metin = f" Yarın: en düşük {yarin['min']}°C, en yüksek {yarin['max']}°C ({_wmo_aciklama(yarin['kod'])})." if yarin else ""
    return (
        f"{v['sehir']}: {v['derece']}°C, {v['aciklama']}. "
        f"Nem %{v['nem']}, rüzgar {v['ruzgar']} km/s.{yarin_metin}"
    )


def ulke_tespit_et() -> tuple[str, str]:
    """Kullanıcının bulunduğu ülkenin adını ve kodunu döndürür (örn: ('Türkiye', 'TR'))."""
    try:
        with urllib.request.urlopen("https://ipwho.is/", timeout=4) as r:
            veri = json.loads(r.read().decode("utf-8"))
        if not veri.get("success", False):
            return "Türkiye", "TR"
        kod = veri.get("country_code") or "TR"
        ad = "Türkiye" if kod == "TR" else (veri.get("country") or "Türkiye")
        return ad, kod
    except Exception:
        return "Türkiye", "TR"


def haberleri_getir(bolge: str = "ulke", adet: int = 5, ulke_kodu: str = "TR") -> list[dict]:
    """Google News RSS üzerinden ülke veya dünya manşetlerini getirir."""
    try:
        if bolge == "dunya":
            url = "https://news.google.com/rss/headlines/section/topic/WORLD?hl=tr&gl=TR&ceid=TR:tr"
        else:
            if ulke_kodu == "TR":
                url = "https://news.google.com/rss?hl=tr&gl=TR&ceid=TR:tr"
            else:
                url = f"https://news.google.com/rss?hl=en&gl={ulke_kodu}&ceid={ulke_kodu}:en"

        istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(istek, timeout=8) as r:
            xml_veri = r.read()

        kok = ET.fromstring(xml_veri)
        haberler = []
        for item in kok.findall(".//item")[:adet]:
            baslik = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            kaynak = item.findtext("source", "Haber").strip()
            if baslik:
                haberler.append({"baslik": baslik, "link": link, "kaynak": kaynak})
        return haberler
    except Exception:
        return []


def guncel_haber_ozeti(bolge: str = "Türkiye") -> str:
    """Jarvis'in sesli veya yazılı sorularda okuyabileceği kısa haber özeti döndürür."""
    hedef = "dunya" if "dünya" in bolge.lower() or "dunya" in bolge.lower() else "ulke"
    _, kod = ulke_tespit_et()
    liste = haberleri_getir(bolge=hedef, adet=5, ulke_kodu=kod)
    if not liste:
        return "Şu an haber bültenine erişilemiyor."
    return "\n".join(f"{i + 1}. {h['baslik']}" for i, h in enumerate(liste))


try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as _MediaManager,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as _PlaybackStatus,
    )
except Exception:
    _MediaManager = None
    _PlaybackStatus = None


def medya_kontrol(islem: str) -> str:
    """Bilgisayardaki aktif medyayı kontrol eder: 'oynat', 'durdur', 'sonraki', 'onceki'."""
    VK_MEDIA_NEXT_TRACK = 0xB0
    VK_MEDIA_PREV_TRACK = 0xB1
    VK_MEDIA_PLAY_PAUSE = 0xB3

    hedef = islem.lower().strip()
    if hedef in {"oynat", "durdur", "duraklat", "devam", "play", "pause"}:
        tus = VK_MEDIA_PLAY_PAUSE
        mesaj = "Medya oynat/duraklat tuşuna basıldı."
    elif hedef in {"sonraki", "ileri", "gec", "geç", "next"}:
        tus = VK_MEDIA_NEXT_TRACK
        mesaj = "Sonraki parçaya geçildi."
    elif hedef in {"onceki", "önceki", "geri", "prev"}:
        tus = VK_MEDIA_PREV_TRACK
        mesaj = "Önceki parçaya geçildi."
    else:
        return "Geçersiz medya komutu. 'oynat', 'durdur', 'sonraki' veya 'onceki' kullanın."

    ctypes.windll.user32.keybd_event(tus, 0, 0, 0)
    ctypes.windll.user32.keybd_event(tus, 0, 2, 0)
    return mesaj


async def _medya_bilgisi_async() -> dict:
    if _MediaManager is None:
        return {"aktif": False}
    try:
        yonetici = await _MediaManager.request_async()
        oturum = yonetici.get_current_session()
        if not oturum:
            return {"aktif": False}

        ozellikler = await oturum.try_get_media_properties_async()
        zaman = oturum.get_timeline_properties()
        durum = oturum.get_playback_info()

        baslik = (ozellikler.title or "").strip()
        sanatci = (ozellikler.artist or "").strip()
        kaynak = (oturum.source_app_user_model_id or "").split("!")[0].replace(".exe", "")

        konum_sn = max(0, int(zaman.position.total_seconds())) if zaman.position else 0
        toplam_sn = max(0, int(zaman.end_time.total_seconds())) if zaman.end_time else 0
        oynuyor_mu = bool(_PlaybackStatus and durum.playback_status == _PlaybackStatus.PLAYING)

        return {
            "aktif": bool(baslik),
            "baslik": baslik or "Medya Yok",
            "sanatci": sanatci or kaynak or "Bilinmiyor",
            "kaynak": kaynak,
            "konum": konum_sn,
            "toplam": toplam_sn,
            "oynuyor": oynuyor_mu,
        }
    except Exception:
        return {"aktif": False}


def medya_bilgisi_al() -> dict:
    """Windows üzerinden o an çalan medyanın başlık, sanatçı ve süre bilgisini döndürür."""
    try:
        return asyncio.run(_medya_bilgisi_async())
    except Exception:
        return {"aktif": False}


async def _medya_sar_async(saniye_farki: int) -> None:
    if _MediaManager is None:
        return
    try:
        yonetici = await _MediaManager.request_async()
        oturum = yonetici.get_current_session()
        if not oturum:
            return
        zaman = oturum.get_timeline_properties()
        mevcut = zaman.position.total_seconds() if zaman.position else 0
        toplam = zaman.end_time.total_seconds() if zaman.end_time else 0
        yeni_sn = max(0.0, mevcut + saniye_farki)
        if toplam > 0:
            yeni_sn = min(yeni_sn, toplam)
        # WinRT 100-nanosaniye birimi kullanır
        await oturum.try_change_playback_position_async(int(yeni_sn * 10_000_000))
    except Exception:
        pass


def medya_sar(saniye_farki: int) -> None:
    """Aktif medyayı belirtilen saniye kadar ileri (+) veya geri (-) sarar."""
    try:
        asyncio.run(_medya_sar_async(saniye_farki))
    except Exception:
        pass


def medya_uygulamasini_ac(kaynak_adi: str) -> None:
    """Çalan medya uygulamasının penceresini öne getirir."""
    hedef = kaynak_adi.lower().strip()
    if not hedef:
        return

    user32 = ctypes.windll.user32
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    bulunan = []

    def _kontrol(hwnd, _lparam):
        if user32.IsWindowVisible(hwnd):
            uzunluk = user32.GetWindowTextLengthW(hwnd)
            if uzunluk > 0:
                tampon = ctypes.create_unicode_buffer(uzunluk + 1)
                user32.GetWindowTextW(hwnd, tampon, uzunluk + 1)
                baslik = tampon.value.lower()
                if hedef in baslik or ("chrome" in hedef and "youtube" in baslik):
                    bulunan.append(hwnd)
        return True

    user32.EnumWindows(EnumWindowsProc(_kontrol), 0)
    if bulunan:
        hwnd = bulunan[0]
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)


def okunmamis_mail_sayisi(mail_adresi: str, uygulama_sifresi: str) -> int | None:
    """Gmail gelen kutusundaki yalnızca okunmamış (UNSEEN) mail sayısını çeker; içerik okumaz."""
    import imaplib

    adres = (mail_adresi or "").strip()
    sifre = (uygulama_sifresi or "").replace(" ", "").strip()
    if not adres or not sifre:
        return None

    try:
        with imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=8) as imap:
            imap.login(adres, sifre)
            durum, veri = imap.status("INBOX", "(UNSEEN)")
            if durum == "OK" and veri and veri[0]:
                eslesme = re.search(rb"UNSEEN\s+(\d+)", veri[0])
                if eslesme:
                    return int(eslesme.group(1))
        return 0
    except Exception:
        return None


# ================= CANLI MAÇ & TAKIM TAKİPÇİSİ =================

def gunun_maclarini_getir() -> list[dict]:
    """Türkiye ve Dünya liglerindeki canlı veya başlamasına 1 saat kalmış maçları getirir."""
    from concurrent.futures import ThreadPoolExecutor
    from datetime import timezone

    ligler = [
        ("tur.1", "Süper Lig", "TR"),
        ("uefa.champions", "Şampiyonlar Ligi", "DÜNYA"),
        ("uefa.europa", "Avrupa Ligi", "DÜNYA"),
        ("eng.1", "Premier Lig", "DÜNYA"),
        ("esp.1", "La Liga", "DÜNYA"),
        ("ger.1", "Bundesliga", "DÜNYA"),
        ("ita.1", "Serie A", "DÜNYA"),
        ("fra.1", "Ligue 1", "DÜNYA"),
    ]

    simdi_utc = datetime.now(timezone.utc)

    def _lig_cek(param: tuple[str, str, str]) -> list[dict]:
        kod, lig_adi, bolge = param
        url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{kod}/scoreboard"
        bulunanlar = []
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(istek, timeout=6) as r:
                veri = json.loads(r.read().decode("utf-8"))

            for ev in veri.get("events", []):
                comp = (ev.get("competitions") or [{}])[0]
                durum_obj = comp.get("status") or ev.get("status") or {}
                tip = durum_obj.get("type") or {}
                state = tip.get("state", "pre")  # pre, in, post
                detay = tip.get("shortDetail") or durum_obj.get("displayClock") or ""

                tarih_str = ev.get("date", "")
                try:
                    mac_utc = datetime.fromisoformat(tarih_str.replace("Z", "+00:00"))
                except Exception:
                    continue

                kalan_dk = int((mac_utc - simdi_utc).total_seconds() // 60)

                # Yalnızca: Canlı (in) veya başlamasına son 60 dk kalmış (pre) veya biteli 20 dk olmamış (post)
                if state == "pre" and not (0 <= kalan_dk <= 60):
                    continue
                if state == "post" and kalan_dk < -130:
                    continue

                takimlar = comp.get("competitors") or []
                ev_sahibi = next((t for t in takimlar if t.get("homeAway") == "home"), {})
                deplasman = next((t for t in takimlar if t.get("homeAway") == "away"), {})

                ev_ad = (ev_sahibi.get("team") or {}).get("shortDisplayName") or "Ev Sahibi"
                dep_ad = (deplasman.get("team") or {}).get("shortDisplayName") or "Deplasman"
                ev_skor = ev_sahibi.get("score", "0")
                dep_skor = deplasman.get("score", "0")

                yerel_saat = mac_utc.astimezone().strftime("%H:%M")
                if state == "in":
                    durum_yazi = f"● {detay or 'CANLI'}"
                    skor_yazi = f"{ev_skor} - {dep_skor}"
                    oncelik = 0
                elif state == "pre":
                    durum_yazi = f"⏳ {kalan_dk} dk ({yerel_saat})" if kalan_dk > 0 else f"⏳ Başlıyor ({yerel_saat})"
                    skor_yazi = "vs"
                    oncelik = 1
                else:
                    durum_yazi = "MS"
                    skor_yazi = f"{ev_skor} - {dep_skor}"
                    oncelik = 2

                bulunanlar.append({
                    "bolge": bolge,
                    "lig": lig_adi,
                    "ev": ev_ad,
                    "deplasman": dep_ad,
                    "skor": skor_yazi,
                    "durum": durum_yazi,
                    "state": state,
                    "oncelik": (0 if bolge == "TR" else 1, oncelik, kalan_dk),
                })
        except Exception:
            pass
        return bulunanlar

    tum_maclar = []
    with ThreadPoolExecutor(max_workers=6) as havuz:
        for sonuc in havuz.map(_lig_cek, ligler):
            tum_maclar.extend(sonuc)

    tum_maclar.sort(key=lambda m: m["oncelik"])
    return tum_maclar


def canli_mac_ozeti() -> str:
    """Türkiye ve Dünya liglerindeki canlı veya 1 saat içinde başlayacak maçları özetler."""
    maclar = gunun_maclarini_getir()
    if not maclar:
        return "Şu an canlı veya bir saat içinde başlayacak Türkiye ve Avrupa maçı bulunmuyor."
    satirlar = [
        f"{m['lig']}: {m['ev']} {m['skor']} {m['deplasman']} ({m['durum']})"
        for m in maclar[:8]
    ]
    return "Güncel maçlar: " + " | ".join(satirlar)