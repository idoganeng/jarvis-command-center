import ctypes
from ctypes import wintypes
import json
import logging
from logging.handlers import RotatingFileHandler
import mimetypes
import random
import subprocess
import webbrowser
import math
import os
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog
from datetime import datetime
import customtkinter as ctk
from dotenv import load_dotenv
from google import genai
from google.genai import types
from memory import (
    gemini_gecmisi_hazirla,
    hafiza_yukle,
    mesaj_kaydet,
    yeni_sohbet_olustur,
)
from tools import (
    saat_ve_tarih,
    uygulama_ac,
    web_sitesi_ac,
    not_al,
    notlari_ac,
    notlari_ac_bagla,
    notlari_oku,
    not_sil,
    notlari_temizle,
    hava_durumu,
    youtube_ac,
    ses_kontrol,
    ses_duzeyi_ayarla,
    ulke_tespit_et,
    guncel_haber_ozeti,
    medya_kontrol,
    bilgisayari_kilitle,
    medya_sar,
    medya_uygulamasini_ac,
    piyasa_ozeti,
    harcama_ekle,
    harcama_ozeti,
    harcama_sil_son,
    parlaklik_ayarla,
    ekran_goruntusu_al,
    cop_kutusunu_bosalt,
    guc_kontrol,
    masaustunu_goster,
    pencere_kontrol,
    windows_ayar_ac,
    sistem_ozeti,
    ekran_suresi_ozeti,
    pc_saglik_karnesi,
    canli_mac_ozeti,
    ekran_limiti_ekle,
    ekran_saat_yasagi_ekle,
    ekran_limiti_sil,
    ekran_limitleri_ozeti,
    analiz_grafik_bagla,
    ekran_suresi_analiz,
    harcama_analiz,
)
from ui import (
    AnalizPaneliMixin,
    Buton3D,
    AKTIF_KALMA_SURESI,
    AMBER,
    BG_ANA,
    BG_HOVER,
    BG_IC,
    BG_KART,
    CYAN,
    CYAN_KOYU,
    EkranPaneliMixin,
    FONT_ANA,
    KIRMIZI,
    Kure3DMixin,
    MAVI,
    MAX_DOSYA_ADET,
    MAX_DOSYA_MB,
    MacPaneliMixin,
    SARI,
    SISTEM_TALIMATI,
    SaglikPaneliMixin,
    SistemMonitorMixin,
    UYANDIRMA_KELIMELERI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
    YanPanellerMixin,
)
from ui.tema import renk_karistir
import voice
from voice import dinle, konus
from el_kontrol import ElKontrolYoneticisi

try:
    import numpy as np
    import pyaudiowpatch as pyaudio_wp
except ImportError:
    np = None
    pyaudio_wp = None

try:
    import psutil
except ImportError:
    psutil = None

try:
    import pystray
    from PIL import Image, ImageDraw
except ImportError:
    pystray = None
    Image = None
    ImageDraw = None

load_dotenv()

logger = logging.getLogger("jarvis")
if not logger.handlers:
    logger.setLevel(logging.INFO)
    _log_handler = RotatingFileHandler(
        "jarvis.log", maxBytes=1_000_000, backupCount=2, encoding="utf-8"
    )
    _log_handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    )
    logger.addHandler(_log_handler)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY bulunamadı! .env dosyasını kontrol et.")

client = genai.Client(api_key=api_key)
araclar = [
    saat_ve_tarih,
    uygulama_ac,
    web_sitesi_ac,
    not_al,
    notlari_ac,
    notlari_oku,
    not_sil,
    notlari_temizle,
    hava_durumu,
    youtube_ac,
    ses_kontrol,
    ses_duzeyi_ayarla,
    guncel_haber_ozeti,
    medya_kontrol,
    bilgisayari_kilitle,
    piyasa_ozeti,
    harcama_ekle,
    harcama_ozeti,
    harcama_sil_son,
    parlaklik_ayarla,
    ekran_goruntusu_al,
    cop_kutusunu_bosalt,
    guc_kontrol,
    masaustunu_goster,
    pencere_kontrol,
    windows_ayar_ac,
    sistem_ozeti,
    ekran_suresi_ozeti,
    pc_saglik_karnesi,
    canli_mac_ozeti,
    ekran_limiti_ekle,
    ekran_saat_yasagi_ekle,
    ekran_limiti_sil,
    ekran_limitleri_ozeti,
    ekran_suresi_analiz,
    harcama_analiz,
]

ctk.set_appearance_mode("dark")


