import json
import os
import threading
import time
import tkinter as tk
import webbrowser
from datetime import datetime
import customtkinter as ctk

import voice
from memory import hafiza_kaydet, sohbet_sil
from tools import (
    bilgisayari_kilitle,
    cop_kutusunu_bosalt,
    ekran_goruntusu_al,
    guc_kontrol,
    haberleri_getir,
    harcama_ekle,
    harcama_ozet_hesapla,
    harcamalari_kaydet,
    harcamalari_yukle,
    hava_durumu_detay,
    masaustunu_goster,
    medya_bilgisi_al,
    parlaklik_ayarla,
    piyasa_verileri_al,
    windows_ayar_ac,
)
from .tema import (
    TEMALAR,
    AMBER,
    BG_ANA,
    BG_HOVER,
    BG_IC,
    BG_KART,
    CYAN,
    CYAN_KOYU,
    FONT_ANA,
    MAVI,
    YAZI,
    YAZI_SOLUK,
    YESIL,
)


class YanPanellerMixin:
    def _ayarlar_paneli_ac(self) -> None:
        if self.ayar_penceresi is not None and self.ayar_penceresi.winfo_exists():
            self.ayar_penceresi.lift()
            self.ayar_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // AYARLAR")
        pencere.geometry("460x680")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.ayar_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text="⚙  SİSTEM VE HESAP AYARLARI",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(16, 10))

        kart = self._kart(pencere)
        kart.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        ctk.CTkLabel(kart, text="Operatör Adı", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(12, 2))
        op_giris = ctk.CTkEntry(kart, fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        op_giris.insert(0, self.ayarlar.get("operator", "Commander"))
        op_giris.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(kart, text="Bulunduğun Şehir", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(4, 2))
        sehir_giris = ctk.CTkEntry(kart, fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        sehir_giris.insert(0, self.ayarlar.get("sehir", "İstanbul"))
        sehir_giris.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(kart, text="Jarvis Ses Tonu", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(4, 2))
        ses_secim = ctk.CTkOptionMenu(
            kart,
            values=["Ahmet (Erkek)", "Emel (Kadın)"],
            fg_color=BG_IC,
            button_color=MAVI,
            button_hover_color="#9333EA",
            font=ctk.CTkFont(family=FONT_ANA, size=12),
        )
        ses_secim.set("Emel (Kadın)" if "Emel" in self.ayarlar.get("ses_modeli", "") else "Ahmet (Erkek)")
        ses_secim.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(kart, text="Arayüz Teması", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(4, 2))
        tema_secim = ctk.CTkOptionMenu(
            kart,
            values=list(TEMALAR.keys()),
            fg_color=BG_IC,
            button_color=MAVI,
            button_hover_color=BG_HOVER,
            font=ctk.CTkFont(family=FONT_ANA, size=12),
        )
        tema_secim.set(self.ayarlar.get("tema", "Lavanta Moru"))
        tema_secim.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(kart, text="Gmail Adresi (Bildirim Sayısı İçin)", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(4, 2))
        mail_giris = ctk.CTkEntry(kart, placeholder_text="ornek@gmail.com", fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        mail_giris.insert(0, self.ayarlar.get("mail_adresi", ""))
        mail_giris.pack(fill="x", padx=16, pady=(0, 8))

        ctk.CTkLabel(kart, text="Gmail Uygulama Şifresi (16 Haneli)", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=16, pady=(4, 2))
        mail_sifre_giris = ctk.CTkEntry(kart, show="*", placeholder_text="abcd efgh ijkl mnop", fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        mail_sifre_giris.insert(0, self.ayarlar.get("mail_sifre", ""))
        mail_sifre_giris.pack(fill="x", padx=16, pady=(0, 10))

        mevcut_key = os.getenv("GEMINI_API_KEY", "")
        maskeli_key = f"{mevcut_key[:6]}...{mevcut_key[-4:]}" if len(mevcut_key) > 12 else "***"
        hesap_kutu = ctk.CTkFrame(kart, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10)
        hesap_kutu.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(
            hesap_kutu,
            text=f"Model: Gemini 3.5 Flash Lite\nAPI Anahtarı: {maskeli_key}\nKonum: {self.ulke_adi} ({self.ulke_kodu})",
            justify="left",
            font=ctk.CTkFont(family=FONT_ANA, size=11),
            text_color=YAZI_SOLUK,
        ).pack(anchor="w", padx=12, pady=8)

        durum_lbl = ctk.CTkLabel(kart, text="", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YESIL)
        durum_lbl.pack(pady=(4, 0))

        def kaydet() -> None:
            eski_tema = self.ayarlar.get("tema", "Lavanta Moru")
            yeni_op = op_giris.get().strip() or "Commander"
            yeni_sehir = sehir_giris.get().strip() or "İstanbul"
            yeni_ses = "tr-TR-EmelNeural" if "Emel" in ses_secim.get() else "tr-TR-AhmetNeural"
            yeni_tema = tema_secim.get()
            yeni_mail = mail_giris.get().strip()
            yeni_mail_sifre = mail_sifre_giris.get().replace(" ", "").strip()

            self.ayarlar = {
                "operator": yeni_op,
                "sehir": yeni_sehir,
                "ses_modeli": yeni_ses,
                "tema": yeni_tema,
                "mail_adresi": yeni_mail,
                "mail_sifre": yeni_mail_sifre,
            }
            gecici_yol = "ayarlar.json.tmp"
            with open(gecici_yol, "w", encoding="utf-8") as f:
                json.dump(self.ayarlar, f, ensure_ascii=False, indent=2)
            os.replace(gecici_yol, "ayarlar.json")

            if yeni_tema != eski_tema:
                durum_lbl.configure(text="✓ Tema uygulanıyor, yeniden başlatılıyor...")
                self.after(300, self._yeniden_baslat)
                return

            self.operator_etiket.configure(text=f"Operator: {yeni_op}  ✦")
            self.hava_sehri = yeni_sehir
            voice.SES_MODELI = yeni_ses
            self.chat = self._gemini_chat_olustur(self.hafiza["sohbetler"][self.aktif_sohbet_id]["mesajlar"])
            self._hava_guncelle_baslat()
            self._mail_kontrol_et()
            durum_lbl.configure(text="✓ Ayarlar kaydedildi ve uygulandı!")

        ctk.CTkButton(
            kart,
            text="KAYDET VE UYGULA",
            height=38,
            corner_radius=10,
            fg_color=MAVI,
            hover_color=BG_HOVER,
            text_color=YAZI,
            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
            command=kaydet,
        ).pack(fill="x", padx=16, pady=12)

    def _gecmis_paneli_ac(self) -> None:
        if self.gecmis_penceresi is not None and self.gecmis_penceresi.winfo_exists():
            self.gecmis_penceresi.lift()
            self.gecmis_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // SOHBET GEÇMİŞİ")
        pencere.geometry("460x540")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.gecmis_penceresi = pencere

        ust = ctk.CTkFrame(pencere, fg_color="transparent")
        ust.pack(fill="x", padx=14, pady=(14, 8))

        ctk.CTkLabel(
            ust,
            text="SOHBET GEÇMİŞİ",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(side="left")

        ctk.CTkButton(
            ust,
            text="+ Yeni Sohbet",
            width=110,
            height=32,
            corner_radius=10,
            fg_color=MAVI,
            hover_color="#9333EA",
            text_color=YAZI,
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=lambda: [self._yeni_sohbet_baslat(), listeyi_doldur()],
        ).pack(side="right")

        liste = ctk.CTkScrollableFrame(pencere, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
        liste.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        def sohbet_sec(sid: str) -> None:
            self.aktif_sohbet_id = sid
            self.hafiza["aktif_id"] = sid
            hafiza_kaydet(self.hafiza)
            self.chat = self._gemini_chat_olustur(self.hafiza["sohbetler"][sid]["mesajlar"])
            self._sohbeti_ekrana_yukle(sid)
            pencere.destroy()

        def sohbeti_sil(sid: str) -> None:
            yeni_aktif = sohbet_sil(self.hafiza, sid)
            self.aktif_sohbet_id = yeni_aktif
            self.chat = self._gemini_chat_olustur(self.hafiza["sohbetler"][yeni_aktif]["mesajlar"])
            self._sohbeti_ekrana_yukle(yeni_aktif)
            listeyi_doldur()

        def listeyi_doldur() -> None:
            for w in liste.winfo_children():
                w.destroy()

            sohbetler = list(self.hafiza["sohbetler"].items())
            for sid, veri in reversed(sohbetler):
                aktif_mi = sid == self.aktif_sohbet_id
                kart = ctk.CTkFrame(
                    liste,
                    fg_color=BG_HOVER if aktif_mi else BG_IC,
                    border_color=CYAN if aktif_mi else CYAN_KOYU,
                    border_width=1,
                    corner_radius=12,
                    cursor="hand2",
                )
                kart.pack(fill="x", padx=6, pady=5)

                sol = ctk.CTkFrame(kart, fg_color="transparent")
                sol.pack(side="left", fill="both", expand=True, padx=10, pady=8)

                l_baslik = ctk.CTkLabel(sol, text=veri["baslik"], anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=YAZI, cursor="hand2")
                l_baslik.pack(fill="x")
                l_tarih = ctk.CTkLabel(sol, text=f"{veri['tarih']} • {len(veri['mesajlar'])} mesaj", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=YAZI_SOLUK, cursor="hand2")
                l_tarih.pack(fill="x")

                for w in (kart, sol, l_baslik, l_tarih):
                    w.bind("<Button-1>", lambda _e, s=sid: sohbet_sec(s))

                ctk.CTkButton(
                    kart,
                    text="Sil",
                    width=50,
                    height=28,
                    corner_radius=8,
                    fg_color="#3B1228",
                    hover_color="#5C1A3D",
                    text_color="#F9A8D4",
                    font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                    command=lambda s=sid: sohbeti_sil(s),
                ).pack(side="right", padx=8)

        listeyi_doldur()

    def _kontrol_paneli_ac(self) -> None:
        if self.kontrol_penceresi is not None and self.kontrol_penceresi.winfo_exists():
            self.kontrol_penceresi.lift()
            self.kontrol_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // HIZLI KONTROLLER")
        pencere.geometry("480x540")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.kontrol_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text="WINDOWS HIZLI KONTROLLER",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(14, 10))

        durum_lbl = ctk.CTkLabel(pencere, text="Komut bekliyor...", font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YESIL)

        def calistir(fn, *args) -> None:
            def _is() -> None:
                sonuc = fn(*args)
                self.after(0, lambda: durum_lbl.configure(text=sonuc))
            threading.Thread(target=_is, daemon=True).start()

        parlak_kart = self._kart(pencere)
        parlak_kart.pack(fill="x", padx=16, pady=(0, 10))
        ctk.CTkLabel(parlak_kart, text="EKRAN PARLAKLIĞI", font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"), text_color=YAZI_SOLUK).pack(anchor="w", padx=14, pady=(10, 4))

        parlak_satir = ctk.CTkFrame(parlak_kart, fg_color="transparent")
        parlak_satir.pack(fill="x", padx=14, pady=(0, 12))
        parlak_deger = ctk.CTkLabel(parlak_satir, text="%70", width=42, font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=CYAN)
        parlak_deger.pack(side="right")

        slider = ctk.CTkSlider(
            parlak_satir,
            from_=0,
            to=100,
            number_of_steps=20,
            progress_color=MAVI,
            button_color=CYAN,
            command=lambda v: parlak_deger.configure(text=f"%{int(v)}"),
        )
        slider.set(70)
        slider.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(
            parlak_satir,
            text="Uygula",
            width=70,
            height=28,
            corner_radius=8,
            fg_color=MAVI,
            hover_color="#9333EA",
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=lambda: calistir(parlaklik_ayarla, int(slider.get())),
        ).pack(side="right", padx=(0, 8))

        grid_kart = self._kart(pencere)
        grid_kart.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        grid_kart.grid_columnconfigure(0, weight=1)
        grid_kart.grid_columnconfigure(1, weight=1)

        butonlar = [
            ("Ekran Süresi Raporu", self._ekran_suresi_paneli_ac),
            ("PC Sağlık Karnesi", self._saglik_paneli_ac),
            ("Ekran Görüntüsü Al", lambda: calistir(ekran_goruntusu_al)),
            ("Çöp Kutusunu Boşalt", lambda: calistir(cop_kutusunu_bosalt)),
            ("Masaüstünü Göster", lambda: calistir(masaustunu_goster)),
            ("Görev Yöneticisi", lambda: calistir(windows_ayar_ac, "gorev_yoneticisi")),
            ("Wi-Fi Ayarları", lambda: calistir(windows_ayar_ac, "wifi")),
            ("Bluetooth Ayarları", lambda: calistir(windows_ayar_ac, "bluetooth")),
            ("Gece Işığı", lambda: calistir(windows_ayar_ac, "gece_isigi")),
            ("Bilgisayarı Kilitle", lambda: calistir(bilgisayari_kilitle)),
            ("Uyku Modu", lambda: calistir(guc_kontrol, "uyku")),
            ("30 Dk Sonra Kapat", lambda: calistir(guc_kontrol, "kapat", 30)),
            ("60 Dk Sonra Kapat", lambda: calistir(guc_kontrol, "kapat", 60)),
            ("Kapatmayı İptal Et", lambda: calistir(guc_kontrol, "iptal")),
        ]
        for idx, (metin, cmd) in enumerate(butonlar):
            ctk.CTkButton(
                grid_kart,
                text=metin,
                height=36,
                corner_radius=10,
                fg_color=BG_IC,
                hover_color=BG_HOVER,
                border_color=CYAN_KOYU,
                border_width=1,
                text_color=YAZI,
                font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                command=cmd,
            ).grid(row=idx // 2, column=idx % 2, padx=8, pady=6, sticky="ew")

        durum_lbl.pack(pady=(0, 12))

    def _harcama_paneli_ac(self) -> None:
        if self.harcama_penceresi is not None and self.harcama_penceresi.winfo_exists():
            self.harcama_penceresi.lift()
            self.harcama_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // HARCAMALARIM")
        pencere.geometry("560x620")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.harcama_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text="HARCAMA TAKİBİ",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(14, 8))

        ozet_bar = ctk.CTkFrame(pencere, fg_color="transparent")
        ozet_bar.pack(fill="x", padx=14, pady=(0, 8))
        for i in range(3):
            ozet_bar.grid_columnconfigure(i, weight=1)

        ozet_lbl = {}
        for idx, (k, baslik) in enumerate([("gun", "BUGÜN"), ("hafta", "BU HAFTA"), ("ay", "BU AY")]):
            kutu = self._kart(ozet_bar)
            kutu.grid(row=0, column=idx, padx=4, sticky="nsew")
            ctk.CTkLabel(kutu, text=baslik, font=ctk.CTkFont(family=FONT_ANA, size=10, weight="bold"), text_color=YAZI_SOLUK).pack(pady=(8, 2))
            lbl = ctk.CTkLabel(kutu, text="0.00 ₺", font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"), text_color=CYAN)
            lbl.pack(pady=(0, 8))
            ozet_lbl[k] = lbl

        ekle_kart = self._kart(pencere)
        ekle_kart.pack(fill="x", padx=14, pady=(0, 8))

        aciklama_giris = ctk.CTkEntry(ekle_kart, placeholder_text="Açıklama (örn: Kahve)", fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        aciklama_giris.pack(side="left", fill="x", expand=True, padx=(10, 4), pady=10)

        tutar_giris = ctk.CTkEntry(ekle_kart, placeholder_text="Tutar", width=80, fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        tutar_giris.pack(side="left", padx=4, pady=10)

        tarih_giris = ctk.CTkEntry(ekle_kart, width=95, fg_color=BG_ANA, border_color=CYAN_KOYU, font=ctk.CTkFont(family=FONT_ANA, size=12))
        tarih_giris.insert(0, datetime.now().strftime("%d.%m.%Y"))
        tarih_giris.pack(side="left", padx=4, pady=10)

        liste = ctk.CTkScrollableFrame(pencere, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
        liste.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        def kayit_sil(idx: int) -> None:
            kayitlar = harcamalari_yukle()
            if 0 <= idx < len(kayitlar):
                kayitlar.pop(idx)
                harcamalari_kaydet(kayitlar)
            yenile()

        def yenile() -> None:
            kayitlar = harcamalari_yukle()
            g, h, a = harcama_ozet_hesapla(kayitlar)
            ozet_lbl["gun"].configure(text=f"{g:,.2f} ₺".replace(",", "."))
            ozet_lbl["hafta"].configure(text=f"{h:,.2f} ₺".replace(",", "."))
            ozet_lbl["ay"].configure(text=f"{a:,.2f} ₺".replace(",", "."))

            for w in liste.winfo_children():
                w.destroy()

            if not kayitlar:
                ctk.CTkLabel(liste, text="Henüz kayıtlı harcama yok.", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=YAZI_SOLUK).pack(pady=30)
                return

            sirali = sorted(enumerate(kayitlar), key=lambda x: (x[1].get("tarih", ""), x[1].get("saat", "")), reverse=True)
            for orijinal_idx, item in sirali:
                satir = ctk.CTkFrame(liste, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10)
                satir.pack(fill="x", padx=6, pady=4)

                sol = ctk.CTkFrame(satir, fg_color="transparent")
                sol.pack(side="left", fill="x", expand=True, padx=10, pady=6)
                ctk.CTkLabel(sol, text=item.get("aciklama", "Harcama"), anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=YAZI).pack(fill="x")
                ctk.CTkLabel(sol, text=f"{item.get('tarih', '')} • {item.get('saat', '')}", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=YAZI_SOLUK).pack(fill="x")

                ctk.CTkButton(
                    satir,
                    text="Sil",
                    width=46,
                    height=26,
                    corner_radius=8,
                    fg_color="#3B1228",
                    hover_color="#5C1A3D",
                    text_color="#F9A8D4",
                    font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
                    command=lambda idx=orijinal_idx: kayit_sil(idx),
                ).pack(side="right", padx=(4, 8))

                ctk.CTkLabel(satir, text=f"{float(item.get('tutar', 0)):.2f} ₺", font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=CYAN).pack(side="right", padx=8)

        def kayit_ekle() -> None:
            aciklama = aciklama_giris.get().strip()
            tutar_str = tutar_giris.get().strip().replace(",", ".")
            tarih_str = tarih_giris.get().strip()
            try:
                tutar = float(tutar_str)
            except ValueError:
                return
            if not aciklama or tutar <= 0:
                return
            harcama_ekle(aciklama, tutar, tarih_str)
            aciklama_giris.delete(0, "end")
            tutar_giris.delete(0, "end")
            yenile()

        ctk.CTkButton(
            ekle_kart,
            text="+ EKLE",
            width=75,
            corner_radius=10,
            fg_color=MAVI,
            hover_color="#9333EA",
            text_color=YAZI,
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=kayit_ekle,
        ).pack(side="right", padx=(4, 10), pady=10)

        tutar_giris.bind("<Return>", lambda _e: kayit_ekle())
        yenile()

    def _haber_paneli_ac(self) -> None:
        if self.haber_penceresi is not None and self.haber_penceresi.winfo_exists():
            self.haber_penceresi.lift()
            self.haber_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // HABER BÜLTENİ")
        pencere.geometry("720x600")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.haber_penceresi = pencere

        ctk.CTkLabel(
            pencere,
            text=f"GÜNLÜK HABER BÜLTENİ • {self.ulke_adi.upper()} & DÜNYA",
            font=ctk.CTkFont(family=FONT_ANA, size=15, weight="bold"),
            text_color=CYAN,
        ).pack(pady=(14, 8))

        sekme_bar = ctk.CTkFrame(pencere, fg_color="transparent")
        sekme_bar.pack(fill="x", padx=14, pady=(0, 8))

        liste = ctk.CTkScrollableFrame(pencere, fg_color=BG_KART, border_color=CYAN_KOYU, border_width=1, corner_radius=14)
        liste.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        durum = {"bolge": "ulke", "adet": 5}

        def haberleri_yukle(bolge: str | None = None, adet: int | None = None) -> None:
            if bolge:
                durum["bolge"] = bolge
                durum["adet"] = 5
            if adet:
                durum["adet"] = adet

            btn_ulke.configure(fg_color=MAVI if durum["bolge"] == "ulke" else BG_IC)
            btn_dunya.configure(fg_color=MAVI if durum["bolge"] == "dunya" else BG_IC)

            for w in liste.winfo_children():
                w.destroy()
            ctk.CTkLabel(liste, text="Manşetler yükleniyor...", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=YAZI_SOLUK).pack(pady=30)

            def _cek() -> None:
                veriler = haberleri_getir(durum["bolge"], durum["adet"], self.ulke_kodu)

                def _ciz() -> None:
                    for w in liste.winfo_children():
                        w.destroy()
                    if not veriler:
                        ctk.CTkLabel(liste, text="Haberler alınamadı.", font=ctk.CTkFont(family=FONT_ANA, size=12), text_color=AMBER).pack(pady=30)
                        return

                    for idx, h in enumerate(veriler, 1):
                        kart = ctk.CTkFrame(liste, fg_color=BG_IC, border_color=CYAN_KOYU, border_width=1, corner_radius=10, cursor="hand2")
                        kart.pack(fill="x", padx=6, pady=5)
                        l1 = ctk.CTkLabel(kart, text=f"{idx}. {h['baslik']}", anchor="w", justify="left", wraplength=620, font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"), text_color=YAZI, cursor="hand2")
                        l1.pack(fill="x", padx=12, pady=(8, 2))
                        l2 = ctk.CTkLabel(kart, text=f"Kaynak: {h['kaynak']}  •  Okumak için tıkla", anchor="w", font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=CYAN, cursor="hand2")
                        l2.pack(fill="x", padx=12, pady=(0, 8))
                        for w in (kart, l1, l2):
                            w.bind("<Button-1>", lambda _e, url=h["link"]: webbrowser.open(url))

                    if durum["adet"] < 15:
                        ctk.CTkButton(
                            liste,
                            text="Daha Fazla Gör (15 Manşet)",
                            height=36,
                            corner_radius=10,
                            fg_color=MAVI,
                            hover_color="#9333EA",
                            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
                            command=lambda: haberleri_yukle(adet=15),
                        ).pack(pady=10)

                self.after(0, _ciz)

            threading.Thread(target=_cek, daemon=True).start()

        btn_ulke = ctk.CTkButton(
            sekme_bar,
            text=f"Bugün {self.ulke_adi}'de Ne Oldu?",
            height=38,
            corner_radius=10,
            fg_color=MAVI,
            hover_color="#9333EA",
            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
            command=lambda: haberleri_yukle(bolge="ulke"),
        )
        btn_ulke.pack(side="left", fill="x", expand=True, padx=(0, 6))

        btn_dunya = ctk.CTkButton(
            sekme_bar,
            text="Bugün Dünyada Ne Oldu?",
            height=38,
            corner_radius=10,
            fg_color=BG_IC,
            hover_color="#9333EA",
            font=ctk.CTkFont(family=FONT_ANA, size=12, weight="bold"),
            command=lambda: haberleri_yukle(bolge="dunya"),
        )
        btn_dunya.pack(side="right", fill="x", expand=True, padx=(6, 0))

        haberleri_yukle("ulke", 5)

    def _notlari_goster(self) -> None:
        if os.path.exists("notlar.txt"):
            with open("notlar.txt", "r", encoding="utf-8") as f:
                icerik = f.read().strip() or "Henüz not yok."
            self.mesaj_ekle("NOTLARIM", f"\n{icerik}", "sys", kaydet=False)
        else:
            self.mesaj_ekle("NOTLARIM", "Henüz kaydedilmiş bir not bulunmuyor.", "sys", kaydet=False)

    def _akisi_temizle(self) -> None:
        self.sohbet_kutusu.configure(state="normal")
        self.sohbet_kutusu.delete("1.0", "end")
        self.sohbet_kutusu.configure(state="disabled")
        self.mesaj_ekle("J.A.R.V.I.S", "Ekran temizlendi, efendim.", "jarvis", kaydet=False)

    def _hava_ikon_ciz(self, kod: int, canvas_obj: tk.Canvas | None = None, boyut: int = 40) -> None:
        c = canvas_obj or self.hava_ikon_canvas
        c.delete("all")
        k = int(kod) if str(kod).isdigit() else 2
        s = boyut / 40.0

        if k == 0:
            c.create_oval(10 * s, 8 * s, 28 * s, 26 * s, fill="#FBBF24", outline="#FDE68A", width=2)
        elif k in {51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99}:
            c.create_oval(8 * s, 8 * s, 24 * s, 20 * s, fill="#7C6FA0", outline="")
            c.create_oval(16 * s, 6 * s, 32 * s, 20 * s, fill="#A78BFA", outline="")
            c.create_line(13 * s, 23 * s, 11 * s, 31 * s, fill=CYAN, width=2)
            c.create_line(21 * s, 23 * s, 19 * s, 31 * s, fill=CYAN, width=2)
            c.create_line(28 * s, 23 * s, 26 * s, 31 * s, fill=CYAN, width=2)
        elif k in {71, 73, 75, 77, 85, 86}:
            c.create_oval(8 * s, 8 * s, 32 * s, 20 * s, fill="#DDD6FE", outline="")
            c.create_text(20 * s, 28 * s, text="* * *", fill=YAZI, font=(FONT_ANA, max(9, int(11 * s)), "bold"))
        elif k == 3:
            c.create_oval(7 * s, 12 * s, 24 * s, 26 * s, fill="#A78BFA", outline="")
            c.create_oval(15 * s, 8 * s, 34 * s, 26 * s, fill="#DDD6FE", outline="")
        else:
            c.create_oval(6 * s, 6 * s, 20 * s, 20 * s, fill="#FBBF24", outline="")
            c.create_oval(10 * s, 12 * s, 26 * s, 26 * s, fill="#A78BFA", outline="")
            c.create_oval(18 * s, 10 * s, 34 * s, 26 * s, fill="#DDD6FE", outline="")

    def _medya_guncelle_baslat(self) -> None:
        if getattr(self, "_medya_isci_aktif", False):
            return
        self._medya_isci_aktif = True
        self._son_medya_durum = None

        def _isci() -> None:
            while not getattr(self, "_kapaniyor", False):
                if self.uykuda:
                    time.sleep(1.5)
                    continue
                try:
                    v = medya_bilgisi_al()
                    aktif = bool(v.get("aktif"))
                    anahtar = (
                        aktif,
                        v.get("baslik", "") if aktif else "",
                        v.get("sanatci", "") if aktif else "",
                        bool(v.get("oynuyor")) if aktif else False,
                        int(v.get("konum", 0)) if aktif else 0,
                        int(v.get("toplam", 0)) if aktif else 0,
                    )
                    if anahtar != self._son_medya_durum:
                        self._son_medya_durum = anahtar

                        def _ui(veri=v) -> None:
                            if getattr(self, "_kapaniyor", False):
                                return
                            if not veri.get("aktif"):
                                self.medya_baslik_etiket.configure(text="Medya Oynatılmıyor")
                                self.medya_sanatci_etiket.configure(text="Beklemede")
                                self.medya_cubuk.set(0)
                                self.medya_sure_sol.configure(text="0:00")
                                self.medya_sure_sag.configure(text="-0:00")
                                self.medya_oynat_btn.configure(text="▶")
                                return

                            self.medya_kaynak = veri.get("kaynak", "")
                            baslik = veri["baslik"][:18] + "..." if len(veri["baslik"]) > 18 else veri["baslik"]
                            sanatci = veri["sanatci"][:20] + "..." if len(veri["sanatci"]) > 20 else veri["sanatci"]
                            self.medya_baslik_etiket.configure(text=baslik)
                            self.medya_sanatci_etiket.configure(text=sanatci)
                            self.medya_oynat_btn.configure(text="⏸" if veri["oynuyor"] else "▶")

                            konum, toplam = veri["konum"], veri["toplam"]
                            if toplam > 0:
                                self.medya_cubuk.set(min(1.0, konum / toplam))
                                kalan = max(0, toplam - konum)
                                self.medya_sure_sol.configure(text=f"{konum // 60}:{konum % 60:02d}")
                                self.medya_sure_sag.configure(text=f"-{kalan // 60}:{kalan % 60:02d}")
                            else:
                                self.medya_cubuk.set(0)

                        self.after(0, _ui)
                    time.sleep(1.5 if aktif else 2.5)
                except Exception:
                    time.sleep(3.0)

        threading.Thread(target=_isci, daemon=True).start()

    def _piyasa_guncelle_baslat(self) -> None:
        if self.uykuda:
            self.after(60_000, self._piyasa_guncelle_baslat)
            return

        def _cek() -> None:
            v = piyasa_verileri_al()
            if v.get("basarili"):
                def _ui() -> None:
                    self.piyasa_etiketleri["dolar"].configure(text=f"{v['dolar']} ₺")
                    self.piyasa_etiketleri["euro"].configure(text=f"{v['euro']} ₺")
                    self.piyasa_etiketleri["altin"].configure(text=f"{v['altin']} ₺")
                    self.piyasa_etiketleri["gumus"].configure(text=f"{v['gumus']} ₺")
                    self.piyasa_etiketleri["btc"].configure(text=f"{v['btc']} $")
                self.after(0, _ui)

        threading.Thread(target=_cek, daemon=True).start()
        self.after(300_000, self._piyasa_guncelle_baslat)

    def _hava_guncelle_baslat(self) -> None:
        def _cek() -> None:
            veri = hava_durumu_detay(self.hava_sehri)
            if veri.get("basarili"):
                self.hava_verisi = veri

                def _ui() -> None:
                    self.hava_derece_etiket.configure(text=f"{veri['derece']}°C")
                    self.hava_sehir_etiket.configure(text=veri["sehir"].upper())
                    self.hava_durum_etiket.configure(
                        text=f"{veri['aciklama']} • Nem %{veri['nem']}"
                    )
                    self._hava_ikon_ciz(veri["kod"])

                self.after(0, _ui)
            else:
                self.after(0, lambda: self.hava_durum_etiket.configure(text="Veri alınamadı"))

        threading.Thread(target=_cek, daemon=True).start()
        self.after(900_000, self._hava_guncelle_baslat)

    def _hava_paneli_ac(self) -> None:
        if self.hava_penceresi is not None and self.hava_penceresi.winfo_exists():
            self.hava_penceresi.lift()
            self.hava_penceresi.focus()
            return

        pencere = ctk.CTkToplevel(self)
        pencere.title("J.A.R.V.I.S // HAVA DURUMU")
        pencere.geometry("680x500")
        pencere.configure(fg_color=BG_ANA)
        pencere.attributes("-topmost", True)
        self.hava_penceresi = pencere

        ust = self._kart(pencere)
        ust.pack(fill="x", padx=14, pady=(14, 8))

        sehir_giris = ctk.CTkEntry(
            ust,
            placeholder_text="Şehir adı (örn: İstanbul, Ankara)...",
            fg_color=BG_ANA,
            border_color=CYAN_KOYU,
            corner_radius=10,
            font=ctk.CTkFont(family=FONT_ANA, size=12),
        )
        sehir_giris.insert(0, self.hava_sehri)
        sehir_giris.pack(side="left", fill="x", expand=True, padx=(10, 8), pady=10)

        ozet_kart = self._kart(pencere)
        ozet_kart.pack(fill="x", padx=14, pady=(0, 8))

        ozet_sol = ctk.CTkFrame(ozet_kart, fg_color="transparent")
        ozet_sol.pack(side="left", padx=14, pady=10)

        buyuk_ikon = tk.Canvas(ozet_sol, width=56, height=50, bg=BG_KART, highlightthickness=0)
        buyuk_ikon.pack(side="left", padx=(0, 10))

        buyuk_derece = ctk.CTkLabel(ozet_sol, text="--°C", font=ctk.CTkFont(family=FONT_ANA, size=34, weight="bold"), text_color=YAZI)
        buyuk_derece.pack(side="left", padx=(0, 14))

        detay_etiket = ctk.CTkLabel(ozet_sol, text="", justify="left", font=ctk.CTkFont(family=FONT_ANA, size=11), text_color=YAZI_SOLUK)
        detay_etiket.pack(side="left")

        ozet_sag = ctk.CTkLabel(ozet_kart, text="", justify="right", font=ctk.CTkFont(family=FONT_ANA, size=13, weight="bold"), text_color=CYAN)
        ozet_sag.pack(side="right", padx=16)

        grafik_kart = self._kart(pencere)
        grafik_kart.pack(fill="x", padx=14, pady=(0, 8))
        grafik_canvas = tk.Canvas(grafik_kart, height=130, bg=BG_KART, highlightthickness=0)
        grafik_canvas.pack(fill="x", padx=12, pady=10)

        gunler_cerceve = ctk.CTkFrame(pencere, fg_color="transparent")
        gunler_cerceve.pack(fill="x", padx=14, pady=(0, 14))

        def paneli_doldur(veri: dict | None, gun_idx: int = 0) -> None:
            for w in gunler_cerceve.winfo_children():
                w.destroy()
            grafik_canvas.delete("all")

            if not veri or not veri.get("basarili"):
                ozet_sag.configure(text="Veri alınamadı")
                return

            secili = veri["gunluk"][gun_idx]
            if gun_idx == 0:
                self._hava_ikon_ciz(veri["kod"], buyuk_ikon, boyut=52)
                buyuk_derece.configure(text=f"{veri['derece']}°C")
                detay_etiket.configure(text=f"Yağış: %{veri['yagis']}\nNem: %{veri['nem']}\nRüzgar: {veri['ruzgar']} km/s")
                ozet_sag.configure(text=f"{veri['sehir'].upper()}\n{veri['aciklama']}")
            else:
                self._hava_ikon_ciz(secili["kod"], buyuk_ikon, boyut=52)
                buyuk_derece.configure(text=f"{secili['max']}°C")
                detay_etiket.configure(text=f"En Düşük: {secili['min']}°C\nMax Yağış: %{secili['yagis']}\nTarih: {secili['tarih']}")
                ozet_sag.configure(text=f"{veri['sehir'].upper()} ({secili['gun']})\n{secili['aciklama']}")

            saatlik = secili["saatlik"]
            dereceler = [s["derece"] for s in saatlik]
            min_d, max_d = min(dereceler), max(dereceler)
            aralik = max(1, max_d - min_d)
            w_g = 620
            noktalar = []

            for i, s in enumerate(saatlik):
                x = 40 + i * ((w_g - 80) // max(1, len(saatlik) - 1))
                y = 82 - int(((s["derece"] - min_d) / aralik) * 44)
                noktalar.append((x, y, s))

            for i in range(len(noktalar) - 1):
                x1, y1, _ = noktalar[i]
                x2, y2, _ = noktalar[i + 1]
                grafik_canvas.create_line(x1, y1, x2, y2, fill=CYAN, width=3, smooth=True)

            for x, y, s in noktalar:
                grafik_canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=AMBER, outline="")
                grafik_canvas.create_text(x, y - 14, text=f"{s['derece']}°", fill=YAZI, font=(FONT_ANA, 10, "bold"))
                grafik_canvas.create_text(x, 108, text=s["saat"], fill=YAZI_SOLUK, font=(FONT_ANA, 9))

            for idx, g in enumerate(veri["gunluk"]):
                gunler_cerceve.grid_columnconfigure(idx, weight=1)
                secili_mi = idx == gun_idx
                kart_bg = BG_IC if secili_mi else BG_KART
                kart = ctk.CTkFrame(
                    gunler_cerceve,
                    fg_color=kart_bg,
                    border_color=CYAN if secili_mi else CYAN_KOYU,
                    border_width=2 if secili_mi else 1,
                    corner_radius=12,
                    cursor="hand2",
                )
                kart.grid(row=0, column=idx, padx=3, sticky="nsew")

                lbl_gun = ctk.CTkLabel(kart, text=g["gun"], font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"), text_color=YAZI, cursor="hand2")
                lbl_gun.pack(pady=(6, 2))
                ic = tk.Canvas(kart, width=34, height=30, bg=kart_bg, highlightthickness=0, cursor="hand2")
                ic.pack()
                self._hava_ikon_ciz(g["kod"], ic, boyut=30)
                lbl_der = ctk.CTkLabel(kart, text=f"{g['max']}°  {g['min']}°", font=ctk.CTkFont(family=FONT_ANA, size=10), text_color=CYAN, cursor="hand2")
                lbl_der.pack(pady=(2, 6))

                for w in (kart, lbl_gun, ic, lbl_der):
                    w.bind("<Button-1>", lambda _e, i=idx: paneli_doldur(veri, i))

        def sehir_degistir() -> None:
            yeni = sehir_giris.get().strip()
            if yeni:
                self.hava_sehri = yeni
                self._hava_guncelle_baslat()
                threading.Thread(
                    target=lambda: self.after(0, lambda v=hava_durumu_detay(yeni): paneli_doldur(v, 0)),
                    daemon=True,
                ).start()

        ctk.CTkButton(
            ust,
            text="GÜNCELLE",
            width=95,
            corner_radius=10,
            fg_color=MAVI,
            hover_color="#9333EA",
            text_color=YAZI,
            font=ctk.CTkFont(family=FONT_ANA, size=11, weight="bold"),
            command=sehir_degistir,
        ).pack(side="right", padx=(0, 10), pady=10)

        sehir_giris.bind("<Return>", lambda _e: sehir_degistir())
        paneli_doldur(self.hava_verisi, 0)