class JarvisCommandCenter(
    Kure3DMixin,
    SistemMonitorMixin,
    MacPaneliMixin,
    EkranPaneliMixin,
    SaglikPaneliMixin,
    AnalizPaneliMixin,
    YanPanellerMixin,
    ctk.CTk,
):
    _mutex_kilidi = None

    def __init__(self) -> None:
        super().__init__()
        self.title("J.A.R.V.I.S // COMMAND CENTER 3D")
        self.geometry("1220x740")
        self.minsize(1020, 650)
        self.configure(fg_color=BG_ANA)
        if os.path.exists("jarvis_ikon.ico"):
            try:
                self.iconbitmap("jarvis_ikon.ico")
            except Exception:
                pass

        self.tam_ekran = False
        self.uykuda = False
        self.secili_dosyalar: list[str] = []
        self.bind("<F11>", lambda _e: self._tam_ekran_degistir())
        self.bind("<Escape>", lambda _e: self._tam_ekran_cik())

        self.tepsi_ikonu = None
        self.el_kontrol = ElKontrolYoneticisi()
        self.protocol("WM_DELETE_WINDOW", self._tepsiye_kucult)

        self.konusuyor = threading.Event()
        self.islem_kilidi = threading.Lock()
        self.son_etkilesim = 0.0
        self.not_penceresi = None
        self.hava_penceresi = None
        self.gecmis_penceresi = None
        self.haber_penceresi = None
        self.ayar_penceresi = None
        self.harcama_penceresi = None
        self.kontrol_penceresi = None
        self.ekran_penceresi = None
        self.saglik_penceresi = None
        self.analiz_penceresi = None
        self._kapaniyor = False
        self._ekran_tampon: dict[str, int] = {}
        self._ekran_sayac = 0
        self._son_limit_uyari: dict[str, float] = {}
        self.ulke_adi, self.ulke_kodu = "Türkiye", "TR"
        self.ayarlar = self._ayarlari_yukle()
        self.hava_sehri = self.ayarlar.get("sehir", "İstanbul")
        voice.SES_MODELI = self.ayarlar.get("ses_modeli", "tr-TR-AhmetNeural")
        self.hava_verisi = None
        self.medya_kaynak = ""

        self.hafiza = hafiza_yukle()
        self.aktif_sohbet_id = self.hafiza["aktif_id"]
        self.chat = self._gemini_chat_olustur(
            self.hafiza["sohbetler"][self.aktif_sohbet_id]["mesajlar"]
        )

        self.aci_y = 0.0
        self.aci_x = 0.35
        self.hedef_egim_x = 0.35
        self.fare_ofset_y = 0.0
        self.hedef_ofset_y = 0.0
        self.aktif_renk = YESIL
        self.hata_bitis = 0.0
        self.hiz = 1
        self.dalga_faz = 0.0
        self.ses_bantlari = [0.0] * 36
        self.ses_seviyesi = 0.0
        self.kure_noktalari = self._fibonacci_kure_olustur(150)
        self.parcaciklar = [
            [
                random.uniform(0, 2 * math.pi),
                random.uniform(0.85, 1.35),
                random.uniform(0.004, 0.011),
            ]
            for _ in range(34)
        ]
        self.cpu_gecmis = [0.0] * 30
        self.ram_gecmis = [0.0] * 30
        self.son_ag_veri = psutil.net_io_counters() if psutil else None
        self.son_ag_zaman = time.time()
        self.son_sistem_veri = {
            "cpu": 0.0,
            "ram": 0.0,
            "disk": 0.0,
            "pil": 100.0,
            "pil_yazi": "AC",
            "sarj": False,
            "in": "0 KB/s",
            "out": "0 KB/s",
        }

        self._arayuz_olustur()
        self.ses_durum_etiketi.configure(text="Hazır", text_color=YESIL)
        notlari_ac_bagla(lambda: self.after(0, self._notlari_goster))
        analiz_grafik_bagla(
            lambda tur, gun: self.after(0, lambda: self._analiz_penceresi_ac(tur, gun))
        )
        self._animasyon_dongusu()
        self._sistem_izle()
        self._ekran_suresi_izle()

        self._sohbeti_ekrana_yukle(self.aktif_sohbet_id)
        threading.Thread(target=self._arka_plan_mikrofon, daemon=True).start()
        threading.Thread(target=self._sistem_ses_dinle, daemon=True).start()
        self._hava_guncelle_baslat()
        self._gun_ve_ulke_yukle()
        self._medya_guncelle_baslat()
        self._piyasa_guncelle_baslat()
        self._mail_guncelle_baslat()
        self._maclari_guncelle_baslat()
        self._tepsi_baslat()
        threading.Thread(target=self._global_kisayol_dinle, daemon=True).start()

    def _gemini_chat_olustur(self, mesajlar: list[dict] | None = None):
        gecmis = gemini_gecmisi_hazirla(mesajlar or [])
        talimat = (
            f"{SISTEM_TALIMATI} "
            f"Kullanıcının adı {self.ayarlar.get('operator', 'Commander')} ve "
            f"bulunduğu şehir {self.ayarlar.get('sehir', 'İstanbul')}."
        )
        return client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=talimat,
                tools=araclar,
            ),
            history=gecmis if gecmis else None,
        )

    def _sohbeti_ekrana_yukle(self, sohbet_id: str) -> None:
        self.sohbet_kutusu.configure(state="normal")
        self.sohbet_kutusu.delete("1.0", "end")
        self.sohbet_kutusu.configure(state="disabled")

        mesajlar = self.hafiza["sohbetler"][sohbet_id]["mesajlar"]
        if not mesajlar:
            self.mesaj_ekle(
                "J.A.R.V.I.S",
                "3D Command Center çevrimiçi. Tüm alt sistemler optimal.",
                "jarvis",
                kaydet=False,
            )
            return

        for m in mesajlar:
            self.mesaj_ekle(m["kim"], m["metin"], m["tag"], kaydet=False)

    def _yeni_sohbet_baslat(self) -> None:
        self.aktif_sohbet_id = yeni_sohbet_olustur(self.hafiza)
        self.chat = self._gemini_chat_olustur([])
        self._sohbeti_ekrana_yukle(self.aktif_sohbet_id)

    def _kart(self, parent, **kwargs) -> ctk.CTkFrame:
        return ctk.CTkFrame(
            parent,
            fg_color=BG_KART,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=16,
            **kwargs,
        )

    def _animasyonlu_gecis(
        self, widget: ctk.CTkFrame | ctk.CTkButton, hedef_oran: float, bilgi: dict
    ) -> None:
        if getattr(widget, "_hover_after", None) is not None:
            try:
                self.after_cancel(widget._hover_after)
            except Exception:
                pass
            widget._hover_after = None

        mevcut = getattr(widget, "_hover_oran", 0.0)
        fark = hedef_oran - mevcut
        if abs(fark) < 0.05:
            yeni = hedef_oran
        else:
            yeni = mevcut + fark * 0.38

        widget._hover_oran = yeni
        try:
            if not widget.winfo_exists():
                return
            if isinstance(widget, ctk.CTkFrame):
                bg = renk_karistir(bilgi["n_bg"], bilgi["h_bg"], yeni)
                brd = renk_karistir(bilgi["n_brd"], bilgi["h_brd"], yeni)
                widget.configure(fg_color=bg, border_color=brd)
            else:
                bg = renk_karistir(BG_KART, BG_HOVER, yeni)
                txt = renk_karistir(YAZI_SOLUK, YAZI, yeni)
                brd = renk_karistir(BG_KART, CYAN, yeni)
                widget.configure(
                    fg_color=bg if yeni > 0.03 else "transparent",
                    text_color=txt,
                    border_color=brd,
                    border_width=1 if yeni > 0.15 else 0,
                )
        except Exception:
            return

        if abs(hedef_oran - yeni) >= 0.02:
            widget._hover_after = self.after(
                18, lambda: self._animasyonlu_gecis(widget, hedef_oran, bilgi)
            )

    def _hover_kart_bagla(
        self,
        kart: ctk.CTkFrame,
        normal_bg: str,
        hover_bg: str,
        normal_border: str,
        hover_border: str,
        cocuklar: tuple = (),
    ) -> None:
        bilgi = {
            "n_bg": normal_bg,
            "h_bg": hover_bg,
            "n_brd": normal_border,
            "h_brd": hover_border,
        }
        kart._hover_oran = 0.0
        kart._hover_after = None

        def _gir(_e) -> None:
            self._animasyonlu_gecis(kart, 1.0, bilgi)

        def _cik(_e) -> None:
            self._animasyonlu_gecis(kart, 0.0, bilgi)

        for w in (kart, *cocuklar):
            w.bind("<Enter>", _gir, add="+")
            w.bind("<Leave>", _cik, add="+")

    def _hover_buton_bagla(
        self, buton: ctk.CTkButton, normal_yazi: str, hover_yazi: str
    ) -> None:
        buton._hover_oran = 0.0
        buton._hover_after = None

        def _gir(_e) -> None:
            buton.configure(text=hover_yazi)
            self._animasyonlu_gecis(buton, 1.0, {})

        def _cik(_e) -> None:
            buton.configure(text=normal_yazi)
            self._animasyonlu_gecis(buton, 0.0, {})

        buton.bind("<Enter>", _gir, add="+")
        buton.bind("<Leave>", _cik, add="+")

    def _arayuz_olustur(self) -> None:
        # ================= SOL KENAR ÇUBUĞU =================
        sol_bar = self._kart(self, width=220)
        sol_bar.pack(side="left", fill="y", padx=(12, 8), pady=12)
        sol_bar.pack_propagate(False)

        logo_satir = ctk.CTkFrame(sol_bar, fg_color="transparent")
        logo_satir.pack(fill="x", padx=10, pady=(8, 6))

        btn_ayar = ctk.CTkButton(
            logo_satir,
            text="⚙",
            width=30,
            height=30,
            corner_radius=8,
            fg_color=BG_IC,
            hover_color=BG_HOVER,
            border_color=CYAN_KOYU,
            border_width=1,
            text_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=15),
            command=self._ayarlar_paneli_ac,
        )
        btn_ayar.pack(side="left", padx=(2, 4))

        logo_kutu = tk.Canvas(
            logo_satir, width=155, height=48, bg=BG_KART, highlightthickness=0
        )
        logo_kutu.pack(side="left")
        logo_kutu.create_text(
            79, 17, text="✦  J A R V I S", fill="#040208", font=(FONT_ANA, 14, "bold")
        )
        logo_kutu.create_text(
            77, 15, text="✦  J A R V I S", fill=YAZI, font=(FONT_ANA, 14, "bold")
        )
        logo_kutu.create_text(
            77, 36, text="COMMAND CENTER 3D", fill=CYAN, font=(FONT_ANA, 8, "bold")
        )

        btn_yeni = Buton3D(
            sol_bar,
            text="+  Yeni Sohbet",
            height=36,
            bg_parent=BG_KART,
            ust_bg=MAVI,
            hover_bg="#9333EA",
            kenar_renk=CYAN,
            metin_renk=YAZI,
            anchor="w",
            font_size=11,
            command=self._yeni_sohbet_baslat,
        )
        btn_yeni.pack(fill="x", padx=12, pady=(0, 6))

        menu_butonlari = [
            ("💬  Sohbet Geçmişi", "▸  Sohbet Geçmişi", self._gecmis_paneli_ac),
            ("📝  Notlarımı Göster", "▸  Notlarımı Göster", self._notlari_goster),
            ("🧹  Akışı Temizle", "▸  Akışı Temizle", self._akisi_temizle),
            ("📰  Haber Bülteni", "▸  Haber Bülteni", self._haber_paneli_ac),
            ("💳  Harcamalarım", "▸  Harcamalarım", self._harcama_paneli_ac),
            ("⚡  Hızlı Kontroller", "▸  Hızlı Kontroller", self._kontrol_paneli_ac),
        ]
        for normal_y, hover_y, cmd in menu_butonlari:
            b = Buton3D(
                sol_bar,
                text=normal_y,
                hover_text=hover_y,
                height=31,
                bg_parent=BG_KART,
                ust_bg="#140D2B",
                hover_bg=BG_HOVER,
                kenar_renk=CYAN_KOYU,
                metin_renk=YAZI_SOLUK,
                anchor="w",
                font_size=11,
                command=cmd,
            )
            b.pack(fill="x", padx=12, pady=2)

        # Hava Durumu Kartı (Tıklanabilir + Animasyonlu 3D Hover)
        self.hava_kart = ctk.CTkFrame(
            sol_bar,
            fg_color=BG_IC,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=14,
            cursor="hand2",
        )
        self.hava_kart.pack(fill="x", padx=12, pady=(4, 2))

        hava_ust = ctk.CTkFrame(self.hava_kart, fg_color="transparent")
        hava_ust.pack(fill="x", padx=10, pady=(5, 0))

        self.hava_ikon_canvas = tk.Canvas(
            hava_ust,
            width=40,
            height=36,
            bg=BG_IC,
            highlightthickness=0,
            cursor="hand2",
        )
        self.hava_ikon_canvas.pack(side="left")

        self.hava_derece_etiket = ctk.CTkLabel(
            hava_ust,
            text="--°C",
            font=ctk.CTkFont(family=FONT_ANA, size=20, weight="bold"),
            text_color=YAZI,
            cursor="hand2",
        )
        self.hava_derece_etiket.pack(side="right", padx=4)

        self.hava_sehir_etiket = ctk.CTkLabel(
            self.hava_kart,
            text="İSTANBUL",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=CYAN,
            cursor="hand2",
        )
        self.hava_sehir_etiket.pack(anchor="w", padx=12)

        self.hava_durum_etiket = ctk.CTkLabel(
            self.hava_kart,
            text="Yükleniyor...",
            font=ctk.CTkFont(family=FONT_ANA, size=10),
            text_color=YAZI_SOLUK,
            cursor="hand2",
        )
        self.hava_durum_etiket.pack(anchor="w", padx=12, pady=(0, 5))

        hava_elemanlar = (
            self.hava_kart,
            hava_ust,
            self.hava_ikon_canvas,
            self.hava_derece_etiket,
            self.hava_sehir_etiket,
            self.hava_durum_etiket,
        )
        for w in hava_elemanlar:
            w.bind("<Button-1>", lambda _e: self._hava_paneli_ac())
        self._hover_kart_bagla(
            self.hava_kart, BG_IC, BG_HOVER, CYAN_KOYU, CYAN, hava_elemanlar[1:]
        )

        # Medya Oynatıcı Kartı
        self.medya_kart = ctk.CTkFrame(
            sol_bar,
            fg_color=BG_IC,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=14,
        )
        self.medya_kart.pack(fill="x", padx=12, pady=(2, 2))

        medya_ust = ctk.CTkFrame(self.medya_kart, fg_color="transparent")
        medya_ust.pack(fill="x", padx=10, pady=(5, 0))

        medya_bilgi = ctk.CTkFrame(medya_ust, fg_color="transparent", cursor="hand2")
        medya_bilgi.pack(side="left", fill="x", expand=True)

        self.medya_baslik_etiket = ctk.CTkLabel(
            medya_bilgi,
            text="Medya Oynatılmıyor",
            anchor="w",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI,
            cursor="hand2",
        )
        self.medya_baslik_etiket.pack(fill="x")

        self.medya_sanatci_etiket = ctk.CTkLabel(
            medya_bilgi,
            text="Beklemede",
            anchor="w",
            font=ctk.CTkFont(family=FONT_ANA, size=10),
            text_color=YAZI_SOLUK,
            cursor="hand2",
        )
        self.medya_sanatci_etiket.pack(fill="x")

        for w in (medya_bilgi, self.medya_baslik_etiket, self.medya_sanatci_etiket):
            w.bind(
                "<Button-1>",
                lambda _e: threading.Thread(
                    target=medya_uygulamasini_ac, args=(self.medya_kaynak,), daemon=True
                ).start(),
            )

        ctk.CTkButton(
            medya_ust,
            text="-",
            width=22,
            height=22,
            corner_radius=6,
            fg_color=BG_KART,
            hover_color=BG_HOVER,
            text_color=CYAN,
            command=lambda: threading.Thread(
                target=ses_kontrol, args=("azalt", 2), daemon=True
            ).start(),
        ).pack(side="right", padx=(2, 0))
        ctk.CTkButton(
            medya_ust,
            text="+",
            width=22,
            height=22,
            corner_radius=6,
            fg_color=BG_KART,
            hover_color=BG_HOVER,
            text_color=CYAN,
            command=lambda: threading.Thread(
                target=ses_kontrol, args=("artir", 2), daemon=True
            ).start(),
        ).pack(side="right", padx=(2, 0))

        self.medya_cubuk = ctk.CTkProgressBar(
            self.medya_kart, height=4, progress_color=CYAN, fg_color=BG_ANA
        )
        self.medya_cubuk.set(0)
        self.medya_cubuk.pack(fill="x", padx=10, pady=(4, 2))

        sure_satir = ctk.CTkFrame(self.medya_kart, fg_color="transparent")
        sure_satir.pack(fill="x", padx=10)
        self.medya_sure_sol = ctk.CTkLabel(
            sure_satir,
            text="0:00",
            font=ctk.CTkFont(family=FONT_ANA, size=9),
            text_color=YAZI_SOLUK,
        )
        self.medya_sure_sol.pack(side="left")
        self.medya_sure_sag = ctk.CTkLabel(
            sure_satir,
            text="-0:00",
            font=ctk.CTkFont(family=FONT_ANA, size=9),
            text_color=YAZI_SOLUK,
        )
        self.medya_sure_sag.pack(side="right")

        tus_satir = ctk.CTkFrame(self.medya_kart, fg_color="transparent")
        tus_satir.pack(fill="x", padx=8, pady=(2, 5))
        for i in range(5):
            tus_satir.grid_columnconfigure(i, weight=1)

        def _tus(col, yazi, cmd):
            ctk.CTkButton(
                tus_satir,
                text=yazi,
                width=28,
                height=26,
                corner_radius=8,
                fg_color="transparent",
                hover_color=BG_HOVER,
                text_color=CYAN,
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=cmd,
            ).grid(row=0, column=col, padx=1)

        _tus(
            0,
            "⏮",
            lambda: threading.Thread(
                target=medya_kontrol, args=("onceki",), daemon=True
            ).start(),
        )
        _tus(
            1,
            "⏪",
            lambda: threading.Thread(
                target=medya_sar, args=(-10,), daemon=True
            ).start(),
        )
        self.medya_oynat_btn = ctk.CTkButton(
            tus_satir,
            text="▶",
            width=32,
            height=26,
            corner_radius=8,
            fg_color=MAVI,
            hover_color="#9333EA",
            text_color=YAZI,
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=lambda: threading.Thread(
                target=medya_kontrol, args=("oynat",), daemon=True
            ).start(),
        )
        self.medya_oynat_btn.grid(row=0, column=2, padx=1)
        _tus(
            3,
            "⏩",
            lambda: threading.Thread(target=medya_sar, args=(10,), daemon=True).start(),
        )
        _tus(
            4,
            "⏭",
            lambda: threading.Thread(
                target=medya_kontrol, args=("sonraki",), daemon=True
            ).start(),
        )

        # Sol Alt: VOICE STATUS
        ses_kart = self._kart(sol_bar)
        ses_kart.pack(side="bottom", fill="x", padx=10, pady=(2, 6))

        ctk.CTkLabel(
            ses_kart,
            text="VOICE STATUS",
            font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(pady=(4, 1))

        self.dalga_canvas = tk.Canvas(
            ses_kart, width=170, height=28, bg=BG_KART, highlightthickness=0
        )
        self.dalga_canvas.pack()
        self.dalga_cubuklari = []
        for i in range(16):
            x = 12 + i * 10
            bar = self.dalga_canvas.create_line(
                x, 14, x, 14, fill=CYAN, width=3, capstyle="round"
            )
            self.dalga_cubuklari.append(bar)

        self.ses_durum_etiketi = ctk.CTkLabel(
            ses_kart,
            text="Hazır",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=CYAN,
        )
        self.ses_durum_etiketi.pack(pady=(1, 2))

        Buton3D(
            ses_kart,
            text="🎙  KONUŞ",
            width=148,
            height=32,
            bg_parent=BG_KART,
            ust_bg=MAVI,
            hover_bg="#9333EA",
            kenar_renk=CYAN,
            metin_renk=YAZI,
            font_size=11,
            command=self.tek_sefer_dinle,
        ).pack(pady=2)

        self.sesli_yanit_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(
            ses_kart,
            text="Sesli Yanıt",
            variable=self.sesli_yanit_var,
            progress_color=MAVI,
            button_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=11),
        ).pack(anchor="w", padx=14, pady=(2, 1))

        self.surekli_dinle_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(
            ses_kart,
            text="Wake Word",
            variable=self.surekli_dinle_var,
            progress_color=MAVI,
            button_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=11),
        ).pack(anchor="w", padx=14, pady=(1, 1))
        self.el_kontrol_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(
            ses_kart,
            text="El Kontrolü",
            variable=self.el_kontrol_var,
            progress_color=MAVI,
            button_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=11),
            command=self._el_kontrol_degistir,
        ).pack(anchor="w", padx=14, pady=(1, 4))

        # ================= SAĞ ANA ALAN =================
        ana_alan = ctk.CTkFrame(self, fg_color="transparent")
        ana_alan.pack(side="right", fill="both", expand=True, padx=(2, 12), pady=12)

        # --- ÜST HEADER ---
        ust_bar = self._kart(ana_alan, height=62)
        ust_bar.pack(fill="x", pady=(0, 8))
        ust_bar.pack_propagate(False)

        self.header_scan_canvas = tk.Canvas(
            ust_bar, height=3, bg=BG_KART, highlightthickness=0
        )
        self.header_scan_canvas.pack(side="bottom", fill="x", padx=12, pady=(0, 2))

        durum_kapsayici = ctk.CTkFrame(
            ust_bar,
            fg_color=BG_IC,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=10,
        )
        durum_kapsayici.pack(side="left", padx=(14, 6), pady=10)
        l_sys = ctk.CTkLabel(
            durum_kapsayici,
            text="SYSTEM STATUS",
            font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
            text_color=YAZI_SOLUK,
        )
        l_sys.pack(side="left", padx=(10, 4), pady=5)
        self.status_dot_etiket = ctk.CTkLabel(
            durum_kapsayici,
            text="● OPTIMAL",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YESIL,
        )
        self.status_dot_etiket.pack(side="left", padx=(0, 10), pady=5)
        self._hover_kart_bagla(
            durum_kapsayici,
            BG_IC,
            BG_HOVER,
            CYAN_KOYU,
            YESIL,
            (l_sys, self.status_dot_etiket),
        )

        mail_kapsayici = ctk.CTkFrame(ust_bar, fg_color="transparent")
        mail_kapsayici.pack(side="left", padx=4, pady=4)

        self.mail_buton = Buton3D(
            mail_kapsayici,
            text="✉  Maillerim",
            width=114,
            height=34,
            bg_parent=BG_KART,
            ust_bg=BG_IC,
            hover_bg=BG_HOVER,
            kenar_renk=CYAN_KOYU,
            metin_renk=CYAN,
            font_size=11,
            command=lambda: webbrowser.open("https://mail.google.com"),
        )
        self.mail_buton.pack(padx=(0, 8), pady=(5, 4))

        self.mail_rozet = ctk.CTkLabel(
            mail_kapsayici,
            text="",
            fg_color=KIRMIZI,
            text_color=YAZI,
            corner_radius=8,
            height=18,
            font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
            cursor="hand2",
        )
        self.mail_rozet.bind(
            "<Button-1>", lambda _e: webbrowser.open("https://mail.google.com")
        )

        saat_kutu = ctk.CTkFrame(ust_bar, fg_color="transparent")
        saat_kutu.pack(side="left", expand=True)

        self.tarih_etiketi = ctk.CTkLabel(
            saat_kutu,
            text="--",
            font=ctk.CTkFont(family=FONT_ANA, size=10),
            text_color=YAZI_SOLUK,
        )
        self.tarih_etiketi.pack()
        self.saat_etiketi = ctk.CTkLabel(
            saat_kutu,
            text="00:00:00",
            font=ctk.CTkFont(family=FONT_ANA, size=20, weight="bold"),
            text_color=YAZI,
        )
        self.saat_etiketi.pack()

        self.ozel_gun_etiketi = ctk.CTkLabel(
            ust_bar,
            text="  ✦ Bugün: Yükleniyor...  ",
            fg_color=BG_IC,
            corner_radius=10,
            font=ctk.CTkFont(family=FONT_ANA, size=11),
            text_color=CYAN,
            cursor="hand2",
        )
        self.ozel_gun_etiketi.pack(side="left", padx=(0, 12), pady=12)
        self.ozel_gun_etiketi.bind("<Button-1>", lambda _e: self._haber_paneli_ac())

        self.operator_etiket = ctk.CTkLabel(
            ust_bar,
            text=f"Operator: {self.ayarlar.get('operator', 'Commander')}  ✦",
            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
            text_color=CYAN,
        )
        self.operator_etiket.pack(side="right", padx=16)

        # --- EN ALT: TALK TO JARVIS BARI ---
        alt_bar = self._kart(ana_alan, height=58)
        alt_bar.pack(side="bottom", fill="x", pady=(8, 0))
        alt_bar.pack_propagate(False)

        ctk.CTkButton(
            alt_bar,
            text="+",
            width=40,
            height=40,
            corner_radius=12,
            fg_color=BG_IC,
            hover_color=BG_HOVER,
            border_color=CYAN_KOYU,
            border_width=1,
            text_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=18, weight="bold"),
            command=self._dosya_sec,
        ).pack(side="left", padx=(10, 0), pady=8)

        self.giris_kutusu = ctk.CTkEntry(
            alt_bar,
            placeholder_text="Jarvis'e bir komut yazın veya 'Jarvis' diye seslenin...",
            height=40,
            fg_color=BG_ANA,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=12,
            font=ctk.CTkFont(family=FONT_ANA, size=13),
        )
        self.giris_kutusu.pack(side="left", fill="x", expand=True, padx=(8, 8), pady=8)
        self.giris_kutusu.bind("<Return>", lambda _e: self.metin_gonder())

        Buton3D(
            alt_bar,
            text="✦  GÖNDER",
            width=124,
            height=40,
            bg_parent=BG_KART,
            ust_bg=MAVI,
            hover_bg="#9333EA",
            kenar_renk=CYAN,
            metin_renk=YAZI,
            font_size=11,
            command=self.metin_gonder,
        ).pack(side="right", padx=(0, 10), pady=8)

        self.dosya_chip_bar = ctk.CTkFrame(
            ana_alan,
            fg_color=BG_IC,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=10,
            height=34,
        )
        self.dosya_etiket = ctk.CTkLabel(
            self.dosya_chip_bar,
            text="",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=CYAN,
        )
        self.dosya_etiket.pack(side="left", padx=12, pady=4)
        ctk.CTkButton(
            self.dosya_chip_bar,
            text="✕",
            width=26,
            height=24,
            corner_radius=6,
            fg_color="transparent",
            hover_color=BG_HOVER,
            text_color=AMBER,
            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
            command=self._dosya_kaldir,
        ).pack(side="right", padx=6, pady=4)

        # --- ORTA GÖVDE ---
        self.govde = ctk.CTkFrame(ana_alan, fg_color="transparent")
        self.govde.pack(fill="both", expand=True)

        # Sağ: Boydan boya LIVE INTELLIGENCE FEED
        feed_kart = self._kart(self.govde, width=370)
        feed_kart.pack(side="right", fill="y", padx=(8, 0))
        feed_kart.pack_propagate(False)

        feed_baslik = ctk.CTkFrame(feed_kart, fg_color="transparent")
        feed_baslik.pack(fill="x", padx=14, pady=(12, 6))
        ctk.CTkLabel(
            feed_baslik,
            text="LIVE INTELLIGENCE FEED",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(side="left")
        self.live_dot_etiket = ctk.CTkLabel(
            feed_baslik,
            text="● LIVE",
            font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
            text_color=YESIL,
        )
        self.live_dot_etiket.pack(side="right")

        self.sohbet_kutusu = ctk.CTkTextbox(
            feed_kart,
            wrap="word",
            fg_color=BG_ANA,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=12,
            font=ctk.CTkFont(family=FONT_ANA, size=13),
            state="disabled",
        )
        self.sohbet_kutusu.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.sohbet_kutusu.tag_config("zaman", foreground=YAZI_SOLUK)
        self.sohbet_kutusu.tag_config("jarvis_bas", foreground=CYAN)
        self.sohbet_kutusu.tag_config("user_bas", foreground=YESIL)
        self.sohbet_kutusu.tag_config("sys_bas", foreground=AMBER)
        self.sohbet_kutusu.tag_config("jarvis", foreground=CYAN, spacing1=2, spacing3=8)
        self.sohbet_kutusu.tag_config("user", foreground=YAZI, spacing1=2, spacing3=8)
        self.sohbet_kutusu.tag_config("sys", foreground=AMBER, spacing1=2, spacing3=8)

        # Sol Orta Alan
        merkez_alan = ctk.CTkFrame(self.govde, fg_color="transparent")
        merkez_alan.pack(side="left", fill="both", expand=True)

        # Alt: SYSTEM MONITOR
        mon_kart = self._kart(merkez_alan, height=150)
        mon_kart.pack(side="bottom", fill="x", pady=(8, 0))
        mon_kart.pack_propagate(False)

        ctk.CTkLabel(
            mon_kart,
            text="SYSTEM MONITOR",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(anchor="w", padx=14, pady=(10, 0))

        self.mon_canvas = tk.Canvas(
            mon_kart, height=110, bg=BG_KART, highlightthickness=0
        )
        self.mon_canvas.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self.mon_canvas.bind("<Configure>", lambda _e: self._sistem_monitor_ciz())

        # Üst: AI CORE OVERVIEW + CANLI MAÇLAR + 3D JARVIS KÜRESİ
        ust_merkez = ctk.CTkFrame(merkez_alan, fg_color="transparent")
        ust_merkez.pack(fill="both", expand=True)

        overview_kart = self._kart(ust_merkez, width=195)
        overview_kart.pack(side="left", fill="y", padx=(0, 8))
        overview_kart.pack_propagate(False)

        ctk.CTkLabel(
            overview_kart,
            text="AI CORE OVERVIEW",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(anchor="w", padx=14, pady=(10, 4))

        durumlar = [
            ("AI Core", "Active", CYAN),
            ("Voice", "Online", YESIL),
            ("Tools", f"{len(araclar)} Ready", CYAN),
            ("Memory", "Saved", YESIL),
            ("LLM", "Gemini 3.5", AMBER),
        ]
        for baslik, deger, renk in durumlar:
            satir = ctk.CTkFrame(
                overview_kart,
                fg_color=BG_IC,
                border_color=CYAN_KOYU,
                border_width=1,
                corner_radius=10,
            )
            satir.pack(fill="x", padx=10, pady=2)
            l1 = ctk.CTkLabel(
                satir,
                text=baslik,
                font=ctk.CTkFont(family=FONT_ANA, size=11),
                text_color=YAZI,
            )
            l1.pack(side="left", padx=10, pady=4)
            l2 = ctk.CTkLabel(
                satir,
                text=deger,
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                text_color=renk,
            )
            l2.pack(side="right", padx=10, pady=4)
            self._hover_kart_bagla(satir, BG_IC, BG_HOVER, CYAN_KOYU, CYAN, (l1, l2))

        ctk.CTkLabel(
            overview_kart,
            text="CANLI PİYASALAR",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(anchor="w", padx=14, pady=(8, 4))

        self.piyasa_etiketleri = {}
        piyasa_ogeleri = [
            ("dolar", "Dolar", "https://www.doviz.com/"),
            ("euro", "Euro", "https://www.doviz.com/"),
            ("altin", "G. Altın", "https://www.doviz.com/"),
            ("gumus", "Gümüş", "https://www.doviz.com/"),
            ("btc", "Bitcoin", "https://www.google.com/finance/quote/BTC-USD"),
        ]
        for anahtar, ad, link in piyasa_ogeleri:
            satir = ctk.CTkFrame(
                overview_kart,
                fg_color=BG_IC,
                border_color=CYAN_KOYU,
                border_width=1,
                corner_radius=10,
                cursor="hand2",
            )
            satir.pack(fill="x", padx=10, pady=2)
            l1 = ctk.CTkLabel(
                satir,
                text=ad,
                font=ctk.CTkFont(family=FONT_ANA, size=11),
                text_color=YAZI,
                cursor="hand2",
            )
            l1.pack(side="left", padx=10, pady=4)
            l2 = ctk.CTkLabel(
                satir,
                text="--",
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                text_color=CYAN,
                cursor="hand2",
            )
            l2.pack(side="right", padx=10, pady=4)
            self.piyasa_etiketleri[anahtar] = l2
            for w in (satir, l1, l2):
                w.bind("<Button-1>", lambda _e, u=link: webbrowser.open(u))
            self._hover_kart_bagla(satir, BG_IC, BG_HOVER, CYAN_KOYU, CYAN, (l1, l2))

        sag_bolum = ctk.CTkFrame(ust_merkez, fg_color="transparent")
        sag_bolum.pack(side="left", fill="both", expand=True)
        sag_bolum.grid_rowconfigure(0, weight=1)
        sag_bolum.grid_columnconfigure(0, weight=1)
        sag_bolum.grid_columnconfigure(1, weight=1)

        # Sol Yarı: CANLI MAÇLAR
        mac_kart = self._kart(sag_bolum)
        mac_kart.grid(row=0, column=0, padx=(0, 6), sticky="nsew")

        mac_ust = ctk.CTkFrame(mac_kart, fg_color="transparent")
        mac_ust.pack(fill="x", padx=12, pady=(10, 4))
        ctk.CTkLabel(
            mac_ust,
            text="⚽ CANLI MAÇLAR",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            text_color=YAZI_SOLUK,
        ).pack(side="left")

        ctk.CTkButton(
            mac_ust,
            text="Yenile",
            width=52,
            height=22,
            corner_radius=6,
            fg_color=BG_IC,
            hover_color=BG_HOVER,
            text_color=CYAN,
            font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
            command=lambda: threading.Thread(
                target=self._mac_verisi_cek, daemon=True
            ).start(),
        ).pack(side="right")

        self.mac_filtre = "TÜMÜ"
        filtre_bar = ctk.CTkFrame(mac_kart, fg_color="transparent")
        filtre_bar.pack(fill="x", padx=10, pady=(0, 4))
        self.mac_filtre_butonlari = {}
        for idx, f_ad in enumerate(["TÜMÜ", "TR", "DÜNYA"]):
            filtre_bar.grid_columnconfigure(idx, weight=1)
            fb = ctk.CTkButton(
                filtre_bar,
                text=f_ad,
                height=24,
                corner_radius=8,
                fg_color=MAVI if f_ad == "TÜMÜ" else BG_IC,
                hover_color="#9333EA",
                font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"),
                command=lambda ad=f_ad: self._mac_filtre_degistir(ad),
            )
            fb.grid(row=0, column=idx, padx=2, sticky="ew")
            self.mac_filtre_butonlari[f_ad] = fb

        self.mac_liste_frame = ctk.CTkScrollableFrame(
            mac_kart,
            fg_color=BG_ANA,
            border_color=CYAN_KOYU,
            border_width=1,
            corner_radius=12,
        )
        self.mac_liste_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.son_mac_verisi: list[dict] = []

        # Sağ Yarı: 3D JARVIS KÜRESİ
        kure_kart = self._kart(sag_bolum)
        kure_kart.grid(row=0, column=1, padx=(2, 0), sticky="nsew")

        self.kure_canvas = tk.Canvas(kure_kart, bg=BG_KART, highlightthickness=0)
        self.kure_canvas.pack(fill="both", expand=True, padx=6, pady=6)
        self.kure_canvas.bind("<Motion>", self._kure_fare_takip)
        self.kure_canvas.bind(
            "<Leave>",
            lambda _e: [
                setattr(self, "hedef_egim_x", 0.35),
                setattr(self, "hedef_ofset_y", 0.0),
            ],
        )

    def _sistem_ses_dinle(self) -> None:
        if pyaudio_wp is None or np is None:
            return
        pencere_1024 = np.hanning(1024).astype(np.float32)
        while not self._kapaniyor:
            if self.uykuda:
                time.sleep(0.3)
                continue
            try:
                with pyaudio_wp.PyAudio() as p:
                    wasapi = p.get_host_api_info_by_type(pyaudio_wp.paWASAPI)
                    hoparlor = p.get_device_info_by_index(wasapi["defaultOutputDevice"])
                    if not hoparlor.get("isLoopbackDevice"):
                        for lb in p.get_loopback_device_info_generator():
                            if hoparlor["name"] in lb["name"]:
                                hoparlor = lb
                                break
                    kanallar = max(1, int(hoparlor["maxInputChannels"]))
                    oran = int(hoparlor["defaultSampleRate"])
                    akis = p.open(
                        format=pyaudio_wp.paInt16,
                        channels=kanallar,
                        rate=oran,
                        input=True,
                        frames_per_buffer=1024,
                        input_device_index=hoparlor["index"],
                    )
                    try:
                        while not self.uykuda and not self._kapaniyor:
                            veri = akis.read(1024, exception_on_overflow=False)
                            ornekler = np.frombuffer(veri, dtype=np.int16).astype(
                                np.float32
                            )
                            if kanallar > 1:
                                ornekler = ornekler.reshape(-1, kanallar).mean(axis=1)
                            ornekler /= 32768.0
                            pencere = (
                                pencere_1024
                                if len(ornekler) == 1024
                                else np.hanning(len(ornekler)).astype(np.float32)
                            )
                            fft = np.abs(np.fft.rfft(ornekler * pencere))
                            secili = fft[2:74].reshape(18, 4).mean(axis=1)
                            degerler = np.clip(np.log1p(secili * 1.4) / 3.0, 0.0, 1.0)
                            simetrik = np.concatenate([degerler, degerler[::-1]])
                            for i in range(36):
                                self.ses_bantlari[i] = (
                                    self.ses_bantlari[i] * 0.62
                                    + float(simetrik[i]) * 0.38
                                )
                            self.ses_seviyesi = (
                                self.ses_seviyesi * 0.65
                                + float(np.mean(degerler[:6])) * 0.35
                            )
                    finally:
                        akis.stop_stream()
                        akis.close()
            except Exception as e:
                logger.debug("Ses yakalama sıfırlanıyor: %s", e)
                self.ses_bantlari = [b * 0.8 for b in self.ses_bantlari]
                self.ses_seviyesi *= 0.8
                time.sleep(2.5)

    def _dosya_sec(self) -> None:
        yollar = filedialog.askopenfilenames(
            title=f"Jarvis'e Dosya Yükle (Maks {MAX_DOSYA_ADET} dosya, {MAX_DOSYA_MB} MB)",
            filetypes=[
                (
                    "Desteklenen Dosyalar",
                    "*.png *.jpg *.jpeg *.webp *.pdf *.txt *.py *.json *.csv *.md *.html *.js *.css *.log",
                ),
                ("Tüm Dosyalar", "*.*"),
            ],
        )
        if not yollar:
            return

        limit_byte = MAX_DOSYA_MB * 1024 * 1024
        for yol in yollar:
            if len(self.secili_dosyalar) >= MAX_DOSYA_ADET:
                self.mesaj_ekle(
                    "SİSTEM",
                    f"En fazla {MAX_DOSYA_ADET} dosya yükleyebilirsiniz.",
                    "sys",
                    kaydet=False,
                )
                break
            if yol in self.secili_dosyalar:
                continue
            if os.path.getsize(yol) > limit_byte:
                self.mesaj_ekle(
                    "SİSTEM",
                    f"{os.path.basename(yol)} {MAX_DOSYA_MB} MB sınırını aşıyor, eklenmedi.",
                    "sys",
                    kaydet=False,
                )
                continue
            self.secili_dosyalar.append(yol)

        if self.secili_dosyalar:
            if len(self.secili_dosyalar) == 1:
                mb = os.path.getsize(self.secili_dosyalar[0]) / (1024 * 1024)
                ozet = f"📎 {os.path.basename(self.secili_dosyalar[0])} ({mb:.1f} MB)"
            else:
                adlar = ", ".join(os.path.basename(d) for d in self.secili_dosyalar[:3])
                ek = "..." if len(self.secili_dosyalar) > 3 else ""
                ozet = f"📎 {len(self.secili_dosyalar)}/{MAX_DOSYA_ADET} dosya: {adlar}{ek}"
            self.dosya_etiket.configure(text=ozet)
            self.dosya_chip_bar.pack(
                side="bottom", fill="x", pady=(6, 0), before=self.govde
            )

    def _dosya_kaldir(self) -> None:
        self.secili_dosyalar.clear()
        self.dosya_chip_bar.pack_forget()

    def _tepsi_ikon_olustur(self):
        if os.path.exists("jarvis_ikon.ico"):
            return Image.open("jarvis_ikon.ico")
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        ciz = ImageDraw.Draw(img)
        ciz.ellipse(
            (4, 4, 60, 60),
            fill=(16, 10, 34, 255),
            outline=(192, 132, 252, 255),
            width=4,
        )
        ciz.ellipse((16, 16, 48, 48), fill=(124, 58, 237, 255))
        ciz.ellipse((26, 26, 38, 38), fill=(245, 243, 255, 255))
        return img

    def _tepsi_baslat(self) -> None:
        if pystray is None or Image is None:
            return
        menu = pystray.Menu(
            pystray.MenuItem(
                "Jarvis'i Aç / Gizle",
                lambda _i, _m: self.after(0, self._pencere_ac_gizle),
                default=True,
            ),
            pystray.MenuItem(
                "Tamamen Kapat", lambda _i, _m: self.after(0, self._tamamen_kapat)
            ),
        )
        self.tepsi_ikonu = pystray.Icon(
            "JARVIS", self._tepsi_ikon_olustur(), "J.A.R.V.I.S // Command Center", menu
        )
        self.tepsi_ikonu.run_detached()

    def _tepsiye_kucult(self) -> None:
        if self.tepsi_ikonu is not None:
            self.uykuda = True
            self.withdraw()
        else:
            self.destroy()

    def _pencere_ac_gizle(self) -> None:
        if self.state() == "withdrawn" or not self.winfo_viewable():
            self.uykuda = False
            self.deiconify()
            self.lift()
            self.focus_force()
            self._mail_kontrol_et()
        else:
            self._tepsiye_kucult()

    def _el_kontrol_degistir(self) -> None:
        if self.el_kontrol_var.get():
            self.el_kontrol.baslat(
                lambda m: self.mesaj_ekle("EL KONTROL", m, "sys", kaydet=False)
            )
        else:
            self.el_kontrol.durdur()

    def _tamamen_kapat(self) -> None:
        self.el_kontrol.durdur()
        self._kapaniyor = True
        self._ekran_tampon_kaydet()
        if self.tepsi_ikonu is not None:
            try:
                self.tepsi_ikonu.stop()
            except Exception:
                pass
        self.destroy()
        os._exit(0)

    def _yeniden_baslat(self) -> None:
        self.el_kontrol.durdur()
        self._kapaniyor = True
        self._ekran_tampon_kaydet()
        if self.tepsi_ikonu is not None:
            try:
                self.tepsi_ikonu.stop()
            except Exception:
                pass
        if JarvisCommandCenter._mutex_kilidi:
            try:
                ctypes.windll.kernel32.CloseHandle(JarvisCommandCenter._mutex_kilidi)
                JarvisCommandCenter._mutex_kilidi = None
            except Exception:
                pass
        subprocess.Popen([sys.executable, *sys.argv])
        self.destroy()
        os._exit(0)

    def _global_kisayol_dinle(self) -> None:
        user32 = ctypes.windll.user32
        MOD_CONTROL = 0x0002
        MOD_NOREPEAT = 0x4000
        VK_SPACE = 0x20
        WM_HOTKEY = 0x0312
        if not user32.RegisterHotKey(None, 1, MOD_CONTROL | MOD_NOREPEAT, VK_SPACE):
            return
        try:
            msg = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == WM_HOTKEY and msg.wParam == 1:
                    self.after(0, self._pencere_ac_gizle)
        finally:
            user32.UnregisterHotKey(None, 1)

    def _ayarlari_yukle(self) -> dict:
        varsayilan = {
            "operator": "Commander",
            "sehir": "İstanbul",
            "ses_modeli": "tr-TR-AhmetNeural",
            "tema": "Lavanta Moru",
            "mail_adresi": "",
            "mail_sifre": "",
        }
        if os.path.exists("ayarlar.json"):
            try:
                with open("ayarlar.json", "r", encoding="utf-8") as f:
                    return {**varsayilan, **json.load(f)}
            except Exception:
                pass
        return varsayilan

    def _tam_ekran_degistir(self) -> None:
        self.tam_ekran = not self.tam_ekran
        self.attributes("-fullscreen", self.tam_ekran)

    def _tam_ekran_cik(self) -> None:
        if self.tam_ekran:
            self.tam_ekran = False
            self.attributes("-fullscreen", False)

    def _gun_ve_ulke_yukle(self) -> None:
        def _cek() -> None:
            import urllib.request

            self.ulke_adi, self.ulke_kodu = ulke_tespit_et()
            simdi = datetime.now()
            bugun_iso = simdi.strftime("%Y-%m-%d")
            gun_adlari = [
                "Pazartesi",
                "Salı",
                "Çarşamba",
                "Perşembe",
                "Cuma",
                "Cumartesi",
                "Pazar",
            ]
            ay_adlari = [
                "Ocak",
                "Şubat",
                "Mart",
                "Nisan",
                "Mayıs",
                "Haziran",
                "Temmuz",
                "Ağustos",
                "Eylül",
                "Ekim",
                "Kasım",
                "Aralık",
            ]
            bugun_tr = f"{simdi.day} {ay_adlari[simdi.month - 1]} {simdi.year}"
            gun_metni = ""

            # 1. Resmi Tatil API Kontrolü (Sıfır Halüsinasyon)
            try:
                url = f"https://date.nager.at/api/v3/PublicHolidays/{simdi.year}/{self.ulke_kodu}"
                istek = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0"}
                )
                with urllib.request.urlopen(istek, timeout=5) as r:
                    tatiller = json.loads(r.read().decode("utf-8"))
                for t in tatiller:
                    if t.get("date") == bugun_iso:
                        gun_metni = t.get("localName") or t.get("name") or ""
                        break
            except Exception as e:
                logger.debug("Resmi tatil API hatası: %s", e)

            # 2. Resmi tatil değilse Google Arama destekli gerçek özel gün kontrolü
            if not gun_metni:
                try:
                    yanit = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=(
                            f"İnternetten kontrol et: {bugun_tr} tarihinde Türkiye'de veya dünyada "
                            "kutlanan gerçek bir resmi/uluslararası özel gün var mı? "
                            "Varsa SADECE o günün kısa adını yaz (en fazla 4 kelime). "
                            "Eğer yoksa SADECE 'YOK' yaz, kesinlikle tahmin yürütme."
                        ),
                        config=types.GenerateContentConfig(
                            tools=[types.Tool(google_search=types.GoogleSearch())],
                        ),
                    )
                    aday = (yanit.text or "").strip().replace("*", "")
                    if aday and "YOK" not in aday.upper():
                        gun_metni = aday
                except Exception as e:
                    logger.warning("Özel gün kontrolü hatası: %s", e)

            if not gun_metni:
                gun_metni = f"{gun_adlari[simdi.weekday()]} • Normal Gün"

            self.after(
                0,
                lambda m=gun_metni: self.ozel_gun_etiketi.configure(
                    text=f"  ✦ Bugün: {m[:36]}  "
                ),
            )

        threading.Thread(target=_cek, daemon=True).start()

    def mesaj_ekle(
        self, kim: str, metin: str, tag: str = "user", kaydet: bool = True
    ) -> None:
        if kaydet:
            mesaj_kaydet(self.hafiza, self.aktif_sohbet_id, kim, metin, tag)

        saat_str = datetime.now().strftime("%H:%M")
        baslik_tag = (
            "jarvis_bas"
            if tag == "jarvis"
            else ("sys_bas" if tag == "sys" else "user_bas")
        )

        def _ekle() -> None:
            self.sohbet_kutusu.configure(state="normal")
            self.sohbet_kutusu.insert("end", f"{saat_str} ", "zaman")
            self.sohbet_kutusu.insert("end", f"▸ {kim}\n", baslik_tag)
            self.sohbet_kutusu.insert("end", f"{metin}\n\n", tag)
            self.sohbet_kutusu.see("end")
            self.sohbet_kutusu.configure(state="disabled")

        self.after(0, _ekle)

    def durum_guncelle(self, metin: str, renk: str = YESIL, hiz: int = 1) -> None:
        def _guncelle() -> None:
            self.aktif_renk = renk
            self.hiz = h
            self.ses_durum_etiketi.configure(text=metin, text_color=renk)

        self.after(0, _guncelle)

    def metin_gonder(self) -> None:
        girdi = self.giris_kutusu.get().strip()
        dosyalar = list(self.secili_dosyalar)
        if not girdi and not dosyalar:
            return
        if dosyalar and not girdi:
            girdi = (
                "Bu dosyaları incele ve özetle."
                if len(dosyalar) > 1
                else "Bu dosyayı incele ve özetle."
            )

        self.giris_kutusu.delete(0, "end")
        self._dosya_kaldir()
        op = self.ayarlar.get("operator", "Commander").upper()
        gorunen = (
            f"📎 [{', '.join(os.path.basename(d) for d in dosyalar)}] {girdi}"
            if dosyalar
            else girdi
        )
        self.mesaj_ekle(op, gorunen, "user")
        threading.Thread(
            target=self._jarvis_yanitla, args=(girdi, dosyalar), daemon=True
        ).start()

    def tek_sefer_dinle(self) -> None:
        def _dinle() -> None:
            self.konusuyor.set()
            self.durum_guncelle("Dinliyorum...", CYAN, hiz=2)
            metin = dinle(sessiz=True)
            self.konusuyor.clear()
            if metin:
                op = self.ayarlar.get("operator", "Commander").upper()
                self.mesaj_ekle(f"{op} (SES)", metin, "user")
                self._jarvis_yanitla(metin)
            else:
                self.durum_guncelle("Hazır", YESIL, hiz=1)

        threading.Thread(target=_dinle, daemon=True).start()

    def _arka_plan_mikrofon(self) -> None:
        while not self._kapaniyor:
            if not self.surekli_dinle_var.get() or self.konusuyor.is_set():
                time.sleep(0.25)
                continue

            metin = dinle(sessiz=True)
            if not metin or self.konusuyor.is_set():
                continue

            komut = metin.lower()
            uyandi_mi = any(k in komut for k in UYANDIRMA_KELIMELERI)
            aktif_pencere = (time.time() - self.son_etkilesim) < AKTIF_KALMA_SURESI
            if uyandi_mi or aktif_pencere:
                op = self.ayarlar.get("operator", "Commander").upper()
                self.mesaj_ekle(f"{op} (SES)", metin, "user")
                self._jarvis_yanitla(metin)

    def _jarvis_yanitla(
        self, girdi: str, dosya_yollari: list[str] | None = None
    ) -> None:
        with self.islem_kilidi:
            self.konusuyor.set()
            self.durum_guncelle("Analiz ediliyor...", SARI, hiz=3)
            try:
                metin_parcalari = []
                ikili_parcalar = []
                metin_uzantilari = {
                    ".txt",
                    ".py",
                    ".json",
                    ".csv",
                    ".md",
                    ".html",
                    ".css",
                    ".js",
                    ".log",
                    ".xml",
                    ".yaml",
                    ".yml",
                    ".ini",
                    ".env",
                }

                for yol in dosya_yollari or []:
                    if not os.path.exists(yol):
                        continue
                    uzanti = os.path.splitext(yol)[1].lower()
                    if uzanti in metin_uzantilari:
                        with open(yol, "r", encoding="utf-8", errors="replace") as f:
                            metin_parcalari.append(
                                f"--- {os.path.basename(yol)} ---\n{f.read()[:20000]}"
                            )
                    else:
                        mime_tipi = (
                            mimetypes.guess_type(yol)[0] or "application/octet-stream"
                        )
                        with open(yol, "rb") as f:
                            ikili_parcalar.append(
                                types.Part.from_bytes(
                                    data=f.read(), mime_type=mime_tipi
                                )
                            )

                tam_metin = (
                    girdi
                    if not metin_parcalari
                    else f"{chr(10).join(metin_parcalari)}\n\nKullanıcı sorusu: {girdi}"
                )
                icerik = [tam_metin, *ikili_parcalar] if ikili_parcalar else tam_metin

                try:
                    response = self.chat.send_message(icerik)
                except Exception as ilk_hata:
                    logger.warning(
                        "Gemini ilk deneme başarısız, yeniden deneniyor: %s", ilk_hata
                    )
                    time.sleep(0.8)
                    response = self.chat.send_message(icerik)

                cevap = response.text
                self.mesaj_ekle("J.A.R.V.I.S", cevap, "jarvis")

                if self.sesli_yanit_var.get():
                    self.durum_guncelle("Konuşuyor...", SARI, hiz=4)
                    konus(cevap)

                self.son_etkilesim = time.time()
            except Exception as e:
                logger.exception("Jarvis yanıt hatası: %s", e)
                self.hata_bitis = time.time() + 4.0
                self.durum_guncelle("Hata!", KIRMIZI, hiz=4)
                self.mesaj_ekle("SİSTEM", f"Hata: {e}", "sys", kaydet=False)
            finally:
                time.sleep(0.3)
                self.konusuyor.clear()
                if time.time() >= self.hata_bitis:
                    self.durum_guncelle("Hazır", YESIL, hiz=1)


def _tek_ornek_kontrol() -> bool:
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32
    mutex = kernel32.CreateMutexW(None, False, "JarvisCommandCenter_TekOrnek")
    if kernel32.GetLastError() == 183:
        hwnd = user32.FindWindowW(None, "J.A.R.V.I.S // COMMAND CENTER 3D")
        if hwnd:
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
        return False
    JarvisCommandCenter._mutex_kilidi = mutex
    return True


if __name__ == "__main__":
    if not _tek_ornek_kontrol():
        sys.exit(0)
    app = JarvisCommandCenter()
    app.mainloop()